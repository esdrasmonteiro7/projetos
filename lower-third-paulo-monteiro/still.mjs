import { chromium } from 'playwright';
const times = process.argv.slice(2).map(Number);
const b = await chromium.launch();
const p = await b.newPage({ viewport: { width: 1920, height: 1080 } });
p.on('pageerror', (e) => console.log('pageerror:', e.message));
p.on('console', (m) => { if (m.type() === 'error') console.log('console:', m.text()); });
await p.goto('http://127.0.0.1:8766/index.html?preview');
await p.waitForFunction('window.ready === true', null, { timeout: 60000 });
for (const t of times) { await p.evaluate((t) => window.renderFrame(t), t); await p.screenshot({ path: `st_${t.toFixed(2)}.png` }); }
await b.close();
