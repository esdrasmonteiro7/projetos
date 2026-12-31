// Slides do telão.  Cada item: dur (segundos), classe do fundo, html e, se quiser, quando aparece (antes ou depois da meia-noite).
// Entradas:  data-e="tipo início duração"  (sobe, surge, zoom, abre)   e   data-pal="início passo"  (palavra por palavra).
const arq = n => (window.ARQ || {})[n] || n;
// slide de vídeo da retrospectiva: três cenas em pé e uma frase embaixo
const filme = (id, frase, extra = '') => ({ id, dur: 9.2, html: `<video class="fundo" data-src="${arq(id + '.mp4')}" muted playsinline></video><div class="veu"></div>${extra}<h2 class="frase" data-pal=".7 .13">${frase}</h2>` });
const SLIDES = [
  { id: 'boas-vindas', dur: 10, html: `<video class="fundo" data-src="${arq('templo.mp4')}" muted playsinline></video>
    <img src="${arq('filadelfia.webp')}" alt="" style="left:110px;top:318px;width:600px" data-e="sobe .5 1.1">
    <h2 style="left:110px;top:476px;width:660px;font-size:84px" data-pal="1.5 .13">Seja bem-vindo à casa do Senhor</h2>` , limpo: 1 },
  filme('casa', 'Um ano inteiro na presença de Deus', '<div class="ano" data-e="sobe .4 1">2026</div>'),
  filme('louvor', 'O louvor encheu esta casa'),
  filme('palavra', 'A Palavra foi anunciada'),
  { id: 'ebenezer', dur: 9, cor: 'amarelo', html: `<h2 style="left:110px;top:230px;width:1500px;font-size:196px;line-height:.98" data-pal=".5 .16">Até aqui nos ajudou o Senhor</h2>
    <p class="ref" style="left:116px;top:690px" data-e="sobe 1.9 .8">1 Samuel 7.12</p>` },
  { id: 'natal', dur: 9, html: `<img class="fundo" src="${arq('natal.webp')}" alt="JESUS, a Profecia da Salvação" data-e="zoom 0 9">
    <div style="inset:0;background:linear-gradient(#0000 62%,#020a1cdd)"></div>
    <p style="left:0;right:0;top:852px;text-align:center;font-size:46px;font-weight:600" data-e="sobe .9 .9">Nossa peça de Natal, 25 de dezembro de 2026</p>` },
  filme('profetas', 'Os profetas anunciaram'),
  filme('nasceu', 'O Salvador nasceu'),
  filme('adorar', 'E todos vieram adorar'),
  { id: 'hora', dur: 11, cor: 'verde', html: `<div class="mostrador" id="mostrador" style="left:70px;top:75px;width:930px" data-e="surge .1 1"></div>
    <div class="hora-lado"><div class="hm" id="hm" data-e="sobe .4 .9"></div><p id="dia" style="white-space:nowrap;font-size:39px;font-weight:600" data-e="sobe .55 .9"></p><p class="faixa" id="falta" style="font-size:34px;padding:20px 28px" data-e="sobe .8 .9"></p></div>`, limpo: 1 },
  { id: 'gratidao', dur: 10, cor: 'verde', html: `<img src="${arq('pomba.webp')}" alt="" style="left:1010px;top:150px;width:860px" data-e="voa 0 10">
    <h2 style="left:110px;top:270px;width:960px;font-size:122px" data-pal=".5 .11">Qual foi a sua bênção em 2026?</h2>
    <p style="left:114px;top:700px;width:760px;font-size:44px" data-e="sobe 2 .9">Agradeça a Deus por ela.</p>` },
  { id: 'dias', dur: 10, cor: 'branco', html: `<h2 style="left:110px;top:270px;width:1640px;white-space:nowrap;font-size:108px;line-height:1.1" data-pal=".5 .12">Ensina-nos a contar os nossos dias,<br>de tal maneira que alcancemos<br>coração sábio.</h2>
    <p class="ref" style="left:116px;top:710px;color:#0a6b39" data-e="sobe 2.4 .8">Salmo 90.12</p>` },
  { id: 'porta', dur: 11, html: `<img class="fundo" src="${arq('porta.webp')}" alt="" data-e="zoom 0 11">
    <h2 style="left:110px;top:236px;width:960px;font-size:106px" data-pal=".6 .13">Eis que diante de&nbsp;ti pus&nbsp;uma <span style="color:#fef011">porta aberta</span>, e&nbsp;ninguém a&nbsp;pode fechar.</h2>
    <p class="ref" style="left:114px;top:790px" data-e="sobe 2.9 .8">Apocalipse 3.8, à igreja em Filadélfia</p>` },
  { id: 'area', dur: 8, cor: 'branco', html: `<img src="${arq('ieadtem.webp')}" alt="IEADTEM" style="right:150px;top:150px;height:760px" data-e="surge .2 1">
    <p style="left:114px;top:196px;font-size:46px;font-weight:600;color:#0a6b39" data-e="sobe .4 .8">Área II, um só povo</p>
    <h2 style="left:110px;top:286px;font-size:164px;line-height:1.08"><span class="w" data-e="sobe .6 .9">Ebenezer</span><br><span class="w" data-e="sobe .8 .9">Filadélfia</span><br><span class="w" data-e="sobe 1 .9">Betel</span></h2>` },
  { id: 'cultos', dur: 10, cor: 'verde', html: `<h2 style="left:110px;top:150px;width:1500px;font-size:112px" data-pal=".4 .1">Venha cultuar com a gente</h2>
    <div style="left:114px;right:114px;top:372px;display:grid;grid-template-columns:repeat(3,1fr);gap:40px">${['Quarta', 'Sexta', 'Domingo'].map((d, i) => `<div data-e="sobe ${.8 + i * .18} .9" style="border-top:6px solid #fef011;padding-top:30px"><p style="font-size:58px;font-weight:600">${d}</p><p style="font-size:190px;font-weight:800;line-height:1;letter-spacing:-.05em">19h</p></div>`).join('')}</div>
    <p style="left:114px;top:780px;font-size:42px;font-weight:600" data-e="sobe 1.6 .9">Av. Barão do Rio Branco, 615, Centro<br><span style="color:#fef011">@ieadtemfiladelfia</span></p>` },
  { id: 'mesmo', dur: 9, cor: 'amarelo', html: `<h2 style="left:110px;top:230px;white-space:nowrap;font-size:158px;line-height:1.04" data-pal=".5 .15">Jesus Cristo é o mesmo<br>ontem, e hoje,<br>e eternamente.</h2>
    <p class="ref" style="left:116px;top:830px" data-e="sobe 2.2 .8">Hebreus 13.8</p>` },
  { id: 'lema', dur: 9, cor: 'verde', html: `<img src="${arq('ieadtem.webp')}" alt="IEADTEM" style="left:150px;top:150px;height:760px;border-radius:4px" data-e="surge .2 1">
    <h2 style="left:830px;top:300px;width:980px;font-size:138px;line-height:1.02" data-pal=".6 .14">Presença Eterna do Espírito Santo</h2>
    <p style="left:836px;top:780px;font-size:46px;font-weight:600;color:#fef011" data-e="sobe 1.8 .9">@ieadtemfiladelfia no Instagram</p>` },
  { id: 'hoje', dur: 9, quando: 'antes', html: `<img class="fundo" src="${arq('igreja.webp')}" alt="" data-e="zoomfora 0 9">
    <div style="inset:0;background:#054a28d4"></div>
    <h2 style="left:110px;top:236px;width:1600px;font-size:168px;line-height:1" data-pal=".5 .13">Hoje, a virada é na presença de Deus</h2>
    <p class="faixa" id="falta2" style="left:114px;top:712px;font-size:52px" data-e="sobe 1.7 .9"></p>` },
  { id: 'feliz', dur: 9, quando: 'depois', html: `<img class="fundo" src="${arq('ano2027.webp')}" alt="2027" data-e="zoom 0 9"><h2 style="left:0;right:0;top:790px;text-align:center;font-size:112px" data-pal=".6 .14">Feliz Ano Novo, Filadélfia!</h2>`, limpo: 1 },
  { id: 'nova', dur: 10, cor: 'verde', html: `<h2 style="left:110px;top:250px;width:1640px;font-size:172px;line-height:1.02" data-pal=".5 .15">Eis que farei uma <span style="color:#fef011">coisa nova</span>, e,&nbsp;agora, sairá&nbsp;à&nbsp;luz.</h2>
    <p class="ref" style="left:116px;top:830px" data-e="sobe 2.2 .8">Isaías 43.19</p>` },
  { id: 'bencao', dur: 10, cor: 'amarelo', html: `<h2 style="left:110px;top:240px;width:1700px;font-size:172px;line-height:1" data-pal=".5 .16">O&nbsp;Senhor te&nbsp;abençoe e&nbsp;te&nbsp;guarde</h2>
    <p class="ref" style="left:116px;top:690px" data-e="sobe 2.1 .8">Números 6.24</p>` }
];

{
  let i = 0, ini = 0, ant = null, relogio;
  const telas = $('telas'), palco = $('palco'), PASSA = 1.15, render = /[?&]render/.test(location.search);
  const sai = u => 1 - (1 - u) ** 4, vai = u => u < .5 ? 8 * u ** 4 : 1 - (-2 * u + 2) ** 4 / 2, lim = u => Math.min(1, Math.max(0, u));
  function monta(s) {
    const e = s.el = document.createElement('section'); e.className = 's ' + (s.cor || ''); e.innerHTML = s.html; e.dataset.id = s.id; telas.append(e); s.v = e.querySelector('video');
    for (const h of e.querySelectorAll('[data-pal]')) {                    // separa em palavras, guardando a cor de cada trecho
      const [a, d] = h.dataset.pal.split(' ').map(Number); let k = 0;
      const parte = n => { if (n.nodeType === 3) { const f = document.createDocumentFragment(); for (const w of n.data.split(/([ \n]+)/)) { if (!w.trim()) { if (w) f.append(' '); continue; } const c = document.createElement('span'); c.className = 'w'; c.dataset.e = `sobe ${(a + k++ * d).toFixed(2)} .85`; c.textContent = w; f.append(c); } n.replaceWith(f); } else [...n.childNodes].forEach(parte); };
      [...h.childNodes].forEach(parte);
    }
    s.anim = [...e.querySelectorAll('[data-e]')].map(x => { const [tipo, i, d] = x.dataset.e.split(' '); return { x, tipo, i: +i, d: +d }; });
  }
  // desenha um slide no tempo t dele
  function pinta(s, t) {
    for (const { x, tipo, i, d } of s.anim) {
      const u = lim((t - i) / d), k = sai(u), st = x.style;
      if (tipo === 'sobe') { st.opacity = lim(u * 2.2); st.transform = `translateY(${(1 - k) * 46}px)`; }
      else if (tipo === 'surge') { st.opacity = lim(u * 2); st.transform = `scale(${.94 + .06 * k})`; }
      else if (tipo === 'zoom') st.transform = `scale(${1.02 + .09 * u})`;
      else if (tipo === 'zoomfoto') st.transform = `scale(${1 + .035 * u})`;
      else if (tipo === 'zoomfora') st.transform = `scale(${1.12 - .09 * u})`;
      else if (tipo === 'voa') { const e = sai(lim(t / 1.8)); st.opacity = lim(t * 1.6); st.transform = `translate(${(1 - e) * 220 - t * 5}px,${(1 - e) * 120 + Math.sin(t * .9) * 14}px) rotate(${(1 - e) * 5 + Math.sin(t * .7) * 1.2}deg)`; }
    }
  }
  SLIDES.forEach(monta);
  // cada vídeo é baixado inteiro uma vez e fica na memória: não trava no meio, não gasta internet a cada volta e continua se a rede cair
  const prontos = (async () => { for (const s of SLIDES) if (s.v) {
    const u = s.v.dataset.src; s.v.preload = 'auto'; s.v.muted = true;
    if (/^http/.test(location.protocol)) { for (let k = 0; k < 3 && !s.v.src; k++) try { const q = await fetch(u); if (!q.ok) throw 0; s.v.src = URL.createObjectURL(new Blob([await q.blob()], { type: 'video/mp4' })); } catch { await new Promise(f => setTimeout(f, 1500 * (k + 1))); } }
    if (!s.v.src) s.v.src = u;
    if (SLIDES[i] === s) toca(s);
  } })();
  function alinha() {                                                       // versículo e referência centrados na altura, em qualquer tamanho de texto
    for (const s of SLIDES) { const r = s.el.querySelector('.ref'), h = r && s.el.querySelector('h2'); if (!r) continue; const alt = h.offsetHeight + 58 + r.offsetHeight, y = (1080 - alt) / 2 - 34; h.style.top = y + 'px'; r.style.top = y + h.offsetHeight + 58 + 'px'; }
  }
  alinha(); document.fonts.ready.then(alinha); document.fonts.addEventListener('loadingdone', alinha);
  const vale = s => !s.desligado && (!s.quando || (s.quando === 'antes') === (falta() > 0));
  ini = 0; ant = null; relogio = () => performance.now() / 1000;
  function toca(s) { if (s.v && !render) { try { s.v.currentTime = 0; s.v.play().catch(() => { }); } catch { } } }
  function troca(n, passo = 1) {
    ant = SLIDES[i]; do { n = (n + SLIDES.length) % SLIDES.length; if (vale(SLIDES[n])) break; n += passo; } while (true); i = n; ini = relogio();
    toca(SLIDES[i]);
  }
  function quadro(t) {
    const s = SLIDES[i], u = ant && ant !== s ? lim(t / PASSA) : 1, k = vai(u), abre = 50 * (1 - k);
    for (const q of SLIDES) { const on = q === s || (q === ant && u < 1); q.el.style.visibility = on ? 'visible' : 'hidden'; if (!on && q.v && !q.v.paused) q.v.pause(); if (on) q.el.style.zIndex = q === s ? 2 : 1; }
    pinta(s, t); s.el.style.clipPath = u < 1 ? `inset(0 ${abre}% 0 ${abre}%)` : 'none'; s.el.style.transform = 'none'; s.el.style.filter = '';
    if (u < 1) { ant.el.style.clipPath = 'none'; ant.el.style.transform = `scale(${1 + .05 * k})`; }
    for (const [f, x] of [['f1', abre], ['f2', 100 - abre]]) { const z = $(f).style; z.visibility = u < 1 ? 'visible' : 'hidden'; z.left = `calc(${x}% - 2px)`; z.opacity = lim((1 - u) * 5); }
    $('rodape').style.opacity = s.limpo ? 0 : 1; $('rodape').className = s.cor === 'amarelo' || s.cor === 'branco' ? 'escuro' : '';
    $('progresso').style.transform = `scaleX(${lim(t / s.dur)})`; $('progresso').style.background = s.cor === 'amarelo' || s.cor === 'branco' ? '#0a6b39' : '#fef011';
  }
  function anda() {
    let t = relogio() - ini; if (t > SLIDES[i].dur + 5) { ini = relogio(); t = 0; }          // computador que dormiu e acordou
    const f = falta() / 1000, reta = f > 0 && f <= 600, h = SLIDES.findIndex(s => s.id === 'hora');
    if (reta && i !== h) { troca(h); t = 0; }                                               // nos 10 minutos finais só o relógio
    else if (reta) t = Math.min(t, SLIDES[h].dur - .01);
    else if (t >= SLIDES[i].dur) { troca(i + 1); t = 0; }
    quadro(t); requestAnimationFrame(anda);
  }
  const mede = () => { const k = Math.min(innerWidth / 1920, innerHeight / 1080); palco.style.transform = `scale(${k})`; }; mede(); addEventListener('resize', mede);
  Mostrador($('mostrador')); const diaFmt = new Intl.DateTimeFormat('pt-BR', { timeZone: FUSO, weekday: 'long', day: 'numeric', month: 'long', year: 'numeric' });
  aCadaSegundo((t, p) => {
    const hm = d2(p.hour) + ':' + d2(p.minute), dia = diaFmt.format(t), f = Math.ceil((VIRADA - t) / 1000); $('hm').textContent = $('relogio-rodape').textContent = hm; $('dia').textContent = dia[0].toUpperCase() + dia.slice(1);
    const h = f > 0 && f <= 600 ? `Faltam <b style="display:block;font-size:3.4em;line-height:1;font-variant-numeric:tabular-nums">${d2(Math.floor(f / 60))}:${d2(f % 60)}</b> para 2027` : f > 0 && f <= 86400 ? `${quanto(f)} para 2027` : f <= 0 && f > -604800 ? '<b>Feliz 2027, Filadélfia!</b>' : 'Horário de Manaus, Amazonas';
    for (const x of [$('falta'), $('falta2')]) if (x.dataset.h !== h) { x.dataset.h = h; x.innerHTML = h; }
  });
  // Fotos do ano: ficam guardadas só neste computador e entram espalhadas entre os slides
  const FIXOS = SLIDES.slice();
  const banco = fn => new Promise((ok, no) => { const q = indexedDB.open('telao-filadelfia', 1); q.onupgradeneeded = () => q.result.createObjectStore('fotos', { autoIncrement: true }); q.onerror = () => no(q.error); q.onsuccess = () => { const t = q.result.transaction('fotos', 'readwrite'), r = fn(t.objectStore('fotos')); t.oncomplete = () => { q.result.close(); ok(r && r.result); }; t.onerror = t.onabort = () => no(t.error); }; });
  let fotos = [];
  function espalha() {
    const agora = SLIDES[i]; for (const s of SLIDES) if (s.foto && !fotos.includes(s)) s.el.remove();
    const cont = FIXOS.filter(s => !s.desligado && !s.quando), por = Math.ceil(fotos.length / cont.length); let k = 0; SLIDES.length = 0;
    for (const s of FIXOS) { SLIDES.push(s); if (cont.includes(s)) for (let j = 0; j < por && k < fotos.length; j++) SLIDES.push(fotos[k++]); }
    i = Math.max(0, SLIDES.indexOf(agora)); ant = null; $('tirar').hidden = !fotos.length;
  }
  async function abre(blob) {                                                // reduz para o tamanho do telão: celular manda foto de 12 MP
    const u = URL.createObjectURL(blob), im = new Image(); im.src = u; try { await im.decode(); } catch { URL.revokeObjectURL(u); return null; }
    const e = Math.min(1, 1920 / im.naturalWidth, 1080 / im.naturalHeight), c = document.createElement('canvas'); c.width = im.naturalWidth * e; c.height = im.naturalHeight * e; c.getContext('2d').drawImage(im, 0, 0, c.width, c.height); URL.revokeObjectURL(u);
    return new Promise(f => c.toBlob(f, 'image/jpeg', .9));
  }
  function poeFoto(b) { const u = URL.createObjectURL(b), s = { id: 'foto', foto: u, dur: 7, html: `<img class="foto tras" src="${u}" alt=""><img class="foto" src="${u}" alt="" data-e="zoomfoto 0 7">` }; monta(s); fotos.push(s); }
  $('fotos').onclick = () => $('escolhe').click();
  $('escolhe').onchange = async e => {
    const L = [...e.target.files]; let bom = 0, guardou = true; e.target.value = '';
    for (const f of L) { $('aviso').textContent = `Preparando foto ${bom + 1} de ${L.length}`; const b = await abre(f); if (!b) continue; bom++; poeFoto(b); try { await banco(s => s.add(b)); } catch { guardou = false; } }
    if (bom) { espalha(); troca(SLIDES.indexOf(fotos[fotos.length - bom])); }
    $('aviso').textContent = (bom === L.length ? `${bom} ${bom === 1 ? 'foto colocada' : 'fotos colocadas'}` : `${bom} de ${L.length} colocadas; as outras não abrem neste navegador, mande em JPG`) + (guardou || !bom ? '' : '. Se fechar a página, coloque de novo');
  };
  $('tirar').onclick = async () => { fotos = []; try { await banco(s => s.clear()); } catch { } espalha(); troca(0); $('aviso').textContent = 'Fotos tiradas dos slides'; };
  if (!render) banco(s => s.getAll()).then(L => { if (L && L.length) { L.forEach(poeFoto); espalha(); } }).catch(() => { });
  $('antes').onclick = () => { troca(i - 1, -1); }; $('depois').onclick = () => { troca(i + 1); };
  addEventListener('keydown', e => { if (e.key === 'ArrowRight' || e.key === 'PageDown') troca(i + 1); if (e.key === 'ArrowLeft' || e.key === 'PageUp') troca(i - 1, -1); });
  if (!render) { ini = relogio(); toca(SLIDES[0]); anda(); }
  window.Slides = { prontos, ir: (id, t) => { i = SLIDES.findIndex(s => s.id === id); ant = null; relogio = () => 0; ini = -t; quadro(t); const v = SLIDES[i].v; return v ? new Promise(f => { v.onseeked = () => f(); v.currentTime = Math.min(t, (v.duration || 1) - .05); setTimeout(f, 3000); }) : null; }, quadro, troca };
}
