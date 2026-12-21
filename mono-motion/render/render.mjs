#!/usr/bin/env node
// Renderizador do Mono Motion: abre o projeto no Chromium, avança t quadro a quadro,
// salva JPEGs e junta tudo com ffmpeg (com a trilha de áudio, se houver).
//
// Uso:
//   node render/render.mjs projects/replica --out out/replica.mp4 --audio narr.m4a
//        [--from 0 --to 10] [--workers 4] [--scale 1.5] [--fps 30] [--quality 92] [--keep] [--resume]
//        [--alpha] (PNG com transparência -> .mov/.webm)  [--query bg=green] (parâmetros extras da página)
//        [--mblur 2] (renderiza N subquadros por quadro e mistura: desfoque de movimento)
import { createRequire } from 'node:module';
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const require = createRequire(import.meta.url);
let chromium;
try { ({ chromium } = require('playwright')); }
catch { ({ chromium } = require('/opt/node-tools/node_modules/playwright')); }

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');

function parseArgs(argv) {
  const a = { workers: 4, scale: 1.5, fps: 30, quality: 92, keep: false, resume: false, alpha: false, query: '', mblur: 1 };
  const pos = [];
  for (let i = 0; i < argv.length; i++) {
    const k = argv[i];
    if (k === '--keep') a.keep = true;
    else if (k === '--resume') a.resume = true;
    else if (k === '--alpha') a.alpha = true;
    else if (k.startsWith('--')) a[k.slice(2)] = argv[++i];
    else pos.push(k);
  }
  a.project = pos[0];
  for (const n of ['workers', 'scale', 'fps', 'quality', 'mblur']) a[n] = Number(a[n]);
  if (a.from !== undefined) a.from = Number(a.from);
  if (a.to !== undefined) a.to = Number(a.to);
  return a;
}

const MIME = {
  '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.mjs': 'text/javascript',
  '.css': 'text/css', '.json': 'application/json', '.png': 'image/png', '.jpg': 'image/jpeg',
  '.svg': 'image/svg+xml', '.woff2': 'font/woff2', '.woff': 'font/woff', '.ttf': 'font/ttf',
  '.otf': 'font/otf', '.m4a': 'audio/mp4', '.mp3': 'audio/mpeg', '.wav': 'audio/wav',
};

export function serve(root) {
  const server = http.createServer((req, res) => {
    const url = decodeURIComponent(req.url.split('?')[0]);
    const file = path.join(root, url);
    if (!file.startsWith(root)) { res.writeHead(403); return res.end(); }
    fs.readFile(file, (err, data) => {
      if (err) { res.writeHead(404); return res.end('not found'); }
      res.writeHead(200, { 'Content-Type': MIME[path.extname(file)] || 'application/octet-stream' });
      res.end(data);
    });
  });
  return new Promise((ok) => server.listen(0, '127.0.0.1', () => ok(server)));
}

async function openProject(browser, url, scale, query = '') {
  const page = await browser.newPage({ viewport: { width: 720, height: 1280 }, deviceScaleFactor: scale });
  page.on('pageerror', (e) => console.error('[page error]', e.message));
  await page.goto(url + '?render=1' + (query ? '&' + query : ''));
  await page.waitForFunction(() => window.__ready === true, null, { timeout: 120000 });
  await page.evaluate(() => document.fonts.ready);
  return page;
}

async function worker(id, frames, url, opts, framesDir) {
  const browser = await chromium.launch({
    args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--font-render-hinting=none'],
  });
  const page = await openProject(browser, url, opts.scale, opts.query);
  const ext = opts.alpha ? 'png' : 'jpg';
  let done = 0;
  for (const i of frames) {
    const file = path.join(framesDir, String(i).padStart(5, '0') + '.' + ext);
    if (fs.existsSync(file)) { done++; continue; } // retomada
    await page.evaluate((t) => window.__seek(t), i / (opts.fps * opts.mblur));
    const buf = opts.alpha ? await page.screenshot({ type: 'png', omitBackground: true }) : await page.screenshot({ type: 'jpeg', quality: opts.quality });
    fs.writeFileSync(file + '.tmp', buf);
    fs.renameSync(file + '.tmp', file);
    done++;
    if (done % 60 === 0) console.log(`[w${id}] ${done}/${frames.length}`);
  }
  await browser.close();
}

async function main() {
  const opts = parseArgs(process.argv.slice(2));
  if (!opts.project) { console.error('informe o diretório do projeto'); process.exit(1); }
  const projDir = path.resolve(opts.project);
  const rel = path.relative(ROOT, projDir).split(path.sep).join('/');
  const server = await serve(ROOT);
  const url = `http://127.0.0.1:${server.address().port}/${rel}/index.html`;

  // Descobre a duração do projeto.
  const probe = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const p0 = await openProject(probe, url, 1, opts.query);
  const duration = await p0.evaluate(() => window.__duration);
  await probe.close();

  const from = opts.from ?? 0;
  const to = Math.min(opts.to ?? duration, duration);
  const R = opts.fps * opts.mblur; // subquadros para desfoque de movimento
  const f0 = Math.round(from * R), f1 = Math.round(to * R);
  const all = []; for (let i = f0; i < f1; i++) all.push(i);

  const name = path.basename(projDir);
  const tag = (opts.alpha ? '_alpha' : '') + (opts.query ? '_' + opts.query.replace(/[^a-z0-9]+/gi, '_') : '');
  const framesDir = path.join(ROOT, '.frames', name + tag);
  fs.mkdirSync(framesDir, { recursive: true });
  const ext = opts.alpha ? 'png' : 'jpg';
  if (!opts.resume) for (const i of all) fs.rmSync(path.join(framesDir, String(i).padStart(5, '0') + '.' + ext), { force: true });
  const n = Math.max(1, Math.min(opts.workers, all.length));
  const chunk = Math.ceil(all.length / n);
  console.log(`render ${name}: ${all.length} quadros (${from}s–${to}s) em ${n} workers`);
  const t0 = Date.now();
  await Promise.all(Array.from({ length: n }, (_, k) => worker(k, all.slice(k * chunk, (k + 1) * chunk), url, opts, framesDir)));
  console.log(`quadros prontos em ${((Date.now() - t0) / 1000).toFixed(1)}s`);
  server.close();

  const out = path.resolve(opts.out || path.join(ROOT, 'out', name + '.mp4'));
  fs.mkdirSync(path.dirname(out), { recursive: true });
  const ff = ['-y', '-hide_banner', '-loglevel', 'error', '-framerate', String(R), '-start_number', String(f0),
    '-i', path.join(framesDir, '%05d.' + ext)];
  if (opts.audio) ff.push('-ss', String(from), '-t', String(to - from), '-i', path.resolve(opts.audio));
  // desfoque de movimento: média de N subquadros consecutivos e fica 1 a cada N (obturador 360°/N... suave)
  if (opts.mblur > 1) ff.push('-vf', `tmix=frames=${opts.mblur},framestep=${opts.mblur}`);
  ff.push('-frames:v', String(Math.floor(all.length / opts.mblur)));
  if (opts.alpha && out.endsWith('.webm')) ff.push('-c:v', 'libvpx-vp9', '-pix_fmt', 'yuva420p', '-b:v', '0', '-crf', '24', '-row-mt', '1');
  else if (opts.alpha) ff.push('-c:v', 'png', '-pix_fmt', 'rgba'); // .mov com canal alfa (editores de vídeo)
  else ff.push('-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-movflags', '+faststart');
  if (opts.audio) ff.push('-c:a', 'aac', '-b:a', '192k', '-shortest');
  ff.push(out);
  const r = spawnSync('ffmpeg', ff, { stdio: 'inherit' });
  if (r.status !== 0) process.exit(r.status || 1);
  if (!opts.keep && opts.from === undefined && opts.to === undefined) fs.rmSync(framesDir, { recursive: true, force: true });
  console.log('ok ->', out);
}

if (process.argv[1] === fileURLToPath(import.meta.url)) main().catch((e) => { console.error(e); process.exit(1); });
