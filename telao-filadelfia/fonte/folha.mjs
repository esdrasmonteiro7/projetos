// folha de conferência dos slides: node folha.mjs <url> <pasta> [tempo] ids...
import { createRequire } from 'module'; const { chromium } = createRequire('/')('playwright');
const [url, pasta, tt, ...ids] = process.argv.slice(2);
const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 960, height: 540 } });
p.on('pageerror', e => console.log('ERRO', e.message)); p.on('requestfailed', r => console.log('falhou', r.url().slice(-40)));
await p.goto(url + '?render'); await p.waitForTimeout(1200); await p.evaluate(() => Slides.prontos); await p.addStyleTag({ content: '#controles{display:none}' });
const L = ids.length ? ids : await p.evaluate(() => SLIDES.filter(s => !s.desligado).map(s => s.id));
for (const id of L) { await p.evaluate(([i, t]) => Slides.ir(i, t), [id, +tt || 5]); await p.waitForTimeout(120); await p.screenshot({ path: `${pasta}/s_${id}.png` });
  const r = await p.evaluate(id => { const s = SLIDES.find(s => s.id === id).el, k = 960 / 1920, rs = []; for (const x of s.querySelectorAll('h2,p')) { const q = x.getBoundingClientRect(); if (q.right > 958 && !x.style.right || q.bottom > 505) rs.push(x.textContent.slice(0, 24) + ' ' + Math.round(q.right / k) + ',' + Math.round(q.bottom / k)); } return rs; }, id); if (r.length) console.log(id, 'perto da borda:', r); }
console.log(L.join(' ')); await b.close();
