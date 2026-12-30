// Convite Tororo - every pixel is a pure function of t (seconds). Times in the script are source-clip seconds; OFF shifts them to output time.
const OFF = .55, OUT0 = 18.24 + OFF, NOUT = 399, DUR = 25.4, S = document.getElementById('stage');
const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), mix = (a, b, p) => a + (b - a) * p, TAU = Math.PI * 2;
const lin = (t, a, b) => cl((t - a) / (b - a)), io = x => x * x * x * (x * (6 * x - 15) + 10), eo = x => 1 - (1 - x) ** 4;
function spr(t, r = .62, z = .86) { if (t <= 0) return 0; const w = TAU / r; if (z >= 1) return 1 - Math.exp(-w * t) * (1 + w * t); const d = w * Math.sqrt(1 - z * z); return 1 - Math.exp(-z * w * t) * (Math.cos(d * t) + z * w / d * Math.sin(d * t)); }
const V = (s, v, ...k) => { let p = v; for (const [at, to, r, z] of k) { v += (to - p) * spr(s - at, r, z); p = to; } return v; };
// ---- images
const cache = new Map(); let use = 0, jobs = [];
async function img(u) { let e = cache.get(u); if (!e) { e = { p: fetch(u).then(r => { if (!r.ok) throw Error(u); return r.blob(); }).then(b => createImageBitmap(b)) }; cache.set(u, e); } e.u = ++use; e.b = await e.p; return e.b; }
function trim() { if (cache.size < 24) return; for (const [k, e] of [...cache].sort((a, b) => a[1].u - b[1].u)) { if (cache.size < 14) break; if (e.b) { e.b.close(); cache.delete(k); } } }
const pad = n => String(n).padStart(5, '0');
function draw(cv, u) { if (cv._u === u) return; cv._u = u; jobs.push(img(u).then(b => { if (cv._u !== u) return; if (cv.width !== b.width || cv.height !== b.height) { cv.width = b.width; cv.height = b.height; } const c = cv.getContext('2d'); c.clearRect(0, 0, b.width, b.height); c.drawImage(b, 0, 0); })); }
// ---- dom
function el(p, cls = '', css = '', html = '') { const e = document.createElement('div'); e.className = cls; e.style.cssText = css; e.innerHTML = html; p.appendChild(e); return e; }
function cvs(p, w = 2, h = 2, cls = '', css = '') { const e = document.createElement('canvas'); e.className = cls; e.style.cssText = css; e.width = w; e.height = h; p.appendChild(e); return e; }
const show = (e, v) => { const d = v ? '' : 'none'; if (e.style.display !== d) e.style.display = d; return v; };
function box(e, x, y, w, h, r, o = 1, ex = '') { const s = e.style; s.width = w + 'px'; s.height = h + 'px'; s.borderRadius = r + 'px'; s.transform = `translate(${x - w / 2}px,${y - h / 2}px) ${ex}`; s.opacity = o; }
class Txt { // words rise out of focus; W = [[text, sec, class], ...]
  constructor(p, y, size, W, o = {}) { this.e = el(p, 'tx ' + (o.cls || ''), `top:${y}px;font-size:${size}px;${o.css || ''}`); this.o = o; this.w = W.map(([q, t, c]) => (o.letters ? [...q] : [q]).map((z, i) => { const e = document.createElement('span'); e.className = 'w ' + (c || ''); e.textContent = z; this.e.appendChild(e); return { e, t: t + i * (o.letters || 0) }; })).flat(); this.in = Math.min(...this.w.map(q => q.t)) - .12; }
  up(s) { const o = this.o, z = o.out ?? 1e9; if (!show(this.e, s >= this.in && s < z + .3)) return; const q = io(lin(s, z, z + .28));
    for (const w of this.w) { const a = s - w.t + .08, p = spr(a, o.r || .52, o.z || .82), b = (1 - cl(p)) * (o.blur ?? 18) + q * 20; w.e.style.opacity = cl(a / .15) * (1 - q); w.e.style.transform = `translateY(${(1 - p) * (o.dy ?? .5) - q * (o.oy ?? .28)}em) scale(${mix(o.s0 ?? .9, 1, p) + q * (o.os ?? 0)})`; w.e.style.filter = b > .2 ? `blur(${b.toFixed(2)}px)` : 'none'; } }
}
const SH = 'letter-spacing:-.04em;text-shadow:0 6px 40px rgba(10,10,60,.45);', HV = 'font-weight:800;letter-spacing:-.05em;';
// ================================================================ layers, back to front
const mesh = el(S, 'full', 'background:#4042ed;overflow:hidden'), blob = [['#7a8bff', 1300], ['#2a1fd6', 1400], ['#22a7ff', 1250], ['#35e08a', 900]].map(([c, d]) => el(mesh, 'abs', `width:${d}px;height:${d}px;border-radius:50%;background:radial-gradient(circle,${c}cc 0%,${c}a0 18%,${c}5c 40%,${c}22 58%,${c}00 72%)`));
const paper = el(S, 'abs', 'border-radius:50%;background:radial-gradient(circle,#fff 0%,#f5f5f7 60%,#ebebf0 100%)');
const ring = [['#2ce08a', .16], ['#fff', .22]].map(([c, at]) => ({ at, e: el(S, 'abs', `border-radius:50%;background:${c}`) }));
// clock
const clock = el(S, 'full'), dial = cvs(clock, 1000, 1000, 'abs', 'left:40px;top:396px');
// podcast sheet
const sheet = el(S, 'full', 'background:#0f1040;overflow:hidden;box-shadow:0 -30px 100px rgba(10,10,60,.35)'), sb = [['#4042ed', 1300, 200, 500], ['#5a2be0', 1000, 1000, 1300], ['#1c7bff', 900, 100, 1700], ['#1fae6c', 900, 1060, 380]].map(([c, d, x, y]) => ({ x, y, d, e: el(sheet, 'abs', `width:${d}px;height:${d}px;border-radius:50%;background:radial-gradient(circle,${c}cc 0%,${c}a0 18%,${c}5c 40%,${c}22 58%,${c}00 72%)`) }));
el(sheet, 'abs', 'left:480px;top:150px;width:120px;height:11px;border-radius:6px;background:rgba(255,255,255,.4)');
// logo on the invitation
const logo = el(S, 'abs', 'width:800px;height:285px;background:url(img/logo.png) center/contain no-repeat;filter:drop-shadow(0 10px 40px rgba(10,10,80,.35))');
// the video card, shared by every scene
const per = el(S, 'full', 'perspective:2200px'), P = el(per, 'card', 'background:#e8e8ea'), cA = el(P, 'cam'), pbg = cvs(cA), tint = el(cA, 'full', 'mix-blend-mode:multiply;background:radial-gradient(900px 900px at 48% 34%,#8a96ff 0%,#4a4ff2 42%,#2c26cf 100%);-webkit-mask-image:linear-gradient(#000 0%,#000 46%,rgba(0,0,0,.55) 66%,rgba(0,0,0,.35) 100%)'), mid = el(P, 'full'), cB = el(P, 'cam'), pfg = cvs(cB), low = el(P, 'full', 'background:linear-gradient(rgba(12,12,60,0) 48%,rgba(12,12,60,.62) 76%,rgba(12,12,60,.86))'), shine = el(P, 'full', 'background:linear-gradient(105deg,#fff0 42%,rgba(255,255,255,.5) 50%,#fff0 58%)');
const fxc = cvs(mid, 1080, 1920, 'abs');
const av = el(S, 'abs', 'width:362px;height:421px;background:url(img/avatar.png) center/contain no-repeat;transform-origin:50% 60%');
const ovl = el(S, 'full');
// ================================================================ script
const T = [
  // A  saudacao, texto atras da cabeca
  new Txt(mid, 204, 476, [['Olá,', .02, 'g blue']], { css: HV, out: 1.24, r: .6, z: .7, s0: .6, blur: 30, dy: .3 }), new Txt(ovl, 1404, 128, [['meus ', .15], ['amigos,', .33]], { cls: 'wh', css: SH, out: .60, oy: .5 }), new Txt(ovl, 1404, 128, [['minhas ', .68], ['amigas,', .86]], { cls: 'wh', css: SH, out: 1.22 }),
  // B  convite
  new Txt(ovl, 1330, 62, [['eu ', 1.40], ['quero ', 1.46], ['fazer ', 1.62], ['um', 1.85]], { cls: 'w7', css: 'font-weight:600', out: 3.92 }), new Txt(ovl, 1396, 188, [['convite', 2.06]], { cls: 'wh', css: HV, letters: .022, out: 3.94, s0: .7 }), new Txt(ovl, 1590, 92, [['todo ', 2.42], ['especial', 2.64, 'g mint']], { cls: 'wh', out: 2.98, oy: .5 }), new Txt(ovl, 1590, 92, [['para ', 3.17], ['você.', 3.36, 'g mint']], { cls: 'wh', out: 3.96 }),
  // C  horario
  new Txt(ovl, 214, 176, [['Hoje,', 4.10]], { css: HV, out: 5.74, s0: .7, r: .58, z: .74 }), new Txt(ovl, 1386, 68, [['logo ', 4.42], ['mais,', 4.56]], { cls: 'gray', css: 'font-weight:600', out: 4.80, oy: .5 }), new Txt(ovl, 1386, 68, [['a ', 4.84], ['partir ', 4.92], ['das', 5.14]], { cls: 'gray', css: 'font-weight:600', out: 5.74 }),
  // D  podcast
  new Txt(ovl, 206, 68, [['teremos ', 6.0], ['um', 6.22]], { cls: 'w7', css: 'font-weight:600', out: 6.84 }), new Txt(ovl, 280, 160, [['bate-papo', 6.42]], { cls: 'wh', css: HV, letters: .02, out: 6.86, s0: .7 }),
  new Txt(ovl, 206, 68, [['através ', 6.92], ['do', 7.2]], { cls: 'w7', css: 'font-weight:600', out: 7.74 }), new Txt(ovl, 280, 160, [['podcast', 7.36]], { cls: 'wh', css: HV, letters: .02, out: 7.76, s0: .7 }),
  new Txt(ovl, 206, 68, [['do ', 7.78], ['nosso ', 7.96], ['amigo', 8.2]], { cls: 'w7', css: 'font-weight:600', out: 9.24 }), new Txt(ovl, 280, 172, [['Leandrinho.', 8.46, 'g mint']], { css: HV, out: 9.24, s0: .8, r: .6, z: .74 }),
  // E  convidado
  new Txt(mid, 270, 112, [['Você ', 9.45], ['é ', 9.64], ['meu', 9.74]], { out: 10.72 }), new Txt(mid, 408, 208, [['convidado.', 9.88, 'g blue']], { css: HV, out: 10.72, s0: .75, r: .6, z: .76 }),
  // G  historia
  new Txt(mid, 240, 96, [['trazer ', 12.38], ['a ', 12.58], ['nossa', 12.64]], { out: 13.18 }), new Txt(mid, 338, 306, [['história,', 12.82]], { css: 'font-family:N;font-weight:500;letter-spacing:-.045em;', out: 13.2, s0: 1.12, blur: 30, dy: .1, r: .5, z: 1 }),
  // H  2026 -> 2027
  new Txt(mid, 236, 88, [['falar ', 13.28], ['um ', 13.46], ['pouco ', 13.58], ['sobre', 13.75]], { cls: 'wh', out: 14.60 }), new Txt(mid, 236, 88, [['e ', 14.64], ['a ', 15.04], ['expectativa ', 15.14], ['para', 15.72]], { cls: 'wh', out: 16.98 }),
  // I  chamada final
  new Txt(ovl, 1262, 112, [['Venha ', 17.12], ['e', 17.36]], { cls: 'wh', css: 'text-shadow:0 6px 40px rgba(10,10,60,.5);' }), new Txt(ovl, 1376, 196, [['participe.', 17.48, 'g mint']], { css: HV, s0: .8, r: .56, z: .74 }),
];
// 18 horas: rolling digits
const hr = el(ovl, 'abs c', 'top:1446px;width:1080px;height:230px;font-size:208px;' + HV + 'color:#4042ed'), roll = (p, w, h) => { const c = el(p, 'w', `position:relative;width:${w};height:${h};overflow:hidden;-webkit-mask-image:linear-gradient(#0000,#000 14%,#000 86%,#0000)`), q = [0, 1].map(() => el(c, 'full c', 'line-height:1')); return { c, q }; };
const h1 = roll(hr, '.44em', '1.1em'), h2 = roll(hr, '.64em', '1.1em'), hT = el(hr, 'w', 'line-height:1;', '&nbsp;horas');
function dig(o, v, blur) { const a = Math.floor(v), f = v - a; o.q.forEach((e, i) => { e.textContent = ((a + i) % 10 + 10) % 10; e.style.transform = `translateY(${(i - f) * 100}%)`; e.style.filter = blur > .3 ? `blur(${blur.toFixed(1)}px)` : 'none'; }); }
// big year, behind the head
const yr = el(mid, 'abs c', `top:300px;width:1080px;height:470px;font-size:438px;font-weight:800;letter-spacing:-.06em;line-height:1;color:#fff`), yd = ['2', '0', '2'].map(d => el(yr, 'w', 'text-shadow:0 20px 80px rgba(30,20,160,.45)', d)), y4 = el(yr, 'w', 'position:relative;width:.62em;height:1em;-webkit-mask-image:linear-gradient(#0000 2%,#000 14%,#000 88%,#0000);'), y6 = el(y4, 'full', '', '6'), y7 = el(y4, 'full mint', 'background-clip:text;-webkit-background-clip:text;color:transparent', '7');
// waveform + transport
const pl = el(ovl, 'full'), wav = cvs(pl, 640, 130, 'abs', 'left:220px;top:1352px'), lbL = el(pl, 'abs wh', 'left:96px;top:1392px;font-size:42px;font-weight:600;letter-spacing:-.02em;opacity:.8', 'Hoje'), lbR = el(pl, 'abs wh', 'left:900px;top:1392px;font-size:42px;font-weight:600;letter-spacing:-.02em;opacity:.8', '18h');
const ctl = el(pl, 'abs', 'left:290px;top:1500px;width:500px;height:130px', `<svg width="500" height="130" viewBox="0 0 500 130" fill="#fff"><path d="M66 34v62L18 65zM116 34v62L68 65z" opacity=".9"/><path d="M384 34v62l48-31zM434 34v62l48-31z" opacity=".9"/><g id="pp"><rect x="222" y="26" width="20" height="78" rx="6"/><rect x="258" y="26" width="20" height="78" rx="6"/></g><path id="py" d="M224 24v82l66-41z"/></svg>`), pp = ctl.querySelector('#pp'), py = ctl.querySelector('#py');
const mic = el(ovl, 'glass abs c', 'width:172px;height:172px;border-radius:50%', `<svg width="104" height="104" viewBox="0 0 104 104" fill="none" stroke="#fff" stroke-width="8" stroke-linecap="round"><path id="a2" d="M20 82a44 44 0 1 1 64 0"/><path id="a1" d="M35 68a24 24 0 1 1 34 0"/><circle cx="52" cy="50" r="9" fill="#fff" stroke="none"/><path d="M52 70v22" stroke-width="16"/></svg>`), a1 = mic.querySelector('#a1'), a2 = mic.querySelector('#a2');
const talk = [[-1, 214, 548, 6.44, '#fff', '#4042ed'], [1, 872, 660, 6.60, '#2ce08a', '#fff']].map(([d, x, y, at, bg, fg]) => ({ d, x, y, at, e: el(ovl, 'abs c', `width:196px;height:138px;border-radius:69px;background:${bg};box-shadow:0 24px 60px rgba(0,0,40,.35);gap:16px`, `<svg style="position:absolute;${d < 0 ? 'left:-8px' : 'right:-8px;transform:scaleX(-1)'};bottom:0" width="60" height="50" viewBox="0 0 60 50"><path d="M12 0c2 26-2 40-12 48 22 2 38-6 46-20z" fill="${bg}"/></svg>` + `<i style="width:26px;height:26px;border-radius:50%;background:${fg}"></i>`.repeat(3)) }));
// pill -> message bubbles
const pill = el(ovl, 'abs', 'background:linear-gradient(#5a78ff,#4042ed);box-shadow:0 26px 70px rgba(40,40,200,.45);color:#fff;overflow:visible'), tail = `<svg style="position:absolute;right:-10px;bottom:0" width="66" height="56" viewBox="0 0 60 50"><defs><linearGradient id="tg" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#4a56f4"/><stop offset="1" stop-color="#4042ed"/></linearGradient></defs><path d="M48 0c-2 26 2 40 12 48-22 2-38-6-46-20z" fill="url(#tg)"/></svg>`, pT = el(pill, 'full c', 'font-size:86px;font-weight:700', 'Participe'), pB = el(pill, 'full c', 'font-size:80px;font-weight:600;letter-spacing:-.025em;white-space:pre'), pTail = el(pill, 'full', '', tail);
const pW = ['vamos ', 'conversar'].map((q, i) => { const e = el(pB, 'w', '', q); return { e, t: [11.4, 11.56][i] }; });
const b2 = el(ovl, 'abs c', 'background:linear-gradient(#5a78ff,#4042ed);box-shadow:0 26px 70px rgba(40,40,200,.4);color:#fff;font-size:80px;font-weight:600;letter-spacing:-.025em;transform-origin:100% 100%', 'um pouco,' + tail), b3 = el(ovl, 'abs c', 'background:#fff;box-shadow:0 20px 60px rgba(20,20,80,.25);gap:15px;transform-origin:0 100%', `<svg style="position:absolute;left:-10px;bottom:0;transform:scaleX(-1)" width="66" height="56" viewBox="0 0 60 50"><path d="M48 0c-2 26 2 40 12 48-22 2-38-6-46-20z" fill="#fff"/></svg>` + '<i style="width:28px;height:28px;border-radius:50%;background:#8e8e93"></i>'.repeat(3));
const tap = el(ovl, 'abs', 'width:120px;height:120px;border-radius:50%;background:rgba(255,255,255,.55);box-shadow:0 0 0 3px #fff');
// notification
const nt = el(ovl, 'abs', 'width:968px;height:212px;border-radius:62px;background:rgba(255,255,255,.80);backdrop-filter:blur(36px) saturate(1.6);box-shadow:0 34px 90px rgba(20,20,80,.30),inset 0 0 0 2px rgba(255,255,255,.7)', `<div class="abs" style="left:32px;top:34px;width:144px;height:144px;border-radius:36px;background:linear-gradient(160deg,#5f7bff,#4042ed 60%,#2f27d4);overflow:hidden"><div style="position:absolute;left:14px;top:11px;width:116px;height:135px;background:url(img/avatar.png) center/contain no-repeat"></div></div><div class="abs" style="left:206px;top:44px;font-size:52px;letter-spacing:-.03em;white-space:nowrap">Podcast do Leandrinho</div><div class="abs" style="left:206px;top:112px;font-size:46px;font-weight:500;letter-spacing:-.02em;color:#3c3c43;white-space:nowrap">Hoje, a partir das 18 horas</div>`);
// closing vignette
const oc = cvs(S, 1080, 1920, 'abs');
// ================================================================ timeline
let TR;
const F = s => cl(Math.round(s * 30 - .001), 0, 556);
function frame(t) {
  const s = t - OFF, n = F(s), hx = TR.x[n], hy = TR.y[n], ev = TR.e[cl(Math.round(s * 60), 0, TR.e.length - 1)] * (s > 0 && s < 18.1);
  // ---------- backgrounds
  if (show(mesh, s < 5.0)) blob.forEach((b, i) => { const a = t * .7 + i * 1.7, d = [1300, 1400, 1250, 900][i]; b.style.transform = `translate(${[180, 960, 900, 160][i] + 130 * Math.sin(a) - d / 2}px,${[260, 640, 1500, 1850][i] + 150 * Math.cos(a * .9) - d / 2}px)`; });
  const pr = 2500 * io(lin(s, 3.86, 4.46)) ** 1.3; if (show(paper, pr > 1 && s < 6.5)) box(paper, 540, 880, pr, pr, pr);
  if (show(sheet, s > 5.74 && s < 10.1)) { const y = 1960 * (1 - spr(s - 5.78, .62, .96)); sheet.style.transform = `translateY(${y}px)`; sheet.style.borderRadius = `${90 * cl(y / 300)}px`; sb.forEach((b, i) => { const a = t * .8 + i * 2; b.e.style.transform = `translate(${b.x + 120 * Math.sin(a) - b.d / 2}px,${b.y + 140 * Math.cos(a * .8) - b.d / 2}px) scale(${1 + .10 * ev})`; }); }
  // ---------- opening: avatar, rings, iris
  const iris = t < 1.5 ? 1180 * io(lin(t, .30, 1.0)) ** 1.15 : 1e4;
  for (const r of ring) { const d = 2 * 1250 * io(lin(t, r.at - .02, r.at + .62)) ** 1.1; if (show(r.e, t < 1.3 && d > 2)) box(r.e, 540, 860, d, d, d); }
  if (show(av, t < .8)) { const p = spr(t + .20, .5, .62), q = io(lin(t, .24, .60)); av.style.transform = `translate(${540 - 181}px,${860 - 241}px) scale(${mix(.55, 1.55, p) * mix(1, .25, q)}) rotate(${(1 - p) * -14}deg)`; av.style.opacity = 1 - lin(t, .42, .58); }
  // ---------- the video card
  let x = 540, y, w, h, r, k, ay, ry = 0, rx = 0;
  w = V(s, 1080, [1.34, 832, .60, .80], [3.92, 560, .58, .82], [5.84, 868, .62, .80], [9.34, 1080, .60, .94]);
  h = V(s, 1920, [1.34, 760, .60, .84], [3.92, 560, .58, .82], [5.84, 800, .62, .80], [9.34, 1920, .60, .94]);
  y = V(s, 960, [1.34, 892, .60, .86], [3.92, 880, .58, .86], [5.84, 900, .62, .84], [9.34, 960, .60, .96]);
  r = V(s, 0, [1.30, 76, .4, 1], [3.92, 280, .5, 1], [5.84, 64, .5, 1], [9.36, 0, .8, 1]);
  k = V(s, 1.13, [1.34, 1.02, .7, 1], [3.92, 1.0, .7, 1], [5.84, 1.06, .8, 1], [9.34, 1.12, .7, 1], [10.76, 1.0, .9, 1], [12.3, 1.15, .7, 1], [13.2, 1.24, .7, 1], [15.93, 1.33, .5, .8], [17.0, 1.03, .6, 1]) + .03 * lin(s, 1.4, 3.9) + .05 * lin(s, 5.9, 9.3) + .035 * lin(s, 9.5, 10.7) * (s < 10.76) + .035 * (1 - spr(s - 10.76, .9, 1)) * (s >= 10.76) + .03 * lin(s, 17.1, 18.6);
  k = Math.max(k, w / 1080, h / 1920);
  ay = V(s, 620, [1.34, 120, .62, 1], [3.92, 96, .6, 1], [5.84, 128, .62, 1], [9.34, 640, .7, 1], [13.2, 690, .7, 1], [17.0, 560, .6, 1]);
  const ax = w / 2, tx = cl(ax - k * hx, w - 1080 * k, 0), ty = cl(ay - k * hy, h - 1920 * k, 0);
  if (s > 1.3 && s < 4.2) { const p = spr(s - 1.34, .6, 1) * (1 - spr(s - 3.92, .5, 1)); ry = p * (-13 * Math.exp(-(s - 1.34) * 1.1) + 5 * Math.sin((s - 1.34) * 1.7)); rx = p * (6 * Math.exp(-(s - 1.34) * 1.4) - 2.4 * Math.cos((s - 1.34) * 1.3)); }
  const cine = (s < 1.4) || (s > 9.3 && s < 18.6);
  if (show(per, t > .3)) {
    box(P, x, y, w, h, Math.min(r, w / 2, h / 2), 1, ry || rx ? `rotateY(${ry}deg) rotateX(${rx}deg)` : ''); P.style.clipPath = iris < 1175 ? `circle(${iris}px at 540px 860px)` : 'none';
    P.style.boxShadow = w < 1070 && s > 1.3 ? '0 60px 130px rgba(10,10,70,.38),0 6px 24px rgba(10,10,70,.18)' : 'none';
    cA.style.transform = cB.style.transform = `translate(${tx}px,${ty}px) scale(${k})`; const f = pad(n + 1); draw(pbg, `p/${f}.jpg`); if (show(cB, cine)) draw(pfg, `a/${f}.webp`);
    const bl = io(lin(s, 13.12, 13.5)) * (1 - io(lin(s, 16.9, 17.2))); if (show(tint, bl > 0)) tint.style.opacity = bl; mid.style.transform = 'none';
    const lo = Math.max(io(lin(s, 17.0, 17.3)), .8 * io(lin(s, .1, .35)) * (1 - io(lin(s, 1.2, 1.4)))); if (show(low, lo > 0)) low.style.opacity = lo;
    const sh = lin(s, 1.75, 2.75); if (show(shine, sh > 0 && sh < 1)) shine.style.transform = `translateX(${mix(-90, 90, io(sh))}%)`;
  }
  T.forEach(q => q.up(s));
  // ---------- B  logo
  if (show(logo, s > 1.45 && s < 4.3)) { const p = spr(s - 1.56, .62, .78), q = io(lin(s, 3.86, 4.12)); logo.style.transform = `translate(140px,${196 + 90 * (1 - p) - 70 * q}px) scale(${mix(.82, 1, p)})`; logo.style.opacity = cl((s - 1.56) / .16) * (1 - q); const b = (1 - cl(p)) * 16 + q * 16; logo.style.filter = `drop-shadow(0 10px 40px rgba(10,10,80,.35)) blur(${b.toFixed(1)}px)`; }
  // ---------- C  clock: twelve to six
  if (show(clock, s > 3.98 && s < 6.2)) clk(s);
  const hp = spr(s - 5.30, .5, .84); if (show(hr, s > 5.2 && s < 6.2)) { const a = io(lin(s, 5.24, 5.62)), v = 9 + 9 * a, vel = 30 * a * a * (1 - a) * (1 - a) * 16, q = io(lin(s, 5.76, 5.98)); dig(h2, v % 10, vel * .6); dig(h1, v < 9.999 ? Math.max(0, v - 9) : 1, 0); hr.style.opacity = cl((s - 5.26) / .12) * (1 - q); hr.style.transform = `translateY(${(1 - hp) * 90 - q * 60}px)`; const z = spr(s - 5.60, .5, .8); hT.style.opacity = cl((s - 5.54) / .14); hT.style.transform = `translateX(${(1 - z) * 60}px)`; hT.style.filter = `blur(${((1 - cl(z)) * 14).toFixed(1)}px)`; }
  // ---------- D  player
  if (show(pl, s > 5.9 && s < 9.7)) {
    const p = spr(s - 6.02, .6, .86), q = io(lin(s, 9.28, 9.5)); pl.style.transform = `translateY(${(1 - p) * 260 + q * 120}px)`; pl.style.opacity = cl((s - 6.0) / .2) * (1 - q);
    const c = wav.getContext('2d'); c.clearRect(0, 0, 640, 130); for (let i = 0; i < 46; i++) { const e = TR.e[cl(Math.round((s - (45 - i) * .042) * 60), 0, TR.e.length - 1)], hh = 9 + 108 * e ** 1.35; c.fillStyle = i > 41 ? '#5cf59b' : `rgba(255,255,255,${.35 + .6 * i / 45})`; c.beginPath(); c.roundRect(i * 14 + 1, 65 - hh / 2, 8, hh, 4); c.fill(); }
    const z = spr(s - 7.36, .4, .6); pp.style.opacity = cl(z); py.style.opacity = 1 - cl(z); const zz = 1 - .22 * Math.exp(-(((s - 7.33) / .07) ** 2)); ctl.querySelector('svg').style.transform = `scale(${zz})`;
  }
  for (const b of talk) if (show(b.e, s > b.at - .02 && s < 7.2)) { const p = spr(s - b.at, .5, .62), q = io(lin(s, 6.82, 7.04)); b.e.style.transform = `translate(${b.x - 98}px,${b.y - 69 + 8 * Math.sin(s * 5 + b.d)}px) scale(${Math.max(0, p * (1 - q))}) rotate(${(1 - p) * 20 * b.d}deg)`; b.e.style.transformOrigin = b.d < 0 ? '0 100%' : '100% 100%'; [...b.e.querySelectorAll('i')].forEach((d, i) => { const u = Math.max(0, Math.sin((s - b.at) * 9 - i * .9)); d.style.transform = `translateY(${-9 * u}px)`; d.style.opacity = .45 + .55 * u; }); }
  if (show(mic, s > 7.2 && s < 9.7)) { const p = spr(s - 7.38, .52, .62), q = io(lin(s, 9.28, 9.48)); mic.style.transform = `translate(${858 - 86}px,${548 - 86}px) scale(${Math.max(0, p * (1 - q)) * (1 + .05 * ev)})`; const u = i => .35 + .65 * cl(ev * 1.6 - i * .45); a1.style.opacity = u(0); a2.style.opacity = u(1); }
  // ---------- F  pill that becomes a message
  if (show(pill, s > 10.74 && s < 13.1)) {
    const p = spr(s - 10.78, .5, .7), m = spr(s - 11.34, .5, .82), q = spr(s - 12.66, .42, 1), pw = mix(560, 736, m), ph = mix(158, 150, m), press = 1 - .07 * Math.exp(-(((s - 11.12) / .07) ** 2));
    box(pill, mix(540, 1014 - pw / 2, m), mix(1420, 1292, m) + (1 - p) * 380 + q * 90, pw, ph, mix(79, 62, m), cl((s - 10.76) / .1) * (1 - cl(q * 1.3)), `scale(${mix(.7, 1, p) * press * (1 - .1 * q)})`);
    pT.style.opacity = 1 - lin(s, 11.32, 11.42); pT.style.filter = `blur(${12 * lin(s, 11.32, 11.42)}px)`; pTail.style.opacity = lin(s, 11.42, 11.56); for (const w of pW) { const a = spr(s - w.t + .05, .45, .85); w.e.style.opacity = cl((s - w.t + .05) / .12); w.e.style.transform = `translateY(${(1 - a) * .4}em)`; w.e.style.filter = `blur(${((1 - cl(a)) * 12).toFixed(1)}px)`; }
  }
  const tp = lin(s, 11.0, 11.12) * (1 - lin(s, 11.16, 11.32)); if (show(tap, tp > 0)) { tap.style.opacity = tp * .9; tap.style.transform = `translate(${660}px,${1372}px) scale(${mix(1.5, .82, spr(s - 11.0, .2, 1)) + .9 * lin(s, 11.16, 11.32)})`; }
  if (show(b2, s > 11.9 && s < 13.1)) { const p = spr(s - 11.95, .46, .68), q = spr(s - 12.68, .42, 1); box(b2, 1014 - 236, 1462 + q * 90, 472, 150, 62, cl((s - 11.93) / .08) * (1 - cl(q * 1.3)), `scale(${Math.max(0, p)})`); }
  if (show(b3, s > 11.66 && s < 13.1)) { const p = spr(s - 11.70, .46, .66), q = spr(s - 12.66, .42, 1); box(b3, 66 + 110, 1462 + q * 90, 220, 138, 69, cl((s - 11.68) / .08) * (1 - cl(q * 1.3)), `scale(${Math.max(0, p)})`); [...b3.querySelectorAll('i')].forEach((d, i) => { const u = Math.max(0, Math.sin((s - 11.7) * 10 - i * .9)); d.style.transform = `translateY(${-10 * u}px)`; d.style.opacity = .4 + .6 * u; }); }
  // ---------- H  the year turns
  if (show(yr, s > 13.7 && s < 17.4)) {
    const q = io(lin(s, 16.96, 17.18)); yr.style.opacity = 1 - q; yr.style.transform = `translateY(${-90 * q}px) scale(${1 + .03 * lin(s, 14, 15.9) + .05 * Math.exp(-Math.max(0, s - 15.97) * 5) * (s > 15.97)})`; yr.style.filter = q > 0 ? `blur(${(22 * q).toFixed(1)}px)` : 'none';
    [...yd, y4].forEach((e, i) => { const p = spr(s - 13.92 - i * .07, .6, .72), b = (1 - cl(p)) * 26; e.style.opacity = cl((s - 13.9 - i * .07) / .12); e.style.transform = `translateY(${(1 - p) * .55}em)`; e.style.filter = b > .3 ? `blur(${b.toFixed(1)}px)` : 'none'; });
    const a = .16 * io(lin(s, 15.2, 15.9)), g = s < 15.93 ? a : mix(.16, 1, spr(s - 15.93, .5, .66)), v = Math.exp(-(((s - 15.98) / .07) ** 2)) * 16; y6.style.transform = `translateY(${-g * 1.02}em)`; y7.style.transform = `translateY(${(1 - g) * 1.02}em)`; y6.style.opacity = 1 - cl((g - .3) * 2); y7.style.opacity = cl((g - .1) * 1.6); y6.style.filter = y7.style.filter = v > .3 ? `blur(${v.toFixed(1)}px)` : 'none';
  }
  if (show(fxc, s > 13.2 && s < 17.4)) burst(s);
  // ---------- I  reminder
  if (show(nt, s > 17.0)) { const p = spr(s - 17.06, .62, .74); nt.style.transform = `translate(56px,${mix(-260, 236, p)}px) scale(${mix(.86, 1, p)})`; }
  // ---------- closing vignette: its white gap becomes a window onto the live picture
  if (show(oc, t >= OUT0)) { const i = Math.min(NOUT, Math.round((t - OUT0) * 60) + 1), [a, b] = GAP[Math.min(i, GAP.length) - 1], key = 'o' + i; if (oc._u !== key) { oc._u = key; jobs.push(img(`o/${pad(i)}.jpg`).then(m => { const c = oc.getContext('2d'); c.clearRect(0, 0, 1080, 1920); if (i <= GAP.length && b - a > 14) { c.drawImage(m, 0, 0, a, 1920, 0, 0, a, 1920); c.drawImage(m, b, 0, 1080 - b, 1920, b, 0, 1080 - b, 1920); if (a > 0) { const o = 1 - cl((b - a - 14) / 160); c.fillStyle = `rgba(255,255,255,${o})`; c.fillRect(a, 0, b - a, 1920); } } else c.drawImage(m, 0, 0); })); } }
}
let GAP;
function clk(s) {
  const c = dial.getContext('2d'); c.clearRect(0, 0, 1000, 1000); c.save(); c.translate(500, 484); const q = io(lin(s, 5.8, 6.08)), p = spr(s - 4.02, .7, .82) * (1 - q * .3); c.globalAlpha = 1 - q; c.scale(p, p); const sw = io(lin(s, 4.40, 5.58));
  for (let i = 0; i < 60; i++) { const a = i / 60 * TAU - Math.PI / 2, on = i / 60 <= sw * .5 + 1e-3 && s > 4.4, b = cl((s - 4.02 - i * .005) / .15), L = i % 5 ? 20 : 40; c.globalAlpha = (1 - q) * b; c.strokeStyle = on ? '#4042ed' : i % 5 ? '#c7c7cc' : '#8e8e93'; c.lineWidth = i % 5 ? 6 : 9; c.lineCap = 'round'; c.beginPath(); c.moveTo(Math.cos(a) * (444 - L), Math.sin(a) * (444 - L)); c.lineTo(Math.cos(a) * 444, Math.sin(a) * 444); c.stroke(); }
  c.globalAlpha = 1 - q; if (s > 4.4) { const a0 = -Math.PI / 2, a1 = a0 + Math.PI * sw, g = c.createLinearGradient(0, -340, 0, 340); g.addColorStop(0, '#22a7ff'); g.addColorStop(.5, '#4042ed'); g.addColorStop(1, '#2ce08a'); c.strokeStyle = g; c.lineWidth = 34; c.beginPath(); c.arc(0, 0, 336, a0, a1 + 1e-4); c.stroke(); const X = Math.cos(a1) * 336, Y = Math.sin(a1) * 336, pop = 1 + .5 * Math.exp(-(((s - 5.62) / .1) ** 2)); c.fillStyle = '#fff'; c.shadowColor = 'rgba(20,20,90,.35)'; c.shadowBlur = 24; c.beginPath(); c.arc(X, Y, 30 * pop, 0, TAU); c.fill(); c.shadowBlur = 0; c.fillStyle = sw > .98 ? '#2ce08a' : '#4042ed'; c.beginPath(); c.arc(X, Y, 15 * pop, 0, TAU); c.fill(); }
  c.restore();
}
const rnd = i => { const v = Math.sin(i * 127.1 + 311.7) * 43758.5453; return v - Math.floor(v); };
function burst(s) {
  const c = fxc.getContext('2d'); c.clearRect(0, 0, 1080, 1920); const a = io(lin(s, 13.3, 13.9)) * (1 - io(lin(s, 16.9, 17.15))), u = s - 15.95; c.globalCompositeOperation = 'lighter';
  let g = c.createRadialGradient(520, 640, 0, 520, 640, 900); g.addColorStop(0, `rgba(140,160,255,${.55 * a})`); g.addColorStop(1, 'rgba(80,80,255,0)'); c.fillStyle = g; c.fillRect(0, 0, 1080, 1920);
  if (u > 0) { const f = Math.exp(-u * 3.2); g = c.createRadialGradient(540, 620, 0, 540, 620, 1100); g.addColorStop(0, `rgba(120,255,190,${.75 * f * a})`); g.addColorStop(1, 'rgba(60,220,150,0)'); c.fillStyle = g; c.fillRect(0, 0, 1080, 1920); c.save(); c.translate(540, 640); for (let i = 0; i < 26; i++) { const an = i / 26 * TAU + .12 * u + rnd(i) * .1, w = .035 + .05 * rnd(i + 40), R = 1500 * eo(cl(u / .7)); c.fillStyle = `rgba(200,255,225,${.13 * a * Math.exp(-u * 1.6)})`; c.beginPath(); c.moveTo(0, 0); c.lineTo(Math.cos(an - w) * R, Math.sin(an - w) * R); c.lineTo(Math.cos(an + w) * R, Math.sin(an + w) * R); c.fill(); } c.restore(); }
  c.globalCompositeOperation = 'source-over';
  if (u > 0) for (let i = 0; i < 120; i++) { const an = -Math.PI / 2 + (rnd(i) - .5) * 4.2, v = 900 + 1500 * rnd(i + 200), dr = 2.4, X = 540 + Math.cos(an) * v * (1 - Math.exp(-dr * u)) / dr * 1.25, Y = 700 + Math.sin(an) * v * (1 - Math.exp(-dr * u)) / dr * 1.15 + 420 * u * u, z = 9 + 15 * rnd(i + 90), o = a * cl(u / .05) * (1 - lin(u, .8, 1.2)); c.save(); c.translate(X, Y); c.rotate(rnd(i + 7) * 6 + u * (rnd(i + 3) - .5) * 14); c.scale(1, Math.cos(u * (6 + 8 * rnd(i + 11)) + i)); c.globalAlpha = o; c.fillStyle = ['#fff', '#5cf59b', '#9fb0ff', '#22a7ff', '#2ce08a'][i % 5]; if (i % 3) c.fillRect(-z / 2, -z * .9, z, z * 1.8); else { c.beginPath(); c.arc(0, 0, z * .6, 0, TAU); c.fill(); } c.restore(); }
}
window.__seek = async t => { jobs = []; frame(t); while (jobs.length) { const j = jobs; jobs = []; await Promise.all(j); } trim(); await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r))); };
[TR, GAP] = await Promise.all(['track.json', 'gap.json'].map(u => fetch(u).then(r => r.json()))); await Promise.all(['400', '500', '600', '700', '800'].map(w => document.fonts.load(w + ' 40px D'))); await document.fonts.load('500 40px N'); await Promise.all(['img/avatar.png', 'img/logo.png'].map(u => { const i = new Image(); i.src = u; return i.decode(); })); await __seek(0); window.__ready = true;
