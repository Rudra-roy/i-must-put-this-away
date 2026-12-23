'use strict';
/* I Must Put This Away: engine. Everything the staging in beats.js can ask for.
   The clock is the text. Sound and voice are layers on top: every beat works with no audio at all. */
const Q = new URLSearchParams(location.search), $ = id => document.getElementById(id);
const SPEED = +Q.get('speed') || 1, AUTO = Q.has('auto');           // for testing and video capture
const CALM = Q.has('calm') || matchMedia('(prefers-reduced-motion: reduce)').matches;
const IMG = '../assets/img/', SND = '../assets/audio/', VER = new URL(document.currentScript.src).search; // ?v=… is added when the site is published, so a browser never mixes old and new files
const wait = ms => new Promise(r => setTimeout(r, ms / SPEED));
const now = () => performance.now() * SPEED;
const EASE = { lin: t => t, in: t => t * t * t, out: t => 1 - (1 - t) ** 3, io: t => t < .5 ? 4 * t ** 3 : 1 - (2 - 2 * t) ** 3 / 2,
  settle: t => 1 - Math.exp(-6 * t) * Math.cos(7.2 * t) * (1 - t) };
const stage = $('stage'), root = '../';
function fit() { const k = Math.min(innerWidth / 1920, innerHeight / 1080); stage.style.transform = `scale(${k}) translate(-50%,-50%)`; }
addEventListener('resize', fit); fit();
function seeded(s) { return () => (s = Math.imul(s ^ s >>> 15, 1 | s) + 0x6D2B79F5 | 0, ((s ^ s >>> 14) >>> 0) / 4294967296); }
const rnd = seeded(1892);

/* ---------- pictures ---------- */
const _draw = CanvasRenderingContext2D.prototype.drawImage;   // an absent or half-loaded picture is skipped, never an error
CanvasRenderingContext2D.prototype.drawImage = function (im, ...a) { if (im instanceof HTMLImageElement ? im.naturalWidth : im.width) _draw.call(this, im, ...a); };
const pics = {}; let nPics = 0;
const small = document.createElement('canvas'); small.width = 240; small.height = 135; const sx = small.getContext('2d', { willReadFrequently: true });
function bound(im) { // most full-frame layers are mostly empty: remember the part that is not
  if (im.naturalWidth !== 1920 || im.naturalHeight !== 1080) return; sx.clearRect(0, 0, 240, 135); sx.drawImage(im, 0, 0, 240, 135); const d = sx.getImageData(0, 0, 240, 135).data; let a = 240, b = 135, c = -1, e = -1;
  for (let i = 3, n = 0; i < d.length; i += 4, n++) if (d[i]) { const x = n % 240, y = n / 240 | 0; if (x < a) a = x; if (x > c) c = x; if (y < b) b = y; if (y > e) e = y; }
  im.box = c < 0 ? [0, 0, 1, 1] : [Math.max(0, a - 1) * 8, Math.max(0, b - 1) * 8, Math.min(240, c + 2) * 8, Math.min(135, e + 2) * 8];
}
function pic(name) {
  if (!pics[name]) { const im = pics[name] = new Image(); im.ready = new Promise(r => { im.onload = () => { bound(im); nPics++; r(); }; let tries = 0; im.onerror = () => { if (++tries < 3) return setTimeout(() => im.src = IMG + name + '.webp', 1500); im.bad = true; console.warn('missing picture', name); r(); }; }); im.src = IMG + name + '.webp'; }
  return pics[name];
}
const load = names => Promise.all(names.map(n => pic(n).ready));

/* ---------- moving numbers ---------- */
const moving = new Set();
function to(obj, props, ms = 600, ease = 'io') {
  const from = {}, t0 = now(); for (const k in props) from[k] = obj[k] ?? 0;
  for (const m of moving) if (m.obj === obj) for (const k in props) delete m.props[k];
  if (ms <= 0) { Object.assign(obj, props); return Promise.resolve(); }
  return new Promise(done => moving.add({ obj, props: { ...props }, from, t0, ms, ease: EASE[ease], done }));
}
function step() {
  const t = now();
  for (const m of moving) { const u = Math.min(1, (t - m.t0) / m.ms); for (const k in m.props) m.obj[k] = m.from[k] + (m.props[k] - m.from[k]) * m.ease(u); if (u >= 1) { moving.delete(m); m.done(); } }
}

/* ---------- the room ---------- */
const W = 1920, H = 1080, cx = $('scene').getContext('2d'), ox = $('over').getContext('2d', { willReadFrequently: true }), tx = $('top').getContext('2d');
const canvas = (w = W, h = H) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; };
const wallC = canvas(), wx = wallC.getContext('2d'), tornC = canvas(), rx = tornC.getContext('2d'), edgeC = canvas(), ex = edgeC.getContext('2d');
// Every full-frame layer has an opacity. Order here is draw order.
const WALL = ['wp_second', 'wp_replay_1', 'wp_replay_2', 'wp_replay_3', 'wp_eyes', 'wp_pupils', 'wp_fig2', 'wp_fig_back', 'wp_fig_head', 'wp_fig_push', 'women', 'wp_bars', 'wp_fig_hands', 'trace_1', 'trace_3', 'patches'];
const L = {}; // name -> {a, x, y, clip0, clip1}
const lay = n => L[n] ??= { a: 0, x: 0, y: 0, c0: 0, c1: 1 };
[...WALL, 'mark', 'mark_dark', 'rings', 'flap', 'flap_open', 'shadow_bars', 'light_moon', 'room', 'washstand', 'bed', 'ink_window', 'ink_rings', 'ink_brackets', 'door_open', 'doorlight', 'light_day', 'rain', 'scraps'].forEach(lay);
const S = { boil: true, tint: [255, 255, 255], bars: [], shake: 0, wallShake: 0, women: 0, womenFast: 0, barList: { x: [], w: 90 }, replay: false, dark: 0, quake: 0 };
const props = {};   // loose cut-outs: name -> {img,x,y,s,r,a,flip,clip:[x,y,w,h],front}
const prop = (id, o) => props[id] = Object.assign(props[id] || { x: 0, y: 0, s: 1, sy: 1, r: 0, a: 1 }, o);
const womenAt = Array.from({ length: 22 }, (_, i) => { const row = i % 4; return { x: 500 + ((i * 397) % 1060), y: [205, 340, 480, 640][row] + rnd() * 34, s: .3 + rnd() * .26, f: rnd() < .5 ? -1 : 1, p: Math.floor(rnd() * 12), k: rnd() * .7 + .5, v: 0 }; }).sort((a, b) => a.y - b.y);
let tick12 = 0, boilI = 0;
const boiled = n => { const p = pic(n + '_' + 'ab'[boilI % 2]); return p; };

function sprite(c, img, f, fw, fh, x, y, s, flip = 1, r = 0, a = 1) {
  if (!img.naturalWidth) return;
  c.save(); c.globalAlpha *= a; c.translate(x, y); c.rotate(r); c.scale(s * flip, s); c.drawImage(img, f * fw, 0, fw, fh, -fw / 2, -fh * .967, fw, fh); c.restore();
}
function full(c, n, img = pic(n)) {
  const l = L[n]; if (!l || l.a <= .003 || !img.naturalWidth) return;
  c.globalAlpha = Math.min(1, l.a); const b = img.box || [0, 0, W, H], x0 = Math.max(b[0], l.c0 * W), x1 = Math.min(b[2], l.c1 * W), h = b[3] - b[1];
  if (x1 - x0 > 0) c.drawImage(img, x0, b[1], x1 - x0, h, x0 + l.x, b[1] + l.y, x1 - x0, h); c.globalAlpha = 1;
}
let inkWomen = null; // creep sheet recoloured to the pattern's own shade
function tintSheet() { const s = pic('creep'); inkWomen = canvas(s.naturalWidth || 1, s.naturalHeight || 1); const c = inkWomen.getContext('2d'); if (!s.naturalWidth) return; c.drawImage(s, 0, 0); c.globalCompositeOperation = 'source-in'; c.fillStyle = '#6f6119'; c.fillRect(0, 0, inkWomen.width, inkWomen.height); inkWomen.naturalWidth = inkWomen.width; }

function drawWall(c) {
  c.globalAlpha = 1; c.drawImage(pic('wp_base_' + 'abc'[boilI % 3]), 0, 0);
  const j = (S.shake || S.wallShake) ? () => (Math.random() - .5) * 2 * (S.shake + S.wallShake) : () => 0;
  for (const n of WALL) {
    if (n === 'women') {
      const vis = S.women * womenAt.length; if (vis <= 0 || !inkWomen) continue;
      womenAt.forEach((w, i) => { const a = Math.max(0, Math.min(1, vis - ((i * 7) % womenAt.length))); if (!a) return; const go = S.womenFast; if (S.boil) { w.v += w.f * go * 5 * w.k; w.p += go * w.k * .8; } const X = 490 + (((w.x + w.v - 490) % 1090) + 1090) % 1090; sprite(c, inkWomen, Math.floor(w.p) % 12, 480, 300, X, w.y, w.s, w.f, 0, a * .92); });
      c.globalAlpha = 1; continue;
    }
    if (n === 'wp_bars') {
      const img = boiled('wp_bars'); const w = S.barList.w; if (!img.naturalWidth) continue;
      S.barList.x.forEach((x, i) => { const a = S.bars[i] || 0; if (a <= .003) return; c.globalAlpha = Math.min(1, a); c.drawImage(img, x - w / 2, 0, w, H, x - w / 2 + j(), 0, w, H); }); c.globalAlpha = 1; continue;
    }
    if (n === 'wp_fig2') { const l = L[n]; if (l.a > .003) for (const p of ['wp_fig_back', 'wp_fig_head']) { c.globalAlpha = l.a; c.drawImage(pic(p), 300 + l.x, l.y); } c.globalAlpha = 1; continue; }
    if (n === 'wp_eyes') { full(c, n, boiled('wp_eyes')); continue; }
    if (n.startsWith('wp_fig')) { const l = L[n]; l.x = (l.bx || 0) + j() * .7; }
    full(c, n); if (n === 'wp_fig_back' || n === 'wp_fig_push') { c.globalCompositeOperation = 'multiply'; full(c, n); c.globalCompositeOperation = 'source-over'; } // her dress is the darkest thing in the pattern
  }
}
function drawScene() {
  const c = cx; c.setTransform(1, 0, 0, 1, 0, 0); c.globalAlpha = 1; c.globalCompositeOperation = 'source-over';
  if (S.quake) c.translate((Math.random() - .5) * S.quake, (Math.random() - .5) * S.quake * .6);
  c.drawImage(pic('outside'), 0, 0);
  for (const id in props) if (props[id].layer === 'outside') drawProp(c, props[id]);
  // wall: plaster underneath, wallpaper with the torn places cut out of it, then the curling edges
  c.save(); c.beginPath(); c.rect(0, 0, W, 735); c.rect(120, 110, 360, 465); c.clip('evenodd');
  c.drawImage(pic('plaster'), 0, 0);
  wx.globalCompositeOperation = 'source-over'; drawWall(wx);
  if (S.torn) { wx.globalCompositeOperation = 'destination-out'; wx.drawImage(tornC, 0, 0); wx.globalCompositeOperation = 'source-over'; }
  c.drawImage(wallC, 0, 0); if (S.torn) c.drawImage(edgeC, 0, 0);
  if (L.ghost && L.ghost.a > 0) { c.globalAlpha = L.ghost.a; for (const p of ['wp_fig_back', 'wp_fig_head']) c.drawImage(pic(p), 0, 0); c.globalAlpha = 1; }
  c.restore();
  for (const n of ['mark', 'mark_dark', 'rings', 'flap', 'flap_open']) full(c, n);
  for (const id in props) if (props[id].layer === 'wall') drawProp(c, props[id]);
  full(c, 'shadow_bars');
  for (const n of ['room', 'rain']) full(c, n);
  full(c, 'door_open'); full(c, 'doorlight');
  for (const id in props) if (props[id].layer === 'door') drawProp(c, props[id]);
  for (const n of ['washstand', 'bed', 'ink_window', 'ink_rings', 'ink_brackets', 'scraps', 'light_day']) full(c, n);
  for (const id in props) if (!props[id].layer) drawProp(c, props[id]);
  const [r, g, b] = S.tint; if (r + g + b < 760) { c.globalCompositeOperation = 'multiply'; c.fillStyle = `rgb(${r},${g},${b})`; c.fillRect(-20, -20, W + 40, H + 40); c.globalCompositeOperation = 'source-over'; }
  if (r + g + b < 480 && !S.dark && !S.torn) { // at night her hair and hands catch the light
    c.save(); c.beginPath(); c.rect(485, 46, 1100, 400); c.rect(850, 355, 640, 91); c.arc(590, 345, 52, 0, 7); c.clip('evenodd');
    for (const [n, k] of [['wp_fig_head', .34], ['wp_fig_hands', .6], ['wp_fig_push', .3]]) if (L[n].a > .01) { const a = L[n].a; L[n].a = a * k; full(c, n); L[n].a = a; } c.restore();
  }
  if (L.light_moon.a > .003) { c.globalCompositeOperation = 'overlay'; full(c, 'light_moon'); c.globalCompositeOperation = 'source-over'; const a = L.light_moon.a; L.light_moon.a = a * .13; full(c, 'light_moon'); L.light_moon.a = a; } // moonlight lifts what is there, it does not cover it
  if (S.dark) { c.globalAlpha = S.dark; c.fillStyle = '#2A241C'; c.fillRect(-20, -20, W + 40, H + 40); c.globalAlpha = 1; }
}
function drawProp(c, p) {
  const im = pic(p.img); if (!im.naturalWidth || p.a <= 0) return;
  c.save(); if (p.clip) { c.beginPath(); c.rect(...p.clip); c.clip(); } c.globalAlpha = p.a;
  if (p.frames) { sprite(c, im, Math.floor(p.f || 0) % 12, 480, 300, p.x, p.y, p.s, p.flip || 1, p.r); c.restore(); return; }
  c.translate(p.x, p.y); c.rotate(p.r); c.scale(p.s * (p.flip || 1), p.s * p.sy); c.drawImage(im, 0, 0); c.restore();
}
/* A tear: removes paper inside a ragged shape and leaves a pale fibrous lip. */
function ragged(pts, amp, seed) { const r = seeded(seed), out = []; pts.forEach((p, i) => { const q = pts[(i + 1) % pts.length], d = Math.hypot(q[0] - p[0], q[1] - p[1]), n = Math.max(1, d / 13 | 0); for (let k = 0; k < n; k++) out.push([p[0] + (q[0] - p[0]) * k / n + (r() - .5) * amp * 2, p[1] + (q[1] - p[1]) * k / n + (r() - .5) * amp * 2]); }); return out; }
const trace = (c, P) => { c.beginPath(); P.forEach((p, i) => i ? c.lineTo(...p) : c.moveTo(...p)); c.closePath(); };
function tearInto(mask, edge, pts, seed = 7, amp = 9) {
  const P = ragged(pts, amp, seed), P2 = ragged(pts, amp * 1.5, seed + 3);
  mask.fillStyle = '#000'; trace(mask, P); mask.fill();
  edge.save(); edge.globalCompositeOperation = 'source-over'; edge.lineJoin = 'round'; edge.strokeStyle = '#E8DFC8'; edge.lineWidth = 9; trace(edge, P); edge.stroke();
  edge.strokeStyle = 'rgba(42,36,28,.55)'; edge.lineWidth = 2.2; trace(edge, P2); edge.stroke();
  edge.globalCompositeOperation = 'destination-out'; edge.beginPath(); const s = 11; const c = pts.reduce((a, p) => [a[0] + p[0] / pts.length, a[1] + p[1] / pts.length], [0, 0]);
  P.forEach((p, i) => { const dx = c[0] - p[0], dy = c[1] - p[1], d = Math.hypot(dx, dy) || 1, q = [p[0] + dx / d * s, p[1] + dy / d * s]; i ? edge.lineTo(...q) : edge.moveTo(...q); }); edge.fill(); edge.restore();
}
let tornN = 0;
function tear(pts, seed) { S.torn = true; tornN++; tearInto(rx, ex, pts, seed); }

/* ---------- the takeover: the pattern grows over the interface ---------- */
const T = { g: 0, on: false, fade: 0 }, GW = 640, GH = 360; let field = null; const gC = canvas(GW, GH), gx = gC.getContext('2d'), gapC = canvas(), gpx = gapC.getContext('2d'), gapEdge = canvas(), gex = gapEdge.getContext('2d');
function growField() {
  // when each point is covered: edges first, the pattern's lines ahead of its ground, the journal last of all
  gx.drawImage(pic('wp_base_a'), 0, 0, GW, GH); const px = gx.getImageData(0, 0, GW, GH).data; field = new Float32Array(GW * GH);
  const r = seeded(5), N = Array.from({ length: 12 }, () => [r() * 9 + 2, r() * 9 + 2, r() * 6.28, r() * .035 + .01]); let mean = 0;
  for (let i = 0; i < px.length; i += 4) mean += px[i] + px[i + 1]; mean /= px.length / 4;
  for (let y = 0; y < GH; y++) for (let x = 0; x < GW; x++) {
    const u = x / GW, v = y / GH, i = y * GW + x; let e = Math.min(u, 1 - u) * 1.25, f = Math.min(v, 1 - v) * 1.55; let d = Math.min(e, f) * 1.32;
    for (const [a, b, p, k] of N) d += Math.sin(u * a * 3 + p) * Math.cos(v * b * 3 + p) * k;
    const jx = Math.max(0, Math.abs(u - .5) - .2) * 3, jy = Math.max(0, Math.abs(v - .805) - .085) * 4.5; d = Math.max(d, 1 - Math.hypot(jx, jy) * 1.35);
    const ink = (px[i * 4] + px[i * 4 + 1]) < mean - 12; field[i] = d - (ink ? .13 : 0);
  }
}
function drawOver() {
  ox.setTransform(1, 0, 0, 1, 0, 0); ox.globalCompositeOperation = 'source-over'; ox.clearRect(0, 0, W, H); if (!T.on) return;
  if (S.quake) ox.translate((Math.random() - .5) * S.quake, (Math.random() - .5) * S.quake * .6);
  if (T.g < 1.25) {
    const d = gx.createImageData(GW, GH), a = d.data, g = T.g * 1.2 - .12; for (let i = 0; i < field.length; i++) a[i * 4 + 3] = Math.max(0, Math.min(255, (g - field[i]) * 2600));
    gx.putImageData(d, 0, 0); ox.imageSmoothingQuality = 'high'; ox.drawImage(gC, 0, 0, W, H); ox.globalCompositeOperation = 'source-in';
  }
  ox.drawImage(pic('wp_base_' + 'abc'[boilI % 3]), 0, 0); ox.globalCompositeOperation = 'source-over';
  if (T.g >= 1) { // what is still there underneath: journal, tick
    ox.save(); ox.globalAlpha = .26; ox.strokeStyle = '#2A241C'; ox.lineWidth = 3; ox.strokeRect(372, 694, 1176, 352); ox.globalAlpha = .3; ox.drawImage(pic('tick_1'), 1422, 962, 64, 64); ox.restore();
    if (T.eyes) { ox.globalAlpha = T.eyes; ox.drawImage(boiled('wp_eyes'), 0, 0); ox.globalAlpha = 1; }
    ox.globalCompositeOperation = 'destination-out'; ox.drawImage(gapC, 0, 0); ox.globalCompositeOperation = 'destination-over'; ox.drawImage(pic('plaster'), 0, 0);
    if (T.ghost) { ox.globalCompositeOperation = 'source-atop'; ox.globalAlpha = T.ghost; ox.drawImage(pic('wp_fig_back'), 0, 0); ox.drawImage(pic('wp_fig_head'), 0, 0); ox.globalAlpha = 1; }
    ox.globalCompositeOperation = 'source-over'; ox.drawImage(gapEdge, 0, 0);
    if (T.fade) { ox.globalAlpha = T.fade; ox.drawImage(pic('wp_base_' + 'abc'[boilI % 3]), 0, 0); ox.globalAlpha = 1; }
  }
}
/* She goes round the screen for ever: bottom, right, top, left. */
const C = { on: false, d: 0, speed: 1, a: 1, arm: false, f: 0, lap: 20 }, PER = 2 * (W + H);
function drawTop(dt) {
  tx.clearRect(0, 0, W, H);
  if (props.arm && props.arm.front) drawProp(tx, props.arm);
  if (!C.on) return;
  C.d = (C.d + PER / C.lap * C.speed * dt / 1000) % PER; C.f += C.speed * dt / 1000 * 11;
  let d = C.d, x, y, r, lift = 0; const s = .82, pad = 6;
  if (props.arm && props.arm.front && d < W) { const u = (d - 1330) / 330; lift = Math.max(0, 1 - u * u) * 78; }
  if (d < W) [x, y, r] = [d, H - pad - lift, lift ? Math.cos(Math.max(-1, Math.min(1, (d - 1330) / 330)) * Math.PI / 2 + Math.PI / 2) * .3 : 0];
  else if (d < W + H) [x, y, r] = [W - pad, H - (d - W), -Math.PI / 2];
  else if (d < 2 * W + H) [x, y, r] = [W - (d - W - H), pad, Math.PI];
  else [x, y, r] = [pad, d - 2 * W - H, Math.PI / 2];
  // near a corner, lean into the turn so she does not snap round it
  const edges = [0, W, W + H, 2 * W + H, PER], rot = [0, -Math.PI / 2, -Math.PI, -Math.PI * 1.5, -Math.PI * 2], z = 150;
  for (let i = 0; i < 4; i++) { const a = edges[i], b = edges[i + 1]; if (d >= a && d < b) { let q = rot[i]; if (d - a < z) q += (1 - (d - a) / z) * Math.PI / 4; else if (b - d < z) q -= (1 - (b - d) / z) * Math.PI / 4; if (!lift) r = q; } }
  sprite(tx, pic('creep'), Math.floor(C.f) % 12, 480, 300, x, y, s, 1, r, C.a); C.x = x; C.y = y;
}
/* While nothing moves but the line boil, the same few frames come round again: keep them instead of drawing 20 layers. */
const kept = []; let keptKey = '';
function drawKept() {
  const moving = S.quake || S.shake || S.wallShake || (S.women && S.womenFast && S.boil); if (moving) { keptKey = ''; return drawScene(); }
  let k = nPics + '|' + S.tint + '|' + S.dark + '|' + S.women + '|' + S.bars + '|' + S.torn + tornN; for (const n in L) { const l = L[n]; if (l.a > .003) k += n + l.a + ',' + l.x + ',' + l.y + ',' + l.c0 + ',' + l.c1; } for (const n in props) { const p = props[n]; if (p.a > 0) k += n + p.a + ',' + p.x + ',' + p.y + ',' + p.r + ',' + p.s + ',' + (p.f | 0); }
  if (k !== keptKey) { keptKey = k; kept.forEach(c => c.ok = false); drawKept.wait = 1; return drawScene(); }
  const i = boilI % 6, c = kept[i] ??= canvas(); if (!c.ok) { drawScene(); c.getContext('2d').drawImage($('scene'), 0, 0); c.ok = true; return; }
  cx.setTransform(1, 0, 0, 1, 0, 0); cx.globalAlpha = 1; cx.globalCompositeOperation = 'source-over'; if (drawKept.last !== i || drawKept.wait) cx.drawImage(c, 0, 0); drawKept.last = i; drawKept.wait = 0;
}
let last = 0, lastDraw = 0;
function frame() {
  const t = now(); step();
  if (t - lastDraw >= 1000 / 12 * Math.min(4, SPEED)) { // drawn things move at 12 frames a second, on twos
    const dt = Math.min(400 * SPEED, t - lastDraw); lastDraw = t; tick12++;
    if (S.boil && !CALM && tick12 % 2 === 0) boilI++;
    if (!(T.on && T.g >= 1.24)) drawKept(); drawOver(); drawTop(dt); frame.hook && frame.hook(dt);
  }
  requestAnimationFrame(frame);
}

/* ---------- sound ---------- */
const A = { ctx: null, buf: {}, raw: {}, have: null, vo: {}, loops: {}, muted: false, log: [], voiceEnd: 0 };
async function soundOn() {
  if (A.ctx) return A.ctx.resume(); const X = window.AudioContext || window.webkitAudioContext; if (!X) return;
  // the compressor is a limiter: it stops voice and sounds together from distorting
  A.ctx = new X(); A.master = A.ctx.createGain(); const lim = A.ctx.createDynamicsCompressor(); lim.threshold.value = -6; lim.knee.value = 0; lim.ratio.value = 20; lim.attack.value = .002; lim.release.value = .15; A.master.connect(lim); lim.connect(A.ctx.destination); A.master.gain.value = A.muted ? 0 : 1; A.amb = A.ctx.createGain(); A.amb.connect(A.master);
}
// download early (works before the first click), decode when sound is on; a failed download is tried again the next time it is asked for
const again = async (f, n = 3) => { for (;;) try { return await f(); } catch (e) { if (!--n) throw e; await new Promise(r => setTimeout(r, 1500)); } };
const raw = name => A.raw[name] ??= again(() => fetch(SND + name + '.mp3').then(r => r.ok ? r.arrayBuffer() : Promise.reject(r.status))).catch(() => { delete A.raw[name]; return null; });
async function buffer(name) { if (!A.ctx) return null; return A.buf[name] ??= raw(name).then(b => b && A.ctx.decodeAudioData(b)).catch(() => null).then(b => { delete A.raw[name]; if (!b) delete A.buf[name]; return b; }); }
async function sfx(name, o = {}) {
  A.log.push(name); if (o.delay) await wait(o.delay); const b = await buffer(name); if (!b) return null;
  const s = A.ctx.createBufferSource(), g = A.ctx.createGain(); s.buffer = b; s.playbackRate.value = o.rate || 1; g.gain.value = o.vol ?? 1; let n = s;
  if (o.lp) { const f = A.ctx.createBiquadFilter(); f.type = 'lowpass'; f.frequency.value = o.lp; n.connect(f); n = f; }
  if (o.pan != null && A.ctx.createStereoPanner) { const p = A.ctx.createStereoPanner(); p.pan.value = o.pan; n.connect(p); n = p; if (o.panTo != null) p.pan.linearRampToValueAtTime(o.panTo, A.ctx.currentTime + b.duration); }
  n.connect(g); g.connect(o.amb ? A.amb : A.master); s.loop = !!o.loop; s.start(0, o.at || 0, o.loop ? undefined : o.dur || undefined);
  return { s, g, dur: b.duration / s.playbackRate.value, fade(v, ms = 800) { const t = A.ctx.currentTime; g.gain.cancelScheduledValues(t); g.gain.setValueAtTime(g.gain.value, t); g.gain.linearRampToValueAtTime(v, t + ms / 1000 / SPEED); }, stop(ms = 60) { this.fade(0, ms); try { s.stop(A.ctx.currentTime + ms / 1000 / SPEED + .05); } catch { } } };
}
async function loop(name, vol = .5, ms = 1500, o = {}) { // start, or change the level of, a running loop
  const cur = A.loops[name]; if (cur) { const c = await cur; if (c) { c.fade(vol, ms); if (!vol) { c.stop(ms); delete A.loops[name]; } } else delete A.loops[name]; return; }
  if (!vol) return; A.loops[name] = sfx(name, { ...o, loop: true, vol: 0, amb: true }); const c = await A.loops[name]; c && c.fade(vol, ms);
}
const quiet = (ms = 400) => Promise.all(Object.keys(A.loops).map(n => loop(n, 0, ms)));
let voice = null, turn = 0;
async function speak(id, o = {}) { voice?.stop(140); voice = null; const me = ++turn; if (!A.vo[id]) return 0; const v = await sfx('vo/' + id, { vol: 1, ...o }); if (v && me !== turn) { v.stop(0); return 0; } /* came too late: someone else is speaking */ voice = v; if (v) A.voiceEnd = now() + v.dur * 1000; return v ? v.dur * 1000 : 0; }

/* ---------- hands: clicks and keys ---------- */
const In = { waiters: [], lastInput: 0, block: true };
function press(e) {
  if (e?.target.closest?.('#mute,#corner,#open,#help,#helpBtn')) { In.lastInput = now(); return; } if (!$('help').hidden) return help(false);
  In.lastInput = now(); early();
  if (In.onpress) return In.onpress(e); if (In.block) return; const w = In.waiters; In.waiters = []; w.forEach(f => f('click'));
}
stage.addEventListener('pointerdown', press);
addEventListener('keydown', e => { if (e.repeat) return; if (e.key === 'h' || e.key === '?') return help($('help').hidden); if (e.key === 'Escape') return help(false); if (e.key === 'm') $('mute').click(); else if (e.key === 'ArrowLeft') { if (!$('corner').hidden) turnBack(); } else if ([' ', 'Enter', 'ArrowRight'].includes(e.key)) { if (document.activeElement?.tagName === 'BUTTON' && e.key !== 'ArrowRight') return; e.preventDefault(); press(e); } });
const click = () => { In.block = false; return Promise.race([new Promise(r => In.waiters.push(r)), ...(AUTO ? [wait(Math.max(+Q.get('auto') || 900, A.voiceEnd - now() + 500)).then(() => 'auto')] : [])]); };
$('mute').onclick = () => { A.muted = !A.muted; $('mute').classList.toggle('off', A.muted); $('mute').setAttribute('aria-pressed', A.muted); $('mute').setAttribute('aria-label', A.muted ? 'sound off' : 'sound on'); if (A.ctx) A.master.gain.setTargetAtTime(A.muted ? 0 : 1, A.ctx.currentTime, .03); };

/* ---------- hints: shown when they are needed, gone with the next click ---------- */
const Hint = { t: 0, off: 0, told: {}, n: 0, tries: 0, keep: 0 };   // keep: an answer to an early click stays long enough to be read
function hint(text, ms = 9000) { clearTimeout(Hint.off); $('hint').textContent = text; $('hint').classList.add('on'); Hint.off = setTimeout(hintOff, ms / SPEED); }
function hintOff() { clearTimeout(Hint.t); if (now() < Hint.keep) return; clearTimeout(Hint.off); $('hint').classList.remove('on'); }
function hintOnce(key, text, ms) { if (Hint.told[key]) return; Hint.told[key] = 1; hint(text, ms); }
function hintClick() { // the game is waiting for the player
  clearTimeout(Hint.t); Hint.tries = 0; const first = Hint.n++ < 3, back = !first && !$('corner').hidden && J.hist.length > 3 && !Hint.told.back, later = (ms, f) => { Hint.t = setTimeout(f, ms / SPEED); }, idle = ms => later(ms, () => hint('Click anywhere to go on.', 60000));
  if (first) later(700, () => hint('Click anywhere to go on.', 60000)); else if (back) later(900, () => hintOnce('back', 'Click the folded corner to read back.'));
  else later(2500, () => { if (G.creep && !Hint.told['still' + chapter]) { hintOnce('still' + chapter, 'Click to go on. Or keep still, and watch the wall.', 8000); idle(24000); } else idle(G.creep ? 24000 : 6500); });
}
function early() { // a click while there is nothing to click
  if (In.waiters.length || In.onpress || !$('title').hidden) return; if (++Hint.tries < 2) return; const told = Object.keys(Hint.told).length; if (!J.up && !stage.classList.contains('taken')) hintOnce('gone' + chapter, Hint.n ? 'The notebook is gone. Wait.' : 'Wait a moment.', 4000); else if (J.up && !J.hurry) hintOnce('hurry', 'She cannot be hurried. Wait for the tick.', 5000); if (Object.keys(Hint.told).length > told) Hint.keep = now() + 2500;
}
function help(on) { const h = $('help'); if (h.hidden !== on) return; h.hidden = !on; $('helpBtn').setAttribute('aria-expanded', on); if (on) { Hint.keep = 0; hintOff(); stage.classList.add('helping'); $('helpClose').focus(); } else { stage.classList.remove('helping'); document.activeElement?.blur(); Hint.shut = now(); if (In.tickAt) hintClick(); } }
$('helpBtn').onclick = () => { help($('help').hidden); }; $('helpClose').onclick = () => help(false);

/* ---------- the journal ---------- */
const J = { el: $('journal'), x: 0, y: 460, r: 0, hist: [], at: 0, fill: 0, hurry: true, up: false };
frame.j = () => { J.el.style.transform = `translate(${J.x + (J.sx || 0)}px,${J.y}px) rotate(${J.r}deg)`; };
setInterval(() => frame.j(), 16);
async function journalUp(ms = 700, y = 0) { J.el.hidden = false; J.x = 0; J.r = 0; if (!J.up) J.y = 460; J.up = true; await to(J, { y }, ms, 'settle'); }
async function shudder(px = 6, ms = 160) { const t0 = now(); while (now() - t0 < ms) { J.sx = J.sx > 0 ? -px : px; await wait(32); } J.sx = 0; }
async function yank() { tickOff(); stage.classList.add('nocursor'); await shudder(); await to(J, { x: 1600, r: 3.5 }, 260, 'in'); J.el.hidden = true; J.up = false; clearText(); } // John: to the right
async function sink() { tickOff(); await to(J, { y: 40 }, 180, 'out'); await to(J, { y: 470 }, 900, 'in'); J.el.hidden = true; J.up = false; clearText(); }          // she puts it away
function setFill(n, ms = 2400) { const [a, b] = J.fill % 2 ? [$('fillB'), $('fillA')] : [$('fillA'), $('fillB')]; J.fill++; a.style.backgroundImage = `url(${IMG}page_fill_${n}.webp)`; const o = { v: 0 }; const p = to(o, { v: 1 }, ms, 'lin'); const iv = setInterval(() => { a.style.opacity = o.v; b.style.opacity = Math.min(+b.style.opacity || 0, 1); if (o.v >= 1) { clearInterval(iv); b.style.opacity = 0; } }, 60);
  const m = [[96, 1010], [96, 1010], [110, 990], [196, 812], [200, 800], [222, 756]][n], t = $('text'); t.style.left = m[0] + 'px'; t.style.width = m[1] + 'px'; t.style.top = [26, 26, 32, 36, 36, 58][n] + 'px'; $('tick').style.right = (1200 - m[0] - m[1] - 6) + 'px'; t.classList.toggle('narrow', n > 2); return p; }
const clearText = () => { $('text').textContent = ''; };
let nTick = 0; const tickOn = () => { const t = $('tick'); t.style.backgroundImage = `url(${IMG}tick_${1 + nTick++ % 3}.webp)`; t.classList.add('on'); In.tickAt = now(); G.creep = G.creepOn; hintClick(); }, tickOff = () => { hintOff(); $('tick').classList.remove('on'); In.tickAt = 0; };
let nStrike = 0;
function layText(el, tk) { // whole line laid out invisibly first, so words never jump as they are written
  el.textContent = ''; const out = [];
  for (const t of tk) {
    if (t.p) { out.push({ p: t.p }); continue; } if (t.cut) { out.push({ cut: 1 }); continue; }
    let host = el; if (t.k) { host = document.createElement('b'); host.className = 'struck'; host.style.fontWeight = 'inherit'; el.append(host); }
    for (const w of t.s.split(/(\s+)/)) { if (!w) continue; const word = document.createElement('b'); word.style.cssText = 'font-weight:inherit;white-space:pre-wrap;' + (/\s/.test(w) ? '' : 'display:inline-block'); host.append(word); for (const ch of w) { const s = document.createElement('span'); s.textContent = ch; word.append(s); out.push({ el: s, c: t.c, f: t.f && /[a-z]/.test(ch) }); } }
    if (t.k) { const i = document.createElement('i'); i.style.backgroundImage = `url(${IMG}strike_${1 + nStrike++ % 8}.webp)`; host.append(i); out.push({ strike: host }); }
  } return out;
}
let pencil = null;
async function scratch(on, vol) { if (on) { pencil ??= await sfx(G.finger ? 'finger' : 'pencil', { loop: true, vol: 0, at: Math.random() * 3 }); pencil?.fade(vol ?? (G.pencilVol ?? .3), 50); } else pencil?.fade(0, 60); }
/* Writes one line. Resolves 'cut' if John takes it, else when it is all on the page. */
async function write(el, tk, o = {}) {
  const parts = layText(el, tk); $('live').textContent = tk.map(t => t.s || '').join('').trim(); let hurry = false, pend = []; const voiceMs = o.voice ? await o.voice : 0;
  const chars = parts.filter(p => p.el), raw = chars.reduce((a, p) => a + 1000 / p.c, 0) + parts.reduce((a, p) => a + (p.p || 0), 0);
  const slowTo = voiceMs > raw ? Math.min(2.1, voiceMs * .9 / raw) : 1;    // with a recorded voice, the pencil keeps roughly to her pace
  if (J.hurry && !o.noHurry) { In.block = false; new Promise(r => In.waiters.push(r)).then(() => hurry = true); }
  scratch(true); let owed = 0, t0 = now();
  for (const p of parts) {
    if (p.cut) { scratch(false); const left = voiceMs && !hurry && A.voiceEnd ? A.voiceEnd - now() - 120 : 0; if (left > 0) await wait(Math.min(left, 4000)); return 'cut'; }   // he takes it on her last word, not before
    if (p.p) { if (!hurry) { scratch(false); await wait(p.p); scratch(true); t0 = now(); owed = 0; } continue; }
    if (p.strike) { sfx('strike', { vol: .5 }); p.strike.classList.add('done'); if (!hurry) { await wait(420); t0 = now(); owed = 0; } continue; }
    if (p.f && !hurry && rnd() < .17) { pend.push(p); if (pend.length > 2 || rnd() < .3) { } } else p.el.classList.add('on');
    if (pend.length && rnd() < .16) { scratch(false); await wait(150); scratch(true); pend.splice(0).forEach(q => q.el.classList.add('on')); t0 = now(); owed = 0; }
    owed += 1000 / p.c * slowTo; const lag = owed - (now() - t0); if (!hurry && lag > 12) await wait(lag);
  }
  if (pend.length) { scratch(false); await wait(300); scratch(true); for (const q of pend) { q.el.classList.add('on'); await wait(90); } }
  scratch(false); In.waiters = []; return 'done';
}
/* turning back, chapter 1 only */
function showPage(i) { const el = $('text'); const parts = layText(el, J.hist[i]); parts.forEach(p => { p.el?.classList.add('on'); p.strike?.classList.add('done'); }); J.at = i; $('corner').classList.toggle('lift', i > 0 && i < J.hist.length - 1); }
function turnBack() { if (!In.tickAt || J.at <= 0) return; if (J.at === J.hist.length) J.at--; sfx('page', { vol: .5 }); showPage(J.at - 1); G.turned = true; }
$('corner').onclick = turnBack;
for (const b of ['corner', 'mute']) $(b).addEventListener('click', e => { if (e.detail) $(b).blur(); }); // after a mouse click, Enter and Space belong to the page again

/* John's words: printed slips */
async function caption(text, o = {}) {
  const s = $('slip'); s.textContent = text; s.className = 'on' + (o.wall ? ' wall' : ''); s.style.cssText = `left:${o.x ?? 1100}px;top:${o.y ?? 300}px;transform:rotate(${o.r ?? -1.2}deg)`; $('live').textContent = 'John: ' + text; if (!o.keep) { await wait(Math.max(o.ms || 0, 900 + text.length * 62)); s.className = ''; }
}
