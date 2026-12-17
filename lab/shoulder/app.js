import { Meter, CFG, IDX, geom, missing } from './engine.js';
const $ = id => document.getElementById(id);
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const KO = { L: '왼쪽', R: '오른쪽' }, OPP = { L: 'R', R: 'L' }, NORM = 180;
const rd = Math.round;
const today = () => { const d = new Date(); return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`; };
const uid = () => Date.now().toString(36) + Math.random().toString(36).slice(2, 7);
const pref = (k, v) => { try { if (v === undefined) return localStorage.getItem('rom-' + k); localStorage.setItem('rom-' + k, v); } catch { return null; } };
const css = n => getComputedStyle(document.documentElement).getPropertyValue(n).trim();

// ---------- 저장소: 기존 관절가동범위 앱과 같은 곳을 씁니다 ----------
let db = null, mem = [], recs = [], memId = null;
const req = r => new Promise((ok, no) => { r.onsuccess = () => ok(r.result); r.onerror = () => no(r.error); });
async function openDb() {
  db = await new Promise((ok, no) => {
    const r = indexedDB.open('rom-lab1150', 1);
    r.onupgradeneeded = () => { r.result.createObjectStore('members', { keyPath: 'id' }); r.result.createObjectStore('recs', { keyPath: 'id' }); };
    r.onsuccess = () => ok(r.result); r.onerror = () => no(r.error);
  });
  mem = await req(db.transaction('members').objectStore('members').getAll());
  recs = (await req(db.transaction('recs').objectStore('recs').getAll())).filter(r => r.testId === 'rsfL' || r.testId === 'rsfR');
}
// 정말 기록이 끝났을 때만 성공으로 처리합니다.
function write(store, fn) {
  if (!db) return Promise.reject(new Error('no-db'));
  return new Promise((ok, no) => { const tx = db.transaction(store, 'readwrite'); fn(tx.objectStore(store)); tx.oncomplete = () => ok(); tx.onerror = tx.onabort = () => no(tx.error); });
}
const member = () => mem.find(m => m.id === memId);
const mine = s => recs.filter(r => r.memberId === memId && (!s || r.testId === 'rsf' + s)).sort((a, b) => a.date.localeCompare(b.date) || a.at - b.at);

// ---------- 소리·진동 ----------
let sound = pref('sound') !== '0', active = pref('active') !== '0', ac = null;
function beep(seq) {
  if (!sound) return;
  try {
    ac ??= new AudioContext(); ac.resume(); let t = ac.currentTime + .01;
    for (const [f, d] of seq) {
      const o = ac.createOscillator(), g = ac.createGain(); o.frequency.value = f;
      g.gain.setValueAtTime(.0001, t); g.gain.exponentialRampToValueAtTime(.25, t + .01); g.gain.exponentialRampToValueAtTime(.0001, t + d);
      o.connect(g).connect(ac.destination); o.start(t); o.stop(t + d); t += d + .03;
    }
  } catch { }
}
function say(t) {
  if (!sound || !('speechSynthesis' in window)) return;
  try { speechSynthesis.cancel(); const u = new SpeechSynthesisUtterance(t); u.lang = 'ko-KR'; u.rate = 1.1; speechSynthesis.speak(u); } catch { }
}
const buzz = p => { try { navigator.vibrate?.(p); } catch { } };

// ---------- 측정 ----------
let code = 'nobody', lm = null, modelErr = false, srcOn = false, isFile = false, camErr = '', paused = false, pains = {}, shots = {}, saved = null, pitch = null, badPitch = false;
const snaps = {};
const meter = new Meter((ev, d) => {
  if (ev === 'armed') { saved = null; delete snaps.hold; delete snaps.peak; badPitch = false; beep([[660, .08], [880, .12]]); buzz(40); say(`${KO[d.side]} 팔을 올리세요`); }
  if (ev === 'snap') snaps[d] = grab();
  if (ev === 'hold') { beep([[1046, .09]]); buzz(60); if (d.first) say(`${rd(d.value)}도`); }
  if (ev === 'done') {
    shots[d.side] = (d.brief ? snaps.peak : snaps.hold) || null; pains[d.side] = false;
    if (badPitch && !isFile) d.flags.push('pitch');
    beep([[784, .1], [1046, .16]]); buzz([40, 60, 40]);
    say(`${KO[d.side]} ${rd(d.value)}도. ${meter.done[OPP[d.side]] ? '양쪽을 다 쟀습니다' : '반대쪽을 재려면 돌아서세요'}`);
  }
});
const FLAG = { brief: '멈추지 않아 낮게 나왔을 수 있음', elbow: '팔꿈치가 굽음', lean: '몸통을 젖힘', off: '조금 비껴 찍힘', pitch: '폰이 기울어짐' };
const MSG = { // [안내, 경고]
  nobody: ['사람이 보이게 폰을 맞추세요', ''],
  turn: ['카메라에 옆모습이 보이게 서세요', '옆모습이 아니에요'],
  hidden: ['엉덩이·어깨·팔꿈치가 다 보이게 하세요', '관절이 안 보여요'],
  lower: ['팔을 몸 옆으로 내리세요', ''],
  still: ['그대로 잠깐 서 있으세요', ''],
  raise: ['팔을 앞으로 끝까지 올리세요', ''],
  moving: ['끝에서 잠깐 멈추세요', ''],
  held: ['잡았습니다. 더 올리거나, 내리면 끝납니다', ''],
};
const doneSides = () => Object.keys(meter.done);
function diffText() {
  const l = rd(meter.done.L.value), r = rd(meter.done.R.value), d = Math.abs(l - r);
  return d <= 10 ? `양쪽 차이 ${d}°, 오차 범위일 수 있습니다` : `${l < r ? KO.L : KO.R}이 ${d}° 적게 올라갑니다`;
}
function render() {
  const m = member(), ds = doneSides(), n = ds.length, run = meter.state !== 'seek', both = n === 2, live = srcOn && !!lm;
  $('memBtn').textContent = m ? m.name : '회원 고르기';
  let text;
  if (both) text = diffText();
  else if (paused) text = saved;
  else if (!srcOn) text = camErr || saved || '옆모습을 비추면 어깨 굴곡을 자동으로 잽니다';
  else if (!lm) text = modelErr ? '인식 기능을 받지 못했습니다. 인터넷을 확인하고 새로고침하세요' : '인식 기능을 준비하고 있습니다';
  else if (n && !run && (code === 'other' || code === 'nobody')) text = `${KO[ds[0]]}을 쟀습니다. 돌아서면 ${KO[OPP[ds[0]]]}을 잽니다`;
  else text = MSG[code]?.[0] ?? MSG.nobody[0];
  if ($('msg').textContent !== text) $('msg').textContent = text;

  let w = ''; // 경고는 한 번에 하나만
  if (live && !both && !paused) w = !isFile && pitch != null && Math.abs(pitch) > 12 ? '폰을 똑바로 세우세요' : code === 'hidden' && curP && meter.side && missing(curP, meter.side) ? `${missing(curP, meter.side)}가 안 보여요` : MSG[code]?.[1] ?? '';
  $('warn').hidden = !w; if (w) $('warn').textContent = w;

  for (const el of document.querySelectorAll('.slot')) {
    const s = el.dataset.s, r = meter.done[s], on = live && !paused && !r && !both && meter.side === s && code !== 'nobody' && code !== 'turn';
    el.classList.toggle('on', on); el.classList.toggle('got', !!r);
    const v = r ? r.value : on ? (code === 'held' ? Math.max(meter.best.value, meter.live) : run && meter.state !== 'armed' ? meter.live : meter.live == null ? null : Math.max(0, meter.live)) : null;
    el.classList.toggle('none', v == null); el.querySelector('b').textContent = v == null ? '–' : rd(v);
    const prev = mine(s).at(-1), sub = el.querySelector('.sub'), f = r ? r.flags.map(x => FLAG[x]) : [];
    sub.className = f.length ? 'sub care' : 'sub';
    sub.textContent = f.length ? f.join(', ') : prev ? `지난번 ${rd(prev.value)}°` : '';
    const p = el.querySelector('.pain'); p.hidden = !r || run; p.setAttribute('aria-pressed', !!pains[s]); p.textContent = pains[s] ? '통증 있음' : '통증 없음';
  }
  $('measure').classList.toggle('run', run);
  const P = (t, solid, f) => { const b = $('pri'); b.textContent = t; b.className = solid ? 'solid' : ''; b.onclick = f; b.disabled = false; };
  const S = (t, f) => { const b = $('sec'); b.hidden = !t; b.textContent = t; b.onclick = f ?? null; };
  if (run) { P('지금 각도로 확정', true, () => { if (!meter.confirm()) beep([[220, .15]]); render(); }); S('취소', () => { meter.reset(); render(); }); }
  else if (paused) { P('이어서 재기', true, resume); S('회원 바꾸기', openMem); }
  else if (n) { P('결과 저장', true, save); S(srcOn ? '다시 재기' : '카메라 켜기', srcOn ? redo : startCam); }
  else if (!srcOn) { P('카메라 켜기', true, startCam); S(''); }
  else { P('바로 시작', false, () => { meter.startNow(); render(); }); S(''); $('pri').disabled = !lm; }
}
// 마지막에 잰 쪽만 지우고 다시
function redo() { const s = doneSides().at(-1); meter.redo(s); delete shots[s]; delete pains[s]; render(); }
// 저장한 뒤에는 멈춰 둡니다. 다음 사람이 앞 회원 이름으로 재지지 않게 합니다.
function resume() { paused = false; saved = null; meter.reset(); if (srcOn) render(); else startCam(); }
function clearAll() { meter.clear(); shots = {}; pains = {}; }
document.querySelectorAll('.pain').forEach(b => b.onclick = () => { const s = b.parentElement.dataset.s; pains[s] = !pains[s]; render(); });

let saving = false;
async function save() {
  if (saving) return;
  if (!memId) { openMem(save); return; }
  saving = true; const at = Date.now(), m = member(), list = [];
  for (const [s, r] of Object.entries(meter.done)) {
    const value = rd(r.value); let img = null;
    try { img = shots[s] ? label(shots[s], `어깨 굴곡 ${KO[s]} ${value}°`).toDataURL('image/jpeg', .78) : null; } catch { }
    list.push({
      id: uid(), memberId: m.id, date: today(), at, mode: 'rom', testId: 'rsf' + s, name: `어깨 굴곡 · ${KO[s]}`, value, unit: '°', vals: `측정 각도 ${value}°`, verdict: null, pain: !!pains[s],
      memo: [active ? '' : '수동', r.lying ? '누워서' : '', ...r.flags.map(f => FLAG[f])].filter(Boolean).join(', '), img, norm: NORM, active, pose: r.lying ? 'lying' : 'up', flags: r.flags, alg: 2,
    });
  }
  try {
    await write('recs', st => list.forEach(r => st.put(r)));
    recs.push(...list); clearAll(); camErr = ''; paused = true; cx.clearRect(0, 0, cv.width, cv.height); saved = `${m.name} 님 기록에 저장했습니다`; beep([[523, .08], [784, .12]]); buzz(30);
  } catch { alertBox('저장하지 못했습니다. 폰 저장 공간이 부족하거나 비공개 창인지 확인하세요. 결과는 그대로 남아 있습니다.'); }
  saving = false; render();
}

// ---------- 대화상자 ----------
document.querySelectorAll('dialog').forEach(d => d.addEventListener('click', e => { if (e.target === d || e.target.closest('[data-close]')) d.close(); }));
function ask(text, yes, only) {
  return new Promise(ok => {
    const d = $('askDlg'); let v = false; $('askTxt').textContent = text; $('askYes').textContent = yes; $('askNo').hidden = !!only;
    $('askYes').onclick = () => { v = true; d.close(); }; $('askNo').onclick = () => d.close(); d.onclose = () => ok(v); d.showModal();
  });
}
const alertBox = t => ask(t, '확인', true);
let afterMem = null;
function openMem(next) { afterMem = typeof next === 'function' ? next : null; $('memName').value = ''; listMem(); $('memDlg').showModal(); if (mem.length) document.activeElement.blur(); else $('memName').focus(); }
$('memDlg').onclose = () => { setTimeout(() => afterMem = null); };
function listMem() {
  const q = $('memName').value.trim(), last = id => Math.max(0, ...recs.filter(r => r.memberId === id).map(r => r.at));
  const l = mem.filter(m => m.name.includes(q)).sort((a, b) => last(b.id) - last(a.id) || b.at - a.at);
  $('memList').innerHTML = l.map(m => { const t = last(m.id), d = t && new Date(t); return `<button type="button" data-id="${esc(m.id)}">${esc(m.name)}<small>${d ? `${d.getMonth() + 1}월 ${d.getDate()}일 측정` : ''}</small></button>`; }).join('');
  $('memAdd').hidden = !q || mem.some(m => m.name === q); $('memAdd').textContent = `${q} 새로 추가`;
}
$('memName').oninput = listMem;
async function setMem(id) {
  const next = afterMem; $('memDlg').close();
  // 잰 뒤에 회원을 바꿔 다른 사람 기록에 들어가는 일을 막습니다.
  if (memId && id !== memId && doneSides().length) { if (!await ask(`${member()?.name ?? ''} 님의 저장하지 않은 결과를 지우고 바꿀까요?`, '지우고 바꾸기')) return; clearAll(); }
  if (meter.state !== 'seek') meter.reset();
  memId = id; saved = null; pref('mem', id); if (paused && !next) resume(); else render(); if (!$('records').hidden) { cmpA = cmpB = null; renderRec(); } next?.();
}
$('memList').onclick = e => { const b = e.target.closest('button'); if (b) setMem(b.dataset.id); };
$('memForm').onsubmit = async e => {
  e.preventDefault(); const name = $('memName').value.trim(); if (!name) return;
  const old = mem.find(m => m.name === name); if (old) return setMem(old.id);
  const m = { id: uid(), name, ht: 170, at: Date.now() };
  try { await write('members', s => s.put(m)); mem.push(m); setMem(m.id); } catch { $('memDlg').close(); alertBox('회원을 저장하지 못했습니다. 비공개 창이라면 일반 창에서 여세요.'); }
};
$('memBtn').onclick = openMem; $('recMem').onclick = openMem;
$('moreBtn').onclick = () => $('moreDlg').showModal();
function seg(id, get, set) {
  const d = () => $(id).querySelectorAll('button').forEach(b => b.setAttribute('aria-pressed', (b.dataset.v === '1') === get()));
  $(id).onclick = e => { const b = e.target.closest('button'); if (b) { set(b.dataset.v === '1'); d(); } }; d();
}
seg('segAct', () => active, v => { active = v; pref('active', v ? 1 : 0); });
seg('segSnd', () => sound, v => { sound = v; pref('sound', v ? 1 : 0); });

// ---------- 카메라 ----------
const vid = $('vid'), cv = $('cv'), cx = cv.getContext('2d');
let stream = null, facingMode = 'environment', lock = null, wasCam = false, opening = false;
async function startCam() {
  if (opening) return; opening = true; camErr = ''; saved = null; paused = false; stopSrc();
  try { ac ??= new AudioContext(); ac.resume(); } catch { }
  try {
    stream = await navigator.mediaDevices.getUserMedia({ video: { facingMode, width: { ideal: 1280 }, height: { ideal: 720 } }, audio: false });
    vid.srcObject = stream; await vid.play(); isFile = false; srcOn = true; $('stage').className = facingMode === 'user' ? 'mir' : '';
    stream.getVideoTracks()[0].onended = () => { stopSrc(); meter.reset(); camErr = '카메라가 꺼졌습니다. 다시 켜세요'; render(); };
    begin(); try { lock = await navigator.wakeLock?.request('screen'); } catch { }
  } catch (e) { stopSrc(); camErr = e.name === 'NotAllowedError' ? '카메라 권한이 막혀 있습니다. 주소창 왼쪽 아이콘에서 허용하세요' : '카메라를 열지 못했습니다. 다른 앱이 쓰고 있는지 확인하세요'; }
  opening = false; render();
}
function stopSrc() {
  srcOn = false; if (stream) { stream.getTracks().forEach(t => { t.onended = null; t.stop(); }); stream = null; }
  vid.pause(); vid.srcObject = null; if (vid.getAttribute('src')) { URL.revokeObjectURL(vid.src); vid.removeAttribute('src'); vid.load(); }
  lock?.release?.().catch(() => { }); lock = null; cx.clearRect(0, 0, cv.width, cv.height);
}
$('flipBtn').onclick = () => { facingMode = facingMode === 'user' ? 'environment' : 'user'; $('moreDlg').close(); startCam(); };
$('file').onchange = async e => {
  const f = e.target.files[0]; if (!f) return; $('moreDlg').close(); stopSrc(); vid.src = URL.createObjectURL(f); $('stage').className = '';
  try { await vid.play(); isFile = true; srcOn = true; paused = false; camErr = ''; saved = null; begin(); } catch { stopSrc(); camErr = '이 영상은 열 수 없습니다'; }
  e.target.value = ''; render();
};
vid.onended = () => {
  if (!isFile) return; if (meter.state !== 'seek') meter.finish(); stopSrc();
  const n = doneSides().length; camErr = n ? '' : '영상에서 팔을 올리는 옆모습을 찾지 못했습니다'; saved = n ? `${KO[doneSides()[0]]}을 쟀습니다` : null; render();
};
document.addEventListener('visibilitychange', () => {
  if (document.hidden) { if (stream) { stopSrc(); if (meter.state !== 'seek') meter.reset(); wasCam = true; } }
  else if (wasCam && $('records').hidden) { wasCam = false; startCam(); }
});
// 폰이 앞뒤로 기운 정도. 위·아래로 비스듬히 찍으면 각도가 달라집니다.
addEventListener('deviceorientation', e => {
  if (e.beta == null) return; const q = Math.PI / 180, up = Math.cos(e.beta * q) * Math.cos((e.gamma || 0) * q);
  pitch = Math.asin(Math.max(-1, Math.min(1, up))) / q; if (meter.state !== 'seek' && Math.abs(pitch) > 15) badPitch = true;
});

// ---------- 그리기: 실제 각도기처럼 투명판·고정자·이동자 ----------
function gonio(c, P, side, facing, flip, map, lw) {
  const s = IDX[side], A = map(P[s.sh]), H = map(P[s.hip]), E = map(P[s.el]), up = { x: A.x - H.x, y: A.y - H.y }, T = Math.hypot(up.x, up.y); if (T < 10) return;
  const col = css('--' + side), R = T * .46, base = Math.atan2(-up.y, -up.x), dir = flip ? facing : -facing, q = Math.PI / 180;
  const at = (deg, r) => { const a = base + dir * deg * q; return [A.x + Math.cos(a) * r, A.y + Math.sin(a) * r]; };
  const flex = geom(P, side, facing).flex; c.save();
  c.beginPath(); c.arc(A.x, A.y, R, base, base + dir * Math.PI, dir < 0); c.closePath(); c.fillStyle = 'rgba(255,255,255,.28)'; c.fill();
  if (flex > 0) { c.beginPath(); c.moveTo(A.x, A.y); c.arc(A.x, A.y, R, base, base + dir * flex * q, dir < 0); c.closePath(); c.globalAlpha = .45; c.fillStyle = col; c.fill(); c.globalAlpha = 1; }
  c.strokeStyle = '#fff';
  for (let d = 0; d <= 180; d += 10) { const L = d % 90 === 0 ? .26 : d % 30 === 0 ? .18 : .09; c.lineWidth = d % 30 === 0 ? lw * .8 : lw * .5; c.beginPath(); c.moveTo(...at(d, R)); c.lineTo(...at(d, R * (1 - L))); c.stroke(); }
  c.lineCap = 'round';
  const arm = (x, y, w, f) => { for (const [ww, ff] of [[w + lw, 'rgba(12,34,51,.55)'], [w, f]]) { c.lineWidth = ww; c.strokeStyle = ff; c.beginPath(); c.moveTo(A.x, A.y); c.lineTo(x, y); c.stroke(); } };
  arm(H.x, H.y, lw * 1.6, '#fff');
  const k = Math.max(1, R * 1.12 / (Math.hypot(E.x - A.x, E.y - A.y) || 1)); arm(A.x + (E.x - A.x) * k, A.y + (E.y - A.y) * k, lw * 2.2, col);
  for (const [r, f] of [[3, '#fff'], [1.2, css('--ink')]]) { c.beginPath(); c.arc(A.x, A.y, lw * r, 0, 7); c.fillStyle = f; c.fill(); }
  c.restore();
}
function draw(P) {
  const st = $('stage'), b = st.getBoundingClientRect(), d = Math.min(devicePixelRatio || 1, 2), W = rd(b.width * d), H = rd(b.height * d); if (cv.width !== W || cv.height !== H) { cv.width = W; cv.height = H; }
  cx.clearRect(0, 0, W, H); if (!P || !meter.side || meter.done[meter.side] || ['turn', 'hidden', 'nobody', 'done'].includes(code)) return;
  const vw = vid.videoWidth, vh = vid.videoHeight, mir = st.className === 'mir', k = Math.min(W / vw, H / vh), ox = (W - vw * k) / 2, oy = (H - vh * k) / 2;
  gonio(cx, P, meter.side, meter.facing, mir, p => ({ x: mir ? W - (p.x * k + ox) : p.x * k + ox, y: p.y * k + oy }), 2.4 * d);
}
let curP = null;
function grab() { // 사람 둘레만 잘라서 저장용 장면으로 남김
  const vw = vid.videoWidth, vh = vid.videoHeight, P = curP; if (!P || !vw) return null;
  const on = P.filter(p => p.v > .4), xs = on.map(p => p.x), ys = on.map(p => p.y); let x0 = Math.min(...xs), y0 = Math.min(...ys), w = Math.max(...xs) - x0, h = Math.max(...ys) - y0;
  const pad = Math.max(w, h) * .16; x0 -= pad; y0 -= pad; w += pad * 2; h += pad * 2; if (w / h < .75) { const n = h * .75; x0 -= (n - w) / 2; w = n; } else { const n = w / .75; y0 -= (n - h) / 2; h = n; }
  const c = document.createElement('canvas'), q = 480 / w, g = c.getContext('2d'); c.width = 480; c.height = 640; g.fillStyle = css('--ink'); g.fillRect(0, 0, 480, 640);
  try { g.drawImage(vid, -x0 * q, -y0 * q, vw * q, vh * q); } catch { return null; }
  gonio(g, P, meter.side, meter.facing, false, p => ({ x: (p.x - x0) * q, y: (p.y - y0) * q }), 2.6); return c;
}
function label(src, t) {
  const c = document.createElement('canvas'), g = c.getContext('2d'); c.width = src.width; c.height = src.height; g.drawImage(src, 0, 0); g.fillStyle = css('--ink'); g.fillRect(0, 0, c.width, 44);
  g.fillStyle = '#fff'; g.font = '600 24px "Pretendard Variable",sans-serif'; g.textBaseline = 'middle'; g.fillText(t, 14, 23); return c;
}

// ---------- 인식 ----------
let lastTs = -1, gen = 0, sm = null;
function feed(res, t) {
  if (paused) return;
  const L = res?.landmarks?.[0], w = vid.videoWidth, h = vid.videoHeight; let P = null;
  if (L) {
    P = L.map(p => ({ x: p.x * w, y: p.y * h, v: Math.min(p.visibility ?? 1, p.presence ?? 1) }));
    // 떨림 줄이기. 가려졌던 점은 옛 위치와 섞지 않습니다.
    if (sm) P = P.map((p, i) => sm[i].v >= CFG.vis && p.v >= CFG.vis ? { x: .6 * p.x + .4 * sm[i].x, y: .6 * p.y + .4 * sm[i].y, v: p.v } : p);
  }
  sm = curP = P; code = doneSides().length === 2 ? 'other' : meter.push(P, t).code; draw(P); render();
}
function begin() {
  if (meter.state !== 'seek') meter.reset(); sm = null; code = 'nobody'; const my = ++gen;
  const next = () => vid.requestVideoFrameCallback ? vid.requestVideoFrameCallback(step) : requestAnimationFrame(step);
  const step = () => {
    if (my !== gen || !srcOn) return; next(); if (!lm || vid.readyState < 2 || !vid.videoWidth) return;
    let ts = performance.now(); if (ts <= lastTs) ts = lastTs + 1; lastTs = ts; let r; try { r = lm.detectForVideo(vid, ts); } catch { return; } feed(r, ts);
  };
  next();
}
async function initModel() {
  try {
    const u = 'https://cdn.jsdelivr.net/npm/@mediapipe/tasks-vision@0.10.21', { PoseLandmarker, FilesetResolver } = await import(u + '/vision_bundle.mjs'), fs = await FilesetResolver.forVisionTasks(u + '/wasm');
    const mk = delegate => PoseLandmarker.createFromOptions(fs, { baseOptions: { modelAssetPath: 'https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_full/float16/1/pose_landmarker_full.task', delegate }, runningMode: 'VIDEO', numPoses: 1 });
    try { lm = await mk('GPU'); } catch { lm = await mk('CPU'); }
    // 첫 인식은 몇 초 걸려서, 카메라를 켜기 전에 한 번 돌려 둡니다.
    const c = document.createElement('canvas'); c.width = c.height = 256; c.getContext('2d').fillRect(0, 0, 256, 256); lastTs = performance.now(); try { lm.detectForVideo(c, lastTs); } catch { }
  } catch { modelErr = true; }
  render();
}

// ---------- 기록 ----------
let cmpS = 'R', cmpA = null, cmpB = null;
function showRec(on) {
  $('records').hidden = !on; $('measure').hidden = on;
  if (on) { if (stream) { stopSrc(); wasCam = true; } if (meter.state !== 'seek') meter.reset(); cmpA = cmpB = null; renderRec(); scrollTo(0, 0); }
  else if (wasCam) { wasCam = false; startCam(); } else render();
}
$('recBtn').onclick = () => showRec(true); $('backBtn').onclick = () => showRec(false);
const dstr = d => `${+d.slice(0, 4)}. ${+d.slice(5, 7)}. ${+d.slice(8)}`;
function chart() {
  const all = mine(), days = [...new Set(all.map(r => r.date))].slice(-8), x = i => days.length === 1 ? 190 : 52 + i * (280 / (days.length - 1)), y = v => 178 - Math.min(190, Math.max(0, v)) / 190 * 156;
  let g = [0, 90, 180].map(v => `<line x1="34" x2="352" y1="${y(v)}" y2="${y(v)}" stroke="var(--line)"/><text x="28" y="${y(v) + 4}" text-anchor="end">${v}</text>`).join('');
  days.forEach((d, i) => { if (days.length < 6 || i % 2 === (days.length - 1) % 2) g += `<text x="${x(i)}" y="202" text-anchor="middle">${+d.slice(5, 7)}.${+d.slice(8)}</text>`; });
  const ends = [];
  for (const s of ['L', 'R']) {
    const pts = days.map((d, i) => { const r = all.filter(r => r.date === d && r.testId === 'rsf' + s).at(-1); return r && [x(i), y(r.value), r.value]; }).filter(Boolean); if (!pts.length) continue;
    g += `<polyline points="${pts.map(p => p.slice(0, 2)).join(' ')}" fill="none" stroke="var(--${s})" stroke-width="3"/>` + pts.map(p => `<circle cx="${p[0]}" cy="${p[1]}" r="5" fill="var(--${s})"/>`).join(''); ends.push([s, pts.at(-1)]);
  }
  ends.sort((a, b) => a[1][1] - b[1][1]).forEach(([s, p], i) => g += `<text class="v" x="${p[0]}" y="${p[1] + (i === 0 ? -10 : 22)}" text-anchor="middle" style="fill:var(--${s})">${rd(p[2])}°</text>`);
  return `<svg class="chart" viewBox="0 0 360 210" role="img" aria-label="날짜별 어깨 굴곡 각도">${g}</svg>`;
}
function renderRec() {
  const m = member(), all = mine(); $('recMem').textContent = m ? '회원 바꾸기' : '회원 고르기';
  if (!m) { $('recBody').innerHTML = '<h1>기록</h1><p class="blank">회원을 고르면 지난 기록이 나옵니다.</p>'; return; }
  if (!all.length) { $('recBody').innerHTML = `<h1>${esc(m.name)} 님</h1><p class="blank">어깨 굴곡 기록이 아직 없습니다. 측정하고 저장하면 여기에 쌓입니다.</p>`; return; }
  if (!mine(cmpS).length) cmpS = OPP[cmpS];
  const l = mine(cmpS); if (!l.some(r => r.id === cmpA)) cmpA = l[0].id; if (!l.some(r => r.id === cmpB)) cmpB = l.at(-1).id;
  const opt = sel => l.map(r => `<option value="${esc(r.id)}" ${r.id === sel ? 'selected' : ''}>${dstr(r.date)} (${rd(r.value)}°)</option>`).join('');
  $('recBody').innerHTML = `<h1>${esc(m.name)} 님 어깨 굴곡</h1><div class="key"><span style="--c:var(--L)">왼쪽</span><span style="--c:var(--R)">오른쪽</span></div>${chart()}
  <h2>전후 비교</h2><div class="seg" id="cmpSeg">${['L', 'R'].map(s => `<button data-s="${s}" aria-pressed="${s === cmpS}" ${mine(s).length ? '' : 'disabled'}>${KO[s]}</button>`).join('')}</div>
  ${l.length > 1 ? `<div class="pick"><select id="selA" aria-label="이전 기록">${opt(cmpA)}</select><select id="selB" aria-label="이후 기록">${opt(cmpB)}</select></div><div id="cmpOut"></div><button class="wide" id="shareBtn">비교 사진 공유</button>` : '<p class="blank">한 번 더 재면 전후 사진을 나란히 볼 수 있습니다.</p>'}
  <h2>모든 기록</h2><div class="list">${[...all].reverse().map(r => { const s = r.testId.at(-1); return `<div><span>${dstr(r.date)} ${KO[s]}<small>${esc([r.pain ? '통증 있음' : '', r.memo].filter(Boolean).join(', '))}</small></span><b style="color:var(--${s})">${rd(r.value)}°</b><button data-del="${esc(r.id)}" aria-label="${dstr(r.date)} ${KO[s]} 기록 지우기">지우기</button></div>`; }).join('')}</div>`;
  if (l.length > 1) { drawCmp(); $('selA').onchange = e => { cmpA = e.target.value; drawCmp(); }; $('selB').onchange = e => { cmpB = e.target.value; drawCmp(); }; $('shareBtn').onclick = share; }
  $('cmpSeg').onclick = e => { const b = e.target.closest('button'); if (b) { cmpS = b.dataset.s; cmpA = cmpB = null; renderRec(); } };
}
const pair = () => [cmpA, cmpB].map(id => recs.find(r => r.id === id));
const photo = r => /^data:image\//.test(r.img || '');
function drawCmp() {
  const [a, b] = pair(), d = rd(b.value) - rd(a.value);
  const fig = (r, t) => `<figure>${photo(r) ? `<img src="${esc(r.img)}" alt="${t} 장면">` : '<div class="no">사진 없음</div>'}<figcaption style="color:var(--${cmpS})">${rd(r.value)}°<small>${t}, ${dstr(r.date)}${r.pain ? ', 통증 있음' : ''}</small></figcaption></figure>`;
  const mixed = (a.pose && b.pose && a.pose !== b.pose) || (a.active != null && b.active != null && a.active !== b.active) || !a.alg !== !b.alg;
  $('cmpOut').innerHTML = `<div class="ba">${fig(a, '이전')}${fig(b, '이후')}</div><p class="diff">${d ? `${Math.abs(d)}° ${d > 0 ? '늘었습니다' : '줄었습니다'}` : '변화가 없습니다'}<small>${mixed ? '재는 방법이나 자세가 달라 그대로 비교하기 어렵습니다.' : d && Math.abs(d) <= 10 ? '10° 안쪽 차이는 카메라 오차일 수 있습니다.' : ''}</small></p>`;
}
$('recBody').addEventListener('click', async e => {
  const b = e.target.closest('[data-del]'); if (!b) return; const r = recs.find(r => r.id === b.dataset.del);
  if (!await ask(`${dstr(r.date)} ${KO[r.testId.at(-1)]} ${rd(r.value)}° 기록을 지울까요? 되돌릴 수 없습니다.`, '지우기')) return;
  try { await write('recs', s => s.delete(r.id)); recs = recs.filter(x => x !== r); renderRec(); } catch { alertBox('기록을 지우지 못했습니다.'); }
});
async function share() {
  const ps = pair(), c = document.createElement('canvas'), g = c.getContext('2d'), F = '"Pretendard Variable",sans-serif'; c.width = 1080; c.height = 1040; g.fillStyle = '#fff'; g.fillRect(0, 0, 1080, 1040);
  g.fillStyle = css('--ink'); g.font = `700 46px ${F}`; g.fillText(`어깨 굴곡 ${KO[cmpS]}`, 40, 82);
  for (const [i, r] of ps.entries()) {
    const x = 40 + i * 510;
    if (photo(r)) { const im = new Image(); im.src = r.img; try { await im.decode(); const k = Math.max(490 / im.width, 653 / im.height), w = 490 / k, h = 653 / k; g.drawImage(im, (im.width - w) / 2, (im.height - h) / 2, w, h, x, 120, 490, 653); } catch { } }
    g.fillStyle = css('--' + cmpS); g.font = `600 104px ${css('--num')}`; g.fillText(`${rd(r.value)}°`, x, 890); g.fillStyle = css('--mute'); g.font = `500 32px ${F}`; g.fillText(`${i ? '이후' : '이전'}, ${dstr(r.date)}`, x, 940);
  }
  g.font = `500 26px ${F}`; g.fillText('카메라로 잰 추정값입니다', 40, 1004);
  const blob = await new Promise(r => c.toBlob(r, 'image/jpeg', .9)), file = new File([blob], `어깨굴곡-${KO[cmpS]}-${ps[1].date}.jpg`, { type: 'image/jpeg' });
  try { if (navigator.canShare?.({ files: [file] })) { await navigator.share({ files: [file] }); return; } } catch (e) { if (e.name === 'AbortError') return; }
  const u = document.createElement('a'); u.href = URL.createObjectURL(blob); u.download = file.name; u.click(); setTimeout(() => URL.revokeObjectURL(u.href), 9e3);
}

(async () => {
  try { await openDb(); } catch { db = null; camErr = '이 창에서는 기록을 저장할 수 없습니다. 일반 창에서 여세요'; }
  memId = pref('mem'); if (!member()) memId = null; render(); initModel();
  // 전에 카메라를 허용했다면 바로 켭니다.
  try { const p = await navigator.permissions.query({ name: 'camera' }); if (p.state === 'granted' && !srcOn) startCam(); } catch { }
})();
