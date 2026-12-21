// Seção C (46.6–70.1 s): o caminho do dinheiro (pilha de moedas), Sobrou, caixa de som, onda sonora,
// mudança importante, pausa, resultado com reticências, 01:00 de silêncio, Mac triste, tecla "Skill".
import { T, div, place, pushOut, blurIn, comb, Glint, Cursor, Waveform, Playhead, prog, kf, ease, mix, clamp01, seeded } from '../../../engine/components.js';
import { View3D, Coin, Speaker, RetroMac, Keycap, THREE } from '../../../engine/objects3d.js';

const E = ease;
const INK = '#111';

function tickRing(size, n = 120, { major = 5, color = '255,255,255', inner = 0.86 } = {}) {
  let s = `<svg viewBox="0 0 ${size} ${size}" width="${size}" height="${size}">`;
  const c = size / 2;
  for (let i = 0; i < n; i++) {
    const a = (i / n) * Math.PI * 2;
    const big = i % major === 0;
    const r1 = c * (big ? inner - 0.04 : inner), r2 = c * 0.97;
    s += `<line x1="${c + Math.cos(a) * r1}" y1="${c + Math.sin(a) * r1}" x2="${c + Math.cos(a) * r2}" y2="${c + Math.sin(a) * r2}" stroke="rgba(${color},${big ? 0.95 : 0.55})" stroke-width="${big ? 3 : 1.6}" stroke-linecap="round"/>`;
  }
  return s + '</svg>';
}

export default function sectionC(st) {
  // ------------------------------------------------------------ C1+C2 pilha de moedas: o caminho do dinheiro / entrou / pra onde foi
  st.scene(46.9, 51.6, (el) => {
    const shadow = div(el, '', { position: 'absolute', width: '560px', height: '110px', borderRadius: '50%', background: 'radial-gradient(ellipse, rgba(0,0,0,.22), rgba(0,0,0,0) 70%)' });
    const v = new View3D(el, { w: 720, h: 1280, fov: 30, z: 12, exposure: 1.05 });
    v.set({ x: 360, y: 640 });
    v.camera.position.set(0, 4.2, 11.3); v.camera.lookAt(0, 0.3, 0);
    const rnd = seeded(11);
    const N = 14, TH = 0.17, SC = 0.72;
    const stack = [];
    for (let i = 0; i < N; i++) {
      const c = Coin({ r: 1, th: TH }); c.scale.setScalar(SC); v.scene.add(c);
      stack.push({ c, land: i === 0 ? 46.9 : 47.15 + i * 0.15 + (i > 6 ? (i - 6) * 0.03 : 0), from: { x: (rnd() - 0.5) * 6, y: 5 + rnd() * 2, r: rnd() * 6 },
        out: { side: i % 2 ? 1 : -1, t: 50.05 + (N - 1 - i) * 0.07, vy: 1.5 + rnd() * 2 } });
    }
    // moedas voando no ar (decoração)
    const fly = [];
    for (let i = 0; i < 4; i++) { const c = Coin({ r: 1, th: TH }); c.scale.setScalar(SC); v.scene.add(c); fly.push(c); }
    const a = T(el, 'O caminho', { x: 345, y: 392, size: 100, weight: 800, color: INK });
    const b = T(el, 'do dinheiro', { x: 345, y: 384, size: 74, weight: 500, color: INK });
    const en = T(el, 'Entrou', { x: 340, y: 242, size: 58, weight: 500, color: INK });
    const rv = T(el, 'R$ 100 mil', { x: 340, y: 334, size: 106, weight: 800, color: INK });
    const pq = T(el, 'Pra onde foi?', { x: 345, y: 270, size: 88, weight: 800, color: INK });
    const cu = T(el, '← Custos', { x: 175, y: 360, size: 50, weight: 500, color: INK });
    const tx = T(el, 'Taxas →', { x: 509, y: 360, size: 50, weight: 500, color: INK });
    return (t) => {
      stack.forEach(({ c, land, from, out }, i) => {
        const p = prog(t, land - 0.45, land, E.inCubic);
        const restY = -0.85 + i * TH * SC * 1.12;
        let x = mix(from.x, 0, p), y = mix(from.y, restY, p), rx = -Math.PI / 2 + (1 - p) * from.r, rz = (1 - p) * from.r * 0.5;
        if (i === 0) { x = 0; y = restY; rx = -Math.PI / 2; rz = 0; }
        // explosão: moedas saem para os lados (custos / taxas)
        const q = prog(t, out.t, out.t + 0.9, E.inCubic);
        if (q > 0 && i > 0) { x += out.side * q * 7; y += q * out.vy; rx += q * 4 * out.side; rz += q * 3; }
        c.position.set(x + (i === 1 ? 0.05 : 0), y, 0);
        c.rotation.set(rx, 0, rz);
        c.visible = t > land - 0.45 || i === 0;
      });
      fly.forEach((c, i) => {
        const p = prog(t, 47.0 + i * 0.6, 48.6 + i * 0.6);
        c.visible = p > 0 && p < 1;
        c.position.set((i % 2 ? 1 : -1) * mix(4.5, 1.2, p), mix(2.8, -0.4, p) + Math.sin(p * 3) * 0.3, mix(0, 1.5, p));
        c.rotation.set(p * 6 + i, p * 4, 0.6);
      });
      v.render();
      place(shadow, { x: 350, y: 905, o: 1, s: 1 });
      // textos
      a.set(comb(blurIn(t, 47.3, 0.4, { blur: 16, dy: 40 }), { y: kf(t, [[47.9, 0], [48.2, -92]], E.inOutCubic) }, pushOut(t, 49.0, 0.25, { dy: -40 })));
      b.reveal(t, 48.05, { stagger: 0.03 });
      b.set(pushOut(t, 49.0, 0.25, { dy: -40 }));
      en.set(comb(blurIn(t, 48.95, 0.3, { blur: 14, dy: 30 }), pushOut(t, 49.85, 0.25, { dy: -40 })));
      rv.reveal(t, 49.05, { stagger: 0.03 });
      rv.set(pushOut(t, 49.85, 0.25, { dy: -40 }));
      pq.reveal(t, 49.95, { stagger: 0.025 });
      cu.set(comb(blurIn(t, 50.1, 0.3, { blur: 10, dy: 0 }), { x: -20 * (1 - prog(t, 50.25, 50.6, E.outCubic)) }));
      tx.set(comb(blurIn(t, 50.2, 0.3, { blur: 10, dy: 0 }), { x: 20 * (1 - prog(t, 50.45, 50.8, E.outCubic)) }));
      const fo = pushOut(t, 50.85, 0.3, { dy: -30, blur: 14 });
      pq.set(fo); cu.set(comb(fo, { o: prog(t, 50.1, 50.35) })); tx.set(comb(fo, { o: prog(t, 50.2, 50.45) }));
    };
  });

  // ------------------------------------------------------------ C3 "Sobrou" + moeda que sobra
  st.scene(51.3, 53.05, (el) => {
    const shadow = div(el, '', { position: 'absolute', width: '300px', height: '70px', borderRadius: '50%', background: 'radial-gradient(ellipse, rgba(0,0,0,.35), rgba(0,0,0,0) 70%)' });
    const v = new View3D(el, { w: 720, h: 1280, fov: 30, z: 12, exposure: 1.05 });
    v.set({ x: 360, y: 640 });
    const coin = Coin({ r: 1, th: 0.17 }); v.scene.add(coin);
    const s = T(el, 'Sobrou', { x: 350, y: 384, size: 132, weight: 800, color: INK });
    return (t) => {
      const land = prog(t, 51.3, 51.95, E.outCubic);
      const grow = prog(t, 52.5, 53.05, E.inCubic);
      coin.scale.setScalar(mix(0.42, 0.36, land) * mix(1, 1.9, grow));
      coin.position.set(mix(-0.6, -0.08, land), mix(-0.9, -0.08, land) + 0.04 * Math.sin(t * 4), 0);
      coin.rotation.set(mix(-1.0, 0, land), mix(Math.PI * 3, 0, land), mix(0.6, 0, land));
      v.render();
      place(shadow, { x: 344, y: 820, o: land * (1 - grow), s: 0.8 });
      s.set(comb(blurIn(t, 51.6, 0.35, { blur: 16, dy: 30 }), pushOut(t, 52.5, 0.3, { dy: -40 })));
    };
  });

  // ------------------------------------------------------------ C4 caixa de som + "Efeitos sonoros"
  st.scene(52.75, 55.1, (el) => {
    const ring = div(el, '', { position: 'absolute', width: '600px', height: '600px' });
    ring.innerHTML = tickRing(600, 140, { inner: 0.9 });
    const v = new View3D(el, { w: 720, h: 1280, fov: 30, z: 12, exposure: 1.0 });
    v.set({ x: 360, y: 640 });
    const sp = Speaker(); v.scene.add(sp);
    const a = T(el, 'Efeitos', { x: 345, y: 830, size: 62, weight: 500 });
    const b = T(el, 'sonoros', { x: 345, y: 910, size: 96, weight: 800 });
    return (t) => {
      const s = kf(t, [[52.75, 0.4], [53.4, 0.72], [54.4, 1.2], [54.7, 1.35], [55.1, 4.5]], E.inOutCubic);
      sp.scale.setScalar(s);
      sp.position.set(-0.1, kf(t, [[52.75, -0.4], [53.4, 0.82], [54.4, 0.85], [55.1, 0.4]], E.inOutCubic), 0);
      sp.rotation.set(kf(t, [[52.75, 0.5], [53.4, 0.05], [54.4, -0.05]]), kf(t, [[52.75, -0.4], [53.4, 0.05], [54.4, 0.0]]), 0);
      v.render();
      v.canvas.style.opacity = String(prog(t, 52.75, 53.0));
      const ry = 640 - sp.position.y * 199;
      ring.style.left = '0'; ring.style.top = '0';
      ring.style.transform = `translate(-50%,-50%) translate(${360 - 0.1 * 199}px, ${ry}px) scale(${s * 1.1}) rotate(${t * 6}deg)`;
      ring.style.opacity = String(prog(t, 52.9, 53.3) * (1 - prog(t, 54.8, 55.05)));
      const mv = { y: kf(t, [[53.9, 0], [54.4, 40]], E.inOutCubic) };
      a.set(comb(blurIn(t, 53.12, 0.3, { blur: 12, dy: 20 }), mv, { b: 12 * prog(t, 54.2, 54.5), o: 1 - prog(t, 54.4, 54.7) }));
      b.reveal(t, 53.55, { stagger: 0.035 });
      b.set(comb(mv, { b: 12 * prog(t, 54.2, 54.5), o: 1 - prog(t, 54.4, 54.7) }));
      v.canvas.style.filter = t > 54.75 ? `blur(${prog(t, 54.75, 55.1) * 10}px)` : 'none';
    };
  });

  // ------------------------------------------------------------ C5 onda sonora escura + "Chamar atenção" -> íris branca
  st.scene(54.95, 57.1, (el) => {
    const glow = div(el, '', { position: 'absolute', width: '360px', height: '360px', borderRadius: '50%', background: 'radial-gradient(circle, rgba(255,255,255,.22), rgba(255,255,255,0) 65%)' });
    const wf = Waveform(el, { w: 720, h: 300, seed: 5 });
    const ph = Playhead(el, { h: 280 });
    const a = T(el, 'Chamar', { x: 345, y: 760, size: 64, weight: 500 });
    const b = T(el, 'atenção', { x: 345, y: 856, size: 96, weight: 800 });
    const iris = div(el, '', { position: 'absolute', width: '200px', height: '200px', borderRadius: '50%', background: 'radial-gradient(circle,#fafafa 0%,#f1f1f1 60%,#e6e6e6 100%)', boxShadow: '0 0 0 6px rgba(120,120,120,.55)' });
    return (t) => {
      const px = kf(t, [[54.95, 40], [55.6, 90], [56.6, 370], [57.1, 372]], E.inOutCubic);
      wf.set({ x: 360, y: kf(t, [[54.95, 560], [55.6, 540], [56.6, 520], [57.1, 520]]), b: (1 - prog(t, 54.95, 55.25)) * 8 });
      wf.draw({ scroll: t * 22, amp: 0.3, peak: 1.5, focusX: px, peakW: 26 });
      ph.set({ x: px, y: kf(t, [[55.6, 536], [56.6, 520]]), o: prog(t, 55.1, 55.3) });
      place(glow, { x: px, y: 530, o: 0.9 });
      a.set(comb(blurIn(t, 55.45, 0.3, { blur: 12, dy: 20 }), pushOut(t, 56.45, 0.3, { dy: 0, blur: 12 })));
      b.reveal(t, 56.0, { stagger: 0.03 });
      b.set(pushOut(t, 56.45, 0.3, { dy: 0, blur: 12 }));
      const ir = prog(t, 56.75, 57.08, E.inCubic);
      place(iris, { x: 372, y: 520, s: mix(0.2, 15, ir), o: prog(t, 56.75, 56.8) });
    };
  });

  // ------------------------------------------------------------ C6 claro: "Mudança importante" + onda escura -> vira pausa
  st.scene(57.05, 58.45, (el) => {
    const wf = Waveform(el, { w: 720, h: 320, seed: 9, color: '#161616' });
    const ph = Playhead(el, { h: 300, color: '#111' });
    const a = T(el, 'Mudança', { x: 340, y: 344, size: 108, weight: 800, color: INK });
    const b = T(el, 'importante', { x: 340, y: 430, size: 72, weight: 500, color: INK });
    return (t) => {
      const col = prog(t, 58.05, 58.35, E.inCubic);
      wf.set({ x: 360, y: 714, s: mix(1, 0.4, col), o: 1 - col, b: col * 6 });
      wf.draw({ scroll: t * 22, amp: 0.26, peak: 1.6, focusX: 334, peakW: 24, col: '#161616' });
      ph.set({ x: 334, y: 714, o: 1 - col, sy: mix(1, 0.6, col) });
      a.reveal(t, 57.05, { stagger: 0.03 });
      b.reveal(t, 57.15, { stagger: 0.025 });
      const out = pushOut(t, 58.05, 0.3, { dy: -40, blur: 14 });
      a.set(out); b.set(out);
    };
  });

  // ------------------------------------------------------------ C7 pausa: dois traços -> viram colchetes
  st.scene(58.2, 59.8, (el) => {
    const l = div(el, '', { position: 'absolute', width: '52px', height: '170px', borderRadius: '10px', background: INK });
    const r = div(el, '', { position: 'absolute', width: '52px', height: '170px', borderRadius: '10px', background: INK });
    const p = T(el, 'Pausa', { x: 340, y: 704, size: 84, weight: 800, color: INK });
    return (t) => {
      const inn = prog(t, 58.2, 58.45, E.outCubic);
      const sp = prog(t, 58.95, 59.3, E.inOutCubic);
      const w = mix(52, 4, sp), gap = mix(36, 286, sp), h = mix(170, 290, sp);
      for (const [e, side] of [[l, -1], [r, 1]]) {
        e.style.width = w + 'px'; e.style.height = h + 'px';
        place(e, { x: 340 + side * gap, y: mix(547, 585, sp), s: mix(0.4, 1, inn), o: inn * (1 - prog(t, 59.45, 59.8)) * mix(1, 0.4, sp) });
      }
      p.set(comb(blurIn(t, 58.3, 0.3, { blur: 12, dy: 30 }), { o: 1 - prog(t, 58.95, 59.2), b: 10 * prog(t, 58.95, 59.2) }));
    };
  });

  // ------------------------------------------------------------ C8 "Resultado R$ • • • •" (reticências pulando)
  st.scene(59.1, 62.0, (el) => {
    const grp = div(el, '', { position: 'absolute', inset: '0' });
    const res = T(grp, 'Resultado', { x: 330, y: 500, size: 78, weight: 500, color: INK });
    const rs = T(grp, 'R$', { x: 168, y: 650, size: 116, weight: 900, color: INK });
    const dots = [0, 1, 2, 3].map((i) => div(grp, '', { position: 'absolute', width: '42px', height: '42px', borderRadius: '50%', background: INK }));
    return (t) => {
      const inn = blurIn(t, 59.15, 0.35, { blur: 12, dy: 30 });
      const dr = kf(t, [[59.2, -4], [61.9, -1]]);
      const dy = kf(t, [[59.6, 0], [61.0, -50], [61.6, -60]], E.inOutCubic);
      const dx = kf(t, [[59.6, 0], [61.0, -26]], E.inOutCubic);
      grp.style.transform = `translate(${dx}px, ${dy}px) rotate(${dr}deg)`;
      res.reveal(t, 59.15, { stagger: 0.03 });
      rs.set(comb(inn, {}));
      dots.forEach((d, i) => {
        const ph = (t * 2.2 - i * 0.18) % 1;
        const bounce = Math.max(0, Math.sin(ph * Math.PI * 2)) * 18;
        const sz = 0.72 + 0.28 * Math.max(0, Math.sin(ph * Math.PI * 2 + 1));
        place(d, { x: 300 + i * 74, y: 660 - bounce, s: sz, o: prog(t, 59.15 + i * 0.06, 59.3 + i * 0.06) });
      });
      const out = prog(t, 61.6, 61.95, E.inCubic);
      grp.style.filter = out > 0 ? `blur(${out * 10}px)` : 'none';
      grp.style.opacity = String(1 - out);
    };
  });

  // ------------------------------------------------------------ C9 "Resultado" + moedinha -> fundo escurece, moeda cresce
  st.scene(61.75, 63.15, (el) => {
    const shadow = div(el, '', { position: 'absolute', width: '240px', height: '50px', borderRadius: '50%', background: 'radial-gradient(ellipse, rgba(0,0,0,.3), rgba(0,0,0,0) 70%)' });
    const v = new View3D(el, { w: 720, h: 1280, fov: 30, z: 12, exposure: 1.05 });
    v.set({ x: 360, y: 640 });
    const coin = Coin({ r: 1, th: 0.17 }); v.scene.add(coin);
    const res = T(el, 'Resultado', { x: 345, y: 406, size: 80, weight: 500, color: INK });
    const g = Glint(el, { size: 80 });
    return (t) => {
      const inn = prog(t, 61.75, 62.1, E.outBack);
      const grow = prog(t, 62.45, 63.1, E.inOutCubic);
      coin.scale.setScalar(mix(0.05, 0.46, inn) * mix(1, 2.3, grow));
      coin.position.set(-0.1, kf(t, [[61.75, -0.2], [62.45, -0.2], [63.1, 0.6]], E.inOutCubic) + 0.03 * Math.sin(t * 5), 0);
      coin.rotation.set(0, kf(t, [[61.75, -1.2], [62.2, 0], [63.1, 0.3]], E.outCubic), 0);
      v.render();
      v.canvas.style.opacity = String(1 - prog(t, 62.9, 63.15));
      place(shadow, { x: 344, y: 760, o: inn * (1 - grow) });
      res.set(comb(blurIn(t, 61.8, 0.3, { blur: 10, dy: 10 }), { o: 1 - prog(t, 62.3, 62.6), b: 12 * prog(t, 62.3, 62.6) }));
      g.set({ x: 400, y: 500, o: Math.sin(Math.PI * prog(t, 62.75, 63.05)) });
    };
  });

  // ------------------------------------------------------------ C10 relógio "01:00 de silêncio." -> cortina diagonal clara
  st.scene(62.85, 64.62, (el) => {
    const dial = div(el, '', { position: 'absolute', width: '480px', height: '480px' });
    dial.innerHTML = tickRing(480, 60, { inner: 0.86 });
    const tm = T(el, '01:00', { x: 340, y: 530, size: 116, weight: 600 });
    const de = T(el, 'de silêncio.', { x: 340, y: 830, size: 82, weight: 800 });
    const g = Glint(el, { size: 120 });
    const wipe = div(el, '', { position: 'absolute', left: '0', top: '-200px', width: '1400px', height: '1700px', background: 'linear-gradient(90deg,#f3f3f3,#f6f6f6 94%,#cfcfcf)', boxShadow: '8px 0 24px rgba(255,255,255,.5)', transformOrigin: '0 50%' });
    return (t) => {
      const inn = prog(t, 62.85, 63.25, E.outCubic);
      place(dial, { x: 340, y: 530, s: mix(1.2, 1, inn), o: inn, r: mix(-30, 0, inn) });
      tm.set({ o: inn, b: (1 - inn) * 10 });
      tm.el.style.color = `rgb(${mix(150, 244, prog(t, 63.4, 63.7))},${mix(150, 244, prog(t, 63.4, 63.7))},${mix(150, 244, prog(t, 63.4, 63.7))})`;
      // brilho: cometa pela esquerda, depois estrela no topo
      const ga = kf(t, [[62.95, Math.PI * 0.92], [63.45, Math.PI * 1.0], [63.9, Math.PI * 1.5]], E.inOutCubic);
      g.set({ x: 340 + Math.cos(ga) * 220, y: 530 + Math.sin(ga) * 220, o: prog(t, 62.95, 63.05), s: kf(t, [[63.3, 1], [63.6, 1.4]]), r: kf(t, [[62.95, -20], [63.5, 0]]) });
      de.reveal(t, 63.6, { stagger: 0.03 });
      // cortina diagonal da direita para a esquerda
      const w = prog(t, 64.3, 64.62, E.inOutCubic);
      wipe.style.transform = `translateX(${mix(-1500, -200, w)}px) rotate(14deg)`;
      wipe.style.display = w > 0 ? '' : 'none';
    };
  });

  // ------------------------------------------------------------ C11 Mac: "pra tirar essa cara" / "edição feita por I.A"
  st.scene(64.5, 68.15, (el) => {
    const shadow = div(el, '', { position: 'absolute', width: '360px', height: '70px', borderRadius: '50%', background: 'radial-gradient(ellipse, rgba(0,0,0,.22), rgba(0,0,0,0) 70%)' });
    const v = new View3D(el, { w: 720, h: 1280, fov: 30, z: 12, exposure: 1.1 });
    v.set({ x: 360, y: 640 });
    const mac = RetroMac(); v.scene.add(mac);
    const parts = document.createElement('canvas'); parts.width = 720; parts.height = 1280;
    Object.assign(parts.style, { position: 'absolute', left: '0', top: '0', width: '720px', height: '1280px' });
    el.appendChild(parts);
    const pc = parts.getContext('2d');
    const rnd = seeded(3);
    const P = Array.from({ length: 220 }, () => ({ x: 200 + rnd() * 240, y: 260 + rnd() * 330, vx: -120 - rnd() * 260, vy: -60 + rnd() * 120, s: 3 + rnd() * 9, d: rnd() * 0.25, g: 160 + rnd() * 90 }));
    const a = T(el, 'pra tirar', { x: 345, y: 760, size: 64, weight: 500, color: INK });
    const b = T(el, 'essa cara', { x: 345, y: 838, size: 92, weight: 800, color: INK });
    const ed = T(el, 'edição', { x: 345, y: 750, size: 110, weight: 800, color: INK });
    const fe = T(el, 'feita por I.A', { x: 345, y: 856, size: 70, weight: 500, color: INK });
    const cur = Cursor(el, { size: 50 });
    return (t) => {
      const inn = prog(t, 64.5, 64.85, E.outCubic);
      const dis = prog(t, 66.95, 67.35, E.inCubic);
      mac.scale.setScalar(mix(0.5, 0.62, inn));
      mac.position.set(-0.25, mix(1.45, 1.38, inn), 0);
      mac.rotation.set(0.1, kf(t, [[64.5, -0.15], [65.5, -0.3], [66.8, -0.45]], E.inOutCubic), 0);
      const f = t < 64.95 ? 'smile' : t < 65.15 ? 'neutral' : t < 65.35 ? 'smile' : t < 65.85 ? 'wink' : t < 66.15 ? 'happy' : t < 66.55 ? 'wink' : 'sad';
      mac.userData.face(f, kf(t, [[64.5, 0.4], [65.2, -0.3], [66.6, 0]]));
      mac.visible = dis < 0.6;
      v.render();
      v.canvas.style.opacity = String(1 - prog(t, 66.95, 67.25));
      // desintegração do Mac em partículas
      pc.clearRect(0, 0, 720, 1280);
      if (dis > 0) {
        for (const q of P) {
          const k = clamp01((dis - q.d) / (1 - q.d));
          if (k <= 0) continue;
          pc.fillStyle = `rgba(${q.g},${q.g},${q.g},${1 - k})`;
          pc.fillRect(q.x + q.vx * k, q.y + q.vy * k - 40 * k * k, q.s * (1 - k * 0.5), q.s * (1 - k * 0.5));
        }
      }
      place(shadow, { x: 320, y: 640, o: inn * (1 - dis) });
      a.reveal(t, 64.85, { stagger: 0.03 });
      b.reveal(t, 65.35, { stagger: 0.03 });
      const o1 = pushOut(t, 65.85, 0.25, { dy: -40, blur: 12 });
      a.set(comb(o1, { y: kf(t, [[65.3, 0], [65.5, -10]]) })); b.set(o1);
      ed.reveal(t, 65.95, { stagger: 0.035 });
      ed.set({ y: kf(t, [[67.1, 0], [67.45, -24]], E.inOutCubic), o: 1 - prog(t, 67.85, 68.1), b: 12 * prog(t, 67.85, 68.1) });
      fe.reveal(t, 66.4, { stagger: 0.025 });
      // cursor seleciona e apaga "feita por I.A"
      fe.chars.forEach((c, i) => { const k = prog(t, 66.95 + i * 0.025, 67.05 + i * 0.025); if (k > 0) { c.style.opacity = String(1 - k); c.style.filter = `blur(${k * 6}px)`; } });
      cur.set({ x: kf(t, [[66.55, 60], [66.85, 100], [67.05, 300], [67.5, 640]], E.inOutCubic), y: kf(t, [[66.55, 980], [66.85, 920], [67.05, 880], [67.5, 890]], E.inOutCubic),
        o: prog(t, 66.55, 66.7) * (1 - prog(t, 67.9, 68.1)), click: prog(t, 66.9, 67.05) });
    };
  });

  // ------------------------------------------------------------ C12 tecla "Skill" cai + "pro Claude" -> zoom na tecla
  st.scene(67.85, 70.38, (el) => {
    const shadow = div(el, '', { position: 'absolute', width: '520px', height: '110px', borderRadius: '50%', background: 'radial-gradient(ellipse, rgba(0,0,0,.3), rgba(0,0,0,0) 70%)' });
    const v = new View3D(el, { w: 720, h: 1280, fov: 30, z: 12, exposure: 1.0 });
    v.set({ x: 360, y: 640 });
    const key = Keycap(); v.scene.add(key);
    key.userData.refreshLabel();
    const pc = T(el, 'pro Claude', { x: 345, y: 810, size: 76, weight: 800, color: INK });
    return (t) => {
      const inn = prog(t, 67.95, 68.75, E.outCubic);
      const zoom = prog(t, 69.95, 70.38, E.inCubic);
      key.scale.setScalar(mix(0.68, 0.88, inn) * mix(1, 5, zoom));
      key.position.set(mix(-1.1, -0.1, inn), mix(-2.3, 0.75, inn) + kf(t, [[68.75, 0], [69.0, 0.08], [69.3, 0]], E.inOutCubic) - zoom * 0.2, 0);
      key.rotation.set(mix(0.2, 0.62, inn), mix(0.6, -0.18, inn), mix(0.35, 0.05, inn));
      v.render();
      v.canvas.style.filter = inn < 0.85 ? `blur(${(1 - inn / 0.85) * 14}px)` : 'none';
      place(shadow, { x: 350, y: 700, o: inn * (1 - zoom), s: 1 });
      pc.reveal(t, 68.85, { stagger: 0.03 });
      pc.set({ o: 1 - prog(t, 69.55, 69.85), b: 10 * prog(t, 69.55, 69.85) });
      pc.el.style.color = `rgb(${mix(17, 120, prog(t, 69.4, 69.6))},${mix(17, 120, prog(t, 69.4, 69.6))},${mix(17, 120, prog(t, 69.4, 69.6))})`;
    };
  });
}
