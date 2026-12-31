// Hora de Manaus, conferida com o servidor, e a virada automática (vídeo da contagem).
const FUSO = 'America/Manaus';
const $ = id => document.getElementById(id);
const Hora = (() => {
  let delta = 0, teste = null, fonte = 'aparelho', ouvintes = [];
  const agora = () => teste ? teste.base + Date.now() - teste.ini : Date.now() + delta;
  const partes = (t = agora()) => {
    const o = {};
    for (const p of new Intl.DateTimeFormat('pt-BR', { timeZone: FUSO, hourCycle: 'h23', year: 'numeric', month: 'numeric', day: 'numeric', hour: '2-digit', minute: '2-digit', second: '2-digit' }).formatToParts(t)) o[p.type] = +p.value;
    return o;
  };
  // O cabeçalho Date só tem segundos inteiros: várias amostras fecham o intervalo.
  async function conferir() {
    if (!/^http/.test(location.protocol)) return;
    let lo = -Infinity, hi = Infinity, n = 0, primeira = null, ultima = null;
    for (let i = 0; i < 9; i++) {
      try {
        const a = performance.now(), r = await fetch('hora.txt', { cache: 'no-store' }), b = performance.now();
        const d = Date.parse(r.headers.get('date')), idade = +(r.headers.get('age') || 0);
        if (r.ok && d && !idade && b - a < 1500) { lo = Math.max(lo, d - b); hi = Math.min(hi, d + 1000 - a); n++; primeira ??= [d, a]; ultima = [d, a]; }
      } catch { }
      await new Promise(f => setTimeout(f, 430));
    }
    // A hora do servidor tem de andar junto com o tempo real; resposta guardada em cache não anda.
    if (n < 6 || lo > hi || Math.abs((ultima[0] - primeira[0]) - (ultima[1] - primeira[1])) > 1100) return;
    const novo = (lo + hi) / 2 + performance.now() - Date.now();
    delta = Math.abs(novo) < 700 ? 0 : novo; fonte = 'internet'; ouvintes.forEach(f => f());
  }
  let salto = Date.now() - performance.now();
  setInterval(() => { const s = Date.now() - performance.now(); if (Math.abs(s - salto) > 600) conferir(); salto = s; }, 5000);
  setInterval(conferir, 600000); setTimeout(conferir, 800);
  return {
    agora, partes, conferir, get fonte() { return fonte; }, get emTeste() { return !!teste; }, aoConferir: f => ouvintes.push(f),
    alvo: () => Date.UTC(partes().year + 1, 0, 1, 4),                       // 00:00 em Manaus (UTC-4, sem horário de verão)
    testar(faltam) { teste = { base: Date.UTC(2027, 0, 1, 4) - faltam * 1000, ini: Date.now() }; }, parar() { teste = null; }
  };
})();

const VIRADA = Date.UTC(2027, 0, 1, 4), DURACAO = 60;                       // o vídeo é o da virada de 2027
const falta = () => VIRADA - Hora.agora();                                  // ms até a meia-noite

const Virada = (() => {
  const v = $('virada'), cx = $('cena-virada'), n = $('numero'); let url = null, pedindo = false, rodando = false, fim = false;
  async function baixar() {
    if (url || pedindo) return; pedindo = true;
    if (!/^http/.test(location.protocol)) { url = v.src = v.dataset.src; v.load(); return; }        // aberto de uma pasta ou pen drive
    try { const r = await fetch(v.dataset.src); if (!r.ok) throw 0; const b = await r.blob(); url = URL.createObjectURL(new Blob([b], { type: 'video/mp4' })); v.src = url; v.load(); }
    catch { setTimeout(() => { pedindo = false; }, 8000); }
  }
  async function tocar(t) {
    rodando = true; v.currentTime = Math.max(0, t); v.muted = false;
    try { await v.play(); $('som').hidden = true; } catch { v.muted = true; $('som').hidden = false; try { await v.play(); } catch { rodando = false; } }
  }
  function passo() {
    const f = falta() / 1000, t = 10 - f;
    if (f < 3 * 3600 && f > -DURACAO) baixar();
    const ativo = t >= 0 && t < DURACAO + 14;                               // segura o último quadro por alguns segundos
    if (ativo && !rodando && !fim && v.readyState >= 2 && t < DURACAO - 1) tocar(t);
    if (rodando && !v.paused && !v.ended) { const e = t - v.currentTime; if (Math.abs(e) > .7) v.currentTime = t; else v.playbackRate = Math.abs(e) < .04 ? 1 : 1 + Math.max(-.08, Math.min(.08, e * .6)); }
    const tem = rodando && v.readyState >= 2;
    cx.classList.toggle('on', ativo); v.style.opacity = tem ? 1 : 0;
    n.textContent = tem || !ativo ? '' : f > 0 ? Math.ceil(f) : '2027';    // reserva, se o vídeo não carregar
    if (ativo) fim = false;
    else if (rodando) { rodando = false; v.pause(); $('som').hidden = true; if (Hora.emTeste) Hora.parar(); }
    else if (Hora.emTeste && t > DURACAO + 14) Hora.parar();
  }
  setInterval(passo, 50);
  $('som').onclick = () => { v.muted = false; $('som').hidden = true; };
  return { baixar, testar() { baixar(); const ok = () => { Hora.testar(14); }; v.readyState >= 3 ? ok() : (v.addEventListener('canplay', ok, { once: true }), setTimeout(() => { if (!Hora.emTeste) ok(); }, 25000)); }, sair() { fim = true; rodando = false; v.pause(); Hora.parar(); cx.classList.remove('on'); $('som').hidden = true; } };
})();

// Um só passo por segundo, preso à virada do segundo, para tudo o que mostra a hora
const pl = (n, s) => `${n} ${s}${n === 1 ? '' : 's'}`, d2 = n => String(n).padStart(2, '0');
const quanto = f => { const mi = Math.ceil(f / 60), H = Math.floor(mi / 60), M = mi % 60; return `${mi === 1 || mi === 60 ? 'Falta' : 'Faltam'} <b>${[H && pl(H, 'hora'), M && pl(M, 'minuto')].filter(Boolean).join(' e ')}</b>`; };
const passos = []; let ultimo = null;
function aCadaSegundo(f) { passos.push(f); const t = Hora.agora(); f(t, Hora.partes(t)); }
(function anda() {
  const t = Hora.agora(), s = Math.floor(t / 1000);
  if (s !== ultimo) { ultimo = s; const p = Hora.partes(t); for (const f of passos) f(t, p); }
  setTimeout(anda, Math.min(250, 1000 - t % 1000 + 4));
})();

// Mostrador 3D: placa, marcas acesas até o segundo atual e ponteiros com a sombra sempre para o mesmo lado
function Mostrador(el) {
  el.setAttribute('role', 'img'); el.setAttribute('aria-label', 'Relógio com a hora de Manaus');
  const im = (n, c = '') => `<img src="${(window.ARQ || {})[n] || n + '.webp'}" alt="" class="${c}">`;
  el.innerHTML = im('mostrador') + im('aceso', 'aceso') + [['hora', .7], ['minuto', .95], ['segundo', 1.2]].map(([n, y]) => `<div class="g" style="transform:translate(${y * .55}%,${y}%)"><div class="g ${n === 'segundo' ? 't' : ''}" data-p="${n}">${im(n + '-sombra')}</div></div><div class="g ${n === 'segundo' ? 't' : ''}" data-p="${n}">${im(n)}</div>`).join('');
  const gira = (n, a) => { for (const g of el.querySelectorAll(`[data-p=${n}]`)) g.style.transform = `rotate(${a}deg)`; }, luz = el.querySelector('.aceso'); let base = null, antes = 0;
  aCadaSegundo((t, p) => {
    const s = Math.floor(t / 1000); if (base === null || Math.abs(s - antes) > 2) base = s - p.second; antes = s;
    gira('segundo', (s - base) * 6); gira('minuto', p.minute * 6 + p.second * .1); gira('hora', (p.hour % 12) * 30 + p.minute * .5 + p.second / 120);
    luz.style.maskImage = luz.style.webkitMaskImage = `conic-gradient(from 3deg,#000 0 ${p.second * 6}deg,#0000 0)`;
  });
}

// Poeira dourada, leve para computador fraco
function Poeira(c, n = 46) {
  const x = c.getContext('2d'); let W, H, P;
  const monta = () => { W = c.width = innerWidth / 2; H = c.height = innerHeight / 2; P = Array.from({ length: n }, (_, i) => ({ x: Math.random() * W, y: Math.random() * H, r: .5 + Math.random() ** 3 * 2.6, v: .05 + Math.random() * .16, f: i })); };
  monta(); addEventListener('resize', monta); if (matchMedia('(prefers-reduced-motion:reduce)').matches) return;
  setInterval(() => {
    if (document.hidden) return; const t = performance.now() / 1000; x.clearRect(0, 0, W, H);
    for (const p of P) { p.y -= p.v; if (p.y < -5) { p.y = H + 5; p.x = Math.random() * W; } x.globalAlpha = .18 + .3 * (1 + Math.sin(t * .8 + p.f)) / 2; x.fillStyle = p.f % 3 ? '#fff3a0' : '#fef011'; x.beginPath(); x.arc(p.x + Math.sin(t * .3 + p.f) * 7, p.y, p.r, 0, 7); x.fill(); }
  }, 50);
}

// Tela cheia, tela sempre ligada e controles que somem sozinhos
{
  const raiz = document.documentElement; let trava = null, quieto;
  const acordado = async () => { try { if (!document.hidden && (!trava || trava.released)) trava = await navigator.wakeLock.request('screen'); } catch { } };
  document.addEventListener('visibilitychange', acordado);
  const mexeu = () => { raiz.classList.remove('quieto'); clearTimeout(quieto); quieto = setTimeout(() => { if (document.fullscreenElement) raiz.classList.add('quieto'); }, 3500); };
  for (const e of ['mousemove', 'pointerdown', 'keydown', 'fullscreenchange']) document.addEventListener(e, mexeu);
  const cheia = async () => { try { document.fullscreenElement ? await document.exitFullscreen() : await raiz.requestFullscreen({ navigationUI: 'hide' }); } catch { $('aviso').textContent = 'Este navegador não deixou abrir em tela cheia. Aperte F11 no computador.'; } acordado(); if (falta() > -DURACAO * 1000) Virada.baixar(); };
  $('cheia').onclick = cheia; document.addEventListener('fullscreenchange', () => $('cheia').textContent = document.fullscreenElement ? 'Sair da tela cheia' : 'Tela cheia');
  addEventListener('keydown', e => { if (e.key === 'f' || e.key === 'F') cheia(); if (e.key === 'Escape' && Hora.emTeste) Virada.sair(); });
  $('testar').onclick = () => { if (Hora.emTeste) return Virada.sair(); $('aviso').textContent = 'Carregando o vídeo da virada…'; Virada.testar(); };
  const estado = () => { if (Hora.emTeste) $('aviso').textContent = 'Teste da virada'; else if (!/Carregando|navegador/.test($('aviso').textContent)) $('aviso').textContent = Hora.fonte === 'internet' ? 'Hora conferida pela internet' : 'Hora deste computador'; $('testar').textContent = Hora.emTeste ? 'Parar o teste' : 'Testar a virada'; };
  setInterval(() => { if (Hora.emTeste) $('aviso').textContent = ''; estado(); }, 500);
  acordado(); mexeu();
}
