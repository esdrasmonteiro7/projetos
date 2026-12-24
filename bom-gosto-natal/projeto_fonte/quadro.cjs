// node shot.cjs <saida.png> <escala> <t1,t2,...|flyer>
const { chromium } = require('playwright'); const [,, out, s, ts] = process.argv;
(async () => { const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  p.on('pageerror', e => console.log('ERR', e.message)); await p.goto('file://' + __dirname + '/pagina.html?s=' + s); await p.waitForFunction('window.ready||window.initError', null, { timeout: 60000 }); console.log(await p.evaluate('window.initError||"ok"'));
  const sz = await p.evaluate(() => [L.l1, L.l2, L.l3, L.l4, L.title].map(q => Math.round(q.size) + ':' + Math.round(q.cap))); console.log(sz.join(' '), 'msg', await p.evaluate(() => L.msg.map(q => Math.round(q.w)).join()));
  for (const t of ts.split(',')) { const t0 = Date.now(); if (t === 'flyer') await p.evaluate(() => renderFlyer()); else await p.evaluate(t => renderAt(t), +t); await p.screenshot({ path: ts.includes(',') ? out.replace('.png', `_${t}.png`) : out }); console.log(t, Date.now() - t0, 'ms'); } await b.close(); })();
