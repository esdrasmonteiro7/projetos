// passa a volta inteira acelerando o relogio da pagina, testa fotos, teclas, 10 minutos finais e depois da virada
import { createRequire } from 'module'; const { chromium } = createRequire('/')('playwright');
const [url, fotos, pasta] = process.argv.slice(2); const b = await chromium.launch({ args: ['--autoplay-policy=no-user-gesture-required'] });
const cx = await b.newContext({ viewport: { width: 960, height: 540 } }), p = await cx.newPage(); const E = [];
p.on('pageerror', e => E.push(e.message)); p.on('requestfailed', r => E.push('falhou ' + r.url().slice(-40)));
await p.addInitScript(() => { const o = performance.now.bind(performance), ini = o(); window.VEL = 1; let b0 = ini, a0 = ini; window.acelera = v => { const n = performance.now(); a0 = n; b0 = o(); window.VEL = v; }; performance.now = () => a0 + (o() - b0) * window.VEL; });
await p.goto(url); await p.waitForTimeout(800);
const visto = () => p.evaluate(() => [...document.querySelectorAll('#telas .s')].filter(e => e.style.visibility === 'visible').map(e => e.dataset.id));
const volta = async s => { const L = []; const fim = Date.now() + s * 1000; while (Date.now() < fim) { const v = await visto(); if (v.length === 1 && L.at(-1) !== v[0]) L.push(v[0]); await p.waitForTimeout(25); } return L; };
await p.evaluate(() => acelera(12)); console.log('volta:', (await volta(24)).join(' > ')); await p.evaluate(() => acelera(1));
await p.setInputFiles('#escolhe', ['0.jpg', '1.jpg', '2.jpg', 'ruim.heic'].map(f => fotos + '/' + f)); await p.waitForFunction(() => /colocad/.test($('aviso').textContent), null, { timeout: 20000 });
console.log('fotos:', await p.evaluate(() => $('aviso').textContent), '|', await p.evaluate(() => SLIDES.map(s => s.id).join(' '))); await p.waitForTimeout(1500); await p.screenshot({ path: pasta + '/foto1.png' });
await p.click('#depois'); await p.waitForTimeout(1500); await p.click('#antes'); await p.waitForTimeout(1400); console.log('próximo e anterior:', await visto());
await p.reload(); await p.waitForTimeout(1500); console.log('depois de recarregar:', await p.evaluate(() => SLIDES.filter(s => s.foto).length), 'fotos'); await p.click('#tirar'); await p.waitForTimeout(500); console.log('tiradas:', await p.evaluate(() => SLIDES.filter(s => s.foto).length));
await p.evaluate(() => Hora.testar(300)); await p.waitForTimeout(3000); console.log('5 min antes:', await visto()); await p.screenshot({ path: pasta + '/reta.png' });
await p.evaluate(() => { Hora.testar(-200); acelera(12); }); console.log('depois da virada:', (await volta(14)).join(' > ')); console.log('erros:', E.length ? E : 'nenhum'); await b.close();
