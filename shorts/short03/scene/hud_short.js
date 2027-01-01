// Vertical 9:16 (1080x1920) kinetic VS-Showdown HUD & safe-zone captions
export function updateShortHUD(ctx, W, H, t, timeline, seg, beatProg) {
  ctx.clearRect(0, 0, W, H);
  const beat = seg ? seg.beat : 'hook';
  const ease = 1 - Math.pow(1 - Math.min(1, Math.max(0, beatProg)), 3);

  // Subtle top/bottom vignette for razor-sharp mobile legibility
  const tv = ctx.createLinearGradient(0, 0, 0, 320);
  tv.addColorStop(0, 'rgba(6,7,12,0.72)'); tv.addColorStop(1, 'rgba(6,7,12,0)');
  ctx.fillStyle = tv; ctx.fillRect(0, 0, W, 320);

  const bv = ctx.createLinearGradient(0, H - 560, 0, H);
  bv.addColorStop(0, 'rgba(6,7,12,0)'); bv.addColorStop(1, 'rgba(6,7,12,0.88)');
  ctx.fillStyle = bv; ctx.fillRect(0, H - 560, W, 560);

  // 1. Top brand pill
  ctx.save();
  ctx.fillStyle = 'rgba(10,12,20,0.82)';
  ctx.strokeStyle = 'rgba(251,191,36,0.72)';
  ctx.lineWidth = 3;
  ctx.beginPath(); ctx.roundRect(W / 2 - 260, 96, 520, 62, 31); ctx.fill(); ctx.stroke();
  ctx.fillStyle = '#fde68a';
  ctx.font = '900 28px system-ui, -apple-system, Arial, sans-serif';
  ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  ctx.fillText('THE WEALTH DESK  ·  SHORT 03', W / 2, 128);
  ctx.restore();

  // 2. Top live VS Rate Battle Meter
  ctx.save();
  const my = 186;
  ctx.fillStyle = 'rgba(15,18,28,0.88)';
  ctx.beginPath(); ctx.roundRect(72, my, W - 144, 72, 18); ctx.fill();
  ctx.strokeStyle = 'rgba(255,255,255,0.16)'; ctx.lineWidth = 2; ctx.stroke();

  const barW = (W - 240) / 2;
  // Left crimson 22% bar
  const ccFill = beat === 'card_pivot' || beat === 'duel_collision' || beat === 'verdict_cta' ? 0.96 : 0.68;
  ctx.fillStyle = '#f43f5e';
  ctx.beginPath(); ctx.roundRect(86, my + 12, barW * ccFill, 48, 12); ctx.fill();
  // Right emerald 8% bar
  const mktFill = beat === 'market_steelman' ? 0.82 : 0.42;
  ctx.fillStyle = '#10b981';
  ctx.beginPath(); ctx.roundRect(W - 86 - barW * mktFill, my + 12, barW * mktFill, 48, 12); ctx.fill();

  ctx.textAlign = 'left'; ctx.fillStyle = '#fff'; ctx.font = '900 28px system-ui, Arial, sans-serif';
  ctx.fillText('22% APR', 106, my + 37);
  ctx.textAlign = 'right';
  ctx.fillText('8% AVG', W - 106, my + 37);

  // Center VS badge
  ctx.fillStyle = '#fbbf24';
  ctx.beginPath(); ctx.arc(W / 2, my + 36, 36, 0, Math.PI * 2); ctx.fill();
  ctx.fillStyle = '#0b0e16'; ctx.textAlign = 'center'; ctx.font = '900 28px system-ui, Arial, sans-serif';
  ctx.fillText('VS', W / 2, my + 37);
  ctx.restore();

  // 3. Beat-specific hero overlay graphic (strictly above captions!)
  ctx.save();
  ctx.textAlign = 'center';
  if (beat === 'hook') {
    const sc = 0.82 + 0.18 * ease;
    ctx.translate(W / 2, 470);
    ctx.scale(sc, sc);
    ctx.shadowColor = '#fbbf24'; ctx.shadowBlur = 30;
    ctx.fillStyle = '#fde68a'; ctx.font = '900 84px system-ui, Arial, sans-serif';
    ctx.fillText('NOT EVEN', 0, -42);
    ctx.fillStyle = '#f43f5e'; ctx.font = '900 98px system-ui, Arial, sans-serif';
    ctx.fillText('CLOSE!', 0, 56);
    ctx.shadowBlur = 0;
  } else if (beat === 'market_steelman') {
    ctx.fillStyle = 'rgba(6, 46, 35, 0.88)';
    ctx.strokeStyle = '#34d399'; ctx.lineWidth = 4;
    ctx.beginPath(); ctx.roundRect(96, 316, W - 192, 224, 26); ctx.fill(); ctx.stroke();
    ctx.fillStyle = '#6ee7b7'; ctx.font = '800 32px system-ui, Arial, sans-serif';
    ctx.fillText('INDEX FUND · $10,000 @ 8%', W / 2, 372);
    ctx.fillStyle = '#f8fafc'; ctx.font = '900 58px system-ui, Arial, sans-serif';
    ctx.fillText('5 YR:  $14,898', W / 2, 442);
    ctx.fillStyle = '#fde68a'; ctx.font = '900 58px system-ui, Arial, sans-serif';
    ctx.fillText('10 YR:  $22,196', W / 2, 504);
  } else if (beat === 'card_pivot') {
    ctx.fillStyle = 'rgba(56, 10, 20, 0.90)';
    ctx.strokeStyle = '#fb7185'; ctx.lineWidth = 5;
    ctx.beginPath(); ctx.roundRect(86, 312, W - 172, 240, 28); ctx.fill(); ctx.stroke();
    ctx.fillStyle = '#fecdd3'; ctx.font = '900 34px system-ui, Arial, sans-serif';
    ctx.fillText('22% CREDIT CARD · $10,000', W / 2, 368);
    ctx.fillStyle = '#fda4af'; ctx.font = '900 60px system-ui, Arial, sans-serif';
    ctx.fillText('5 YR:  $29,744', W / 2, 442);
    ctx.fillStyle = '#ff3b5c'; ctx.shadowColor = '#f43f5e'; ctx.shadowBlur = 24;
    ctx.font = '900 72px system-ui, Arial, sans-serif';
    ctx.fillText('10 YR: $88,470', W / 2, 514);
    ctx.shadowBlur = 0;
  } else if (beat === 'duel_collision') {
    ctx.fillStyle = 'rgba(12, 16, 28, 0.90)';
    ctx.strokeStyle = '#fbbf24'; ctx.lineWidth = 4;
    ctx.beginPath(); ctx.roundRect(76, 304, W - 152, 270, 28); ctx.fill(); ctx.stroke();
    ctx.fillStyle = '#fde68a'; ctx.font = '900 36px system-ui, Arial, sans-serif';
    ctx.fillText('DOUBLING TIME CLASH', W / 2, 356);
    ctx.textAlign = 'left';
    ctx.fillStyle = '#fb7185'; ctx.font = '900 44px system-ui, Arial, sans-serif';
    ctx.fillText('22% CARD:  3.2 YRS', 132, 424);
    ctx.fillStyle = '#34d399';
    ctx.fillText('8% INDEX:  8.7 YRS', 132, 480);
    ctx.textAlign = 'center';
    ctx.fillStyle = '#fbbf24'; ctx.font = '900 50px system-ui, Arial, sans-serif';
    ctx.fillText('10-YR GAP:  $66,273', W / 2, 540);
  } else if (beat === 'three_bar_rule') {
    ctx.fillStyle = 'rgba(12, 22, 42, 0.92)';
    ctx.strokeStyle = '#60a5fa'; ctx.lineWidth = 4;
    ctx.beginPath(); ctx.roundRect(84, 308, W - 168, 250, 28); ctx.fill(); ctx.stroke();
    ctx.fillStyle = '#93c5fd'; ctx.font = '900 46px system-ui, Arial, sans-serif';
    ctx.fillText('THE 6% RULE', W / 2, 366);
    ctx.textAlign = 'left';
    ctx.fillStyle = '#60a5fa'; ctx.font = '800 36px system-ui, Arial, sans-serif';
    ctx.fillText('•  3.5% Mortgage  →  INVEST', 138, 434);
    ctx.fillStyle = '#fb7185';
    ctx.fillText('•  > 6% (22% Card) →  PAY OFF', 138, 496);
  } else if (beat === 'verdict_cta') {
    ctx.fillStyle = 'rgba(14, 16, 26, 0.92)';
    ctx.strokeStyle = '#fbbf24'; ctx.lineWidth = 6;
    ctx.shadowColor = '#fbbf24'; ctx.shadowBlur = 24;
    ctx.beginPath(); ctx.roundRect(96, 336, W - 192, 200, 32); ctx.fill(); ctx.stroke();
    ctx.shadowBlur = 0;
    ctx.fillStyle = '#fde68a'; ctx.font = '900 42px system-ui, Arial, sans-serif';
    ctx.fillText('WINNER', W / 2, 392);
    ctx.fillStyle = '#fb7185'; ctx.font = '900 66px system-ui, Arial, sans-serif';
    ctx.fillText('PAY THE CARD', W / 2, 468);
  }
  ctx.restore();

  // 4. Mobile-safe Kinetic Captions (above Shorts title & buttons!)
  if (seg && seg.words && seg.words.length) {
    let cur = -1;
    for (let i = 0; i < seg.words.length; i++) {
      if (t >= seg.words[i].start - 0.04) cur = i;
    }
    if (cur >= 0) {
      const size = 3;
      const start = Math.floor(cur / size) * size;
      const chunk = seg.words.slice(start, start + size);
      const yCap = 1435;
      const accent = beat === 'card_pivot' || beat === 'verdict_cta' ? '#fb7185' : beat === 'market_steelman' ? '#34d399' : '#fbbf24';

      ctx.save();
      let fontSize = 68;
      const gap = 24;
      const maxW = W - 148;
      let widths = [];
      let totalW = 0;
      while (fontSize >= 38) {
        ctx.font = `900 ${fontSize}px system-ui, -apple-system, Arial, sans-serif`;
        widths = chunk.map((w) => ctx.measureText(w.word.toUpperCase()).width);
        totalW = widths.reduce((a, b) => a + b, 0) + gap * (chunk.length - 1);
        if (totalW <= maxW - 56) break;
        fontSize -= 4;
      }
      ctx.textAlign = 'left';
      ctx.textBaseline = 'middle';
      const boxW = Math.min(maxW, totalW + 64);

      ctx.fillStyle = 'rgba(8, 10, 16, 0.78)';
      ctx.beginPath(); ctx.roundRect(W / 2 - boxW / 2, yCap - 56, boxW, 112, 26); ctx.fill();

      let cx = W / 2 - totalW / 2;
      chunk.forEach((w, ci) => {
        const active = start + ci === cur;
        ctx.fillStyle = active ? accent : '#f8fafc';
        ctx.strokeStyle = '#05060a';
        ctx.lineWidth = Math.max(5, Math.round(fontSize * 0.12));
        const txt = w.word.toUpperCase();
        ctx.strokeText(txt, cx, yCap);
        ctx.fillText(txt, cx, yCap);
        cx += widths[ci] + gap;
      });
      ctx.restore();
    }
  }

  // 5. Subscribe pill on verdict
  const subT = timeline.events?.subscribe_time;
  if (subT != null && t >= subT - 0.1) {
    const dt = t - subT;
    const pop = Math.min(1, dt * 4.5);
    ctx.save();
    ctx.translate(W / 2, 1605);
    ctx.scale(pop, pop);
    ctx.fillStyle = '#dc2626';
    ctx.strokeStyle = '#fecaca';
    ctx.lineWidth = 4;
    ctx.beginPath(); ctx.roundRect(-240, -40, 480, 80, 40); ctx.fill(); ctx.stroke();
    ctx.fillStyle = '#fff';
    ctx.font = '900 36px system-ui, Arial, sans-serif';
    ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.fillText('🔔  SUBSCRIBE FOR MORE', 0, 2);
    ctx.restore();
  }

  // Subtle educational disclaimer along safe lower footer
  ctx.save();
  ctx.fillStyle = 'rgba(203,213,225,0.62)';
  ctx.font = '600 22px system-ui, Arial, sans-serif';
  ctx.textAlign = 'center';
  ctx.fillText('Illustrative $10K monthly compounding · Educational only', W / 2, 1740);
  ctx.restore();

  // 6. Impact flash on clash hook, "BUT..." pivot, and verdict!
  if (seg && seg.flash && t - seg.start < 0.24) {
    const alpha = Math.max(0, 1 - (t - seg.start) / 0.24) * 0.55;
    ctx.fillStyle = seg.flash === 'crimson' ? `rgba(244,63,94,${alpha})` : `rgba(253,230,138,${alpha})`;
    ctx.fillRect(0, 0, W, H);
  }
}
