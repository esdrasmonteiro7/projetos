// node gerar.cjs <saida.png> foto=/caminho/foto.jpg nome=NOME sobrenome=Sobrenome data="00 DE MÊS" [x= y= l=]
const { chromium } = require('playwright'), path = require('path');
(async () => {
  const [out, ...kv] = process.argv.slice(2), q = new URLSearchParams(kv.map(s => { const i = s.indexOf('='); return [s.slice(0, i), s.slice(i + 1)]; }));
  if (q.get('foto')) q.set('foto', 'file://' + path.resolve(q.get('foto')));
  const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  p.on('pageerror', e => { console.error(e.message); process.exitCode = 1; });
  await p.goto('file://' + __dirname + '/flyer.html?' + q);
  await p.evaluate(async () => { await Promise.all(['700 50px Pop', '300 50px Pop', '50px Out', '50px Syn', '50px Scr'].map(f => document.fonts.load(f, 'ÁaÊ'))); await Promise.all([...document.querySelectorAll('image')].map(i => i.decode())); ajusta(); });
  await p.waitForTimeout(300); await p.screenshot({ path: out }); await b.close();
})();
