// uso: node foto.mjs <url> <saida.png> <larg> <alt> [segundos que faltam para a virada] [espera ms]
import { createRequire } from 'module'; const { chromium } = createRequire('/')('playwright');
const [url, out, w, h, falta, esp] = process.argv.slice(2);
const b = await chromium.launch({ args: ['--autoplay-policy=no-user-gesture-required'] }), p = await b.newPage({ viewport: { width: +w, height: +h } });
p.on('pageerror', e => console.log('ERRO', e.message)); p.on('console', m => m.type() === 'error' && console.log('console', m.text())); p.on('requestfailed', r => console.log('falhou', r.url().slice(0, 90)));
await p.goto(url); await p.waitForLoadState('networkidle').catch(() => { });
if (falta && falta !== '-') await p.evaluate(f => { Hora.testar(f); }, +falta);
await p.waitForTimeout(+(esp || 1500)); await p.screenshot({ path: out });
console.log(out.split('/').pop(), await p.evaluate(() => JSON.stringify({ t: document.getElementById('hm')?.textContent, aviso: document.getElementById('aviso')?.textContent, rolagemX: document.documentElement.scrollWidth - innerWidth })));
await b.close();
