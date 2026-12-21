// Seção D (70.3–96.73 s): perfil/grade de reels, timeline, 2D -> 3D, efeitos sonoros, vinil,
// avatar "sem abrir a boca", voz clonada, hub da Skill, "Comenta EDIÇÃO", Direct e o loop para o início.
import { T, div, place, pushOut, blurIn, comb, Glint, Cursor, Waveform, Playhead, Stroke, InputBar, ICON, starburstSVG, prog, kf, ease, mix, clamp01, seeded } from '../../../engine/components.js';
import { View3D, Keycap, Lens } from '../../../engine/objects3d.js';

const E = ease;
let UID = 0;
// Troque aqui pelo @ e pela foto de quem publica. A foto do criador original não é usada (avatar genérico).
const HANDLE = '@osantosslucas';

// ---------------------------------------------------------------- ilustrações (SVG) dos cards
const ART = {
  infinity: `<svg viewBox="0 0 200 120" width="100%" height="100%"><defs><linearGradient id="inf" x1="0" x2="1"><stop offset="0" stop-color="#777"/><stop offset=".3" stop-color="#fff"/><stop offset=".6" stop-color="#8a8a8a"/><stop offset="1" stop-color="#eee"/></linearGradient></defs>
    <path d="M100 60 C 70 20, 25 20, 25 60 C 25 100, 70 100, 100 60 C 130 20, 175 20, 175 60 C 175 100, 130 100, 100 60 Z" fill="none" stroke="url(#inf)" stroke-width="16" stroke-linecap="round"/></svg>`,
  cards: `<svg viewBox="0 0 200 140" width="100%" height="100%">${[0, 1, 2, 3, 4, 5].map((i) => `<rect x="${10 + i * 26}" y="${20 + (i % 2) * 8}" width="70" height="96" rx="8" fill="#111" stroke="#444" transform="rotate(${-12 + i * 5} ${45 + i * 26} 70)"/>`).join('')}
    <text x="135" y="82" font-family="Display" font-weight="900" font-size="44" fill="#fff" letter-spacing="-2">12x</text></svg>`,
  eye: (win = false, u = ++UID) => `<svg viewBox="0 0 200 300" width="100%" height="100%" preserveAspectRatio="xMidYMid slice"><defs><radialGradient id="iris${u}" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#111"/><stop offset=".32" stop-color="#151515"/><stop offset=".36" stop-color="#9a9a9a"/><stop offset=".75" stop-color="#5a5a5a"/><stop offset="1" stop-color="#222"/></radialGradient>
    <radialGradient id="skin${u}" cx="50%" cy="50%" r="70%"><stop offset="0" stop-color="#9a9a9a"/><stop offset="1" stop-color="#1e1e1e"/></radialGradient></defs>
    <rect width="200" height="300" fill="url(#skin${u})"/><ellipse cx="100" cy="160" rx="92" ry="54" fill="#e6e6e6"/><circle cx="100" cy="160" r="52" fill="url(#iris${u})"/>
    ${[...Array(36)].map((_, i) => `<line x1="100" y1="160" x2="${100 + Math.cos(i / 36 * 6.283) * 50}" y2="${160 + Math.sin(i / 36 * 6.283) * 50}" stroke="rgba(255,255,255,.12)" stroke-width="1"/>`).join('')}
    <circle cx="100" cy="160" r="${win ? 20 : 17}" fill="#050505"/>${win ? '<rect x="66" y="128" width="40" height="46" fill="#cfcfcf" opacity=".85"/><path d="M86 128v46M66 151h40" stroke="#555" stroke-width="3"/>' : '<rect x="76" y="136" width="18" height="16" fill="#fff" opacity=".85"/>'}
    <path d="M8 160 C 50 96, 150 96, 192 160" fill="none" stroke="#111" stroke-width="10"/></svg>`,
  headphones: `<svg viewBox="0 0 200 200" width="100%" height="100%"><path d="M40 120 V100 a60 60 0 0 1 120 0 V120" fill="none" stroke="#bbb" stroke-width="10"/>
    <rect x="26" y="108" width="34" height="62" rx="14" fill="#2a2a2a" stroke="#888" stroke-width="3"/><rect x="140" y="108" width="34" height="62" rx="14" fill="#2a2a2a" stroke="#888" stroke-width="3"/>
    <circle cx="43" cy="139" r="10" fill="#555"/><circle cx="157" cy="139" r="10" fill="#555"/></svg>`,
  globe: `<svg viewBox="0 0 200 200" width="100%" height="100%"><defs><radialGradient id="gl" cx="40%" cy="35%" r="70%"><stop offset="0" stop-color="#444"/><stop offset="1" stop-color="#050505"/></radialGradient></defs>
    <circle cx="100" cy="100" r="78" fill="url(#gl)" stroke="#777" stroke-width="3"/>${[-50, -25, 0, 25, 50].map((y) => `<ellipse cx="100" cy="${100 + y}" rx="${Math.sqrt(78 * 78 - y * y)}" ry="6" fill="none" stroke="rgba(255,255,255,.18)"/>`).join('')}
    ${[20, 45, 70].map((rx) => `<ellipse cx="100" cy="100" rx="${rx}" ry="78" fill="none" stroke="rgba(255,255,255,.18)"/>`).join('')}
    <path d="M70 60 q20 -10 30 10 q-6 20 -24 22 q-14 10 -8 30 q-16 -10 -14 -30 z M118 96 q20 -6 28 12 q-4 26 -24 36 q-6 -22 -4 -48z" fill="#bdbdbd"/></svg>`,
  trophy: `<svg viewBox="0 0 200 200" width="100%" height="100%"><defs><linearGradient id="tr" x1="0" x2="1"><stop offset="0" stop-color="#666"/><stop offset=".45" stop-color="#eee"/><stop offset="1" stop-color="#555"/></linearGradient></defs>
    <path d="M60 40 h80 v30 a40 40 0 0 1 -80 0z" fill="url(#tr)"/><path d="M60 50 h-22 a20 24 0 0 0 26 34 M140 50 h22 a20 24 0 0 1 -26 34" fill="none" stroke="#999" stroke-width="7"/>
    <rect x="92" y="108" width="16" height="26" fill="#888"/><rect x="66" y="134" width="68" height="18" rx="3" fill="#333"/></svg>`,
};

function Card(parent, { w = 220, h = 340, light = false } = {}) {
  const el = div(parent, '', { position: 'absolute', width: w + 'px', height: h + 'px', borderRadius: '20px', overflow: 'hidden',
    background: light ? 'linear-gradient(180deg,#fafafa,#e9e9e9)' : 'linear-gradient(180deg,#1c1c1c,#0b0b0b)', border: `2px solid ${light ? '#ddd' : '#3a3a3a'}`, boxShadow: '0 20px 40px rgba(0,0,0,.5)' });
  const layers = {};
  return {
    el,
    set: (p) => place(el, p),
    // conteúdo com crossfade entre "estados"
    face(name, html) { const l = div(el, '', { position: 'absolute', inset: '0', opacity: 0 }); l.innerHTML = html; layers[name] = l; return l; },
    show(weights) { for (const k in layers) layers[k].style.opacity = String(weights[k] || 0); },
  };
}
const label = (txt, { top = '70%', size = 30, weight = 800, color = '#f2f2f2', sub = '' } = {}) =>
  `<div style="position:absolute;left:0;right:0;top:${top};text-align:center;font-family:Display;font-weight:${weight};font-size:${size}px;letter-spacing:-0.05em;color:${color}">${sub ? `<div style="font-size:${size * 0.55}px;font-weight:500;opacity:.8">${sub}</div>` : ''}${txt}</div>`;

// Avatar genérico (silhueta) no lugar da foto do criador.
const AVATAR = (halftone = false, u = ++UID) => `<svg viewBox="0 0 200 200" width="100%" height="100%"><defs>
  <radialGradient id="avbg${u}" cx="50%" cy="40%" r="70%"><stop offset="0" stop-color="#f4f4f4"/><stop offset="1" stop-color="#cfcfcf"/></radialGradient>
  <pattern id="ht${u}" width="5" height="5" patternUnits="userSpaceOnUse"><rect width="5" height="5" fill="#d8d8d8"/><circle cx="2.5" cy="2.5" r="1.7" fill="#3a3a3a"/></pattern>
  <clipPath id="avc${u}"><circle cx="100" cy="100" r="100"/></clipPath></defs>
  <g clip-path="url(#avc${u})"><rect width="200" height="200" fill="${halftone ? `url(#ht${u})` : `url(#avbg${u})`}"/>
  <ellipse cx="104" cy="84" rx="38" ry="46" fill="#3a3a3a"/><path d="M66 70 q10 -40 50 -34 q30 6 26 40 q-8 -18 -36 -20 q-26 0 -40 14z" fill="#151515"/>
  <path d="M30 200 q8 -56 74 -60 q66 4 74 60z" fill="#151515"/></g></svg>`;

function tickBars(n, r1, seed) {
  const rnd = seeded(seed);
  return Array.from({ length: n }, (_, i) => ({ a: (i / n) * Math.PI * 2, b: rnd() }));
}

export default function sectionD(st) {
  // ------------------------------------------------------------ D1 cards -> perfil @ + grade de reels -> timeline
  st.scene(70.3, 75.35, (el) => {
    const hdr = div(el, '', { position: 'absolute', left: '0', top: '0' });
    const av = div(hdr, '', { position: 'absolute', left: '100px', top: '174px', width: '72px', height: '72px', borderRadius: '50%', overflow: 'hidden', boxShadow: '0 0 0 3px #eee' });
    av.innerHTML = AVATAR();
    const hn = T(hdr, HANDLE, { x: 360, y: 210, size: 50, weight: 800 });
    const C = [Card(el), Card(el, { light: true }), Card(el), Card(el)];
    C[0].face('inf', `<div style="position:absolute;left:18px;right:18px;top:70px;height:120px">${ART.infinity}</div>` + label('infinitos', { top: '64%', size: 34, sub: 'tokens' }));
    C[0].face('globe', `<div style="position:absolute;left:20px;right:20px;top:40px;height:180px">${ART.globe}</div>` + label('Jarvis', { top: '70%', size: 34 }));
    C[1].face('cards', `<div style="position:absolute;left:8px;right:8px;top:90px;height:150px">${ART.cards}</div>` + label('Parcelar em', { top: '22%', size: 18, weight: 500, color: '#111' }));
    C[1].face('trophy', `<div style="position:absolute;left:30px;right:30px;top:60px;height:150px">${ART.trophy}</div>` + label('A automação', { top: '68%', size: 28, color: '#111' }));
    C[2].face('eye', ART.eye(false) + label('Olha isso.', { top: '12%', size: 34 }));
    C[2].face('eye2', ART.eye(false) + label('no olho dela', { top: '72%', size: 26 }));
    C[2].face('win', ART.eye(true) + label('janela', { top: '8%', size: 32, sub: 'o reflexo da' }));
    C[3].face('onda', `<div style="position:absolute;left:20px;right:20px;top:90px;height:180px">${ART.headphones}</div>` + label('onda', { top: '12%', size: 56 }) +
      '<div style="position:absolute;left:70px;right:70px;bottom:26px;height:22px;border-radius:11px;background:#eee;font:700 11px Display;color:#111;text-align:center;line-height:22px">▸ Começar</div>');
    // timeline
    const tl = div(el, '', { position: 'absolute', left: '0', top: '0', width: '720px', height: '1280px' });
    let ruler = '';
    for (let i = 0; i < 60; i++) ruler += `<div style="position:absolute;left:${i * 14}px;top:${i % 5 ? 8 : 0}px;width:2px;height:${i % 5 ? 10 : 18}px;background:rgba(255,255,255,.5)"></div>`;
    const rulerEl = div(tl, '', { position: 'absolute', left: '0', top: '476px', width: '840px', height: '20px' }); rulerEl.innerHTML = ruler;
    const band = div(tl, '', { position: 'absolute', left: '0', top: '668px', width: '720px', height: '84px', background: 'rgba(255,255,255,.08)' });
    const wf = Waveform(tl, { w: 720, h: 80, seed: 21, gap: 5 });
    const ph = Playhead(tl, { h: 300 });
    return (t) => {
      // pilha de cards entra (70.3) -> abre em grade com o @ (71.0) -> troca conteúdos -> vira timeline (74.0)
      const open = prog(t, 70.75, 71.25, E.outCubic);
      const toTl = prog(t, 73.75, 74.35, E.inOutCubic);
      const grid = [[206, 460, -2], [458, 460, 2], [216, 816, -1], [458, 820, 1]];
      const g2 = [[128, 466], [438, 466], [220, 756], [440, 756]];
      const strip = [[90, 583], [272, 583], [454, 583], [636, 583]];
      C.forEach((c, i) => {
        const pile = { x: 350 + i * 6, y: 510 + i * 4, r: -14 + i * 4 };
        let x = mix(pile.x, grid[i][0], open), y = mix(pile.y, grid[i][1], open), r = mix(pile.r, grid[i][2], open), s = mix(1.2, 1, open);
        const sh = prog(t, 72.9, 73.4, E.inOutCubic);
        x = mix(x, g2[i][0], sh); y = mix(y, g2[i][1], sh); s *= mix(1, 0.74, sh);
        x = mix(x, strip[i][0], toTl); y = mix(y, strip[i][1], toTl); s = mix(s, 0.82, toTl); r *= 1 - toTl;
        c.el.style.zIndex = String(i === 2 && open < 0.5 ? 5 : 1);
        c.set({ x, y, r, s, sy: mix(1, 0.49, toTl), o: prog(t, 70.3, 70.45) * (1 - prog(t, 75.0, 75.3)), b: (1 - prog(t, 70.3, 70.6)) * 10 + prog(t, 75.0, 75.3) * 8 });
      });
      const sw = (a, b, t0) => { const p = prog(t, t0, t0 + 0.3); return { [a]: 1 - p, [b]: p }; };
      C[0].show(sw('inf', 'globe', 72.0)); C[1].show(sw('cards', 'trophy', 72.5));
      C[2].show(t < 72.2 ? { eye: 1 } : t < 73.3 ? sw('eye', 'eye2', 72.2) : sw('eye2', 'win', 73.3)); C[3].show({ onda: 1 });
      hdr.style.opacity = String(blurIn(t, 70.6, 0.35).o * (1 - prog(t, 72.9, 73.2)));
      hdr.style.filter = `blur(${(1 - prog(t, 70.6, 70.95)) * 10 + prog(t, 72.9, 73.2) * 10}px)`;
      // timeline
      tl.style.opacity = String(prog(t, 74.0, 74.3) * (1 - prog(t, 75.0, 75.3)));
      rulerEl.style.transform = `translateX(${-((t * 40) % 70)}px)`;
      wf.set({ x: 360, y: 710 }); wf.draw({ scroll: t * 30, amp: 0.8, peak: 0, fadeEdges: false });
      ph.set({ x: 340, y: 620 });
    };
  });

  // ------------------------------------------------------------ D2 "2D" -> "3D" extrudado
  st.scene(75.0, 77.9, (el) => {
    const d2 = T(el, '2D', { x: 360, y: 640, size: 300, weight: 900 });
    const wrap = div(el, '', { position: 'absolute', left: '360px', top: '640px', transformStyle: 'preserve-3d' });
    const layers = [];
    for (let i = 0; i < 22; i++) {
      const l = div(wrap, '', { position: 'absolute', left: '0', top: '0', transform: `translate(-50%,-50%) translateZ(${-i * 2.2}px)`, fontFamily: 'Display', fontWeight: '900', fontSize: '250px',
        letterSpacing: '-0.05em', whiteSpace: 'pre', color: i === 0 ? 'transparent' : `rgb(${150 - i * 4},${150 - i * 4},${150 - i * 4})` });
      l.textContent = '3D';
      if (i === 0) { l.style.backgroundImage = 'linear-gradient(170deg,#ffffff,#cfcfcf 45%,#8a8a8a 60%,#e8e8e8)'; l.style.webkitBackgroundClip = 'text'; l.style.backgroundClip = 'text'; l.style.transform = 'translate(-50%,-50%) translateZ(1px)'; }
      layers.push(l);
    }
    const shadow = div(el, '', { position: 'absolute', width: '420px', height: '60px', borderRadius: '50%', background: 'radial-gradient(ellipse, rgba(0,0,0,.6), rgba(0,0,0,0) 70%)' });
    return (t) => {
      const inn = prog(t, 75.1, 75.7, E.outCubic);
      const grow = prog(t, 75.7, 76.6, E.inOutCubic);
      const out = prog(t, 76.55, 76.85, E.inCubic);
      d2.set({ x: mix(-10, 0, inn), y: mix(60, kf(t, [[75.7, 20], [76.6, -40]]), inn), s: mix(0.5, 1.3, inn) * mix(1, 1.4, grow), ry: mix(25, 0, inn) - 6 * grow, rx: mix(12, 0, inn), b: (1 - inn) * 8 + out * 10, o: prog(t, 75.1, 75.25) * (1 - out) });
      const p3 = prog(t, 76.6, 77.0, E.outBack);
      const ex = prog(t, 77.4, 77.8, E.inCubic);
      const ry = kf(t, [[76.6, 70], [77.0, -24], [77.3, -16], [77.6, 30]], E.inOutCubic);
      wrap.style.transform = `translate(${mix(-20, 0, p3) + ex * 380}px, ${mix(180, -100, p3)}px) perspective(900px) rotateY(${ry}deg) rotateX(${mix(30, 6, p3)}deg) scale(${mix(0.5, 1, p3)})`;
      wrap.style.opacity = String(prog(t, 76.6, 76.7) * (1 - prog(t, 77.65, 77.85)));
      wrap.style.filter = ex > 0 ? `blur(${ex * 10}px)` : 'none';
      place(shadow, { x: 360 + ex * 380, y: 720, o: p3 * 0.7 * (1 - ex) });
    };
  });

  // ------------------------------------------------------------ D3 onda + "efeitos sonoros" -> vira vinil
  st.scene(77.45, 79.5, (el) => {
    const wf = Waveform(el, { w: 720, h: 260, seed: 31, gap: 6 });
    const ph = Playhead(el, { h: 380 });
    const tx = T(el, 'efeitos sonoros', { x: 340, y: 876, size: 66, weight: 800 });
    return (t) => {
      const inn = prog(t, 77.45, 77.85, E.outCubic);
      const out = prog(t, 78.95, 79.45, E.inCubic);
      wf.set({ x: mix(240, 360, inn), y: 590, s: mix(0.7, 1, inn) * mix(1, 0.35, out), r: out * 120, b: (1 - inn) * 6 + out * 6, o: 1 - prog(t, 79.25, 79.5) });
      wf.draw({ scroll: t * 26, amp: 0.6, peak: 0.5, focusX: kf(t, [[77.45, 60], [78.6, 326]]), peakW: 30, fadeEdges: false });
      ph.set({ x: kf(t, [[77.45, 80], [78.6, 326]], E.inOutCubic), y: 590, o: inn * (1 - out) });
      tx.set(comb(blurIn(t, 77.6, 0.35, { dy: 0, blur: 12 }), { x: kf(t, [[77.6, -160], [78.0, 0]], E.outCubic) }, pushOut(t, 78.95, 0.3, { dy: 10, blur: 12 })));
    };
  });

  // ------------------------------------------------------------ D4 vinil girando + espectro radial + NBSPLV -> zoom no selo
  st.scene(79.2, 83.35, (el) => {
    const bars = div(el, '', { position: 'absolute', width: '600px', height: '600px' });
    const B = tickBars(110, 0, 8);
    bars.innerHTML = `<svg viewBox="0 0 600 600" width="600" height="600">${B.map((b, i) => `<line id="vb${i}" x1="300" y1="300" x2="300" y2="300" stroke="rgba(255,255,255,.75)" stroke-width="3" stroke-linecap="round"/>`).join('')}</svg>`;
    const lines = B.map((_, i) => bars.querySelector('#vb' + i));
    const disc = document.createElement('canvas'); disc.width = 900; disc.height = 900;
    Object.assign(disc.style, { position: 'absolute', width: '440px', height: '440px' });
    el.appendChild(disc);
    const ctx = disc.getContext('2d');
    // vinil: sulcos + selo
    const c = 450;
    ctx.fillStyle = '#0b0b0b'; ctx.beginPath(); ctx.arc(c, c, 440, 0, Math.PI * 2); ctx.fill();
    for (let r = 150; r < 432; r += 3) { ctx.strokeStyle = `rgba(255,255,255,${0.04 + (r % 27 === 0 ? 0.08 : 0)})`; ctx.lineWidth = 1; ctx.beginPath(); ctx.arc(c, c, r, 0, Math.PI * 2); ctx.stroke(); }
    const sheen = ctx.createConicGradient(0, c, c);
    sheen.addColorStop(0, 'rgba(255,255,255,0)'); sheen.addColorStop(0.1, 'rgba(255,255,255,.16)'); sheen.addColorStop(0.2, 'rgba(255,255,255,0)'); sheen.addColorStop(0.5, 'rgba(255,255,255,0)'); sheen.addColorStop(0.6, 'rgba(255,255,255,.12)'); sheen.addColorStop(0.7, 'rgba(255,255,255,0)'); sheen.addColorStop(1, 'rgba(255,255,255,0)');
    ctx.fillStyle = sheen; ctx.beginPath(); ctx.arc(c, c, 432, 0, Math.PI * 2); ctx.fill();
    ctx.strokeStyle = 'rgba(255,255,255,.5)'; ctx.lineWidth = 3; ctx.beginPath(); ctx.arc(c, c, 438, 0, Math.PI * 2); ctx.stroke();
    ctx.fillStyle = '#f2f2f2'; ctx.beginPath(); ctx.arc(c, c, 150, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = '#111'; ctx.beginPath(); ctx.arc(c, c, 16, 0, Math.PI * 2); ctx.fill();
    ctx.font = '900 46px Display'; ctx.textAlign = 'center'; ctx.fillText('NBSPLV', c, c - 60);
    ctx.font = '600 20px Display'; ctx.fillText('THE LOST', c, c + 56); ctx.fillText('SOUL DOWN', c, c + 80);
    const nb = T(el, 'NBSPLV', { x: 340, y: 784, size: 78, weight: 900 });
    const sub = T(el, 'The Lost Soul Down', { x: 340, y: 860, size: 40, weight: 500 });
    const bar = div(el, '', { position: 'absolute', left: '144px', top: '917px', width: '386px', height: '3px', background: 'rgba(255,255,255,.3)' });
    const dot = div(bar, '', { position: 'absolute', top: '-5px', width: '13px', height: '13px', borderRadius: '50%', background: '#fff' });
    const g = Glint(el, { size: 90 });
    const av = div(el, '', { position: 'absolute', width: '300px', height: '300px', borderRadius: '50%', overflow: 'hidden' });
    av.innerHTML = AVATAR();
    return (t) => {
      const inn = prog(t, 79.2, 80.4, E.inOutCubic);
      const zoom = prog(t, 82.6, 83.3, E.inCubic);
      const s = mix(0.5, 1, inn) * mix(1, 4.2, zoom);
      place(disc, { x: 340, y: mix(524, 496, inn), s, r: t * 140, o: prog(t, 79.2, 79.4), b: (1 - prog(t, 79.2, 79.6)) * 8 });
      lines.forEach((ln, i) => {
        const b = B[i];
        const amp = 0.4 + 0.6 * Math.abs(Math.sin(t * 7 + b.b * 9 + i * 0.4)) * (0.5 + b.b * 0.5);
        const r1 = 236, r2 = r1 + 14 + amp * 34;
        ln.setAttribute('x1', 300 + Math.cos(b.a) * r1); ln.setAttribute('y1', 300 + Math.sin(b.a) * r1);
        ln.setAttribute('x2', 300 + Math.cos(b.a) * r2); ln.setAttribute('y2', 300 + Math.sin(b.a) * r2);
      });
      place(bars, { x: 340, y: mix(524, 496, inn), s: mix(0.75, 1, inn) * mix(1, 4, zoom), r: -t * 10, o: inn * (1 - prog(t, 82.5, 82.9)) });
      nb.set(comb(blurIn(t, 79.6, 0.4, { blur: 14, dy: 20 }), pushOut(t, 82.45, 0.3, { dy: 20, blur: 12 })));
      sub.reveal(t, 80.0, { stagger: 0.02 });
      sub.set(pushOut(t, 82.45, 0.3, { dy: 20, blur: 12 }));
      bar.style.opacity = String(prog(t, 79.7, 80.0) * (1 - prog(t, 82.45, 82.75)));
      dot.style.left = 386 * kf(t, [[79.7, 0], [83, 0.8]]) - 6 + 'px';
      g.set({ x: 470, y: 330, o: 0.8 * inn * (1 - zoom) });
      // selo vira o avatar
      place(av, { x: 340, y: 496 + zoom * 40, s: mix(0.12, 1.35, zoom), o: prog(t, 82.8, 83.1) });
    };
  });

  // ------------------------------------------------------------ D5 avatar + microfone: "eu tô te contando sem nem abrir a boca" / "Essa voz é clonada."
  st.scene(83.2, 88.65, (el) => {
    const wf = Waveform(el, { w: 720, h: 200, seed: 41, gap: 5 });
    const ring = div(el, '', { position: 'absolute', width: '430px', height: '430px', borderRadius: '50%', boxShadow: '0 0 0 2px rgba(255,255,255,.35)' });
    const av = div(el, '', { position: 'absolute', width: '400px', height: '400px', borderRadius: '50%', overflow: 'hidden', boxShadow: '0 0 0 5px #f2f2f2, 0 20px 60px rgba(0,0,0,.6)' });
    av.innerHTML = AVATAR();
    const mic = div(el, '', { position: 'absolute', width: '58px', height: '58px', borderRadius: '50%', background: '#f4f4f4', display: 'flex', alignItems: 'center', justifyContent: 'center', boxShadow: '0 4px 14px rgba(0,0,0,.5)' });
    const micI = div(mic, '', { width: '30px', height: '30px' });
    const av2 = div(el, '', { position: 'absolute', width: '400px', height: '400px', borderRadius: '50%', overflow: 'hidden', boxShadow: '0 0 0 5px #9a9a9a' });
    av2.innerHTML = AVATAR(true);
    const eq = T(el, '=', { x: 340, y: 456, size: 44, weight: 600 });
    const a = T(el, 'eu tô te', { x: 345, y: 744, size: 62, weight: 500 });
    const b = T(el, 'contando', { x: 345, y: 812, size: 94, weight: 800 });
    const c = T(el, 'sem nem', { x: 345, y: 744, size: 62, weight: 500 });
    const d = T(el, 'abrir a boca.', { x: 345, y: 812, size: 94, weight: 800 });
    const e = T(el, 'Essa voz', { x: 345, y: 706, size: 66, weight: 500 });
    const f = T(el, 'é clonada.', { x: 345, y: 786, size: 100, weight: 800 });
    const u = Stroke(el, 'M6 16 C 90 6, 200 4, 300 10', { w: 310, h: 24, width: 3 });
    return (t) => {
      const two = prog(t, 87.05, 87.55, E.inOutCubic);
      const out = prog(t, 88.3, 88.65, E.inCubic);
      const ax = kf(t, [[83.2, 360], [84.4, 340], [86.8, 310], [87.55, 200]], E.inOutCubic), ay = kf(t, [[83.2, 570], [84.4, 470], [86.8, 440], [87.55, 456]], E.inOutCubic);
      const as = kf(t, [[83.2, 1.02], [84.4, 0.96], [86.8, 0.9], [87.55, 0.55]], E.inOutCubic);
      place(av, { x: ax, y: ay, s: as, o: 1 - out, b: out * 10 });
      place(ring, { x: ax, y: ay, s: as * (1 + 0.04 * Math.sin(t * 6)), o: (1 - two) * 0.8 * (1 - out) });
      wf.set({ x: 360, y: ay + 30, o: prog(t, 83.4, 83.8) * (1 - out) });
      wf.draw({ scroll: t * 30, amp: kf(t, [[83.2, 0.12], [84.0, 0.75], [86.5, 0.75], [87.3, 0.06]]), peak: 0, fadeEdges: true });
      const off = t > 85.0;
      micI.innerHTML = ICON.mic('#111', off);
      place(mic, { x: ax + 138 * as / 0.96, y: ay + 140 * as / 0.96, s: prog(t, 83.7, 83.95, E.outBack) * (1 - two), o: 1 - two });
      place(av2, { x: mix(200, 470, two), y: 456, s: 0.55 * two, o: two * (1 - out), b: out * 10 });
      eq.set({ o: two * (1 - out) });
      a.reveal(t, 83.75, { stagger: 0.03 }); b.reveal(t, 83.9, { stagger: 0.03 });
      const o1 = pushOut(t, 84.8, 0.25, { dy: -30, blur: 12 });
      a.set(o1); b.set(o1);
      c.reveal(t, 84.85, { stagger: 0.03 }); d.reveal(t, 85.2, { stagger: 0.035 });
      const o2 = pushOut(t, 86.15, 0.25, { dy: -30, blur: 12 });
      c.set(o2); d.set(o2);
      e.reveal(t, 86.3, { stagger: 0.03 });
      e.set({ y: kf(t, [[87.05, 0], [87.55, -22]], E.inOutCubic), s: kf(t, [[87.05, 1], [87.55, 1]]), o: 1 - out, b: out * 10 });
      f.reveal(t, 87.35, { stagger: 0.035 });
      f.set({ o: 1 - out, b: out * 10 });
      u.set({ x: 345, y: 846, o: 1 - out }); u.draw(prog(t, 87.95, 88.25, E.outCubic));
    };
  });

  // ------------------------------------------------------------ D6 hub da Skill (Aa, onda, nota, cubo) -> "Pronto pra usar."
  st.scene(88.4, 92.65, (el) => {
    const lines = div(el, '', { position: 'absolute', inset: '0' });
    lines.innerHTML = '<svg viewBox="0 0 720 1280" width="720" height="1280"><line id="l0" stroke="rgba(255,255,255,.35)" stroke-width="2"/><line id="l1" stroke="rgba(255,255,255,.35)" stroke-width="2"/><line id="l2" stroke="rgba(255,255,255,.35)" stroke-width="2"/><line id="l3" stroke="rgba(255,255,255,.35)" stroke-width="2"/></svg>';
    const L = [0, 1, 2, 3].map((i) => lines.querySelector('#l' + i));
    const icons = [['Aa', 0], [ICON.wave('#fff'), 1], [ICON.note('#fff'), 2], [ICON.cube('#fff'), 3]].map(([html, i]) => {
      const b = div(el, '', { position: 'absolute', width: '76px', height: '76px', borderRadius: '50%', background: 'rgba(25,25,25,.9)', boxShadow: '0 0 0 2px rgba(255,255,255,.4)', display: 'flex', alignItems: 'center', justifyContent: 'center', font: '800 28px Display', color: '#f2f2f2' });
      b.innerHTML = i === 0 ? html : `<div style="width:40px;height:40px">${html}</div>`;
      return b;
    });
    const v = new View3D(el, { w: 720, h: 1280, fov: 30, z: 12, exposure: 0.95, env: 0.45 });
    v.set({ x: 360, y: 640 });
    const key = Keycap(); v.scene.add(key); key.userData.refreshLabel();
    const chk = div(el, '', { position: 'absolute', width: '66px', height: '66px', borderRadius: '50%', background: '#f4f4f4', boxShadow: '0 0 0 5px #222', display: 'flex', alignItems: 'center', justifyContent: 'center' });
    chk.innerHTML = `<div style="width:38px;height:38px">${ICON.check('#111')}</div>`;
    const pr = T(el, 'Pronto', { x: 345, y: 750, size: 96, weight: 900 });
    const pu = T(el, 'pra usar.', { x: 345, y: 830, size: 72, weight: 500 });
    return (t) => {
      const inn = prog(t, 88.4, 89.2, E.outCubic);
      const gather = prog(t, 90.3, 90.75, E.inCubic);
      const big = prog(t, 90.55, 91.1, E.outBack);
      const out = prog(t, 92.05, 92.6, E.inCubic);
      const kx = 0, ky = kf(t, [[88.4, -0.15], [90.0, 0.3], [91.1, 0.65], [91.9, 0.65], [92.3, 0.95], [92.6, 1.3]], E.inOutCubic);
      key.scale.setScalar(mix(0.5, 0.6, inn) * mix(1, 1.32, big) * mix(1, 0.85, out));
      key.position.set(kx - 0.1, ky, 0);
      key.rotation.set(kf(t, [[88.4, 0.9], [90.0, 0.62], [91.1, 0.75]], E.inOutCubic), kf(t, [[88.4, -0.5], [90.0, -0.18], [91.1, 0.06]], E.inOutCubic) + 0.06 * Math.sin(t * 2), kf(t, [[88.4, 0.3], [90.0, 0.08], [91.1, 0.02]]));
      v.render();
      v.canvas.style.filter = `blur(${(1 - inn) * 10 + out * 12}px)`;
      v.canvas.style.opacity = String(prog(t, 88.4, 88.7) * (1 - out));
      const cx = 340, cy = 640 - ky * 199 / 12 * 12;
      const ang = t * 0.5;
      const pos = [[0, -150], [160, -60], [-160, 130], [130, 120]];
      icons.forEach((b, i) => {
        const [dx, dy] = pos[i];
        const rx = dx * Math.cos(ang * 0.3) - dy * Math.sin(ang * 0.3) * 0.2, ry2 = dy + dx * Math.sin(ang * 0.3) * 0.1;
        const k = mix(1.25, 1, inn) * (1 - gather);
        place(b, { x: cx + rx * k, y: cy + ry2 * k, s: mix(0.6, 1, inn) * (1 - gather * 0.7), o: inn * (1 - gather), b: (1 - inn) * 8 });
        L[i].setAttribute('x1', cx); L[i].setAttribute('y1', cy); L[i].setAttribute('x2', cx + rx * k); L[i].setAttribute('y2', cy + ry2 * k);
      });
      lines.style.opacity = String(inn * (1 - gather));
      place(chk, { x: 450, y: cy + 90, s: prog(t, 90.85, 91.15, E.outBack), o: prog(t, 90.85, 90.95) * (1 - out) });
      pr.reveal(t, 90.8, { stagger: 0.035 }); pu.reveal(t, 91.05, { stagger: 0.03 });
      const fo = { o: 1 - prog(t, 92.1, 92.5), b: 10 * prog(t, 92.1, 92.5), y: kf(t, [[91.9, 0], [92.3, -110]], E.inOutCubic) };
      pr.set(fo); pu.set(fo);
      pr.el.style.color = pu.el.style.color = `rgb(${mix(244, 150, prog(t, 91.9, 92.1))},${mix(244, 150, prog(t, 91.9, 92.1))},${mix(244, 150, prog(t, 91.9, 92.1))})`;
    };
  });

  // ------------------------------------------------------------ D7 "Comenta" + input "EDIÇÃO" + clique -> aviãozinho
  st.scene(92.35, 95.35, (el) => {
    const co = T(el, 'Comenta', { x: 340, y: 450, size: 86, weight: 800 });
    const bar = InputBar(el, { w: 530, h: 122, size: 66, weight: 800 });
    const cur = Cursor(el, { size: 52 });
    const plane = div(el, '', { position: 'absolute', width: '80px', height: '80px' });
    plane.innerHTML = '<svg viewBox="0 0 24 24" width="80" height="80"><path d="M3 11.5 L21 3 L13.5 21 L11 13 Z" fill="#f4f4f4"/></svg>';
    return (t) => {
      const inn = blurIn(t, 92.45, 0.4, { blur: 14, dy: 40 });
      const out = prog(t, 94.75, 95.1, E.inCubic);
      co.set(comb(inn, { o: 1 - out, b: out * 10, y: -20 * out }));
      co.el.style.color = `rgb(${mix(244, 170, prog(t, 94.4, 94.6))},${mix(244, 170, prog(t, 94.4, 94.6))},${mix(244, 170, prog(t, 94.4, 94.6))})`;
      bar.set(comb(inn, { x: 339, y: 610, o: 1 - out, b: out * 10 }));
      bar.type('EDIÇÃO', kf(t, [[93.1, 0], [93.4, 3], [93.95, 6]]), t, t < 94.3);
      bar.button({ s: 1 - 0.15 * Math.sin(Math.PI * prog(t, 94.4, 94.6)), dim: t < 93.1 ? 0.5 : 0 });
      cur.set({ x: kf(t, [[92.6, 660], [93.4, 624], [94.0, 600], [94.35, 548]], E.inOutCubic), y: kf(t, [[92.6, 820], [93.4, 780], [94.0, 760], [94.35, 618]], E.inOutCubic), o: prog(t, 92.6, 92.9) * (1 - out), click: prog(t, 94.4, 94.6) });
      // aviãozinho de enviar sai voando
      const pf = prog(t, 94.9, 95.35, E.inCubic);
      place(plane, { x: mix(560, 640, pf), y: mix(600, 200, pf), s: mix(0.4, 1.3, prog(t, 94.9, 95.05)) * mix(1, 0.7, pf), r: -30, o: prog(t, 94.85, 94.95) * (1 - prog(t, 95.2, 95.35)), b: pf * 4 });
    };
  });

  // ------------------------------------------------------------ D8 Direct: "Skill de edição / Abrir link" -> estrela -> lente (loop)
  st.scene(95.2, 96.75, (el) => {
    const grp = div(el, '', { position: 'absolute', inset: '0' });
    const av = div(grp, '', { position: 'absolute', left: '94px', top: '420px', width: '80px', height: '80px', borderRadius: '50%', overflow: 'hidden', boxShadow: '0 0 0 3px #eee' });
    av.innerHTML = AVATAR();
    const hn = T(grp, HANDLE, { x: 0, y: 444, size: 44, weight: 800 });
    const dr = T(grp, 'Direct', { x: 0, y: 490, size: 32, weight: 500, color: '#cfcfcf' });
    // alinhados à esquerda a partir de x=200
    for (const n of [hn, dr]) { n.el.style.left = '200px'; n.set = (p = {}) => place(n.el, { ...p }); n.el.style.transform = 'translate(0,-50%)'; }
    const card = div(grp, '', { position: 'absolute', left: '74px', top: '562px', width: '492px', height: '194px', borderRadius: '30px', background: 'linear-gradient(180deg,#fbfbfb,#e6e6e6)', boxShadow: '0 20px 50px rgba(0,0,0,.5)' });
    card.innerHTML = `<div style="position:absolute;left:40px;top:52px;width:88px;height:88px">${starburstSVG('#111')}</div>
      <div style="position:absolute;left:156px;top:50px;font:800 46px Display;letter-spacing:-0.06em;color:#111">Skill de edição</div>
      <div style="position:absolute;left:158px;top:116px;font:500 32px Display;letter-spacing:-0.04em;color:#444">Abrir link <span style="display:inline-block;width:26px;height:26px;margin-left:18px;vertical-align:-3px">${ICON.link('#111')}</span></div>`;
    const dot = div(el, '', { position: 'absolute', width: '84px', height: '84px', borderRadius: '50%', background: '#0a0a0a', boxShadow: '0 0 0 3px #555, 0 0 30px rgba(255,255,255,.15)' });
    dot.innerHTML = `<div style="position:absolute;inset:16px">${starburstSVG('#f2f2f2')}</div>`;
    // abertura de volta (loop): lente + "Por que"
    const v = new View3D(el, { w: 720, h: 1280, fov: 30, z: 12, exposure: 1.05 });
    v.set({ x: 360, y: 640 });
    const lens = Lens(); v.scene.add(lens);
    const pq = T(el, 'Por que', { y: 912, size: 140, weight: 700 });
    return (t) => {
      const inn = blurIn(t, 95.25, 0.35, { blur: 14, dy: 30, s: 1.06 });
      const out = prog(t, 96.0, 96.25, E.inCubic);
      grp.style.transform = `translateY(${inn.y}px) scale(${inn.s * mix(1, 0.2, out)})`;
      grp.style.transformOrigin = '50% 50%';
      grp.style.filter = `blur(${inn.b + out * 10}px)`;
      grp.style.opacity = String(inn.o * (1 - out));
      const dp = prog(t, 96.05, 96.3, E.outCubic), dq = prog(t, 96.32, 96.5, E.inCubic);
      place(dot, { x: 360, y: 640, s: mix(0.4, 1, dp) * mix(1, 2.2, dq), o: dp * (1 - dq) });
      const lp = prog(t, 96.35, 96.73, E.outCubic);
      lens.scale.setScalar(mix(0.4, 1.0, lp));
      lens.position.set(mix(0, -0.05, lp), mix(0, 0.9, lp), 0);
      lens.rotation.set(mix(0, -1.0, lp), mix(0, 0.55, lp), mix(-1, 0.5, lp));
      lens.userData.logo(0);
      v.render();
      v.canvas.style.opacity = String(prog(t, 96.35, 96.45));
      pq.set({ o: prog(t, 96.45, 96.7), b: (1 - prog(t, 96.45, 96.7)) * 10 });
    };
  });
}
