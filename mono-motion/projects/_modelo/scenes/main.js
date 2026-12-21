// Modelo com os 4 padrões mais usados do estilo: gancho com letras subindo, palavra em caixa de seleção,
// cursor + input digitando o CTA e saída com desfoque. Copie a pasta _modelo e troque textos e tempos.
import { T, div, place, pushOut, blurIn, comb, HighlightWord, InputBar, Cursor, Stroke, Glint, prog, kf, ease } from '../../../engine/components.js';

const E = ease;
const INK = '#111';

export default function cenas(st) {
  // 1) Gancho: linha de apoio + palavra de impacto, letra a letra, saindo para cima com desfoque
  st.scene(0, 3.45, (el) => {
    const a = T(el, 'Por que o seu vídeo', { y: 560, size: 64, weight: 500 });
    const b = T(el, 'não prende?', { y: 650, size: 112, weight: 900 });
    const u = Stroke(el, 'M6 18 C 110 6, 240 4, 360 12', { w: 370, h: 28, width: 3 });
    const g = Glint(el, { size: 60 });
    return (t) => {
      a.reveal(t, 0.2);
      b.reveal(t, 0.7, { stagger: 0.04 });
      u.set({ x: 360, y: 730 }); u.draw(prog(t, 1.4, 1.75, E.outCubic));
      const p = u.point(prog(t, 1.4, 1.75, E.outCubic));
      g.set({ x: 175 + p.x, y: 716 + p.y, o: prog(t, 1.4, 1.45) * (1 - prog(t, 1.75, 1.85)) });
      const out = pushOut(t, 3.1, 0.3);
      a.set(out); b.set(out); u.set(comb(out, { x: 360, y: 730 }));
    };
  });

  // 2) Fundo claro: a palavra que muda o sentido ganha a caixa de seleção
  st.scene(3.4, 6.25, (el) => {
    const a = T(el, 'falta a palavra', { y: 520, size: 64, weight: 500, color: INK });
    const hw = HighlightWord(el, 'certa', { x: 360, y: 640, size: 150, weight: 900, ink: INK, box: INK, inv: '#fafafa' });
    return (t) => {
      a.reveal(t, 3.5);
      hw.set(blurIn(t, 3.9, 0.4));
      hw.select(kf(t, [[4.6, 0], [5.0, 1]], E.inOutCubic), t > 4.3 && t < 5.0);
      const out = pushOut(t, 5.9, 0.3);
      a.set(out); hw.set(comb(blurIn(t, 3.9, 0.4), out));
    };
  });

  // 3) CTA: "Comenta" + input digitando + cursor clicando em enviar
  st.scene(6.2, 9, (el) => {
    const co = T(el, 'Comenta', { x: 340, y: 450, size: 86, weight: 800 });
    const bar = InputBar(el, { w: 530, h: 122, size: 66, weight: 800 });
    const cur = Cursor(el, { size: 52 });
    return (t) => {
      co.set(blurIn(t, 6.3, 0.4));
      bar.set(comb(blurIn(t, 6.3, 0.4), { x: 339, y: 610 }));
      bar.type('ROTEIRO', kf(t, [[6.9, 0], [7.7, 7]]), t, t < 8.2);
      bar.button({ s: 1 - 0.15 * Math.sin(Math.PI * prog(t, 8.2, 8.4)) });
      cur.set({ x: kf(t, [[6.5, 660], [8.1, 548]], E.inOutCubic), y: kf(t, [[6.5, 820], [8.1, 618]], E.inOutCubic), o: prog(t, 6.5, 6.8), click: prog(t, 8.2, 8.4) });
    };
  });
}
