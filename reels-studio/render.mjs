// Renders one day of Snaker content: reels (MP4 1080x1920, 30 fps) and the feed post (PNG 1080x1350).
//
//   node reels-studio/render.mjs reels-studio/days/2026-12-24.json            everything
//   node reels-studio/render.mjs <day.json> --only chat                       one item
//   node reels-studio/render.mjs <day.json> --only chat --sheet               contact sheet only (fast check)
//   node reels-studio/render.mjs <day.json> --only chat --audio               remix the sound, keep the rendered picture
//
// Each scene is a page in scenes/ that exposes:
//   window.ready     promise, resolves when images and fonts are loaded
//   window.DURATION  seconds
//   window.seek(t)   draws the frame at time t (pure function of t, so renders are repeatable)
//   window.CUES      [{t, type, ...}] sound cues, mixed by sound.py so audio always matches the picture
import { createRequire } from 'node:module';
import { spawn, spawnSync, execSync } from 'node:child_process';
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import { fileURLToPath } from 'node:url';

const require = createRequire(import.meta.url);
let pw;
try { pw = require('playwright'); } catch { pw = require(path.join(execSync('npm root -g').toString().trim(), 'playwright')); }

const HERE = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.join(HERE, '..');
const FPS = 30;
const args = process.argv.slice(2);
const dayFile = args.find((a) => a.endsWith('.json'));
if (!dayFile) { console.error('usage: node render.mjs days/<date>.json [--only id] [--sheet]'); process.exit(1); }
const only = args.includes('--only') ? args[args.indexOf('--only') + 1] : null;
const sheet = args.includes('--sheet');
const audioOnly = args.includes('--audio');
const day = JSON.parse(fs.readFileSync(dayFile, 'utf8'));
const OUT = path.join(HERE, 'out', day.date);
fs.mkdirSync(OUT, { recursive: true });

const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.css': 'text/css', '.svg': 'image/svg+xml',
  '.png': 'image/png', '.jpg': 'image/jpeg', '.webp': 'image/webp', '.woff2': 'font/woff2', '.json': 'application/json' };
const server = http.createServer((req, res) => {
  const p = path.join(ROOT, decodeURIComponent(new URL(req.url, 'http://x').pathname));
  if (!p.startsWith(ROOT) || !fs.existsSync(p) || fs.statSync(p).isDirectory()) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { 'content-type': MIME[path.extname(p)] || 'application/octet-stream' });
  fs.createReadStream(p).pipe(res);
}).listen(0, '127.0.0.1');
await new Promise((r) => server.once('listening', r));
const base = `http://127.0.0.1:${server.address().port}/reels-studio/scenes/`;

const launch = () => pw.chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const browser = await launch();

async function open(item, size, from = browser) {
  const page = await from.newPage({ viewport: size, deviceScaleFactor: 1 });
  page.on('pageerror', (e) => { console.error(`[${item.id}]`, e.message); process.exitCode = 1; });
  page.on('console', (m) => { if (m.type() === 'error') console.error(`[${item.id}]`, m.text()); });
  page.on('response', (r) => { if (r.status() >= 400 && !r.url().endsWith('favicon.ico')) { console.error(`[${item.id}] missing ${r.url()}`); process.exitCode = 1; } });
  await page.addInitScript((i) => { window.ITEM = i; }, item);
  await page.goto(`${base}${item.scene}.html`);
  await page.evaluate(() => window.ready);
  return page;
}

async function renderReel(item) {
  const size = { width: 1080, height: 1920 };
  const first = await open(item, size);
  const { duration, cues } = await first.evaluate(() => ({ duration: window.DURATION, cues: window.CUES }));
  const total = Math.round(duration * FPS);
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), `reel-${item.id}-`));

  if (sheet) {
    const n = 18;
    for (let k = 0; k < n; k++) {
      await first.evaluate((t) => window.seek(t), ((k + 0.35) / n) * duration);
      await first.screenshot({ path: path.join(tmp, `${String(k).padStart(3, '0')}.jpg`), type: 'jpeg', quality: 88 });
    }
    const out = path.join(OUT, `${item.id}_sheet.jpg`);
    spawnSync('ffmpeg', ['-v', 'error', '-y', '-framerate', '1', '-i', path.join(tmp, '%03d.jpg'), '-vf', 'scale=300:-1,tile=9x2:padding=6', '-frames:v', '1', out], { stdio: 'inherit' });
    console.log('sheet', out);
    await first.close(); fs.rmSync(tmp, { recursive: true }); return;
  }

  const mp4 = path.join(OUT, `${item.id}.mp4`);
  const SOUND = ['-af', 'loudnorm=I=-14:TP=-2.5:LRA=9,alimiter=limit=0.74:level=false', '-ar', '48000', '-c:a', 'aac', '-b:a', '192k', '-t', String(total / FPS), '-movflags', '+faststart'];
  const mix = () => {
    const cueFile = path.join(tmp, 'cues.json'); const wav = path.join(tmp, 'sound.wav');
    const voice = item.voice && { ...item.voice, file: path.join(HERE, item.voice.file) }; // optional recorded voice, 48 kHz mono 16-bit wav
    fs.writeFileSync(cueFile, JSON.stringify({ duration: total / FPS, cues, voice, low: item.low }));
    if (spawnSync('python3', [path.join(HERE, 'sound.py'), cueFile, wav], { stdio: 'inherit' }).status !== 0) throw new Error('sound.py failed');
    return wav;
  };
  if (audioOnly) {
    const part = path.join(tmp, 'v.mp4');
    if (spawnSync('ffmpeg', ['-v', 'error', '-y', '-i', mp4, '-i', mix(), '-map', '0:v', '-map', '1:a', '-c:v', 'copy', ...SOUND, part], { stdio: 'inherit' }).status !== 0) throw new Error('ffmpeg failed');
    fs.copyFileSync(part, mp4); fs.rmSync(tmp, { recursive: true }); await first.close(); console.log(`${mp4}  new sound`); return;
  }

  const workers = item.workers || 4;
  // one browser draws all its 3D on one thread, so each worker gets its own
  const extra = await Promise.all(Array.from({ length: workers - 1 }, launch));
  const pages = [first, ...await Promise.all(extra.map((b) => open(item, size, b)))];
  let next = 0; const t0 = Date.now();
  await Promise.all(pages.map(async (page) => {
    while (next < total) {
      const f = next++;
      await page.evaluate((t) => window.seek(t), f / FPS);
      await page.screenshot({ path: path.join(tmp, `${String(f).padStart(5, '0')}.jpg`), type: 'jpeg', quality: 96 });
    }
  }));
  await Promise.all([first.close(), ...extra.map((b) => b.close())]);

  const wav = mix();
  const enc = spawnSync('ffmpeg', ['-v', 'error', '-y', '-framerate', String(FPS), '-i', path.join(tmp, '%05d.jpg'), '-i', wav,
    '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p', '-profile:v', 'high',
    '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', ...SOUND, mp4], { stdio: 'inherit' });
  if (enc.status !== 0) throw new Error('ffmpeg failed');
  fs.copyFileSync(path.join(tmp, `${String(Math.round((item.coverAt ?? 0.5) * FPS)).padStart(5, '0')}.jpg`), path.join(OUT, `${item.id}_cover.jpg`));
  fs.rmSync(tmp, { recursive: true });
  console.log(`${mp4}  ${(total / FPS).toFixed(1)} s, ${total} frames in ${Math.round((Date.now() - t0) / 1000)} s`);
}

async function renderPost(item) {
  const page = await open(item, { width: 1080, height: 1350 });
  await page.evaluate(() => window.seek(0));
  const out = path.join(OUT, `${item.id}.png`);
  await page.screenshot({ path: out });
  await page.close();
  console.log(out);
}

for (const item of [...day.reels, ...(day.posts || []).map((p) => ({ ...p, post: true }))]) {
  if (only && item.id !== only) continue;
  await (item.post ? renderPost(item) : renderReel(item));
}
fs.writeFileSync(path.join(OUT, 'captions.txt'), [...day.reels, ...(day.posts || [])].map((x) => `${x.id}\n${x.caption || ''}\n`).join('\n'));
await browser.close();
server.close();
