// 어깨 굴곡 측정 엔진. 화면과 분리된 순수 계산이라 따로 시험할 수 있습니다.
// 좌표: 영상 픽셀(x 오른쪽, y 아래쪽). 33개 관절점은 MediaPipe Pose 번호를 따릅니다.
export const IDX = {
  L: { ear: 7, sh: 11, el: 13, wr: 15, hip: 23, kn: 25 },
  R: { ear: 8, sh: 12, el: 14, wr: 16, hip: 24, kn: 26 },
};
// 아래 수치는 개발용 기준입니다. 임상적으로 검증된 절단값이 아닙니다.
export const CFG = {
  vis: 0.5,          // 관절점 신뢰도 하한
  offSide: 35,       // 옆모습에서 이만큼(도) 넘게 비끼면 재지 않음
  offSideMove: 45,   // 팔을 올리는 중에는 어깨가 조금 벌어져 보여 여유를 둠
  maxFlex: 200,      // 이보다 큰 굴곡은 잘못 인식한 것으로 봄
  offSideWarn: 22,   // 이만큼 넘으면 결과에 표시
  neutralMax: 50,    // 시작 자세로 보는 팔 각도 상한
  neutralMs: 700, neutralRange: 7,
  earlyRise: 25, lowMs: 3000,   // 기준 자세를 다 못 잡았을 때: 최근 내린 팔보다 이만큼 올라가면 시작
  moveStart: 15,     // 시작 자세보다 이만큼 올라가면 움직임 시작
  holdMs: 800, holdRange: 4, holdMin: 5,
  better: 2,         // 더 높은 멈춤으로 바꾸는 최소 차이
  briefGap: 12,      // 멈춘 값보다 스친 값이 이만큼 높으면 스친 값을 쓰고 표시
  drop: 25, dropMs: 250,
  lostMs: 1500, blinkMs: 600,
  elbowWarn: 150,    // 팔꿈치 굽힘 표시
  leanWarn: 10,      // 몸통 젖힘 표시(허벅지 대비, 시작 자세 기준)
};
const DEG = 180 / Math.PI;
const sub = (a, b) => ({ x: a.x - b.x, y: a.y - b.y });
const dot = (a, b) => a.x * b.x + a.y * b.y;
const len = a => Math.hypot(a.x, a.y);
const mid = (a, b) => ({ x: (a.x + b.x) / 2, y: (a.y + b.y) / 2 });
const perp = u => ({ x: -u.y, y: u.x });           // 몸을 세웠을 때 화면 오른쪽
export const quant = (arr, q) => { const s = [...arr].sort((a, b) => a - b); const i = (s.length - 1) * q, l = Math.floor(i); return s[l] + (s[Math.min(l + 1, s.length - 1)] - s[l]) * (i - l); };
export const median = a => quant(a, .5);

// 앞쪽(+)·뒤쪽(-)을 구분하는 각도. 몸통 선 기준이라 폰이 기울어도, 누워 있어도 같습니다.
function signed(v, up, facing) {
  const f = perp(up);
  let a = Math.atan2(dot(v, f) * facing, -dot(v, up)) * DEG;
  if (a < -70) a += 360;                            // 머리 위를 넘어간 팔은 180도 이상으로 이어서 셈
  return a;
}
export function elbowAngle(P, side) {
  const s = IDX[side]; if (P[s.wr].v < CFG.vis) return null;
  const a = sub(P[s.sh], P[s.el]), b = sub(P[s.wr], P[s.el]); const d = len(a) * len(b);
  return d ? Math.acos(Math.max(-1, Math.min(1, dot(a, b) / d))) * DEG : null;
}
// 어느 쪽이 카메라 앞인지: 코가 귀보다 앞에 있는 방향으로 정합니다.
export function facingOf(P) {
  const sh = mid(P[11], P[12]), hip = mid(P[23], P[24]), up = sub(sh, hip), T = len(up);
  if (T < 20) return { f: 0, off: 90, T };
  const n = perp(up); const nose = sub(P[0], mid(P[7], P[8]));
  const f = dot(nose, n) / (T * T);
  const w = Math.abs(dot(sub(P[11], P[12]), n)) / (T * T);      // 옆모습이면 두 어깨가 겹쳐 0에 가까움
  return { f, off: Math.asin(Math.min(1, w / .66)) * DEG, T };
}
// 안 보이는 첫 관절 이름
export function missing(P, side) { const s = IDX[side]; return [['hip', '엉덩이'], ['sh', '어깨'], ['el', '팔꿈치']].find(([k]) => P[s[k]].v < CFG.vis)?.[1] ?? null; }
export function geom(P, side, facing) {
  const s = IDX[side]; const seen = [s.sh, s.el, s.hip].every(i => P[i].v >= CFG.vis);
  const up = sub(P[s.sh], P[s.hip]), arm = sub(P[s.el], P[s.sh]), T = len(up);
  if (!seen || T < 20 || len(arm) < T * .18) return { seen, flex: null };
  const flex = signed(arm, up, facing);
  const hip = P[s.kn].v >= CFG.vis ? signed(sub(P[s.kn], P[s.hip]), up, facing) : null;
  const tilt = Math.abs(Math.atan2(up.x, -up.y) * DEG);
  return { seen, flex, elbow: elbowAngle(P, side), hip, lying: tilt > 50 };
}

export class Meter {
  constructor(on = () => {}) { this.on = on; this.done = {}; this.reset(); }
  reset() { this.state = 'seek'; this.side = null; this.facing = 0; this.buf = []; this.low = []; this.raw = []; this.best = null; this.peak = null; this.base = null; this.dropAt = null; this.okAt = null; this.live = null; this.force = false; }
  redo(side) { delete this.done[side]; this.reset(); }
  clear() { this.done = {}; this.reset(); }
  // 시작 자세를 기다리지 않고 바로 시작
  startNow() { if (this.state === 'seek') this.force = true; }
  confirm() {
    if (this.state !== 'moving' && this.state !== 'armed') return false;
    const w = this.buf.filter(b => b.t > this.last - 500); if (w.length < 2) return false;
    this.best = { value: median(w.map(b => b.v)), ...this.notes(w), manual: true }; this.on('snap', 'hold'); this.finish(); return true;
  }
  notes(w) {
    const e = w.map(b => b.elbow).filter(x => x != null), h = w.map(b => b.hip).filter(x => x != null), o = w.map(b => b.off);
    const lean = h.length && this.base?.hip != null ? this.base.hip - median(h) : null;
    return { elbow: e.length ? median(e) : null, lean, off: median(o), lying: w.filter(b => b.lying).length > w.length / 2 };
  }
  finish() {
    const b = this.best, p = this.peak; let r = null;
    if (b && (b.manual || !p || p.value - b.value <= CFG.briefGap)) r = { ...b, brief: false };
    else if (p) r = { ...p, brief: true };
    if (!r) { this.reset(); return; }
    r.side = this.side; r.flags = [];
    if (r.brief) r.flags.push('brief');
    if (r.elbow != null && r.elbow < CFG.elbowWarn) r.flags.push('elbow');
    if (r.lean != null && r.lean > CFG.leanWarn) r.flags.push('lean');
    if (r.off > CFG.offSideWarn) r.flags.push('off');
    this.done[r.side] = r; this.reset(); this.on('done', r);
  }
  // P: 관절점 배열 또는 null, t: ms. 반환값은 화면 안내용 상태입니다.
  push(P, t) {
    this.last = t;
    if (!P) return this.lost(t, 'nobody');
    const fc = facingOf(P); this.off = fc.off;
    if (this.state === 'seek') return this.seek(P, t, fc);
    const g = geom(P, this.side, this.facing);
    if (g.flex == null) return this.lost(t, 'hidden');
    // 재는 중에 돌아눕거나 일어나면 엉뚱한 큰 각도가 나옵니다. 그런 장면은 버립니다.
    if (fc.off > CFG.offSideMove || fc.f * this.facing < -.08 || g.flex > CFG.maxFlex) { this.buf = []; this.raw = []; return this.lost(t, 'turn'); }
    this.okAt = t;
    this.raw.push(g.flex); if (this.raw.length > 5) this.raw.shift();
    const v = median(this.raw); this.live = v;
    const item = { t, v, elbow: g.elbow, hip: g.hip, off: fc.off, lying: g.lying };
    this.buf.push(item); while (this.buf.length && this.buf[0].t < t - 2000) this.buf.shift();
    if (this.state === 'armed') { if (v > this.base.flex + CFG.moveStart) { this.state = 'moving'; this.on('moving'); } else return { code: 'raise' }; }
    // 스친 최고값: 200ms 중앙값이라 한 프레임 튐은 걸러집니다.
    const s = this.buf.filter(b => b.t >= t - 200); const m = median(s.map(b => b.v));
    if (s.length >= 2 && (!this.peak || m > this.peak.value)) { const snap = !this.peak || m > (this.snapAt ?? -999) + 3; this.peak = { value: m, ...this.notes(s) }; if (snap) { this.snapAt = m; this.on('snap', 'peak'); } }
    // 멈춤
    const w = this.buf.filter(b => b.t >= t - CFG.holdMs);
    if (w.length >= CFG.holdMin && t - w[0].t >= CFG.holdMs * .8) {
      const q = w.map(b => b.v); const val = median(q);
      if (quant(q, .9) - quant(q, .1) <= CFG.holdRange && val > this.base.flex + CFG.moveStart && (!this.best || val > this.best.value + CFG.better)) {
        const first = !this.best; this.best = { value: val, ...this.notes(w) }; this.on('snap', 'hold'); this.on('hold', { value: val, first });
      }
    }
    // 팔을 내리면 끝
    const top = Math.max(this.best?.value ?? -999, this.peak?.value ?? -999);
    if (v < top - CFG.drop || v < this.base.flex + 8) { if (this.dropAt == null) this.dropAt = t; if (t - this.dropAt >= CFG.dropMs) { if (top < this.base.flex + CFG.moveStart + 5) this.reset(); else this.finish(); return { code: 'done' }; } }
    else this.dropAt = null;
    return { code: this.best ? 'held' : 'moving' };
  }
  lost(t, code) {
    if (this.state !== 'seek' && this.okAt != null && t - this.okAt > CFG.lostMs) { if (this.best || (this.peak && this.peak.value > this.base.flex + 30)) this.finish(); else this.reset(); }
    if (this.state === 'seek') { this.buf = []; this.live = null; }
    else if (this.okAt != null && t - this.okAt < CFG.blinkMs) code = this.state === 'armed' ? 'raise' : this.best ? 'held' : 'moving';   // 잠깐 가려진 것은 알리지 않음
    return { code };
  }
  seek(P, t, fc) {
    const f = Math.abs(fc.f) < .05 ? 0 : Math.sign(fc.f);
    if (fc.off > CFG.offSide || !f) { this.buf = []; this.live = null; return { code: 'turn' }; }
    const side = f > 0 ? 'R' : 'L'; const g = geom(P, side, f);
    if (side !== this.side) { this.buf = []; this.low = []; this.side = side; this.facing = f; }
    if (this.done[side]) { this.live = null; return { code: 'other' }; }
    if (g.flex == null) { this.buf = []; this.live = null; return { code: 'hidden' }; }
    this.live = g.flex;
    this.buf.push({ t, v: g.flex, hip: g.hip }); while (this.buf[0].t < t - CFG.neutralMs - 200) this.buf.shift();
    const q = this.buf.map(b => b.v), span = t - this.buf[0].t, still = q.length >= 4 && span >= CFG.neutralMs && quant(q, .9) - quant(q, .1) <= CFG.neutralRange;
    // 내린 팔을 보는 중에 바로 올려 버려도 놓치지 않습니다.
    if (g.flex < CFG.neutralMax && g.flex > -45) { this.low.push({ t, v: g.flex, hip: g.hip }); } this.low = this.low.filter(b => b.t > t - CFG.lowMs);
    const lowV = this.low.length >= 3 ? median(this.low.map(b => b.v)) : null, early = !still && lowV != null && g.flex > Math.max(lowV + CFG.earlyRise, 35);
    if (!this.force && !early) { if (g.flex > CFG.neutralMax || g.flex < -45) return { code: 'lower' }; if (!still) return { code: 'still' }; }
    const h = (early ? this.low : this.buf).map(b => b.hip).filter(x => x != null);
    this.base = { flex: early ? lowV : this.force ? Math.min(median(q), 0) : median(q), hip: h.length ? median(h) : null };
    this.force = false; this.state = 'armed'; this.buf = []; this.low = []; this.raw = []; this.okAt = t; this.snapAt = null; this.on('armed', { side }); return { code: 'raise' };
  }
}
