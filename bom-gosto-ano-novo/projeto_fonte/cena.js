// Bom Gosto · Ano Novo 2027: uma única cena em canvas 2D. renderAt(t) desenha o instante t (s); renderFlyer() desenha a arte final parada.
const A = new URLSearchParams(location.search).get('a') || '../../bom-gosto-natal/projeto_fonte/assets/';
const W = 1080, H = 1920, S = Number(new URLSearchParams(location.search).get('s') || 1);
const DUR = 14.4;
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
  l1: .25, l2: .85, l3: 1.40, rib: 1.95, out: 3.70,                  // "2026 foi bom. 2027 vai ter muito mais Bom Gosto"
  cd: 4.35, step: .72,                                              // 3, 2, 1
  burst: 6.51, rib2: 6.72, txt: 6.92, move: 7.45, moveD: 1.15,      // vira o ano: anel da contagem -> selo -> zero de 2027
  dig: 7.92, title: 8.45, msg: 9.05, packs: 9.30, shine: 11.5,
};
const COL = { cream: '#FBEFD6', vinho: '#6A1511' };
const GOLD = [[0, '#FFE6AE'], [.5, '#F6B259'], [1, '#E2742B']], RED = [[0, '#EE4A34'], [.5, '#C62A1D'], [1, '#7C120D']], WINE = [[0, '#B02A1F'], [1, '#6A1511']];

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
const ball = (() => { const c = mk(240, 240), x = c.getContext('2d'), g = x.createRadialGradient(86, 78, 6, 120, 120, 116);
  g.addColorStop(0, '#FFF6D8'); g.addColorStop(.25, '#FFD88C'); g.addColorStop(.62, '#DE8B35'); g.addColorStop(1, '#6E3310'); x.fillStyle = g; x.beginPath(); x.arc(120, 120, 114, 0, 7); x.fill();
  const r = x.createRadialGradient(140, 170, 10, 140, 170, 70); r.addColorStop(0, 'rgba(255,190,110,.55)'); r.addColorStop(1, 'rgba(255,190,110,0)'); x.fillStyle = r; x.beginPath(); x.arc(120, 120, 112, 0, 7); x.fill(); return c; })();
const WHEAT = [makeWheat(1), makeWheat(2.4), makeWheat(4)];
const grainTile = (() => { const c = mk(256, 256), x = c.getContext('2d'), d = x.createImageData(256, 256);
  for (let i = 0; i < 65536; i++) { const v = hash(i * 1.37) * 255; d.data.set([v, v, v, 255], i * 4); } x.putImageData(d, 0, 0); return c; })();

const lum = (() => { const c = mk(200, 200), x = c.getContext('2d'), g = x.createRadialGradient(100, 100, 0, 100, 100, 98);   // bokeh claro (sobre creme)
  g.addColorStop(0, 'rgba(255,255,250,.55)'); g.addColorStop(.85, 'rgba(255,255,250,.75)'); g.addColorStop(1, 'rgba(255,255,250,0)'); x.fillStyle = g; x.fillRect(0, 0, 200, 200); return c; })();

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
const load = n => new Promise((ok, no) => { const i = new Image(); i.onload = () => { IMG[n] = i; ok(); }; i.onerror = () => no(n); i.src = `${A}${n}.png`; });
let RIB, SEAL, L = {};
const RB = [60, 402, 995, 304];                                              // recorte da faixa dentro do selo (px do PNG)
const DG = [];

/* ---------- layout final (= flyer) ---------- */
const F = { s: .270, cy: 660, base: 782, title: 456, msg: [926, 994] };
const PK = [ // nome, x do centro, y da base, altura, ordem de entrada
  ['agua', 160, 1512, 340, 3, -.012], ['rosq', 920, 1512, 340, 4, .012], ['crak', 406, 1480, 346, 1, 0], ['pali', 676, 1480, 346, 2, 0],
  ['doce', 409, 1682, 316, 5, 0], ['aman', 673, 1682, 316, 6, 0]];
const BIG = { s: .55, cy: 860 };

/* ---------- fundos ---------- */
function night(c, t) {
  const g = c.createRadialGradient(540, 700, 40, 540, 860, 1280); g.addColorStop(0, '#7A1C14'); g.addColorStop(.42, '#4C0F0C'); g.addColorStop(.78, '#260605'); g.addColorStop(1, '#140202'); c.fillStyle = g; c.fillRect(-60, -60, W + 120, H + 120);
  c.save(); c.globalCompositeOperation = 'lighter';
  for (let i = 0; i < 24; i++) { const r = 24 + 74 * hash(i), y = (hash(i + 9) * 2100 - t * (6 + 10 * hash(i + 3)) + 4200) % 2100 - 90, x = hash(i + 20) * 1160 - 40 + 16 * Math.sin(t * .35 + i); c.globalAlpha = (.05 + .10 * hash(i + 50)) * (.75 + .25 * Math.sin(t * 1.1 + i * 2.1)); c.drawImage(bok, x - r, y - r, 2 * r, 2 * r); }
  for (let i = 0; i < 70; i++) { const y = (hash(i + 100) * 2000 + t * (18 + 42 * hash(i + 200))) % 2000 - 40, x = hash(i + 300) * W + 22 * Math.sin(t * .7 + i), r = 4 + 14 * hash(i + 400) ** 3; c.globalAlpha = .2 + .55 * Math.max(0, Math.sin(t * (1.2 + hash(i) * 1.6) + i * 2.4)); c.drawImage(glow, x - r, y - r, 2 * r, 2 * r); }
  c.restore();
}
function day(c, t) {
  const g = c.createRadialGradient(540, 660, 40, 540, 820, 1300); g.addColorStop(0, '#FFFDF6'); g.addColorStop(.42, '#FBF0D8'); g.addColorStop(.8, '#EFDAB0'); g.addColorStop(1, '#DFC188'); c.fillStyle = g; c.fillRect(-60, -60, W + 120, H + 120);
  c.save(); for (let i = 0; i < 22; i++) { const r = 30 + 80 * hash(i + 7), y = (hash(i + 19) * 2100 - t * (6 + 9 * hash(i + 3)) + 4200) % 2100 - 90, x = hash(i + 40) * 1160 - 40 + 14 * Math.sin(t * .35 + i); c.globalAlpha = .16 + .26 * hash(i + 60); c.drawImage(lum, x - r, y - r, 2 * r, 2 * r); } c.restore();
}

/* ---------- fogos de trigo: cada raio é uma espiga ---------- */
const FW = [ // x, y, raio, espigas, atraso, giro
  [190, 168, 232, 16, .10, .1], [886, 150, 250, 18, .24, .35], [540, 66, 165, 13, .42, .2]];
function burst(c, t, flat) {
  FW.forEach(([x, y, R, n, dl, rot], k) => { const t0 = T.burst + dl, p = flat ? 1 : outExpo(pr(t, t0, 1.5)); if (p <= 0) return; const q = flat ? 1 : 1 + .012 * (t - t0);
    c.save(); c.translate(x, y); c.rotate(rot + (flat ? 0 : (1 - p) * .35)); c.scale(q, q);
    const g = c.createRadialGradient(0, 0, 0, 0, 0, R * 1.05); g.addColorStop(0, 'rgba(255,214,130,.75)'); g.addColorStop(.35, 'rgba(255,205,120,.30)'); g.addColorStop(1, 'rgba(255,205,120,0)'); c.globalAlpha = p; c.fillStyle = g; c.beginPath(); c.arc(0, 0, R * 1.05, 0, 7); c.fill();
    for (let i = 0; i < n; i++) { const im = WHEAT[(i + k) % 3], h = R * (i % 2 ? .60 : .74) * (.35 + .65 * p), w = im.width * h / im.height * 1.05, a = i / n * Math.PI * 2;
      c.save(); c.rotate(a); c.globalAlpha = Math.min(1, p * 1.4); c.drawImage(im, -w / 2, -R * .16 * p - h, w, h); c.restore();
      const a2 = a + Math.PI / n; c.strokeStyle = '#D98A35'; c.lineWidth = 3; c.lineCap = 'round'; c.globalAlpha = .75 * p; c.beginPath(); c.moveTo(Math.sin(a2) * R * .28 * p, -Math.cos(a2) * R * .28 * p); c.lineTo(Math.sin(a2) * R * .62 * p, -Math.cos(a2) * R * .62 * p); c.stroke();
      c.globalAlpha = p; c.fillStyle = i % 2 ? '#C62A1D' : '#E9A64E'; c.beginPath(); c.arc(Math.sin(a2) * R * .74 * p, -Math.cos(a2) * R * .74 * p, R * .026, 0, 7); c.fill(); }
    c.fillStyle = '#F6C172'; c.beginPath(); c.arc(0, 0, R * .055 * p, 0, 7); c.fill(); c.restore(); });
}
// estouros pequenos ao fundo, só no vídeo
const POP = [[120, 560, 8.7], [968, 520, 9.3], [330, 150, 10.4], [730, 120, 11.0], [90, 330, 11.8], [990, 380, 12.3]];
function pops(c, t) { for (const [x, y, t0] of POP) { const u = pr(t, t0, 1.1); if (u <= 0 || u >= 1) continue; const p = outExpo(u), a = 1 - inCubic(u); c.save(); c.translate(x, y); c.globalAlpha = a; for (let i = 0; i < 18; i++) { const an = i / 18 * 6.283 + x, r = 105 * p * (i % 2 ? 1 : .68); c.strokeStyle = i % 3 ? '#E2913C' : '#C62A1D'; c.lineWidth = 3.4; c.lineCap = 'round'; c.beginPath(); c.moveTo(Math.cos(an) * r * .72, Math.sin(an) * r * .72 + 18 * u * u); c.lineTo(Math.cos(an) * r, Math.sin(an) * r + 18 * u * u); c.stroke(); } c.restore(); } }

/* ---------- confete e serpentina ---------- */
const CC = [['#F2B65F', '#C97A26'], ['#FFDf9B', '#D99A3E'], ['#E23A28', '#9A1C13'], ['#8E1D15', '#5E0F0B'], ['#F08A3C', '#BE5A1C']];
const zona = (x, y, x0, x1, y0, y1, m) => clamp((Math.min(x - x0, x1 - x, y - y0, y1 - y) + m + 40) / 40);
const quiet = (x, y, m = 0) => 1 - .92 * Math.max(zona(x, y, 90, 990, 868, 1012, m), zona(x, y, 90, 990, 376, 462, m));    // some aos poucos perto dos textos
function piece(c, x, y, i, ph, a) {
  const [f, b] = CC[i % 5], w = 11 + 9 * hash(i + 11), h = w * (1.3 + .7 * hash(i + 12)), k = Math.cos(ph); c.save(); c.translate(x, y); c.rotate(hash(i + 13) * 6.28 + ph * .3); c.scale(1, Math.abs(k) * .92 + .08); c.globalAlpha = a; c.fillStyle = k > 0 ? f : b;
  if (i % 4 === 0) { c.beginPath(); c.arc(0, 0, w * .55, 0, 7); c.fill(); } else c.fillRect(-w / 2, -h / 2, w, h); c.restore();
}
function curl(c, x, y, i, ph, a) {
  const [f, b] = CC[(i * 2) % 5]; c.save(); c.translate(x, y); c.rotate(-.7 + 1.4 * hash(i + 5) + .15 * Math.sin(ph)); c.globalAlpha = a; c.lineCap = 'round';
  for (const back of [1, 0]) for (let k = 0; k < 54; k++) { const q = k * .24 + ph, fr = Math.cos(q + .12) > 0; if (fr === !!back) continue; c.strokeStyle = fr ? f : b; c.lineWidth = 7.5; c.beginPath(); c.moveTo(Math.sin(q) * 14, k * 2.2 - 58 + 5 * Math.cos(q)); c.lineTo(Math.sin(q + .24) * 14, (k + 1) * 2.2 - 58 + 5 * Math.cos(q + .24)); c.stroke(); } c.restore();
}
function confetti(c, t, flat) {
  const tau = t - T.burst;
  if (!flat && tau > 0) for (let i = 0; i < 150; i++) {                       // explosão do meio, com arrasto e queda
    const an = hash(i + 500) * 6.283, V = 500 + 1900 * hash(i + 501), k = 2.3, e = (1 - Math.exp(-k * tau)) / k, vt = 120 + 130 * hash(i + 502), x = 540 + Math.cos(an) * V * e + 18 * Math.sin(tau * 2 + i), y = 820 + Math.sin(an) * V * e * 1.25 - 120 * e + vt * (tau - e); if (y > H + 40) continue;
    const a = clamp(tau * 8) * quiet(x, y, i % 11 ? 0 : 48); if (i % 11 === 0) curl(c, x, y, i, tau * 3 + i, a); else piece(c, x, y, i, tau * (3 + 5 * hash(i + 503)) + i, a); }
  for (let i = 0; i < 64; i++) {                                              // chuva leve e contínua
    const sp = 70 + 70 * hash(i + 602), t1 = flat ? 9.8 : t, st = T.burst + 1.1, y = ((hash(i + 600) * 2080 + (t1 - st) * sp) % 2080) - 70, x = hash(i + 601) * W + 24 * Math.sin(t1 * .9 + i), born = flat ? 1 : pr(t, st + hash(i + 604) * 1.6, .8); if (born <= 0) continue;
    const low = 1 - .75 * clamp((y - 1080) / 120), a = born * quiet(x, y, i % 9 ? 0 : 48) * low; if (i % 9 === 0) curl(c, x, y, i, t1 * 2 + i, a); else piece(c, x, y, i, t1 * (2 + 3 * hash(i + 603)) + i, a); }
}

/* ---------- contagem regressiva ---------- */
function countdown(c, t) {
  const R = 640 * BIG.s, u0 = outExpo(pr(t, T.cd - .35, .7)); if (u0 <= 0 || t > T.burst + .3) return;
  const u = clamp((t - T.cd) / T.step, 0, 2.9999), k = Math.floor(u), f = t < T.cd ? 0 : t >= T.burst - .001 ? 1 : u - k;
  c.save(); c.translate(540, BIG.cy); c.scale(.7 + .3 * u0, .7 + .3 * u0); c.globalAlpha = u0;
  c.strokeStyle = 'rgba(246,178,89,.20)'; c.lineWidth = 16; c.beginPath(); c.arc(0, 0, R, 0, 7); c.stroke();
  for (let i = 0; i < 60; i++) { const a = i / 60 * 6.2832, on = i / 60 <= f; c.strokeStyle = on ? '#FFE0A0' : 'rgba(246,178,89,.28)'; c.lineWidth = i % 5 ? 3 : 6; c.beginPath(); c.moveTo(Math.sin(a) * (R - 26), -Math.cos(a) * (R - 26)); c.lineTo(Math.sin(a) * (R - (i % 5 ? 42 : 54)), -Math.cos(a) * (R - (i % 5 ? 42 : 54))); c.stroke(); }
  if (f > .002) { const e = -Math.PI / 2 + 6.2832 * f, g = c.createLinearGradient(-R, -R, R, R); [[0, '#FFE9B4'], [.5, '#F0A34A'], [1, '#FFD588']].forEach(s => g.addColorStop(...s)); c.strokeStyle = g; c.lineWidth = 18; c.lineCap = 'round'; c.beginPath(); c.arc(0, 0, R, -Math.PI / 2, e); c.stroke(); c.globalCompositeOperation = 'lighter'; const x = Math.cos(e) * R, y = Math.sin(e) * R; c.drawImage(glow, x - 80, y - 80, 160, 160); c.globalCompositeOperation = 'source-over'; }
  const q = t - T.cd - k * T.step; if (t >= T.cd) { const a = outExpo(pr(q, 0, .42)), o = inCubic(pr(q, T.step - .16, .16)) * (k < 2 ? 1 : 0), z = lerp(1.5, 1, a) * (1 - .25 * o), D = L.num[k]; c.save(); c.globalAlpha = Math.min(1, a * 1.5) * (1 - o); c.translate(0, D.cap / 2 * z); c.scale(z, z); c.font = D.font; c.fillStyle = vgrad(c, D, GOLD); c.fillText(D.text, D.g[0].x, 0); c.restore(); }
  c.restore();
}

/* ---------- selo e faixa ---------- */
function rim(c, sc) {
  c.save(); c.shadowColor = 'rgba(90,30,8,.42)'; c.shadowBlur = 60 * S * sc; c.shadowOffsetY = 30 * S * sc; const e = c.createLinearGradient(-500, -600, 500, 600); [[0, '#FFE9B4'], [.3, '#D98A35'], [.5, '#FFE2A0'], [.72, '#B9671F'], [1, '#F9C97C']].forEach(s => e.addColorStop(...s)); c.fillStyle = e; c.beginPath(); c.arc(0, 0, 648, 0, 7); c.fill(); c.shadowColor = 'transparent';
  const g = c.createRadialGradient(-160, -230, 40, 0, 0, 640); g.addColorStop(0, '#FFFFFF'); g.addColorStop(.7, '#FFFDF7'); g.addColorStop(1, '#F6EAD0'); c.fillStyle = g; c.beginPath(); c.arc(0, 0, 612, 0, 7); c.fill(); c.restore();
}
function seal(c, t, sc) {
  rim(c, sc); const w = 1115, h = 1154, rp = inOut(pr(t, T.burst + .1, .6));
  if (rp > .002) { c.save(); if (rp < 1) { c.beginPath(); c.moveTo(0, 0); c.arc(0, 0, 900, -Math.PI / 2, -Math.PI / 2 + Math.PI * 2 * rp); c.closePath(); c.clip(); } c.drawImage(SEAL.ring, -w / 2, -h / 2); c.restore(); }
  for (const [im, k, dy] of [[SEAL.top, 0, 1], [SEAL.bot, .1, -1]]) { const p = outExpo(pr(t, T.txt + k, .6)); if (p > 0) { c.save(); c.globalAlpha = p; c.drawImage(im, -w / 2, -h / 2 + dy * 60 * (1 - p)); c.restore(); } }
}
function ribbon(c, p, q, sc) {
  if (p <= .003) return; const [x, , w, h] = RB; c.save(); c.translate(0, -22); c.scale(q, q); if (p < .999) { c.beginPath(); c.rect(-w / 2 * p, -h, w * p, 2 * h); c.clip(); }
  c.shadowColor = 'rgba(40,6,2,.36)'; c.shadowBlur = 26 * S * sc; c.shadowOffsetY = 12 * S * sc; c.drawImage(RIB, -w / 2 + (x + w / 2 - 557.5), -h / 2 + 1); c.restore();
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
    c.save(); c.globalAlpha = a * .75; c.translate(x, y + 3); const sh = c.createRadialGradient(0, 0, 4, 0, 0, w * .60); sh.addColorStop(0, 'rgba(110,55,14,.75)'); sh.addColorStop(1, 'rgba(110,55,14,0)'); c.scale(1, .12); c.fillStyle = sh; c.beginPath(); c.arc(0, 0, w * .60, 0, 7); c.fill(); c.restore();
    c.save(); c.globalAlpha = a * .26; c.translate(x, y + 2 + dy * .5); c.drawImage(REF[n], -w / 2, 0, w, h * .5); c.restore();
    c.save(); c.globalAlpha = a; c.translate(x, y + dy); c.rotate(rot + (1 - p) * .12 * (x < 540 ? -1 : 1)); c.scale(k, k); c.shadowColor = 'rgba(95,42,10,.45)'; c.shadowBlur = 24 * S; c.shadowOffsetY = 8 * S; c.drawImage(im, -w / 2, -h, w, h); c.shadowColor = 'transparent'; if (!flat) packGlint(c, im, w, h, inOut(pr(t, T.shine + .25 + x / W * .7, .9))); c.restore();
  }
}
function table(c, a) {
  if (a <= 0) return; c.save(); c.globalAlpha = a; let g = c.createLinearGradient(0, 1400, 0, H); g.addColorStop(0, 'rgba(226,190,122,0)'); g.addColorStop(.22, 'rgba(231,197,134,.55)'); g.addColorStop(1, 'rgba(214,166,96,.72)'); c.fillStyle = g; c.fillRect(-60, 1400, W + 120, H - 1340);
  c.translate(540, 1660); c.scale(1, .22); g = c.createRadialGradient(0, 0, 10, 0, 0, 760); g.addColorStop(0, 'rgba(255,248,226,.80)'); g.addColorStop(1, 'rgba(255,248,226,0)'); c.fillStyle = g; c.fillRect(-800, -900, 1600, 1800); c.restore();
}
const SIDE = []; for (const s of [-1, 1]) { [[-1.22, 236, 0], [-.92, 262, 1], [-.60, 240, 2]].forEach(([r, h, v]) => SIDE.push(['wheat', v, 540 + s * 350, 1706, h, -s * r])); for (let i = 0; i < 4; i++) SIDE.push(['curl', i + (s > 0 ? 4 : 0), 540 + s * [300, 352, 420, 478][i], 1716 + [6, 26, 10, 28][i], 1, s * [.9, 1.5, 1.2, 1.8][i]]); for (let i = 0; i < 9; i++) SIDE.push(['conf', i * 3 + (s > 0 ? 40 : 1), 540 + s * (270 + 250 * hash(i + s * 3 + 70)), 1704 + 62 * hash(i + s * 5 + 90), 1, 0]); }
function side(c, t, flat) {
  SIDE.forEach(([k, v, x, y, h, r], i) => { const p = flat ? 1 : spring(t - T.packs - .7 - (i % 16) * .035, 1.5, 6.5); if (p <= .003) return; c.save(); c.translate(x, y); c.scale(p, p);
    if (k === 'wheat') { c.rotate(r); c.shadowColor = 'rgba(95,42,10,.35)'; c.shadowBlur = 10 * S; c.shadowOffsetY = 5 * S; const im = WHEAT[v], w = im.width * h / im.height; c.drawImage(im, -w / 2, -h, w, h); }
    else if (k === 'curl') { c.rotate(r); c.scale(.8, .8); curl(c, 0, 0, v, v * 1.7, 1); } else { c.scale(1, .55); piece(c, 0, 0, v, .4 + v, 1); } c.restore(); });
}

/* ---------- quadro ---------- */
function draw(c, t, flat) {
  c.setTransform(S, 0, 0, S, 0, 0); c.imageSmoothingQuality = 'high';
  const bu = t - T.burst, r = flat ? 3000 : bu <= 0 ? 0 : 640 * BIG.s + outCubic(pr(t, T.burst, .55)) * 1150, zm = flat ? 1 : 1 + .045 * (1 - inOut(pr(t, T.burst, 7))); c.save(); c.translate(540, 930); c.scale(zm, zm); c.translate(-540, -930);
  if (r < 1450) {
    night(c, t); const B = { l1: 610, l2: 752, l3: 914, rib: 1096 }, dr = (1 - outCubic(pr(t, 0, 4.4))) * 26, e = T.out;
    if (t < T.out + 1) { drawLine(c, L.l1, 540, B.l1 + dr, t, T.l1, { ex: e }); drawLine(c, L.l2, 540, B.l2 + dr, t, T.l2, { fill: GOLD, ex: e + .04 }); drawLine(c, L.l3, 540, B.l3 + dr, t, T.l3, { fill: GOLD, ex: e + .08 });
      const p = outExpo(pr(t, T.rib, .95)) * (1 - inCubic(pr(t, e + .08, .36))); c.save(); c.translate(540, B.rib + dr + 21); c.scale(.965, .965); ribbon(c, p, 1 + .10 * (1 - spring(t - T.rib, 1.6, 5)), .965); c.restore(); }
    countdown(c, t);
  }
  if (r > 0) {                                                                // vira o ano: a luz abre a partir do anel
    c.save(); if (r < 1450) { const cy = BIG.cy; c.save(); c.globalCompositeOperation = 'lighter'; const g = c.createRadialGradient(540, cy, r * .9, 540, cy, r + 210); g.addColorStop(0, 'rgba(255,220,150,.95)'); g.addColorStop(1, 'rgba(255,170,80,0)'); c.fillStyle = g; c.beginPath(); c.arc(540, cy, r + 210, 0, 7); c.fill(); c.restore(); c.beginPath(); c.arc(540, cy, r, 0, 7); c.clip(); }
    day(c, t); burst(c, t, flat); if (!flat) pops(c, t); table(c, flat ? 1 : outCubic(pr(t, T.packs - .6, .9))); confetti(c, t, flat);
    const v = flat ? 1 : inOut5(pr(t, T.move, T.moveD)), kick = flat ? 0 : .10 * Math.exp(-7 * bu) * Math.cos(bu * 13), sc = lerp(BIG.s, F.s, v) * (1 + kick), x = lerp(540, L.zx, v), y = lerp(BIG.cy, F.cy, v);
    DG.forEach((d, i) => { const p = flat ? 1 : outExpo(pr(t, T.dig + Math.abs(i - .5) * .07, .95)); if (p <= 0) return; c.save(); c.globalAlpha = Math.min(1, p * 2); c.translate(lerp(x, d.x, p), lerp(y + d.L.cap / 2, F.base, p)); const z = .5 + .5 * p; c.scale(z, z); c.font = d.L.font; c.fillStyle = vgrad(c, d.L, RED); c.shadowColor = 'rgba(95,30,8,.38)'; c.shadowBlur = 22 * S; c.shadowOffsetY = 10 * S; c.fillText(d.L.text, d.L.g[0].x, 0); c.restore(); });
    c.save(); c.translate(x, y); c.scale(sc, sc); seal(c, flat ? 99 : t, sc); const p2 = flat ? 1 : outExpo(pr(t, T.rib2, .8)); ribbon(c, p2, flat ? 1 : 1 + .10 * (1 - spring(t - T.rib2, 1.7, 5.4)), sc);
    if (!flat) { const sh = pr(t, T.shine, 1.1); if (sh > 0 && sh < 1) { c.beginPath(); c.arc(0, 0, 612, 0, 7); c.clip(); const q = lerp(-900, 900, inOut(sh)), g = c.createLinearGradient(q - 220, 0, q + 220, 120); g.addColorStop(0, 'rgba(255,226,170,0)'); g.addColorStop(.5, 'rgba(255,232,185,.8)'); g.addColorStop(1, 'rgba(255,226,170,0)'); c.fillStyle = g; c.fillRect(-640, -640, 1280, 1280); } } c.restore();
    const o = flat ? 99 : t; drawLine(c, L.title, 540, F.title, o, T.title, { fill: WINE, st: .035, d: .9 }); drawLine(c, L.msg[0], 540, F.msg[0], o, T.msg, { fill: COL.vinho, st: .016, d: .8 }); drawLine(c, L.msg[1], 540, F.msg[1], o, T.msg + .2, { fill: COL.vinho, st: .009, d: .8 });
    if (!flat) for (const [i, d] of DG.entries()) shineLine(c, { ...d.L, g: d.L.g }, d.x, F.base, inOut(pr(t, T.shine + .1 + i * .16, .8)));
    packs(c, t, flat); side(c, t, flat); c.restore();
  }
  c.restore();
  const g = c.createRadialGradient(540, 900, 620, 540, 940, 1240), dk = r >= 1450 ? 'rgba(120,66,16,.30)' : r > 0 ? 'rgba(80,36,8,.25)' : 'rgba(12,1,0,.55)'; g.addColorStop(0, 'rgba(60,20,4,0)'); g.addColorStop(1, dk); c.fillStyle = g; c.fillRect(0, 0, W, H);
}
function finish(c, t) { c.save(); c.setTransform(1, 0, 0, 1, 0, 0); c.globalCompositeOperation = 'overlay'; c.globalAlpha = .035; const o = Math.floor(hash(Math.round(t * 30)) * 256); for (let y = -o; y < main.height; y += 256) for (let x = -o; x < main.width; x += 256) c.drawImage(grainTile, x, y); c.restore(); }

window.renderAt = (t, n = 1, sh = .5 / 30) => {
  for (let k = 0; k < n; k++) { draw(bctx, Math.max(0, n === 1 ? t : t + ((k + .5) / n - .5) * sh)); mctx.globalAlpha = 1 / (k + 1); mctx.drawImage(buf, 0, 0); }
  mctx.globalAlpha = 1; finish(mctx, t);
};
window.renderFlyer = () => { draw(bctx, 9.8, true); mctx.drawImage(buf, 0, 0); finish(mctx, 0); };
window.TL = { DUR, T };

(async () => {
  await Promise.all([...NAMES.map(load), ...[600, 700, 900].map(w => document.fonts.load(`${w} 100px Mont`, 'FELIZ ANO NOVO 2027 ÃÁ'))]);
  const s = IMG.selo_cor, cut = (rects, inv) => { const c = mk(1115, 1154), x = c.getContext('2d'); if (inv) { x.drawImage(s, 0, 0); rects.forEach(r => x.clearRect(...r)); } else rects.forEach(r => x.drawImage(s, ...r, ...r)); return c; };
  RIB = mk(RB[2], RB[3]); RIB.getContext('2d').drawImage(s, ...RB, 0, 0, RB[2], RB[3]);
  const TOP = [230, 225, 660, 176], BOT = [220, 725, 690, 190]; SEAL = { ring: cut([RB, TOP, BOT], true), top: cut([TOP]), bot: cut([BOT]) };
  for (const n of NAMES.slice(0, 6)) { const im = IMG[n], c = mk(im.width, im.height / 2), x = c.getContext('2d'); x.save(); x.scale(1, -1); x.drawImage(im, 0, -im.height); x.restore(); x.globalCompositeOperation = 'destination-in'; const g = x.createLinearGradient(0, 0, 0, c.height); g.addColorStop(0, 'rgba(0,0,0,.9)'); g.addColorStop(.75, 'rgba(0,0,0,0)'); x.fillStyle = g; x.fillRect(0, 0, c.width, c.height); REF[n] = c; }
  L = { l1: mkLine('2026 FOI BOM.', 900, 0, 880), l2: mkLine('2027 VAI TER', 900, 0, 880), l3: mkLine('MUITO MAIS', 900, 0, 880), num: ['3', '2', '1'].map(n => mkLine(n, 900, 470)),
    title: mkLine('FELIZ ANO NOVO', 900, 0, 860), msg: [mkLine('Ano novo, novo sabor.', 900, 62), mkLine('Que a sua mesa continue cheia de Bom Gosto.', 600, 37)] };
  // 2 [selo] 2 7: larguras reais dos algarismos, centralizado
  const D = ['2', '2', '7'].map(n => mkLine(n, 900, 335)), sd = 648 * 2 * F.s, gap = [-10, -8, 12], tot = D.reduce((a, d) => a + d.w, 0) + sd + gap[0] + gap[1] + gap[2]; let x = 540 - tot / 2;
  DG.push({ L: D[0], x: x + D[0].w / 2 }); x += D[0].w + gap[0]; L.zx = x + sd / 2; x += sd + gap[1]; DG.push({ L: D[1], x: x + D[1].w / 2 }); x += D[1].w + gap[2]; DG.push({ L: D[2], x: x + D[2].w / 2 }); L.tot = tot; F.cy = F.base - D[0].cap / 2;
  window.ready = true;
})().catch(e => { window.initError = String(e.stack || e); });
