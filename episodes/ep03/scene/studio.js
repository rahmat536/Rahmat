import * as THREE from '../node_modules/three/build/three.module.js';
import { pendulumAngle } from './physics.js';

export function buildStudio(scene, financeData) {
  const refs = {
    oledCanvas: null,
    oledCtx: null,
    oledTex: null,
    tallyRings: [],
    pendants: [],
    steamGroups: [],
    trafficDots: [],
    twinkleWindows: [],
    cityCars: [],
  };

  // Floor (warm dark herringbone-style walnut floor + plush round rug)
  const floor = new THREE.Mesh(
    new THREE.PlaneGeometry(24, 18),
    new THREE.MeshStandardMaterial({ color: 0x1d1714, roughness: 0.72, metalness: 0.08 })
  );
  floor.rotation.x = -Math.PI / 2;
  floor.receiveShadow = true;
  scene.add(floor);

  const rug = new THREE.Mesh(
    new THREE.CylinderGeometry(3.65, 3.65, 0.022, 64),
    new THREE.MeshStandardMaterial({ color: 0x222026, roughness: 0.96, metalness: 0.02 })
  );
  rug.position.set(0, 0.011, 0.25);
  rug.receiveShadow = true;
  scene.add(rug);

  // Subtle brass rug trim ring
  const rugTrim = new THREE.Mesh(
    new THREE.TorusGeometry(3.63, 0.012, 10, 72),
    new THREE.MeshStandardMaterial({ color: 0x9b7c46, roughness: 0.4, metalness: 0.65 })
  );
  rugTrim.rotation.x = Math.PI / 2;
  rugTrim.position.set(0, 0.022, 0.25);
  scene.add(rugTrim);

  // Back wall base
  const backWall = new THREE.Mesh(
    new THREE.BoxGeometry(20, 8.0, 0.2),
    new THREE.MeshStandardMaterial({ color: 0x16141a, roughness: 0.85 })
  );
  backWall.position.set(0, 4.0, -3.55);
  scene.add(backWall);

  // Slatted oak acoustic panels left & right
  const slatMatA = new THREE.MeshStandardMaterial({ color: 0x734a2e, roughness: 0.62, metalness: 0.05 });
  const slatMatB = new THREE.MeshStandardMaterial({ color: 0x5c3921, roughness: 0.68, metalness: 0.04 });
  for (let side of [-1, 1]) {
    for (let i = 0; i < 16; i++) {
      const slat = new THREE.Mesh(
        new THREE.BoxGeometry(0.11, 6.8, 0.09),
        i % 2 === 0 ? slatMatA : slatMatB
      );
      slat.position.set(side * (3.75 + i * 0.21), 3.4, -3.38);
      slat.castShadow = false;
      slat.receiveShadow = true;
      scene.add(slat);
    }
  }

  // Vertical glowing LED accent strips framing the skyline window
  const ledAmber = new THREE.Mesh(
    new THREE.BoxGeometry(0.06, 5.1, 0.06),
    new THREE.MeshBasicMaterial({ color: 0xfbbf24 })
  );
  ledAmber.position.set(-3.55, 2.75, -3.30);
  scene.add(ledAmber);

  const ledEmerald = new THREE.Mesh(
    new THREE.BoxGeometry(0.06, 5.1, 0.06),
    new THREE.MeshBasicMaterial({ color: 0x34d399 })
  );
  ledEmerald.position.set(3.55, 2.75, -3.30);
  scene.add(ledEmerald);

  // Twilight skyline window canvas (animated traffic + twinkling windows!)
  const skyCanvas = document.createElement('canvas');
  skyCanvas.width = 1024;
  skyCanvas.height = 512;
  const skyCtx = skyCanvas.getContext('2d');
  const skyTex = new THREE.CanvasTexture(skyCanvas);
  skyTex.colorSpace = THREE.SRGBColorSpace;
  refs.skyCanvas = skyCanvas;
  refs.skyCtx = skyCtx;
  refs.skyTex = skyTex;

  // Deterministic skyline building data
  const buildings = [];
  for (let i = 0; i < 28; i++) {
    const bw = 28 + ((i * 37) % 36);
    const bh = 90 + ((i * 83) % 210);
    const bx = i * 38 - 10;
    const cols = Math.max(2, Math.floor((bw - 8) / 9));
    const rows = Math.max(4, Math.floor((bh - 18) / 14));
    const wins = [];
    for (let r = 0; r < rows; r++) {
      for (let c = 0; c < cols; c++) {
        const hash = (i * 97 + r * 31 + c * 17) % 100;
        if (hash < 42) {
          wins.push({
            rx: bx + 5 + c * 9,
            ry: 512 - bh + 12 + r * 14,
            warm: hash % 3 !== 0,
            phase: (hash * 0.37) % 6.28,
            blink: hash % 7 === 0,
          });
        }
      }
    }
    buildings.push({ bx, bw, bh, wins, shade: 14 + (i % 4) * 5 });
  }
  refs.buildings = buildings;

  const windowMesh = new THREE.Mesh(
    new THREE.PlaneGeometry(7.0, 4.9),
    new THREE.MeshBasicMaterial({ map: skyTex })
  );
  windowMesh.position.set(0, 2.75, -3.42);
  scene.add(windowMesh);

  // Subtle window mullions for high-rise realism
  const mullionMat = new THREE.MeshStandardMaterial({ color: 0x0f1014, roughness: 0.4, metalness: 0.8 });
  for (const mx of [-1.75, 0, 1.75]) {
    const m = new THREE.Mesh(new THREE.BoxGeometry(0.055, 4.95, 0.08), mullionMat);
    m.position.set(mx, 2.75, -3.37);
    scene.add(m);
  }
  const sill = new THREE.Mesh(new THREE.BoxGeometry(7.22, 0.14, 0.25), mullionMat);
  sill.position.set(0, 0.34, -3.34);
  scene.add(sill);

  // Glowing ON AIR neon sign (left acoustic wall)
  const oaCanvas = document.createElement('canvas');
  oaCanvas.width = 512;
  oaCanvas.height = 160;
  const oaCtx = oaCanvas.getContext('2d');
  oaCtx.fillStyle = '#180c0f';
  oaCtx.fillRect(0, 0, 512, 160);
  oaCtx.strokeStyle = '#ff4d5a';
  oaCtx.lineWidth = 10;
  oaCtx.shadowColor = '#ff2a3c';
  oaCtx.shadowBlur = 20;
  oaCtx.strokeRect(18, 18, 476, 124);
  oaCtx.fillStyle = '#ff7b85';
  oaCtx.font = 'bold 82px system-ui, -apple-system, Arial, sans-serif';
  oaCtx.textAlign = 'center';
  oaCtx.textBaseline = 'middle';
  oaCtx.fillText('ON AIR', 256, 84);
  const oaTex = new THREE.CanvasTexture(oaCanvas);
  oaTex.colorSpace = THREE.SRGBColorSpace;
  const oaSign = new THREE.Mesh(
    new THREE.BoxGeometry(1.18, 0.37, 0.06),
    [
      mullionMat, mullionMat, mullionMat, mullionMat,
      new THREE.MeshBasicMaterial({ map: oaTex }), mullionMat,
    ]
  );
  oaSign.position.set(-4.55, 3.12, -3.26);
  scene.add(oaSign);

  // Floating walnut shelf + finance books (right acoustic wall)
  const shelf = new THREE.Mesh(
    new THREE.BoxGeometry(1.65, 0.07, 0.34),
    new THREE.MeshStandardMaterial({ color: 0x6b4428, roughness: 0.55 })
  );
  shelf.position.set(4.55, 2.86, -3.18);
  scene.add(shelf);
  const bookColors = [0x34d399, 0x60a5fa, 0xfbbf24, 0xfb923c, 0xe2e8f0, 0x10b981];
  for (let i = 0; i < 6; i++) {
    const bh = 0.28 + (i % 3) * 0.05;
    const book = new THREE.Mesh(
      new THREE.BoxGeometry(0.11, bh, 0.22),
      new THREE.MeshStandardMaterial({ color: bookColors[i], roughness: 0.6 })
    );
    book.position.set(4.05 + i * 0.14, 2.895 + bh / 2, -3.18);
    scene.add(book);
  }

  // Potted studio plants (left & right corners)
  function addPlant(px, pz) {
    const g = new THREE.Group();
    const pot = new THREE.Mesh(
      new THREE.CylinderGeometry(0.32, 0.23, 0.62, 24),
      new THREE.MeshStandardMaterial({ color: 0x8f4e32, roughness: 0.78 })
    );
    pot.position.y = 0.31;
    pot.castShadow = true;
    g.add(pot);
    const stem = new THREE.Mesh(
      new THREE.CylinderGeometry(0.032, 0.05, 1.35, 10),
      new THREE.MeshStandardMaterial({ color: 0x4b3322, roughness: 0.85 })
    );
    stem.position.y = 1.08;
    g.add(stem);
    const leafMat1 = new THREE.MeshStandardMaterial({ color: 0x2f7d52, roughness: 0.65 });
    const leafMat2 = new THREE.MeshStandardMaterial({ color: 0x3b9460, roughness: 0.62 });
    for (let i = 0; i < 16; i++) {
      const ang = i * 2.399;
      const rad = 0.16 + (i % 4) * 0.11;
      const ly = 1.02 + i * 0.068;
      const leaf = new THREE.Mesh(
        new THREE.SphereGeometry(0.18 + (i % 3) * 0.03, 12, 8),
        i % 2 === 0 ? leafMat1 : leafMat2
      );
      leaf.scale.set(1.35, 0.22, 0.9);
      leaf.position.set(Math.cos(ang) * rad, ly, Math.sin(ang) * rad);
      leaf.rotation.y = -ang;
      leaf.rotation.z = 0.22;
      g.add(leaf);
    }
    g.position.set(px, 0, pz);
    scene.add(g);
  }
  addPlant(-4.65, -2.05);
  addPlant(4.65, -2.05);

  // Live OLED Wall Display (unobstructed above hosts!)
  const oledCanvas = document.createElement('canvas');
  oledCanvas.width = 1280;
  oledCanvas.height = 640;
  const oledCtx = oledCanvas.getContext('2d');
  const oledTex = new THREE.CanvasTexture(oledCanvas);
  oledTex.colorSpace = THREE.SRGBColorSpace;
  refs.oledCanvas = oledCanvas;
  refs.oledCtx = oledCtx;
  refs.oledTex = oledTex;

  const oledFrame = new THREE.Mesh(
    new THREE.BoxGeometry(3.96, 2.06, 0.09),
    new THREE.MeshStandardMaterial({ color: 0x0d1118, roughness: 0.35, metalness: 0.78 })
  );
  oledFrame.position.set(0, 3.25, -3.12);
  scene.add(oledFrame);

  const oledScreen = new THREE.Mesh(
    new THREE.PlaneGeometry(3.78, 1.89),
    new THREE.MeshBasicMaterial({ map: oledTex })
  );
  oledScreen.position.set(0, 3.25, -3.06);
  scene.add(oledScreen);

  // Subtle emerald rim glow around OLED
  const oledGlowBorder = new THREE.Mesh(
    new THREE.BoxGeometry(3.86, 1.97, 0.015),
    new THREE.MeshBasicMaterial({ color: 0x10b981, transparent: true, opacity: 0.5 })
  );
  oledGlowBorder.position.set(0, 3.25, -3.072);
  scene.add(oledGlowBorder);

  // Hanging Edison Pendant Lights (pendulum physics!)
  for (const px of [-2.4, 2.4]) {
    const pivot = new THREE.Group();
    pivot.position.set(px, 5.4, -0.35);
    const cord = new THREE.Mesh(
      new THREE.CylinderGeometry(0.012, 0.012, 1.35, 8),
      new THREE.MeshStandardMaterial({ color: 0x141418, roughness: 0.8 })
    );
    cord.position.y = -0.675;
    pivot.add(cord);
    const shade = new THREE.Mesh(
      new THREE.ConeGeometry(0.22, 0.18, 24, 1, true),
      new THREE.MeshStandardMaterial({ color: 0x1e2128, roughness: 0.35, metalness: 0.85, side: THREE.DoubleSide })
    );
    shade.position.y = -1.36;
    pivot.add(shade);
    const bulb = new THREE.Mesh(
      new THREE.SphereGeometry(0.075, 16, 12),
      new THREE.MeshBasicMaterial({ color: 0xffe4a8 })
    );
    bulb.position.y = -1.43;
    pivot.add(bulb);
    const lamp = new THREE.PointLight(0xffd088, 2.6, 8.5, 1.6);
    lamp.position.y = -1.55;
    pivot.add(lamp);
    scene.add(pivot);
    refs.pendants.push(pivot);
  }

  // Curved Walnut Broadcast Roundtable (clean wide front + depth so hands NEVER clip)
  const tableTopY = 0.78;
  const tableGroup = new THREE.Group();
  const tableMat = new THREE.MeshStandardMaterial({ color: 0x7c533c, roughness: 0.34, metalness: 0.12 });
  const top = new THREE.Mesh(new THREE.CylinderGeometry(2.85, 2.85, 0.09, 72), tableMat);
  top.scale.set(1.06, 1.0, 0.49);
  top.position.set(0, tableTopY - 0.045, 0.62);
  top.receiveShadow = true;
  top.castShadow = true;
  tableGroup.add(top);

  // Subtle brass bevel trim ring around the desk edge
  const edgeTrim = new THREE.Mesh(
    new THREE.TorusGeometry(2.855, 0.012, 8, 84),
    new THREE.MeshStandardMaterial({ color: 0xd4af37, roughness: 0.28, metalness: 0.88 })
  );
  edgeTrim.rotation.x = Math.PI / 2;
  edgeTrim.scale.set(1.06, 0.49, 1.0);
  edgeTrim.position.set(0, tableTopY - 0.032, 0.62);
  tableGroup.add(edgeTrim);

  // Matte black pedestal legs + footrest rail
  const legMat = new THREE.MeshStandardMaterial({ color: 0x16171b, roughness: 0.5, metalness: 0.65 });
  for (const lx of [-1.55, 1.55]) {
    const col = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.13, 0.72, 20), legMat);
    col.position.set(lx, 0.36, 0.62);
    tableGroup.add(col);
    const base = new THREE.Mesh(new THREE.CylinderGeometry(0.55, 0.58, 0.04, 28), legMat);
    base.position.set(lx, 0.02, 0.62);
    tableGroup.add(base);
  }
  const rail = new THREE.Mesh(new THREE.BoxGeometry(3.15, 0.06, 0.08), legMat);
  rail.position.set(0, 0.24, 0.62);
  tableGroup.add(rail);
  scene.add(tableGroup);

  // Brass coin tray (front-right, cleanly clear of mugs & mics!)
  const trayGroup = new THREE.Group();
  const brassMat = new THREE.MeshStandardMaterial({ color: 0xd4a942, roughness: 0.25, metalness: 0.92 });
  const trayBase = new THREE.Mesh(
    new THREE.CylinderGeometry(0.35, 0.33, 0.014, 48),
    new THREE.MeshStandardMaterial({ color: 0x201a14, roughness: 0.45, metalness: 0.65 })
  );
  trayBase.position.y = 0.007;
  trayGroup.add(trayBase);
  const trayRim = new THREE.Mesh(new THREE.TorusGeometry(0.34, 0.02, 12, 48), brassMat);
  trayRim.rotation.x = Math.PI / 2;
  trayRim.position.y = 0.024;
  trayGroup.add(trayRim);
  trayGroup.position.set(1.42, tableTopY, 0.98);
  scene.add(trayGroup);

  // Rigid-body Gold Coin (Vikram's drop!)
  const coinMesh = new THREE.Mesh(
    new THREE.CylinderGeometry(0.056, 0.056, 0.016, 32),
    new THREE.MeshStandardMaterial({ color: 0xfcd34d, emissive: 0x92400e, emissiveIntensity: 0.35, roughness: 0.18, metalness: 0.96 })
  );
  coinMesh.castShadow = true;
  coinMesh.visible = false;
  scene.add(coinMesh);
  refs.coinMesh = coinMesh;

  // Broadcast tabletop microphones + glowing active-speaker tally rings + mugs w/ steam
  const hostXs = [-1.92, -0.66, 0.66, 1.92];
  const hostColors = [0x34d399, 0x60a5fa, 0xfb923c, 0xfbbf24];
  const micZ = 0.68;

  hostXs.forEach((hx, i) => {
    // Mic stand + body
    const stand = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.025, 0.24, 10), legMat);
    stand.position.set(hx, tableTopY + 0.12, micZ);
    scene.add(stand);
    const micBase = new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.09, 0.022, 18), legMat);
    micBase.position.set(hx, tableTopY + 0.011, micZ);
    scene.add(micBase);
    const tally = new THREE.Mesh(
      new THREE.TorusGeometry(0.078, 0.01, 10, 24),
      new THREE.MeshBasicMaterial({ color: hostColors[i], transparent: true, opacity: 0.22 })
    );
    tally.rotation.x = Math.PI / 2;
    tally.position.set(hx, tableTopY + 0.024, micZ);
    scene.add(tally);
    refs.tallyRings.push(tally);

    const capsule = new THREE.Mesh(
      new THREE.CylinderGeometry(0.042, 0.042, 0.18, 16),
      new THREE.MeshStandardMaterial({ color: 0x1e2026, roughness: 0.72, metalness: 0.3 })
    );
    capsule.rotation.x = Math.PI * 0.42;
    capsule.position.set(hx, tableTopY + 0.27, micZ - 0.03);
    scene.add(capsule);

    // Ceramic coffee mug + buoyancy steam wisps (placed cleanly clear of brass tray!)
    const mugX = i === 3 ? hx + 0.36 : hx + (i % 2 === 0 ? 0.34 : -0.34);
    const mugZ = i === 3 ? 0.80 : 0.78;
    const mugColor = i % 2 === 0 ? 0xf1f5f9 : 0x1e293b;
    const mug = new THREE.Mesh(
      new THREE.CylinderGeometry(0.064, 0.058, 0.14, 18),
      new THREE.MeshStandardMaterial({ color: mugColor, roughness: 0.35 })
    );
    mug.position.set(mugX, tableTopY + 0.07, mugZ);
    scene.add(mug);

    const steamGroup = new THREE.Group();
    steamGroup.position.set(mugX, tableTopY + 0.16, mugZ);
    const wisps = [];
    for (let w = 0; w < 3; w++) {
      const puff = new THREE.Mesh(
        new THREE.SphereGeometry(0.032, 8, 8),
        new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.16 })
      );
      steamGroup.add(puff);
      wisps.push(puff);
    }
    scene.add(steamGroup);
    refs.steamGroups.push({ group: steamGroup, wisps, phase: i * 1.7 });
  });

  // Render helper for skyline window
  function updateSkyline(t) {
    const ctx = refs.skyCtx;
    const g = ctx.createLinearGradient(0, 0, 0, 512);
    g.addColorStop(0.0, '#090e26');
    g.addColorStop(0.55, '#1b1d47');
    g.addColorStop(0.84, '#4c2c57');
    g.addColorStop(1.0, '#80414f');
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, 1024, 512);

    // Stars
    ctx.fillStyle = 'rgba(255,255,255,0.65)';
    for (let i = 0; i < 45; i++) {
      const sx = (i * 197 + 40) % 1024;
      const sy = (i * 73 + 18) % 210;
      const tw = 0.55 + 0.45 * Math.sin(t * 1.7 + i);
      ctx.globalAlpha = tw * 0.75;
      ctx.fillRect(sx, sy, 2.2, 2.2);
    }
    ctx.globalAlpha = 1;

    // Skyline buildings + twinkling windows
    for (const b of refs.buildings) {
      ctx.fillStyle = `rgb(${b.shade}, ${b.shade + 2}, ${b.shade + 16})`;
      ctx.fillRect(b.bx, 512 - b.bh, b.bw, b.bh);
      for (const w of b.wins) {
        let a = 0.85;
        if (w.blink) a = 0.25 + 0.7 * (0.5 + 0.5 * Math.sin(t * 2.2 + w.phase));
        ctx.fillStyle = w.warm ? `rgba(253, 211, 114, ${a})` : `rgba(147, 197, 253, ${a * 0.85})`;
        ctx.fillRect(w.rx, w.ry, 5, 7);
      }
    }

    // Subtle moving traffic bokeh along bottom skyline edge
    for (let c = 0; c < 12; c++) {
      const dir = c % 2 === 0 ? 1 : -1;
      const speed = 38 + (c % 5) * 14;
      const cx = ((c * 130 + dir * t * speed) % 1080 + 1080) % 1080 - 28;
      ctx.fillStyle = dir === 1 ? 'rgba(255,235,170,0.72)' : 'rgba(255,95,95,0.68)';
      ctx.fillRect(cx, 492 + (c % 3) * 5, 16, 4);
    }
    refs.skyTex.needsUpdate = true;
  }

  // Render helper for live OLED Wall Display (1280x640)
  function updateOLED(t, mode, speakerColor, rms, segProgress) {
    const ctx = refs.oledCtx;
    const W = 1280;
    const H = 640;

    const bg = ctx.createLinearGradient(0, 0, 0, H);
    bg.addColorStop(0, '#09101a');
    bg.addColorStop(1, '#0d1924');
    ctx.fillStyle = bg;
    ctx.fillRect(0, 0, W, H);

    // Subtle fintech grid lines
    ctx.strokeStyle = 'rgba(52,211,153,0.08)';
    ctx.lineWidth = 1.5;
    for (let gx = 0; gx <= W; gx += 80) {
      ctx.beginPath(); ctx.moveTo(gx, 0); ctx.lineTo(gx, H); ctx.stroke();
    }
    for (let gy = 0; gy <= H; gy += 80) {
      ctx.beginPath(); ctx.moveTo(0, gy); ctx.lineTo(W, gy); ctx.stroke();
    }

    // Outer neon border
    ctx.strokeStyle = mode === 'cta' ? '#fbbf24' : '#34d399';
    ctx.lineWidth = 8;
    ctx.strokeRect(18, 18, W - 36, H - 36);

    const p = Math.min(1, Math.max(0, segProgress));
    const ease = 1 - Math.pow(1 - p, 3);

    ctx.textAlign = 'center';
    if (mode === 'hook') {
      ctx.fillStyle = '#34d399';
      ctx.font = 'bold 34px system-ui, Arial, sans-serif';
      ctx.fillText('EP. 03  ·  OPPORTUNITY COST MATH', W / 2, 108);

      ctx.fillStyle = '#f8fafc';
      ctx.font = 'bold 76px system-ui, Arial, sans-serif';
      ctx.fillText('THE $48,000 CAR MISTAKE', W / 2, 200);

      // Audio-reactive equalizer bars
      const bars = 30;
      const bw = 24;
      const gap = 12;
      const startX = W / 2 - (bars * (bw + gap) - gap) / 2;
      for (let i = 0; i < bars; i++) {
        const dist = Math.abs(i - bars / 2) / (bars / 2);
        const wave = 0.25 + 0.75 * Math.abs(Math.sin(t * 5.2 + i * 0.45));
        const bh = Math.max(26, (50 + rms * 185) * (1 - dist * 0.55) * wave);
        ctx.fillStyle = i % 2 === 0 ? '#34d399' : '#fbbf24';
        ctx.beginPath();
        ctx.roundRect(startX + i * (bw + gap), 425 - bh / 2, bw, bh, 8);
        ctx.fill();
      }
      ctx.fillStyle = '#cbd5e1';
      ctx.font = '600 30px system-ui, Arial, sans-serif';
      ctx.fillText('$750/mo Car Payment  vs.  8% Index Fund', W / 2, 560);
    } else if (mode === 'loan_breakdown') {
      ctx.fillStyle = '#60a5fa';
      ctx.font = 'bold 36px system-ui, Arial, sans-serif';
      ctx.fillText('TYPICAL $48,000 AUTO LOAN (6.0% APR · 72 MO)', W / 2, 95);

      const cards = [
        { label: 'CAR PRICE', val: '$48,000', sub: '$3K Down · $45K Loan', col: '#f8fafc' },
        { label: 'MONTHLY NOTE', val: '$750/mo', sub: 'Exact: $745.78/mo', col: '#fbbf24' },
        { label: '6-YR RESALE', val: '$21,600', sub: '~55% Depreciation', col: '#fb7185' },
      ];
      cards.forEach((c, i) => {
        const cx = 92 + i * 380;
        ctx.fillStyle = 'rgba(255,255,255,0.06)';
        ctx.beginPath(); ctx.roundRect(cx, 170, 340, 320, 22); ctx.fill();
        ctx.strokeStyle = c.col; ctx.lineWidth = 4; ctx.stroke();
        ctx.fillStyle = '#94a3b8'; ctx.font = 'bold 28px system-ui, Arial, sans-serif';
        ctx.fillText(c.label, cx + 170, 240);
        ctx.fillStyle = c.col; ctx.font = 'bold 68px system-ui, Arial, sans-serif';
        ctx.fillText(c.val, cx + 170, 348);
        ctx.fillStyle = '#cbd5e1'; ctx.font = '500 26px system-ui, Arial, sans-serif';
        ctx.fillText(c.sub, cx + 170, 428);
      });
    } else if (mode === 'depreciation') {
      ctx.fillStyle = '#fb923c';
      ctx.font = 'bold 36px system-ui, Arial, sans-serif';
      ctx.fillText('6-YEAR DEPRECIATION REALITY CHECK', W / 2, 92);

      // Horizontal comparison bars
      const bx = 260;
      const maxW = 760;
      ctx.textAlign = 'left';
      ctx.fillStyle = '#e2e8f0'; ctx.font = 'bold 34px system-ui, Arial, sans-serif';
      ctx.fillText('Day 1 Sticker Price', bx, 200);
      ctx.fillStyle = '#334155';
      ctx.beginPath(); ctx.roundRect(bx, 220, maxW, 74, 14); ctx.fill();
      ctx.fillStyle = '#60a5fa';
      ctx.beginPath(); ctx.roundRect(bx, 220, maxW * ease, 74, 14); ctx.fill();
      ctx.fillStyle = '#f8fafc'; ctx.font = 'bold 38px system-ui, Arial, sans-serif';
      ctx.fillText('$48,000', bx + maxW + 26, 270);

      ctx.fillStyle = '#e2e8f0'; ctx.font = 'bold 34px system-ui, Arial, sans-serif';
      ctx.fillText('Value After 6 Years', bx, 365);
      ctx.fillStyle = '#334155';
      ctx.beginPath(); ctx.roundRect(bx, 385, maxW, 74, 14); ctx.fill();
      ctx.fillStyle = '#fb7185';
      ctx.beginPath(); ctx.roundRect(bx, 385, maxW * 0.45 * ease, 74, 14); ctx.fill();
      ctx.fillStyle = '#fda4af'; ctx.font = 'bold 38px system-ui, Arial, sans-serif';
      ctx.fillText('$21,600', bx + maxW * 0.45 + 26, 435);

      ctx.textAlign = 'center';
      ctx.fillStyle = '#fbbf24'; ctx.font = 'bold 52px system-ui, Arial, sans-serif';
      ctx.fillText('-$26,400 GONE TO DEPRECIATION', W / 2, 558);
    } else if (mode === 'compounding_bars') {
      ctx.fillStyle = '#34d399';
      ctx.font = 'bold 36px system-ui, Arial, sans-serif';
      ctx.fillText('INVEST $750/MO AT 8% AVG. ANNUAL RETURN', W / 2, 90);

      const vals = [
        { lbl: '10 YEARS', put: '$90K in', amt: 137210, text: '$137,210', col: '#60a5fa' },
        { lbl: '20 YEARS', put: '$180K in', amt: 441765, text: '$441,765', col: '#34d399' },
        { lbl: '30 YEARS', put: '$270K in', amt: 1117770, text: '$1,117,770', col: '#fbbf24' },
      ];
      const baseY = 472;
      const maxH = 278;
      vals.forEach((v, i) => {
        const cx = 270 + i * 370;
        const bw = 188;
        const bh = Math.max(24, (v.amt / 1117770) * maxH * (i < 2 ? ease : Math.min(1, ease * 1.15)));
        ctx.fillStyle = v.col;
        ctx.beginPath(); ctx.roundRect(cx - bw / 2, baseY - bh, bw, bh, [16, 16, 4, 4]); ctx.fill();
        ctx.fillStyle = '#f8fafc'; ctx.font = 'bold 42px system-ui, Arial, sans-serif';
        ctx.fillText(v.text, cx, baseY - bh - 20);
        ctx.fillStyle = '#e2e8f0'; ctx.font = 'bold 30px system-ui, Arial, sans-serif';
        ctx.fillText(v.lbl, cx, 514);
        ctx.fillStyle = '#94a3b8'; ctx.font = '500 24px system-ui, Arial, sans-serif';
        ctx.fillText(v.put, cx, 548);
      });
    } else if (mode === 'million_reveal') {
      ctx.fillStyle = '#34d399';
      ctx.font = 'bold 36px system-ui, Arial, sans-serif';
      ctx.fillText('30-YEAR OPPORTUNITY COST ($750/MO @ 8%)', W / 2, 114);

      const pulse = 1 + 0.025 * Math.sin(t * 5.0);
      ctx.save();
      ctx.translate(W / 2, 275);
      ctx.scale(pulse, pulse);
      ctx.shadowColor = '#fbbf24';
      ctx.shadowBlur = 32;
      ctx.fillStyle = '#fbbf24';
      ctx.font = 'bold 148px system-ui, Arial, sans-serif';
      ctx.fillText('$1,117,770', 0, 20);
      ctx.restore();

      ctx.fillStyle = '#e2e8f0';
      ctx.font = '600 36px system-ui, Arial, sans-serif';
      ctx.fillText('$270K Contributed   +   $847,770 Compounding Growth', W / 2, 412);

      ctx.fillStyle = 'rgba(52,211,153,0.16)';
      ctx.beginPath(); ctx.roundRect(120, 462, 1040, 92, 18); ctx.fill();
      ctx.strokeStyle = '#34d399'; ctx.lineWidth = 3; ctx.stroke();
      ctx.fillStyle = '#6ee7b7'; ctx.font = 'bold 34px system-ui, Arial, sans-serif';
      ctx.fillText('Skip just ONE 6-yr note ($54K) → $467,786 by Yr 30', W / 2, 519);
    } else if (mode === 'rule_card') {
      ctx.fillStyle = '#fb923c';
      ctx.font = 'bold 38px system-ui, Arial, sans-serif';
      ctx.fillText('THE WEALTH DESK TAKEAWAY', W / 2, 128);

      ctx.fillStyle = '#f8fafc';
      ctx.font = 'bold 80px system-ui, Arial, sans-serif';
      ctx.fillText('THE +4 YEAR CAR RULE', W / 2, 250);

      const bullets = [
        '1. Buy a reliable car — skip the $750/mo treadmill',
        '2. Keep driving it 4 extra payment-free years',
        '3. Auto-invest that payment into broad index funds',
      ];
      ctx.textAlign = 'left';
      bullets.forEach((b, i) => {
        ctx.fillStyle = i === 2 ? '#34d399' : '#e2e8f0';
        ctx.font = 'bold 38px system-ui, Arial, sans-serif';
        ctx.fillText(b, 180, 365 + i * 74);
      });
    } else {
      // CTA screen
      ctx.fillStyle = '#fbbf24';
      ctx.font = 'bold 42px system-ui, Arial, sans-serif';
      ctx.fillText('THE WEALTH DESK  ·  EP. 03', W / 2, 152);
      ctx.fillStyle = '#f8fafc';
      ctx.font = 'bold 88px system-ui, Arial, sans-serif';
      ctx.fillText('LIKE & SUBSCRIBE', W / 2, 275);
      ctx.fillStyle = '#34d399';
      ctx.font = 'bold 38px system-ui, Arial, sans-serif';
      ctx.fillText('Clear USA Money Math Every Week', W / 2, 370);

      const bars = 22;
      const startX = W / 2 - (bars * 36 - 12) / 2;
      for (let i = 0; i < bars; i++) {
        const bh = 28 + (28 + rms * 95) * (0.4 + 0.6 * Math.abs(Math.sin(t * 5.8 + i * 0.5)));
        ctx.fillStyle = i % 2 === 0 ? '#34d399' : '#fbbf24';
        ctx.beginPath(); ctx.roundRect(startX + i * 36, 510 - bh / 2, 24, bh, 8); ctx.fill();
      }
    }

    // Subtle disclaimer strip on data screens
    if (mode !== 'hook' && mode !== 'cta') {
      ctx.textAlign = 'center';
      ctx.fillStyle = 'rgba(148,163,184,0.65)';
      ctx.font = '500 18px system-ui, Arial, sans-serif';
      ctx.fillText('Hypothetical 8% annual return compounded monthly · Educational only, not financial advice', W / 2, 608);
    }

    refs.oledTex.needsUpdate = true;
  }

  refs.update = (t, activeSpeakerIdx, activeSpeakerColor, activeRms, screenMode, segProgress, coinState) => {
    updateSkyline(t);
    updateOLED(t, screenMode, activeSpeakerColor, activeRms, segProgress);

    // Pendulum Edison lights
    refs.pendants.forEach((p, i) => {
      p.rotation.z = pendulumAngle(t, 1.55, 0.025, i * 1.4);
    });

    // Tally rings pulse on active speaker
    refs.tallyRings.forEach((ring, i) => {
      const active = i === activeSpeakerIdx;
      ring.material.opacity = active ? 0.68 + 0.3 * Math.sin(t * 10) : 0.16;
      ring.scale.setScalar(active ? 1.06 + activeRms * 0.12 : 1.0);
    });

    // Rising coffee steam buoyancy wisps
    refs.steamGroups.forEach((sg) => {
      sg.wisps.forEach((w, wi) => {
        const life = ((t * 0.55 + sg.phase + wi * 0.33) % 1.0);
        w.position.y = life * 0.28;
        w.position.x = Math.sin(t * 1.8 + wi + sg.phase) * 0.03 * life;
        w.scale.setScalar(0.6 + life * 1.3);
        w.material.opacity = (1 - life) * 0.16;
      });
    });

    // Vikram's rigid-body gold coin drop
    if (coinState && coinState.visible) {
      refs.coinMesh.visible = true;
      refs.coinMesh.position.set(coinState.x, coinState.y, coinState.z);
      refs.coinMesh.rotation.set(coinState.rx, t * 2.5 * (coinState.rested ? 0 : 1), coinState.rz);
    } else {
      refs.coinMesh.visible = false;
    }
  };

  return refs;
}
