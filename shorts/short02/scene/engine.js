/* The Wealth Desk — Short 02: "The 50% Raise Rule"
 * Hybrid Photorealistic 2.5D Parallax Cinema Engine (1080x1920 @ 24fps)
 * Deterministic frame rendering driven by window.renderFrame(frameIdx)
 */
(function () {
  const W = 1080;
  const H = 1920;
  const canvas = document.getElementById('mainCanvas');
  const ctx = canvas.getContext('2d', { alpha: false });

  let TIMELINE = null;
  let MATH = null;
  const IMG = {};

  const clamp = (v, lo, hi) => Math.max(lo, Math.min(hi, v));
  const lerp = (a, b, t) => a + (b - a) * t;
  const easeOutCubic = (t) => 1 - Math.pow(1 - clamp(t, 0, 1), 3);
  const easeInOutCubic = (t) => {
    const x = clamp(t, 0, 1);
    return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;
  };
  const easeOutBack = (t) => {
    const x = clamp(t, 0, 1);
    const c1 = 1.70158, c3 = c1 + 1;
    return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2);
  };

  function roundRectPath(x, y, w, h, r) {
    const rad = Math.min(r, w / 2, h / 2);
    ctx.beginPath();
    ctx.moveTo(x + rad, y);
    ctx.arcTo(x + w, y, x + w, y + h, rad);
    ctx.arcTo(x + w, y + h, x, y + h, rad);
    ctx.arcTo(x, y + h, x, y, rad);
    ctx.arcTo(x, y, x + w, y, rad);
    ctx.closePath();
  }

  function loadImage(src) {
    return new Promise((resolve, reject) => {
      const img = new Image();
      img.onload = () => resolve(img);
      img.onerror = (e) => reject(new Error('Failed to load ' + src));
      img.src = src;
    });
  }

  // Deterministic pseudo-random helper for repeatable particles/rain across 4 workers
  function seeded(n) {
    const x = Math.sin(n * 127.1 + 311.7) * 43758.5453123;
    return x - Math.floor(x);
  }

  // Pre-generated rain streaks, dust motes, crimson embers
  const RAIN = Array.from({ length: 130 }, (_, i) => ({
    x: seeded(i * 3.1) * W,
    y: seeded(i * 7.3) * H,
    len: 36 + seeded(i * 11.9) * 70,
    spd: 900 + seeded(i * 5.7) * 650,
    alpha: 0.08 + seeded(i * 13.7) * 0.22,
  }));

  const EMBERS = Array.from({ length: 48 }, (_, i) => ({
    x: seeded(100 + i * 4.3) * W,
    y: seeded(200 + i * 6.1) * H,
    r: 2 + seeded(300 + i * 8.9) * 5.5,
    spd: 55 + seeded(400 + i * 3.3) * 95,
    drift: (seeded(500 + i * 2.9) - 0.5) * 40,
    phase: seeded(600 + i) * Math.PI * 2,
  }));

  const MOTES = Array.from({ length: 65 }, (_, i) => ({
    x: seeded(700 + i * 5.1) * W,
    y: seeded(800 + i * 7.7) * H,
    r: 1.5 + seeded(900 + i * 4.9) * 4.2,
    spd: 22 + seeded(1000 + i * 2.1) * 42,
    phase: seeded(1100 + i) * Math.PI * 2,
  }));

  // Draw photorealistic image covering canvas with smooth Ken Burns zoom/pan
  function drawCoverImage(img, zoom, panX, panY, alpha = 1.0, filter = null) {
    if (!img || alpha <= 0.002) return;
    ctx.save();
    ctx.globalAlpha = alpha;
    if (filter) ctx.filter = filter;
    const iw = img.naturalWidth || W;
    const ih = img.naturalHeight || H;
    const scale = Math.max(W / iw, H / ih) * zoom;
    const dw = iw * scale;
    const dh = ih * scale;
    const dx = (W - dw) / 2 + panX;
    const dy = (H - dh) / 2 + panY;
    ctx.drawImage(img, dx, dy, dw, dh);
    ctx.restore();
  }

  function drawGlassCard(x, y, w, h, r, fill = 'rgba(10, 15, 26, 0.72)', stroke = 'rgba(255,255,255,0.18)', lw = 2) {
    ctx.save();
    ctx.shadowColor = 'rgba(0,0,0,0.45)';
    ctx.shadowBlur = 42;
    ctx.shadowOffsetY = 14;
    roundRectPath(x, y, w, h, r);
    ctx.fillStyle = fill;
    ctx.fill();
    ctx.shadowColor = 'transparent';
    ctx.lineWidth = lw;
    ctx.strokeStyle = stroke;
    ctx.stroke();
    // Subtle top glossy highlight edge
    const g = ctx.createLinearGradient(x, y, x, y + h * 0.45);
    g.addColorStop(0, 'rgba(255,255,255,0.12)');
    g.addColorStop(1, 'rgba(255,255,255,0)');
    roundRectPath(x + 1, y + 1, w - 2, h * 0.45, r);
    ctx.fillStyle = g;
    ctx.fill();
    ctx.restore();
  }

  function drawBrandTopBar(t, accentHex) {
    // Sleek minimal top identity bar (mobile-safe below YouTube Shorts top chrome)
    const y = 78;
    ctx.save();
    roundRectPath(52, y, 360, 56, 28);
    ctx.fillStyle = 'rgba(8, 12, 22, 0.62)';
    ctx.fill();
    ctx.strokeStyle = 'rgba(255,255,255,0.18)';
    ctx.lineWidth = 1.5;
    ctx.stroke();

    // Glowing live dot
    const pulse = 0.65 + 0.35 * Math.sin(t * 5.2);
    ctx.beginPath();
    ctx.arc(82, y + 28, 7, 0, Math.PI * 2);
    ctx.fillStyle = accentHex;
    ctx.shadowColor = accentHex;
    ctx.shadowBlur = 14 * pulse;
    ctx.fill();
    ctx.shadowBlur = 0;

    ctx.fillStyle = '#f8fafc';
    ctx.font = '700 22px "Liberation Sans", sans-serif';
    ctx.textBaseline = 'middle';
    ctx.textAlign = 'left';
    ctx.fillText('THE WEALTH DESK', 104, y + 29);

    // Episode badge on right
    roundRectPath(W - 222, y, 170, 56, 28);
    ctx.fillStyle = 'rgba(8, 12, 22, 0.62)';
    ctx.fill();
    ctx.strokeStyle = 'rgba(251, 191, 36, 0.45)';
    ctx.lineWidth = 1.5;
    ctx.stroke();
    ctx.fillStyle = '#fde68a';
    ctx.font = '700 21px "Liberation Sans", sans-serif';
    ctx.textAlign = 'center';
    ctx.fillText('SHORT · 02', W - 137, y + 29);
    ctx.restore();
  }

  function drawProgressBar(progress) {
    const pad = 52;
    const bw = W - pad * 2;
    ctx.save();
    roundRectPath(pad, 152, bw, 6, 3);
    ctx.fillStyle = 'rgba(255,255,255,0.16)';
    ctx.fill();
    const grad = ctx.createLinearGradient(pad, 0, pad + bw, 0);
    grad.addColorStop(0, '#fb923c');
    grad.addColorStop(0.45, '#fbbf24');
    grad.addColorStop(1, '#34d399');
    roundRectPath(pad, 152, Math.max(8, bw * clamp(progress, 0, 1)), 6, 3);
    ctx.fillStyle = grad;
    ctx.fill();
    ctx.restore();
  }

  function drawRainAndEmbers(t, rainAlpha, emberAlpha, moteAlpha, godrayAlpha) {
    if (rainAlpha > 0.01) {
      ctx.save();
      ctx.strokeStyle = '#bfdbfe';
      ctx.lineWidth = 1.6;
      for (const r of RAIN) {
        const y = ((r.y + t * r.spd) % (H + 160)) - 80;
        const x = ((r.x - t * r.spd * 0.14) % W + W) % W;
        ctx.globalAlpha = r.alpha * rainAlpha;
        ctx.beginPath();
        ctx.moveTo(x, y);
        ctx.lineTo(x - r.len * 0.14, y + r.len);
        ctx.stroke();
      }
      ctx.restore();
    }
    if (emberAlpha > 0.01) {
      ctx.save();
      for (const e of EMBERS) {
        const y = H - (((e.y + t * e.spd) % (H + 120)) - 60);
        const x = e.x + Math.sin(t * 1.4 + e.phase) * e.drift;
        const a = (0.35 + 0.35 * Math.sin(t * 3.1 + e.phase)) * emberAlpha;
        const g = ctx.createRadialGradient(x, y, 0, x, y, e.r * 3.6);
        g.addColorStop(0, `rgba(251, 146, 60, ${a})`);
        g.addColorStop(0.4, `rgba(239, 68, 68, ${a * 0.55})`);
        g.addColorStop(1, 'rgba(239, 68, 68, 0)');
        ctx.fillStyle = g;
        ctx.beginPath();
        ctx.arc(x, y, e.r * 3.6, 0, Math.PI * 2);
        ctx.fill();
      }
      ctx.restore();
    }
    if (godrayAlpha > 0.01) {
      ctx.save();
      ctx.globalCompositeOperation = 'screen';
      const beams = [
        { x0: W * 0.42, x1: W * 0.96, w: 320, a: 0.14 },
        { x0: W * 0.60, x1: W * 1.08, w: 260, a: 0.11 },
        { x0: W * 0.25, x1: W * 0.78, w: 220, a: 0.07 },
      ];
      for (const b of beams) {
        const g = ctx.createLinearGradient(b.x0 - b.w * 0.5, 0, b.x0 + b.w * 0.5, H * 0.14);
        g.addColorStop(0, 'rgba(253, 230, 138, 0)');
        g.addColorStop(0.5, `rgba(253, 224, 120, ${b.a * godrayAlpha})`);
        g.addColorStop(1, 'rgba(251, 191, 36, 0)');
        ctx.fillStyle = g;
        ctx.beginPath();
        ctx.moveTo(b.x0 - b.w * 0.5, -20);
        ctx.lineTo(b.x0 + b.w * 0.5, -20);
        ctx.lineTo(b.x1 + b.w * 0.8, H * 0.85);
        ctx.lineTo(b.x1 - b.w * 0.8, H * 0.85);
        ctx.closePath();
        ctx.fill();
      }
      // Subtle top-right golden atmospheric bloom
      const bloom = ctx.createRadialGradient(W * 0.82, H * 0.08, 40, W * 0.82, H * 0.08, 680);
      bloom.addColorStop(0, `rgba(254, 243, 199, ${0.18 * godrayAlpha})`);
      bloom.addColorStop(0.45, `rgba(251, 191, 36, ${0.07 * godrayAlpha})`);
      bloom.addColorStop(1, 'rgba(251, 191, 36, 0)');
      ctx.fillStyle = bloom;
      ctx.fillRect(0, 0, W, H * 0.7);
      ctx.restore();
    }
    if (moteAlpha > 0.01) {
      ctx.save();
      ctx.globalCompositeOperation = 'screen';
      for (const m of MOTES) {
        const y = H - (((m.y + t * m.spd) % (H + 80)) - 40);
        const x = m.x + Math.sin(t * 0.9 + m.phase) * 28;
        const a = (0.28 + 0.38 * Math.sin(t * 2.2 + m.phase)) * moteAlpha;
        const g = ctx.createRadialGradient(x, y, 0, x, y, m.r * 3.8);
        g.addColorStop(0, `rgba(254, 243, 199, ${a})`);
        g.addColorStop(0.45, `rgba(251, 191, 36, ${a * 0.45})`);
        g.addColorStop(1, 'rgba(251, 191, 36, 0)');
        ctx.fillStyle = g;
        ctx.beginPath();
        ctx.arc(x, y, m.r * 3.8, 0, Math.PI * 2);
        ctx.fill();
      }
      ctx.restore();
    }
  }

  function drawSpeakerPill(speakerKey, rms, t) {
    const host = TIMELINE.hosts[speakerKey];
    const img = IMG['host_' + speakerKey];
    if (!host || !img) return;
    // Positioned in lower-left safe zone above captions & clear of YouTube right-side buttons
    const x = 56;
    const y = 1368;
    const cardW = 470;
    const cardH = 112;
    drawGlassCard(x, y, cardW, cardH, 56, 'rgba(9, 14, 24, 0.78)', 'rgba(255,255,255,0.2)', 1.8);

    const cx = x + 58;
    const cy = y + 56;
    const baseR = 44;

    // Audio-reactive glowing ring around photorealistic host portrait
    ctx.save();
    ctx.beginPath();
    ctx.arc(cx, cy, baseR + 4 + rms * 8, 0, Math.PI * 2);
    ctx.strokeStyle = host.color;
    ctx.lineWidth = 3.5;
    ctx.globalAlpha = 0.55 + rms * 0.45;
    ctx.shadowColor = host.color;
    ctx.shadowBlur = 10 + rms * 22;
    ctx.stroke();
    ctx.restore();

    // Circular clipped portrait with gentle breathing scale
    ctx.save();
    ctx.beginPath();
    ctx.arc(cx, cy, baseR, 0, Math.PI * 2);
    ctx.clip();
    const s = 1.04 + Math.sin(t * 2.1) * 0.015 + rms * 0.03;
    const d = baseR * 2 * s;
    ctx.drawImage(img, cx - d / 2, cy - d / 2 - 4, d, d);
    ctx.restore();

    // Host name + role + tiny animated EQ bars
    ctx.save();
    ctx.fillStyle = '#ffffff';
    ctx.font = '800 30px "Liberation Sans", sans-serif';
    ctx.textAlign = 'left';
    ctx.textBaseline = 'middle';
    ctx.fillText(host.name, x + 124, y + 40);

    ctx.fillStyle = 'rgba(226, 232, 240, 0.82)';
    ctx.font = '600 20px "Liberation Sans", sans-serif';
    ctx.fillText(host.role, x + 124, y + 73);

    // 4-bar miniature audio waveform meter inside card
    for (let b = 0; b < 4; b++) {
      const wave = 0.25 + 0.75 * Math.abs(Math.sin(t * (9 + b * 2.1) + b * 1.3));
      const bh = Math.max(8, (10 + rms * 34) * wave);
      roundRectPath(x + cardW - 68 + b * 12, cy - bh / 2, 7, bh, 4);
      ctx.fillStyle = host.color;
      ctx.fill();
    }
    ctx.restore();
  }

  function wrapLines(text, maxWidth, font) {
    ctx.font = font;
    const words = text.split(' ');
    const lines = [];
    let cur = '';
    for (const w of words) {
      const test = cur ? cur + ' ' + w : w;
      if (ctx.measureText(test).width > maxWidth && cur) {
        lines.push(cur);
        cur = w;
      } else {
        cur = test;
      }
    }
    if (cur) lines.push(cur);
    return lines;
  }

  function drawCaption(cap, t) {
    if (!cap) return;
    const host = TIMELINE.hosts[cap.speaker] || { color: '#fbbf24' };
    const dt = t - cap.start;
    const pop = easeOutBack(clamp(dt / 0.22, 0, 1));
    const fadeOut = clamp((cap.end - t) / 0.14, 0, 1);
    const alpha = clamp(dt / 0.08, 0, 1) * (0.25 + 0.75 * fadeOut);

    const font = '800 44px "Liberation Sans", sans-serif';
    const maxW = 870;
    const lines = wrapLines(cap.text, maxW, font);
    const lh = 56;
    const padX = 40, padY = 26;
    const boxW = Math.min(960, Math.max(...lines.map((l) => { ctx.font = font; return ctx.measureText(l).width; })) + padX * 2);
    const boxH = lines.length * lh + padY * 2;
    const cx = W / 2;
    const cy = 1585; // Mobile-safe above YouTube Shorts bottom handle/title

    ctx.save();
    ctx.globalAlpha = alpha;
    ctx.translate(cx, cy);
    const sc = 0.94 + 0.06 * pop;
    ctx.scale(sc, sc);
    drawGlassCard(-boxW / 2, -boxH / 2, boxW, boxH, 28, 'rgba(6, 10, 18, 0.84)', host.color + '88', 2.6);

    ctx.font = font;
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    const startY = -((lines.length - 1) * lh) / 2;
    lines.forEach((line, i) => {
      const ly = startY + i * lh;
      // Highlight key dollar amounts subtly with warm gold
      ctx.fillStyle = '#00000080';
      ctx.fillText(line, 2, ly + 3);
      ctx.fillStyle = line.includes('$') || line.includes('50%') || line.includes('THIS') ? '#fef3c7' : '#ffffff';
      ctx.fillText(line, 0, ly);
    });
    ctx.restore();
  }

  // ---- BEAT OVERLAYS ----

  function drawBeatHook(localT, totalBeat) {
    // Sleek animated paycheck raise notification card dropping in over rainy Manhattan penthouse
    const p = easeOutBack(clamp(localT / 0.55, 0, 1));
    const cardY = lerp(260, 420, p);
    const x = 84, w = W - 168, h = 420;
    ctx.save();
    ctx.globalAlpha = clamp(localT / 0.25, 0, 1);
    drawGlassCard(x, cardY, w, h, 38, 'rgba(10, 16, 28, 0.78)', 'rgba(251, 191, 36, 0.55)', 2.4);

    // Mini pill: DIRECT DEPOSIT ALERT
    roundRectPath(x + 42, cardY + 38, 360, 46, 23);
    ctx.fillStyle = 'rgba(52, 211, 153, 0.2)';
    ctx.fill();
    ctx.strokeStyle = '#34d399';
    ctx.lineWidth = 1.6;
    ctx.stroke();
    ctx.fillStyle = '#6ee7b7';
    ctx.font = '700 21px "Liberation Sans", sans-serif';
    ctx.textAlign = 'left';
    ctx.textBaseline = 'middle';
    ctx.fillText('●  MONTHLY RAISE APPROVED', x + 64, cardY + 62);

    // Big hero animated counter: +$0 -> +$3,000/mo
    const cnt = Math.round(3000 * easeOutCubic(clamp((localT - 0.15) / 0.9, 0, 1)));
    ctx.fillStyle = '#ffffff';
    ctx.font = '900 118px "Liberation Sans", sans-serif';
    ctx.textAlign = 'left';
    ctx.fillText('+$' + cnt.toLocaleString('en-US'), x + 42, cardY + 195);
    ctx.fillStyle = '#cbd5e1';
    ctx.font = '700 34px "Liberation Sans", sans-serif';
    ctx.fillText('PER MONTH  ·  +$36,000 / YEAR', x + 46, cardY + 278);

    // Subtle warning strip at bottom of card
    roundRectPath(x + 42, cardY + 324, w - 84, 58, 18);
    ctx.fillStyle = 'rgba(249, 115, 22, 0.18)';
    ctx.fill();
    ctx.strokeStyle = 'rgba(251, 146, 60, 0.65)';
    ctx.lineWidth = 1.5;
    ctx.stroke();
    ctx.fillStyle = '#fed7aa';
    ctx.font = '800 25px "Liberation Sans", sans-serif';
    ctx.textAlign = 'center';
    ctx.fillText('STOP — DON’T UPGRADE BEFORE YOU SPLIT IT', x + w / 2, cardY + 354);
    ctx.restore();
  }

  function drawBeatCreep(localT) {
    // 3 timed leak rows matching Elena's exact spoken breakdown + burning remaining bar
    const x = 68, w = W - 136;
    ctx.save();
    ctx.fillStyle = '#fda4af';
    ctx.font = '800 26px "Liberation Sans", sans-serif';
    ctx.textAlign = 'center';
    ctx.fillText('LIFESTYLE CREEP  ·  HOW $3,000 VANISHES', W / 2, 238);
    ctx.fillStyle = '#ffffff';
    ctx.font = '900 58px "Liberation Sans", sans-serif';
    ctx.fillText('WHERE IT GOES IN 90 DAYS', W / 2, 302);
    ctx.restore();

    const items = [
      { label: 'Apartment Upgrade', sub: 'New lease & utilities', amt: -1200, color: '#ef4444', start: 1.55 },
      { label: 'Nicer Car Payment', sub: 'Luxury loan + insurance', amt: -750, color: '#f97316', start: 3.15 },
      { label: 'Dining & Upgrades', sub: 'Takeout, trips, subscriptions', amt: -550, color: '#fb923c', start: 4.95 },
    ];

    let burned = 0;
    items.forEach((it, idx) => {
      const p = easeOutBack(clamp((localT - it.start) / 0.45, 0, 1));
      if (localT >= it.start) {
        burned += Math.abs(it.amt) * easeOutCubic(clamp((localT - it.start) / 0.5, 0, 1));
      }
      const cy = 368 + idx * 148;
      if (p <= 0.01) return;
      ctx.save();
      ctx.globalAlpha = clamp((localT - it.start) / 0.25, 0, 1);
      ctx.translate(lerp(-90, 0, clamp((localT - it.start) / 0.35, 0, 1)), 0);
      drawGlassCard(x, cy, w, 124, 28, 'rgba(18, 11, 16, 0.80)', it.color + '88', 2.2);

      // Left accent bar
      roundRectPath(x + 22, cy + 28, 10, 68, 5);
      ctx.fillStyle = it.color;
      ctx.fill();

      ctx.textAlign = 'left';
      ctx.textBaseline = 'middle';
      ctx.fillStyle = '#ffffff';
      ctx.font = '800 34px "Liberation Sans", sans-serif';
      ctx.fillText(it.label, x + 52, cy + 48);
      ctx.fillStyle = '#cbd5e1';
      ctx.font = '600 22px "Liberation Sans", sans-serif';
      ctx.fillText(it.sub, x + 52, cy + 84);

      ctx.textAlign = 'right';
      ctx.fillStyle = '#fca5a5';
      ctx.font = '900 44px "Liberation Sans", sans-serif';
      ctx.fillText('-$' + Math.abs(it.amt).toLocaleString('en-US'), x + w - 36, cy + 62);
      ctx.restore();
    });

    // Bottom live tank meter showing $3,000 drained down to $500 left
    const meterP = clamp((localT - 0.5) / 0.4, 0, 1);
    if (meterP > 0.01) {
      const leftAmt = Math.max(500, Math.round(3000 - burned));
      const fracSpent = clamp(burned / 3000, 0, 1);
      const my = 838;
      ctx.save();
      ctx.globalAlpha = meterP;
      drawGlassCard(x, my, w, 168, 30, 'rgba(14, 10, 16, 0.84)', 'rgba(248, 113, 113, 0.55)', 2.2);

      ctx.textAlign = 'left';
      ctx.fillStyle = '#fca5a5';
      ctx.font = '700 23px "Liberation Sans", sans-serif';
      ctx.fillText('BURNED: -$' + Math.round(burned).toLocaleString('en-US') + ' / MO', x + 36, my + 42);
      ctx.textAlign = 'right';
      ctx.fillStyle = '#fde68a';
      ctx.font = '800 23px "Liberation Sans", sans-serif';
      ctx.fillText('LEFT TO INVEST: $' + leftAmt.toLocaleString('en-US'), x + w - 36, my + 42);

      // Bar track
      const bx = x + 36, bw = w - 72, bh = 38;
      roundRectPath(bx, my + 78, bw, bh, 19);
      ctx.fillStyle = 'rgba(255,255,255,0.12)';
      ctx.fill();
      if (fracSpent > 0.01) {
        const bg = ctx.createLinearGradient(bx, 0, bx + bw, 0);
        bg.addColorStop(0, '#dc2626');
        bg.addColorStop(1, '#f97316');
        roundRectPath(bx, my + 78, bw * fracSpent, bh, 19);
        ctx.fillStyle = bg;
        ctx.fill();
      }
      ctx.textAlign = 'center';
      ctx.fillStyle = '#e2e8f0';
      ctx.font = '700 21px "Liberation Sans", sans-serif';
      ctx.fillText('83.3% LOST TO LIFESTYLE CREEP', W / 2, my + 141);
      ctx.restore();
    }
  }

  function drawBeatSplit(localT) {
    // 50/50 architectural brass dial ring animation over split atrium plate
    const cx = W / 2, cy = 760;
    const p = easeOutCubic(clamp(localT / 1.1, 0, 1));
    ctx.save();
    ctx.globalAlpha = clamp(localT / 0.3, 0, 1);

    ctx.textAlign = 'center';
    ctx.fillStyle = '#fde68a';
    ctx.font = '800 26px "Liberation Sans", sans-serif';
    ctx.fillText('THE FRAMEWORK', cx, 236);
    ctx.fillStyle = '#ffffff';
    ctx.font = '900 66px "Liberation Sans", sans-serif';
    ctx.fillText('THE 50% RAISE RULE', cx, 304);

    // Center glowing divider line
    const lineGrad = ctx.createLinearGradient(cx, 355, cx, 1260);
    lineGrad.addColorStop(0, 'rgba(251, 191, 36, 0)');
    lineGrad.addColorStop(0.5, 'rgba(251, 191, 36, 0.92)');
    lineGrad.addColorStop(1, 'rgba(251, 191, 36, 0)');
    ctx.strokeStyle = lineGrad;
    ctx.lineWidth = 4;
    ctx.beginPath();
    ctx.moveTo(cx, 355);
    ctx.lineTo(cx, 1260);
    ctx.stroke();

    // Two side-by-side glass panels
    const pw = 452, ph = 330, py = 382;
    const leftIn = easeOutBack(clamp((localT - 0.35) / 0.45, 0, 1));
    const rightIn = easeOutBack(clamp((localT - 1.15) / 0.45, 0, 1));

    // LEFT: Guilt-free lifestyle upgrade ($1,500)
    if (leftIn > 0.01) {
      ctx.save();
      ctx.globalAlpha = clamp((localT - 0.35) / 0.25, 0, 1);
      drawGlassCard(64, py, pw, ph, 32, 'rgba(22, 18, 28, 0.78)', 'rgba(251, 146, 60, 0.65)', 2.4);
      ctx.textAlign = 'center';
      ctx.fillStyle = '#fdba74';
      ctx.font = '800 24px "Liberation Sans", sans-serif';
      ctx.fillText('50% · LIVE TODAY', 64 + pw / 2, py + 58);
      ctx.fillStyle = '#ffffff';
      ctx.font = '900 72px "Liberation Sans", sans-serif';
      ctx.fillText('$1,500', 64 + pw / 2, py + 150);
      ctx.fillStyle = '#e2e8f0';
      ctx.font = '700 25px "Liberation Sans", sans-serif';
      ctx.fillText('GUILT-FREE UPGRADES', 64 + pw / 2, py + 218);
      ctx.fillStyle = '#94a3b8';
      ctx.font = '600 21px "Liberation Sans", sans-serif';
      ctx.fillText('Enjoy your raise openly', 64 + pw / 2, py + 264);
      ctx.restore();
    }

    // RIGHT: Auto-invest on payday ($1,500)
    if (rightIn > 0.01) {
      ctx.save();
      ctx.globalAlpha = clamp((localT - 1.15) / 0.25, 0, 1);
      drawGlassCard(W - 64 - pw, py, pw, ph, 32, 'rgba(8, 28, 24, 0.80)', 'rgba(52, 211, 153, 0.75)', 2.6);
      ctx.textAlign = 'center';
      ctx.fillStyle = '#6ee7b7';
      ctx.font = '800 24px "Liberation Sans", sans-serif';
      ctx.fillText('50% · PAYDAY AUTO', W - 64 - pw / 2, py + 58);
      ctx.fillStyle = '#fef3c7';
      ctx.font = '900 72px "Liberation Sans", sans-serif';
      ctx.fillText('$1,500', W - 64 - pw / 2, py + 150);
      ctx.fillStyle = '#d1fae5';
      ctx.font = '700 25px "Liberation Sans", sans-serif';
      ctx.fillText('AUTO-INVEST FIRST', W - 64 - pw / 2, py + 218);
      ctx.fillStyle = '#a7f3d0';
      ctx.font = '600 21px "Liberation Sans", sans-serif';
      ctx.fillText('Before your brain resets', W - 64 - pw / 2, py + 264);
      ctx.restore();
    }

    // Animated circular brass 50/50 gauge ring seated cleanly in architectural sculpture zone
    const gy = 1042, gr = 176;
    ctx.save();
    ctx.beginPath();
    ctx.arc(cx, gy, gr + 16, 0, Math.PI * 2);
    ctx.fillStyle = 'rgba(7, 12, 22, 0.42)';
    ctx.fill();
    ctx.beginPath();
    ctx.arc(cx, gy, gr, 0, Math.PI * 2);
    ctx.fillStyle = 'rgba(7, 12, 22, 0.80)';
    ctx.fill();
    ctx.lineWidth = 22;
    ctx.strokeStyle = 'rgba(255,255,255,0.12)';
    ctx.stroke();

    // Left arc (amber lifestyle)
    ctx.beginPath();
    ctx.arc(cx, gy, gr, Math.PI * 0.5, Math.PI * (0.5 + p), false);
    ctx.strokeStyle = '#fb923c';
    ctx.lineCap = 'round';
    ctx.lineWidth = 22;
    ctx.stroke();

    // Right arc (emerald invest)
    ctx.beginPath();
    ctx.arc(cx, gy, gr, -Math.PI * 0.5, -Math.PI * 0.5 + Math.PI * p, false);
    ctx.strokeStyle = '#34d399';
    ctx.lineCap = 'round';
    ctx.lineWidth = 22;
    ctx.stroke();

    ctx.fillStyle = '#fef3c7';
    ctx.font = '900 58px "Liberation Sans", sans-serif';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText('50 / 50', cx, gy - 14);
    ctx.fillStyle = '#cbd5e1';
    ctx.font = '700 22px "Liberation Sans", sans-serif';
    ctx.fillText('$3,000 / MO SPLIT', cx, gy + 36);
    ctx.restore();
    ctx.restore();
  }

  function drawBeatPayoff(localT, gapRevealOffset) {
    // 25-year animated compounding curve inside sleek sky-gallery glass panel
    const x = 60, y = 230, w = W - 120;
    const curve = MATH.curve_0_25;
    const maxVal = 1550000;
    const prog = easeInOutCubic(clamp((localT - 0.35) / 6.8, 0, 1));
    const curYear = prog * 25;

    ctx.save();
    ctx.globalAlpha = clamp(localT / 0.35, 0, 1);

    ctx.textAlign = 'center';
    ctx.fillStyle = '#fde68a';
    ctx.font = '800 25px "Liberation Sans", sans-serif';
    ctx.fillText('8% AVG. RETURN  ·  MONTHLY COMPOUNDING', W / 2, 224);
    ctx.fillStyle = '#ffffff';
    ctx.font = '900 58px "Liberation Sans", sans-serif';
    ctx.fillText('YEAR ' + Math.round(curYear) + ' OF 25', W / 2, 286);

    // Main glass chart card
    const chY = 330, chH = 620;
    drawGlassCard(x, chY, w, chH, 36, 'rgba(6, 13, 22, 0.80)', 'rgba(251, 191, 36, 0.45)', 2.2);

    const gx = x + 108, gy = chY + 86, gw = w - 154, gh = chH - 168;

    // Horizontal grid lines & Y-axis labels
    const yTicks = [0, 500000, 1000000, 1500000];
    ctx.lineWidth = 1.2;
    ctx.textAlign = 'right';
    ctx.textBaseline = 'middle';
    ctx.font = '700 20px "Liberation Sans", sans-serif';
    for (const val of yTicks) {
      const py = gy + gh - (val / maxVal) * gh;
      ctx.strokeStyle = 'rgba(255,255,255,0.12)';
      ctx.beginPath();
      ctx.moveTo(gx, py);
      ctx.lineTo(gx + gw, py);
      ctx.stroke();
      ctx.fillStyle = '#94a3b8';
      ctx.fillText(val === 0 ? '$0' : val >= 1000000 ? '$' + (val / 1e6).toFixed(1) + 'M' : '$' + (val / 1e3) + 'K', gx - 16, py);
    }

    // Helper to interpolate curve value smoothly at fractional year
    const sample = (key, yr) => {
      const i0 = Math.min(25, Math.floor(yr));
      const i1 = Math.min(25, i0 + 1);
      const frac = yr - i0;
      return lerp(curve[i0][key], curve[i1][key], frac);
    };
    const pxAt = (yr) => gx + (yr / 25) * gw;
    const pyAt = (val) => gy + gh - (val / maxVal) * gh;

    // Shaded golden gap between curves
    const steps = 60;
    const maxS = Math.max(1, Math.round(steps * prog));
    ctx.beginPath();
    for (let s = 0; s <= maxS; s++) {
      const yr = (s / steps) * 25;
      const px = pxAt(yr), py = pyAt(sample('rule_fv', yr));
      if (s === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
    }
    for (let s = maxS; s >= 0; s--) {
      const yr = (s / steps) * 25;
      ctx.lineTo(pxAt(yr), pyAt(sample('creep_fv', yr)));
    }
    ctx.closePath();
    const areaG = ctx.createLinearGradient(0, gy, 0, gy + gh);
    areaG.addColorStop(0, 'rgba(52, 211, 153, 0.36)');
    areaG.addColorStop(1, 'rgba(251, 191, 36, 0.06)');
    ctx.fillStyle = areaG;
    ctx.fill();

    // Creep line (crimson/orange)
    ctx.beginPath();
    for (let s = 0; s <= maxS; s++) {
      const yr = (s / steps) * 25;
      const px = pxAt(yr), py = pyAt(sample('creep_fv', yr));
      if (s === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
    }
    ctx.strokeStyle = '#fb923c';
    ctx.lineWidth = 7;
    ctx.lineCap = 'round';
    ctx.stroke();

    // 50% Rule line (luminous emerald-gold)
    const lGrad = ctx.createLinearGradient(gx, gy + gh, gx + gw, gy);
    lGrad.addColorStop(0, '#34d399');
    lGrad.addColorStop(1, '#fde68a');
    ctx.beginPath();
    for (let s = 0; s <= maxS; s++) {
      const yr = (s / steps) * 25;
      const px = pxAt(yr), py = pyAt(sample('rule_fv', yr));
      if (s === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
    }
    ctx.strokeStyle = lGrad;
    ctx.lineWidth = 9;
    ctx.shadowColor = '#34d399';
    ctx.shadowBlur = 16;
    ctx.stroke();
    ctx.shadowBlur = 0;

    // Live endpoint dots + floating values
    const curRule = sample('rule_fv', curYear);
    const curCreep = sample('creep_fv', curYear);
    const endX = pxAt(curYear);
    ctx.beginPath();
    ctx.arc(endX, pyAt(curCreep), 11, 0, Math.PI * 2);
    ctx.fillStyle = '#fb923c';
    ctx.fill();
    ctx.beginPath();
    ctx.arc(endX, pyAt(curRule), 13, 0, Math.PI * 2);
    ctx.fillStyle = '#fde68a';
    ctx.fill();

    // X-axis labels
    ctx.fillStyle = '#94a3b8';
    ctx.textAlign = 'center';
    ctx.font = '700 20px "Liberation Sans", sans-serif';
    for (const yr of [0, 5, 10, 15, 20, 25]) {
      ctx.fillText('Yr ' + yr, pxAt(yr), gy + gh + 32);
    }

    // Two live metric boxes below chart
    const by = 980, bh = 168, bw = (w - 28) / 2;
    drawGlassCard(x, by, bw, bh, 28, 'rgba(28, 14, 12, 0.82)', 'rgba(251, 146, 60, 0.65)', 2.2);
    ctx.textAlign = 'center';
    ctx.fillStyle = '#fdba74';
    ctx.font = '700 22px "Liberation Sans", sans-serif';
    ctx.fillText('CREEP ($500/MO)', x + bw / 2, by + 44);
    ctx.fillStyle = '#ffffff';
    ctx.font = '900 46px "Liberation Sans", sans-serif';
    ctx.fillText('$' + Math.round(curCreep).toLocaleString('en-US'), x + bw / 2, by + 104);
    ctx.fillStyle = '#cbd5e1';
    ctx.font = '600 18px "Liberation Sans", sans-serif';
    ctx.fillText('+$2,500/mo burned', x + bw / 2, by + 144);

    drawGlassCard(x + bw + 28, by, bw, bh, 28, 'rgba(6, 28, 22, 0.84)', 'rgba(52, 211, 153, 0.78)', 2.4);
    ctx.fillStyle = '#6ee7b7';
    ctx.font = '700 22px "Liberation Sans", sans-serif';
    ctx.fillText('50% RULE ($1,500/MO)', x + bw + 28 + bw / 2, by + 44);
    ctx.fillStyle = '#fef3c7';
    ctx.font = '900 46px "Liberation Sans", sans-serif';
    ctx.fillText('$' + Math.round(curRule).toLocaleString('en-US'), x + bw + 28 + bw / 2, by + 104);
    ctx.fillStyle = '#a7f3d0';
    ctx.font = '600 18px "Liberation Sans", sans-serif';
    ctx.fillText('+$1,500/mo guilt-free', x + bw + 28 + bw / 2, by + 144);

    // Massive golden gap reveal banner popping in right on Vikram's punchline
    if (localT >= gapRevealOffset) {
      const gp = easeOutBack(clamp((localT - gapRevealOffset) / 0.45, 0, 1));
      ctx.save();
      ctx.translate(W / 2, 1245);
      ctx.scale(0.88 + 0.12 * gp, 0.88 + 0.12 * gp);
      drawGlassCard(-w / 2, -74, w, 148, 32, 'rgba(22, 18, 6, 0.90)', '#fbbf24', 3.4);
      ctx.fillStyle = '#fde68a';
      ctx.font = '800 23px "Liberation Sans", sans-serif';
      ctx.fillText('25-YEAR DIFFERENCE  ·  SAME EXACT RAISE', 0, -28);
      ctx.fillStyle = '#ffffff';
      ctx.font = '900 66px "Liberation Sans", sans-serif';
      ctx.shadowColor = '#fbbf24';
      ctx.shadowBlur = 18;
      ctx.fillText('+$957,367 GAP', 0, 28);
      ctx.restore();
    }
    ctx.restore();
  }

  function drawBeatCTA(localT) {
    const p = easeOutBack(clamp(localT / 0.55, 0, 1));
    ctx.save();
    ctx.globalAlpha = clamp(localT / 0.25, 0, 1);

    ctx.textAlign = 'center';
    ctx.fillStyle = '#fde68a';
    ctx.font = '800 26px "Liberation Sans", sans-serif';
    ctx.fillText('THE CHOICE IS YOURS', W / 2, 340);
    ctx.fillStyle = '#ffffff';
    ctx.font = '900 74px "Liberation Sans", sans-serif';
    ctx.fillText('SAME PAYCHECK.', W / 2, 434);
    ctx.fillStyle = '#6ee7b7';
    ctx.font = '900 70px "Liberation Sans", sans-serif';
    ctx.fillText('TWO LIVES.', W / 2, 514);

    // Summary comparison badge
    const bw = 920, bx = (W - bw) / 2, by = 600;
    drawGlassCard(bx, by, bw, 300, 34, 'rgba(8, 14, 26, 0.82)', 'rgba(251, 191, 36, 0.65)', 2.4);
    ctx.fillStyle = '#fca5a5';
    ctx.font = '800 32px "Liberation Sans", sans-serif';
    ctx.fillText('CREEP:  $478,683  (25 yrs)', W / 2, by + 76);
    ctx.fillStyle = '#6ee7b7';
    ctx.font = '800 36px "Liberation Sans", sans-serif';
    ctx.fillText('50% RULE:  $1,436,050  (25 yrs)', W / 2, by + 144);
    ctx.fillStyle = '#fef3c7';
    ctx.font = '900 50px "Liberation Sans", sans-serif';
    ctx.fillText('+$957,367 EXTRA', W / 2, by + 226);

    // Pulsing Subscribe button (generous side padding)
    const pulse = 1.0 + Math.sin(localT * 6.0) * 0.025;
    ctx.save();
    ctx.translate(W / 2, 1075);
    ctx.scale(p * pulse, p * pulse);
    roundRectPath(-385, -58, 770, 116, 58);
    const sg = ctx.createLinearGradient(-385, 0, 385, 0);
    sg.addColorStop(0, '#059669');
    sg.addColorStop(0.5, '#10b981');
    sg.addColorStop(1, '#fbbf24');
    ctx.fillStyle = sg;
    ctx.shadowColor = 'rgba(16, 185, 129, 0.55)';
    ctx.shadowBlur = 32;
    ctx.fill();
    ctx.shadowBlur = 0;
    ctx.fillStyle = '#06130f';
    ctx.font = '900 35px "Liberation Sans", sans-serif';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText('SUBSCRIBE · THE WEALTH DESK', 0, 2);
    ctx.restore();

    ctx.fillStyle = '#cbd5e1';
    ctx.font = '700 25px "Liberation Sans", sans-serif';
    ctx.fillText('Real USA Money Math · Every Week', W / 2, 1190);
    ctx.restore();
  }

  function renderAtTime(t, frameIdx) {
    const cues = TIMELINE.cues;
    const dur = TIMELINE.duration;
    const rms = TIMELINE.rms[Math.min(frameIdx, TIMELINE.rms.length - 1)] || 0;

    // Clear
    ctx.fillStyle = '#070b12';
    ctx.fillRect(0, 0, W, H);

    // Smooth crossfading photorealistic world plates with continuous dolly/Ken Burns motion
    const pHook = 1 - easeInOutCubic((t - (cues.creep_start - 0.55)) / 0.85);
    const pCreepIn = easeInOutCubic((t - (cues.creep_start - 0.55)) / 0.85);
    const pCreepOut = 1 - easeInOutCubic((t - (cues.split_start - 0.55)) / 0.85);
    const pSplitIn = easeInOutCubic((t - (cues.split_start - 0.55)) / 0.85);
    const pSplitOut = 1 - easeInOutCubic((t - (cues.payoff_start - 0.6)) / 0.9);
    const pPayoffIn = easeInOutCubic((t - (cues.payoff_start - 0.6)) / 0.9);
    const pCtaBlend = easeInOutCubic((t - (cues.cta_start - 0.5)) / 0.9);

    if (pHook > 0.01) {
      const z = 1.04 + (t / Math.max(1, cues.creep_start)) * 0.08;
      drawCoverImage(IMG.plate1, z, Math.sin(t * 0.35) * 14, -t * 3.5, pHook, 'brightness(0.72) contrast(1.08)');
    }
    if (pCreepIn * pCreepOut > 0.01) {
      const lt = Math.max(0, t - cues.creep_start);
      drawCoverImage(IMG.plate2, 1.05 + lt * 0.008, -14 + lt * 2.4, -10 + lt * 2, pCreepIn * pCreepOut, 'brightness(0.62) contrast(1.12) saturate(1.08)');
    }
    if (pSplitIn * pSplitOut > 0.01) {
      const lt = Math.max(0, t - cues.split_start);
      drawCoverImage(IMG.plate3, 1.03 + lt * 0.007, 0, -lt * 2.5, pSplitIn * pSplitOut, 'brightness(0.76) contrast(1.08)');
    }
    if (pPayoffIn > 0.01) {
      const lt = Math.max(0, t - cues.payoff_start);
      drawCoverImage(IMG.plate4, 1.04 + lt * 0.006, 12 - lt * 1.6, -lt * 2.0, pPayoffIn * (1 - pCtaBlend * 0.72), 'brightness(0.70) contrast(1.06)');
    }
    if (pCtaBlend > 0.01) {
      const lt = Math.max(0, t - cues.cta_start);
      drawCoverImage(IMG.plate5, 1.04 + lt * 0.008, 0, -lt * 2, pCtaBlend, 'brightness(0.55) contrast(1.14)');
    }

    // Subtle atmospheric color-grade scrim (cool slate -> dark crimson -> gold/emerald)
    const vig = ctx.createRadialGradient(W / 2, H * 0.44, 240, W / 2, H * 0.5, 1250);
    vig.addColorStop(0, 'rgba(6, 10, 18, 0.05)');
    vig.addColorStop(1, 'rgba(4, 7, 14, 0.68)');
    ctx.fillStyle = vig;
    ctx.fillRect(0, 0, W, H);

    // Subtle bottom readability gradient for captions
    const bot = ctx.createLinearGradient(0, 1240, 0, H);
    bot.addColorStop(0, 'rgba(4, 7, 14, 0)');
    bot.addColorStop(0.55, 'rgba(4, 7, 14, 0.55)');
    bot.addColorStop(1, 'rgba(4, 7, 14, 0.85)');
    ctx.fillStyle = bot;
    ctx.fillRect(0, 1240, W, H - 1240);

    // Atmospheric weather & lighting particles synced to story arc
    const rainA = t < cues.split_start ? 1.0 : clamp(1 - (t - cues.split_start) / 2.5, 0, 1);
    const emberA = (t >= cues.creep_start - 0.3 && t < cues.split_start + 0.5) ? 0.95 : 0.0;
    const godrayA = t >= cues.split_start - 0.2 ? clamp((t - (cues.split_start - 0.2)) / 1.5, 0, 1) : 0.0;
    const moteA = t >= cues.split_start ? clamp((t - cues.split_start) / 1.5, 0, 1) : 0.0;
    drawRainAndEmbers(t, rainA, emberA, moteA, godrayA);

    // Determine active speaker & caption
    const seg = TIMELINE.segments.find((s) => t >= s.start - 0.15 && t <= s.end + 0.28) || TIMELINE.segments[TIMELINE.segments.length - 1];
    const cap = TIMELINE.captions.find((c) => t >= c.start - 0.04 && t <= c.end + 0.06);
    const activeAccent = (TIMELINE.hosts[seg.speaker] || {}).color || '#34d399';

    // Top chrome + timeline progress
    drawBrandTopBar(t, activeAccent);
    drawProgressBar(t / dur);

    // Story overlays
    if (t < cues.creep_start) {
      drawBeatHook(Math.max(0, t - 0.05), cues.creep_start);
    } else if (t < cues.split_start) {
      drawBeatCreep(t - cues.creep_start);
    } else if (t < cues.payoff_start) {
      drawBeatSplit(t - cues.split_start);
    } else if (t < cues.cta_start) {
      drawBeatPayoff(t - cues.payoff_start, cues.gap_reveal - cues.payoff_start);
    } else {
      drawBeatCTA(t - cues.cta_start);
    }

    // Photorealistic host pill + kinetic captions
    drawSpeakerPill(seg.speaker, rms, t);
    drawCaption(cap, t);

    // Tiny subtle educational footnote at absolute bottom safe zone
    ctx.save();
    ctx.fillStyle = 'rgba(203, 213, 225, 0.55)';
    ctx.font = '600 18px "Liberation Sans", sans-serif';
    ctx.textAlign = 'center';
    ctx.fillText('Hypothetical 8% avg. annual return, monthly compounding · Educational only', W / 2, 1852);
    ctx.restore();
  }

  window.renderFrame = function (frameIdx) {
    const t = frameIdx / TIMELINE.fps;
    renderAtTime(t, frameIdx);
    return true;
  };

  async function init() {
    const [tlResp, mathResp] = await Promise.all([
      fetch('/timeline.json'),
      fetch('/finance_data.json'),
    ]);
    TIMELINE = await tlResp.json();
    MATH = await mathResp.json();

    const files = {
      plate1: '/assets/plate1_hook.jpg',
      plate2: '/assets/plate2_creep.jpg',
      plate3: '/assets/plate3_split.jpg',
      plate4: '/assets/plate4_payoff.jpg',
      plate5: '/assets/plate5_cover.jpg',
      host_maya: '/assets/host_maya.jpg',
      host_elena: '/assets/host_elena.jpg',
      host_vikram: '/assets/host_vikram.jpg',
      host_aarav: '/assets/host_aarav.jpg',
    };
    await Promise.all(Object.entries(files).map(async ([k, url]) => {
      IMG[k] = await loadImage(url);
    }));

    // Render initial frame 0 and signal ready
    renderAtTime(0, 0);
    window.totalFrames = TIMELINE.total_frames;
    window.sceneReady = true;
  }

  init().catch((err) => {
    console.error('INIT ERROR:', err);
    window.sceneError = err.message;
  });
})();
