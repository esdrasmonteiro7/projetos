// End card — green screen -> dark green premium background with IEADTEM + Filadélfia. Deterministic: renderFrame(t)
const DUR = 12.0, W = 1920, H = 1080;
const CX = 560, CY = 459;                 // iris centre = logo centre
const RMAX = Math.hypot(W - CX, H - CY) + 40;

const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const P = (t, a, b) => cl((t - a) / (b - a));
const sm = (x) => x * x * (3 - 2 * x);
const oQ = (x) => 1 - Math.pow(1 - x, 5);
const oC = (x) => 1 - Math.pow(1 - x, 3);
const ioC = (x) => (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2);
const ioQ4 = (x) => (x < 0.5 ? 8 * x ** 4 : 1 - Math.pow(-2 * x + 2, 4) / 2);
const oB = (x, s = 1.70158) => 1 + (s + 1) * Math.pow(x - 1, 3) + s * Math.pow(x - 1, 2);
const $ = (id) => document.getElementById(id);
function rng(seed) { let a = seed >>> 0; return () => { a |= 0; a = (a + 0x6d2b79f5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }

const bg = $('bg').getContext('2d');
const fx = $('fx').getContext('2d');

// ---------------- static assets: particles + grain tiles
const R = rng(7);
const parts = [];
for (let i = 0; i < 170; i++) {
  const z = R();
  parts.push({ x: R() * W, y: R() * H, z, s: 0.8 + z * 2.6, v: 6 + z * 22, ph: R() * 100, gold: R() < 0.7, bokeh: false });
}
for (let i = 0; i < 22; i++) parts.push({ x: R() * W, y: R() * H, z: R(), s: 10 + R() * 26, v: 4 + R() * 8, ph: R() * 100, gold: R() < 0.6, bokeh: true });
const grain = [];
for (let k = 0; k < 6; k++) {
  const c = document.createElement('canvas'); c.width = c.height = 256;
  const g = c.getContext('2d'), id = g.createImageData(256, 256), r2 = rng(100 + k);
  for (let i = 0; i < id.data.length; i += 4) { const v = 100 + r2() * 156; id.data[i] = id.data[i + 1] = id.data[i + 2] = v; id.data[i + 3] = 255; }
  g.putImageData(id, 0, 0); grain.push(c);
}

function irisR(t) {
  if (t < 0.7) return 0;
  const flare = 24 * oB(P(t, 0.7, 0.92), 2.2);
  return flare + (RMAX / 0.74 - 24) * ioQ4(P(t, 0.9, 2.25));
}

function drawBackground(t, r, frame) {
  bg.clearRect(0, 0, W, H);
  if (r <= 0.5) return;
  bg.save();
  bg.beginPath(); bg.arc(CX, CY, r, 0, Math.PI * 2); bg.clip();
  // base
  let g = bg.createRadialGradient(CX, CY, 0, CX, CY, 1550);
  g.addColorStop(0, '#13483a'); g.addColorStop(0.32, '#0c3329'); g.addColorStop(0.7, '#06211a'); g.addColorStop(1, '#02100c');
  bg.fillStyle = g; bg.fillRect(0, 0, W, H);
  // breathing glow behind the logo
  const br = 0.85 + 0.15 * Math.sin(t * 1.1);
  g = bg.createRadialGradient(CX, CY, 0, CX, CY, 560);
  g.addColorStop(0, `rgba(95,170,140,${0.2 * br})`); g.addColorStop(1, 'rgba(95,170,140,0)');
  bg.fillStyle = g; bg.fillRect(0, 0, W, H);
  // soft light top-right
  g = bg.createRadialGradient(1520 + 60 * Math.sin(t * 0.2), 120, 0, 1520, 120, 980);
  g.addColorStop(0, 'rgba(80,150,130,0.12)'); g.addColorStop(1, 'rgba(80,150,130,0)');
  bg.fillStyle = g; bg.fillRect(0, 0, W, H);
  // light rays from the upper left
  bg.globalCompositeOperation = 'lighter';
  for (let i = 0; i < 6; i++) {
    const a = -0.95 + i * 0.16 + 0.03 * Math.sin(t * 0.25 + i * 1.7);
    const len = 2600, wdt = 70 + i * 24;
    bg.save(); bg.translate(180, -260); bg.rotate(a);
    g = bg.createLinearGradient(0, 0, len, 0);
    const al = (0.035 + 0.02 * Math.sin(t * 0.6 + i * 2.1)) * (i % 2 ? 0.8 : 1.15);
    g.addColorStop(0, `rgba(205,245,225,${al})`); g.addColorStop(0.6, `rgba(205,245,225,${al * 0.4})`); g.addColorStop(1, 'rgba(205,245,225,0)');
    bg.fillStyle = g;
    bg.beginPath(); bg.moveTo(0, 0); bg.lineTo(len, -wdt); bg.lineTo(len, wdt); bg.closePath(); bg.fill();
    bg.restore();
  }
  // particles (gold dust + bokeh)
  const vis = sm(P(t, 1.4, 2.6));
  for (const p of parts) {
    let y = (p.y - p.v * t) % H; if (y < -40) y += H + 80; if (y < 0) y += H;
    const x = p.x + Math.sin(t * 0.4 + p.ph) * (8 + p.z * 14);
    const tw = 0.55 + 0.45 * Math.sin(t * (1.2 + p.z) + p.ph * 3);
    const col = p.gold ? '246,215,122' : '205,240,225';
    if (p.bokeh) {
      g = bg.createRadialGradient(x, y, 0, x, y, p.s);
      const a = 0.07 * tw * vis;
      g.addColorStop(0, `rgba(${col},${a})`); g.addColorStop(0.7, `rgba(${col},${a * 0.8})`); g.addColorStop(1, `rgba(${col},0)`);
      bg.fillStyle = g; bg.beginPath(); bg.arc(x, y, p.s, 0, Math.PI * 2); bg.fill();
    } else {
      const a = (0.25 + 0.6 * p.z) * tw * vis;
      g = bg.createRadialGradient(x, y, 0, x, y, p.s * 2.2);
      g.addColorStop(0, `rgba(${col},${a})`); g.addColorStop(0.35, `rgba(${col},${a * 0.6})`); g.addColorStop(1, `rgba(${col},0)`);
      bg.fillStyle = g; bg.beginPath(); bg.arc(x, y, p.s * 2.2, 0, Math.PI * 2); bg.fill();
    }
  }
  bg.globalCompositeOperation = 'source-over';
  // vignette
  g = bg.createRadialGradient(W * 0.42, H * 0.5, 300, W * 0.5, H * 0.5, 1250);
  g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, 'rgba(0,0,0,0.55)');
  bg.fillStyle = g; bg.fillRect(0, 0, W, H);
  // inner glow hugging the iris edge while it expands
  const edgeA = (1 - sm(P(t, 1.7, 2.1)));
  if (edgeA > 0.01) {
    g = bg.createRadialGradient(CX, CY, Math.max(0, r - 90), CX, CY, r);
    g.addColorStop(0, 'rgba(246,215,122,0)'); g.addColorStop(1, `rgba(246,215,122,${0.35 * edgeA})`);
    bg.fillStyle = g; bg.fillRect(0, 0, W, H);
  }
  // film grain (dither against banding)
  bg.globalAlpha = 0.045;
  const pat = bg.createPattern(grain[frame % grain.length], 'repeat');
  bg.save(); bg.translate((frame * 37) % 256, (frame * 91) % 256); bg.fillStyle = pat; bg.fillRect(-256, -256, W + 512, H + 512); bg.restore();
  bg.globalAlpha = 1;
  bg.restore();
}

function drawFx(t, r) {
  fx.clearRect(0, 0, W, H);
  // iris rings (opaque gold leading edge + trailing hairlines)
  if (r > 0.5 && r * 0.74 < RMAX + 12) {
    const lw = 7 * (1 - 0.3 * P(t, 1.5, 2.05));
    const g = fx.createLinearGradient(CX - r, CY - r, CX + r, CY + r);
    g.addColorStop(0, '#fff3b0'); g.addColorStop(0.35, '#f0c94a'); g.addColorStop(0.6, '#b9891d'); g.addColorStop(0.85, '#f6df7a'); g.addColorStop(1, '#cf9f2a');
    fx.strokeStyle = g; fx.lineWidth = lw;
    fx.beginPath(); fx.arc(CX, CY, Math.max(0.5, r - lw / 2), 0, Math.PI * 2); fx.stroke();
    if (r > 60) {
      fx.globalAlpha = 0.7; fx.lineWidth = 2;
      fx.beginPath(); fx.arc(CX, CY, r * 0.88, 0, Math.PI * 2); fx.stroke();
      fx.globalAlpha = 0.35; fx.lineWidth = 1;
      fx.beginPath(); fx.arc(CX, CY, r * 0.76, 0, Math.PI * 2); fx.stroke();
      fx.globalAlpha = 1;
    }
  }
  // flare core at the very start (opaque, sits on green)
  if (t > 0.7 && t < 1.1) {
    const k = oB(P(t, 0.7, 0.86), 2) * (1 - sm(P(t, 0.92, 1.1)));
    if (k > 0.01) {
      fx.fillStyle = '#fff6cf';
      fx.beginPath(); fx.arc(CX, CY, 11 * k, 0, Math.PI * 2); fx.fill();
    }
  }
  // final fade to black
  const f = sm(P(t, DUR - 0.75, DUR));
  if (f > 0) { fx.fillStyle = `rgba(0,0,0,${f})`; fx.fillRect(0, 0, W, H); }
}

const blur = (b) => (b > 0.05 ? `blur(${b.toFixed(2)}px)` : 'none');
function renderFrame(t, frame = Math.round(t * 60)) {
  const r = irisR(t);
  drawBackground(t, r, frame);
  const content = $('content');
  content.style.clipPath = r >= RMAX + 4 ? 'none' : `circle(${Math.max(0, r - 2).toFixed(1)}px at ${CX}px ${CY}px)`;
  content.style.visibility = r > 1 ? 'visible' : 'hidden';

  // ---- IEADTEM logo build
  const cp = P(t, 1.72, 2.4), ce = oQ(cp);
  const settle = sm(P(t, 2.6, 4.0));
  const ry = Math.sin(t * 0.45) * 4 * settle, rx = Math.cos(t * 0.38) * 2 * settle;
  const logo = $('logo');
  logo.style.opacity = sm(P(t, 1.72, 2.0)).toFixed(4);
  logo.style.transform = `translateY(${((1 - ce) * 34).toFixed(2)}px) scale(${(0.9 + 0.1 * ce).toFixed(4)}) rotateY(${ry.toFixed(3)}deg) rotateX(${rx.toFixed(3)}deg)`;
  logo.style.filter = blur((1 - ce) * 10);
  $('bannerRect').setAttribute('width', (246 * oQ(P(t, 2.02, 2.45))).toFixed(2));
  $('boxRect').setAttribute('height', (241 * oQ(P(t, 2.12, 2.72))).toFixed(2));
  const ip = oQ(P(t, 2.28, 2.85));
  const ied = $('ied');
  ied.setAttribute('transform', `translate(0 ${((1 - ip) * 42).toFixed(2)})`);
  ied.setAttribute('textLength', (214 + (1 - ip) * 30).toFixed(2));
  // dove flies in
  const dp = P(t, 2.42, 3.4), de = oQ(dp);
  const fl = sm(P(t, 3.3, 4.2));
  const dx = -150 * (1 - de), dy = -95 * (1 - de) + Math.sin(t * 1.3) * 1.6 * fl, rot = -16 * (1 - de) + Math.sin(t * 0.9) * 0.8 * fl, sc = 0.62 + 0.38 * oB(dp, 1.2);
  const dg = $('doveG');
  dg.setAttribute('transform', `translate(${(132 + dx).toFixed(2)} ${(149 + dy).toFixed(2)}) rotate(${rot.toFixed(2)}) scale(${sc.toFixed(4)}) translate(-132 -149)`);
  dg.style.opacity = sm(P(t, 2.42, 2.7)).toFixed(4);
  dg.style.filter = blur((1 - oC(dp)) * 5);
  // flames ignite + flicker
  const fp = P(t, 2.85, 3.45);
  const flick = 1 + (0.05 * Math.sin(t * 11.3) + 0.03 * Math.sin(t * 17.9 + 1) + 0.02 * Math.sin(t * 6.1 + 2)) * sm(P(t, 3.3, 3.8));
  const fg = $('flamesG');
  fg.setAttribute('transform', `translate(135 297) scale(${(1 + 0.012 * Math.sin(t * 8.7)).toFixed(4)} ${(Math.max(0.001, oB(fp, 1.6)) * flick).toFixed(4)}) translate(-135 -297)`);
  fg.style.opacity = sm(P(t, 2.85, 3.05)).toFixed(4);
  $('glow').style.opacity = (sm(P(t, 2.95, 3.5)) * (0.85 + 0.15 * Math.sin(t * 13.1))).toFixed(4);
  $('t1Rect').setAttribute('width', (270 * oQ(P(t, 3.05, 3.6))).toFixed(2));
  $('t2Rect').setAttribute('width', (270 * oQ(P(t, 3.18, 3.75))).toFixed(2));
  // light sweeps across the logo
  const sw = t < 7 ? ioC(P(t, 4.9, 5.75)) : ioC(P(t, 8.9, 9.75));
  document.querySelector('#sweep i').style.left = (-220 + 760 * sw).toFixed(1) + 'px';

  // ---- divider + Filadélfia wordmark
  const dv = oQ(P(t, 3.45, 4.05));
  $('divider').style.transform = `scaleX(${dv.toFixed(4)})`;
  const dots = oB(P(t, 3.85, 4.15), 2);
  for (const [id, x] of [['dotL', 490 - 16], ['dotR', 630 + 8]]) {
    const d = $(id); d.style.left = x + 'px';
    d.style.transform = `rotate(45deg) scale(${Math.max(0, dots).toFixed(4)})`;
  }
  const wp = P(t, 3.7, 4.55), we = oQ(wp);
  const wm = $('wm');
  wm.style.opacity = sm(P(t, 3.7, 4.0)).toFixed(4);
  wm.style.transform = `translateY(${((1 - we) * 18).toFixed(2)}px)`;
  wm.style.filter = blur((1 - we) * 8);
  wm.style.clipPath = `inset(0 ${((1 - oQ(P(t, 3.7, 4.35))) * 100).toFixed(3)}% 0 0)`;
  const ws = t < 7 ? ioC(P(t, 4.35, 5.2)) : ioC(P(t, 8.4, 9.25));
  document.querySelector('#wmSweep i').style.left = (-140 + 640 * ws).toFixed(1) + 'px';

  // ---- ghost dove watermark (right side)
  const gh = $('ghost');
  gh.style.opacity = (0.055 * sm(P(t, 2.6, 4.2))).toFixed(4);
  gh.style.transform = `translate(${(-t * 5).toFixed(2)}px, ${(Math.sin(t * 0.5) * 8).toFixed(2)}px) rotate(${(-6 + Math.sin(t * 0.3) * 1.5).toFixed(2)}deg)`;

  drawFx(t, r);
  return true;
}

window.renderFrame = renderFrame;
window.DUR = DUR;
(async () => {
  await Promise.all(['900 37px "Inter Display"', '600 20px "Inter Display"'].map((f) => document.fonts.load(f)));
  await document.fonts.ready;
  await Promise.all([...document.images].map((im) => (im.complete ? 1 : new Promise((r) => (im.onload = r)))));
  // SVG <image> elements: decode
  await Promise.all(['dove_full.png', 'flames_full.png', 'filadelfia.png'].map((s) => new Promise((res) => { const i = new Image(); i.onload = res; i.src = s; })));
  if (location.search.includes('preview')) document.body.classList.add('preview');
  renderFrame(0);
  window.ready = true;
})();
