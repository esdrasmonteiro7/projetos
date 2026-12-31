// abre a pagina, simula 14 s antes da virada e mede o video contra o relogio
import { createRequire } from 'module'; const { chromium } = createRequire('/')('playwright');
const [url, pasta] = process.argv.slice(2);
const b = await chromium.launch({ args: ['--autoplay-policy=no-user-gesture-required'] }), p = await b.newPage({ viewport: { width: 1280, height: 720 } });
p.on('pageerror', e => console.log('ERRO', e.message)); await p.goto(url);
console.log('h264:', await p.evaluate(() => document.createElement('video').canPlayType('video/mp4; codecs="avc1.640029, mp4a.40.2"')));
await p.click('#testar'); await p.waitForFunction(() => Hora.emTeste, null, { timeout: 30000 });
const L = []; for (let i = 0; i < 40; i++) {
  const s = await p.evaluate(() => { const v = document.getElementById('virada'), q = v.getVideoPlaybackQuality(); return { falta: falta() / 1000, v: v.currentTime, on: document.getElementById('cena-virada').classList.contains('on'), op: v.style.opacity, n: document.getElementById('numero').textContent, mudo: v.muted, perdidos: q.droppedVideoFrames + '/' + q.totalVideoFrames }; });
  L.push(s); if (i === 6 || i === 22 || i === 30) await p.screenshot({ path: `${pasta}/v${i}.png` }); await p.waitForTimeout(500);
}
for (const s of L.filter((_, i) => i % 3 === 0)) console.log('falta', s.falta.toFixed(2), 'video', s.v.toFixed(2), 'erro', s.on && s.v ? (10 - s.falta - s.v).toFixed(3) : '-', 'cena', s.on, 'op', s.op, 'num', s.n, 'mudo', s.mudo, 'perdidos', s.perdidos);
await p.click('#testar', { force: true }).catch(() => { }); await b.close();
