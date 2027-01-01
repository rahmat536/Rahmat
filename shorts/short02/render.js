#!/usr/bin/env node
const fs = require('fs');
const path = require('path');
const http = require('http');
const { execFileSync } = require('child_process');
const puppeteer = require('puppeteer-core');

const ROOT = __dirname;
const FRAMES_DIR = path.join(ROOT, 'frames');
const PREVIEW_DIR = path.join(ROOT, 'preview');
const OUT_DIR = path.join(ROOT, 'out');
fs.mkdirSync(FRAMES_DIR, { recursive: true });
fs.mkdirSync(PREVIEW_DIR, { recursive: true });
fs.mkdirSync(OUT_DIR, { recursive: true });

const MIME = {
  '.html': 'text/html; charset=utf-8',
  '.js': 'application/javascript; charset=utf-8',
  '.json': 'application/json; charset=utf-8',
  '.jpg': 'image/jpeg',
  '.jpeg': 'image/jpeg',
  '.png': 'image/png',
};

function startServer() {
  return new Promise((resolve) => {
    const server = http.createServer((req, res) => {
      const cleanUrl = decodeURIComponent((req.url || '/').split('?')[0]);
      if (cleanUrl === '/favicon.ico') { res.writeHead(204); res.end(); return; }
      const filePath = path.join(ROOT, cleanUrl === '/' ? 'scene/index.html' : cleanUrl);
      if (!filePath.startsWith(ROOT) || !fs.existsSync(filePath)) {
        res.writeHead(404); res.end('Not found'); return;
      }
      res.writeHead(200, { 'Content-Type': MIME[path.extname(filePath).toLowerCase()] || 'application/octet-stream' });
      fs.createReadStream(filePath).pipe(res);
    });
    server.listen(0, '127.0.0.1', () => resolve({ server, port: server.address().port }));
  });
}

async function openPage(port) {
  const browser = await puppeteer.launch({
    executablePath: '/usr/bin/google-chrome',
    headless: 'new',
    args: [
      '--no-sandbox', '--disable-setuid-sandbox', '--disable-dev-shm-usage',
      '--disable-gpu-sandbox', '--window-size=1080,1920',
    ],
  });
  const page = await browser.newPage();
  await page.setViewport({ width: 1080, height: 1920, deviceScaleFactor: 1 });
  page.on('pageerror', (e) => console.error('PAGEERROR:', e.message));
  page.on('console', (m) => { if (m.type() === 'error') console.error('CONSOLE ERR:', m.text()); });
  await page.goto(`http://127.0.0.1:${port}/scene/index.html`, { waitUntil: 'networkidle0', timeout: 60000 });
  await page.waitForFunction(() => window.sceneReady === true || window.sceneError, { timeout: 30000 });
  const err = await page.evaluate(() => window.sceneError || null);
  if (err) throw new Error('Scene init error: ' + err);
  return { browser, page };
}

async function captureFrame(page, frameIdx, outPath) {
  const dataUrl = await page.evaluate((idx) => {
    window.renderFrame(idx);
    return document.getElementById('mainCanvas').toDataURL('image/png');
  }, frameIdx);
  const b64 = dataUrl.slice('data:image/png;base64,'.length);
  fs.writeFileSync(outPath, Buffer.from(b64, 'base64'));
}

async function muxVideo() {
  const timeline = JSON.parse(fs.readFileSync(path.join(ROOT, 'timeline.json'), 'utf8'));
  const master = path.join(OUT_DIR, 'wealth_desk_short02_master.mp4');
  const email = path.join(OUT_DIR, 'wealth_desk_short02_email.mp4');
  const audio = path.join(ROOT, 'audio', 'master.wav');
  const frameThumb = path.join(OUT_DIR, 'short02_thumbnail_frame.png');

  // Copy dramatic peak frame as secondary frame thumbnail
  const peakIdx = Math.min(timeline.total_frames - 1, Math.round((timeline.cues.gap_reveal + 0.8) * timeline.fps));
  const peakFile = path.join(FRAMES_DIR, `frame_${String(peakIdx).padStart(5, '0')}.png`);
  if (fs.existsSync(peakFile)) fs.copyFileSync(peakFile, frameThumb);

  // Master MP4 (1080x1920, H.264, AAC 192k, crisp & safely <50 MB)
  execFileSync('ffmpeg', [
    '-y', '-loglevel', 'error',
    '-framerate', String(timeline.fps),
    '-i', path.join(FRAMES_DIR, 'frame_%05d.png'),
    '-i', audio,
    '-c:v', 'libx264', '-preset', 'medium', '-crf', '20',
    '-maxrate', '6M', '-bufsize', '12M',
    '-pix_fmt', 'yuv420p',
    '-c:a', 'aac', '-b:a', '192k', '-ar', '48000',
    '-movflags', '+faststart', '-shortest',
    master,
  ], { stdio: 'inherit' });

  // Email MP4 (720x1280, safely <14 MB for Gmail)
  execFileSync('ffmpeg', [
    '-y', '-loglevel', 'error',
    '-i', master,
    '-vf', 'scale=720:1280',
    '-c:v', 'libx264', '-preset', 'slow', '-crf', '26',
    '-maxrate', '1800k', '-bufsize', '3600k',
    '-pix_fmt', 'yuv420p',
    '-c:a', 'aac', '-b:a', '128k', '-ar', '48000',
    '-movflags', '+faststart',
    email,
  ], { stdio: 'inherit' });

  const mMB = fs.statSync(master).size / (1024 * 1024);
  const eMB = fs.statSync(email).size / (1024 * 1024);
  console.log(`Muxed Master: ${mMB.toFixed(2)} MB | Email: ${eMB.toFixed(2)} MB`);
  if (mMB >= 50) throw new Error(`Master exceeded 50 MB: ${mMB.toFixed(2)} MB`);
  if (eMB >= 14) throw new Error(`Email MP4 exceeded 14 MB: ${eMB.toFixed(2)} MB`);
}

async function main() {
  const args = process.argv.slice(2);
  const timeline = JSON.parse(fs.readFileSync(path.join(ROOT, 'timeline.json'), 'utf8'));
  const total = timeline.total_frames;

  if (args.includes('--concat')) {
    await muxVideo();
    return;
  }

  const { server, port } = await startServer();
  try {
    if (args.includes('--preview')) {
      const { browser, page } = await openPage(port);
      const cues = timeline.cues;
      const fps = timeline.fps;
      const picks = [
        ['01_hook', Math.round((cues.hook_start + 1.8) * fps)],
        ['02_creep', Math.round((cues.creep_start + 6.2) * fps)],
        ['03_split', Math.round((cues.split_start + 2.8) * fps)],
        ['04_payoff_mid', Math.round((cues.payoff_start + 4.2) * fps)],
        ['05_gap_reveal', Math.round((cues.gap_reveal + 1.2) * fps)],
        ['06_cta', Math.round((cues.cta_start + 2.2) * fps)],
      ];
      for (const [label, idx] of picks) {
        const clamped = Math.min(total - 1, Math.max(0, idx));
        const p = path.join(PREVIEW_DIR, `preview_${label}.png`);
        await captureFrame(page, clamped, p);
        console.log(`Saved ${p} (frame ${clamped}, ${(clamped / fps).toFixed(2)}s)`);
      }
      await browser.close();
      return;
    }

    // Full 4-worker parallel frame render
    const numWorkers = 4;
    const t0 = Date.now();
    const workers = [];
    for (let w = 0; w < numWorkers; w++) {
      workers.push((async () => {
        const { browser, page } = await openPage(port);
        let done = 0;
        for (let i = w; i < total; i += numWorkers) {
          const out = path.join(FRAMES_DIR, `frame_${String(i).padStart(5, '0')}.png`);
          await captureFrame(page, i, out);
          done++;
          if (w === 0 && done % 40 === 0) {
            console.log(`Worker 0 progress: ${i}/${total} (${((Date.now() - t0) / 1000).toFixed(1)}s)`);
          }
        }
        await browser.close();
      })());
    }
    await Promise.all(workers);
    console.log(`Rendered ${total} frames in ${((Date.now() - t0) / 1000).toFixed(1)}s`);
    await muxVideo();
  } finally {
    server.close();
  }
}

main().catch((err) => { console.error(err); process.exit(1); });
