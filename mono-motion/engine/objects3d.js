// Objetos 3D do Mono Motion (three.js). Um único renderizador WebGL é compartilhado;
// cada View3D desenha o resultado no seu próprio <canvas> 2D (evita o limite de contextos WebGL).
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { place } from './components.js';
import { seeded, clamp01 } from './time.js';

let R = null, ENV = null;
function gl() {
  if (R) return R;
  R = new THREE.WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: true });
  R.outputColorSpace = THREE.SRGBColorSpace;
  R.toneMapping = THREE.ACESFilmicToneMapping;
  R.toneMappingExposure = 1.0;
  const pm = new THREE.PMREMGenerator(R);
  ENV = pm.fromScene(new RoomEnvironment(), 0.03).texture;
  return R;
}

export class View3D {
  constructor(parent, { w = 720, h = 720, fov = 28, z = 10, exposure = 1, env = 1 } = {}) {
    gl();
    this.w = w; this.h = h; this.exposure = exposure;
    this.dpr = window.devicePixelRatio || 1;
    this.canvas = document.createElement('canvas');
    this.canvas.width = Math.round(w * this.dpr); this.canvas.height = Math.round(h * this.dpr);
    Object.assign(this.canvas.style, { position: 'absolute', width: w + 'px', height: h + 'px' });
    parent.appendChild(this.canvas);
    this.ctx = this.canvas.getContext('2d');
    this.scene = new THREE.Scene();
    this.scene.environment = ENV;
    this.scene.environmentIntensity = env;
    this.camera = new THREE.PerspectiveCamera(fov, w / h, 0.05, 200);
    this.camera.position.set(0, 0, z);
    this.key = new THREE.DirectionalLight(0xffffff, 2.2); this.key.position.set(-3, 5, 6);
    this.rim = new THREE.DirectionalLight(0xffffff, 1.2); this.rim.position.set(5, 2, -4);
    this.scene.add(this.key, this.rim, new THREE.AmbientLight(0xffffff, 0.15));
  }
  set(p) { place(this.canvas, p); }
  render() {
    R.setPixelRatio(this.dpr);
    R.setSize(this.w, this.h, false);
    R.toneMappingExposure = this.exposure;
    R.setClearColor(0x000000, 0);
    R.render(this.scene, this.camera);
    this.ctx.clearRect(0, 0, this.canvas.width, this.canvas.height);
    this.ctx.drawImage(R.domElement, 0, 0, this.canvas.width, this.canvas.height);
  }
}

// ---------------------------------------------------------------- utilidades
function canvasTex(w, h, draw) {
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  const ctx = c.getContext('2d'); draw(ctx, w, h);
  const tx = new THREE.CanvasTexture(c); tx.colorSpace = THREE.SRGBColorSpace; tx.anisotropy = 8;
  tx.userData = { canvas: c, ctx };
  return tx;
}
const chrome = (o = {}) => new THREE.MeshStandardMaterial({ color: 0xdedede, metalness: 1, roughness: 0.14, ...o });
const darkGlass = (o = {}) => new THREE.MeshPhysicalMaterial({ color: 0x050505, metalness: 0.2, roughness: 0.05, clearcoat: 1, clearcoatRoughness: 0.03, ...o });

export function drawStarburst(ctx, cx, cy, R0, color = '#fff', progress = 1, width = 0.11) {
  const lens = [1, 0.78, 0.92, 0.7, 0.98, 0.8, 0.9, 0.74, 1, 0.82, 0.88, 0.76];
  ctx.strokeStyle = color; ctx.lineCap = 'round';
  for (let i = 0; i < 12; i++) {
    const a = (i / 12) * Math.PI * 2 + 0.12 * Math.sin(i * 2.3);
    const L = R0 * lens[i] * clamp01(progress * 1.4 - i * 0.03);
    if (L < R0 * 0.14) continue;
    ctx.lineWidth = R0 * width * (1 - (i % 3) * 0.14);
    ctx.beginPath();
    ctx.moveTo(cx + Math.cos(a) * R0 * 0.13, cy + Math.sin(a) * R0 * 0.13);
    ctx.lineTo(cx + Math.cos(a) * L, cy + Math.sin(a) * L);
    ctx.stroke();
  }
}

// ---------------------------------------------------------------- Lente (barril cromado com anéis)
export function Lens() {
  const g = new THREE.Group();
  // núcleo de vidro escuro
  const core = new THREE.Mesh(new THREE.CylinderGeometry(0.9, 0.9, 2.3, 96, 1, true), darkGlass({ color: 0x0a0a0a, roughness: 0.1, side: THREE.DoubleSide }));
  core.rotation.x = Math.PI / 2; g.add(core);
  // anéis cromados empilhados (assinatura da lente da abertura)
  const rings = [[-1.12, 0.06], [-0.84, 0.05], [-0.56, 0.06], [-0.28, 0.05], [0.0, 0.06], [0.28, 0.05], [0.56, 0.06], [0.8, 0.05]];
  for (const [z, tube] of rings) {
    const r = new THREE.Mesh(new THREE.TorusGeometry(0.98, tube, 24, 160), chrome({ roughness: 0.08 }));
    r.position.z = z; g.add(r);
  }
  // aro frontal mais grosso
  const bezel = new THREE.Mesh(new THREE.TorusGeometry(0.97, 0.065, 32, 160), chrome({ roughness: 0.12, color: 0xc4c4c4 }));
  bezel.position.z = 1.06; g.add(bezel);
  const back = new THREE.Mesh(new THREE.CircleGeometry(0.9, 96), darkGlass());
  back.position.z = -1.15; back.rotation.y = Math.PI; g.add(back);
  // vidro frontal + anéis internos
  const glass = new THREE.Mesh(new THREE.CircleGeometry(0.9, 96), darkGlass());
  glass.position.z = 1.0; g.add(glass);
  for (const [r, z, wdt] of [[0.72, 0.99, 0.018], [0.5, 0.97, 0.014], [0.3, 0.95, 0.012]]) {
    const ring = new THREE.Mesh(new THREE.TorusGeometry(r, wdt, 16, 128), chrome({ roughness: 0.2, color: 0x8a8a8a }));
    ring.position.z = z; g.add(ring);
  }
  // marca (estrela) no vidro: raios surgem como traços no meio e se estendem até o centro
  const tex = canvasTex(512, 512, () => {});
  const logo = new THREE.Mesh(new THREE.PlaneGeometry(1.5, 1.5), new THREE.MeshBasicMaterial({ map: tex, transparent: true, toneMapped: false }));
  logo.position.z = 1.02; g.add(logo);
  let last = -1;
  g.userData.logo = (p) => {
    if (Math.abs(p - last) < 0.002) return; last = p;
    const { ctx } = tex.userData; ctx.clearRect(0, 0, 512, 512);
    drawStarburstGrow(ctx, 256, 256, 200, '#f2f2f2', p);
    tex.needsUpdate = true;
  };
  g.userData.logo(0);
  return g;
}

export function drawStarburstGrow(ctx, cx, cy, R0, color, p) {
  const lens = [1, 0.78, 0.92, 0.7, 0.98, 0.8, 0.9, 0.74, 1, 0.82, 0.88, 0.76];
  ctx.strokeStyle = color; ctx.lineCap = 'round';
  if (p <= 0.001) return;
  for (let i = 0; i < 12; i++) {
    const a = (i / 12) * Math.PI * 2 + 0.12 * Math.sin(i * 2.3) - 0.3 * (1 - p);
    const outer = R0 * lens[i] * (0.62 + 0.38 * p);
    const inner = R0 * (0.5 - 0.37 * p) * (0.9 + 0.1 * lens[i]);
    ctx.globalAlpha = Math.min(1, p * 3);
    ctx.lineWidth = R0 * 0.11 * (1 - (i % 3) * 0.14) * (0.5 + 0.5 * p);
    ctx.beginPath();
    ctx.moveTo(cx + Math.cos(a) * inner, cy + Math.sin(a) * inner);
    ctx.lineTo(cx + Math.cos(a) * Math.max(outer, inner + 4), cy + Math.sin(a) * Math.max(outer, inner + 4));
    ctx.stroke();
  }
  ctx.globalAlpha = 1;
}

// ---------------------------------------------------------------- iPhone (traseira com câmeras + tela)
export function Phone() {
  const g = new THREE.Group();
  const W = 1.5, H = 3.1, D = 0.17;
  const frame = new THREE.Mesh(new RoundedBoxGeometry(W, H, D, 8, 0.2), new THREE.MeshStandardMaterial({ color: 0x8a8a8a, metalness: 0.95, roughness: 0.3 }));
  g.add(frame);
  const back = new THREE.Mesh(new THREE.PlaneGeometry(W - 0.06, H - 0.06), new THREE.MeshStandardMaterial({ color: 0x4e4e4e, metalness: 0.35, roughness: 0.5 }));
  back.position.z = -D / 2 - 0.001; back.rotation.y = Math.PI; g.add(back);
  // módulo de câmera (atrás, canto superior esquerdo de quem olha a traseira)
  const cam = new THREE.Group();
  cam.position.set(0.28, 0.88, -D / 2 - 0.02); cam.rotation.y = Math.PI;
  const bump = new THREE.Mesh(new RoundedBoxGeometry(0.9, 0.9, 0.06, 6, 0.19), new THREE.MeshStandardMaterial({ color: 0x5a5a5a, metalness: 0.5, roughness: 0.32 }));
  cam.add(bump);
  const lensPos = [[-0.2, 0.2], [-0.2, -0.2], [0.21, 0]];
  for (const [x, y] of lensPos) {
    const ring = new THREE.Mesh(new THREE.CylinderGeometry(0.19, 0.19, 0.09, 64), chrome({ color: 0xbdbdbd }));
    ring.rotation.x = Math.PI / 2; ring.position.set(x, y, 0.06); cam.add(ring);
    const glass = new THREE.Mesh(new THREE.CircleGeometry(0.155, 64), darkGlass());
    glass.position.set(x, y, 0.106); cam.add(glass);
    const inner = new THREE.Mesh(new THREE.TorusGeometry(0.07, 0.008, 8, 48), chrome({ color: 0x777777 }));
    inner.position.set(x, y, 0.104); cam.add(inner);
  }
  const flash = new THREE.Mesh(new THREE.CircleGeometry(0.06, 32), new THREE.MeshStandardMaterial({ color: 0xeeeeee, roughness: 0.4, emissive: 0x333333 }));
  flash.position.set(0.22, 0.27, 0.035); cam.add(flash);
  g.add(cam);
  // tela (frente) com textura dinâmica
  const tex = canvasTex(600, 1240, () => {});
  const screen = new THREE.Mesh(new THREE.PlaneGeometry(W - 0.06, H - 0.06), new THREE.MeshBasicMaterial({ map: tex, toneMapped: false, transparent: true }));
  screen.position.z = D / 2 + 0.002; g.add(screen);
  g.userData.screen = (draw) => {
    const { ctx } = tex.userData;
    ctx.clearRect(0, 0, 600, 1240);
    ctx.fillStyle = '#0a0a0a'; roundRect(ctx, 0, 0, 600, 1240, 80); ctx.fill();
    ctx.fillStyle = '#fafafa'; roundRect(ctx, 16, 16, 568, 1208, 66); ctx.fill();
    ctx.fillStyle = '#111'; roundRect(ctx, 220, 46, 160, 46, 23); ctx.fill();
    draw && draw(ctx, 600, 1240);
    tex.needsUpdate = true;
  };
  g.userData.screen();
  g.userData.moduleWorld = () => { const v = new THREE.Vector3(0, 0, 0.1); cam.localToWorld(v); return v; };
  g.userData.lensWorld = () => { const v = new THREE.Vector3(-0.2, 0.2, 0.1); cam.localToWorld(v); return v; };
  return g;
}

export function roundRect(ctx, x, y, w, h, r) {
  ctx.beginPath(); ctx.moveTo(x + r, y); ctx.arcTo(x + w, y, x + w, y + h, r); ctx.arcTo(x + w, y + h, x, y + h, r);
  ctx.arcTo(x, y + h, x, y, r); ctx.arcTo(x, y, x + w, y, r); ctx.closePath();
}

// ---------------------------------------------------------------- Mac retrô com rosto em pixel
// expressões: 'neutral' | 'smile' | 'blink' | 'wink' | 'sad' | 'happy'
export function RetroMac() {
  const g = new THREE.Group();
  const plastic = new THREE.MeshStandardMaterial({ color: 0xf0f0ee, metalness: 0, roughness: 0.42 });
  const body = new THREE.Mesh(new RoundedBoxGeometry(2.2, 2.3, 2.0, 6, 0.14), plastic);
  g.add(body);
  const base = new THREE.Mesh(new RoundedBoxGeometry(2.24, 0.5, 2.04, 4, 0.1), plastic);
  base.position.y = -1.28; g.add(base);
  // moldura da tela (rebaixada)
  const bezel = new THREE.Mesh(new RoundedBoxGeometry(1.86, 1.42, 0.1, 4, 0.12), new THREE.MeshStandardMaterial({ color: 0xd8d8d6, roughness: 0.5 }));
  bezel.position.set(0, 0.3, 1.0); g.add(bezel);
  const tex = canvasTex(320, 240, () => {});
  tex.magFilter = THREE.NearestFilter;
  const screen = new THREE.Mesh(new THREE.PlaneGeometry(1.66, 1.2), new THREE.MeshStandardMaterial({ map: tex, roughness: 0.15, metalness: 0, emissive: 0xffffff, emissiveMap: tex, emissiveIntensity: 0.55 }));
  screen.position.set(0, 0.3, 1.056); g.add(screen);
  // fenda de disquete e grade de ventilação
  const slot = new THREE.Mesh(new RoundedBoxGeometry(0.7, 0.06, 0.04, 2, 0.02), new THREE.MeshStandardMaterial({ color: 0x222222, roughness: 0.6 }));
  slot.position.set(0.42, -0.62, 1.0); g.add(slot);
  for (let i = 0; i < 9; i++) {
    const v = new THREE.Mesh(new THREE.BoxGeometry(0.022, 0.16, 0.02), new THREE.MeshStandardMaterial({ color: 0x555555 }));
    v.position.set(-0.78 + i * 0.045, -0.62, 1.0); g.add(v);
  }
  // grade de ventilação nas laterais
  for (const side of [-1, 1]) for (let i = 0; i < 8; i++) {
    const v = new THREE.Mesh(new THREE.BoxGeometry(0.02, 0.5, 0.03), new THREE.MeshStandardMaterial({ color: 0x9a9a9a, roughness: 0.6 }));
    v.position.set(side * 1.101, 0.55, 0.55 - i * 0.075); v.rotation.y = Math.PI / 2; g.add(v);
  }
  let lastKey = '';
  g.userData.face = (expr = 'neutral', look = 0) => {
    const key = expr + look.toFixed(2);
    if (key === lastKey) return; lastKey = key;
    const { ctx } = tex.userData;
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.fillStyle = '#0c0c0c'; ctx.fillRect(0, 0, 320, 240);
    ctx.fillStyle = '#f2f2f2';
    ctx.setTransform(1.3, 0, 0, 1.3, -48, -40);
    const px = (x, y, w = 1, h = 1) => ctx.fillRect(Math.round(x * 10), Math.round(y * 10), w * 10, h * 10);
    const ox = Math.round(look * 2);
    const eye = (cx, kind) => {
      if (kind === 'open') { px(cx + ox, 7, 2, 4); }
      else if (kind === 'closed') { px(cx - 1 + ox, 9, 4, 1); }
      else if (kind === 'happy') { px(cx - 1 + ox, 9, 1, 1); px(cx + ox, 8, 2, 1); px(cx + 2 + ox, 9, 1, 1); }
      else if (kind === 'sadbrow') { px(cx + ox, 7, 2, 3); px(cx - 1 + ox, 5, 2, 1); px(cx + 1 + ox, 6, 2, 1); }
      else if (kind === 'raised') { px(cx + ox, 7, 2, 4); px(cx - 1 + ox, 5, 3, 1); }
    };
    const mouth = (kind) => {
      if (kind === 'flat') px(14 + ox, 15, 4, 1);
      else if (kind === 'smile') { px(11 + ox, 14, 1, 1); px(12 + ox, 15, 1, 1); px(13 + ox, 16, 6, 1); px(19 + ox, 15, 1, 1); px(20 + ox, 14, 1, 1); }
      else if (kind === 'grin') { px(10 + ox, 13, 1, 1); px(11 + ox, 14, 1, 2); px(12 + ox, 16, 8, 1); px(20 + ox, 14, 1, 2); px(21 + ox, 13, 1, 1); px(12 + ox, 14, 8, 2); ctx.fillStyle = '#0c0c0c'; px(13 + ox, 14, 6, 1); ctx.fillStyle = '#f2f2f2'; }
      else if (kind === 'sad') { px(12 + ox, 16, 1, 1); px(13 + ox, 15, 6, 1); px(19 + ox, 16, 1, 1); }
    };
    const E = { neutral: ['open', 'open', 'flat'], blink: ['closed', 'closed', 'flat'], smile: ['open', 'open', 'smile'],
      happy: ['happy', 'open', 'grin'], wink: ['raised', 'happy', 'grin'], sad: ['sadbrow', 'sadbrow', 'sad'] }[expr] || ['open', 'open', 'flat'];
    eye(10, E[0]); eye(20, E[1]); mouth(E[2]);
    tex.needsUpdate = true;
  };
  g.userData.face('neutral');
  g.userData.screenWorld = () => screen.getWorldPosition(new THREE.Vector3());
  return g;
}

// ---------------------------------------------------------------- Moeda R$
let COIN_TEX = null;
function coinFace() {
  if (COIN_TEX) return COIN_TEX;
  const draw = (ctx, w, h, bump) => {
    const c = w / 2;
    ctx.fillStyle = bump ? '#555' : '#4a4a4a'; ctx.fillRect(0, 0, w, h);
    // aro externo claro
    let gr = ctx.createRadialGradient(c, c, c * 0.8, c, c, c);
    gr.addColorStop(0, bump ? '#ddd' : '#a8a8a8'); gr.addColorStop(1, bump ? '#fff' : '#6a6a6a');
    ctx.fillStyle = gr; ctx.beginPath(); ctx.arc(c, c, c, 0, Math.PI * 2); ctx.fill();
    // campo interno escuro
    ctx.fillStyle = bump ? '#333' : '#2c2c2c'; ctx.beginPath(); ctx.arc(c, c, c * 0.8, 0, Math.PI * 2); ctx.fill();
    // pontos (rebites) no aro interno
    ctx.fillStyle = bump ? '#fff' : '#cfcfcf';
    for (let i = 0; i < 16; i++) { const a = (i / 16) * Math.PI * 2; ctx.beginPath(); ctx.arc(c + Math.cos(a) * c * 0.86, c + Math.sin(a) * c * 0.86, c * 0.022, 0, Math.PI * 2); ctx.fill(); }
    // raios de sol sutis
    ctx.strokeStyle = bump ? '#444' : '#454545'; ctx.lineWidth = c * 0.012;
    for (let i = 0; i < 48; i++) { const a = (i / 48) * Math.PI * 2; ctx.beginPath(); ctx.moveTo(c + Math.cos(a) * c * 0.35, c + Math.sin(a) * c * 0.35); ctx.lineTo(c + Math.cos(a) * c * 0.74, c + Math.sin(a) * c * 0.74); ctx.stroke(); }
    ctx.strokeStyle = bump ? '#eee' : '#bdbdbd'; ctx.lineWidth = c * 0.03; ctx.beginPath(); ctx.arc(c, c, c * 0.78, 0, Math.PI * 2); ctx.stroke();
    // R$ em relevo
    ctx.fillStyle = bump ? '#fff' : '#e4e4e4';
    ctx.font = `900 ${c * 0.66}px Display`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.fillText('R$', c, c * 1.04);
  };
  const map = canvasTex(512, 512, (ctx, w, h) => draw(ctx, w, h, false));
  const bump = canvasTex(512, 512, (ctx, w, h) => draw(ctx, w, h, true));
  bump.colorSpace = THREE.NoColorSpace;
  for (const tx of [map, bump]) { tx.center.set(0.5, 0.5); tx.rotation = Math.PI / 2; }
  const edge = canvasTex(1024, 32, (ctx, w, h) => {
    ctx.fillStyle = '#bbb'; ctx.fillRect(0, 0, w, h);
    ctx.fillStyle = '#555'; for (let x = 0; x < w; x += 6) ctx.fillRect(x, 0, 3, h);
  });
  edge.wrapS = THREE.RepeatWrapping;
  COIN_TEX = { map, bump, edge };
  return COIN_TEX;
}
export function Coin({ r = 1, th = 0.16 } = {}) {
  const t = coinFace();
  const face = new THREE.MeshStandardMaterial({ map: t.map, bumpMap: t.bump, bumpScale: 4, metalness: 0.55, roughness: 0.32 });
  const side = new THREE.MeshStandardMaterial({ map: t.edge, bumpMap: t.edge, bumpScale: 2, metalness: 1, roughness: 0.25, color: 0xdddddd });
  const geo = new THREE.CylinderGeometry(r, r, th, 96, 1);
  const m = new THREE.Mesh(geo, [side, face, face]);
  // cilindro em pé com a face para a câmera (eixo = z)
  m.rotation.x = Math.PI / 2;
  const g = new THREE.Group(); g.add(m);
  return g;
}

// ---------------------------------------------------------------- Tecla "Skill"
export function Keycap() {
  const g = new THREE.Group();
  const black = new THREE.MeshPhysicalMaterial({ color: 0x111111, metalness: 0.1, roughness: 0.32, clearcoat: 0.8, clearcoatRoughness: 0.2 });
  const base = new THREE.Mesh(new RoundedBoxGeometry(2.3, 0.5, 1.9, 8, 0.22), black);
  base.position.y = -0.16; g.add(base);
  const top = new THREE.Mesh(new RoundedBoxGeometry(2.14, 0.4, 1.74, 8, 0.2), black);
  top.position.y = 0.1; g.add(top);
  const tex = canvasTex(512, 420, (ctx, w, h) => {
    ctx.clearRect(0, 0, w, h);
    drawStarburst(ctx, w / 2, h * 0.32, 70, '#f2f2f2', 1, 0.12);
    ctx.fillStyle = '#f4f4f4'; ctx.font = `800 118px Display`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.letterSpacing = '-6px'; ctx.fillText('Skill', w / 2, h * 0.7);
    ctx.fillStyle = '#ddd'; roundRect(ctx, w - 70, 34, 36, 10, 5); ctx.fill();
  });
  const label = new THREE.Mesh(new THREE.PlaneGeometry(1.9, 1.56), new THREE.MeshBasicMaterial({ map: tex, transparent: true, toneMapped: false }));
  label.rotation.x = -Math.PI / 2; label.position.y = 0.302; g.add(label);
  g.userData.refreshLabel = () => { const { ctx, canvas } = tex.userData; ctx.clearRect(0, 0, canvas.width, canvas.height); drawStarburst(ctx, 256, 134, 70, '#f2f2f2', 1, 0.12); ctx.fillStyle = '#f4f4f4'; ctx.font = `800 118px Display`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.letterSpacing = '-6px'; ctx.fillText('Skill', 256, 294); ctx.fillStyle = '#ddd'; roundRect(ctx, 442, 34, 36, 10, 5); ctx.fill(); tex.needsUpdate = true; };
  return g;
}

// ---------------------------------------------------------------- Caixa de som (frontal)
export function Speaker() {
  const g = new THREE.Group();
  // textura de fibras radiais do cone (u = volta, v = perfil)
  const fib = canvasTex(1024, 64, (ctx, w, h) => {
    ctx.fillStyle = '#3a3a3a'; ctx.fillRect(0, 0, w, h);
    const r = seeded(4);
    for (let x = 0; x < w; x += 2) { const v = 40 + r() * 50; ctx.fillStyle = `rgb(${v},${v},${v})`; ctx.fillRect(x, 0, 1, h); }
  });
  const dark = new THREE.MeshStandardMaterial({ map: fib, color: 0xbbbbbb, metalness: 0.25, roughness: 0.62 });
  const prof = [[0.36, 0.1], [0.5, 0.04], [0.75, -0.04], [1.0, -0.1]];
  const cone = new THREE.Mesh(new THREE.LatheGeometry(prof.map(([r, y]) => new THREE.Vector2(r, y)), 200), dark);
  cone.rotation.x = Math.PI / 2; g.add(cone);
  // suspensão (borda de borracha)
  const sur = new THREE.Mesh(new THREE.TorusGeometry(1.1, 0.1, 24, 200), new THREE.MeshStandardMaterial({ color: 0x262626, roughness: 0.5, metalness: 0.2 }));
  sur.position.z = -0.08; g.add(sur);
  const dome = new THREE.Mesh(new THREE.SphereGeometry(0.38, 64, 32, 0, Math.PI * 2, 0, Math.PI / 2), new THREE.MeshPhysicalMaterial({ color: 0x3a3a3a, metalness: 0.4, roughness: 0.3, clearcoat: 0.6 }));
  dome.rotation.x = Math.PI / 2; dome.position.z = 0.06; g.add(dome);
  const ring = new THREE.Mesh(new THREE.TorusGeometry(1.3, 0.045, 24, 200), chrome({ color: 0x8a8a8a, roughness: 0.22 }));
  ring.position.z = -0.04; g.add(ring);
  const plate = new THREE.Mesh(new THREE.RingGeometry(1.22, 1.46, 200), new THREE.MeshStandardMaterial({ color: 0x1e1e1e, metalness: 0.6, roughness: 0.35 }));
  plate.position.z = -0.1; g.add(plate);
  const ring2 = new THREE.Mesh(new THREE.TorusGeometry(1.46, 0.025, 16, 200), chrome({ color: 0x9a9a9a, roughness: 0.2 }));
  ring2.position.z = -0.1; g.add(ring2);
  for (let i = 0; i < 8; i++) {
    const a = (i / 8) * Math.PI * 2 + 0.2;
    const bolt = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.035, 0.03, 16), chrome({ color: 0xaaaaaa }));
    bolt.rotation.x = Math.PI / 2; bolt.position.set(Math.cos(a) * 1.36, Math.sin(a) * 1.36, -0.07); g.add(bolt);
  }
  return g;
}

export { THREE };
