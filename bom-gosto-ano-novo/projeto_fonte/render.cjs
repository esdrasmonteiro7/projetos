// quadros em paralelo: node render.cjs <pasta> [t0] [t1]
const { chromium } = require('playwright'); const fs = require('fs'); const [,, out, a = 0, z = 1e9] = process.argv; fs.mkdirSync(out, { recursive: true });
const FPS = 30, sub = t => t < .2 ? 1 : t < 3.7 ? 5 : t < 4.8 ? 6 : t < 6.45 ? 3 : t < 10.9 ? 8 : 3;
(async () => { let next, end; const t0 = Date.now(); let errs = 0;
  await Promise.all([0, 1, 2, 3].map(async w => { const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } }); p.on('pageerror', e => { errs++; console.log('ERR', e.message); });
    await p.goto('file://' + __dirname + '/pagina.html'); await p.waitForFunction('window.ready||window.initError', null, { timeout: 60000 }); const ie = await p.evaluate('window.initError'); if (ie) throw ie;
    if (next === undefined) { next = Math.round(a * FPS); end = Math.min(Math.round(z * FPS), Math.round(await p.evaluate('TL.DUR') * FPS)); }
    for (;;) { const f = next++; if (f >= end) break; const t = f / FPS; await p.evaluate(([t, n]) => renderAt(t, n), [t, sub(t)]); await p.screenshot({ path: `${out}/f${String(f).padStart(4, '0')}.jpg`, type: 'jpeg', quality: 97 }); if (f % 60 === 0) console.log(f, ((Date.now() - t0) / 1000).toFixed(0) + 's'); }
    await b.close(); })); console.log('fim', end, 'quadros', errs, 'erros', ((Date.now() - t0) / 1000).toFixed(0) + 's'); })().catch(e => { console.error('ERR', e); process.exit(1); });
