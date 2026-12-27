// É hoje (20 s) - reuses the invite's scenes through a time map - every pixel is a pure function of t (seconds)
const DUR = 20, S = document.getElementById('stage');
const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), mix = (a, b, p) => a + (b - a) * p;
const lin = (t, a, b) => cl((t - a) / (b - a)), io = x => x * x * x * (x * (6 * x - 15) + 10), out = x => 1 - (1 - x) ** 4, inn = x => x * x * x;
// SwiftUI-like spring, value 0 -> 1
function spr(t, r = .62, z = .86) {
  if (t <= 0) return 0; const w = 2 * Math.PI / r;
  if (z >= 1) return 1 - Math.exp(-w * t) * (1 + w * t);
  const d = w * Math.sqrt(1 - z * z); return 1 - Math.exp(-z * w * t) * (Math.cos(d * t) + z * w / d * Math.sin(d * t));
}
const V = (t, v, ...k) => { let p = v; for (const [at, to, r, z] of k) { v += (to - p) * spr(t - at, r, z); p = to; } return v; };
// ---------------------------------------------------------------- images
const cache = new Map(); let use = 0, jobs = [], N = {};
async function img(u) {
  let e = cache.get(u); if (!e) { e = { p: fetch(u).then(r => { if (!r.ok) throw Error(u); return r.blob(); }).then(b => createImageBitmap(b)) }; cache.set(u, e); }
  e.u = ++use; e.b = await e.p; return e.b;
}
function trim() { let px = 0; for (const e of cache.values()) px += e.b ? e.b.width * e.b.height : 0; if (px < 9e7) return; for (const [k, e] of [...cache].sort((a, b) => a[1].u - b[1].u)) { if (px < 6e7) break; if (e.u > use - 60 || !e.b) continue; px -= e.b.width * e.b.height; e.b.close(); cache.delete(k); } }
const pad = (n, k) => String(n).padStart(k, '0');
function draw(cv, u, w, h) { if (cv._u === u) return; cv._u = u; jobs.push(img(u).then(b => { if (cv._u !== u) return; if (cv.width !== (w || b.width) || cv.height !== (h || b.height)) { cv.width = w || b.width; cv.height = h || b.height; } const c = cv.getContext('2d'); c.imageSmoothingQuality = 'high'; c.clearRect(0, 0, cv.width, cv.height); c.drawImage(b, 0, 0, cv.width, cv.height); })); }
function shot(cv, id, sec, size = 'm') { const n = N[id], f = cl(Math.floor(sec * 30 + 1e-3), 0, n - 1); draw(cv, size === 'f' ? `f/${id}/${pad(f + 1, 5)}.jpg` : size === 's' ? `s/${id}/${pad(Math.min(f >> 1, (n >> 1) - 1) + 1, 3)}.jpg` : `m/${id}/${pad(f + 1, 3)}.jpg`); }
// ---------------------------------------------------------------- dom
function el(p, cls = '', css = '', html = '') { const e = document.createElement('div'); e.className = cls; e.style.cssText = css; e.innerHTML = html; p.appendChild(e); return e; }
function cvs(p, cls = 'cv', css = '') { const e = document.createElement('canvas'); e.className = cls; e.style.cssText = css; e.width = e.height = 2; p.appendChild(e); return e; }
const show = (e, v) => { const d = v ? '' : 'none'; if (e.style.display !== d) e.style.display = d; return v; };
function box(e, x, y, w, h, r, o = 1) { const s = e.style; s.width = w + 'px'; s.height = h + 'px'; s.borderRadius = r + 'px'; s.transform = `translate(${x - w / 2}px,${y - h / 2}px)`; s.opacity = o; }
// words that rise out of focus. W = [[text, time, class?], ...]
class Txt {
  constructor(p, y, size, W, o = {}) { this.e = el(p, 'tx ' + (o.cls || ''), `top:${y}px;font-size:${size}px;${o.css || ''}`); this.o = o; this.w = W.map(([s, t, c]) => { const parts = o.letters ? [...s] : [s]; const h = el(this.e, 'w'); return parts.map((q, i) => { const e = document.createElement('span'); e.className = 'w ' + (c || ''); e.textContent = q; h.appendChild(e); return { e, t: t + i * (o.letters || 0) }; }); }).flat(); this.in = Math.min(...this.w.map(q => q.t)) - .12; }
  up(t) {
    const o = this.o, z = o.out ?? 1e9; if (!show(this.e, t >= this.in && t < z + .34)) return;
    const q = io(lin(t, z, z + .32));
    for (const w of this.w) { const a = t - w.t + .07, p = spr(a, o.r || .55, o.z || .84), b = (1 - cl(p)) * (o.blur ?? 16) + q * 16; w.e.style.opacity = cl(a / .17) * (1 - q); w.e.style.transform = `translateY(${(1 - p) * (o.dy ?? .45) - q * (o.oy ?? .3)}em) scale(${mix(o.s0 ?? .92, 1, p) + q * (o.os ?? 0)})`; w.e.style.filter = b > .15 ? `blur(${b.toFixed(2)}px)` : 'none'; }
  }
}
const GOLD = 'background-image:linear-gradient(100deg,#ffe9b8 0%,#ffc35a 35%,#ff8a3d 70%,#ff5a5f 100%)', ROSE = 'linear-gradient(100deg,#ff375f,#ff9500 55%,#ffcc00)';
const st = document.createElement('style'); st.textContent = `.gold{${GOLD}}.rose{background-image:${ROSE}}.gray{color:#86868b}.red{color:#ff3b30}`; document.head.appendChild(st);
// ================================================================ layers
const L = {};
L.light = el(S, 'full', 'background:radial-gradient(1200px 900px at 50% 38%,#fff 0%,#f5f5f7 62%,#ececf0 100%)');
L.dark = el(S, 'full', 'background:#000'); const aura = cvs(L.dark, 'abs', 'width:1480px;height:2500px;left:-200px;top:-290px;filter:blur(90px) saturate(1.7);opacity:.55');
// ---- E: vertical film strip
L.strip = el(S, 'full', 'background:#000'); const strip = [['j1', 14.4, .2, 'A igreja reunida'], ['j2', 16.0, .1], ['w9', 16.8, .4], ['j4', 17.6, .5], ['j3', 18.4, .2]].map(([id, at, s, lb]) => { const c = el(L.strip, 'card'), v = cvs(c); el(c, 'full', 'background:linear-gradient(#0003,#0000 30%,#0000 55%,#0009)'); return { id, at, s, c, v }; });
const stripDim = el(L.strip, 'full', 'background:#000');
const chip = el(S, 'glass abs', 'height:112px;border-radius:56px;overflow:hidden;color:#fff;font-size:56px;font-weight:600;letter-spacing:-.02em;white-space:nowrap'), chT = [['As crianças', 16.0, 382], ['O coral', 16.8, 282], ['O louvor', 17.6, 312], ['A igreja', 18.4, 288]].map(([s, at, w]) => ({ at, w, e: el(chip, 'abs', 'width:100%;text-align:center;line-height:108px', s) }));
const T_noite = [new Txt(S, 720, 132, [['Que ', 14.5], ['noite', 14.68]], { cls: 'sh', css: 'color:#fff', out: 16.02, os: .25 }), new Txt(S, 850, 226, [['incrível.', 14.98, 'grad gold']], { css: 'font-weight:800;letter-spacing:-.045em', out: 16.06, os: .35, s0: 1.35, blur: 34, dy: 0, r: .6 })];
// ---- B: cover flow
L.flow = el(S, 'full', 'perspective:1900px;transform-style:flat'); const flow = ['n5', 'f4', 'a5', 'm3', 'g5', 'g2'].map((id, i) => { const c = el(L.flow, 'card', 'box-shadow:0 60px 120px rgba(0,0,0,.55)'), v = cvs(c, 'cv', 'filter:brightness(1.2) saturate(1.12)'), d = el(c, 'full', 'background:#000'); return { id, i, c, v, d }; });
const T_cant = [new Txt(S, 176, 104, [['Uma ', 5.5], ['cantata', 5.74]], { css: 'color:#fff', out: 8.2 }), new Txt(S, 286, 188, [['gloriosa.', 6.22, 'grad gold']], { css: 'font-weight:800;letter-spacing:-.045em', out: 8.25, letters: .028 })];
// ---- C: sheet + handwriting
L.sheet = el(S, 'full', 'background:#f5f5f7;box-shadow:0 -40px 120px rgba(0,0,0,.35)'); const hw = cvs(L.sheet, 'abs', 'left:0;top:0'); hw.width = 1080; hw.height = 900;
const T_dese = new Txt(L.sheet, 150, 62, [['Eu ', 9.7], ['quero ', 9.84], ['desejar ', 10.05], ['um', 10.62]], { cls: 'gray', css: 'font-weight:600', out: 12.12 }); let HW;
// ---- D: wall
L.wall = el(S, 'full', 'background:#f5f5f7'); const wallIn = el(L.wall, 'abs', 'width:0;height:0'); const WI = 'g1 w1 a5 m3 j4 b3 n5 g7 w9 f4 j2 m1 g5 w2 a9 i2 j1 b4 g4 m5 w3 p1 a1 w8 j3 g6 m4 w4 e2 a6 c1 n3 h1 w7 d2'.split(' ');
const TW = 300, TH = 420, GP = 26, COL = 7, ROW = 7, wall = []; for (let r = 0, k = 0; r < ROW; r++) for (let c = 0; c < COL; c++) { const mid = r === 3 && c === 3, e = el(wallIn, 'card', `width:${TW}px;height:${TH}px;border-radius:42px;background:#ddd`); wall.push({ r, c, e, mid, v: cvs(e), id: r === 3 && c === 2 ? 'g2' : r === 4 && c === 3 ? 'j1' : WI[(k++ * 11 + r * 3) % WI.length] }); }
const wallDim = el(L.wall, 'full', 'background:#000');
const T_todos = [new Txt(S, 640, 116, [['para ', 12.36], ['todos', 12.58]], { cls: 'sh', css: 'z-index:6;color:#fff', out: 14.16, os: .3 }), new Txt(S, 772, 88, [['que ', 12.74], ['estiveram ', 12.86], ['aqui ', 13.08], ['na', 13.26]], { cls: 'sh', css: 'z-index:6;color:#fff;font-weight:600', out: 14.16, os: .3 })];
const pin = el(S, 'abs', 'width:120px;height:150px;z-index:6', `<svg viewBox="0 0 120 150" width="120" height="150"><defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#ff5a5f"/><stop offset="1" stop-color="#ff3b30"/></linearGradient></defs><path d="M60 4C29 4 6 27 6 57c0 38 54 88 54 88s54-50 54-88C114 27 91 4 60 4z" fill="url(#g)"/><circle cx="60" cy="57" r="21" fill="#fff"/></svg>`);
const logoW = el(S, 'abs', 'width:900px;height:159px;z-index:6;background:url(img/logo_filadelfia.png) center/contain no-repeat;filter:drop-shadow(0 6px 30px #0008)');
// ---- F: preaching, lyrics
L.msg = el(S, 'full lyr', 'background:#0b0a0c;overflow:hidden'); const mbg = cvs(L.msg, 'abs', 'width:1500px;height:2400px;left:-210px;top:-240px;filter:blur(80px) saturate(1.5) brightness(.5)');
const mc = el(L.msg, 'card', 'box-shadow:0 50px 130px rgba(0,0,0,.55)'), mv = [cvs(mc), cvs(mc)], mg = el(mc, 'full', 'background:linear-gradient(#0000 45%,#000b)'), MS = [['q4', 19.0, .5], ['q1', 20.02, 1.15], ['q3', 21.78, .1], ['k1', 22.62, .923], ['j5', 25.02, .2]];
const mh = el(L.msg, 'abs', 'left:84px;top:118px;color:#fff;font-size:44px;font-weight:600;letter-spacing:-.015em;opacity:.9', 'A mensagem da noite'), mwv = cvs(L.msg, 'abs', 'left:876px;top:112px'); mwv.width = 120; mwv.height = 64;
const LY = [[[['Entregue ', 20.2, 20.62], ['a ', 20.62, 20.7], ['tua ', 20.7, 20.84], ['vida', 20.84, 21.16]], 21.95], [[['a ', 21.16, 21.4], ['Ele.', 21.4, 21.75]], 21.95], [[['Deixa ', 22.76, 22.96], ['Jesus ', 22.96, 23.38], ['nascer', 23.38, 23.78]], 99], [[['na ', 23.78, 23.94], ['tua ', 23.94, 24.1], ['vida ', 24.1, 24.32], ['hoje.', 24.32, 24.75]], 99]].map(([W, off], i) => { const e = el(L.msg, 'abs', 'left:84px;font-size:104px;font-weight:700;letter-spacing:-.035em;line-height:1.1;white-space:nowrap;transform-origin:0 50%'); return { e, i, off, w: W.map(([s, a, b]) => { const q = document.createElement('span'); q.className = 'w'; q.textContent = s; q.style.cssText = 'background-clip:text;-webkit-background-clip:text;color:transparent;padding:.06em 0 .16em;margin:-.06em 0 -.16em'; e.appendChild(q); return { e: q, a, b }; }) }; });
// ---- G: calendar
L.cal = el(S, 'full'); const cal = el(L.cal, 'abs', 'width:940px;height:960px;border-radius:76px;background:#fff;box-shadow:0 50px 120px rgba(0,0,0,.13),0 4px 18px rgba(0,0,0,.05);transform-origin:0 0');
el(cal, 'abs', 'left:66px;top:58px;font-size:84px;letter-spacing:-.035em', 'Dezembro'); el(cal, 'abs', 'right:66px;left:auto;top:58px;font-size:84px;font-weight:400;color:#86868b', '2026');
const cx = c => 66 + 57.7 + c * 115.4, cy = r => 330 + r * 118; 'DSTQQSS'.split('').forEach((d, i) => el(cal, 'abs', `left:${cx(i) - 50}px;top:206px;width:100px;text-align:center;font-size:34px;font-weight:600;color:${i ? '#86868b' : '#ff3b30'}`, d));
const dot27 = el(cal, 'abs', 'width:108px;height:108px;border-radius:54px;background:#ff3b30'), days = []; for (let d = 1; d <= 31; d++) { const k = d + 1, c = k % 7, r = k / 7 | 0; days.push({ d, c, r, e: el(cal, 'abs', `left:${cx(c) - 57}px;top:${cy(r) - 30}px;width:114px;height:60px;line-height:60px;text-align:center;font-size:52px;font-weight:500;letter-spacing:-.02em`, d) }); }
const ico = el(S, 'abs', 'background:#fff;overflow:hidden;transform-origin:0 0'), icoIn = el(ico, 'abs', 'width:640px;height:640px;transform-origin:0 0;text-align:center', '<div style="position:absolute;top:64px;width:640px;font-size:92px;font-weight:700;color:#ff3b30;letter-spacing:.02em">DOM</div>'), icoRed = el(ico, 'full', 'background:#ff3b30'), ico27 = el(ico, 'full', 'color:#fff;display:flex;align-items:center;justify-content:center;font-weight:600;letter-spacing:-.05em;line-height:1', '27');
const T_dom = [new Txt(S, 262, 172, [['Domingo ', 26.66]], { out: 29.62, css: 'font-weight:800;letter-spacing:-.045em' }), new Txt(S, 262 + 172, 100, [['agora, ', 27.4, 'gray'], ['dia ', 27.9], ['27', 28.12, 'red']], { out: 29.62 }), new Txt(S, 1462, 176, [['É ', 28.78], ['hoje.', 28.9, 'grad rose']], { out: 29.62, css: 'font-weight:800;letter-spacing:-.045em' })];
// ---- I: text as a window
L.win = el(S, 'full', 'background:#000'); const wv = cvs(L.win), wm = document.createElement('canvas'), wsrc = document.createElement('canvas');
const T_vai = [new Txt(L.win, 560, 92, [['Vai ', 32.34], ['ser ', 32.5], ['uma', 32.64]], { css: 'color:#fff;font-weight:600', out: 33.92 }), new Txt(L.win, 1262, 92, [['também.', 33.66]], { css: 'color:#fff;font-weight:600', out: 33.96 })];
// ---- pastor (shared element that lives through every scene)
const P = el(S, 'card'), pcam = el(P, 'cam'), pbg = cvs(pcam), pbl = cvs(pcam), pdk = el(pcam, 'full', 'background:linear-gradient(#0008,#0002 40%,#0000 60%)'), mid = el(pcam, 'full'), pfg = cvs(pcam), plo = el(P, 'full', 'background:linear-gradient(#0000 44%,#0009 72%,#000d)'), isl = el(P, 'full', 'background:#000'), islL = el(isl, 'abs', 'width:330px;height:58px;background:url(img/logo_filadelfia.png) center/contain no-repeat'), islW = cvs(isl, 'abs'); islW.width = 120; islW.height = 64;
const fam = [['w1', 292, 640, -9, 30.86], ['b3', 806, 610, 8, 30.96], ['w2', 172, 1010, -5, 31.06], ['b4', 922, 1000, 6, 31.16]].map(([id, x, y, a, at]) => { const c = el(mid, 'card', 'box-shadow:0 30px 90px rgba(0,0,0,.5);border:7px solid #fff'); return { id, x, y, a, at, c, v: cvs(c, 'cv', 'transform:scale(1.7);transform-origin:50% 88%') }; });
const T_mid = [new Txt(mid, 318, 112, [['que ', 3.07], ['Natal', 3.27]], { cls: 'sh', css: 'color:#fff;font-weight:600', out: 5.28 }), new Txt(mid, 432, 169, [['maravilhoso!', 3.5]], { css: 'color:#fff;font-weight:800;letter-spacing:-.04em', letters: .03, out: 5.3, dy: .6 }),
  new Txt(mid, 250, 96, [['Eu ', 30.02], ['quero ', 30.16], ['ver', 30.38]], { cls: 'sh', css: 'color:#fff;font-weight:600', out: 30.8 }), new Txt(mid, 300, 400, [['você', 30.6]], { css: 'color:#fff;font-weight:800;letter-spacing:-.055em', out: 30.92, letters: .02, os: -.2 })];
const T_top = [new Txt(S, 190, 112, [['Olá, ', 1.36], ['meus ', 2.05], ['irmãos.', 2.32]], { out: 2.86 }), new Txt(S, 1330, 150, [['e ', 30.74], ['sua ', 30.86], ['família', 30.98, 'grad gold']], { cls: '', css: 'color:#fff;font-weight:800;letter-spacing:-.04em', out: 32.16 }), new Txt(S, 1494, 120, [['aqui.', 31.24]], { cls: 'sh', css: 'color:#fff;font-weight:600', out: 32.16 }),
  new Txt(S, 1330, 150, [['Deus ', 34.58], ['abençoe', 34.84]], { cls: 'sh', css: 'color:#fff;font-weight:800;letter-spacing:-.04em', out: 35.86 }), new Txt(S, 1492, 150, [['a ', 35.34], ['todos.', 35.5, 'grad gold']], { css: 'color:#fff;font-weight:800;letter-spacing:-.04em', out: 35.88 })];
// ---- K: end card
const T_end = [new Txt(S, 690, 250, [['É ', 36.42], ['hoje.', 36.58, 'grad rose']], { css: 'font-weight:800;letter-spacing:-.05em', s0: 1.25, dy: .2 }), new Txt(S, 978, 82, [['Domingo, ', 36.86], ['27 de ', 36.98], ['dezembro', 37.08]], { css: 'font-weight:700;letter-spacing:-.035em' }), new Txt(S, 1110, 56, [['Você e sua família ', 37.24], ['são', 37.36]], { cls: 'gray', css: 'font-weight:500;letter-spacing:-.02em' }), new Txt(S, 1178, 56, [['nossos ', 37.44], ['convidados.', 37.52]], { cls: 'gray', css: 'font-weight:500;letter-spacing:-.02em' })];
const btn = el(S, 'abs', 'overflow:hidden;color:#fff;font-size:58px;font-weight:600;letter-spacing:-.02em'), bA = el(btn, 'full', 'display:flex;align-items:center;justify-content:center', 'Eu vou'), bB = el(btn, 'full', 'display:flex;align-items:center;justify-content:center;gap:22px;white-space:nowrap', '<svg width="58" height="58" viewBox="0 0 58 58"><path id="ck" d="M9 31l14 14 27-31" fill="none" stroke="#fff" stroke-width="8" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="62"/></svg>Vejo você lá'), tap = el(S, 'abs', 'width:120px;height:120px;border-radius:60px;background:rgba(29,29,31,.28);box-shadow:0 0 0 2px #fff6'), ck = btn.querySelector('#ck');
// ================================================================ helpers for drawing
function wave(cv, t, a, col) { const c = cv.getContext('2d'); c.clearRect(0, 0, 120, 64); const g = c.createLinearGradient(0, 0, 120, 0); col.forEach((q, i) => g.addColorStop(i / (col.length - 1), q)); c.fillStyle = g; for (let i = 0; i < 7; i++) { const h = 9 + a * 46 * Math.abs(Math.sin(t * (5.1 + i * 1.3) + i * 1.9) * Math.cos(t * 2.3 + i)); c.beginPath(); c.roundRect(3 + i * 17, 32 - h / 2, 9, h, 4.5); c.fill(); } }
function hand(t) {
  const c = hw.getContext('2d'); c.clearRect(0, 0, 1080, 900); const k = .53, W = [['Feliz', 10.72, 11.36, 38, 92], ['Natal', 11.02, 11.74, 168, 372]];
  const g = c.createLinearGradient(80, 0, 1010, 520); [['#ff2d55', 0], ['#ff5e3a', .3], ['#ff9500', .52], ['#ffb800', .68], ['#34c759', 1]].forEach(([a, b]) => g.addColorStop(b, a)); c.strokeStyle = c.fillStyle = g; c.lineCap = c.lineJoin = 'round'; c.lineWidth = 27;
  for (const [w, a, b, ox, oy] of W) { const st = HW[w], tot = st.reduce((q, s) => q + s.length, 0); let n = tot * io(lin(t, a, b)) ; if (t < a) continue; for (const s of st) { if (n <= 0) break; const m = Math.min(s.length, Math.ceil(n)); c.beginPath(); c.moveTo(ox + s[0][0] * k, oy + s[0][1] * k); for (let i = 1; i < m; i++) c.lineTo(ox + s[i][0] * k, oy + s[i][1] * k); c.stroke(); n -= s.length; } }
  const d = spr(t - 11.36, .4, .6); if (d > 0) { c.beginPath(); c.arc(38 + 1127 * k, 92 + 456 * k, 20 * d, 0, 7); c.fill(); }
}
// ================================================================ timeline
const src = t => t < 9.6 ? t + 4.91 : t < 20 ? t + 2.63 : t - 9.0;                          // output time -> pastor clip time
function scene(t) {
  // ---------- pastor geometry
  let x = 540, y = 960, w, h, r, o = 1, z = 1, fx = .5, fy = .36, cine = 0, on = true;
  if (t < 9.45) {
    w = V(t, 60, [-.06, 600, .5, .74], [.72, 880, .62, .82], [2.92, 1080, .62, .95], [5.34, 300, .6, .88], [7.3, 0, .4, 1]); h = V(t, 60, [-.06, 136, .5, .8], [.72, 1330, .66, .84], [2.92, 1920, .62, .95], [5.34, 430, .6, .88], [7.3, 0, .4, 1]);
    x = V(t, 540, [5.34, 868, .6, .88]); y = V(t, 960, [.72, 1070, .66, .84], [2.92, 960, .62, .95], [5.34, 1560, .6, .88]); r = V(t, 68, [.72, 92, .5, 1], [2.92, 0, .8, 1], [5.34, 64, .5, 1]); z = V(t, 1.16, [.72, 1.0, .9, 1]) + .06 * io(lin(t, 3, 5.4)); cine = io(lin(t, 3.0, 3.75)); on = w > 4; fy = V(t, .36, [5.34, .25, .6, 1]);
  } else if (t < 14.4) {
    const k = spr(t - 12.14, .95, 1), s = mix(2.6, 1, k); w = mix(780, TW, k); h = mix(1040, TH, k); y = mix(1330, 960, k); r = mix(84, 42, k); on = t > 9.3; z = 1.02; cine = .55; fy = .3; y += 2000 * (1 - spr(t - 9.42, .72, .92)); o = 1 - io(lin(t, 12.42, 12.8)); on = on && t < 12.82;
  } else {
    w = V(t, 760, [29.92, 1080, .62, .92], [32.12, 460, .55, 1]); h = V(t, 1200, [29.92, 1920, .62, .92], [32.12, 800, .55, 1]); y = V(t, 2700, [29.8, 960, .66, .92]); r = V(t, 100, [30.05, 0, .7, 1], [32.1, 100, .3, 1]); o = 1 - io(lin(t, 32.2, 32.44)); cine = 1; z = 1.02 + .05 * io(lin(t, 30, 32.4)); on = t > 29.76 && t < 32.45;
    if (t > 34) { on = t > 34.36; const a = spr(t - 34.36, .6, .95); w = mix(300, 1080, a); h = mix(480, 1920, a); r = mix(150, 0, a); y = 960; o = cl((t - 34.36) / .09); z = 1.14 - .1 * out(lin(t, 34.36, 36)); w = V(t, w, [35.92, 600, .62, .84]) ; if (t > 35.92) { w = V(t, 1080, [35.92, 640, .62, .84]); h = V(t, 1920, [35.92, 156, .58, .9]); y = V(t, 960, [35.92, 1640, .66, .86]); r = V(t, 0, [35.9, 78, .4, 1]); } }
  }
  if (show(P, on)) {
    w = Math.max(w, 1); h = Math.max(h, 1); box(P, x, y, w, h, Math.min(r, w / 2, h / 2), o); const k = Math.max(w / 1080, h / 1920) * z; pcam.style.transform = `translate(${cl(w / 2 - 1080 * k * fx, w - 1080 * k, 0)}px,${cl(h * (h / w > 1.6 ? fy : .5) - 1920 * k * fy, h - 1920 * k, 0)}px) scale(${k})`;
    P.style.boxShadow = t > .6 && w < 1000 ? '0 50px 110px rgba(0,0,0,.22)' : 'none'; P.style.zIndex = t > 5.3 && t < 7.8 ? 5 : 'auto'; P.style.outline = t > 5.4 && t < 7.8 ? '5px solid rgba(255,255,255,.9)' : 'none';
    const n = cl(Math.round((src(t) - 5.9) * 30), 0, 646) + 1, f = pad(n, 5), vis = t > .7 && t < 36.5;
    if (vis) { draw(pbg, `p/${f}.jpg`); show(pbl, cine > 0); pbl.style.opacity = cine; if (cine > 0) { draw(pbl, `b/${f}.jpg`); const key = 'fg' + n; if (pfg._u !== key) { pfg._u = key; jobs.push(Promise.all([img(`p/${f}.jpg`), img(`a/${f}.png`)]).then(([p, a]) => { if (pfg._u !== key) return; pfg.width = 1080; pfg.height = 1920; const c = pfg.getContext('2d'); c.imageSmoothingQuality = 'high'; c.drawImage(a, 0, 0, 1080, 1920); c.globalCompositeOperation = 'source-in'; c.drawImage(p, 0, 0); })); } } show(pfg, cine > 0); }
    pdk.style.opacity = cine * (t > 9.4 && t < 14.4 ? .3 : 1); plo.style.opacity = t > 30 && t < 33 ? io(lin(t, 30.5, 31)) : t > 34 ? .95 * io(lin(t, 34.5, 34.9)) : 0;
    const io_ = t < 2 ? 1 - io(lin(t, .72, 1.0)) : t > 35.9 ? io(lin(t, 35.96, 36.22)) : 0; if (show(isl, io_ > 0)) { isl.style.opacity = io_; const a = t < 2 ? cl((t - .08) / .2) * (1 - lin(t, .68, .84)) : lin(t, 36.2, 36.45); islL.style.width = t < 2 ? '330px' : '500px'; islL.style.height = t < 2 ? '58px' : '88px'; islL.style.transform = `translate(${w / 2 - 250}px,${h / 2 - (t < 2 ? 31 : 48)}px)`; islL.style.opacity = a; islW.style.transform = `translate(${w / 2 + 130}px,${h / 2 - 32}px)`; islW.style.opacity = t < 2 ? a : 0; wave(islW, t, 1, ['#ffcc00', '#ff9500', '#ff375f']); }
    for (const c of fam) if (show(c.c, t > c.at - .02 && t < 32.6)) { const p = spr(t - c.at, .6, .74); box(c.c, mix(540, c.x, p), mix(900, c.y, p), 372, 520, 58); c.c.style.transform += ` rotate(${c.a * p}deg) scale(${mix(.3, 1, p)})`; c.c.style.transformOrigin = '50% 50%'; shot(c.v, c.id, t - c.at + .3); }
  }
  T_mid.forEach(q => q.up(t)); T_top.forEach(q => q.up(t));
  // ---------- backgrounds
  show(L.dark, t > 5.2 && t < 9.7);
  // ---------- B cover flow
  if (show(L.flow, t > 5.3 && t < 10.1)) {
    const pos = V(t, -1.6, [5.3, 0, .7, .92], [6.0, 1, .62, .88], [6.6, 2, .62, .88], [7.2, 3, .62, .88], [7.8, 4, .62, .88], [8.34, 5, .62, .9]), big = spr(t - 8.42, .72, .94), back = spr(t - 9.42, .8, 1);
    for (const c of flow) { const d = c.i - pos, a = Math.abs(d); if (!show(c.c, a < 2.6)) continue; const e = c.i === 5 ? big : 0, X = 540 + Math.sign(d) * (Math.min(a, 1) * 520 + Math.max(0, a - 1) * 250), W = mix(640, 1080, e), H = mix(1040, 1920, e), sc = mix(1, .9, back) * (1 + .05 * lin(t, 8.4, 10) * e); box(c.c, X, mix(1080, 960, e), W, H, mix(66, back * 80, e)); c.c.style.transformOrigin = '50% 50%'; c.c.style.zIndex = 100 - Math.round(a * 10); c.c.style.transform += ` translateZ(${-Math.min(a, 2) * 330}px) rotateY(${cl(-d, -1, 1) * 42}deg) scale(${sc})`; c.d.style.opacity = cl(a * .38) + back * .45; shot(c.v, c.id, .3 + (t - 5.4 - c.i * .3) * .8, e > .02 ? 'f' : 'm'); }
    const n = cl(Math.round(pos), 0, 5); shot(aura, flow[n].id, .8, 's'); aura.style.opacity = .55 * lin(t, 5.4, 6);
  }
  T_cant.forEach(q => q.up(t));
  // ---------- C sheet
  if (show(L.sheet, t > 9.4 && t < 12.9)) { const p = spr(t - 9.42, .72, .96); L.sheet.style.transform = `translateY(${1960 * (1 - p)}px)`; L.sheet.style.borderRadius = `${90 * (1 - p) + 0}px`; T_dese.up(t); hand(t); const q = io(lin(t, 12.12, 12.4)); hw.style.opacity = 1 - q; hw.style.transform = `translateY(${-60 * q}px) scale(${1 - .1 * q})`; hw.style.filter = q > 0 ? `blur(${14 * q}px)` : 'none'; }
  // ---------- D wall
  if (show(L.wall, t > 12.12 && t < 14.62)) {
    const k = spr(t - 12.14, .95, 1), dive = inn(lin(t, 14.02, 14.46)), s = mix(2.6, 1, k) * mix(1, 7.5, dive), py = mix(1330, 960, k); wallIn.style.transform = `translate(540px,${py}px) scale(${s}) translate(${0}px,${-(TH + GP) * dive * 1.0}px)`;
    for (const q of wall) { const dc = q.c - 3, dr = q.r - 3, far = Math.hypot(dc, dr), dy = q.c === 3 ? 0 : (q.c % 2 ? 1 : -1) * 26 * (t - 12.2) + (q.c % 2 ? 0 : 60), X = dc * (TW + GP), Y = dr * (TH + GP) + dy; q.e.style.transform = `translate(${X - TW / 2}px,${Y - TH / 2}px) scale(${mix(.6, 1, spr(t - 12.14 - far * .035, .6, .85))})`; q.e.style.transformOrigin = '50% 50%'; q.e.style.opacity = q.mid ? (t > 12.4 ? 1 : 0) : cl((t - 12.16 - far * .03) / .2); if (!q.mid) shot(q.v, q.id, .4 + (t - 12.1), dive > .05 && q.id === 'j1' ? 'm' : 's'); else { draw(q.v, `p/${pad(cl(Math.round((src(t) - 5.9) * 30), 0, 646) + 1, 5)}.jpg`, 540, 960); q.v.style.objectPosition = '50% 38%'; } }
    L.wall.style.background = t < 12.42 ? 'transparent' : '#f5f5f7'; wallDim.style.opacity = .56 * io(lin(t, 12.3, 12.75)) * (1 - lin(t, 14.05, 14.3)); L.wall.style.opacity = 1 - lin(t, 14.42, 14.5);
  }
  T_todos.forEach(q => q.up(t));
  if (show(pin, t > 13.2 && t < 14.5)) { const p = spr(t - 13.24, .5, .62), q = io(lin(t, 14.14, 14.4)); pin.style.transform = `translate(480px,${mix(200, 455, p)}px) scale(${1 + q})`; pin.style.opacity = cl((t - 13.24) / .1) * (1 - q); pin.style.filter = q ? `blur(${q * 14}px)` : 'none'; }
  if (show(logoW, t > 13.3 && t < 14.5)) { const p = spr(t - 13.34, .6, .86), q = io(lin(t, 14.14, 14.4)); logoW.style.transform = `translate(90px,${906 + 60 * (1 - p)}px) scale(${mix(.86, 1, p) + q * .35})`; logoW.style.opacity = cl((t - 13.34) / .16) * (1 - q); const b = 16 * (1 - cl(p)) + 14 * q; logoW.style.filter = b > .2 ? `blur(${b}px)` : 'drop-shadow(0 6px 30px #0008)'; }
  // ---------- E strip
  if (show(L.strip, t > 14.38 && t < 19.5)) {
    let pos = 0; strip.forEach((c, i) => { if (i) pos += spr(t - c.at + .12, .56, .93); }); const mv = [0, 1, 2, 3, 4].reduce((a, i) => { const at = strip[i].at - .12, d = t - at; return i && d > 0 ? Math.max(a, Math.sin(Math.PI * cl(d / .5))) : a; }, 0), sc = 1 - .075 * mv;
    strip.forEach((c, i) => { const d = i - pos; if (!show(c.c, Math.abs(d) < 1.15)) return; box(c.c, 540, 960 + d * (1920 * sc + 44), 1080 * sc, 1920 * sc, 86 * mv); c.v.style.transform = `scale(${1.04 + .035 * (t - c.at) + (i ? 0 : .5 * (1 - spr(t - 14.4, 1.1, 1)))})`; shot(c.v, c.id, c.s + (t - c.at + .2), 'f'); }); stripDim.style.opacity = .42 * io(lin(t, 14.42, 14.7)) * (1 - io(lin(t, 15.98, 16.3)));
    L.strip.style.opacity = 1;
  }
  T_noite.forEach(q => q.up(t));
  if (show(chip, t > 15.95 && t < 19.4)) { const p = spr(t - 16.0, .5, .78), q = io(lin(t, 18.96, 19.2)); let W = 382, k = 0; chT.forEach((c, i) => { if (i) { const f = spr(t - c.at, .45, .86); W += (c.w - chT[i - 1].w) * f; k += f; } }); chip.style.width = W + 'px'; chip.style.transform = `translate(${540 - W / 2}px,${mix(1700, 1530, p)}px) scale(${mix(.7, 1, p)})`; chip.style.opacity = cl((t - 16.0) / .12) * (1 - q); chT.forEach((c, i) => { const d = i - k; c.e.style.transform = `translateY(${d * 92}px)`; c.e.style.opacity = cl(1 - Math.abs(d) * 1.5); c.e.style.filter = Math.abs(d) > .02 ? `blur(${Math.abs(d) * 9}px)` : 'none'; }); }
  // ---------- F preaching
  if (show(L.msg, t > 19.0 && t < 27.2)) {
    const inp = spr(t - 19.06, .74, .94), full = spr(t - 24.98, .8, .96), sh = spr(t - 26.3, .72, .9), bgx = io(lin(t, 26.26, 26.62));
    L.msg.style.background = `rgba(11,10,12,${(1 - bgx)})`; L.msg.style.transform = 'none'; L.msg.style.zIndex = t > 26.2 ? 3 : 'auto'; mbg.style.opacity = (1 - bgx); const k = MS.findLastIndex(m => t >= m[1]), a = MS[Math.max(k, 0)], b = MS[k - 1], xf = b ? io(lin(t, a[1], a[1] + .3)) : 1;
    shot(mv[0], (xf < 1 ? b : a)[0], (xf < 1 ? b : a)[2] + t - (xf < 1 ? b : a)[1], 'f'); show(mv[1], xf < 1); if (xf < 1) { shot(mv[1], a[0], a[2] + t - a[1], 'f'); mv[1].style.opacity = xf; mv[1].style.transform = `scale(${mix(1.14, 1, out(xf))})`; } mv[0].style.transform = `scale(${xf < 1 ? mix(1, 1.1, xf) : 1})`;
    shot(mbg, a[0], a[2] + t - a[1], 's');
    let W = mix(912, 1080, full), H = mix(1120, 1920, full), Y = mix(790, 960, full), X = 540, R = mix(76, 0, full); const ty = 1920 * (1 - inp); // ends inside the 25th
    if (t > 26.3) { const gx = 540 - 470 + cx(5), gy = 1010 - 480 + cy(3) + 90; W = V(t, 1080, [26.3, 100, .66, .9]); H = V(t, 1920, [26.3, 100, .66, .9]); X = V(t, 540, [26.3, gx, .66, .9]); Y = V(t, 960, [26.3, gy, .66, .9]); R = mix(0, 50, cl(sh * 1.2)); }
    box(mc, X, Y + ty * .55, W, H, Math.min(R, W / 2)); mc.style.opacity = t > 27.05 ? 0 : 1; if (t > 26.9) mc.style.opacity = 1 - lin(t, 26.98, 27.14); mg.style.opacity = 0; mv[0].style.objectPosition = `50% ${full > .5 ? 50 : 44}%`;
    if (t < 19.4) { L.msg.style.transform = `translateY(${ty}px)`; L.msg.style.borderRadius = `${90 * (1 - inp)}px`; box(mc, X, Y, W, H, R); } else L.msg.style.borderRadius = 0;
    mh.style.opacity = 0 * lin(t, 19.3, 19.6) * (1 - lin(t, 24.9, 25.2)); mwv.style.opacity = mh.style.opacity; wave(mwv, t, t > 20.1 && t < 21.8 || t > 22.7 && t < 24.8 ? 1 : .25, ['#fff', '#fff']);
    const sc = V(t, 0, [22.2, 2, .7, .92]), ox = lin(t, 26.0, 26.26);
    if (t < 26) for (const l of LY) { const act = l.i < 2 ? t < 22.2 : t >= 22.2, dy = (l.i - sc) * 122, vis = l.i - sc; l.e.style.transform = `translateY(${mix(1420, 1560, full) + dy + (l.i - sc > 1.5 ? 24 : 0) + (1 - spr(t - 19.35 - l.i * .06, .7, .9)) * 180}px) scale(${act ? 1 : .94})`; const f = act ? 1 : .34; l.e.style.opacity = (vis < -.08 ? cl(1 + (vis + .08) * 2.8) : 1) * (1 - ox) * lin(t, 19.4, 19.7) * (vis > 1.5 ? .55 * (1 - full) : 1); l.e.style.filter = act ? 'none' : 'blur(3px)'; for (const q of l.w) { const p = lin(t, q.a - .05, q.b), g = p * 130 - 15; q.e.style.backgroundImage = `linear-gradient(90deg,rgba(255,255,255,1) ${g - 15}%,rgba(255,255,255,.34) ${g + 15}%)`; q.e.style.transform = `translateY(${-7 * io(p)}px)`; } }
  }
  // ---------- G calendar
  if (show(L.cal, t > 26.2 && t < 29.4)) {
    const g = spr(t - 28.5, .8, 1), a = spr(t - 26.3, .7, .9), Q = cx(0), R = cy(4), s = mix(mix(1.7, 1, a), 2.6, g); cal.style.transform = `translate(${mix(70, 540 - Q * 2.6, g) + (1 - a) * -329}px,${mix(620, 1010 - R * 2.6, g) + (1 - a) * -330}px) scale(${s})`; cal.style.opacity = lin(t, 26.3, 26.5) * (1 - io(lin(t, 28.5, 28.72))); cal.style.filter = g > .02 ? `blur(${g * 10}px)` : 'none';
    const pop = spr(t - 28.1, .42, .55); dot27.style.transform = `translate(${cx(0) - 54}px,${cy(4) - 54}px) scale(${pop})`; dot27.style.opacity = t < 28.1 || t > 28.5 ? 0 : 1;
    for (const d of days) { const p = spr(t - 26.42 - (d.r * 7 + d.c) * .008, .5, .85), past = io(lin(t, 27.36 + d.d * .012, 27.56 + d.d * .012)); d.e.style.opacity = cl(p) * (d.d < 27 ? mix(1, .28, past) : d.d > 27 ? mix(1, .6, past) : 1) * (d.d === 25 && t < 27.0 ? 0 : 1); d.e.style.transform = `translateY(${(1 - p) * 30}px) scale(${d.d === 27 ? 1 + .12 * pop : 1})`; d.e.style.color = d.d === 27 && t > 28.14 ? '#fff' : '#1d1d1f'; if (d.d === 27) d.e.style.opacity = t > 28.5 ? 0 : 1; }
  }
  T_dom.forEach(q => q.up(t));
  // icon: born from the red circle, comes back on the end card
  if (show(ico, t > 28.5 && t < 30.3 || t > 36.1)) {
    let W, X = 540, Y, R; if (t < 31) { const a = spr(t - 28.5, .72, .8), e = spr(t - 29.7, .6, 1); W = mix(121, 640, a) * mix(1, .4, e); X = mix(70 + cx(0), 540, a); Y = mix(620 + cy(4), 1070, a) - 1500 * e; icoRed.style.opacity = 1 - io(lin(t, 28.56, 28.82)); const g = io(lin(t, 28.54, 28.8)); ico27.style.color = `rgb(${mix(255, 29, g)},${mix(255, 29, g)},${mix(255, 31, g)})`; ico27.style.fontSize = W * mix(.45, .67, cl(a)) + 'px'; ico27.style.paddingTop = W * .16 * cl(a) + 'px'; R = mix(.5, .235, cl(a)); } else { const a = spr(t - 36.18, .6, .7); W = 340 * a; Y = 460 + 60 * (1 - a); icoRed.style.opacity = 0; ico27.style.color = '#1d1d1f'; ico27.style.fontSize = W * .67 + 'px'; ico27.style.paddingTop = W * .16 + 'px'; R = .235; }
    box(ico, X, Y, W, W, W * R); ico.style.boxShadow = `0 ${W * .08}px ${W * .2}px rgba(0,0,0,.16),0 2px 10px rgba(0,0,0,.05)`; icoIn.style.transform = `scale(${W / 640})`;
  }
  // ---------- I window text
  if (show(L.win, t > 32.08 && t < 34.37)) {
    const n = N.j2, f = cl(Math.floor((t - 31.9) * 30 + 1e-3) + 1, 1, N.w9), u = `f/w9/${pad(f, 5)}.jpg`; L.win.style.opacity = lin(t, 32.08, 32.12); 
    jobs.push(img(u).then(b => { wv.width = 1080; wv.height = 1920; const c = wv.getContext('2d'), a1 = t - 32.74, a2 = t - 32.94, zz = inn(lin(t, 33.86, 34.36)), s = 1 + zz * 30; c.save(); if (zz < 1) { c.letterSpacing = '-18px'; c.font = '800 408px D'; const ax = 531 - c.measureText('noite').width / 2 + c.measureText('no').width + c.measureText('i').width / 2 + 16, ay = 870, pz = io(cl(zz * 3)); c.translate(mix(ax, 540, pz), mix(ay, 960, pz)); c.scale(s, s); c.translate(-ax, -ay); c.textAlign = 'center'; c.fillStyle = '#fff'; const p1 = spr(a1, .6, .84), p2 = spr(a2, .6, .84); c.letterSpacing = '-18px'; c.font = '800 408px D'; c.globalAlpha = cl(a1 / .16); c.fillText('noite', 531, 978 + 80 * (1 - p1)); c.letterSpacing = '-7px'; c.font = '800 181px D'; c.globalAlpha = cl(a2 / .16); c.fillText('maravilhosa', 537, 1190 + 60 * (1 - p2)); } else c.fillRect(0, 0, 1080, 1920); c.restore(); c.globalAlpha = 1; c.globalCompositeOperation = 'source-in'; const ld = io(lin(t, 33.86, 34.36)), q = mix(1.42 - .3 * out(lin(t, 32.6, 34.6)), 1.04, ld); c.drawImage(b, 540 - 540 * q, 960 - mix(1060, 960, ld) * q, 1080 * q, 1920 * q); const gz = 1 - io(lin(t, 33.95, 34.4)); if (gz > 0) { const g = c.createLinearGradient(60, 700, 1020, 1200); g.addColorStop(0, `rgba(255,214,140,${.72 * gz})`); g.addColorStop(.5, `rgba(255,150,70,${.62 * gz})`); g.addColorStop(1, `rgba(255,70,90,${.66 * gz})`); c.globalCompositeOperation = 'source-atop'; c.fillStyle = g; c.fillRect(0, 0, 1080, 1920); } c.globalCompositeOperation = 'source-over'; }));
    T_vai.forEach(q => q.up(t));
  }
  // ---------- K end
  T_end.forEach(q => q.up(t));
  if (show(btn, t > 37.48)) { const a = spr(t - 37.53, .6, .76), press = Math.sin(Math.PI * lin(t, 38.44, 38.72)), k = spr(t - 38.58, .55, .78); box(btn, 540, 1360 + 40 * (1 - a), mix(400, 600, k), 132, 66, cl((t - 37.53) / .14)); btn.style.transform += ` scale(${mix(.7, 1, a) * (1 - .07 * press)})`; btn.style.transformOrigin = '50% 50%'; const c = io(cl(k)); btn.style.background = `rgb(${mix(0, 52, c)},${mix(113, 199, c)},${mix(227, 89, c)})`; bA.style.opacity = 1 - lin(t, 38.58, 38.68); bB.style.opacity = lin(t, 38.66, 38.82); ck.style.strokeDashoffset = 62 * (1 - out(lin(t, 38.72, 39.08))); }
  if (show(tap, t > 38.03 && t < 39.08)) { const a = spr(t - 38.03, .5, 1), pr = Math.sin(Math.PI * lin(t, 38.44, 38.72)), q = lin(t, 38.78, 38.98); tap.style.transform = `translate(${mix(760, 520, a)}px,${mix(1640, 1322, a)}px) scale(${1 - .22 * pr + .4 * q})`; tap.style.opacity = a * (1 - q); }
}
// ================================================================ new: opening + montage
const lyr = document.createElement('style'); lyr.textContent = '.lyr>.abs{visibility:hidden}.lyr>canvas.abs:nth-child(1){visibility:hidden}'; document.head.appendChild(lyr);
const A = el(S, 'full', 'z-index:50;overflow:hidden'), Abk = el(A, 'full', 'background:#000'), Av = cvs(A), Ag = el(A, 'full', 'background:linear-gradient(#0005,#0000 26%,#0000 46%,#000a 70%,#000d)'), Aw = cvs(A);
const T_op = [new Txt(A, 1170, 116, [['Deixa ', .27], ['Jesus ', .47], ['nascer', .89]], { cls: 'sh', css: 'color:#fff', out: 2.24, dy: .5 }), new Txt(A, 1294, 116, [['na ', 1.29], ['tua ', 1.45], ['vida', 1.61]], { cls: 'sh', css: 'color:#fff', out: 2.24, dy: .5 })];
function open(t) {
  if (!show(A, t < 3.56)) return; const bg = io(lin(t, 2.3, 2.52)), P0 = 1.83, G = 2.36, a = cl(spr(t - P0, .5, .72), 0, 1.2), g = spr(t - G, .62, .84), e1 = spr(t - 2.4, .5, .74), zz = inn(lin(t, 3.0, 3.5)), s0 = 1 + .035 * lin(t, 2.4, 3.1);
  if (show(Av, bg < 1)) { shot(Av, 'k1', .943 + t - .12, 'f'); Av.style.transform = `scale(${1.02 + .2 * (1 - spr(t + .06, .9, 1)) + .05 * lin(t, 0, 2.5) + .12 * bg})`; Av.style.opacity = 1 - bg; Av.style.filter = bg ? `blur(${bg * 18}px)` : 'none'; }
  Ag.style.opacity = 1 - bg; show(Abk, zz < 1); T_op.forEach(q => q.up(t));
  if (!show(Aw, t > P0 - .02)) return;
  const f = cl(Math.floor((t - 2.02) * 30 + 1e-3), 0, N.j5 - 1), u = `f/j5/${pad(f + 1, 5)}.jpg`;
  jobs.push(img(u).then(b => {
    Aw.width = 1080; Aw.height = 1920; const c = Aw.getContext('2d'); c.textBaseline = 'alphabetic'; c.font = '800 100px D'; c.letterSpacing = '-5px'; const full = c.measureText('É hoje.').width - 5, wE = c.measureText('É ').width, wH = c.measureText('hoje.').width - 5, F = 920 / full * 100, F0 = 300;
    const S1 = mix(F0, F, g) / 100, hx0 = 540 - wH * F0 / 200, hx1 = 540 - 460 + wE * F / 100, hx = mix(hx0, hx1, g), hy = mix(1676, 1062, g); // baseline
    if (zz < 1) {
      const mh_ = c.measureText('h'), ml = c.measureText('l'), ax = hx1 + (-mh_.actualBoundingBoxLeft + (ml.actualBoundingBoxRight + ml.actualBoundingBoxLeft) / 2) * F / 100, ay = 1062 - .36 * F, pz = io(cl(zz * 3)), s = s0 * (1 + zz * 34); c.save(); c.translate(mix(540, mix(ax, 540, pz), cl(zz * 60)), mix(960, mix(ay, 960, pz), cl(zz * 60))); c.scale(s, s); c.translate(-mix(540, ax, cl(zz * 60)), -mix(960, ay, cl(zz * 60)));
      c.fillStyle = '#fff'; c.save(); c.translate(hx + wH * S1 / 2, hy); const k = mix(1.5, 1, a); c.scale(S1 * k, S1 * k); c.globalAlpha = cl((t - P0 + .02) / .1); if (a < .98 && t < P0 + .3) c.filter = `blur(${(1 - cl(a)) * 16}px)`; c.fillText('hoje.', -wH / 2, (1 - a) * -6); c.restore();
      if (t > 2.38) { c.save(); c.translate(540 - 460 + wE * F / 250, 1062 - .35 * F); const q = F / 100 * mix(1.9, 1, e1); c.scale(q, q); c.globalAlpha = cl((t - 2.38) / .1); if (e1 < .97 && t < 2.7) c.filter = `blur(${cl(1 - e1) * 18}px)`; c.fillText('É', -wE / 2.5, 35); c.restore(); }
      c.restore();
    } else { c.fillStyle = '#fff'; c.fillRect(0, 0, 1080, 1920); }
    const vid = io(lin(t, 2.36, 2.7)), q = mix(1.5 - .12 * lin(t, 2.4, 3.4), 1, io(lin(t, 3.0, 3.5)));
    c.globalCompositeOperation = 'source-atop'; c.globalAlpha = vid; c.drawImage(b, 540 - 540 * q, mix(1010, 960, io(lin(t, 3.0, 3.5))) - mix(1260, 960, io(lin(t, 3.0, 3.5))) * q, 1080 * q, 1920 * q); c.globalAlpha = 1;
    const gz = 1 - io(lin(t, 3.1, 3.5)); if (gz > 0) { const G1 = c.createLinearGradient(40, 0, 1040, 0); G1.addColorStop(0, `rgba(255,226,160,${mix(.0, .84, vid) * gz})`); G1.addColorStop(.45, `rgba(255,160,64,${mix(.0, .84, vid) * gz})`); G1.addColorStop(1, `rgba(255,72,92,${mix(.0, .84, vid) * gz})`); c.fillStyle = G1; c.fillRect(0, 0, 1080, 1920); }
    c.globalCompositeOperation = 'source-over';
  }));
}
const M = el(S, 'full', 'background:#000;z-index:1;overflow:hidden'), ms = [['w9', 11.3, 0], ['j2', 12.36, .12], ['j1', 13.16, .3]].map(([id, at, s]) => { const c = el(M, 'card'), v = cvs(c); el(c, 'full', 'background:linear-gradient(#0002,#0000 30%,#0000 60%,#0007)').className = 'full vg'; return { id, at, s, c, v }; });
const mch = el(M, 'glass abs', 'height:112px;border-radius:56px;color:#fff;font-size:54px;font-weight:600;letter-spacing:-.02em;white-space:nowrap;width:560px;text-align:center;line-height:108px', 'Foi assim no Natal');
function montage(t) {
  if (!show(M, t >= 11.555 && t < 14.6)) return; let pos = 0, mv = 0; ms.forEach((c, i) => { if (i) { pos += spr(t - c.at + .12, .56, .93); const d = t - c.at + .12; if (d > 0) mv = Math.max(mv, Math.sin(Math.PI * cl(d / .5))); } }); const sc = 1 - .075 * mv;
  ms.forEach((c, i) => { const d = i - pos; if (!show(c.c, Math.abs(d) < 1.15)) return; box(c.c, 540, 960 + d * (1920 * sc + 44), 1080 * sc, 1920 * sc, 86 * mv); c.v.style.transform = `scale(${1.04 + .035 * Math.max(0, t - (i ? c.at : 11.56))})`; c.c.lastChild.style.opacity = i ? 1 : io(lin(t, 11.56, 11.9)); shot(c.v, c.id, i ? c.s + t - c.at + .2 : t - 9.1, 'f'); });
  const p = spr(t - 11.72, .5, .78), q = io(lin(t, 13.78, 14.0)); mch.style.transform = `translate(260px,${mix(1700, 1530, p)}px) scale(${mix(.7, 1, p)})`; mch.style.opacity = cl((t - 11.72) / .12) * (1 - q);
}
P.style.zIndex = 'auto';
function frame(t) {
  open(t); montage(t);
  const T = t < 11.56 ? Math.max(t, 3.0) + 22.8 : t < 13.96 ? 34.365 : t + 20.4;
  if (t >= 2.98) scene(T); if (t >= 11.56 && t < 13.96) show(P, false); else if (t >= 13.96) { P.style.zIndex = 5; [...T_top, ...T_end].forEach(q => q.e.style.zIndex = 6); }
}
window.__seek = async t => { frame(t); while (jobs.length) { const j = jobs; jobs = []; await Promise.all(j); } trim(); };
(async () => {
  N = await (await fetch('counts.json')).json(); HW = await (await fetch('hw.json')).json(); await Promise.all([400, 500, 600, 700, 800].map(w => document.fonts.load(`${w} 40px D`))); await Promise.all(['logo_filadelfia', 'logo_ieadtem'].map(async n => { const i = new Image(); i.src = `img/${n}.png`; await i.decode(); }));
  window.__duration = DUR; await window.__seek(0); window.__ready = true;
  if (!location.search.includes('render')) { let t0 = performance.now(), busy = 0; const f = async () => { if (!busy) { busy = 1; await window.__seek(((performance.now() - t0) / 1000) % DUR); busy = 0; } requestAnimationFrame(f); }; f(); }
})();
