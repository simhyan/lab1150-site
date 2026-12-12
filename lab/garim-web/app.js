'use strict';
// 가림 웹 시험판 — 브라우저 안에서만 동작 (영상은 외부로 전송되지 않음)
const $ = id => document.getElementById(id);
const ANALYZE_FPS = 8;          // 1초에 몇 장 얼굴을 찾을지
const IN = 640;                 // 얼굴 찾기 모델 입력 크기
const S = {};                   // 현재 영상 상태

const fmt = s => { s = Math.max(0, s); const m = Math.floor(s / 60); return m + ':' + String(Math.floor(s % 60)).padStart(2, '0'); };
const sec = ms => (ms / 1000).toFixed(1) + '초';
function warn(msg) { const w = $('warn'); w.textContent = msg; w.style.display = msg ? 'block' : 'none'; }

// ---------- 영상 열기 ----------
const drop = $('drop');
drop.onclick = () => $('file').click();
$('file').onchange = e => e.target.files[0] && openFile(e.target.files[0]);
drop.ondragover = e => { e.preventDefault(); drop.classList.add('on'); };
drop.ondragleave = () => drop.classList.remove('on');
drop.ondrop = e => { e.preventDefault(); drop.classList.remove('on'); e.dataTransfer.files[0] && openFile(e.dataTransfer.files[0]); };

function boxDescription(entry) {
  const box = entry.avcC || entry.hvcC || entry.vpcC || entry.av1C;
  if (!box) return undefined;
  const st = new DataStream(undefined, 0, DataStream.BIG_ENDIAN);
  box.write(st);
  return new Uint8Array(st.buffer, 8);
}
function aacDescription(entry) {
  try { return entry.esds.esd.descs[0].descs[0].data; } catch (e) { return undefined; }
}
function rotationOf(m) {
  if (!m) return 0;
  const a = m[0] / 65536, b = m[1] / 65536;
  const deg = Math.round(Math.atan2(b, a) * 180 / Math.PI);
  return ((deg % 360) + 360) % 360;
}

async function demux(file, onProg) {
  return new Promise((resolve, reject) => {
    const mp4 = MP4Box.createFile();
    const out = { v: [], a: [], info: null };
    let vId = -1, aId = -1;
    mp4.onError = e => reject(new Error('영상 파일을 읽지 못했습니다: ' + e));
    mp4.onReady = info => {
      out.info = info;
      const vt = info.videoTracks[0];
      if (!vt) { reject(new Error('영상 트랙이 없습니다.')); return; }
      vId = vt.id;
      const ventry = mp4.getTrackById(vt.id).mdia.minf.stbl.stsd.entries[0];
      out.video = { codec: vt.codec, w: vt.track_width || vt.video.width, h: vt.track_height || vt.video.height,
        cw: vt.video.width, ch: vt.video.height, desc: boxDescription(ventry), rot: rotationOf(vt.matrix),
        timescale: vt.timescale, nb: vt.nb_samples, dur: vt.duration / vt.timescale };
      mp4.setExtractionOptions(vt.id, null, { nbSamples: 500 });
      const at = info.audioTracks[0];
      if (at && /^mp4a/.test(at.codec)) {
        aId = at.id;
        const aentry = mp4.getTrackById(at.id).mdia.minf.stbl.stsd.entries[0];
        out.audio = { codec: at.codec, ch: at.audio.channel_count, rate: at.audio.sample_rate, desc: aacDescription(aentry) };
        mp4.setExtractionOptions(at.id, null, { nbSamples: 500 });
      } else if (at) out.audioSkipped = at.codec;
      mp4.start();
    };
    mp4.onSamples = (id, user, samples) => {
      const dst = id === vId ? out.v : out.a;
      for (const s of samples) dst.push({ data: s.data, key: s.is_sync, t: 1e6 * s.cts / s.timescale, d: 1e6 * s.duration / s.timescale });
      mp4.releaseUsedSamples(id, samples[samples.length - 1].number + 1);
    };
    (async () => {
      const CH = 8 << 20;
      for (let off = 0; off < file.size; off += CH) {
        const buf = await file.slice(off, off + CH).arrayBuffer();
        buf.fileStart = off;
        mp4.appendBuffer(buf);
        onProg && onProg(Math.min(1, (off + CH) / file.size));
      }
      mp4.flush();
      if (!out.info) { reject(new Error('mp4/mov 형식이 아니거나 읽을 수 없는 영상입니다.')); return; }
      out.v.sort((x, y) => x.t - y.t);
      resolve(out);
    })().catch(reject);
  });
}

async function openFile(file) {
  warn('');
  resetUI();
  S.file = file; S.name = file.name.replace(/\.[^.]+$/, '');
  $('info').textContent = '영상을 읽는 중…';
  if (!('VideoDecoder' in window) || !('VideoEncoder' in window)) { warn('이 브라우저는 지원하지 않습니다. Chrome 또는 Edge 최신판으로 열어 주세요.'); return; }
  try {
    const t0 = performance.now();
    const d = await demux(file, p => $('info').textContent = '영상을 읽는 중… ' + Math.round(p * 100) + '%');
    Object.assign(S, d);
    const v = S.video;
    S.decCfg = { codec: v.codec, codedWidth: v.cw, codedHeight: v.ch, description: v.desc };
    const sup = await VideoDecoder.isConfigSupported(S.decCfg).catch(() => ({ supported: false }));
    if (!sup.supported) {
      const hevc = /^(hvc1|hev1)/.test(v.codec);
      warn(hevc ? '이 영상은 HEVC(H.265) 형식인데, 이 컴퓨터의 브라우저가 열지 못합니다. 휴대폰 카메라 설정에서 "고효율 동영상"을 끄고 찍은 영상으로 해 보세요.' : '이 영상 형식(' + v.codec + ')은 이 브라우저에서 열 수 없습니다.');
      return;
    }
    const swap = v.rot === 90 || v.rot === 270;
    S.W = (swap ? v.ch : v.cw) & ~1; S.H = (swap ? v.cw : v.ch) & ~1;
    S.dur = v.dur || (S.v.length ? (S.v[S.v.length - 1].t + S.v[S.v.length - 1].d) / 1e6 : 0);
    $('info').innerHTML = `${S.W}×${S.H} · ${fmt(S.dur)} · ${v.codec}${S.audio ? ' · 소리 있음' : (S.audioSkipped ? ' · 소리 형식 미지원(소리 없이 저장)' : ' · 소리 없음')} <span class="small">(읽기 ${sec(performance.now() - t0)})</span>`;
    await grabFirstFrame();
    $('find').disabled = false;
  } catch (e) { console.error(e); warn(e.message || String(e)); $('info').textContent = ''; }
}

function resetUI() {
  for (const k of Object.keys(S)) delete S[k];
  $('find').disabled = true; $('save').disabled = true; $('allOn').disabled = true; $('allOff').disabled = true;
  $('people').innerHTML = ''; $('findBar').style.width = '0'; $('saveBar').style.width = '0';
  $('findStat').textContent = ''; $('saveStat').textContent = ''; $('dlBox').innerHTML = '';
  $('seek').disabled = true; $('seek').value = 0;
}

// ---------- 디코딩 공통 ----------
// 프레임을 하나씩 onFrame(frame)에 넘김 (onFrame이 frame.close() 책임)
async function decodeAll(onFrame, onProg) {
  const frames = []; let err = null, done = false, wake = null;
  const poke = () => { if (wake) { const w = wake; wake = null; w(); } };
  const dec = new VideoDecoder({ output: f => { frames.push(f); poke(); }, error: e => { err = e; poke(); } });
  dec.configure(S.decCfg);
  dec.addEventListener && dec.addEventListener('dequeue', poke);
  const smp = S.v; let i = 0, flushed = false;
  while (true) {
    if (err) throw err;
    while (i < smp.length && dec.decodeQueueSize < 6 && frames.length < 4) {
      const s = smp[i++];
      dec.decode(new EncodedVideoChunk({ type: s.key ? 'key' : 'delta', timestamp: s.t, duration: s.d, data: s.data }));
    }
    if (i >= smp.length && !flushed) { flushed = true; dec.flush().then(() => { done = true; poke(); }, e => { err = e; poke(); }); }
    if (frames.length) { const f = frames.shift(); await onFrame(f); onProg && onProg(i / smp.length); continue; }
    if (done) break;
    await new Promise(r => { wake = r; setTimeout(poke, 30); });
  }
  dec.close();
}

// 회전을 반영해 frame을 ctx에 (w,h) 크기로 그림
function drawUpright(ctx, frame, w, h) {
  const r = S.video.rot;
  ctx.save();
  if (r === 90) { ctx.translate(w, 0); ctx.rotate(Math.PI / 2); ctx.drawImage(frame, 0, 0, h, w); }
  else if (r === 180) { ctx.translate(w, h); ctx.rotate(Math.PI); ctx.drawImage(frame, 0, 0, w, h); }
  else if (r === 270) { ctx.translate(0, h); ctx.rotate(-Math.PI / 2); ctx.drawImage(frame, 0, 0, h, w); }
  else ctx.drawImage(frame, 0, 0, w, h);
  ctx.restore();
}

async function grabFirstFrame() {
  const view = $('view');
  const k = Math.min(1, 960 / Math.max(S.W, S.H));
  view.width = Math.round(S.W * k); view.height = Math.round(S.H * k);
  const dec = new VideoDecoder({ output: f => { drawUpright(view.getContext('2d'), f, view.width, view.height); f.close(); }, error: () => {} });
  dec.configure(S.decCfg);
  for (let i = 0; i < Math.min(S.v.length, 40); i++) {
    const s = S.v[i];
    if (i > 0 && s.key) break;
    dec.decode(new EncodedVideoChunk({ type: i === 0 ? 'key' : 'delta', timestamp: s.t, duration: s.d, data: s.data }));
  }
  await dec.flush().catch(() => {}); dec.close();
  $('empty').style.display = 'none';
}

// ---------- 얼굴 찾기 모델 ----------
let session = null;
async function getSession() {
  if (session) return session;
  ort.env.wasm.wasmPaths = new URL('vendor/', location.href).href;
  ort.env.wasm.numThreads = self.crossOriginIsolated ? Math.min(8, navigator.hardwareConcurrency || 4) : 1;
  session = await ort.InferenceSession.create('vendor/yunet.onnx', { executionProviders: ['wasm'], graphOptimizationLevel: 'all' });
  return session;
}

const inCan = new OffscreenCanvas(IN, IN);
const inCtx = inCan.getContext('2d', { willReadFrequently: true });
const inBuf = new Float32Array(3 * IN * IN);

// 작은 캔버스(sc)에 그려진 영상(sw×sh)에서 얼굴 찾기 → sc 좌표
async function detect(sc, sw, sh) {
  inCtx.fillStyle = '#000'; inCtx.fillRect(0, 0, IN, IN);
  inCtx.drawImage(sc, 0, 0, sw, sh, 0, 0, sw, sh);
  const px = inCtx.getImageData(0, 0, IN, IN).data;
  const N = IN * IN;
  for (let i = 0, j = 0; i < N; i++, j += 4) { inBuf[i] = px[j + 2]; inBuf[N + i] = px[j + 1]; inBuf[2 * N + i] = px[j]; }
  const out = await session.run({ input: new ort.Tensor('float32', inBuf, [1, 3, IN, IN]) });
  const res = [];
  for (const s of [8, 16, 32]) {
    const cols = IN / s, cls = out['cls_' + s].data, obj = out['obj_' + s].data, bb = out['bbox_' + s].data, kp = out['kps_' + s].data;
    for (let i = 0; i < cls.length; i++) {
      const sc2 = Math.sqrt(Math.min(1, Math.max(0, cls[i])) * Math.min(1, Math.max(0, obj[i])));
      if (sc2 < 0.5) continue;
      const r = Math.floor(i / cols), c = i % cols;
      const cx = (c + bb[i * 4]) * s, cy = (r + bb[i * 4 + 1]) * s, w = Math.exp(bb[i * 4 + 2]) * s, h = Math.exp(bb[i * 4 + 3]) * s;
      if (w < 8) continue;
      const ex1 = (kp[i * 10] + c) * s, ey1 = (kp[i * 10 + 1] + r) * s, ex2 = (kp[i * 10 + 2] + c) * s, ey2 = (kp[i * 10 + 3] + r) * s;
      let ang = Math.atan2(ey2 - ey1, ex2 - ex1);
      if (Math.abs(ang) > Math.PI / 2) ang += ang > 0 ? -Math.PI : Math.PI;
      res.push({ cx, cy, w, h, s: sc2, ang });
    }
  }
  res.sort((a, b) => b.s - a.s);
  const keep = [];
  for (const d of res) {
    if (keep.length >= 40) break;
    if (keep.every(k => iou(k, d) < 0.3)) keep.push(d);
  }
  return keep;
}
function iou(a, b) {
  const x1 = Math.max(a.cx - a.w / 2, b.cx - b.w / 2), y1 = Math.max(a.cy - a.h / 2, b.cy - b.h / 2);
  const x2 = Math.min(a.cx + a.w / 2, b.cx + b.w / 2), y2 = Math.min(a.cy + a.h / 2, b.cy + b.h / 2);
  const i = Math.max(0, x2 - x1) * Math.max(0, y2 - y1);
  return i / (a.w * a.h + b.w * b.h - i);
}

// ---------- 2. 얼굴 찾기 ----------
$('find').onclick = async () => {
  $('find').disabled = true; $('save').disabled = true; $('dlBox').innerHTML = '';
  $('findStat').textContent = '준비 중…';
  try {
    await getSession();
    const k = Math.min(1, IN / Math.max(S.W, S.H));
    const sw = Math.round(S.W * k), sh = Math.round(S.H * k);
    const sc = new OffscreenCanvas(sw, sh); const sctx = sc.getContext('2d');
    const tracks = []; let nextT = -1, n = 0;
    const pk = 320 / Math.max(sw, sh); S.previews = [];
    const t0 = performance.now();
    await decodeAll(async f => {
      const t = f.timestamp / 1e6;
      if (t + 1e-3 >= nextT) {
        nextT = (nextT < 0 ? t : nextT) + 1 / ANALYZE_FPS;
        drawUpright(sctx, f, sw, sh); f.close();
        const dets = await detect(sc, sw, sh); n++;
        track(tracks, dets.map(d => ({ t, cx: d.cx / k, cy: d.cy / k, w: d.w / k, h: d.h / k, s: d.s, ang: d.ang })), sc, k);
        if (!S.previews.length || t - S.previews[S.previews.length - 1].t >= 0.5) {
          const pc = new OffscreenCanvas(Math.round(sw * pk), Math.round(sh * pk));
          pc.getContext('2d').drawImage(sc, 0, 0, pc.width, pc.height);
          S.previews.push({ t, bmp: pc.transferToImageBitmap() });
        }
      } else f.close();
    }, p => {
      $('findBar').style.width = (p * 100).toFixed(1) + '%';
      const el = performance.now() - t0;
      $('findStat').innerHTML = `찾는 중 ${Math.round(p * 100)}% · <span class="time">${sec(el)}</span>`;
    });
    S.tracks = finishTracks(tracks);
    S.findMs = performance.now() - t0;
    $('findBar').style.width = '100%';
    $('findStat').innerHTML = `끝 · 걸린 시간 <span class="time">${sec(S.findMs)}</span> (영상 ${fmt(S.dur)}, ${n}장 확인, ${self.crossOriginIsolated ? '여러 코어' : '단일 코어'}) · 사람 ${S.tracks.length}명`;
    showPeople();
    const sk = $('seek'); sk.max = S.previews.length - 1; sk.disabled = false; sk.value = 0; drawPreview();
    $('save').disabled = S.tracks.length === 0;
    if (!S.tracks.length) $('findStat').innerHTML += '<br>얼굴을 찾지 못했습니다.';
  } catch (e) { console.error(e); warn('얼굴 찾기 중 문제가 생겼습니다: ' + (e.message || e)); }
  $('find').disabled = false;
};

// 앞 프레임과 이어 붙여 같은 사람으로 묶기
function track(tracks, dets, sc, k) {
  const t = dets.length ? dets[0].t : 0;
  const live = tracks.filter(tr => t - tr.d[tr.d.length - 1].t <= 1.0);
  const pairs = [];
  for (const tr of live) {
    const L = tr.d[tr.d.length - 1];
    dets.forEach((d, j) => {
      const dist = Math.hypot(d.cx - L.cx, d.cy - L.cy) / Math.max(L.w, d.w);
      const ratio = d.w / L.w;
      if (dist < 0.9 && ratio > 0.5 && ratio < 2) pairs.push({ tr, j, dist });
    });
  }
  pairs.sort((a, b) => a.dist - b.dist);
  const usedT = new Set(), usedD = new Set();
  for (const p of pairs) {
    if (usedT.has(p.tr) || usedD.has(p.j)) continue;
    usedT.add(p.tr); usedD.add(p.j); p.tr.d.push(dets[p.j]); thumb(p.tr, dets[p.j], sc, k);
  }
  dets.forEach((d, j) => {
    if (usedD.has(j) || d.s < 0.6) return;
    const tr = { id: tracks.length, d: [d], best: 0, on: true }; tracks.push(tr); thumb(tr, d, sc, k);
  });
}
function thumb(tr, d, sc, k) {
  const q = d.s * Math.min(1, d.w * k / 60);
  if (q <= tr.best) return;
  tr.best = q;
  const s = Math.max(d.w, d.h) * 1.5 * k, c = tr.thumbC || (tr.thumbC = new OffscreenCanvas(96, 96));
  const x = c.getContext('2d'); x.fillStyle = '#000'; x.fillRect(0, 0, 96, 96);
  x.drawImage(sc, d.cx * k - s / 2, d.cy * k - s / 2, s, s, 0, 0, 96, 96);
}
function finishTracks(tracks) {
  let ts = tracks.filter(tr => tr.d.length >= 3 || (tr.d.length >= 2 && tr.best > 0.7));
  // 잠깐 놓쳤다가 다시 잡힌 같은 사람 합치기
  ts.sort((a, b) => a.d[0].t - b.d[0].t);
  const out = [];
  for (const tr of ts) {
    const F = tr.d[0];
    const prev = out.find(o => { const L = o.d[o.d.length - 1]; const gap = F.t - L.t;
      return gap > 0 && gap < 2.0 && Math.hypot(F.cx - L.cx, F.cy - L.cy) / Math.max(L.w, F.w) < 1.2; });
    if (prev) { prev.d.push(...tr.d); if (tr.best > prev.best) { prev.best = tr.best; prev.thumbC = tr.thumbC; } }
    else out.push(tr);
  }
  out.forEach((tr, i) => tr.id = i + 1);
  return out;
}

// 시간 t에서 이 사람 얼굴 위치 (없으면 null)
function at(tr, t) {
  const d = tr.d, n = d.length;
  if (t < d[0].t - 0.3 || t > d[n - 1].t + 0.3) return null;
  let lo = 0, hi = n - 1;
  while (lo < hi) { const m = (lo + hi + 1) >> 1; if (d[m].t <= t) lo = m; else hi = m - 1; }
  const a = d[lo], b = d[Math.min(n - 1, lo + 1)];
  if (t <= a.t || a === b) return Math.abs(t - a.t) <= 0.3 || t < a.t ? a : null;
  const gap = b.t - a.t;
  if (gap > 1.5) return (t - a.t <= 0.3) ? a : (b.t - t <= 0.3 ? b : null);
  const u = (t - a.t) / gap, L = (p, q) => p + (q - p) * u;
  return { cx: L(a.cx, b.cx), cy: L(a.cy, b.cy), w: L(a.w, b.w), h: L(a.h, b.h), ang: L(a.ang, b.ang) };
}

function showPeople() {
  const box = $('people'); box.innerHTML = '';
  for (const tr of S.tracks) {
    const el = document.createElement('div'); el.className = 'p';
    const img = document.createElement('img');
    tr.thumbC.convertToBlob({ type: 'image/jpeg', quality: 0.85 }).then(b => img.src = URL.createObjectURL(b));
    const sp = document.createElement('span'); sp.textContent = tr.id;
    el.append(img, sp);
    el.onclick = () => { tr.on = !tr.on; el.classList.toggle('off', !tr.on); drawPreview(); };
    tr.el = el; box.append(el);
  }
  $('allOn').disabled = $('allOff').disabled = false;
}
$('allOn').onclick = () => { S.tracks.forEach(tr => { tr.on = true; tr.el.classList.remove('off'); }); drawPreview(); };
$('allOff').onclick = () => { S.tracks.forEach(tr => { tr.on = false; tr.el.classList.add('off'); }); drawPreview(); };
$('str').oninput = () => { $('strV').textContent = $('str').value; drawPreview(); };
$('seek').oninput = drawPreview;

// ---------- 블러 그리기 ----------
const sigmaFrac = v => 0.004 + 0.0022 * v;
let grain = null;
function grainCanvas() {
  if (grain) return grain;
  grain = new OffscreenCanvas(256, 256);
  const g = grain.getContext('2d'), im = g.createImageData(256, 256);
  for (let i = 0; i < im.data.length; i += 4) { const v = Math.random() * 255; im.data[i] = im.data[i + 1] = im.data[i + 2] = v; im.data[i + 3] = 255; }
  g.putImageData(im, 0, 0);
  return grain;
}
// ctx(w×h, 원본 대비 배율 k)에 이미 그려진 장면 위에 시간 t의 얼굴 블러를 얹음
function applyBlur(ctx, src, w, h, k, t, work) {
  const faces = [];
  for (const tr of S.tracks) { if (!tr.on) continue; const p = at(tr, t); if (p) faces.push(p); }
  if (!faces.length) return;
  const m = work.getContext('2d');
  m.globalCompositeOperation = 'source-over'; m.filter = 'none'; m.clearRect(0, 0, w, h);
  const feather = Math.max(1, w / 90);
  m.filter = `blur(${feather.toFixed(1)}px)`; m.fillStyle = '#fff';
  for (const f of faces) {
    m.beginPath();
    m.ellipse(f.cx * k, f.cy * k, f.w * k * 0.62, f.h * k * 0.66, f.ang || 0, 0, Math.PI * 2);
    m.fill();
  }
  const sig = Math.max(1.5, w * sigmaFrac(+$('str').value));
  m.globalCompositeOperation = 'source-in';
  m.filter = `blur(${sig.toFixed(1)}px)`;
  m.drawImage(src, 0, 0, w, h);
  m.filter = 'none';
  m.globalCompositeOperation = 'source-atop';
  m.fillStyle = 'rgba(255,255,255,0.16)'; m.fillRect(0, 0, w, h);
  m.globalAlpha = 0.05; m.fillStyle = m.createPattern(grainCanvas(), 'repeat'); m.fillRect(0, 0, w, h); m.globalAlpha = 1;
  m.globalCompositeOperation = 'source-over';
  ctx.drawImage(work, 0, 0);
}

let prevWork = null;
function drawPreview() {
  if (!S.previews || !S.previews.length) return;
  const i = +$('seek').value, p = S.previews[i];
  $('seekT').textContent = fmt(p.t);
  const view = $('view'); const ctx = view.getContext('2d');
  ctx.drawImage(p.bmp, 0, 0, view.width, view.height);
  if (!prevWork || prevWork.width !== view.width || prevWork.height !== view.height) prevWork = new OffscreenCanvas(view.width, view.height);
  const src = new OffscreenCanvas(view.width, view.height); src.getContext('2d').drawImage(p.bmp, 0, 0, view.width, view.height);
  applyBlur(ctx, src, view.width, view.height, view.width / S.W, p.t, prevWork);
}

// ---------- 4. 저장 ----------
async function pickEncoder(w, h, fps) {
  const br = Math.round(Math.min(20e6, Math.max(2e6, w * h * fps * 0.12)));
  const tries = [['avc', 'avc1.640033'], ['avc', 'avc1.4d0033'], ['avc', 'avc1.42e033'], ['avc', 'avc1.640034'], ['vp9', 'vp09.00.51.08']];
  for (const hw of ['prefer-hardware', 'no-preference']) for (const [kind, codec] of tries) {
    const cfg = { codec, width: w, height: h, bitrate: br, framerate: fps, hardwareAcceleration: hw, latencyMode: 'quality' };
    if (kind === 'avc') cfg.avc = { format: 'avc' };
    const r = await VideoEncoder.isConfigSupported(cfg).catch(() => ({ supported: false }));
    if (r.supported) return { kind, cfg };
  }
  return null;
}

$('save').onclick = async () => {
  $('save').disabled = true; $('find').disabled = true; $('dlBox').innerHTML = '';
  const w = S.W, h = S.H;
  const fps = Math.min(60, Math.max(1, Math.round(S.v.length / Math.max(0.1, S.dur))));
  try {
    const enc = await pickEncoder(w, h, fps);
    if (!enc) throw new Error('이 컴퓨터에서 영상 저장(인코딩)을 지원하지 않습니다.');
    const muxer = new Mp4Muxer.Muxer({
      target: new Mp4Muxer.ArrayBufferTarget(),
      video: { codec: enc.kind, width: w, height: h },
      audio: S.audio ? { codec: 'aac', numberOfChannels: S.audio.ch, sampleRate: S.audio.rate } : undefined,
      fastStart: 'in-memory', firstTimestampBehavior: 'offset'
    });
    let encErr = null;
    const encoder = new VideoEncoder({ output: (c, meta) => muxer.addVideoChunk(c, meta), error: e => encErr = e });
    encoder.configure(enc.cfg);
    const main = new OffscreenCanvas(w, h), mctx = main.getContext('2d');
    const src = new OffscreenCanvas(w, h), sctx = src.getContext('2d');
    const work = new OffscreenCanvas(w, h);
    let n = 0, lastKey = -1e9;
    const t0 = performance.now();
    await decodeAll(async f => {
      if (encErr) { f.close(); throw encErr; }
      const ts = f.timestamp, dur = f.duration || Math.round(1e6 / fps);
      drawUpright(sctx, f, w, h); f.close();
      mctx.drawImage(src, 0, 0);
      applyBlur(mctx, src, w, h, 1, ts / 1e6, work);
      const vf = new VideoFrame(main, { timestamp: ts, duration: dur });
      const key = ts - lastKey >= 2e6; if (key) lastKey = ts;
      while (encoder.encodeQueueSize > 4) await new Promise(r => setTimeout(r, 5));
      encoder.encode(vf, { keyFrame: key }); vf.close(); n++;
    }, p => {
      $('saveBar').style.width = (p * 100).toFixed(1) + '%';
      $('saveStat').innerHTML = `저장 중 ${Math.round(p * 100)}% · <span class="time">${sec(performance.now() - t0)}</span>`;
    });
    await encoder.flush(); encoder.close();
    if (encErr) throw encErr;
    if (S.audio && S.a.length) {
      const meta = { decoderConfig: { codec: S.audio.codec, numberOfChannels: S.audio.ch, sampleRate: S.audio.rate, description: S.audio.desc } };
      S.a.forEach((s, i) => muxer.addAudioChunkRaw(s.data, 'key', s.t, s.d, i === 0 ? meta : undefined));
    }
    muxer.finalize();
    const blob = new Blob([muxer.target.buffer], { type: 'video/mp4' });
    const ms = performance.now() - t0;
    $('saveBar').style.width = '100%';
    $('saveStat').innerHTML = `끝 · 걸린 시간 <span class="time">${sec(ms)}</span> (${n}프레임, ${(blob.size / 1048576).toFixed(1)}MB${enc.kind === 'vp9' ? ', VP9' : ''})`;
    const a = document.createElement('a'); a.className = 'dl';
    a.href = URL.createObjectURL(blob); a.download = '가림_' + S.name + '.mp4'; a.textContent = '저장한 영상 내려받기';
    $('dlBox').append(a);
    if (S.findMs) $('dlBox').insertAdjacentHTML('beforeend', `<div class="small" style="margin-top:8px">합계: 얼굴 찾기 ${sec(S.findMs)} + 저장 ${sec(ms)}</div>`);
  } catch (e) { console.error(e); warn('저장 중 문제가 생겼습니다: ' + (e.message || e)); }
  $('save').disabled = false; $('find').disabled = false;
};
