#!/usr/bin/env node
// Tira fotos de tempos específicos de um projeto (para comparar com a referência).
// Uso: node render/still.mjs projects/replica 1.5 3 4.25 --out /tmp/stills [--scale 1]
import { createRequire } from 'node:module';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { serve } from './render.mjs';
const require = createRequire(import.meta.url);
let chromium;
try { ({ chromium } = require('playwright')); } catch { ({ chromium } = require('/opt/node-tools/node_modules/playwright')); }
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const args = process.argv.slice(2);
const opt = { out: path.join(ROOT, 'out', 'stills'), scale: 1, alpha: false, query: '' };
const times = [];
let proj;
for (let i = 0; i < args.length; i++) {
  if (args[i] === '--out') opt.out = args[++i];
  else if (args[i] === '--scale') opt.scale = Number(args[++i]);
  else if (args[i] === '--alpha') opt.alpha = true;
  else if (args[i] === '--query') opt.query = args[++i];
  else if (!proj) proj = args[i];
  else times.push(Number(args[i]));
}
const rel = path.relative(ROOT, path.resolve(proj)).split(path.sep).join('/');
const server = await serve(ROOT);
const browser = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const page = await browser.newPage({ viewport: { width: 720, height: 1280 }, deviceScaleFactor: opt.scale });
page.on('pageerror', (e) => console.error('[page error]', e.message));
page.on('console', (m) => { if (m.type() === 'error') console.error('[console]', m.text()); });
await page.goto(`http://127.0.0.1:${server.address().port}/${rel}/index.html?render=1${opt.query ? '&' + opt.query : ''}`);
await page.waitForFunction(() => window.__ready === true, null, { timeout: 120000 });
fs.mkdirSync(opt.out, { recursive: true });
for (const t of times) {
  await page.evaluate((x) => window.__seek(x), t);
  const f = path.join(opt.out, `t_${t.toFixed(2)}.png`);
  await page.screenshot({ path: f, omitBackground: opt.alpha });
  console.log(f);
}
await browser.close(); server.close();
