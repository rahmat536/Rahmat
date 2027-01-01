import * as THREE from '../node_modules/three/build/three.module.js';

// Brand-new 3D Environment for Short 03: Obsidian Financial Colosseum Arena
// Left Zone: Crimson 22% APR Storm Card | Right Zone: Emerald/Gold 8% Crystal Monolith

function makeCardTexture() {
  const c = document.createElement('canvas');
  c.width = 1024; c.height = 640;
  const ctx = c.getContext('2d');

  // Dark obsidian metallic base
  const g = ctx.createLinearGradient(0, 0, 1024, 640);
  g.addColorStop(0, '#14080a');
  g.addColorStop(0.5, '#2b0d14');
  g.addColorStop(1, '#0e0709');
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, 1024, 640);

  // Subtle circuit / crack lines glowing molten crimson
  ctx.strokeStyle = 'rgba(244, 63, 94, 0.72)';
  ctx.lineWidth = 4;
  ctx.shadowColor = '#f43f5e';
  ctx.shadowBlur = 16;
  const cracks = [
    [[0, 120], [180, 165], [310, 110], [450, 210]],
    [[640, 0], [590, 150], [720, 240], [890, 210], [1024, 300]],
    [[210, 640], [290, 480], [460, 440], [580, 560], [700, 640]],
    [[820, 390], [920, 460], [1024, 440]],
  ];
  cracks.forEach((pts) => {
    ctx.beginPath();
    pts.forEach(([x, y], i) => (i === 0 ? ctx.moveTo(x, y) : ctx.lineTo(x, y)));
    ctx.stroke();
  });
  ctx.shadowBlur = 0;

  // Brushed gold EMV chip
  const chip = ctx.createLinearGradient(96, 220, 232, 330);
  chip.addColorStop(0, '#fde68a'); chip.addColorStop(0.5, '#d4af37'); chip.addColorStop(1, '#92400e');
  ctx.fillStyle = chip;
  ctx.beginPath(); ctx.roundRect(96, 224, 138, 104, 16); ctx.fill();
  ctx.strokeStyle = '#78350f'; ctx.lineWidth = 3; ctx.stroke();

  // Giant glowing 22% APR stamp
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.shadowColor = '#ff2a55';
  ctx.shadowBlur = 32;
  ctx.fillStyle = '#fb7185';
  ctx.font = '900 182px system-ui, -apple-system, Arial, sans-serif';
  ctx.fillText('22%', 555, 290);
  ctx.fillStyle = '#fecdd3';
  ctx.font = '800 94px system-ui, Arial, sans-serif';
  ctx.fillText('APR', 555, 438);
  ctx.shadowBlur = 0;

  ctx.fillStyle = 'rgba(254, 205, 211, 0.55)';
  ctx.font = '700 28px system-ui, Arial, sans-serif';
  ctx.textAlign = 'left';
  ctx.fillText('COMPOUNDED MONTHLY', 96, 560);

  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

function makeMonolithLabel(line1, line2, color) {
  const c = document.createElement('canvas');
  c.width = 512; c.height = 512;
  const ctx = c.getContext('2d');
  ctx.clearRect(0, 0, 512, 512);
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.shadowColor = color;
  ctx.shadowBlur = 28;
  ctx.fillStyle = '#fef3c7';
  ctx.font = '900 156px system-ui, Arial, sans-serif';
  ctx.fillText(line1, 256, 205);
  ctx.fillStyle = '#6ee7b7';
  ctx.font = '800 84px system-ui, Arial, sans-serif';
  ctx.fillText(line2, 256, 338);
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

function makeArenaFloorTexture() {
  const c = document.createElement('canvas');
  c.width = 1024; c.height = 1024;
  const ctx = c.getContext('2d');
  ctx.fillStyle = '#111218';
  ctx.fillRect(0, 0, 1024, 1024);

  // Subtle hex grid seams
  const r = 48;
  const dx = r * 1.5;
  const dy = r * Math.sqrt(3);
  for (let row = -1; row < 18; row++) {
    for (let col = -1; col < 18; col++) {
      const cx = col * dx;
      const cy = row * dy + (col % 2 === 0 ? 0 : dy / 2);
      const isLeft = cx < 512;
      ctx.beginPath();
      for (let i = 0; i < 6; i++) {
        const a = (Math.PI / 3) * i;
        const px = cx + r * 0.96 * Math.cos(a);
        const py = cy + r * 0.96 * Math.sin(a);
        i === 0 ? ctx.moveTo(px, py) : ctx.lineTo(px, py);
      }
      ctx.closePath();
      ctx.fillStyle = (row + col) % 3 === 0 ? '#181a24' : '#12131a';
      ctx.fill();
      ctx.strokeStyle = isLeft ? 'rgba(244,63,94,0.30)' : 'rgba(52,211,153,0.30)';
      ctx.lineWidth = 2.5;
      ctx.stroke();
    }
  }
  // Blazing gold center divider crack
  ctx.strokeStyle = '#fbbf24';
  ctx.lineWidth = 6;
  ctx.shadowColor = '#fbbf24';
  ctx.shadowBlur = 18;
  ctx.beginPath(); ctx.moveTo(512, 0); ctx.lineTo(512, 1024); ctx.stroke();
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

export function buildArena(scene) {
  const refs = {
    lightningBolts: [],
    haloRings: [],
    particles: [],
    debris: [],
    shockwave: null,
  };

  // Obsidian hexagonal arena floor
  const floor = new THREE.Mesh(
    new THREE.CylinderGeometry(11, 11.5, 0.35, 36),
    new THREE.MeshStandardMaterial({
      map: makeArenaFloorTexture(),
      roughness: 0.42,
      metalness: 0.55,
    })
  );
  floor.position.y = -0.175;
  floor.receiveShadow = true;
  scene.add(floor);

  // Outer Colosseum monumental monolith columns curving around the back
  const colMat = new THREE.MeshStandardMaterial({ color: 0x171923, roughness: 0.68, metalness: 0.35 });
  const rimMatL = new THREE.MeshBasicMaterial({ color: 0xf43f5e });
  const rimMatR = new THREE.MeshBasicMaterial({ color: 0x10b981 });
  for (let i = 0; i < 11; i++) {
    const ang = Math.PI * 0.92 + (i / 10) * Math.PI * 1.16; // semicircle behind arena
    const rad = 8.4;
    const h = 7.5 + (i % 3) * 1.8;
    const col = new THREE.Mesh(new THREE.BoxGeometry(1.1, h, 0.9), colMat);
    col.position.set(Math.cos(ang) * rad, h / 2 - 0.1, Math.sin(ang) * rad - 1.2);
    col.rotation.y = -ang + Math.PI / 2;
    scene.add(col);

    // Subtle vertical LED slit inside each column
    const slit = new THREE.Mesh(new THREE.BoxGeometry(0.08, h * 0.72, 0.08), i < 5 ? rimMatL : rimMatR);
    slit.position.set(Math.cos(ang) * (rad - 0.48), h * 0.42, Math.sin(ang) * (rad - 0.48) - 1.2);
    slit.rotation.y = -ang + Math.PI / 2;
    scene.add(slit);
  }

  // Stepped rear wall ring for epic Colosseum silhouette
  const ringWall = new THREE.Mesh(
    new THREE.TorusGeometry(9.6, 0.45, 8, 40, Math.PI * 1.3),
    new THREE.MeshStandardMaterial({ color: 0x11131a, roughness: 0.75, metalness: 0.3 })
  );
  ringWall.rotation.x = Math.PI / 2;
  ringWall.rotation.z = Math.PI * 0.85;
  ringWall.position.set(0, 3.6, -1.2);
  scene.add(ringWall);

  // --- CONTENDER A (LEFT): 22% APR Crimson Metal Credit Card ---
  const cardGroup = new THREE.Group();
  const cardTex = makeCardTexture();
  const sideMat = new THREE.MeshStandardMaterial({ color: 0xf43f5e, emissive: 0x9f1239, emissiveIntensity: 0.65, metalness: 0.9, roughness: 0.2 });
  const faceMat = new THREE.MeshStandardMaterial({ map: cardTex, roughness: 0.25, metalness: 0.62, emissive: 0x6b1024, emissiveIntensity: 0.68 });
  const cardMesh = new THREE.Mesh(
    new THREE.BoxGeometry(2.30, 1.44, 0.09),
    [sideMat, sideMat, sideMat, sideMat, faceMat, faceMat]
  );
  cardMesh.castShadow = true;
  cardGroup.add(cardMesh);

  // Spinning crimson storm coil ring around card
  const cardRing = new THREE.Mesh(
    new THREE.TorusGeometry(1.48, 0.032, 10, 48),
    new THREE.MeshBasicMaterial({ color: 0xfb7185 })
  );
  cardGroup.add(cardRing);
  const cardRing2 = new THREE.Mesh(
    new THREE.TorusGeometry(1.68, 0.018, 8, 48),
    new THREE.MeshBasicMaterial({ color: 0xf43f5e, transparent: true, opacity: 0.68 })
  );
  cardRing2.rotation.x = 0.75;
  cardGroup.add(cardRing2);

  // Jagged glowing lightning arcs around the 22% card
  for (let b = 0; b < 4; b++) {
    const pts = [];
    for (let k = 0; k < 6; k++) {
      pts.push(new THREE.Vector3(Math.cos(b * 1.57) * 1.35 + (k - 2.5) * 0.20, (k - 2.5) * 0.42, Math.sin(b * 1.57) * 0.42));
    }
    const geo = new THREE.BufferGeometry().setFromPoints(pts);
    const bolt = new THREE.Line(geo, new THREE.LineBasicMaterial({ color: 0xffb3c4 }));
    cardGroup.add(bolt);
    refs.lightningBolts.push({ bolt, basePts: pts, seed: b * 3.1 });
  }
  cardGroup.position.set(-1.35, 2.72, 0.2);
  scene.add(cardGroup);
  refs.cardGroup = cardGroup;
  refs.cardRing = cardRing;
  refs.cardRing2 = cardRing2;

  // --- CONTENDER B (RIGHT): 8% AVG Emerald & Gold Crystal Monolith ---
  const monoGroup = new THREE.Group();
  const emeraldMat = new THREE.MeshStandardMaterial({
    color: 0x10b981, emissive: 0x065f46, emissiveIntensity: 0.65,
    roughness: 0.14, metalness: 0.35, transparent: true, opacity: 0.92,
  });
  const goldMat = new THREE.MeshStandardMaterial({
    color: 0xfbbf24, emissive: 0x92400e, emissiveIntensity: 0.40,
    roughness: 0.20, metalness: 0.94,
  });
  const crystal = new THREE.Mesh(new THREE.OctahedronGeometry(1.12, 0), emeraldMat);
  crystal.scale.set(0.86, 1.38, 0.72);
  monoGroup.add(crystal);

  // Gold bezel bands framing crystal (clear of 8% AVG text!)
  const bandTop = new THREE.Mesh(new THREE.TorusGeometry(0.68, 0.045, 10, 6), goldMat);
  bandTop.rotation.x = Math.PI / 2;
  bandTop.position.y = 0.72;
  monoGroup.add(bandTop);
  const bandBot = new THREE.Mesh(new THREE.TorusGeometry(0.68, 0.045, 10, 6), goldMat);
  bandBot.rotation.x = Math.PI / 2;
  bandBot.position.y = -0.72;
  monoGroup.add(bandBot);

  // Crisp glowing 8% AVG face plane
  const lblPlane = new THREE.Mesh(
    new THREE.PlaneGeometry(1.48, 1.48),
    new THREE.MeshBasicMaterial({ map: makeMonolithLabel('8%', 'AVG', '#34d399'), transparent: true })
  );
  lblPlane.position.z = 0.88;
  monoGroup.add(lblPlane);

  // Floating ascending golden halo rings
  for (let i = 0; i < 3; i++) {
    const hRing = new THREE.Mesh(
      new THREE.TorusGeometry(1.06 - i * 0.15, 0.02, 8, 40),
      new THREE.MeshBasicMaterial({ color: i % 2 === 0 ? 0x34d399 : 0xfde68a, transparent: true, opacity: 0.78 })
    );
    hRing.rotation.x = Math.PI / 2;
    hRing.position.y = -0.9 + i * 0.9;
    monoGroup.add(hRing);
    refs.haloRings.push(hRing);
  }
  monoGroup.position.set(1.38, 2.55, 0.2);
  scene.add(monoGroup);
  refs.monoGroup = monoGroup;

  // --- DYNAMIC 3D COMPOUNDING COMPARISON TOWERS (rear stage!) ---
  const towerBaseZ = -2.2;
  const towerGeo = new THREE.BoxGeometry(0.95, 1, 0.95);
  const ccTower = new THREE.Mesh(
    towerGeo,
    new THREE.MeshStandardMaterial({ color: 0xf43f5e, emissive: 0xbe123c, emissiveIntensity: 0.55, roughness: 0.25, metalness: 0.6 })
  );
  ccTower.position.set(-1.35, 0.5, towerBaseZ);
  scene.add(ccTower);

  const mktTower = new THREE.Mesh(
    towerGeo,
    new THREE.MeshStandardMaterial({ color: 0x10b981, emissive: 0x047857, emissiveIntensity: 0.50, roughness: 0.22, metalness: 0.55 })
  );
  mktTower.position.set(1.35, 0.5, towerBaseZ);
  scene.add(mktTower);

  const mtgTower = new THREE.Mesh(
    towerGeo,
    new THREE.MeshStandardMaterial({ color: 0x60a5fa, emissive: 0x1d4ed8, emissiveIntensity: 0.45, roughness: 0.25, metalness: 0.6 })
  );
  mtgTower.position.set(0.0, 0.5, towerBaseZ - 0.1);
  mtgTower.visible = false;
  scene.add(mtgTower);

  refs.ccTower = ccTower;
  refs.mktTower = mktTower;
  refs.mtgTower = mtgTower;

  // Expanding center collision shockwave ring
  const shockwave = new THREE.Mesh(
    new THREE.TorusGeometry(0.8, 0.08, 12, 48),
    new THREE.MeshBasicMaterial({ color: 0xfbbf24, transparent: true, opacity: 0 })
  );
  shockwave.rotation.x = Math.PI / 2;
  shockwave.position.set(0, 0.06, 0.2);
  scene.add(shockwave);
  refs.shockwave = shockwave;

  // Floating atmospheric embers & gold motes (left crimson, right gold/emerald)
  for (let i = 0; i < 64; i++) {
    const isLeft = i % 2 === 0;
    const p = new THREE.Mesh(
      new THREE.OctahedronGeometry(0.045 + (i % 3) * 0.02, 0),
      new THREE.MeshBasicMaterial({ color: isLeft ? 0xfb7185 : (i % 4 === 1 ? 0xfde68a : 0x34d399) })
    );
    refs.particles.push({
      mesh: p,
      x: (isLeft ? -1 : 1) * (0.4 + ((i * 73) % 380) / 100),
      z: -2.5 + ((i * 41) % 420) / 100,
      speed: 0.45 + (i % 5) * 0.2,
      phase: i * 0.71,
    });
    scene.add(p);
  }

  // Newtonian rigid-body impact burst shards (slam + bounce at impact_time!)
  for (let i = 0; i < 28; i++) {
    const isGold = i % 2 === 0;
    const shard = new THREE.Mesh(
      isGold ? new THREE.CylinderGeometry(0.11, 0.11, 0.03, 18) : new THREE.BoxGeometry(0.14, 0.14, 0.14),
      new THREE.MeshStandardMaterial({
        color: isGold ? 0xfcd34d : 0xf43f5e,
        emissive: isGold ? 0x92400e : 0x9f1239,
        emissiveIntensity: 0.45,
        metalness: 0.9, roughness: 0.22,
      })
    );
    shard.visible = false;
    scene.add(shard);
    const ang = (i / 28) * Math.PI * 2 + 0.18;
    const spd = 2.0 + (i % 5) * 0.72;
    refs.debris.push({
      mesh: shard,
      vx: Math.cos(ang) * spd,
      vz: Math.sin(ang) * spd,
      vy: 3.4 + (i % 4) * 1.15,
      rx: 6 + (i % 5) * 2,
      rz: 5 + (i % 3) * 3,
    });
  }

  // Arena spotlighting
  const leftRed = new THREE.PointLight(0xf43f5e, 6.5, 16, 1.3);
  leftRed.position.set(-2.6, 3.8, 2.2);
  scene.add(leftRed);
  const rightGreen = new THREE.PointLight(0x10b981, 6.2, 16, 1.3);
  rightGreen.position.set(2.6, 3.5, 2.2);
  scene.add(rightGreen);
  const topGold = new THREE.PointLight(0xfbbf24, 3.5, 18, 1.4);
  topGold.position.set(0, 6.5, 1.6);
  scene.add(topGold);

  refs.update = (t, beat, beatProg, energy, impactTime) => {
    const ease = 1 - Math.pow(1 - Math.min(1, Math.max(0, beatProg)), 3);

    // Floating hero animations
    refs.cardGroup.position.y = 2.75 + Math.sin(t * 2.1) * 0.18;
    refs.cardGroup.rotation.y = 0.28 + Math.sin(t * 1.2) * 0.18;
    refs.cardGroup.rotation.z = -0.10 + Math.cos(t * 1.5) * 0.05;
    refs.cardRing.rotation.z = t * (beat === 'card_pivot' ? 3.8 : 1.4);
    refs.cardRing2.rotation.y = -t * 1.8;

    refs.monoGroup.position.y = 2.55 + Math.sin(t * 1.8 + 1.2) * 0.16;
    refs.monoGroup.rotation.y = -0.25 + Math.sin(t * 0.9) * 0.14;
    refs.haloRings.forEach((hr, i) => {
      hr.position.y = -0.9 + ((t * 0.55 + i * 0.33) % 1.0) * 2.1;
      hr.material.opacity = 0.25 + 0.65 * Math.sin(((t * 0.55 + i * 0.33) % 1.0) * Math.PI);
    });

    // Dynamic electric lightning jitter on 22% card
    refs.lightningBolts.forEach((lb) => {
      const posAttr = lb.bolt.geometry.attributes.position;
      for (let k = 0; k < lb.basePts.length; k++) {
        const b = lb.basePts[k];
        const j = 0.22 * (beat === 'card_pivot' ? 1.8 : 0.9);
        posAttr.setXYZ(
          k,
          b.x + Math.sin(t * 28 + lb.seed + k * 2.3) * j,
          b.y + Math.cos(t * 24 + lb.seed + k * 1.7) * j * 0.6,
          b.z + Math.sin(t * 32 + k) * j * 0.5
        );
      }
      posAttr.needsUpdate = true;
    });

    // Rising atmospheric particles
    refs.particles.forEach((p) => {
      const y = ((t * p.speed + p.phase) % 5.5) + 0.1;
      p.mesh.position.set(p.x + Math.sin(t * 1.2 + p.phase) * 0.18, y, p.z);
      p.mesh.rotation.y = t * 2.2 + p.phase;
    });

    // Tower height animation scaled EXACTLY to verified $10K 10-year math!
    // Max height = 5.6 units -> $88,470 CC, $22,196 Market (~1.40u), $14,183 Mortgage (~0.90u)
    const hMax = 5.4;
    let ccH = 1.6, mktH = 0.9, mtgVis = false;
    if (beat === 'hook') {
      ccH = 1.8 + energy * 0.4;
      mktH = 1.1 + energy * 0.25;
    } else if (beat === 'market_steelman') {
      mktH = 0.4 + 1.38 * ease;
      ccH = 0.8;
    } else if (beat === 'card_pivot') {
      ccH = 1.2 + (hMax - 1.2) * ease;
      mktH = 1.38;
    } else if (beat === 'duel_collision' || beat === 'verdict_cta') {
      ccH = hMax;
      mktH = (22196 / 88470) * hMax; // EXACT verified proportion!
    } else if (beat === 'three_bar_rule') {
      mtgVis = true;
      ccH = hMax;
      mktH = (22196 / 88470) * hMax;
      refs.mtgTower.scale.y = Math.max(0.25, (14183 / 88470) * hMax * ease);
      refs.mtgTower.position.y = refs.mtgTower.scale.y / 2;
      refs.ccTower.position.x = -1.75;
      refs.mktTower.position.x = 1.75;
    }
    if (beat !== 'three_bar_rule') {
      refs.ccTower.position.x = -1.35;
      refs.mktTower.position.x = 1.35;
    }
    refs.ccTower.scale.y = Math.max(0.3, ccH);
    refs.ccTower.position.y = refs.ccTower.scale.y / 2;
    refs.mktTower.scale.y = Math.max(0.3, mktH);
    refs.mktTower.position.y = refs.mktTower.scale.y / 2;
    refs.mtgTower.visible = mtgVis;

    // Climax Newtonian debris burst & shockwave ring!
    const dtImp = impactTime != null ? t - impactTime : -1;
    if (dtImp >= 0 && dtImp < 3.6) {
      refs.shockwave.scale.setScalar(1 + dtImp * 5.2);
      refs.shockwave.material.opacity = Math.max(0, 0.9 - dtImp * 0.55);
      refs.debris.forEach((d) => {
        d.mesh.visible = true;
        // Closed-form gravity with single elastic bounce
        let y = 2.6 + d.vy * dtImp - 4.905 * dtImp * dtImp;
        let xzScale = dtImp;
        if (y < 0.08) {
          const tHit = (d.vy + Math.sqrt(d.vy * d.vy + 4 * 4.905 * (2.6 - 0.08))) / 9.81;
          const dt2 = dtImp - tHit;
          const vHit = Math.abs(d.vy - 9.81 * tHit) * 0.42;
          y = Math.max(0.08, 0.08 + vHit * dt2 - 4.905 * dt2 * dt2);
          xzScale = tHit + dt2 * 0.62;
        }
        d.mesh.position.set(d.vx * xzScale, y, 0.2 + d.vz * xzScale);
        d.mesh.rotation.set(dtImp * d.rx, dtImp * d.rz * 0.5, dtImp * d.rz);
      });
    } else {
      refs.shockwave.material.opacity = 0;
      refs.debris.forEach((d) => (d.mesh.visible = false));
    }
  };

  return refs;
}
