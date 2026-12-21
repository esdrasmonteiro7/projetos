// Biblioteca de componentes do Mono Motion. Cada componente cria DOM uma vez e expõe
// métodos que recebem valores já calculados para o tempo t (tudo determinístico).
import { prog, kf, ease, clamp01, seeded, mix } from './time.js';
import { div } from './stage.js';

export { div };
const FONTS = { display: "'Display', sans-serif", script: "'Script', cursive", mono: "'Mono', monospace" };

// Aplica transformações a um elemento posicionado pelo centro.
export function place(el, { x = 0, y = 0, s = 1, sx = 1, sy = 1, r = 0, rx = 0, ry = 0, o = 1, b = 0, z = 0 } = {}) {
  el.style.transform =
    `translate(-50%,-50%) translate3d(${x}px,${y}px,${z}px) rotateX(${rx}deg) rotateY(${ry}deg) rotate(${r}deg) scale(${s * sx},${s * sy})`;
  el.style.opacity = String(clamp01(o));
  el.style.filter = b > 0.05 ? `blur(${b}px)` : 'none';
  el.style.visibility = o <= 0.001 ? 'hidden' : 'visible';
}

// ---------------------------------------------------------------- Texto
// T(parent, 'texto', { x, y, size, weight, font, track, color, lh })
// Retorna { el, chars, words, set(props), reveal(t, t0, opts), hide(t, t0, opts) }
export function T(parent, str, o = {}) {
  const { x = 360, y = 640, size = 60, weight = 800, font = 'display', track = null, color = null, lh = 1, italic = false } = o;
  const el = div(parent, 'txt');
  Object.assign(el.style, {
    position: 'absolute', left: x + 'px', top: y + 'px', fontSize: size + 'px', fontWeight: String(weight),
    fontFamily: FONTS[font], whiteSpace: 'pre', lineHeight: String(lh), transformOrigin: '50% 50%',
    letterSpacing: track !== null ? track + 'em' : font === 'display' ? (weight >= 700 ? '-0.055em' : '-0.04em') : '0',
    fontStyle: italic ? 'italic' : 'normal',
  });
  if (color) el.style.color = color;
  const chars = [], words = [];
  str.split(' ').forEach((wd, wi) => {
    if (wi > 0) { const sp = document.createElement('span'); sp.textContent = ' '; sp.style.whiteSpace = 'pre'; el.appendChild(sp); }
    const w = document.createElement('span');
    w.style.display = 'inline-block';
    for (const ch of wd) {
      const c = document.createElement('span');
      c.textContent = ch; c.style.display = 'inline-block'; c.style.transformOrigin = '50% 80%';
      w.appendChild(c); chars.push(c);
    }
    el.appendChild(w); words.push(w);
  });
  const node = { el, chars, words, size, base: { x: 0, y: 0 } };
  node.set = (p = {}) => place(el, p);
  // Revelação: letras sobem de baixo, saindo do desfoque e crescendo (assinatura do estilo).
  node.reveal = (t, t0, opt = {}) => revealChars(chars, size, t, t0, opt);
  node.wordsReveal = (t, t0, opt = {}) => revealChars(words, size, t, t0, { stagger: 0.08, ...opt });
  node.set({});
  return node;
}

export function revealChars(list, size, t, t0, opt = {}) {
  const { stagger = 0.032, dur = 0.38, rise = 0.55, blur = 9, s0 = 0.55, fn = ease.outCubic, rot = 0, out = null } = opt;
  list.forEach((c, i) => {
    const p = prog(t, t0 + i * stagger, t0 + i * stagger + dur, fn);
    let q = 0;
    if (out) q = prog(t, out.t0 + i * (out.stagger ?? 0), out.t0 + i * (out.stagger ?? 0) + (out.dur ?? 0.3), ease.inCubic);
    const dy = (1 - p) * rise * size - q * (out?.rise ?? 0) * size;
    const s = mix(s0, 1, p);
    c.style.transform = `translateY(${dy}px) rotate(${(1 - p) * rot}deg) scale(${s})`;
    const b = (1 - p) * blur + q * (out?.blur ?? 8);
    c.style.filter = b > 0.05 ? `blur(${b}px)` : 'none';
    c.style.opacity = String(p * (1 - q));
  });
}

// Transição clássica: o bloco antigo sobe, desfoca e some.
export function pushOut(t, t0, dur = 0.35, { dy = -70, blur = 14, s = 0.96 } = {}) {
  const p = prog(t, t0, t0 + dur, ease.inOutCubic);
  return { y: dy * p, b: blur * p, o: 1 - p, s: mix(1, s, p) };
}
// Entrada de bloco inteiro: vem do desfoque, levemente maior.
export function blurIn(t, t0, dur = 0.4, { dy = 30, blur = 16, s = 1.08 } = {}) {
  const p = prog(t, t0, t0 + dur, ease.outCubic);
  return { y: dy * (1 - p), b: blur * (1 - p), o: p, s: mix(s, 1, p) };
}
// Combina dois estados de transformação (soma deslocamentos, multiplica escalas/opacidade).
export function comb(...ps) {
  const r = { x: 0, y: 0, s: 1, o: 1, b: 0, r: 0, rx: 0, ry: 0 };
  for (const p of ps) {
    if (!p) continue;
    r.x += p.x || 0; r.y += p.y || 0; r.r += p.r || 0; r.rx += p.rx || 0; r.ry += p.ry || 0;
    r.s *= p.s ?? 1; r.o *= p.o ?? 1; r.b += p.b || 0;
    if (p.sx) r.sx = (r.sx || 1) * p.sx; if (p.sy) r.sy = (r.sy || 1) * p.sy;
  }
  return r;
}

// ---------------------------------------------------------------- Caixa de destaque (seleção)
// A palavra ganha um bloco sólido que cresce da esquerda para a direita; o texto inverte de cor.
export function HighlightWord(parent, str, o = {}) {
  const { x = 360, y = 640, size = 80, weight = 800, ink = '#111', box = '#111', inv = '#fff', padX = 0.12, padY = 0.06 } = o;
  const wrap = div(parent, '', { position: 'absolute', left: x + 'px', top: y + 'px', transformOrigin: '50% 50%' });
  const base = T(wrap, str, { x: 0, y: 0, size, weight, color: ink });
  base.el.style.position = 'relative'; base.el.style.left = '0'; base.el.style.top = '0'; base.el.style.transform = 'none';
  const top = div(wrap, '', { position: 'absolute', inset: `${-padY * size}px ${-padX * size}px`, background: box, clipPath: 'inset(0 100% 0 0)' });
  const topText = T(top, str, { x: 0, y: 0, size, weight, color: inv });
  Object.assign(topText.el.style, { position: 'absolute', left: padX * size + 'px', top: padY * size + 'px', transform: 'none' });
  const caret = div(wrap, '', { position: 'absolute', top: `${-0.12 * size}px`, width: '3px', height: `${1.24 * size}px`, background: ink, left: '0px', opacity: 0 });
  const api = {
    el: wrap, base, top, caret,
    set: (p) => place(wrap, p),
    // p = 0..1 quanto da palavra está selecionado; caretX: 0..1 posição do cursor de texto
    select(p, caretOn = false) {
      top.style.clipPath = `inset(0 ${(1 - clamp01(p)) * 100}% 0 0)`;
      caret.style.opacity = caretOn ? '1' : '0';
      caret.style.left = `${-padX * size + clamp01(p) * (wrap.offsetWidth + 2 * padX * size) - 1}px`;
    },
  };
  api.set({}); api.select(0);
  return api;
}

// ---------------------------------------------------------------- Brilho (glint)
export function Glint(parent, { size = 60, strength = 1 } = {}) {
  const el = div(parent, '', { position: 'absolute', width: size * 4 + 'px', height: size * 1.6 + 'px', pointerEvents: 'none', mixBlendMode: 'screen' });
  el.innerHTML = `
    <div style="position:absolute;left:50%;top:50%;width:${size * 1.6}px;height:${size * 1.6}px;margin:-${size * 0.8}px;border-radius:50%;background:radial-gradient(circle,rgba(255,255,255,.28) 0%,rgba(255,255,255,.08) 40%,transparent 70%)"></div>
    <div style="position:absolute;left:0;right:0;top:50%;height:2px;margin-top:-1px;background:linear-gradient(90deg,transparent,rgba(255,255,255,.85),transparent)"></div>
    <div style="position:absolute;left:50%;top:50%;width:${size * 0.34}px;height:${size * 0.34}px;margin:-${size * 0.17}px;border-radius:50%;background:radial-gradient(circle,#fff 0%,rgba(255,255,255,.5) 30%,transparent 70%)"></div>`;
  return { el, set: (p) => place(el, { ...p, o: (p.o ?? 1) * strength }) };
}

// ---------------------------------------------------------------- Cursor do mouse
const CURSOR_SVG = `<svg viewBox="0 0 24 30" width="100%" height="100%"><path d="M2 1 L2 24 L8 18.5 L12.2 28 L16 26.4 L11.9 17.2 L20 17.2 Z" fill="#fff" stroke="#111" stroke-width="1.6" stroke-linejoin="round"/></svg>`;
export function Cursor(parent, { size = 44 } = {}) {
  const el = div(parent, '', { position: 'absolute', width: size + 'px', height: size * 1.25 + 'px', filter: 'drop-shadow(0 4px 8px rgba(0,0,0,.35))', zIndex: 50 });
  el.innerHTML = CURSOR_SVG;
  return {
    el,
    // x,y = ponta do cursor; click 0..1 (aperta e solta)
    set({ x, y, o = 1, click = 0, b = 0, s = 1 }) {
      const sq = 1 - 0.18 * Math.sin(Math.PI * clamp01(click));
      el.style.transform = `translate(${x - size * 0.08}px,${y - size * 0.03}px) scale(${s * sq})`;
      el.style.transformOrigin = '8% 3%';
      el.style.opacity = String(o);
      el.style.filter = `drop-shadow(0 4px 8px rgba(0,0,0,.35))${b > 0.05 ? ` blur(${b}px)` : ''}`;
    },
  };
}

// ---------------------------------------------------------------- Vidro
export function Glass(parent, { w = 400, h = 80, radius = 26, light = false } = {}) {
  const el = div(parent, 'glass' + (light ? ' glass-light' : ''), { width: w + 'px', height: h + 'px', borderRadius: radius + 'px', left: '0', top: '0' });
  el.style.position = 'absolute';
  return {
    el,
    size(w2, h2, r2 = radius) { el.style.width = w2 + 'px'; el.style.height = h2 + 'px'; el.style.borderRadius = r2 + 'px'; },
    set: (p) => place(el, p),
  };
}

// Barra de input (pílula de vidro com texto digitado, caret e botão de enviar)
export function InputBar(parent, { w = 360, h = 76, size = 30, dark = true, weight = 500, upper = false } = {}) {
  const g = Glass(parent, { w, h, radius: h / 2 });
  g.el.style.background = dark
    ? 'linear-gradient(180deg, rgba(70,70,70,.55), rgba(30,30,30,.7))'
    : 'linear-gradient(180deg,#fff,#f0f0f0)';
  const txt = div(g.el, '', {
    position: 'absolute', left: h * 0.38 + 'px', top: '50%', transform: 'translateY(-50%)', fontSize: size + 'px',
    fontWeight: String(weight), letterSpacing: '-0.04em', color: dark ? '#f2f2f2' : '#111', whiteSpace: 'pre',
  });
  const span = document.createElement('span'); txt.appendChild(span);
  const caret = document.createElement('span');
  Object.assign(caret.style, { display: 'inline-block', width: '3px', height: size * 1.05 + 'px', background: dark ? '#fff' : '#111', marginLeft: '2px', verticalAlign: 'middle', transform: 'translateY(-2px)' });
  txt.appendChild(caret);
  const btn = div(g.el, '', {
    position: 'absolute', right: h * 0.16 + 'px', top: '50%', width: h * 0.56 + 'px', height: h * 0.56 + 'px', marginTop: -h * 0.28 + 'px',
    borderRadius: '50%', background: '#f4f4f4', display: 'flex', alignItems: 'center', justifyContent: 'center',
  });
  btn.innerHTML = `<svg viewBox="0 0 24 24" width="62%" height="62%"><path d="M12 19V5M6 11l6-6 6 6" stroke="#111" stroke-width="2.6" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>`;
  return {
    ...g, txt, btn,
    // texto completo, quantos caracteres visíveis, t para piscar o caret
    type(full, n, t, caretOn = true) {
      span.textContent = full.slice(0, Math.max(0, Math.floor(n)));
      caret.style.opacity = caretOn && (Math.floor(t * 2.2) % 2 === 0 || n < full.length) ? '1' : '0';
    },
    button({ o = 1, s = 1, dim = 0 } = {}) {
      btn.style.opacity = String(o); btn.style.transform = `scale(${s})`;
      btn.style.background = dim ? `rgb(${mix(244, 120, dim)},${mix(244, 120, dim)},${mix(244, 120, dim)})` : '#f4f4f4';
    },
  };
}

// ---------------------------------------------------------------- Onda sonora
// Barras verticais espelhadas; `scroll` desloca a onda; `play` posição do cursor (px a partir do centro)
export function Waveform(parent, { w = 720, h = 200, bars = 150, seed = 7, color = '#fff', gap = 4.8 } = {}) {
  const dpr = window.devicePixelRatio || 1;
  const c = document.createElement('canvas');
  c.width = w * dpr; c.height = h * dpr;
  Object.assign(c.style, { position: 'absolute', width: w + 'px', height: h + 'px' });
  parent.appendChild(c);
  const ctx = c.getContext('2d');
  const rnd = seeded(seed);
  const amps = Array.from({ length: 2000 }, (_, i) => {
    const env = 0.35 + 0.65 * Math.pow(Math.abs(Math.sin(i * 0.11) * Math.sin(i * 0.037 + 1.3)), 0.8);
    return clamp01(env * (0.25 + 0.75 * rnd()));
  });
  const api = {
    el: c,
    set: (p) => place(c, p),
    // scroll: deslocamento em barras; focus: barra com pico; peak: 0..1 intensidade do pico central
    draw({ scroll = 0, amp = 1, peak = 0, focusX = w / 2, peakW = 40, col = color, fadeEdges = true, flat = 0 } = {}) {
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      ctx.clearRect(0, 0, w, h);
      const n = Math.ceil(w / gap) + 2;
      const off = scroll % 1;
      for (let k = 0; k < n; k++) {
        const i = Math.floor(scroll) + k;
        const x = (k - off) * gap;
        let a = amps[((i % 2000) + 2000) % 2000] * amp;
        const d = Math.abs(x - focusX);
        a = a * (1 - flat) + flat * 0.06;
        a += peak * Math.exp(-(d * d) / (2 * peakW * peakW)) * (0.6 + 0.4 * amps[(i * 7) % 2000]);
        const bh = Math.max(2, a * h * 0.48);
        const edge = fadeEdges ? clamp01(Math.min(x, w - x) / (w * 0.18)) : 1;
        ctx.globalAlpha = 0.85 * edge;
        ctx.fillStyle = col;
        ctx.fillRect(x, h / 2 - bh, 1.6, bh * 2);
      }
      ctx.globalAlpha = 1;
    },
  };
  return api;
}

// Cursor de reprodução (linha vertical com pontos nas pontas)
export function Playhead(parent, { h = 220, color = '#fff' } = {}) {
  const el = div(parent, '', { position: 'absolute', width: '14px', height: h + 'px' });
  el.innerHTML = `<div style="position:absolute;left:6px;top:6px;bottom:6px;width:2px;background:${color}"></div>
    <div style="position:absolute;left:2px;top:0;width:10px;height:10px;border-radius:50%;background:${color}"></div>
    <div style="position:absolute;left:2px;bottom:0;width:10px;height:10px;border-radius:50%;background:${color}"></div>`;
  return { el, set: (p) => place(el, p) };
}

// ---------------------------------------------------------------- Traço desenhado (sublinhado/risco)
export function Stroke(parent, d, { w = 400, h = 60, width = 3, color = '#fff', taper = true } = {}) {
  const el = div(parent, '', { position: 'absolute', width: w + 'px', height: h + 'px' });
  el.innerHTML = `<svg viewBox="0 0 ${w} ${h}" width="${w}" height="${h}" style="overflow:visible"><path d="${d}" fill="none" stroke="${color}" stroke-width="${width}" stroke-linecap="round"/></svg>`;
  const path = el.querySelector('path');
  const len = path.getTotalLength();
  path.style.strokeDasharray = `${len} ${len}`;
  return {
    el, path, len,
    set: (p) => place(el, p),
    draw(p, from = 0) { path.style.strokeDashoffset = String(len * (1 - clamp01(p))); path.style.opacity = p > 0.001 ? '1' : '0'; },
    point(p) { return path.getPointAtLength(len * clamp01(p)); },
  };
}

// ---------------------------------------------------------------- Ícones SVG simples
export const ICON = {
  arrowUp: (c = '#111') => `<svg viewBox="0 0 24 24"><path d="M12 19V5M6 11l6-6 6 6" stroke="${c}" stroke-width="2.6" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>`,
  check: (c = '#111') => `<svg viewBox="0 0 24 24"><path d="M6 12.5l4 4 8-9" stroke="${c}" stroke-width="2.6" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>`,
  mic: (c = '#111', slash = false) => `<svg viewBox="0 0 24 24"><rect x="9" y="3" width="6" height="11" rx="3" fill="${c}"/><path d="M6 11a6 6 0 0 0 12 0M12 17v3" stroke="${c}" stroke-width="1.8" fill="none" stroke-linecap="round"/>${slash ? `<path d="M4 4l16 16" stroke="${c}" stroke-width="2" stroke-linecap="round"/>` : ''}</svg>`,
  note: (c = '#fff') => `<svg viewBox="0 0 24 24"><path d="M9 18V6l10-2v12" stroke="${c}" stroke-width="1.8" fill="none"/><circle cx="7" cy="18" r="2.4" fill="${c}"/><circle cx="17" cy="16" r="2.4" fill="${c}"/></svg>`,
  cube: (c = '#fff') => `<svg viewBox="0 0 24 24"><path d="M12 3l8 4.5v9L12 21l-8-4.5v-9z M12 12l8-4.5 M12 12v9 M12 12L4 7.5" stroke="${c}" stroke-width="1.6" fill="none" stroke-linejoin="round"/></svg>`,
  wave: (c = '#fff') => `<svg viewBox="0 0 24 24"><path d="M3 12h2M6 9v6M9 6v12M12 9v6M15 4v16M18 8v8M21 11v2" stroke="${c}" stroke-width="1.6" stroke-linecap="round"/></svg>`,
  link: (c = '#111') => `<svg viewBox="0 0 24 24"><path d="M7 17L17 7M9 7h8v8" stroke="${c}" stroke-width="2" fill="none" stroke-linecap="round"/></svg>`,
};

// Marca estrela de raios (estilo do logo do Claude), como SVG com raios de tamanhos variados.
export function starburstSVG(color = '#fff', rays = 12, progress = 1) {
  const lens = [1, 0.78, 0.92, 0.7, 0.98, 0.8, 0.9, 0.74, 1, 0.82, 0.88, 0.76];
  let p = '';
  for (let i = 0; i < rays; i++) {
    const a = (i / rays) * Math.PI * 2 + 0.12 * Math.sin(i * 2.3);
    const L = 44 * lens[i % lens.length] * clamp01(progress * 1.4 - i * 0.03);
    const x2 = 50 + Math.cos(a) * L, y2 = 50 + Math.sin(a) * L;
    const x1 = 50 + Math.cos(a) * 6, y1 = 50 + Math.sin(a) * 6;
    if (L > 6) p += `<line x1="${x1.toFixed(2)}" y1="${y1.toFixed(2)}" x2="${x2.toFixed(2)}" y2="${y2.toFixed(2)}" stroke="${color}" stroke-width="${7 - (i % 3)}" stroke-linecap="round"/>`;
  }
  return `<svg viewBox="0 0 100 100" width="100%" height="100%">${p}</svg>`;
}

// ---------------------------------------------------------------- Seletor tipo "roda" (picker)
// items: [{text, font, weight, size, upper}] ; set(index float) centraliza o item
export function Picker(parent, items, { rowH = 56, w = 380 } = {}) {
  const wrap = div(parent, '', { position: 'absolute', width: w + 'px', height: rowH * 5 + 'px' });
  const rows = items.map((it) => {
    const r = div(wrap, '', {
      position: 'absolute', left: '0', right: '0', height: rowH + 'px', display: 'flex', alignItems: 'center', justifyContent: 'center',
      fontFamily: FONTS[it.font || 'display'], fontWeight: String(it.weight || 500), fontSize: (it.size || 34) + 'px',
      letterSpacing: it.font === 'display' || !it.font ? '-0.04em' : '0', whiteSpace: 'pre', color: '#f2f2f2',
    });
    r.textContent = it.text;
    return r;
  });
  return {
    el: wrap,
    set: (p) => place(wrap, p),
    scroll(pos) {
      rows.forEach((r, i) => {
        const d = i - pos;
        const ad = Math.abs(d);
        r.style.top = rowH * 2 + d * rowH * 0.92 + 'px';
        r.style.opacity = String(clamp01(1 - ad * 0.62) * (ad < 0.5 ? 1 : 0.45));
        r.style.transform = `scale(${1 - Math.min(ad, 2) * 0.12}) rotateX(${-d * 22}deg)`;
        r.style.filter = ad > 0.6 ? `blur(${Math.min(3, (ad - 0.6) * 2.5)}px)` : 'none';
      });
    },
  };
}

export { prog, kf, ease, clamp01, mix, seeded };
