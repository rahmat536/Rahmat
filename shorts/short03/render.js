#!/usr/bin/env node
/**
 * Headless Chrome vertical (1080x1920) renderer for The Wealth Desk — Short 03.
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

const MIME = { '.html': 'text/html; charset=utf-8', '.js': 'application/javascript; charset=utf-8', '.json': 'application/json; charset=utf-8' };

function startServer() {
  return new Promise((resolve) => {
    const server = http.createServer((req, res) => {
      const cleanUrl = (req.url || '/').split('?')[0];
      if (cleanUrl === '/favicon.ico') { res.writeHead(204); res.end(); return; }
      const filePath = path.join(ROOT, cleanUrl === '/' ? 'scene/index.html' : cleanUrl);
      if (!filePath.startsWith(ROOT) || !fs.existsSync(filePath)) { res.writeHead(404); res.end('Not found'); return; }
      res.writeHead(200, { 'Content-Type': MIME[path.extname(filePath)] || 'application/octet-stream' });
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
      '--use-gl=angle', '--use-angle=swiftshader-webgl', '--enable-unsafe-swiftshader',
      '--ignore-gpu-blocklist', '--window-size=1080,1920',
    ],
  });
  const page = await browser.newPage();
  await page.setViewport({ width: 1080, height: 1920, deviceScaleFactor: 1 });
  page.on('pageerror', (e) => console.error('PAGEERROR:', e.message));
  page.on('console', (m) => { if (m.type() === 'error') console.error('CONSOLE ERR:', m.text()); });
  await page.goto(`http://127.0.0.1:${port}/scene/index.html`, { waitUntil: 'networkidle0', timeout: 60000 });
  await page.waitForFunction(() => window.sceneReady === true, { timeout: 30000 });
  return { browser, page };
}

async function main() {
  const args = process.argv.slice(2);
  if (args.includes('--concat')) {
    const master = path.join(OUT_DIR, 'wealth_desk_short03_master.mp4');
    const email = path.join(OUT_DIR, 'wealth_desk_short03_email.mp4');
    const audio = path.join(ROOT, 'audio', 'master.wav');
    const arenaThumb = path.join(OUT_DIR, 'short03_thumbnail_arena.png');
    const srcT = path.join(FRAMES_DIR, 'frame_00030.png');
    if (fs.existsSync(srcT)) fs.copyFileSync(srcT, arenaThumb);

    execFileSync('ffmpeg', [
      '-y', '-framerate', '24', '-i', path.join(FRAMES_DIR, 'frame_%05d.png'),
      '-i', audio, '-c:v', 'libx264', '-preset', 'medium', '-crf', '20',
      '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k',
      '-movflags', '+faststart', '-shortest', master,
    ], { stdio: 'inherit' });

    execFileSync('ffmpeg', [
      '-y', '-i', master, '-vf', 'scale=720:1280',
      '-c:v', 'libx264', '-preset', 'slow', '-crf', '25',
      '-maxrate', '1600k', '-bufsize', '3200k',
      '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '128k',
      '-movflags', '+faststart', email,
    ], { stdio: 'inherit' });

    console.log(`Master: ${master} (${(fs.statSync(master).size / 1e6).toFixed(2)} MB)`);
    console.log(`Email:  ${email} (${(fs.statSync(email).size / 1e6).toFixed(2)} MB)`);
    return;
  }

  const { server, port } = await startServer();
  const { browser, page } = await openPage(port);
  const total = await page.evaluate(() => window.getTotalFrames());
  try {
    if (args.includes('--preview')) {
      const tl = JSON.parse(fs.readFileSync(path.join(ROOT, 'timeline.json'), 'utf8'));
      const picks = [
        { name: '01_clash_hook', f: 28 },
        { name: '02_market_steelman', f: Math.round((tl.segments[1].start + 3.0) * 24) },
        { name: '03_card_pivot', f: Math.round((tl.segments[2].start + 3.2) * 24) },
        { name: '04_duel_collision', f: Math.round((tl.events.impact_time + 0.65) * 24) },
        { name: '05_six_pct_rule', f: Math.round((tl.segments[4].start + 2.8) * 24) },
        { name: '06_verdict_cta', f: Math.round((tl.segments[5].start + 3.8) * 24) },
      ];
      for (const p of picks) {
        const idx = Math.min(total - 1, Math.max(0, p.f));
        await page.evaluate((i) => window.renderFrame(i), idx);
        const fpath = path.join(OUT_DIR, `preview_${p.name}.png`);
        await page.screenshot({ path: fpath, type: 'png' });
        console.log(`Preview saved: ${fpath} (frame ${idx})`);
      }
      return;
    }

    const rIdx = args.indexOf('--range');
    const start = rIdx >= 0 ? parseInt(args[rIdx + 1], 10) : 0;
    const end = rIdx >= 0 ? Math.min(total, parseInt(args[rIdx + 2], 10)) : total;
    console.log(`Worker [${start}, ${end}) / ${total}...`);
    for (let f = start; f < end; f++) {
      await page.evaluate((i) => window.renderFrame(i), f);
      await page.screenshot({ path: path.join(FRAMES_DIR, `frame_${String(f).padStart(5, '0')}.png`), type: 'png' });
      if ((f - start) % 80 === 0 || f === end - 1) console.log(`  [${start}-${end}] frame ${f} done`);
    }
  } finally {
    await browser.close();
    server.close();
  }
}

main().catch((e) => { console.error(e); process.exit(1); });
