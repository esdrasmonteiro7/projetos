// Logo VIEIRA animável: camadas vetoriais (contorno branco, placa preta, letras, subtítulo, detalhe laranja)
// controladas separadamente. Cor da marca: laranja #F74B04 (única cor permitida, por ser da marca).
import P from './logo_paths.js';
import { clamp01 } from '../../../engine/time.js';

export const ORANGE = '#f74b04';
let UID = 0;
const NS = 'http://www.w3.org/2000/svg';
const el = (tag, attrs = {}, parent) => {
  const e = document.createElementNS(NS, tag);
  for (const k in attrs) e.setAttribute(k, attrs[k]);
  if (parent) parent.appendChild(e);
  return e;
};

// only: lista de camadas a mostrar ('shadow','outline','plate','letters','subtitle','orange','shine'),
// para montar a logo como camadas separadas em profundidade.
export function VieiraLogo(parent, { width = 640, shadow = true, only = null } = {}) {
  const u = ++UID;
  const W = P.w, H = P.h;
  const wrap = document.createElement('div');
  Object.assign(wrap.style, { position: 'absolute', width: width + 'px', height: (width * H) / W + 'px', transformOrigin: '50% 50%' });
  parent.appendChild(wrap);
  const svg = el('svg', { viewBox: `0 0 ${W} ${H}`, width: '100%', height: '100%', style: 'overflow:visible' }, wrap);
  const defs = el('defs', {}, svg);
  // filtros de desfoque por letra
  const mkBlur = (id) => { const f = el('filter', { id, x: '-50%', y: '-50%', width: '200%', height: '200%' }, defs); return el('feGaussianBlur', { stdDeviation: 0 }, f); };
  // clip da placa (cortina da esquerda para a direita) e máscara do subtítulo
  const plateClip = el('clipPath', { id: `pc${u}` }, defs);
  const plateRect = el('rect', { x: 0, y: 0, width: 0, height: H }, plateClip);
  const subMask = el('mask', { id: `sm${u}`, maskUnits: 'userSpaceOnUse', x: 0, y: 0, width: W, height: H }, defs);
  const sg = el('linearGradient', { id: `sg${u}`, x1: 0, x2: 1, y1: 0, y2: 0 }, defs);
  const s0 = el('stop', { offset: 0, 'stop-color': '#fff' }, sg), s1 = el('stop', { offset: 0, 'stop-color': '#000' }, sg);
  el('rect', { x: 0, y: 0, width: W, height: H, fill: `url(#sg${u})` }, subMask);
  // brilho (faixa diagonal) recortado na silhueta
  const shineClip = el('clipPath', { id: `shc${u}` }, defs);
  el('path', { d: P.outline, 'clip-rule': 'evenodd' }, shineClip);
  const shg = el('linearGradient', { id: `shg${u}`, x1: 0, x2: 1, y1: 0, y2: 0 }, defs);
  [[0, 0], [0.45, 0], [0.5, 0.42], [0.55, 0], [1, 0]].forEach(([o, a]) => el('stop', { offset: o, 'stop-color': '#fff', 'stop-opacity': a }, shg));

  const gShadow = el('g', {}, svg);
  if (shadow) el('path', { d: P.outline, fill: '#000', opacity: 0.45, transform: 'translate(0 40)', style: 'filter:blur(30px)' }, gShadow);
  const outlineFill = el('path', { d: P.outline, fill: '#fff', 'fill-rule': 'evenodd', 'clip-path': `url(#pc${u})` }, svg);
  const outlineStroke = el('path', { d: P.outline, fill: 'none', stroke: '#fff', 'stroke-width': 14, 'stroke-linejoin': 'round' }, svg);
  const plate = el('path', { d: P.plate, fill: '#0a0a0a', 'fill-rule': 'evenodd', 'clip-path': `url(#pc${u})` }, svg);
  const letters = P.title.map((d, i) => {
    const [x0, y0, x1, y1] = P.titleBoxes[i];
    const blur = mkBlur(`lb${u}_${i}`);
    const g = el('g', { filter: `url(#lb${u}_${i})` }, svg);
    el('path', { d, fill: '#fff', 'fill-rule': 'evenodd' }, g);
    return { g, blur, cx: (x0 + x1) / 2, cy: (y0 + y1) / 2, h: y1 - y0 };
  });
  const subBlur = mkBlur(`sb${u}`);
  const sub = el('path', { d: P.subtitle, fill: '#fff', 'fill-rule': 'evenodd', mask: `url(#sm${u})`, filter: `url(#sb${u})` }, svg);
  const orangeBlur = mkBlur(`ob${u}`);
  const og = el('g', { filter: `url(#ob${u})` }, svg);
  const orange = el('path', { d: P.orange, fill: ORANGE, 'fill-rule': 'evenodd' }, og);
  const shine = el('rect', { x: -W, y: 0, width: W, height: H, fill: `url(#shg${u})`, 'clip-path': `url(#shc${u})`, transform: 'skewX(-20)' }, svg);

  if (only) {
    const vis = new Set(only);
    const map = { shadow: [gShadow], outline: [outlineFill, outlineStroke], plate: [plate], letters: letters.map((l) => l.g), subtitle: [sub], orange: [og], shine: [shine] };
    for (const k in map) if (!vis.has(k)) map[k].forEach((e) => (e.style.display = 'none'));
  }
  // centro do detalhe laranja (canto superior esquerdo do V)
  const OX = 300, OY = 220;
  return {
    el: wrap, W, H,
    // contorno: draw 0..1 traça a borda; fill 0..1 preenche
    // contorno: draw 0..1 traça a borda (a borda cheia entra junto com a placa, na cortina)
    outline(draw) {
      const len = 9000;
      outlineStroke.style.strokeDasharray = `${len} ${len}`;
      outlineStroke.style.strokeDashoffset = String(len * (1 - clamp01(draw)));
      outlineStroke.style.opacity = draw > 0 ? '1' : '0';
    },
    // placa preta + borda branca entram como cortina da esquerda para a direita
    plate(p) { plateRect.setAttribute('width', String((W + 60) * clamp01(p))); gShadow.style.opacity = String(clamp01(p)); },
    // cada letra: { p (0..1 entrada), dx } com blur e subida
    letter(i, p, { rise = 0.5, blur = 22, dx = 0 } = {}) {
      const L = letters[i];
      const q = clamp01(p);
      const s = 0.55 + 0.45 * q;
      L.g.setAttribute('transform', `translate(${L.cx + dx * (1 - q)} ${L.cy + (1 - q) * rise * L.h}) scale(${s}) translate(${-L.cx} ${-L.cy})`);
      L.g.style.opacity = String(q);
      L.blur.setAttribute('stdDeviation', String((1 - q) * blur));
    },
    letters: letters.length,
    subtitle(p, blur = 0) {
      const q = clamp01(p);
      s0.setAttribute('offset', String(Math.max(0, q * 1.15 - 0.15)));
      s1.setAttribute('offset', String(q * 1.15));
      subBlur.setAttribute('stdDeviation', String(blur));
    },
    orange(p, blur = 0) {
      const q = Math.max(0, p);
      orange.setAttribute('transform', `translate(${OX} ${OY}) scale(${q}) translate(${-OX} ${-OY})`);
      orangeBlur.setAttribute('stdDeviation', String(blur));
      og.style.opacity = String(clamp01(p * 3));
    },
    // brilho atravessando: p 0..1
    shine(p, strength = 1) {
      shine.setAttribute('x', String(-W * 1.2 + p * W * 2.6));
      shine.style.opacity = String(strength);
    },
    shadow(o) { gShadow.style.opacity = String(o); },
    set(p) {
      const { x = 0, y = 0, s = 1, r = 0, rx = 0, ry = 0, o = 1, b = 0 } = p;
      wrap.style.transform = `translate(-50%,-50%) translate(${x}px,${y}px) perspective(1400px) rotateX(${rx}deg) rotateY(${ry}deg) rotate(${r}deg) scale(${s})`;
      wrap.style.opacity = String(o);
      wrap.style.filter = b > 0.05 ? `blur(${b}px)` : 'none';
    },
    // tudo pronto (estado final)
    full() { this.outline(1); this.plate(1); for (let i = 0; i < letters.length; i++) this.letter(i, 1); this.subtitle(1); this.orange(1); this.shine(-1, 0); },
  };
}
