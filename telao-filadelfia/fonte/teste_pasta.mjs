// abre as paginas direto da pasta (sem internet), como num pen drive
import { createRequire } from 'module'; const { chromium } = createRequire('/')('playwright'); const S = process.argv[2];
const b = await chromium.launch({ args: ['--autoplay-policy=no-user-gesture-required'] });
await Promise.all(['relogio', 'slides'].map(async n => { const c = await b.newContext({ viewport: { width: 1280, height: 720 }, offline: true }), p = await c.newPage(), E = []; p.on('pageerror', e => E.push(e.message)); p.on('requestfailed', r => E.push('falhou ' + r.url().slice(-30)));
  await p.goto('file://' + S + '/' + n + '/index.html'); await p.waitForTimeout(1500); const f = await p.evaluate(() => [...document.fonts].map(f => f.family + ':' + f.status).join(' ')), im = await p.evaluate(() => [...document.images].filter(i => !i.naturalWidth).length);
  await p.click('#testar'); await p.waitForFunction(() => Hora.emTeste, null, { timeout: 30000 }); await p.waitForTimeout(16500);
  console.log(n, '| fontes', f, '| imagens quebradas', im, '| vídeo', await p.evaluate(() => { const v = $('virada'); return v.currentTime.toFixed(2) + ' s, falta ' + (falta() / 1000).toFixed(2) + ', opacidade ' + v.style.opacity; }), '| erros', E.length ? E : 'nenhum'); }));
await b.close();
