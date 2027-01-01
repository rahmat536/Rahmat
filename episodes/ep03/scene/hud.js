// Crisp 2D broadcast HUD overlay: Episode badge, active speaker lower-third,
// mobile-readable green-highlighted captions, and synced Like/Subscribe CTA badges.

export function updateHUD(ctx, W, H, t, timeline, activeSeg, rms) {
  ctx.clearRect(0, 0, W, H);

  // 1. Top-left Episode Pill
  ctx.save();
  ctx.fillStyle = 'rgba(11, 16, 26, 0.78)';
  ctx.strokeStyle = 'rgba(251, 191, 36, 0.65)';
  ctx.lineWidth = 2;
  ctx.beginPath();
  ctx.roundRect(24, 22, 318, 42, 21);
  ctx.fill();
  ctx.stroke();

  // Pulsing live dot
  ctx.fillStyle = `rgba(239, 68, 68, ${0.65 + 0.35 * Math.sin(t * 5)})`;
  ctx.beginPath();
  ctx.arc(48, 43, 6.5, 0, Math.PI * 2);
  ctx.fill();

  ctx.fillStyle = '#fef3c7';
  ctx.font = 'bold 17px system-ui, -apple-system, Arial, sans-serif';
  ctx.textBaseline = 'middle';
  ctx.textAlign = 'left';
  ctx.fillText('THE WEALTH DESK  ·  EP. 03', 66, 44);
  ctx.restore();

  if (!activeSeg) return;

  // 2. Bottom-left Speaker Lower-Third with live mini waveform
  const color = activeSeg.color || '#34d399';
  ctx.save();
  ctx.fillStyle = 'rgba(9, 14, 24, 0.84)';
  ctx.strokeStyle = color;
  ctx.lineWidth = 2.5;
  ctx.beginPath();
  ctx.roundRect(26, H - 178, 286, 74, 14);
  ctx.fill();
  ctx.stroke();

  ctx.fillStyle = color;
  ctx.fillRect(42, H - 160, 4, 38);

  ctx.fillStyle = '#f8fafc';
  ctx.font = 'bold 21px system-ui, Arial, sans-serif';
  ctx.textAlign = 'left';
  ctx.fillText(activeSeg.name, 58, H - 149);

  ctx.fillStyle = '#cbd5e1';
  ctx.font = '500 15px system-ui, Arial, sans-serif';
  ctx.fillText(activeSeg.role, 58, H - 125);

  // Mini active waveform bars
  for (let i = 0; i < 4; i++) {
    const bh = 8 + Math.min(34, (6 + rms * 30) * (0.45 + 0.55 * Math.abs(Math.sin(t * 11 + i * 1.3))));
    ctx.fillStyle = color;
    ctx.beginPath();
    ctx.roundRect(256 + i * 10, H - 141 - bh / 2, 6, bh, 3);
    ctx.fill();
  }
  ctx.restore();

  // 3. Bottom-center Dynamic Captions (5–6 words window, active word highlighted!)
  const words = activeSeg.words || [];
  let curIdx = -1;
  for (let i = 0; i < words.length; i++) {
    if (t >= words[i].start - 0.04) curIdx = i;
  }
  if (curIdx >= 0) {
    const chunkSize = 6;
    const chunkStart = Math.floor(curIdx / chunkSize) * chunkSize;
    const chunk = words.slice(chunkStart, chunkStart + chunkSize);

    ctx.save();
    ctx.font = 'bold 31px system-ui, -apple-system, Arial, sans-serif';
    const gap = 11;
    const widths = chunk.map((w) => ctx.measureText(w.word).width);
    const totalW = widths.reduce((a, b) => a + b, 0) + gap * (chunk.length - 1);
    const boxW = Math.min(W - 80, totalW + 52);
    const boxH = 58;
    const bx = W / 2 - boxW / 2;
    const by = H - 82;

    ctx.fillStyle = 'rgba(10, 14, 22, 0.86)';
    ctx.strokeStyle = 'rgba(255,255,255,0.16)';
    ctx.lineWidth = 1.5;
    ctx.beginPath();
    ctx.roundRect(bx, by, boxW, boxH, 29);
    ctx.fill();
    ctx.stroke();

    let cx = W / 2 - totalW / 2;
    ctx.textAlign = 'left';
    ctx.textBaseline = 'middle';
    chunk.forEach((w, ci) => {
      const isActive = chunkStart + ci === curIdx;
      ctx.fillStyle = isActive ? '#34d399' : '#f8fafc';
      ctx.fillText(w.word, cx, by + boxH / 2 + 1);
      cx += widths[ci] + gap;
    });
    ctx.restore();
  }

  // 4. Synced Like & Subscribe CTA Pop-ups (first occurrence ONLY!)
  const { like_time: likeT, subscribe_time: subT } = timeline.events || {};
  function drawBadge(label, x, y, dt, bgCol, borderCol) {
    if (dt < 0 || dt > 4.2) return;
    const pop = dt < 0.25 ? Math.sin((dt / 0.25) * Math.PI * 0.65) * 1.12 : dt > 3.6 ? Math.max(0, 1 - (dt - 3.6) / 0.6) : 1;
    ctx.save();
    ctx.translate(x, y);
    ctx.scale(pop, pop);
    ctx.fillStyle = bgCol;
    ctx.strokeStyle = borderCol;
    ctx.lineWidth = 3;
    ctx.shadowColor = borderCol;
    ctx.shadowBlur = 18;
    ctx.beginPath();
    ctx.roundRect(-146, -32, 292, 64, 32);
    ctx.fill();
    ctx.stroke();
    ctx.shadowBlur = 0;
    ctx.fillStyle = '#f8fafc';
    ctx.font = 'bold 24px system-ui, Arial, sans-serif';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(label, 0, 1);
    ctx.restore();
  }

  if (likeT != null) drawBadge('👍  LIKED!', W - 180, 130, t - likeT, 'rgba(37, 99, 235, 0.92)', '#93c5fd');
  if (subT != null) drawBadge('🔔  SUBSCRIBED ✓', W - 180, 210, t - subT, 'rgba(220, 38, 38, 0.94)', '#fca5a5');
}
