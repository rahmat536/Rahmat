// Luxury Sapphire & Gold vertical 9:16 HUD for Short 04
export function updateS04HUD(ctx, W, H, t, timeline, seg, beatProg) {
  ctx.clearRect(0, 0, W, H);
  const beat = seg ? seg.beat : 'hook';
  const ease = 1 - Math.pow(1 - Math.min(1, Math.max(0, beatProg)), 3);

  // Subtle top/bottom vignette
  const tv = ctx.createLinearGradient(0, 0, 0, 320);
  tv.addColorStop(0, 'rgba(6,11,24,0.72)'); tv.addColorStop(1, 'rgba(6,11,24,0)');
  ctx.fillStyle = tv; ctx.fillRect(0, 0, W, 320);
  const bv = ctx.createLinearGradient(0, H - 560, 0, H);
  bv.addColorStop(0, 'rgba(6,11,24,0)'); bv.addColorStop(1, 'rgba(6,11,24,0.88)');
  ctx.fillStyle = bv; ctx.fillRect(0, H - 560, W, 560);

  // 1. Top brand pill
  ctx.save();
  ctx.fillStyle = 'rgba(10, 18, 36, 0.85)';
  ctx.strokeStyle = 'rgba(251, 191, 36, 0.78)';
  ctx.lineWidth = 3;
  ctx.beginPath(); ctx.roundRect(W / 2 - 260, 92, 520, 62, 31); ctx.fill(); ctx.stroke();
  ctx.fillStyle = '#fde68a';
  ctx.font = '900 28px system-ui, -apple-system, Arial, sans-serif';
  ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  ctx.fillText('THE WEALTH DESK  ·  SHORT 04', W / 2, 124);
  ctx.restore();

  // 2. Live Progress Bar ($0 -> $1,000,000)
  const pct =
    beat === 'hook' ? 0.12 + 0.12 * Math.sin(t * 2.5)
    : beat === 'first_100k' ? 0.10 * ease
    : beat === 'climb_500k' ? 0.10 + 0.40 * ease
    : 0.50 + 0.50 * Math.min(1, ease * 1.15);

  ctx.save();
  const by = 180;
  ctx.fillStyle = 'rgba(10,18,36,0.85)';
  ctx.beginPath(); ctx.roundRect(84, by, W - 168, 42, 21); ctx.fill();
  ctx.strokeStyle = 'rgba(253,230,138,0.35)'; ctx.lineWidth = 2; ctx.stroke();

  const grad = ctx.createLinearGradient(84, 0, W - 84, 0);
  grad.addColorStop(0, '#34d399'); grad.addColorStop(1, '#fbbf24');
  ctx.fillStyle = grad;
  ctx.beginPath(); ctx.roundRect(90, by + 6, Math.max(24, (W - 180) * pct), 30, 15); ctx.fill();

  const shownDollar = beat === 'hook' ? '$500 / MO @ 8%' : `$${Math.round(pct * 1_000_000).toLocaleString()}`;
  ctx.fillStyle = '#fff'; ctx.font = '900 22px system-ui, Arial, sans-serif';
  ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  ctx.fillText(shownDollar, W / 2, by + 22);
  ctx.restore();

  // 3. Beat hero card (cleanly above spiral focal zone)
  ctx.save();
  ctx.textAlign = 'center';
  if (beat === 'hook') {
    ctx.fillStyle = 'rgba(9, 18, 36, 0.80)';
    ctx.strokeStyle = '#fbbf24'; ctx.lineWidth = 4;
    ctx.beginPath(); ctx.roundRect(82, 256, W - 164, 198, 28); ctx.fill(); ctx.stroke();
    ctx.fillStyle = '#6ee7b7'; ctx.font = '800 34px system-ui, Arial, sans-serif';
    ctx.fillText('$500 / MONTH  @  8%', W / 2, 314);
    ctx.fillStyle = '#fde68a'; ctx.shadowColor = '#f59e0b'; ctx.shadowBlur = 24;
    ctx.font = '900 72px system-ui, Arial, sans-serif';
    ctx.fillText('ROAD TO $1M', W / 2, 396);
    ctx.shadowBlur = 0;
  } else if (beat === 'first_100k') {
    ctx.fillStyle = 'rgba(9, 26, 40, 0.88)';
    ctx.strokeStyle = '#34d399'; ctx.lineWidth = 4;
    ctx.beginPath(); ctx.roundRect(96, 256, W - 192, 200, 26); ctx.fill(); ctx.stroke();
    ctx.fillStyle = '#6ee7b7'; ctx.font = '800 34px system-ui, Arial, sans-serif';
    ctx.fillText('FIRST $100,000', W / 2, 312);
    ctx.fillStyle = '#f8fafc'; ctx.font = '900 68px system-ui, Arial, sans-serif';
    ctx.fillText('10.7 YEARS', W / 2, 390);
  } else if (beat === 'climb_500k') {
    ctx.fillStyle = 'rgba(9, 26, 40, 0.88)';
    ctx.strokeStyle = '#60a5fa'; ctx.lineWidth = 4;
    ctx.beginPath(); ctx.roundRect(84, 256, W - 168, 210, 26); ctx.fill(); ctx.stroke();
    ctx.fillStyle = '#93c5fd'; ctx.font = '800 34px system-ui, Arial, sans-serif';
    ctx.fillText('MOMENTUM KICKS IN', W / 2, 312);
    ctx.fillStyle = '#f8fafc'; ctx.font = '900 50px system-ui, Arial, sans-serif';
    ctx.fillText('$250K  →  18.4 YRS', W / 2, 376);
    ctx.fillStyle = '#fde68a';
    ctx.fillText('$500K  →  25.6 YRS', W / 2, 434);
  } else if (beat === 'summit_1m') {
    ctx.fillStyle = 'rgba(38, 24, 6, 0.90)';
    ctx.strokeStyle = '#fde68a'; ctx.lineWidth = 5;
    ctx.shadowColor = '#f59e0b'; ctx.shadowBlur = 24;
    ctx.beginPath(); ctx.roundRect(76, 252, W - 152, 224, 28); ctx.fill(); ctx.stroke();
    ctx.shadowBlur = 0;
    ctx.fillStyle = '#fcd34d'; ctx.font = '800 34px system-ui, Arial, sans-serif';
    ctx.fillText('2ND HALF-MILLION: JUST 7.8 YRS', W / 2, 310);
    ctx.fillStyle = '#fde68a'; ctx.font = '900 84px system-ui, Arial, sans-serif';
    ctx.fillText('$1,000,000', W / 2, 396);
    ctx.fillStyle = '#6ee7b7'; ctx.font = '800 30px system-ui, Arial, sans-serif';
    ctx.fillText('33.4 YEARS TOTAL', W / 2, 450);
  } else if (beat === 'speed_twist') {
    ctx.fillStyle = 'rgba(10, 20, 38, 0.92)';
    ctx.strokeStyle = '#fbbf24'; ctx.lineWidth = 4;
    ctx.beginPath(); ctx.roundRect(76, 252, W - 152, 232, 28); ctx.fill(); ctx.stroke();
    ctx.fillStyle = '#fde68a'; ctx.font = '900 36px system-ui, Arial, sans-serif';
    ctx.fillText('THE ACCELERATION TWIST', W / 2, 304);
    ctx.textAlign = 'left';
    ctx.fillStyle = '#94a3b8'; ctx.font = '800 38px system-ui, Arial, sans-serif';
    ctx.fillText('1st $100K:   10.7 YRS', 136, 368);
    ctx.fillStyle = '#34d399';
    ctx.fillText('Last $100K:  14 MONTHS', 136, 422);
    ctx.textAlign = 'center';
    ctx.fillStyle = '#fcd34d'; ctx.font = '900 34px system-ui, Arial, sans-serif';
    ctx.fillText('$801,516 IS PURE GROWTH (80%)', W / 2, 464);
  } else if (beat === 'verdict_cta') {
    ctx.fillStyle = 'rgba(14, 22, 40, 0.92)';
    ctx.strokeStyle = '#fbbf24'; ctx.lineWidth = 5;
    ctx.beginPath(); ctx.roundRect(84, 256, W - 168, 198, 28); ctx.fill(); ctx.stroke();
    ctx.fillStyle = '#6ee7b7'; ctx.font = '900 38px system-ui, Arial, sans-serif';
    ctx.fillText('ONLY $200,500 PUT IN', W / 2, 322);
    ctx.fillStyle = '#fde68a'; ctx.font = '900 66px system-ui, Arial, sans-serif';
    ctx.fillText('$1M BUILT BY TIME', W / 2, 400);
  }
  ctx.restore();

  // 4. Auto-fitted Mobile-Safe Kinetic Captions
  if (seg && seg.words && seg.words.length) {
    let cur = -1;
    for (let i = 0; i < seg.words.length; i++) {
      if (t >= seg.words[i].start - 0.04) cur = i;
    }
    if (cur >= 0) {
      const size = 3;
      const start = Math.floor(cur / size) * size;
      const chunk = seg.words.slice(start, start + size);
      const yCap = 1445;
      const accent = beat === 'summit_1m' || beat === 'verdict_cta' ? '#fde68a' : '#34d399';

      ctx.save();
      let fontSize = 66;
      const gap = 24;
      const maxW = W - 148;
      let widths = [], totalW = 0;
      while (fontSize >= 38) {
        ctx.font = `900 ${fontSize}px system-ui, -apple-system, Arial, sans-serif`;
        widths = chunk.map((w) => ctx.measureText(w.word.toUpperCase()).width);
        totalW = widths.reduce((a, b) => a + b, 0) + gap * (chunk.length - 1);
        if (totalW <= maxW - 56) break;
        fontSize -= 4;
      }
      ctx.textAlign = 'left'; ctx.textBaseline = 'middle';
      const boxW = Math.min(maxW, totalW + 64);
      ctx.fillStyle = 'rgba(7, 12, 24, 0.80)';
      ctx.beginPath(); ctx.roundRect(W / 2 - boxW / 2, yCap - 56, boxW, 112, 26); ctx.fill();

      let cx = W / 2 - totalW / 2;
      chunk.forEach((w, ci) => {
        const active = start + ci === cur;
        ctx.fillStyle = active ? accent : '#f8fafc';
        ctx.strokeStyle = '#04070e';
        ctx.lineWidth = Math.max(5, Math.round(fontSize * 0.12));
        const txt = w.word.toUpperCase();
        ctx.strokeText(txt, cx, yCap);
        ctx.fillText(txt, cx, yCap);
        cx += widths[ci] + gap;
      });
      ctx.restore();
    }
  }

  // 5. Subscribe pill
  const subT = timeline.events?.subscribe_time;
  if (subT != null && t >= subT - 0.1) {
    const pop = Math.min(1, (t - subT) * 4.5);
    ctx.save();
    ctx.translate(W / 2, 1605);
    ctx.scale(pop, pop);
    ctx.fillStyle = '#dc2626'; ctx.strokeStyle = '#fecaca'; ctx.lineWidth = 4;
    ctx.beginPath(); ctx.roundRect(-240, -40, 480, 80, 40); ctx.fill(); ctx.stroke();
    ctx.fillStyle = '#fff'; ctx.font = '900 36px system-ui, Arial, sans-serif';
    ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.fillText('🔔  SUBSCRIBE FOR MORE', 0, 2);
    ctx.restore();
  }

  // Footer disclaimer
  ctx.save();
  ctx.fillStyle = 'rgba(203,213,225,0.62)';
  ctx.font = '600 22px system-ui, Arial, sans-serif';
  ctx.textAlign = 'center';
  ctx.fillText('Hypothetical 8% avg. return compounded monthly · Educational only', W / 2, 1740);
  ctx.restore();

  // Golden shimmer flash on summit beats
  if (seg && seg.flash && t - seg.start < 0.28) {
    const alpha = Math.max(0, 1 - (t - seg.start) / 0.28) * 0.42;
    ctx.fillStyle = `rgba(253,230,138,${alpha})`;
    ctx.fillRect(0, 0, W, H);
  }
}
