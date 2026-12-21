// Seção A (0–26 s): gancho, "comerciais da Apple", "cara de I.A", prompt de 30 linhas,
// "direção criativa", seletor de fontes, legenda palavra por palavra, vírgula.
import { T, div, place, pushOut, blurIn, comb, Glint, InputBar, Glass, Picker, Stroke, prog, kf, ease, mix, clamp01 } from '../../../engine/components.js';
import { View3D, Lens, Phone, RetroMac, THREE } from '../../../engine/objects3d.js';
import { starburstSVG } from '../../../engine/components.js';

const E = ease;
const PX = 199 / 12; // px por unidade 3D na distância 1 (fov 30, altura 1280)

export default function sectionA(st) {
  // ------------------------------------------------------------ A1 lente + "Por que animações" + "Claude"
  st.scene(0, 2.08, (el) => {
    const v = new View3D(el, { w: 720, h: 1280, fov: 30, z: 12, exposure: 1.05 });
    v.set({ x: 360, y: 640 });
    const lens = Lens(); v.scene.add(lens);
    const a = T(el, 'Por que', { y: 912, size: 140, weight: 700 });
    const b = T(el, 'animações', { y: 922, size: 112, weight: 800 });
    const c = T(el, 'Claude', { y: 910, size: 140, weight: 800 });
    return (t) => {
      const s = kf(t, [[0, 1.0], [0.8, 1.2], [1.4, 1.45], [1.62, 1.5], [2.08, 2.6]], E.inCubic);
      lens.scale.setScalar(s);
      lens.position.set(kf(t, [[0, -0.05], [0.8, 0.15], [1.4, -0.22], [1.97, -0.1]], E.inOutCubic),
        kf(t, [[0, 0.9], [0.8, 1.2], [1.4, 1.18], [1.97, 0.9]], E.inOutCubic), 0);
      lens.rotation.set(kf(t, [[0, -1.0], [0.8, -0.22], [1.4, 0.03]], E.outCubic), kf(t, [[0, 0.55], [0.8, -0.22], [1.4, 0.0]], E.inOutCubic), kf(t, [[0, 0.5], [1.9, -0.4]]));
      lens.userData.logo(prog(t, 0.6, 1.3, E.inOutCubic));
      v.render();
      v.canvas.style.filter = t > 1.75 ? `blur(${prog(t, 1.75, 2.08) * 9}px)` : 'none';
      v.canvas.style.opacity = String(1 - prog(t, 1.98, 2.08));
      // textos
      const sh = prog(t, 0.28, 0.52, E.inOutCubic);
      a.set(comb({ y: mix(0, -88, sh), s: mix(1, 0.4, sh) }, { o: 1 - prog(t, 1.08, 1.25), b: prog(t, 1.08, 1.25) * 10, y: -20 * prog(t, 1.08, 1.25) }));
      b.reveal(t, 0.33, { stagger: 0.035 });
      b.set({ x: 70 * prog(t, 1.1, 1.3, E.inCubic), b: 12 * prog(t, 1.1, 1.3), o: 1 - prog(t, 1.12, 1.3) });
      c.set(comb(blurIn(t, 1.36, 0.3, { blur: 18, dy: 10 }), { s: 1 + 0.6 * prog(t, 1.7, 1.97, E.inCubic), b: 14 * prog(t, 1.72, 1.97), o: 1 - prog(t, 1.82, 1.97) }));
    };
  });

  // ------------------------------------------------------------ A2 iPhone: dentro da lente -> traseira -> perfil -> frente -> zoom na tela
  st.scene(1.98, 4.88, (el) => {
    const v = new View3D(el, { w: 720, h: 1280, fov: 30, z: 12, exposure: 1.0 });
    v.set({ x: 360, y: 640 });
    const ph = Phone(); v.scene.add(ph);
    const c1 = T(el, 'Comerciais', { y: 200, size: 70, weight: 800 });
    const c2 = T(el, 'da Apple', { y: 280, size: 70, weight: 800 });
    let lastN = -1;
    const cam = v.camera;
    const tmp = new THREE.Vector3();
    return (t) => {
      // rotação: traseira (y=π) -> perfil (1.5π) -> frente (2π)
      const ry = Math.PI * kf(t, [[1.95, 0.9], [3.4, 0.86], [3.95, 1.5], [4.25, 1.97], [4.88, 2.0]], E.inOutCubic);
      ph.rotation.set(kf(t, [[1.95, 0.25], [3.4, -0.08], [4.3, 0.05]], E.inOutCubic), ry, kf(t, [[1.95, 0.1], [3.4, 0.2], [3.9, 0.05], [4.4, -0.1], [4.7, 0], [4.88, 0]], E.inOutCubic));
      ph.position.set(kf(t, [[1.95, 0], [3.4, -0.2], [4.4, -0.1]], E.inOutCubic), kf(t, [[1.95, 0], [3.4, -0.62], [4.4, -0.5], [4.88, -0.35]]), 0);
      ph.updateMatrixWorld(true);
      // câmera: começa colada numa lente e recua; no fim mergulha na tela
      const lensW = ph.userData.lensWorld(), modW = ph.userData.moduleWorld();
      const p1 = prog(t, 1.98, 2.55, E.inOutCubic), p2 = prog(t, 2.5, 3.3, E.inOutCubic);
      const dist = kf(t, [[1.98, 1.25], [2.3, 2.2], [2.6, 3.7], [3.3, 8.9], [3.6, 9.2], [4.45, 9.4], [4.75, 3.7], [4.88, 2.0]], E.inOutCubic);
      const tx = mix(mix(lensW.x, modW.x, p1), ph.position.x, p2), ty = mix(mix(lensW.y, modW.y, p1), ph.position.y, p2);
      cam.position.set(tx, ty, Math.max(dist, 0.4) + (t > 4.4 ? 0.09 : 0));
      cam.lookAt(tx, ty, 0);
      // tela: "E as suas?" digitado
      const n = Math.floor(kf(t, [[4.02, 0], [4.5, 10]]));
      if (n !== lastN) {
        lastN = n;
        ph.userData.screen((ctx, w, h) => {
          ctx.save(); ctx.translate(w / 2, h / 2 + 20); ctx.rotate(0.1);
          ctx.fillStyle = '#111'; ctx.textAlign = 'center';
          ctx.font = '500 78px Display'; ctx.letterSpacing = '-3px'; ctx.fillText('E as'.slice(0, Math.min(n, 4)), -30, -30);
          ctx.font = '900 150px Display'; ctx.letterSpacing = '-8px'; ctx.fillText('suas?'.slice(0, Math.max(0, n - 4)), 0, 100);
          ctx.restore();
        });
      }
      v.render();
      v.canvas.style.filter = t < 2.2 ? `blur(${(1 - prog(t, 1.98, 2.2)) * 9}px)` : 'none';
      v.canvas.style.opacity = String(prog(t, 1.98, 2.06));
      // textos
      c1.reveal(t, 2.42, { stagger: 0.03 });
      const shr = prog(t, 2.5, 3.05, E.outCubic);
      c1.set(comb({ y: mix(50, 0, shr), s: mix(1.45, 1, shr) }, { o: 1 - prog(t, 3.72, 3.92), b: 10 * prog(t, 3.72, 3.92), y: -20 * prog(t, 3.72, 3.92) }));
      c2.reveal(t, 3.12, { stagger: 0.035 });
      c2.set({ o: 1 - prog(t, 3.72, 3.92), b: 10 * prog(t, 3.72, 3.92), y: -20 * prog(t, 3.72, 3.92) });
    };
  });

  // ------------------------------------------------------------ A3 "E as suas?" em tela cheia (claro)
  st.scene(4.86, 5.4, (el) => {
    const a = T(el, 'E as', { y: 562, size: 92, weight: 500, color: '#111' });
    const b = T(el, 'suas?', { y: 735, size: 196, weight: 900, color: '#111' });
    return (t) => {
      const z = { s: mix(1.08, 1, prog(t, 4.86, 5.1, E.outCubic)) };
      const out = { y: -230 * prog(t, 5.12, 5.38, E.inCubic), s: mix(1, 0.62, prog(t, 5.12, 5.38, E.inCubic)), b: 9 * prog(t, 5.12, 5.36), o: 1 - prog(t, 5.25, 5.4) };
      a.set(comb(z, out)); b.set(comb(z, out));
    };
  });

  // ------------------------------------------------------------ A4 Mac com cara de I.A
  st.scene(5.18, 7.3, (el) => {
    const shadow = div(el, '', { position: 'absolute', width: '520px', height: '90px', borderRadius: '50%', background: 'radial-gradient(ellipse, rgba(0,0,0,.28), rgba(0,0,0,0) 70%)' });
    const v = new View3D(el, { w: 720, h: 1280, fov: 30, z: 12, exposure: 1.1 });
    v.set({ x: 360, y: 640 });
    const mac = RetroMac(); v.scene.add(mac);
    const a = T(el, 'com cara de', { y: 852, size: 74, weight: 500, color: '#111' });
    const b = T(el, 'I.A?', { y: 1010, size: 150, weight: 900, color: '#111' });
    return (t) => {
      const inn = prog(t, 5.18, 5.55, E.outCubic);
      const zoom = prog(t, 6.98, 7.3, E.inCubic);
      mac.scale.setScalar(mix(0.5, 0.92, inn));
      mac.position.set(mix(-1.6, 0.1, inn) + kf(t, [[5.55, 0], [6.6, 0.2]]), mix(-0.6, 1.05, inn) + kf(t, [[5.55, 0], [6.6, 0.05]]), 0);
      mac.rotation.set(mix(0.5, 0.12, inn), mix(1.5, 0.62, inn) + kf(t, [[5.55, 0], [6.6, -0.95]], E.inOutCubic), mix(-0.5, 0.0, inn));
      const f = t < 5.82 ? 'neutral' : t < 5.93 ? 'blink' : t < 6.28 ? 'neutral' : t < 6.55 ? 'smile' : 'wink';
      mac.userData.face(f, kf(t, [[5.5, 0], [6.0, 0.6], [6.4, 0]]));
      mac.updateMatrixWorld(true);
      // mergulho na tela
      const sw = mac.userData.screenWorld();
      v.camera.position.set(mix(0, sw.x, zoom), mix(0, sw.y, zoom), mix(12, sw.z + 0.35, zoom));
      v.camera.lookAt(mix(0, sw.x, zoom), mix(0, sw.y, zoom), mix(0, sw.z, zoom));
      v.render();
      place(shadow, { x: 360 + mac.position.x * 16.6, y: 790 + mac.position.y * 4, o: inn * (1 - zoom), s: mac.scale.x });
      a.reveal(t, 5.5, { stagger: 0.03 });
      a.set({ y: kf(t, [[5.5, 0], [6.1, 0], [6.4, 48]], E.inOutCubic), s: kf(t, [[6.1, 1], [6.4, 0.86]], E.inOutCubic), o: 1 - zoom, b: zoom * 8 });
      b.reveal(t, 6.12, { stagger: 0.05, s0: 0.4 });
      b.set({ o: 1 - zoom, b: zoom * 8 });
    };
  });

  // ------------------------------------------------------------ A5 tela CRT -> barra de prompt "Descreva a cena"
  st.scene(7.27, 9.0, (el) => {
    const crt = div(el, '', { position: 'absolute', inset: '-40px', backgroundImage: 'repeating-linear-gradient(0deg, rgba(255,255,255,.05) 0 2px, transparent 2px 6px), repeating-linear-gradient(90deg, rgba(255,255,255,.04) 0 2px, transparent 2px 6px)', backgroundColor: '#151515' });
    const bar = InputBar(el, { w: 600, h: 142, size: 50, weight: 600 });
    const gl = Glint(bar.el, { size: 110 });
    return (t) => {
      crt.style.opacity = String(1 - prog(t, 7.3, 7.55));
      crt.style.filter = `blur(${prog(t, 7.27, 7.5) * 6}px)`;
      const inn = prog(t, 7.3, 7.75, E.outCubic);
      bar.set({ x: 360, y: kf(t, [[7.3, 515], [8.0, 547]], E.outCubic), r: kf(t, [[7.3, 3.5], [8.0, 0]], E.outCubic), b: (1 - inn) * 6, o: inn, s: mix(1.06, 1, inn) });
      bar.type('Descreva a cena', kf(t, [[7.82, 0], [8.42, 15]]), t);
      bar.button({ o: 1, dim: 1 - prog(t, 7.8, 8.0) });
      gl.set({ x: kf(t, [[7.3, 30], [8.9, 200]]), y: 0, o: 0.9 });
    };
  });

  // ------------------------------------------------------------ A6 cartão de prompt com 30 linhas + "30 linhas de prompt"
  const LINES = ['Um celular no centro do quadro.', 'Comece pela lente da câmera.', 'Mostre o reflexo do vidro.', 'O fundo é preto, quase sem luz.',
    'A tela acende devagar.', 'Passe pela borda do aparelho.', 'O movimento começa embaixo.', 'A câmera acompanha o giro.', 'Vemos o aparelho de perfil.',
    'A luz destaca o contorno.', 'Vire a tela para a frente.', 'O texto vem de dentro da tela.', 'Uma pergunta aparece no meio.', 'Mostre a palavra principal.',
    'Em seguida, o fundo some.', 'Dê destaque à última palavra.', 'Use uma fonte sem serifa.', 'O texto entra letra por letra.', 'A frase ocupa a largura.',
    'O fundo começa a clarear.', 'Deixe uma margem à direita.', 'O brilho percorre a tela.', 'A pergunta continua no ar.', 'O ponto final vira um cursor.',
    'O cursor começa a piscar.', 'Ele salta para outra linha.', 'A câmera volta um pouco.', 'O texto termina de aparecer.', 'O celular sai de quadro.', 'O título fica na tela.'];
  st.scene(8.82, 13.15, (el) => {
    const card = Glass(el, { w: 600, h: 142, radius: 30 });
    card.el.style.overflow = 'hidden';
    const list = div(card.el, '', { position: 'absolute', left: '44px', top: '58px', fontFamily: 'Mono', fontSize: '17px', lineHeight: '25.5px', color: '#e9e9e9', whiteSpace: 'pre' });
    const rows = LINES.map((ln, i) => {
      const r = div(list, '', {});
      r.innerHTML = `<b style="font-weight:500;display:inline-block;width:46px">${String(i + 1).padStart(2, '0')}</b>${ln}`;
      return r;
    });
    const gl = Glint(card.el, { size: 90 });
    const n30 = T(el, '30', { y: 588, size: 232, weight: 900 });
    const lab = T(el, 'linhas de prompt', { y: 722, size: 48, weight: 600 });
    const d1 = T(el, 'direção', { y: 555, size: 92, weight: 500 });
    const d2 = T(el, 'criativa', { y: 632, size: 104, weight: 800 });
    const sw = Stroke(el, 'M10 30 C 120 14, 260 12, 330 20', { w: 340, h: 40, width: 3.2 });
    const g2 = Glint(el, { size: 60 });
    return (t) => {
      const grow = prog(t, 8.82, 9.45, E.inOutCubic);
      const shrink = kf(t, [[11.9, 0], [12.3, 0.17], [12.7, 1]], E.inOutCubic);
      const h = mix(142, kf(t, [[9.1, 560], [9.5, 720], [10.6, 870], [11.7, 880]], E.inOutCubic), grow);
      card.size(mix(600, 596, grow), h, 30);
      const rz = kf(t, [[8.82, 0], [9.5, -2.2], [10.6, 3], [11.7, 2], [12.4, 0]], E.inOutCubic);
      card.set({ x: mix(360, 345, grow), y: mix(547, 600, grow) + kf(t, [[10.6, 0], [11.7, -10]]), r: rz, ry: kf(t, [[9, 0], [10, -6], [11.5, 4]], E.inOutCubic),
        s: mix(1, 0.6, shrink), o: 1 - prog(t, 12.55, 12.9), b: 6 * prog(t, 12.55, 12.9) });
      const nLines = kf(t, [[8.95, 0], [9.5, 13], [10.6, 29], [10.75, 30]]);
      rows.forEach((r, i) => {
        const p = clamp01(nLines - i);
        r.style.opacity = String(p * (i < 11 ? 1 : 0.9));
        r.style.transform = `translateY(${(1 - p) * 10}px)`;
      });
      gl.set({ x: kf(t, [[8.82, 120], [11.5, 480]]), y: 0, o: 0.95 });
      // 30 / linhas de prompt
      const nIn = prog(t, 9.3, 9.9, E.outCubic);
      const nOut = prog(t, 11.55, 11.85, E.inCubic);
      n30.set({ s: mix(1.25, 1, nIn), b: (1 - nIn) * 16 + nOut * 14, o: nIn * 0.9 * (1 - nOut) + 0.1 * nIn * (1 - nOut) });
      lab.set({ b: (1 - nIn) * 12 + nOut * 12, o: nIn * (1 - nOut), y: (1 - nIn) * 10 });
      // direção criativa
      d1.reveal(t, 12.02, { stagger: 0.03 });
      d1.set({ y: kf(t, [[12.5, 0], [12.8, -30]], E.inOutCubic), s: kf(t, [[12.5, 1], [12.8, 0.92]]) });
      d2.reveal(t, 12.62, { stagger: 0.03 });
      sw.set({ x: 380, y: 690 });
      sw.draw(prog(t, 12.95, 13.3, E.outCubic));
      const pp = sw.point(prog(t, 12.95, 13.3, E.outCubic));
      g2.set({ x: 210 + pp.x, y: 670 + pp.y, o: prog(t, 12.95, 13.0) * (1 - prog(t, 13.3, 13.5)) });
    };
  });
  // "direção criativa" continua até 14.1 (mesma cena estendida abaixo)
  st.scene(13.15, 14.15, (el) => {
    const d1 = T(el, 'direção', { y: 525, size: 92, weight: 500 });
    const d2 = T(el, 'criativa', { y: 632, size: 104, weight: 800 });
    const sw = Stroke(el, 'M10 30 C 120 14, 260 12, 330 20', { w: 340, h: 40, width: 3.2 });
    sw.draw(1);
    return (t) => {
      const out = prog(t, 13.85, 14.12, E.inCubic);
      const o = { y: -60 * out + kf(t, [[13.15, 0], [13.85, -6]]), b: 12 * out, o: 1 - out, s: mix(1, 0.92, out) };
      d1.set(comb(o, { s: 0.92 })); d2.set(o); sw.set(comb(o, { x: 380, y: 690 }));
    };
  });

  // ------------------------------------------------------------ A7 "3 palavras"
  st.scene(13.9, 15.05, (el) => {
    const n = T(el, '3', { y: 590, size: 260, weight: 900 });
    const p = T(el, 'palavras', { y: 735, size: 78, weight: 500 });
    return (t) => {
      const inn = blurIn(t, 13.95, 0.35, { blur: 18, dy: 40, s: 1.1 });
      const out = prog(t, 14.62, 15.0, E.inCubic);
      const o = { s: mix(1, 0.55, out), y: -80 * out, o: 1 - out, b: 6 * out };
      n.set(comb(inn, o)); p.set(comb(inn, o));
    };
  });

  // ------------------------------------------------------------ A8 "Deixa mais profissional."
  st.scene(14.9, 16.5, (el) => {
    const a = T(el, 'Deixa mais', { y: 592, size: 88, weight: 500 });
    const b = T(el, 'profissional.', { y: 688, size: 106, weight: 800 });
    const sw = Stroke(el, 'M10 26 C 120 14, 260 10, 380 18', { w: 390, h: 36, width: 3 });
    const g = Glint(el, { size: 50 });
    return (t) => {
      a.reveal(t, 14.95, { stagger: 0.04 });
      b.reveal(t, 15.45, { stagger: 0.025 });
      sw.set({ x: 300, y: 752 }); sw.draw(prog(t, 15.85, 16.15, E.outCubic));
      const pp = sw.point(prog(t, 15.85, 16.15, E.outCubic));
      g.set({ x: 105 + pp.x, y: 734 + pp.y, o: prog(t, 15.85, 15.9) * (1 - prog(t, 16.15, 16.25)) });
      const out = prog(t, 16.2, 16.48, E.inCubic);
      const o = { y: -150 * out, s: mix(1, 0.78, out), b: 10 * out, o: 1 - out };
      a.set(o); b.set(o); sw.el.style.opacity = String(1 - out);
    };
  });

  // ------------------------------------------------------------ A9 Claude + seletor de fontes + "mesmo gosto?"
  st.scene(16.3, 19.75, (el) => {
    const grp = div(el, '', { position: 'absolute', left: '0', top: '0', width: '720px', height: '1280px', transformStyle: 'preserve-3d' });
    const logo = div(grp, '', { position: 'absolute', left: '150px', top: '318px', width: '76px', height: '76px' });
    logo.innerHTML = starburstSVG('#f2f2f2');
    const name = T(grp, 'Claude', { x: 390, y: 356, size: 88, weight: 800 });
    const pill = Glass(grp, { w: 515, h: 112, radius: 26 });
    pill.set({ x: 360, y: 620 });
    const arrows = div(grp, '', { position: 'absolute', left: '0', top: '0' });
    arrows.innerHTML = `<div style="position:absolute;left:46px;top:604px;width:0;height:0;border-top:16px solid transparent;border-bottom:16px solid transparent;border-left:22px solid #eee"></div>
      <div style="position:absolute;left:652px;top:604px;width:0;height:0;border-top:16px solid transparent;border-bottom:16px solid transparent;border-right:22px solid #eee"></div>`;
    const kinds = [
      { text: 'Profissional', font: 'display', weight: 500, size: 50 },
      { text: 'PROFISSIONAL', font: 'display', weight: 800, size: 34 },
      { text: 'Profissional', font: 'script', size: 62 },
      { text: 'Profissional', font: 'mono', weight: 500, size: 42 },
    ];
    const items = []; for (let i = 0; i < 16; i++) items.push(kinds[i % 4]);
    const pk = Picker(grp, items, { rowH: 74, w: 600 });
    pk.set({ x: 360, y: 620 });
    const q = T(grp, 'mesmo gosto?', { y: 808, size: 54, weight: 500 });
    return (t) => {
      const inn = prog(t, 16.3, 16.75, E.outCubic);
      const out = prog(t, 19.2, 19.65, E.inOutCubic);
      grp.style.transform = `translateY(${(1 - inn) * 160 - 40 * out}px) perspective(1200px) rotateX(${(1 - inn) * 18 + out * 10}deg) rotateY(${-out * 14}deg) scale(${mix(0.9, 1, inn)})`;
      grp.style.filter = inn < 1 ? `blur(${(1 - inn) * 10}px)` : 'none';
      grp.style.opacity = String(inn);
      // roda: gira rápido e desacelera até cair na cursiva (índice 10)
      const pos = kf(t, [[16.4, 14], [16.67, 13], [16.83, 12], [17.0, 10], [17.17, 9], [17.33, 8], [17.55, 8], [17.67, 7], [17.85, 7], [18.0, 6]], E.inOutCubic);
      pk.scroll(pos);
      const fade = 1 - out;
      [logo, name.el, pill.el, arrows, q.el].forEach((e) => { if (out > 0) e.style.opacity = String(fade); });
      q.reveal(t, 17.62, { stagger: 0.03 });
      name.set({ o: fade });
    };
  });

  // ------------------------------------------------------------ A10 "Profissional" cursivo + "que ninguém pediu." + risco
  st.scene(19.45, 21.75, (el) => {
    const grp = div(el, '', { position: 'absolute', inset: '0', transformOrigin: '50% 45%' });
    const s = T(grp, 'Profissional', { y: 540, size: 130, font: 'script', weight: 400 });
    const u = Stroke(grp, 'M8 58 C 140 34, 300 26, 470 24 M 210 70 C 300 50, 380 38, 470 28', { w: 480, h: 80, width: 3.2 });
    const q = T(grp, 'que ninguém pediu.', { y: 752, size: 46, weight: 800 });
    const strike = Stroke(grp, 'M0 60 C 170 22, 380 12, 560 6', { w: 560, h: 70, width: 5, color: '#9a9a9a' });
    const g = Glint(grp, { size: 70 });
    return (t) => {
      const inn = prog(t, 19.45, 19.85, E.outCubic);
      s.set({ s: mix(0.52, 1, inn), y: mix(70, 0, inn), r: -4 });
      u.set({ x: 345, y: 622, r: -4 }); u.draw(prog(t, 19.75, 20.15, E.outCubic));
      const pp = u.point(prog(t, 19.75, 20.15, E.outCubic));
      g.set({ x: 105 + pp.x, y: 582 + pp.y, o: prog(t, 19.75, 19.8) * (1 - prog(t, 20.15, 20.3)) });
      q.reveal(t, 20.42, { stagger: 0.025 });
      q.set({ r: -5, x: 10 });
      strike.set({ x: 360, y: 525, r: -2 }); strike.draw(prog(t, 20.98, 21.25, E.outCubic));
      const out = prog(t, 21.4, 21.72, E.inCubic);
      const wob = kf(t, [[20.9, 0], [21.35, 1]], E.inOutCubic);
      grp.style.transform = `translate(${-40 * wob}px, ${-260 * out - 10 * wob}px) rotate(${-4 * wob}deg) scale(${mix(1, 0.9, out)})`;
      grp.style.filter = out > 0 ? `blur(${out * 12}px)` : 'none';
      grp.style.opacity = String(1 - out);
    };
  });

  // ------------------------------------------------------------ A11 "a legenda pulando" / "palavra por palavra"
  st.scene(21.5, 23.75, (el) => {
    const a = T(el, 'a legenda', { y: 518, size: 96, weight: 800 });
    const b = T(el, 'pulando', { y: 628, size: 74, weight: 500 });
    const p1 = T(el, 'palavra', { y: 478, size: 112, weight: 800 });
    const por = T(el, 'por', { y: 590, size: 46, weight: 500 });
    const p2 = T(el, 'palavra', { y: 700, size: 112, weight: 800 });
    return (t) => {
      a.set(comb(blurIn(t, 21.55, 0.3, { dy: 90, blur: 14 }), pushOut(t, 22.2, 0.25, { dy: -110 })));
      b.set(comb(blurIn(t, 21.75, 0.3, { dy: 60, blur: 14 }), pushOut(t, 22.2, 0.25, { dy: -110 })));
      p1.set(comb(blurIn(t, 22.3, 0.25, { dy: 60, blur: 12 }), { y: kf(t, [[22.3, 0], [22.55, -35], [22.7, 5], [23.2, 0], [23.4, -22]], E.inOutCubic) }, pushOut(t, 23.5, 0.25, { dy: -80 })));
      por.set(comb(blurIn(t, 22.75, 0.2, { dy: 30, blur: 10 }), { y: kf(t, [[23.2, 0], [23.4, -25]], E.inOutCubic) }, pushOut(t, 23.5, 0.25, { dy: -80 })));
      p2.set(comb(blurIn(t, 23.02, 0.25, { dy: 60, blur: 12 }), { y: kf(t, [[23.2, 0], [23.4, -30]], E.inOutCubic) }, pushOut(t, 23.5, 0.25, { dy: -80 })));
    };
  });

  // ------------------------------------------------------------ A12 "efeito sonoro" + pontinho caindo
  st.scene(23.6, 24.95, (el) => {
    const a = T(el, 'efeito', { y: 551, size: 80, weight: 500 });
    const b = T(el, 'sonoro', { y: 645, size: 112, weight: 800 });
    const dot = T(el, ',', { y: 820, size: 30, weight: 800 });
    return (t) => {
      a.reveal(t, 23.7, { stagger: 0.03 });
      b.reveal(t, 23.88, { stagger: 0.03 });
      const out = pushOut(t, 24.45, 0.3, { dy: -120 });
      a.set(out); b.set(out);
      dot.set({ y: kf(t, [[23.6, -10], [24.5, 0], [24.75, -110]], E.inOutCubic), s: kf(t, [[24.5, 1], [24.95, 5]], E.inCubic), o: prog(t, 23.7, 23.9) * (1 - prog(t, 24.75, 24.95)) });
    };
  });

  // ------------------------------------------------------------ A13 vírgula grande + anéis + "até na vírgula." -> íris branca
  st.scene(24.6, 25.95, (el) => {
    const comma = div(el, '', { position: 'absolute', width: '260px', height: '400px' });
    comma.innerHTML = `<svg viewBox="0 0 260 400" width="260" height="400" style="overflow:visible">
      <defs><radialGradient id="cg" cx="40%" cy="30%" r="80%"><stop offset="0" stop-color="#fff"/><stop offset=".6" stop-color="#ededed"/><stop offset="1" stop-color="#bdbdbd"/></radialGradient></defs>
      <path d="M130 30 a 100 100 0 1 1 -2 200 c 6 60 -40 120 -100 150 l -12 -22 c 40 -30 64 -70 62 -118 a 100 100 0 0 1 52 -210 z" fill="url(#cg)"/></svg>`;
    comma.style.filter = 'drop-shadow(0 0 30px rgba(255,255,255,.35))';
    const rings = div(el, '', { position: 'absolute', width: '520px', height: '520px' });
    let ticks = '';
    for (let i = 0; i < 120; i++) { const a = (i / 120) * 360; ticks += `<line x1="260" y1="${i % 5 ? 30 : 22}" x2="260" y2="40" stroke="rgba(255,255,255,${i % 5 ? 0.35 : 0.6})" stroke-width="1.5" transform="rotate(${a} 260 260)"/>`; }
    rings.innerHTML = `<svg viewBox="0 0 520 520" width="520" height="520"><circle cx="260" cy="260" r="250" fill="none" stroke="rgba(255,255,255,.18)" stroke-width="2"/><circle cx="260" cy="260" r="200" fill="none" stroke="rgba(255,255,255,.12)" stroke-width="1.5"/>${ticks}</svg>`;
    const txt = T(el, 'até na vírgula.', { y: 880, size: 44, weight: 600 });
    const iris = div(el, '', { position: 'absolute', width: '200px', height: '200px', borderRadius: '50%', background: 'radial-gradient(circle,#fafafa 0%,#f1f1f1 60%,#e3e3e3 100%)', boxShadow: '0 0 0 6px rgba(120,120,120,.5), 0 0 40px rgba(0,0,0,.6)' });
    return (t) => {
      const inn = prog(t, 24.6, 24.95, E.outBack);
      comma.style.transform = `translate(-50%,-50%) translate(${300}px, ${kf(t, [[24.6, 760], [24.95, 590]], E.outCubic)}px) scale(${mix(0.12, 1, inn) * mix(1, 1.15, prog(t, 25.5, 25.8))}) rotate(${kf(t, [[24.6, -30], [25.0, 0]])}deg)`;
      comma.style.left = '0'; comma.style.top = '0';
      comma.style.opacity = String(prog(t, 24.6, 24.7));
      const rp = prog(t, 24.85, 25.45, E.outCubic);
      rings.style.transform = `translate(-50%,-50%) translate(345px, 551px) scale(${mix(0.7, 1.45, rp)}) rotate(${rp * 25}deg)`;
      rings.style.left = '0'; rings.style.top = '0';
      rings.style.opacity = String(Math.min(1, Math.sin(Math.PI * rp) * 1.6));
      txt.reveal(t, 24.95, { stagger: 0.025 });
      txt.set({ o: 1 - prog(t, 25.55, 25.8), b: 8 * prog(t, 25.55, 25.8) });
      const ir = prog(t, 25.5, 25.86, E.inCubic);
      place(iris, { x: 330, y: 520, s: mix(0.6, 15, ir), o: prog(t, 25.5, 25.55) });
    };
  });
}
