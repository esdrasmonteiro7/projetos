import { chromium } from 'playwright';
const FPS = 60;
const b = await chromium.launch();
const p = await b.newPage({ viewport: { width: 1920, height: 1080 } });
p.on('pageerror', (e) => console.log('pageerror:', e.message));
await p.goto('http://127.0.0.1:8767/index.html');
await p.waitForFunction('window.ready === true', null, { timeout: 60000 });
const N = Math.round((await p.evaluate(() => window.DUR)) * FPS);
const t0 = Date.now();
for (let f = 0; f < N; f++) {
  await p.evaluate(([t, f]) => window.renderFrame(t, f), [f / FPS, f]);
  await p.screenshot({ path: `frames/f_${String(f).padStart(4, '0')}.png`, omitBackground: true });
}
console.log('frames', N, 'in', ((Date.now() - t0) / 1000).toFixed(1), 's');
await b.close();
