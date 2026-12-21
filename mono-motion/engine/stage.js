// Palco do Mono Motion: guarda as cenas, o fundo e expõe __seek/__ready/__duration
// para o renderizador. Em modo prévia (sem ?render) mostra play/pausa + barra de tempo.
import { seeded } from './time.js';

export class Stage {
  constructor({ duration, audio = null, fps = 30 } = {}) {
    this.duration = duration;
    this.fps = fps;
    this.scenes = [];
    this.tracks = [];
    this.root = document.getElementById('stage');
    this.bgDark = div(this.root, 'bg bg-dark');
    this.bgLight = div(this.root, 'bg bg-light');
    this.layer = div(this.root, 'layer');
    this.grain = makeGrain(this.root);
    this.lightTrack = () => 0; // 0 = escuro, 1 = claro
    this.audioSrc = audio;
    this.ready = [];
    // Modos de fundo para sobreposições: ?bg=transparent (canal alfa), ?bg=green ou ?bg=blue (chroma key).
    this.mode = new URLSearchParams(location.search).get('bg') || 'normal';
    if (this.mode !== 'normal') {
      this.bgDark.style.display = this.bgLight.style.display = 'none';
      this.grain = () => {};
      this.root.querySelector('canvas.grain').style.display = 'none';
      document.documentElement.style.background = document.body.style.background = 'transparent';
      this.root.style.background = { green: '#00ff00', blue: '#0000ff', magenta: '#ff00ff' }[this.mode] || 'transparent';
    }
  }
  get overlay() { return this.mode !== 'normal'; }
  // chroma key: fundo verde (?bg=green) ou azul (?bg=blue, quando o conteúdo tem verde)
  get chroma() { return ['green', 'blue', 'magenta'].includes(this.mode); }

  // Uma cena: { start, end, build(el) -> update(t) }. O elemento só existe na tela entre start e end.
  scene(start, end, build, { z = 0, className = '' } = {}) {
    const el = div(this.layer, 'scene ' + className);
    el.style.zIndex = String(z);
    const sc = { start, end, el, update: null };
    const r = build(el, sc);
    if (r && typeof r.then === 'function') this.ready.push(r.then((u) => (sc.update = u)));
    else sc.update = r;
    this.scenes.push(sc);
    return sc;
  }

  // Algo que roda em todo quadro (fundo, câmera global...).
  track(fn) { this.tracks.push(fn); }

  seek(t) {
    const L = this.lightTrack(t);
    this.bgLight.style.opacity = String(L);
    this.root.dataset.theme = L > 0.5 ? 'light' : 'dark';
    for (const sc of this.scenes) {
      const on = t >= sc.start && t < sc.end;
      sc.el.style.display = on ? '' : 'none';
      if (on && sc.update) sc.update(t);
    }
    for (const f of this.tracks) f(t);
    this.grain(t, this.fps, L);
  }

  async start() {
    await Promise.all(this.ready);
    await document.fonts.ready;
    window.__duration = this.duration;
    window.__seek = (t) => this.seek(t);
    this.seek(0);
    window.__ready = true;
    if (!new URLSearchParams(location.search).has('render')) this.preview();
  }

  preview() {
    const bar = document.createElement('div');
    bar.className = 'preview-bar';
    bar.innerHTML = `<button>▶</button><input type="range" min="0" max="${this.duration}" step="0.0333" value="0"><span>0.00</span>`;
    document.body.appendChild(bar);
    const [btn, range, label] = bar.children;
    const audio = this.audioSrc ? new Audio(this.audioSrc) : null;
    let playing = false, t0 = 0, base = 0;
    const show = (t) => { this.seek(t); range.value = t; label.textContent = t.toFixed(2); };
    const loop = () => {
      if (!playing) return;
      const t = audio ? audio.currentTime : base + (performance.now() - t0) / 1000;
      if (t >= this.duration) { playing = false; btn.textContent = '▶'; return; }
      show(t); requestAnimationFrame(loop);
    };
    btn.onclick = () => {
      playing = !playing; btn.textContent = playing ? '❚❚' : '▶';
      base = Number(range.value); t0 = performance.now();
      if (audio) { audio.currentTime = base; playing ? audio.play() : audio.pause(); }
      loop();
    };
    range.oninput = () => { if (audio) audio.currentTime = Number(range.value); base = Number(range.value); t0 = performance.now(); show(Number(range.value)); };
    // Atalho: ?t=12.5 abre direto naquele tempo.
    const q = new URLSearchParams(location.search).get('t');
    if (q) show(Number(q));
  }
}

// Carrega as fontes antes de montar as cenas (texturas em canvas usam as fontes na criação).
export async function loadFonts() {
  const specs = ['400 40px Display', '500 40px Display', '600 40px Display', '700 40px Display', '800 40px Display', '900 40px Display',
    '400 40px Mono', '500 40px Mono', '400 40px Script', 'italic 600 40px Display', 'italic 800 40px Display', 'italic 900 40px Display'];
  await Promise.all(specs.map((f) => document.fonts.load(f)));
}

export function div(parent, className = '', style = {}) {
  const el = document.createElement('div');
  if (className) el.className = className;
  Object.assign(el.style, style);
  parent.appendChild(el);
  return el;
}

// Grão de filme + pontinhos de poeira, determinístico por quadro.
function makeGrain(root) {
  const c = document.createElement('canvas');
  c.width = 360; c.height = 640; c.className = 'grain';
  root.appendChild(c);
  const ctx = c.getContext('2d');
  return (t, fps, light) => {
    const frame = Math.round(t * fps);
    const rnd = seeded(1000 + (frame % 48));
    ctx.clearRect(0, 0, c.width, c.height);
    const n = 26;
    for (let i = 0; i < n; i++) {
      const x = rnd() * c.width, y = rnd() * c.height, a = 0.08 + rnd() * 0.25;
      ctx.fillStyle = light > 0.5 ? `rgba(0,0,0,${a * 0.35})` : `rgba(255,255,255,${a})`;
      ctx.fillRect(x, y, 0.6, 0.6);
    }
  };
}
