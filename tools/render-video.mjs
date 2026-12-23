// Renders the advert videos in marketing/video/ad.html to MP4 (H.264, no audio) in dist/marketing/video/.
// Usage: node tools/render-video.mjs [brand|failover|staysuite] [feed|reel]
// Needs Playwright + Chromium and ffmpeg.
import { createRequire } from 'node:module';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { execFileSync } from 'node:child_process';
import path from 'node:path';
import fs from 'node:fs';
import os from 'node:os';
const { chromium } = createRequire(import.meta.url)('playwright');

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const out = path.join(root, 'dist', 'marketing', 'video');
fs.mkdirSync(out, { recursive: true });
const FPS = 25;
const ads = process.argv[2] ? [process.argv[2]] : ['brand', 'failover', 'staysuite'];
const fmts = process.argv[3] ? [process.argv[3]] : ['feed', 'reel'];
const SIZE = { feed: [1080, 1350], reel: [1080, 1920] };
const NAME = { brand: 'IVISION-Advert-Brand', failover: 'IVISION-Advert-Internet-Failover', staysuite: 'IVISION-Advert-StaySuite' };

const browser = await chromium.launch();
for (const ad of ads) for (const fmt of fmts) {
  const [w, h] = SIZE[fmt];
  const page = await browser.newPage({ viewport: { width: w, height: h } });
  const url = pathToFileURL(path.join(root, 'marketing/video/ad.html')).href + `?ad=${ad}&fmt=${fmt}`;
  await page.goto(url, { waitUntil: 'networkidle' });
  await page.evaluate(() => document.fonts.ready);
  const dur = await page.evaluate(() => window.DURATION);
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'ivs-frames-'));
  const stage = await page.$('#stage');
  for (let i = 0; i < dur * FPS; i++) {
    await page.evaluate((t) => window.seek(t), i / FPS);
    await stage.screenshot({ path: path.join(tmp, String(i).padStart(5, '0') + '.jpg'), type: 'jpeg', quality: 92 });
  }
  const file = path.join(out, `${NAME[ad]}-${fmt === 'feed' ? '4x5-feed' : '9x16-reels'}.mp4`);
  execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-framerate', String(FPS), '-i', path.join(tmp, '%05d.jpg'),
    '-c:v', 'libx264', '-profile:v', 'high', '-pix_fmt', 'yuv420p', '-crf', '20', '-preset', 'medium', '-movflags', '+faststart', file]);
  // poster frame for thumbnails (the call-to-action screen)
  execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-sseof', '-0.5', '-i', file, '-frames:v', '1', file.replace('.mp4', '-thumbnail.jpg')]);
  fs.rmSync(tmp, { recursive: true, force: true });
  console.log('mp4', path.relative(root, file));
  await page.close();
}
await browser.close();
