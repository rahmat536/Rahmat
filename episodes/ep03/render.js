#!/usr/bin/env node
/**
 * Deterministic headless Chrome renderer for The Wealth Desk — Ep. 03.
 * Supports:
 *   node render.js --preview             (renders keyframe QA PNGs into out/preview_*.png)
 *   node render.js --range START END     (renders PNG frames [START, END) into frames/)
 *   node render.js --concat              (encodes master MP4 + <14 MB email MP4 + studio thumbnail)
 */

const fs = require('fs');
const path = require('path');
const http = require('http');
const { execFileSync } = require('child_process');
const puppeteer = require('puppeteer-core');

const ROOT = __dirname;
const FRAMES_DIR = path.join(ROOT, 'frames');
const OUT_DIR = path.join(ROOT, 'out');
fs.mkdirSync(FRAMES_DIR, { recursive: true });
fs.mkdirSync(OUT_DIR, { recursive: true });

const MIME = {
  '.html': 'text/html; charset=utf-8',
  '.js': 'application/javascript; charset=utf-8',
  '.json': 'application/json; charset=utf-8',
  '.png': 'image/png',
  '.jpg': 'image/jpeg',
  '.css': 'text/css',
};

function startServer() {
  return new Promise((resolve) => {
    const server = http.createServer((req, res) => {
      const cleanUrl = (req.url || '/').split('?')[0];
      const filePath = path.join(ROOT, cleanUrl === '/' ? 'scene/index.html' : cleanUrl);
      if (!filePath.startsWith(ROOT) || !fs.existsSync(filePath)) {
        res.writeHead(404); res.end('Not found'); return;
      }
      const ext = path.extname(filePath);
      res.writeHead(200, { 'Content-Type': MIME[ext] || 'application/octet-stream' });
      fs.createReadStream(filePath).pipe(res);
    });
    server.listen(0, '127.0.0.1', () => {
      resolve({ server, port: server.address().port });
    });
  });
}

async function openPage(port) {
  const browser = await puppeteer.launch({
    executablePath: '/usr/bin/google-chrome',
    headless: 'new',
    args: [
      '--no-sandbox',
      '--disable-setuid-sandbox',
      '--disable-dev-shm-usage',
      '--use-gl=angle',
      '--use-angle=swiftshader-webgl',
      '--enable-unsafe-swiftshader',
      '--ignore-gpu-blocklist',
      '--window-size=1280,720',
    ],
  });
  const page = await browser.newPage();
  await page.setViewport({ width: 1280, height: 720, deviceScaleFactor: 1 });
  page.on('pageerror', (e) => console.error('PAGEERROR:', e.message));
  page.on('console', (m) => { if (m.type() === 'error') console.error('CONSOLE ERR:', m.text()); });
  await page.goto(`http://127.0.0.1:${port}/scene/index.html`, { waitUntil: 'networkidle0', timeout: 60000 });
  await page.waitForFunction(() => window.sceneReady === true, { timeout: 30000 });
  return { browser, page };
}

async function main() {
  const args = process.argv.slice(2);

  if (args.includes('--concat')) {
    const masterMp4 = path.join(OUT_DIR, 'wealth_desk_ep03_master.mp4');
    const emailMp4 = path.join(OUT_DIR, 'wealth_desk_ep03_email.mp4');
    const audioWav = path.join(ROOT, 'audio', 'master.wav');
    const thumbStudio = path.join(OUT_DIR, 'thumbnail_ep03_studio.png');

    // Clean wide-shot studio thumbnail from frame 48 (hook screen + Maya speaking)
    const srcThumb = path.join(FRAMES_DIR, 'frame_00048.png');
    if (fs.existsSync(srcThumb)) fs.copyFileSync(srcThumb, thumbStudio);

    console.log('Encoding master 1280x720 @ 24fps MP4...');
    execFileSync('ffmpeg', [
      '-y', '-framerate', '24',
      '-i', path.join(FRAMES_DIR, 'frame_%05d.png'),
      '-i', audioWav,
      '-c:v', 'libx264', '-preset', 'medium', '-crf', '20',
      '-pix_fmt', 'yuv420p',
      '-c:a', 'aac', '-b:a', '192k',
      '-movflags', '+faststart', '-shortest',
      masterMp4,
    ], { stdio: 'inherit' });

    console.log('Encoding <14 MB email MP4...');
    execFileSync('ffmpeg', [
      '-y', '-i', masterMp4,
      '-c:v', 'libx264', '-preset', 'slow', '-crf', '26',
      '-maxrate', '1100k', '-bufsize', '2200k',
      '-pix_fmt', 'yuv420p',
      '-c:a', 'aac', '-b:a', '128k',
      '-movflags', '+faststart',
      emailMp4,
    ], { stdio: 'inherit' });

    const mSize = (fs.statSync(masterMp4).size / 1e6).toFixed(2);
    const eSize = (fs.statSync(emailMp4).size / 1e6).toFixed(2);
    console.log(`Master: ${masterMp4} (${mSize} MB)`);
    console.log(`Email:  ${emailMp4} (${eSize} MB)`);
    return;
  }

  const { server, port } = await startServer();
  const { browser, page } = await openPage(port);
  const totalFrames = await page.evaluate(() => window.getTotalFrames());

  try {
    if (args.includes('--preview')) {
      const timeline = JSON.parse(fs.readFileSync(path.join(ROOT, 'timeline.json'), 'utf8'));
      const picks = [
        { name: '01_hook', f: 48 },
        { name: '02_loan_breakdown', f: Math.round((timeline.segments[1].start + 3.5) * 24) },
        { name: '03_depreciation', f: Math.round((timeline.segments[2].start + 4.0) * 24) },
        { name: '04_coin_compounding', f: Math.round((timeline.events.coin_drop_time + 0.85) * 24) },
        { name: '05_million_reveal', f: Math.round((timeline.segments[5].start + 3.2) * 24) },
        { name: '06_cta_badges', f: Math.round((timeline.events.subscribe_time + 0.9) * 24) },
      ];
      for (const p of picks) {
        const idx = Math.min(totalFrames - 1, Math.max(0, p.f));
        await page.evaluate((i) => window.renderFrame(i), idx);
        const outFile = path.join(OUT_DIR, `preview_${p.name}.png`);
        await page.screenshot({ path: outFile, type: 'png' });
        console.log(`Preview saved: ${outFile} (frame ${idx})`);
      }
      return;
    }

    const rIdx = args.indexOf('--range');
    const start = rIdx >= 0 ? parseInt(args[rIdx + 1], 10) : 0;
    const end = rIdx >= 0 ? Math.min(totalFrames, parseInt(args[rIdx + 2], 10)) : totalFrames;
    console.log(`Worker rendering frames [${start}, ${end}) of ${totalFrames}...`);

    for (let f = start; f < end; f++) {
      await page.evaluate((i) => window.renderFrame(i), f);
      const outPath = path.join(FRAMES_DIR, `frame_${String(f).padStart(5, '0')}.png`);
      await page.screenshot({ path: outPath, type: 'png' });
      if ((f - start) % 100 === 0 || f === end - 1) {
        console.log(`  [${start}-${end}] frame ${f} done`);
      }
    }
  } finally {
    await browser.close();
    server.close();
  }
}

main().catch((err) => { console.error(err); process.exit(1); });
