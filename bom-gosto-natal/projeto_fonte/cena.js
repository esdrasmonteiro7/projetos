// Bom Gosto · Natal 2026: uma única cena em canvas 2D. renderAt(t) desenha o instante t (s); o flyer é o quadro final, sem balanço.
const W = 1080, H = 1920, S = Number(new URLSearchParams(location.search).get('s') || 1);
const DUR = 13;
const main = document.getElementById('c'); main.width = W * S; main.height = H * S;
const mctx = main.getContext('2d');
const mk = (w, h) => { const c = document.createElement('canvas'); c.width = Math.ceil(w); c.height = Math.ceil(h); return c; };
const buf = mk(W * S, H * S), bctx = buf.getContext('2d');

/* ---------- matemática ---------- */
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lerp = (a, b, u) => a + (b - a) * u;
const pr = (t, a, d) => clamp((t - a) / d);
const outExpo = u => u >= 1 ? 1 : 1 - 2 ** (-10 * u), outCubic = u => 1 - (1 - u) ** 3, inCubic = u => u ** 3;
const inOut = u => u < .5 ? 4 * u ** 3 : 1 - (-2 * u + 2) ** 3 / 2, inOut5 = u => u < .5 ? 16 * u ** 5 : 1 - (-2 * u + 2) ** 5 / 2;
const spring = (t, f = 1.9, z = 5.2) => t <= 0 ? 0 : 1 - Math.exp(-z * t) * Math.cos(2 * Math.PI * f * t);
const hash = n => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };

/* ---------- linha do tempo ---------- */
const T = {
  l1: .25, l2: .70, l3: 1.22, rib: 1.85, l4: 2.55, out: 3.95,      // frase
  disc: 4.35, ring: 4.55, txt: 4.85, pull: 5.45, pullD: 1.35,      // faixa -> selo -> enfeite
  cord: 5.75, wreath: 5.95, bow: 6.75, swing: 6.55,
  title: 7.0, msg: 7.75, packs: 8.0, shine: 10.2,
};
const COL = { cream: '#FBEFD6', vinho: '#6A1511' };
const GOLD = [[0, '#FFE6AE'], [.5, '#F6B259'], [1, '#E2742B']];

/* ---------- sprites ---------- */
const glow = (() => { const c = mk(256, 256), x = c.getContext('2d'), g = x.createRadialGradient(128, 128, 0, 128, 128, 128);
  g.addColorStop(0, 'rgba(255,238,200,1)'); g.addColorStop(.12, 'rgba(255,205,125,.75)'); g.addColorStop(.4, 'rgba(240,140,60,.22)'); g.addColorStop(1, 'rgba(240,120,40,0)');
  x.fillStyle = g; x.fillRect(0, 0, 256, 256); return c; })();
const bok = (() => { const c = mk(200, 200), x = c.getContext('2d'), g = x.createRadialGradient(100, 100, 0, 100, 100, 98);
  g.addColorStop(0, 'rgba(255,190,110,.50)'); g.addColorStop(.82, 'rgba(255,190,110,.62)'); g.addColorStop(.93, 'rgba(255,205,140,.55)'); g.addColorStop(1, 'rgba(255,190,110,0)');
  x.fillStyle = g; x.fillRect(0, 0, 200, 200); return c; })();
// espiga de trigo dourada (base embaixo, ponta em cima), 180x600
function makeWheat(seed) {
  const c = mk(180, 600), x = c.getContext('2d'); x.translate(90, 0); x.lineCap = 'round';
  const bend = y => 10 * Math.sin((600 - y) / 600 * 2.2 + seed);
  x.strokeStyle = '#B4702B'; x.lineWidth = 7; x.beginPath(); for (let y = 598; y > 150; y -= 6) x.lineTo(bend(y), y); x.stroke();
  x.strokeStyle = 'rgba(255,220,150,.7)'; x.lineWidth = 2; x.beginPath(); for (let y = 598; y > 150; y -= 6) x.lineTo(bend(y) - 2, y); x.stroke();
  const N = 11;
  for (let i = 0; i < N; i++) for (const s of [-1, 1]) {                        // praganas
    const y = 395 - i * 25, k = 1 - i / N * .25;
    x.strokeStyle = 'rgba(250,205,125,.60)'; x.lineWidth = 1.6; x.beginPath(); x.moveTo(bend(y) + s * 14, y - 26);
    x.quadraticCurveTo(bend(y) + s * 42 * k, y - 80, bend(y) + s * (48 + 14 * hash(i + seed)) * k, y - 150 * k); x.stroke();
  }
  const grain = (gx, gy, a, l, w) => {
    x.save(); x.translate(gx, gy); x.rotate(a);
    const g = x.createLinearGradient(-w, 0, w, 0); g.addColorStop(0, '#A85A1C'); g.addColorStop(.35, '#F0A544'); g.addColorStop(.58, '#FFE09A'); g.addColorStop(1, '#C06F22');
    x.fillStyle = g; x.beginPath(); x.moveTo(0, 0); x.bezierCurveTo(-w * 1.35, -l * .3, -w * .9, -l * .8, 0, -l); x.bezierCurveTo(w * .9, -l * .8, w * 1.35, -l * .3, 0, 0); x.fill();
    x.strokeStyle = 'rgba(120,55,12,.55)'; x.lineWidth = 1.6; x.stroke();
    x.strokeStyle = 'rgba(120,55,12,.35)'; x.beginPath(); x.moveTo(0, -l * .12); x.lineTo(0, -l * .8); x.stroke(); x.restore();
  };
  for (let i = 0; i < N; i++) { const y = 410 - i * 25, k = 1 - .35 * (i / N) ** 2;
    for (const s of [-1, 1]) grain(bend(y) + s * 5, y - (s > 0 ? 12 : 0), s * .46, 62 * k, 13.5 * k); }
  grain(bend(140), 150, 0, 60, 11);
  return c;
}
// raminho de pinheiro, 220x480
function makeFir(seed) {
  const c = mk(220, 480), x = c.getContext('2d'); x.translate(110, 0); x.lineCap = 'round';
  x.strokeStyle = '#3E2413'; x.lineWidth = 7; x.beginPath(); x.moveTo(0, 478); x.lineTo(0, 60); x.stroke();
  const pal = [['#0B2B1A', '#0F3B23'], ['#12502E', '#1A6238'], ['#2A7F4B', '#57A66E']];
  pal.forEach((p, k) => { for (let i = 0; i < 150; i++) {
    const h = hash(i * 3.1 + k * 77 + seed), y = 470 - h * 420, s = hash(i * 7.7 + k * 13 + seed) < .5 ? -1 : 1, q = 1 - .45 * h;
    const a = s * (.55 + .5 * hash(i + k * 9 + seed * 3)), l = (92 - k * 9) * q * (.75 + .4 * hash(i * 5 + seed));
    x.strokeStyle = p[hash(i * 9.3 + k) < .5 ? 0 : 1]; x.lineWidth = 4.6 - k * .9; x.beginPath(); x.moveTo(0, y);
    x.quadraticCurveTo(Math.sin(a) * l * .55, y - Math.cos(a) * l * .4, Math.sin(a) * l, y - Math.cos(a) * l); x.stroke();
  } });
  return c;
}
const berry = (() => { const c = mk(80, 80), x = c.getContext('2d'), g = x.createRadialGradient(30, 28, 3, 40, 40, 36);
  g.addColorStop(0, '#FFB59F'); g.addColorStop(.22, '#F0402C'); g.addColorStop(.7, '#B51C14'); g.addColorStop(1, '#6E0F0B'); x.fillStyle = g; x.beginPath(); x.arc(40, 40, 35, 0, 7); x.fill(); return c; })();
const ball = (() => { const c = mk(240, 240), x = c.getContext('2d'), g = x.createRadialGradient(86, 78, 6, 120, 120, 116);
  g.addColorStop(0, '#FFF6D8'); g.addColorStop(.25, '#FFD88C'); g.addColorStop(.62, '#DE8B35'); g.addColorStop(1, '#6E3310'); x.fillStyle = g; x.beginPath(); x.arc(120, 120, 114, 0, 7); x.fill();
  const r = x.createRadialGradient(140, 170, 10, 140, 170, 70); r.addColorStop(0, 'rgba(255,190,110,.55)'); r.addColorStop(1, 'rgba(255,190,110,0)'); x.fillStyle = r; x.beginPath(); x.arc(120, 120, 112, 0, 7); x.fill(); return c; })();
const WHEAT = [makeWheat(1), makeWheat(2.4), makeWheat(4)], FIR = [makeFir(1), makeFir(5), makeFir(9)];
const grainTile = (() => { const c = mk(256, 256), x = c.getContext('2d'), d = x.createImageData(256, 256);
  for (let i = 0; i < 65536; i++) { const v = hash(i * 1.37) * 255; d.data.set([v, v, v, 255], i * 4); } x.putImageData(d, 0, 0); return c; })();

/* ---------- laço vermelho (mesmo cetim da faixa da logo) ---------- */
const bow = (() => {
  const c = mk(480, 420), x = c.getContext('2d'); x.translate(240, 140); x.lineJoin = 'round';
  const red = (x0, y0, x1, y1) => { const g = x.createLinearGradient(x0, y0, x1, y1); [[0, '#7C130D'], [.25, '#D42C1F'], [.5, '#F2513C'], [.75, '#C2241A'], [1, '#7C130D']].forEach(s => g.addColorStop(...s)); return g; };
  for (const s of [-1, 1]) { x.save(); x.scale(s, 1);                          // pontas
    x.fillStyle = red(20, 0, 150, 200); x.beginPath(); x.moveTo(0, 4); x.bezierCurveTo(50, 44, 92, 84, 150, 160); x.lineTo(108, 156); x.lineTo(86, 190); x.bezierCurveTo(54, 122, 14, 66, -8, 20); x.fill();
    x.strokeStyle = 'rgba(255,205,185,.55)'; x.lineWidth = 2; x.beginPath(); x.moveTo(10, 22); x.bezierCurveTo(54, 60, 86, 96, 132, 154); x.stroke(); x.restore(); }
  for (const s of [-1, 1]) { x.save(); x.scale(s, 1);                          // alças
    x.fillStyle = '#5E0D09'; x.beginPath(); x.moveTo(0, 0); x.bezierCurveTo(60, -92, 190, -128, 206, -44); x.bezierCurveTo(218, 40, 90, 52, 0, 0); x.fill();
    x.fillStyle = red(20, -90, 190, 40); x.beginPath(); x.moveTo(0, 0); x.bezierCurveTo(60, -92, 190, -128, 206, -44); x.bezierCurveTo(180, -86, 90, -52, 0, 0); x.fill();
    x.fillStyle = red(200, -60, 40, 60); x.beginPath(); x.moveTo(206, -44); x.bezierCurveTo(218, 40, 90, 52, 0, 0); x.bezierCurveTo(90, 14, 178, 2, 206, -44); x.fill();
    x.strokeStyle = 'rgba(255,205,185,.55)'; x.lineWidth = 2; x.beginPath(); x.moveTo(26, -22); x.bezierCurveTo(80, -84, 170, -102, 192, -62); x.stroke(); x.restore(); }
  x.fillStyle = red(-26, 0, 26, 0); x.beginPath(); x.roundRect(-26, -28, 52, 58, 16); x.fill();
  x.strokeStyle = 'rgba(80,8,5,.5)'; x.lineWidth = 2; for (const k of [-10, 2, 13]) { x.beginPath(); x.moveTo(k, -22); x.quadraticCurveTo(k + 5, 0, k, 24); x.stroke(); }
  return c;
})();

/* ---------- texto cinético ---------- */
const meas = mk(8, 8).getContext('2d');
function mkLine(text, weight, size, fit) {
  const f = s => `${weight} ${s}px Mont`;
  if (fit) { meas.font = f(200); const m = meas.measureText(text); size = 200 * fit / (m.actualBoundingBoxLeft + m.actualBoundingBoxRight); }
  meas.font = f(size); const m = meas.measureText(text), w = m.actualBoundingBoxLeft + m.actualBoundingBoxRight, x0 = -w / 2 + m.actualBoundingBoxLeft;
  const g = [...text].map((ch, i) => ({ ch, x: x0 + meas.measureText(text.slice(0, i + 1)).width - meas.measureText(ch).width }));
  return { text, font: f(size), size, w, g, cap: size * .70 };
}
const vgrad = (c, L, st) => { const g = c.createLinearGradient(0, -L.cap, 0, 0); st.forEach(s => g.addColorStop(...s)); return g; };
function drawLine(c, L, cx, y, t, t0, o = {}) {
  const st = o.st ?? .032, d = o.d ?? .75, ex = o.ex ?? 1e9; if (t < t0) return;
  c.save(); c.translate(cx, y); c.beginPath(); c.rect(-W, -L.size * 1.02, 2 * W, L.size * 1.28); if (o.clip !== false) c.clip();
  c.font = L.font; c.fillStyle = Array.isArray(o.fill) ? vgrad(c, L, o.fill) : (o.fill || COL.cream);
  L.g.forEach((q, i) => { if (q.ch === ' ') return;
    const p = outExpo(pr(t, t0 + i * st, d)), e = inCubic(pr(t, ex + i * .012, .42)); if (p <= 0 || e >= 1) return;
    c.save(); c.globalAlpha = Math.min(1, p * 1.6) * (1 - e); c.translate(q.x, (1 - p) * L.size * 1.05 - e * L.size * 1.1); c.fillText(q.ch, 0, 0); c.restore(); });
  c.restore();
}
// brilho que corre sobre a linha já desenhada
const tmp = mk(W * S, 420 * S), tctx = tmp.getContext('2d');
function shineLine(c, L, cx, y, u) {
  if (u <= 0 || u >= 1) return; const x = tctx; x.setTransform(1, 0, 0, 1, 0, 0); x.globalCompositeOperation = 'source-over'; x.clearRect(0, 0, tmp.width, tmp.height); x.setTransform(S, 0, 0, S, 0, 0);
  x.font = L.font; x.fillStyle = '#fff'; L.g.forEach(q => x.fillText(q.ch, cx + q.x, 340)); x.globalCompositeOperation = 'source-in';
  const p = lerp(cx - L.w / 2 - 200, cx + L.w / 2 + 200, u), g = x.createLinearGradient(p - 130, 0, p + 130, 60); g.addColorStop(0, 'rgba(255,255,255,0)'); g.addColorStop(.5, 'rgba(255,255,240,.9)'); g.addColorStop(1, 'rgba(255,255,255,0)');
  x.fillStyle = g; x.fillRect(0, 0, W, 420); c.drawImage(tmp, 0, y - 340, W, 420);
}

/* ---------- imagens ---------- */
const IMG = {}; const NAMES = ['agua', 'crak', 'doce', 'aman', 'pali', 'rosq', 'selo_cor'];
const load = n => new Promise((ok, no) => { const i = new Image(); i.onload = () => { IMG[n] = i; ok(); }; i.onerror = () => no(n); i.src = `assets/${n}.png`; });
let RIB, SEAL, L = {};
const RB = [60, 402, 995, 304];                                              // recorte da faixa dentro do selo (px do PNG)

/* ---------- layout final (= flyer) ---------- */
const F = { cx: 540, cy: 468, s: .345, title: 944, msg: [1008, 1056] };
const PK = [ // nome, x do centro, y da base, altura, ordem de entrada
  ['agua', 160, 1502, 340, 3, -.012], ['rosq', 920, 1502, 340, 4, .012], ['crak', 406, 1470, 346, 1, 0], ['pali', 676, 1470, 346, 2, 0],
  ['doce', 409, 1672, 316, 5, 0], ['aman', 673, 1672, 316, 6, 0]];

function background(c, t) {
  let g = c.createRadialGradient(540, 700, 40, 540, 860, 1280); g.addColorStop(0, '#8A2118'); g.addColorStop(.42, '#5A120E'); g.addColorStop(.78, '#2E0806'); g.addColorStop(1, '#180302');
  c.fillStyle = g; c.fillRect(0, 0, W, H);
  c.save(); c.globalCompositeOperation = 'lighter';
  for (let i = 0; i < 26; i++) { const r = 24 + 74 * hash(i), a = .05 + .11 * hash(i + 50), y = (hash(i + 9) * 2100 - 100 - t * (6 + 10 * hash(i + 3)) + 4200) % 2100 - 90, x = hash(i + 20) * 1160 - 40 + 16 * Math.sin(t * .35 + i);
    c.globalAlpha = a * (.75 + .25 * Math.sin(t * 1.1 + i * 2.1)); c.drawImage(bok, x - r, y - r, 2 * r, 2 * r); }
  c.restore();
}
function lights(c, t, a) {                                                   // varal de luzes no topo
  if (a <= 0) return;
  for (const [y0, sag, n, ph] of [[-34, 150, 13, 0], [30, 128, 11, 4]]) {
    const pt = u => [lerp(-40, W + 40, u), y0 + sag * Math.abs(Math.sin(u * Math.PI * 2)) ** .9 * (1 - .12 * Math.cos(u * 9 + ph))];
    c.save(); c.globalAlpha = .8 * a; c.strokeStyle = '#2C0A06'; c.lineWidth = 4; c.beginPath(); for (let u = 0; u <= 1.001; u += .01) c.lineTo(...pt(u)); c.stroke(); c.restore();
    for (let i = 0; i < n; i++) { const [x, y] = pt((i + .5) / n), on = clamp(a * 2.2 - i / n * 1.2), tw = on * (.78 + .22 * Math.sin(t * 2.3 + i * 1.9 + ph));
      c.save(); c.globalCompositeOperation = 'lighter'; c.globalAlpha = tw; c.drawImage(glow, x - 92, y - 76, 184, 184); c.restore();
      c.save(); c.globalAlpha = a; c.fillStyle = '#4A1A0C'; c.fillRect(x - 5, y - 2, 10, 10); c.globalAlpha = a * (.35 + .65 * tw); c.fillStyle = '#FFF0C8'; c.beginPath(); c.ellipse(x, y + 17, 8, 12, 0, 0, 7); c.fill(); c.restore(); }
  }
}
function dust(c, t, a) {
  c.save(); c.globalCompositeOperation = 'lighter';
  for (let i = 0; i < 80; i++) { const sp = 18 + 42 * hash(i + 200), y = (hash(i + 100) * 2000 + t * sp) % 2000 - 40, x = hash(i + 300) * W + 22 * Math.sin(t * .7 + i), r = 4 + 9 * hash(i + 400) ** 3 * 1.8;
    c.globalAlpha = a * (.25 + .75 * Math.max(0, Math.sin(t * (1.2 + hash(i) * 1.6) + i * 2.4))) * .8; c.drawImage(glow, x - r, y - r, 2 * r, 2 * r); }
  c.restore();
}

/* ---------- guirlanda (nasce embaixo e sobe pelos dois lados) ---------- */
const SPR = (() => { const a = [], top = u => 1 - .8 * u ** 4;                // perto do topo os ramos fecham a coroa em vez de apontar para cima
  for (const s of [-1, 1]) {
    for (let i = 0; i < 5; i++) a.push({ k: 'fir', v: i % 3, s, u: .015 + i * .035, r: 236 - 6 * i, tilt: 1.42 - i * .16, h: 114, z: 0 });   // base: ramos para baixo
    for (let r = 0; r < 3; r++) for (let i = 0; i < 16; i++) { const u = (i + .35 * r) / 16.4; a.push({ k: 'fir', v: (i + r) % 3, s, u, r: 232 + (r - 1) * 24 + 8 * hash(i + r * 40), tilt: ([.74, .34, -.22][r] + .2 * (hash(i * 3 + r) - .5)) * top(u), h: (128 + 24 * hash(i + r * 9)) * (1 - .14 * u ** 3), z: r === 1 ? 1 : 0 }); }
    for (let i = 0; i < 9; i++) a.push({ k: 'wheat', v: i % 3, s, u: .035 + i * .097, r: 238 + (i % 2 ? 18 : -6), tilt: (i % 2 ? .50 : .16) * top(.035 + i * .097) + (i ? 0 : .5), h: 166, z: 2 });
    for (let i = 0; i < 7; i++) for (let j = 0; j < 3; j++) a.push({ k: 'berry', s, u: (i + .85) / 7.5 + .012 * (j - 1), r: 232 + 17 * Math.sin(j * 2.1 + i) + (i % 2) * 24, tilt: 0, h: 23 + 5 * hash(i + j * 3), z: 3 });
  } return a.sort((p, q) => p.z - q.z); })();
function wreath(c, t) {
  for (const p of SPR) { const k = p.k === 'berry' ? spring(t - (T.wreath + .35 + p.u * .75), 2.4, 7) : outCubic(pr(t, T.wreath + p.u * .75, .6)) * (1 + .06 * Math.sin(Math.PI * pr(t, T.wreath + p.u * .75 + .3, .5))); if (k <= .002) continue;
    const th = Math.PI / 2 + p.s * -p.u * Math.PI * .985, x = Math.cos(th) * p.r, y = Math.sin(th) * p.r * 1.03;  // 90° = base
    c.save(); c.translate(x, y);
    if (p.k === 'berry') { const r = p.h * k / 2; c.drawImage(berry, -r, -r, 2 * r, 2 * r); }
    else { const im = p.k === 'fir' ? FIR[p.v] : WHEAT[p.v], h = p.h * k, w = im.width * h / im.height * (p.k === 'wheat' ? 1.12 : 1.1);
      c.rotate(th + (p.s > 0 ? 0 : Math.PI) + p.s * p.tilt); c.drawImage(im, -w / 2, -h, w, h); }
    c.restore(); }
}

/* ---------- selo/enfeite ---------- */
function seal(c, t) {                                                        // coordenadas do PNG do selo, origem no centro
  const d = spring(t - T.disc, 1.25, 8.5);
  if (d > .01) { c.save(); c.scale(d, d); c.shadowColor = 'rgba(20,2,1,.55)'; c.shadowBlur = 40 * S; c.shadowOffsetY = 16 * S;
    const e = c.createLinearGradient(-500, -600, 500, 600); [[0, '#FFE9B4'], [.3, '#D98A35'], [.5, '#FFE2A0'], [.72, '#B9671F'], [1, '#F9C97C']].forEach(s => e.addColorStop(...s));
    c.fillStyle = e; c.beginPath(); c.ellipse(0, 0, 640, 660, 0, 0, 7); c.fill(); c.shadowColor = 'transparent';
    const g = c.createRadialGradient(-160, -230, 40, 0, 0, 640); g.addColorStop(0, '#FFFFFF'); g.addColorStop(.7, '#FFFBF1'); g.addColorStop(1, '#F1E2C4'); c.fillStyle = g; c.beginPath(); c.ellipse(0, 0, 606, 626, 0, 0, 7); c.fill(); c.restore(); }
  const w = 1115, h = 1154, rp = inOut(pr(t, T.ring, .75));
  if (rp > .002) { c.save(); c.beginPath(); c.moveTo(0, 0); c.arc(0, 0, 900, -Math.PI / 2, -Math.PI / 2 + Math.PI * 2 * Math.min(1, rp)); c.closePath(); if (rp < 1) c.clip(); c.drawImage(SEAL.ring, -w / 2, -h / 2); c.restore(); }
  for (const [im, k, dy] of [[SEAL.top, 0, 1], [SEAL.bot, .14, -1]]) { const p = outExpo(pr(t, T.txt + k, .7)); if (p > 0) { c.save(); c.globalAlpha = p; c.drawImage(im, -w / 2, -h / 2 + dy * 60 * (1 - p)); c.restore(); } }
}
function ribbon(c, t, sc) {
  const p = outExpo(pr(t, T.rib, .95)); if (p <= 0) return; const [x, y, w, h] = RB, q = 1 + .10 * (1 - spring(t - T.rib, 1.6, 5));
  c.save(); c.translate(0, -22); c.scale(q, q); if (p < .999) { c.beginPath(); c.rect(-w / 2 * p, -h, w * p, 2 * h); c.clip(); }
  c.shadowColor = 'rgba(20,2,1,.38)'; c.shadowBlur = 26 * S * sc; c.shadowOffsetY = 12 * S * sc; c.drawImage(RIB, -w / 2 + (x + w / 2 - 557.5), -h / 2 + 1); c.restore();
}

/* ---------- embalagens ---------- */
const gl = mk(460 * S, 460 * S), glx = gl.getContext('2d');
function packGlint(c, im, w, h, u) {
  if (u <= 0 || u >= 1) return; const x = glx; x.setTransform(1, 0, 0, 1, 0, 0); x.globalCompositeOperation = 'source-over'; x.clearRect(0, 0, gl.width, gl.height); x.setTransform(S, 0, 0, S, 0, 0);
  x.drawImage(im, 230 - w / 2, 0, w, h); x.globalCompositeOperation = 'source-in'; const p = lerp(230 - w * .95, 230 + w * .95, u), g = x.createLinearGradient(p - 60, 0, p + 60, 34);
  g.addColorStop(0, 'rgba(255,250,236,0)'); g.addColorStop(.5, 'rgba(255,250,236,.55)'); g.addColorStop(1, 'rgba(255,250,236,0)'); x.fillStyle = g; x.fillRect(0, 0, 460, 460); c.drawImage(gl, -230, -h, 460, 460);
}
const REF = {};
function packs(c, t, flat) {
  for (const [n, x, y, h, ord, rot] of PK) {
    const im = IMG[n], w = im.width * h / im.height, t0 = T.packs + (ord - 1) * .17, p = flat ? 1 : spring(t - t0, 1.35, 5.4); if (!flat && t <= t0) continue;
    const a = flat ? 1 : pr(t, t0, .22), dy = (1 - p) * 300, k = .8 + .2 * p;
    c.save(); c.globalAlpha = a * .85; c.translate(x, y + 4); const sh = c.createRadialGradient(0, 0, 4, 0, 0, w * .62); sh.addColorStop(0, 'rgba(12,1,0,.85)'); sh.addColorStop(1, 'rgba(12,1,0,0)'); c.scale(1, .13); c.fillStyle = sh; c.beginPath(); c.arc(0, 0, w * .62, 0, 7); c.fill(); c.restore();
    c.save(); c.globalAlpha = a * .30; c.translate(x, y + 2 + dy * .5); c.drawImage(REF[n], -w / 2, 0, w, h * .5); c.restore();
    c.save(); c.globalAlpha = a; c.translate(x, y + dy); c.rotate(rot + (1 - p) * .12 * (x < 540 ? -1 : 1)); c.scale(k, k);
    c.shadowColor = 'rgba(15,1,0,.55)'; c.shadowBlur = 26 * S; c.shadowOffsetY = 8 * S; c.drawImage(im, -w / 2, -h, w, h); c.shadowColor = 'transparent'; if (!flat) packGlint(c, im, w, h, inOut(pr(t, T.shine + .25 + x / W * .7, .9))); c.restore();
  }
}
function table(c, t, a) {
  if (a <= 0) return; c.save(); c.globalAlpha = a;
  let g = c.createLinearGradient(0, 1430, 0, H); g.addColorStop(0, 'rgba(60,12,8,0)'); g.addColorStop(.16, 'rgba(60,12,8,.55)'); g.addColorStop(1, 'rgba(20,3,2,.95)'); c.fillStyle = g; c.fillRect(0, 1430, W, H - 1430);
  c.globalCompositeOperation = 'lighter'; c.translate(540, 1640); c.scale(1, .22); g = c.createRadialGradient(0, 0, 10, 0, 0, 760); g.addColorStop(0, 'rgba(240,130,50,.34)'); g.addColorStop(1, 'rgba(240,130,50,0)'); c.fillStyle = g; c.fillRect(-800, -900, 1600, 1800); c.restore();
}
const SIDE = [ // enfeites sobre a mesa: tipo, x, y da base, altura, rotação
  ['fir', 1, 210, 1668, 210, -1.25], ['fir', 2, 214, 1660, 200, -.80], ['fir', 0, 868, 1668, 210, 1.25], ['fir', 1, 866, 1660, 200, .80], ['wheat', 0, 196, 1668, 232, -1.0], ['wheat', 1, 884, 1668, 232, 1.0],
  ['ball', 0, 118, 1690, 92, 0], ['ball', 0, 962, 1690, 92, 0], ['ball', 1, 192, 1700, 60, 0], ['ball', 1, 888, 1700, 60, 0]];
function side(c, t) {
  SIDE.forEach(([k, v, x, y, h, r], i) => { const p = spring(t - T.packs - .75 - i * .05, 1.5, 6); if (p <= .003) return; c.save(); c.translate(x, y); c.rotate(r);
    if (k === 'ball') { c.fillStyle = 'rgba(12,1,0,.5)'; c.beginPath(); c.ellipse(0, 0, h * .5 * p, h * .10 * p, 0, 0, 7); c.fill(); if (v) c.filter = 'hue-rotate(-28deg) saturate(1.7) brightness(.82)'; c.drawImage(ball, -h / 2 * p, -h * p, h * p, h * p); }
    else { const im = k === 'fir' ? FIR[v] : WHEAT[v], w = im.width * h / im.height; c.drawImage(im, -w / 2 * p, -h * p, w * p, h * p); } c.restore(); });
}

/* ---------- quadro ---------- */
function draw(c, t, flat) {
  c.setTransform(S, 0, 0, S, 0, 0); c.imageSmoothingQuality = 'high'; background(c, t);
  const zm = flat ? 1 : 1 + .045 * (1 - inOut(pr(t, T.pull, 7))); c.save(); c.translate(540, 930); c.scale(zm, zm); c.translate(-540, -930);
  const v = inOut5(pr(t, T.pull, T.pullD));
  lights(c, t, outCubic(pr(t, T.pull + .5, 1.2)));
  table(c, t, outCubic(pr(t, T.packs - .5, .9)));
  dust(c, t, .9);
  // frase
  const B = { l1: 520, l2: 738, l3: 952, rib: 1128, l4: 1396 }, dr = (1 - outCubic(pr(t, 0, 4.4))) * 26;
  if (t < T.out + 1) { const e = T.out;
    drawLine(c, L.l1, 540, B.l1 + dr, t, T.l1, { ex: e }); drawLine(c, L.l2, 540, B.l2 + dr, t, T.l2, { fill: GOLD, ex: e + .04 }); drawLine(c, L.l3, 540, B.l3 + dr, t, T.l3, { fill: GOLD, ex: e + .08 });
    drawLine(c, L.l4, 540, B.l4 + dr, t, T.l4, { ex: e }); }
  // faixa -> selo -> enfeite pendurado
  const u = inOut(pr(t, T.out + .05, .85)), bigS = .74, sc = lerp(lerp(.965, bigS, u), F.s, v), cx = 540, cy = lerp(lerp(B.rib + dr + 21, 880, u), F.cy, v);
  const sw = flat ? 0 : (t < T.swing ? 0 : (2.9 * Math.exp(-.62 * (t - T.swing)) * Math.sin(2 * Math.PI * .42 * (t - T.swing)) + .45 * Math.sin(t * 1.15) * pr(t, T.swing, 3)) * Math.PI / 180);
  c.save(); c.translate(540, -60); c.rotate(sw); c.translate(-540, 60);
  const cp = outCubic(pr(t, T.cord, .75)), topY = cy - 660 * sc;
  if (cp > 0) { const y1 = lerp(-60, topY - 30, cp); c.strokeStyle = '#E9A64E'; c.lineWidth = 5; c.beginPath(); c.moveTo(cx, -70); c.lineTo(cx, y1); c.stroke(); c.strokeStyle = 'rgba(255,240,200,.8)'; c.lineWidth = 1.6; c.beginPath(); c.moveTo(cx - 1, -70); c.lineTo(cx - 1, y1); c.stroke(); }
  if (t > T.wreath) { c.save(); c.translate(cx, cy); const z = sc / F.s; c.scale(z, z); c.shadowColor = 'rgba(12,1,0,.35)'; wreath(c, t); c.restore(); }
  c.save(); c.translate(cx, cy); c.scale(sc, sc); seal(c, t); ribbon(c, t, sc); c.restore();
  if (cp > 0) { const k = spring(t - T.cord - .45, 2, 6.5); if (k > 0) { c.save(); c.translate(cx, topY + 4); c.scale(k, k); const g = c.createLinearGradient(-26, 0, 26, 0); [[0, '#8A4A17'], [.35, '#FFE3A2'], [.6, '#E59A43'], [1, '#8A4A17']].forEach(s => g.addColorStop(...s)); c.strokeStyle = '#F0B45E'; c.lineWidth = 5; c.beginPath(); c.arc(0, -36, 11, 0, 7); c.stroke(); c.fillStyle = g; c.beginPath(); c.roundRect(-25, -27, 50, 32, 6); c.fill(); c.restore(); } }
  const bk = spring(t - T.bow, 1.7, 5.6); if (bk > 0) { c.save(); c.translate(cx, cy + 252); c.scale(bk * .54, bk * .54); c.shadowColor = 'rgba(12,1,0,.5)'; c.shadowBlur = 18 * S; c.shadowOffsetY = 8 * S; c.drawImage(bow, -240, -140); c.restore(); }
  if (!flat) { const sh = pr(t, T.shine, 1.1); if (sh > 0 && sh < 1) { c.save(); c.beginPath(); c.ellipse(cx, cy, 606 * sc, 626 * sc, 0, 0, 7); c.clip(); const x = lerp(cx - 330, cx + 330, inOut(sh)), g = c.createLinearGradient(x - 70, 0, x + 70, 40); g.addColorStop(0, 'rgba(255,236,190,0)'); g.addColorStop(.5, 'rgba(255,240,205,.75)'); g.addColorStop(1, 'rgba(255,236,190,0)'); c.fillStyle = g; c.fillRect(cx - 300, cy - 300, 600, 600); c.restore(); } }
  c.restore();
  // título e mensagem
  drawLine(c, L.title, 540, F.title, t, T.title, { fill: GOLD, st: .045, d: .95 }); if (!flat) { shineLine(c, L.title, 540, F.title, inOut(pr(t, T.title + 1.0, 1.1))); shineLine(c, L.title, 540, F.title, inOut(pr(t, T.shine + .15, 1.2))); }
  L.msg.forEach((q, i) => drawLine(c, q, 540, F.msg[i], t, T.msg + i * .14, { st: .009, d: .8 }));
  packs(c, t, flat); side(c, t);
  c.restore();
  // acabamento: vinheta e grão (evita faixas nos degradês)
  const g = c.createRadialGradient(540, 900, 620, 540, 940, 1240); g.addColorStop(0, 'rgba(12,1,0,0)'); g.addColorStop(1, 'rgba(12,1,0,.55)'); c.fillStyle = g; c.fillRect(0, 0, W, H);
}
function finish(c, t) { c.save(); c.setTransform(1, 0, 0, 1, 0, 0); c.globalCompositeOperation = 'overlay'; c.globalAlpha = .035; const o = Math.floor(hash(Math.round(t * 30)) * 256); for (let y = -o; y < main.height; y += 256) for (let x = -o; x < main.width; x += 256) c.drawImage(grainTile, x, y); c.restore(); }

window.renderAt = (t, n = 1, sh = .5 / 30) => {
  for (let k = 0; k < n; k++) { draw(bctx, Math.max(0, n === 1 ? t : t + ((k + .5) / n - .5) * sh)); mctx.globalAlpha = 1 / (k + 1); mctx.drawImage(buf, 0, 0); }
  mctx.globalAlpha = 1; finish(mctx, t);
};
window.renderFlyer = () => { draw(bctx, 12.4, true); mctx.drawImage(buf, 0, 0); finish(mctx, 0); };
window.TL = { DUR, T };

(async () => {
  await Promise.all([...NAMES.map(load), ...[600, 700, 900].map(w => document.fonts.load(`${w} 100px Mont`, 'FELIZ NATAL ÃÁ'))]);
  const s = IMG.selo_cor, cut = (rects, inv) => { const c = mk(1115, 1154), x = c.getContext('2d'); if (inv) { x.drawImage(s, 0, 0); rects.forEach(r => x.clearRect(...r)); } else rects.forEach(r => x.drawImage(s, ...r, ...r)); return c; };
  RIB = mk(RB[2], RB[3]); RIB.getContext('2d').drawImage(s, ...RB, 0, 0, RB[2], RB[3]);
  const TOP = [230, 225, 660, 176], BOT = [220, 725, 690, 190]; SEAL = { ring: cut([RB, TOP, BOT], true), top: cut([TOP]), bot: cut([BOT]) };
  for (const n of NAMES.slice(0, 6)) { const im = IMG[n], c = mk(im.width, im.height / 2), x = c.getContext('2d'); x.save(); x.scale(1, -1); x.drawImage(im, 0, -im.height); x.restore(); x.globalCompositeOperation = 'destination-in'; const g = x.createLinearGradient(0, 0, 0, c.height); g.addColorStop(0, 'rgba(0,0,0,.9)'); g.addColorStop(.75, 'rgba(0,0,0,0)'); x.fillStyle = g; x.fillRect(0, 0, c.width, c.height); REF[n] = c; }
  L = { l1: mkLine('QUE NÃO FALTE', 900, 0, 880), l2: mkLine('AMOR,', 900, 0, 880), l3: mkLine('UNIÃO E', 900, 0, 880), l4: mkLine('NA SUA MESA', 900, 0, 880), title: mkLine('FELIZ NATAL', 900, 0, 930),
    msg: [mkLine('Que não falte amor, união e', 600, 40), mkLine('Bom Gosto na sua mesa.', 700, 40)] };
  window.ready = true;
})().catch(e => { window.initError = String(e); });
