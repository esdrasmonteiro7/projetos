// Lower third — fully deterministic, driven by renderFrame(t)
const NAME = 'Paulo Monteiro';
const SUB = 'PASTOR DA CONGREGAÇÃO FILADÉLFIA';
const DUR = 9.0;

const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const P = (t, a, b) => cl((t - a) / (b - a));
const sm = (x) => x * x * (3 - 2 * x);
const oQ = (x) => 1 - Math.pow(1 - x, 5);
const iQ = (x) => x ** 5;
const oC = (x) => 1 - Math.pow(1 - x, 3);
const iC = (x) => x * x * x;
const ioC = (x) => (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2);
const oB = (x, s = 1.70158) => 1 + (s + 1) * Math.pow(x - 1, 3) + s * Math.pow(x - 1, 2);
const iB = (x, s = 1.70158) => (s + 1) * x * x * x - s * x * x;
const $ = (id) => document.getElementById(id);

const E = { cx: 274, r: 84 };
const L = {};
let nameChars = [], subChars = [];

function build() {
  const nm = $('name');
  nm.style.overflow = 'hidden';
  nameChars = [...NAME].map((ch) => { const s = document.createElement('span'); s.className = 'c'; s.textContent = ch === ' ' ? ' ' : ch; nm.appendChild(s); return s; });
  const sb = $('sub');
  subChars = [...SUB].map((ch) => { const s = document.createElement('span'); s.className = 'c'; s.textContent = ch; sb.appendChild(s); return s; });
  // layout
  L.textX = E.cx + E.r + 34;
  nm.style.left = L.textX + 'px';
  L.nameW = nm.scrollWidth;
  nm.style.width = (L.nameW + 4) + 'px';
  L.divX = L.textX + L.nameW + 40;
  $('divider').style.left = L.divX + 'px';
  L.wmX = L.divX + 2 + 36;
  L.wmW = Math.round(48 * 594 / 100);
  $('wordmark').style.left = L.wmX + 'px';
  $('wordmark').style.width = L.wmW + 'px';
  L.plateL = E.cx; L.plateR = 2 * Math.round((L.wmX + L.wmW + 44) / 2); L.plateW = L.plateR - L.plateL;
  Object.assign($('plate').style, { left: L.plateL + 'px', width: L.plateW + 'px' });
  Object.assign($('hair').style, { left: L.plateL + 'px', width: L.plateW + 'px' });
  L.subX = E.cx + E.r + 30;
  sb.style.left = L.subX + 'px';
  L.subW = sb.scrollWidth;
  L.barL = E.cx; L.barW = 2 * Math.round((L.subX + L.subW + 32 - L.barL) / 2);
  Object.assign($('bar').style, { left: L.barL + 'px', width: L.barW + 'px' });
  L.C1 = 2 * Math.PI * 79.5; L.C2 = 2 * Math.PI * 71.5;
  $('ring').setAttribute('stroke-dasharray', L.C1.toFixed(2));
  $('ring2').setAttribute('stroke-dasharray', L.C2.toFixed(2));
}

const blur = (b) => (b > 0.05 ? `blur(${b.toFixed(2)}px)` : 'none');

function renderFrame(t) {
  // ---------- emblem
  const inE = oB(P(t, 0.2, 0.82), 1.45), outE = iB(P(t, 8.12, 8.58), 1.6);
  const es = Math.max(0, inE * (1 - outE));
  const er = (1 - oC(P(t, 0.2, 0.95))) * -110 + outE * 70;
  const em = $('emblem');
  em.style.transform = `scale(${es.toFixed(4)}) rotate(${er.toFixed(2)}deg)`;
  em.style.opacity = (sm(P(t, 0.2, 0.34)) * (1 - sm(P(t, 8.42, 8.58)))).toFixed(4);
  $('ring').setAttribute('stroke-dashoffset', (L.C1 * (1 - ioC(P(t, 0.3, 1.15)))).toFixed(2));
  $('ring2').setAttribute('stroke-dashoffset', (-L.C2 * (1 - ioC(P(t, 0.48, 1.25)))).toFixed(2));
  document.querySelector('#gold').setAttribute('gradientTransform', `rotate(${(t * 38).toFixed(2)} 84 84)`);
  const dp = P(t, 0.5, 1.12), dov = $('dove');
  dov.style.opacity = sm(P(t, 0.5, 0.74)).toFixed(4);
  const fl = sm(P(t, 1.0, 1.6));
  dov.style.transform = `translateY(${((1 - oC(dp)) * 12 + Math.sin(t * 1.7) * 1.6 * fl).toFixed(2)}px) scale(${(0.72 + 0.28 * oB(dp, 1.3)).toFixed(4)}) rotate(${(Math.sin(t * 1.1) * 1.2 * fl).toFixed(2)}deg)`;
  dov.style.filter = blur((1 - oC(dp)) * 6);
  const fp = P(t, 0.62, 1.15), fla = $('flames');
  const flick = 1 + (0.045 * Math.sin(t * 11.3) + 0.03 * Math.sin(t * 17.9 + 1) + 0.02 * Math.sin(t * 6.1 + 2)) * fl;
  fla.style.opacity = sm(P(t, 0.62, 0.8)).toFixed(4);
  fla.style.transform = `scaleY(${(oC(fp) * flick).toFixed(4)}) scaleX(${(1 + 0.012 * Math.sin(t * 8.7) * fl).toFixed(4)})`;
  fla.style.filter = `brightness(${(1 + 0.09 * Math.sin(t * 13.1) * fl).toFixed(3)})`;

  // ---------- name plate (wipe from behind the emblem)
  const f = oQ(P(t, 0.6, 1.38)) * (1 - iQ(P(t, 7.85, 8.38)));
  $('plate').style.clipPath = `inset(0 ${((1 - f) * 100).toFixed(3)}% 0 0)`;
  $('plate').style.visibility = f > 0.0005 ? 'visible' : 'hidden';
  const edge = $('edge');
  edge.style.left = (L.plateL + f * L.plateW - 5).toFixed(2) + 'px';
  edge.style.opacity = (sm(P(t, 0.6, 0.68)) * (1 - sm(P(t, 1.2, 1.45))) + sm(P(t, 7.85, 7.92)) * (1 - sm(P(t, 8.28, 8.38)))).toFixed(4);
  const shineP = t < 4 ? ioC(P(t, 2.0, 2.95)) : ioC(P(t, 5.3, 6.25));
  document.querySelector('#plate .shine').style.left = (-220 + (L.plateW + 440) * shineP).toFixed(1) + 'px';

  // name letters slide up out of the plate edge
  const n = nameChars.length;
  nameChars.forEach((s, i) => {
    const t0 = 0.9 + i * 0.03, p = P(t, t0, t0 + 0.62), e = oQ(p);
    const to = 7.55 + (n - 1 - i) * 0.012, q = iC(P(t, to, to + 0.34));
    s.style.transform = `translateY(${((1 - e) * 105 - q * 110).toFixed(2)}%)`;
    s.style.opacity = (sm(P(t, t0, t0 + 0.28)) * (1 - q)).toFixed(4);
    s.style.filter = blur((1 - e) * 3 + q * 3);
  });
  // divider + wordmark
  const dv = oQ(P(t, 1.22, 1.7)) * (1 - iC(P(t, 7.6, 7.85)));
  $('divider').style.transform = `scaleY(${dv.toFixed(4)})`;
  const wp = oQ(P(t, 1.36, 2.05)), wq = iC(P(t, 7.58, 7.92));
  const wm = $('wordmark');
  wm.style.clipPath = `inset(0 ${((1 - wp) * 100).toFixed(3)}% 0 ${(wq * 100).toFixed(3)}%)`;
  wm.style.transform = `translateX(${((1 - wp) * 16 - wq * 10).toFixed(2)}px)`;
  wm.style.opacity = (sm(P(t, 1.36, 1.6)) * (1 - wq)).toFixed(4);

  // ---------- gold hairline + subtitle bar
  $('hair').style.transform = `scaleX(${(oQ(P(t, 1.0, 1.66)) * (1 - iQ(P(t, 7.9, 8.36)))).toFixed(4)})`;
  const f2 = oQ(P(t, 1.06, 1.75)) * (1 - iQ(P(t, 7.75, 8.25)));
  $('bar').style.clipPath = `inset(0 ${((1 - f2) * 100).toFixed(3)}% 0 0)`;
  $('bar').style.visibility = f2 > 0.0005 ? 'visible' : 'hidden';
  const bs = t < 4 ? ioC(P(t, 2.35, 3.2)) : ioC(P(t, 5.65, 6.5));
  document.querySelector('#bar .shine').style.left = (-180 + (L.barW + 360) * bs).toFixed(1) + 'px';
  subChars.forEach((s, i) => {
    const t0 = 1.3 + i * 0.017, p = P(t, t0, t0 + 0.46), e = oC(p);
    const to = 7.55 + i * 0.006, q = iC(P(t, to, to + 0.24));
    s.style.opacity = (sm(P(t, t0, t0 + 0.3)) * (1 - q)).toFixed(4);
    s.style.transform = `translate(${((1 - e) * -10).toFixed(2)}px, ${(q * 9).toFixed(2)}px)`;
    s.style.filter = blur((1 - e) * 4 + q * 3);
  });
  return true;
}

window.renderFrame = renderFrame;
window.DUR = DUR;
(async () => {
  await Promise.all([document.fonts.load('600 60px "Playfair"'), document.fonts.load('600 21px "Inter Display"')]);
  await document.fonts.ready;
  await Promise.all([...document.images].map((im) => (im.complete ? 1 : new Promise((r) => (im.onload = r)))));
  build();
  renderFrame(0);
  if (location.search.includes('preview')) document.body.classList.add('preview');
  const m = location.search.match(/t=([0-9.]+)/);
  if (m) renderFrame(parseFloat(m[1]));
  window.ready = true;
})();
