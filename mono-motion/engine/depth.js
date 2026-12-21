// Profundidade "em camadas": cada elemento tem uma distância d ao plano de foco (d=0 nítido; d>0 atrás; d<0 na frente).
// A projeção é feita à mão (escala f/(f+d) em direção ao ponto de fuga), com desfoque de profundidade e névoa ao longe.
import { clamp01 } from './time.js';

export const CAM = { f: 900, vx: 360, vy: 600, camX: 0, camY: 0, dofK: 0.011, dofMax: 16, fogStart: 2300, fogLen: 1100 };

export function project({ x, y, d }, cam = CAM) {
  const f = cam.f ?? 900, vx = cam.vx ?? 360, vy = cam.vy ?? 600;
  const s = f / (f + d);
  return { x: vx + (x - (cam.camX || 0) - vx) * s, y: vy + (y - (cam.camY || 0) - vy) * s, s };
}

// Posição no "mundo" que aparece em (sx, sy) quando o elemento está na profundidade d.
export function worldFor(sx, sy, d, cam = CAM) {
  const f = cam.f ?? 900, vx = cam.vx ?? 360, vy = cam.vy ?? 600;
  const s = f / (f + d);
  return { x: vx + (sx - vx) / s + (cam.camX || 0), y: vy + (sy - vy) / s + (cam.camY || 0), s };
}

export const dof = (d, k = 0.011, max = 16) => Math.min(max, Math.abs(d) * k);
export const fog = (d, start = 2300, len = 1100) => 1 - clamp01((d - start) / len);

// Aplica a projeção a um elemento posicionado pelo centro.
// p: { x, y, d, s (escala base), r, rx, ry, o, sx, sy }
export function placeDepth(el, p, cam = CAM) {
  const f = cam.f ?? 900;
  const d = p.d ?? 0;
  if (f + d < f * 0.18) { el.style.visibility = 'hidden'; return; }
  const q = project({ x: p.x, y: p.y, d }, cam);
  const o = (p.o ?? 1) * fog(d, cam.fogStart, cam.fogLen) * clamp01((f + d) / (f * 0.45) - 0.4);
  const b = dof(d, cam.dofK, cam.dofMax) + (p.b || 0);
  el.style.transform = `translate(-50%,-50%) translate(${q.x}px,${q.y}px) perspective(900px) rotateX(${p.rx || 0}deg) rotateY(${p.ry || 0}deg) rotate(${p.r || 0}deg) scale(${(p.s ?? 1) * q.s * (p.sx ?? 1)},${(p.s ?? 1) * q.s * (p.sy ?? 1)})`;
  el.style.opacity = String(clamp01(o));
  el.style.filter = b > 0.15 ? `blur(${b.toFixed(2)}px)` : 'none';
  el.style.zIndex = String(Math.round(20000 - d));
  el.style.visibility = o <= 0.002 ? 'hidden' : 'visible';
}
