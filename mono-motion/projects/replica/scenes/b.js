// Seção B (25.9–46.6 s): legenda (cor e tamanho), palavra que muda o sentido, Faturei/Lucrei,
// "letra pequena", filme de animação, "Um erro muito comum", "uma palavra solta", "dinheiro" + moeda.
import { T, div, place, pushOut, blurIn, comb, Glint, Cursor, Stroke, HighlightWord, prog, kf, ease, mix, clamp01 } from '../../../engine/components.js';
import { View3D, Coin } from '../../../engine/objects3d.js';

const E = ease;
const INK = '#111';

// Pílula escura com seletor de cor (círculo) e slider de tamanho (A — A)
function SizeSlider(parent) {
  const el = div(parent, '', { position: 'absolute', width: '414px', height: '100px', borderRadius: '30px', background: 'linear-gradient(180deg,#3a3a3a,#1d1d1d)', boxShadow: '0 18px 40px rgba(0,0,0,.25), inset 0 1px 0 rgba(255,255,255,.12)' });
  el.innerHTML = `
    <div class="sw" style="position:absolute;left:30px;top:30px;width:40px;height:40px;border-radius:50%;background:#8a8a8a;box-shadow:0 0 0 4px #dcdcdc inset"></div>
    <div style="position:absolute;left:96px;top:26px;width:2px;height:48px;background:rgba(255,255,255,.15)"></div>
    <div style="position:absolute;left:142px;top:36px;color:#ddd;font:700 18px Display">A</div>
    <div style="position:absolute;left:170px;top:49px;width:170px;height:3px;border-radius:2px;background:rgba(255,255,255,.22)"></div>
    <div class="fill" style="position:absolute;left:170px;top:49px;width:0;height:3px;border-radius:2px;background:#f2f2f2"></div>
    <div class="knob" style="position:absolute;left:170px;top:40px;width:22px;height:22px;margin-left:-11px;border-radius:50%;background:#f2f2f2"></div>
    <div style="position:absolute;left:352px;top:24px;color:#f2f2f2;font:800 36px Display">A</div>`;
  const sw = el.querySelector('.sw'), knob = el.querySelector('.knob'), fill = el.querySelector('.fill');
  return {
    el,
    set: (p) => place(el, p),
    value(v, swatch) { knob.style.left = 170 + 170 * v + 'px'; fill.style.width = 170 * v + 'px'; sw.style.background = swatch; },
  };
}

export default function sectionB(st) {
  // ------------------------------------------------------------ B1 "Legenda" + slider de cor e tamanho
  st.scene(25.86, 29.05, (el) => {
    const grp = div(el, '', { position: 'absolute', inset: '0' });
    const sel = div(grp, '', { position: 'absolute', background: '#dcdcdc' });
    const word = T(grp, 'Legenda', { y: 520, size: 70, weight: 800, color: '#7a7a7a' });
    const caret = div(grp, '', { position: 'absolute', width: '3px', background: INK });
    caret.innerHTML = '<div style="position:absolute;left:-4px;top:-8px;width:11px;height:11px;border-radius:50%;background:#111"></div>';
    const sl = SizeSlider(grp);
    const cor = T(grp, 'cor', { x: 262, y: 836, size: 44, weight: 800, color: INK });
    const tam = T(grp, 'e tamanho', { x: 410, y: 836, size: 44, weight: 500, color: INK });
    const cur = Cursor(grp, { size: 50 });
    return (t) => {
      // tamanho cresce com o slider
      const v = kf(t, [[26.95, 0.05], [27.6, 0.45], [28.25, 1]], E.inOutCubic);
      const size = mix(1, 2.0, v);
      const ink = t < 26.62 ? '#7a7a7a' : INK;
      word.el.style.color = ink;
      word.set({ s: size, y: kf(t, [[26.9, 0], [28.3, -10]]) });
      // seleção cinza e caret
      const wW = 270 * size, hH = 84 * size;
      const selP = kf(t, [[25.95, 0.0], [26.15, 1]], E.inOutCubic);
      const caretP = kf(t, [[26.9, 0], [27.15, 1]], E.inOutCubic);
      Object.assign(sel.style, { left: 360 - wW / 2 + 'px', top: 520 - 10 - hH / 2 + 'px', width: wW * selP + 'px', height: hH + 'px', opacity: String(prog(t, 25.9, 26.0)) });
      Object.assign(caret.style, { left: 360 - wW / 2 + wW * caretP - 1 + 'px', top: 520 - 10 - hH / 2 + 'px', height: hH + 'px' });
      // slider
      const sIn = blurIn(t, 26.2, 0.35, { dy: 40, blur: 10, s: 0.9 });
      sl.set(comb(sIn, { x: kf(t, [[26.2, 339], [27.6, 346], [28.4, 334]]), y: kf(t, [[26.2, 722], [27.6, 710]], E.inOutCubic) }));
      sl.value(v, t < 26.62 ? '#8a8a8a' : '#f2f2f2');
      cor.reveal(t, 27.2, { stagger: 0.04 }); tam.reveal(t, 27.3, { stagger: 0.025 });
      // cursor: vai ao círculo, clica; pega o botão do slider e arrasta
      const kx = 339 - 207 + 170 + 170 * v, ky = 710 + 1;
      const cx = kf(t, [[26.2, 300], [26.5, 236], [26.8, 236], [27.0, kx], [28.4, kx]], E.inOutCubic);
      const cy = kf(t, [[26.2, 820], [26.5, 735], [26.8, 735], [27.0, ky + 10], [28.4, ky + 12]], E.inOutCubic);
      cur.set({ x: cx, y: cy, o: prog(t, 26.2, 26.4), click: prog(t, 26.55, 26.75) + prog(t, 27.0, 27.15) * (t < 27.15 ? 1 : 0) });
      const out = prog(t, 28.55, 29.0, E.inCubic);
      grp.style.transform = `translateY(${-140 * out}px) scale(${mix(1, 0.8, out)})`;
      grp.style.filter = out > 0 ? `blur(${out * 12}px)` : 'none';
      grp.style.opacity = String(1 - out);
    };
  });

  // ------------------------------------------------------------ B2 "aquela palavra que muda o sentido."
  st.scene(28.75, 31.8, (el) => {
    const a = T(el, 'aquela', { x: 326, y: 444, size: 64, weight: 500, color: INK });
    const hw = HighlightWord(el, 'palavra', { x: 344, y: 585, size: 124, weight: 800, ink: INK, box: INK, inv: '#fafafa', padX: 0.1, padY: 0.06 });
    const q = T(el, 'que muda o', { x: 290, y: 704, size: 56, weight: 500, color: INK });
    const s = T(el, 'sentido.', { x: 372, y: 800, size: 92, weight: 800, color: INK });
    const u = Stroke(el, 'M4 14 C 50 6, 110 4, 150 8', { w: 160, h: 20, width: 3, color: INK });
    return (t) => {
      const inn = blurIn(t, 28.85, 0.4, { dy: 80, blur: 14, s: 1.1 });
      a.set(comb(inn, { y: kf(t, [[29.6, 0], [30.0, 6]]) }));
      hw.select(kf(t, [[29.75, 0], [30.1, 1]], E.inOutCubic), t > 29.55 && t < 30.1);
      q.reveal(t, 30.35, { stagger: 0.025 });
      s.reveal(t, 30.7, { stagger: 0.035 });
      u.set({ x: 420, y: 850 }); u.draw(prog(t, 31.1, 31.35, E.outCubic));
      const out = pushOut(t, 31.5, 0.3, { dy: -160, blur: 14 });
      a.set(comb(inn, out)); hw.set(comb(inn, out)); q.set(out); s.set(out); u.set(comb(out, { x: 420, y: 850 }));
    };
  });

  // ------------------------------------------------------------ B3 "Faturei 100 mil" -> "Lucrei 100 mil" -> íris escura
  st.scene(31.6, 34.65, (el) => {
    const f = T(el, 'Faturei', { x: 330, y: 500, size: 110, weight: 700, color: INK });
    const l = T(el, 'Lucrei', { x: 330, y: 496, size: 110, weight: 800, color: INK });
    const n = T(el, '100 mil', { x: 340, y: 668, size: 156, weight: 800, color: INK });
    const u = Stroke(el, 'M4 12 C 60 4, 130 2, 180 6', { w: 190, h: 20, width: 3, color: INK });
    return (t) => {
      f.reveal(t, 31.72, { stagger: 0.03 });
      f.set(comb({ r: -3 }, { b: 12 * prog(t, 32.95, 33.2), o: 1 - prog(t, 32.95, 33.2), y: -25 * prog(t, 32.95, 33.2) }));
      l.set(comb({ r: -3 }, blurIn(t, 33.15, 0.3, { dy: 25, blur: 14 })));
      n.reveal(t, 32.0, { stagger: 0.04 });
      n.set({ r: -3, y: kf(t, [[33.1, 0], [33.4, -18]], E.inOutCubic) });
      u.set({ x: 452, y: 742, r: -3 }); u.draw(prog(t, 32.45, 32.7, E.outCubic));
      u.el.style.opacity = String(1 - prog(t, 32.85, 33.0));
    };
  });

  // ------------------------------------------------------------ B4 íris escura: "A diferença tá no verbo." + [Lucrei]
  st.scene(34.12, 36.7, (el) => {
    const dark = div(el, 'bg bg-dark', {});
    const rim = div(el, '', { position: 'absolute', width: '100px', height: '100px', borderRadius: '50%', boxShadow: '0 0 0 3px rgba(150,150,150,.8), 0 0 30px rgba(0,0,0,.4)' });
    const box = div(el, '', {});
    const a = T(box, 'A diferença', { x: 345, y: 318, size: 62, weight: 500 });
    const b = T(box, 'tá no verbo.', { x: 345, y: 394, size: 66, weight: 800 });
    const hw = HighlightWord(box, 'Lucrei', { x: 0, y: 0, size: 118, weight: 800, ink: '#f4f4f4', box: '#f4f4f4', inv: '#111', padX: 0.12, padY: 0.08 });
    hw.el.style.left = '345px'; hw.el.style.top = '517px';
    hw.select(1);
    const n = T(box, '100 mil', { x: 345, y: 676, size: 72, weight: 800, color: '#9a9a9a' });
    return (t) => {
      const ir = prog(t, 34.12, 34.62, E.inCubic);
      const R = mix(0, 900, ir);
      const clip = t < 34.62 ? `circle(${R}px at 345px 620px)` : 'none';
      el.style.clipPath = clip;
      place(rim, { x: 345, y: 620, s: R / 50, o: t < 34.62 ? 1 : 0 });
      a.set(comb(blurIn(t, 34.5, 0.3, { blur: 10, dy: 20 }), { y: kf(t, [[35.1, 0], [35.35, -4]]) }));
      b.reveal(t, 35.12, { stagger: 0.03 });
      const shift = kf(t, [[35.1, 0], [35.35, 43]], E.inOutCubic);
      hw.set({ x: -345 + 345, y: shift, r: -3, s: 1 });
      n.set({ y: shift * 1.2, s: kf(t, [[35.1, 1], [35.35, 0.75]]) });
      // apaga a caixa: a seleção encolhe da esquerda para a direita
      const del = prog(t, 36.2, 36.5, E.inOutCubic);
      hw.top.style.clipPath = `inset(0 0 0 ${del * 100}%)`;
      hw.caret.style.opacity = del > 0 && del < 1 ? '1' : '0';
      const out = pushOut(t, 36.4, 0.3, { dy: -40, blur: 12 });
      a.set(comb(out, { y: -4 })); b.set(out);
      n.set(comb(out, { y: shift * 1.2, s: 0.75 }));
      hw.set(comb({ y: shift, r: -3 }, { o: 1 - prog(t, 36.55, 36.7), b: 10 * prog(t, 36.55, 36.7), y: 80 * prog(t, 36.5, 36.7), x: -60 * prog(t, 36.5, 36.7) }));
    };
  });

  // ------------------------------------------------------------ B5 "Vendedor de curso 100 mil Lucrei" + "letra pequena."
  st.scene(36.45, 39.6, (el) => {
    const grp = div(el, '', { position: 'absolute', inset: '0' });
    const v = T(grp, 'Vendedor de curso', { x: 345, y: 352, size: 48, weight: 500 });
    const n = T(grp, '100 mil', { x: 345, y: 504, size: 156, weight: 800 });
    const l = T(grp, 'Lucrei', { x: 345, y: 694, size: 66, weight: 800 });
    const lp = T(grp, 'letra pequena.', { x: 345, y: 772, size: 50, weight: 800 });
    const cur = Cursor(grp, { size: 44 });
    return (t) => {
      v.reveal(t, 36.55, { stagger: 0.02 });
      n.set(blurIn(t, 36.6, 0.35, { dy: -40, blur: 14 }));
      const sh = prog(t, 37.95, 38.3, E.inOutCubic);
      l.set(comb(blurIn(t, 36.45, 0.3, { dy: -60, blur: 12 }), { s: mix(1, 0.46, sh), y: -18 * sh }));
      lp.reveal(t, 38.32, { stagger: 0.03 });
      cur.set({ x: kf(t, [[36.6, 600], [37.3, 570], [37.9, 560], [38.3, 474]], E.inOutCubic), y: kf(t, [[36.6, 880], [37.3, 830], [37.9, 830], [38.3, 712]], E.inOutCubic), o: prog(t, 36.55, 36.8) * (1 - prog(t, 39.0, 39.3)) });
      const out = prog(t, 39.15, 39.55, E.inCubic);
      grp.style.transform = `translate(${-30 * out}px, ${-60 * out}px) rotate(${-4 * out}deg)`;
      grp.style.filter = out > 0 ? `blur(${12 * out}px)` : 'none';
      grp.style.opacity = String(1 - out);
    };
  });

  // ------------------------------------------------------------ B6 filme com bolas de basquete + "Animações"
  st.scene(39.25, 40.75, (el) => {
    const film = div(el, '', { position: 'absolute', left: '0', top: '0', width: '1900px', height: '250px', transformStyle: 'preserve-3d' });
    let html = '<div style="position:absolute;inset:0;background:linear-gradient(180deg,#2a2a2a,#0e0e0e 18%,#161616 82%,#2a2a2a);border-radius:6px;box-shadow:0 20px 40px rgba(0,0,0,.6)"></div>';
    for (let i = 0; i < 64; i++) html += `<div style="position:absolute;left:${10 + i * 30}px;top:10px;width:15px;height:15px;border-radius:2px;background:#cfcfcf"></div><div style="position:absolute;left:${10 + i * 30}px;bottom:10px;width:15px;height:15px;border-radius:2px;background:#cfcfcf"></div>`;
    for (let i = 0; i < 8; i++) html += `<div style="position:absolute;left:${16 + i * 235}px;top:38px;width:222px;height:174px;background:radial-gradient(circle at 50% 40%,#3a3a3a,#141414);border:1px solid #333">${ballSVG(92, 60 + (i % 3) * 14, 38 + (i % 2) * 22)}</div>`;
    film.innerHTML = html;
    const ball = div(el, '', { position: 'absolute', width: '110px', height: '110px' });
    ball.innerHTML = ballSVG(110, 0, 0, true);
    const an = T(el, 'Animações', { x: 345, y: 724, size: 112, weight: 800 });
    return (t) => {
      const p = prog(t, 39.25, 40.7);
      film.style.transform = `translate(${mix(300, -1300, p)}px, ${mix(330, 250, p)}px) perspective(900px) rotateY(${mix(-30, 18, p)}deg) rotateZ(${mix(-6, 6, p)}deg) scale(${mix(1, 1.25, p)})`;
      film.style.filter = t > 40.35 ? `blur(${prog(t, 40.35, 40.7) * 8}px)` : 'none';
      an.reveal(t, 39.5, { stagger: 0.03 });
      an.set(pushOut(t, 40.35, 0.3, { dy: 20, blur: 12 }));
      // bola salta do filme e cai em direção ao "Um erro"
      const bp = prog(t, 40.2, 40.75, E.inOutCubic);
      place(ball, { x: mix(330, 560, bp), y: mix(380, 540, bp) - Math.sin(Math.PI * bp) * 90, s: mix(1.4, 0.72, bp), r: bp * 200, o: prog(t, 40.15, 40.25) });
    };
  });

  // ------------------------------------------------------------ B7 "Um erro muito comum"
  st.scene(40.55, 42.05, (el) => {
    const um = T(el, 'Um erro', { x: 345, y: 540, size: 132, weight: 800 });
    const oc = um.chars[um.chars.length - 1];
    const ball = div(el, '', { position: 'absolute', width: '80px', height: '80px' });
    ball.innerHTML = ballSVG(80, 0, 0, true);
    let ox = null;
    const mc = T(el, 'muito comum', { x: 360, y: 632, size: 58, weight: 500 });
    return (t) => {
      um.reveal(t, 40.5, { stagger: 0.03 });
      if (ox === null) { const r = oc.getBoundingClientRect(), rs = el.getBoundingClientRect(), k = 720 / rs.width; ox = (r.left + r.width / 2 - rs.left) * k; }
      const oo = prog(t, 40.92, 41.02);
      oc.style.opacity = String(oo);
      place(ball, { x: kf(t, [[40.55, ox + 50], [40.75, ox]], E.outCubic), y: kf(t, [[40.55, 470], [40.75, 552]], E.outCubic), r: kf(t, [[40.55, 0], [41.0, 120]]), o: 1 - oo });
      mc.reveal(t, 41.05, { stagger: 0.03 });
      const out = pushOut(t, 41.78, 0.28, { dy: -60, blur: 14 });
      um.set(out); mc.set(out);
    };
  });

  // ------------------------------------------------------------ B8 "Ilustrar uma palavra solta" (solta cai)
  st.scene(41.95, 43.85, (el) => {
    const a = T(el, 'Ilustrar', { x: 360, y: 414, size: 66, weight: 500 });
    const b = T(el, 'uma palavra', { x: 360, y: 510, size: 94, weight: 800 });
    const c = T(el, 'solta', { x: 360, y: 662, size: 142, weight: 900 });
    return (t) => {
      a.reveal(t, 41.85, { stagger: 0.03 });
      b.reveal(t, 42.1, { stagger: 0.025 });
      c.reveal(t, 42.6, { stagger: 0.04, rise: 0.8 });
      // letras de "solta" se soltam e caem em arco
      c.chars.forEach((ch, i) => {
        const p = prog(t, 43.0 + i * 0.04, 43.65 + i * 0.04, E.inOutCubic);
        if (p <= 0) return;
        const ang = (i - 2) * 14 * p;
        ch.style.transform = `translate(${(i - 2) * 18 * p}px, ${p * 360 + Math.abs(i - 2) * 30 * p}px) rotate(${ang}deg)`;
        ch.style.filter = `blur(${p * 6}px)`;
        ch.style.opacity = String(1 - p * 0.9);
      });
      const out = pushOut(t, 43.55, 0.28, { dy: -80, blur: 12 });
      a.set(out); b.set(out);
    };
  });

  // ------------------------------------------------------------ B9 "dinheiro" (traço de luz) -> letras se espalham
  st.scene(43.6, 45.0, (el) => {
    const d = T(el, 'dinheiro', { x: 360, y: 572, size: 112, weight: 800 });
    const line = div(el, '', { position: 'absolute', left: '170px', top: '640px', width: '380px', height: '2px', background: 'linear-gradient(90deg,transparent,rgba(255,255,255,.5),transparent)' });
    const g = Glint(el, { size: 60 });
    return (t) => {
      d.reveal(t, 43.62, { stagger: 0.04, blur: 4 });
      const spread = prog(t, 44.15, 44.6, E.inOutCubic);
      d.el.style.letterSpacing = `${-0.055 + spread * 0.25}em`;
      d.set({ x: -spread * 260, b: spread * 6, o: 1 - prog(t, 44.6, 44.95) });
      line.style.opacity = String(prog(t, 43.75, 43.9) * (1 - prog(t, 44.3, 44.5)));
      g.set({ x: kf(t, [[43.7, 250], [44.3, 470]]), y: 640, o: prog(t, 43.7, 43.8) * (1 - prog(t, 44.25, 44.4)) });
    };
  });

  // ------------------------------------------------------------ B10 moeda girando -> cai deitada no chão claro
  st.scene(44.45, 46.95, (el) => {
    const shadow = div(el, '', { position: 'absolute', width: '420px', height: '70px', borderRadius: '50%', background: 'radial-gradient(ellipse, rgba(0,0,0,.35), rgba(0,0,0,0) 70%)' });
    const v = new View3D(el, { w: 720, h: 1280, fov: 30, z: 12, exposure: 1.0 });
    v.set({ x: 360, y: 640 });
    const coin = Coin({ r: 1, th: 0.17 }); v.scene.add(coin);
    const g = Glint(el, { size: 90 });
    return (t) => {
      const inn = prog(t, 44.45, 45.0, E.outCubic);
      const fall = prog(t, 46.2, 46.9, E.inOutCubic);
      const s = kf(t, [[44.45, 0.3], [45.0, 0.95], [45.9, 1.15], [46.2, 1.3], [46.5, 1.12], [46.9, 0.75]], E.inOutCubic);
      coin.scale.setScalar(s);
      coin.position.set(kf(t, [[44.45, 0.8], [45.0, -0.3], [45.9, 0.06], [46.2, 0.12], [46.9, 0]], E.inOutCubic), kf(t, [[44.45, 0.25], [45.0, 0.2], [45.9, 0.8], [46.2, 0.8], [46.5, 0.4], [46.9, -0.55]], E.inOutCubic), 0);
      // gira em torno do eixo vertical (2,5 voltas) e depois tomba para trás
      const spin = kf(t, [[44.45, -0.7], [45.0, 0], [45.4, Math.PI / 2], [45.6, Math.PI], [45.8, Math.PI * 1.5], [46.05, Math.PI * 2 - 0.3, E.outCubic], [46.4, Math.PI * 2 - 0.42]]);
      coin.rotation.set(-fall * 1.1, spin, kf(t, [[44.45, 0.3], [45.5, -0.1], [45.9, 0], [46.1, -0.25], [46.5, -0.1]], E.inOutCubic));
      v.render();
      place(shadow, { x: 360, y: kf(t, [[44.6, 900], [46.2, 900], [46.9, 790]]), s: kf(t, [[44.6, 0.6], [46.2, 1], [46.9, 0.75]]), o: 0.15 + 0.6 * fall });
      g.set({ x: 290, y: 400, o: Math.sin(Math.PI * prog(t, 45.75, 46.05)) });
    };
  });
}

let BUID = 0;
function ballSVG(size, x = 0, y = 0, solo = false) {
  const u = ++BUID;
  const pos = solo ? '' : `position:absolute;left:${x}px;top:${y}px;`;
  return `<svg viewBox="0 0 100 100" width="${size}" height="${size}" style="${pos}">
    <defs><radialGradient id="bb${u}" cx="35%" cy="30%" r="75%"><stop offset="0" stop-color="#f2f2f2"/><stop offset=".55" stop-color="#9a9a9a"/><stop offset="1" stop-color="#3a3a3a"/></radialGradient></defs>
    <circle cx="50" cy="50" r="46" fill="url(#bb${u})"/>
    <path d="M4 50h92M50 4v92M18 18c18 14 18 50 0 64M82 18c-18 14-18 50 0 64" stroke="#2a2a2a" stroke-width="3" fill="none"/></svg>`;
}
