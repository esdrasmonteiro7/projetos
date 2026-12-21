// Kit compartilhado das peças da VIEIRA: curvas suaves, estrelinha, emojis e texto alinhado à esquerda.
import { ease, clamp01 } from '../../../engine/time.js';
import { T, div } from '../../../engine/components.js';
import { checkEmojiSVG } from './emoji/check.js';

export const E = {
  ...ease,
  outQuint: (x) => 1 - Math.pow(1 - x, 5),
  inOutQuint: (x) => (x < 0.5 ? 16 * x ** 5 : 1 - Math.pow(-2 * x + 2, 5) / 2),
  inOutSine: (x) => -(Math.cos(Math.PI * x) - 1) / 2,
  inQuad: (x) => x * x,
  // mola amortecida (para "cair e assentar" sem quique duro)
  spring: (x, k = 7, w = 11) => (x >= 1 ? 1 : 1 - Math.exp(-k * x) * Math.cos(w * x)),
};
export const sinp = (x) => Math.sin(Math.PI * clamp01(x));
export const STAR = (c = '#fff') => `<svg viewBox="0 0 40 40" width="100%" height="100%"><path d="M20 0 C21.5 13 27 18.5 40 20 C27 21.5 21.5 27 20 40 C18.5 27 13 21.5 0 20 C13 18.5 18.5 13 20 0Z" fill="${c}"/></svg>`;

export function starEmoji(parent, size = 118) {
  const e = div(parent, '', { position: 'absolute', width: size + 'px', height: size + 'px' });
  e.innerHTML = `<img src="../../assets/marcas/vieira/emoji/estrelas.png" style="width:100%;height:100%">`;
  return e;
}
export function checkEmoji(parent, size = 120) {
  const e = div(parent, '', { position: 'absolute', width: size + 'px', height: size + 'px' });
  e.innerHTML = checkEmojiSVG();
  return e;
}
export function sparkle(parent, size, color = '#fff') {
  const e = div(parent, '', { position: 'absolute', width: size + 'px', height: size + 'px' });
  e.innerHTML = STAR(color);
  return e;
}
// Texto cujo lado esquerdo fica em x (mede depois que as fontes carregaram).
export function leftText(parent, str, x, y, o) {
  const n = T(parent, str, { x: 0, y, ...o });
  const w = n.el.getBoundingClientRect().width;
  n.el.style.left = x + w / 2 + 'px';
  n.width = w;
  return n;
}
