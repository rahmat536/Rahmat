import * as THREE from '../node_modules/three/build/three.module.js';

// Brand-new 3D Environment for Short 04: Illuminated Sapphire & Gold Sky-Vault Atrium
// Spiral glass-and-gold compounding staircase ascending from $100K -> $1,000,000!

function makeMarbleFloorTex() {
  const c = document.createElement('canvas');
  c.width = 1024; c.height = 1024;
  const ctx = c.getContext('2d');
  const g = ctx.createRadialGradient(512, 512, 40, 512, 512, 512);
  g.addColorStop(0, '#172542');
  g.addColorStop(0.65, '#0d172b');
  g.addColorStop(1, '#070c18');
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, 1024, 1024);

  // Subtle marble veins
  ctx.strokeStyle = 'rgba(148, 163, 184, 0.14)';
  ctx.lineWidth = 2;
  for (let v = 0; v < 22; v++) {
    ctx.beginPath();
    let x = (v * 97) % 1024, y = 0;
    ctx.moveTo(x, y);
    for (let s = 0; s < 10; s++) {
      x += Math.sin(v + s * 1.4) * 58;
      y += 108;
      ctx.lineTo(x, y);
    }
    ctx.stroke();
  }
  // Concentric brushed-gold latitude rings
  ctx.strokeStyle = 'rgba(251, 191, 36, 0.42)';
  [120, 230, 350, 465].forEach((r, i) => {
    ctx.lineWidth = i === 1 ? 5 : 3;
    ctx.beginPath(); ctx.arc(512, 512, r, 0, Math.PI * 2); ctx.stroke();
  });
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

function makeStepLabel(amount, years, isSummit = false) {
  const c = document.createElement('canvas');
  c.width = 512; c.height = 256;
  const ctx = c.getContext('2d');
  ctx.clearRect(0, 0, 512, 256);
  ctx.fillStyle = isSummit ? 'rgba(66, 38, 6, 0.88)' : 'rgba(6, 36, 38, 0.85)';
  ctx.strokeStyle = isSummit ? '#fde68a' : '#34d399';
  ctx.lineWidth = isSummit ? 10 : 7;
  ctx.beginPath(); ctx.roundRect(22, 26, 468, 204, 30); ctx.fill(); ctx.stroke();

  ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  ctx.fillStyle = isSummit ? '#fde68a' : '#f8fafc';
  ctx.shadowColor = isSummit ? '#f59e0b' : '#34d399';
  ctx.shadowBlur = isSummit ? 24 : 14;
  ctx.font = `900 ${isSummit ? 88 : 82}px system-ui, Arial, sans-serif`;
  ctx.fillText(amount, 256, 102);
  ctx.shadowBlur = 0;
  ctx.fillStyle = isSummit ? '#fcd34d' : '#6ee7b7';
  ctx.font = '800 44px system-ui, Arial, sans-serif';
  ctx.fillText(years, 256, 178);

  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

export function buildAtrium(scene) {
  const refs = {
    steps: [],
    motes: [],
    summitRings: [],
    summitBeam: null,
    twistBars: null,
  };

  // Reflective midnight-sapphire marble rotunda floor
  const floor = new THREE.Mesh(
    new THREE.CylinderGeometry(11.5, 11.5, 0.3, 48),
    new THREE.MeshStandardMaterial({ map: makeMarbleFloorTex(), roughness: 0.28, metalness: 0.45 })
  );
  floor.position.y = -0.15;
  floor.receiveShadow = true;
  scene.add(floor);

  // Classical sapphire fluted rotunda columns & gold cornice rings (REAR semicircle ONLY — zero camera obstruction!)
  const pillarMat = new THREE.MeshStandardMaterial({ color: 0x162440, roughness: 0.52, metalness: 0.32 });
  const goldMat = new THREE.MeshStandardMaterial({ color: 0xfbbf24, emissive: 0x78350f, emissiveIntensity: 0.28, roughness: 0.22, metalness: 0.94 });
  for (let i = 0; i < 9; i++) {
    const ang = Math.PI * 1.06 + (i / 8) * Math.PI * 0.88; // strictly behind (sin < 0)!
    const rad = 8.4;
    const col = new THREE.Mesh(new THREE.CylinderGeometry(0.42, 0.48, 13.5, 16), pillarMat);
    col.position.set(Math.cos(ang) * rad, 6.75, Math.sin(ang) * rad - 0.8);
    scene.add(col);
    const cap = new THREE.Mesh(new THREE.CylinderGeometry(0.62, 0.46, 0.35, 16), goldMat);
    cap.position.set(Math.cos(ang) * rad, 11.8, Math.sin(ang) * rad - 0.8);
    scene.add(cap);
  }
  [4.8, 8.6, 11.9].forEach((ry) => {
    const cornice = new THREE.Mesh(new THREE.TorusGeometry(8.35, 0.14, 10, 40, Math.PI * 0.94), goldMat);
    cornice.rotation.x = Math.PI / 2;
    cornice.rotation.z = Math.PI * 1.03;
    cornice.position.set(0, ry, -0.8);
    scene.add(cornice);
  });

  // Radiant golden sky oculus & soft volumetric sunbeams overhead
  const oculus = new THREE.Mesh(
    new THREE.CircleGeometry(3.8, 36),
    new THREE.MeshBasicMaterial({ color: 0xfff3c4, side: THREE.DoubleSide })
  );
  oculus.rotation.x = Math.PI / 2;
  oculus.position.set(0, 12.6, -0.5);
  scene.add(oculus);

  const sunCone = new THREE.Mesh(
    new THREE.ConeGeometry(5.6, 12.8, 32, 1, true),
    new THREE.MeshBasicMaterial({ color: 0xfde68a, transparent: true, opacity: 0.08, side: THREE.DoubleSide, depthWrite: false })
  );
  sunCone.position.set(0, 6.4, -0.5);
  scene.add(sunCone);

  // --- 5 EXPONENTIAL MILESTONE STEPS ($100K -> $1,000,000) ---
  const milestones = [
    { label: '$100K', yrs: '10.7 YRS', x: -1.78, y: 1.0,  z: 0.4,   h: 1.7, summit: false },
    { label: '$250K', yrs: '18.4 YRS', x: -0.90, y: 1.6,  z: 0.0,   h: 2.8, summit: false },
    { label: '$500K', yrs: '25.6 YRS', x: 0.0,   y: 2.2,  z: -0.35, h: 4.1, summit: false },
    { label: '$750K', yrs: '30.1 YRS', x: 0.90,  y: 2.9,  z: -0.75, h: 5.5, summit: false },
    { label: '$1M',   yrs: '33.4 YRS', x: 1.78,  y: 3.6,  z: -1.10, h: 7.1, summit: true  },
  ];

  milestones.forEach((m) => {
    const g = new THREE.Group();
    const glassMat = new THREE.MeshStandardMaterial({
      color: m.summit ? 0xfbbf24 : 0x10b981,
      emissive: m.summit ? 0xb45309 : 0x047857,
      emissiveIntensity: m.summit ? 0.65 : 0.42,
      roughness: 0.18, metalness: m.summit ? 0.85 : 0.35,
      transparent: true, opacity: 0.90,
    });
    const col = new THREE.Mesh(new THREE.BoxGeometry(0.84, m.h, 0.72), glassMat);
    col.position.y = m.h / 2;
    g.add(col);

    // Gold cap slab on every step
    const slab = new THREE.Mesh(new THREE.BoxGeometry(0.98, 0.14, 0.86), goldMat);
    slab.position.y = m.h + 0.07;
    g.add(slab);

    // Floating crisp milestone plaque
    const plaque = new THREE.Mesh(
      new THREE.PlaneGeometry(m.summit ? 1.65 : 1.24, m.summit ? 0.82 : 0.62),
      new THREE.MeshBasicMaterial({ map: makeStepLabel(m.label, m.yrs, m.summit), transparent: true })
    );
    plaque.position.set(0, m.h + (m.summit ? 0.86 : 0.64), 0.45);
    g.add(plaque);

    g.position.set(m.x, 0, m.z);
    scene.add(g);
    refs.steps.push({ group: g, col, slab, plaque, glassMat, spec: m });
  });

  // Blazing golden summit crown rings + vertical light beam above $1M!
  const summitBeam = new THREE.Mesh(
    new THREE.CylinderGeometry(0.28, 0.65, 9.0, 20, 1, true),
    new THREE.MeshBasicMaterial({ color: 0xfde68a, transparent: true, opacity: 0.0, side: THREE.DoubleSide, depthWrite: false })
  );
  summitBeam.position.set(1.78, 8.6, -1.10);
  scene.add(summitBeam);
  refs.summitBeam = summitBeam;

  for (let i = 0; i < 3; i++) {
    const sr = new THREE.Mesh(
      new THREE.TorusGeometry(0.96 - i * 0.20, 0.036, 10, 42),
      new THREE.MeshBasicMaterial({ color: i === 1 ? 0x34d399 : 0xfde68a, transparent: true, opacity: 0.85 })
    );
    sr.rotation.x = Math.PI / 2;
    sr.position.set(1.78, 7.6 + i * 0.36, -1.10);
    scene.add(sr);
    refs.summitRings.push(sr);
  }

  // Rising golden shimmer dust motes across the atrium
  for (let i = 0; i < 72; i++) {
    const mote = new THREE.Mesh(
      new THREE.OctahedronGeometry(0.042 + (i % 3) * 0.018, 0),
      new THREE.MeshBasicMaterial({ color: i % 3 === 0 ? 0x6ee7b7 : 0xfde68a })
    );
    refs.motes.push({
      mesh: mote,
      ang: (i * 2.399) % (Math.PI * 2),
      rad: 0.6 + ((i * 53) % 480) / 100,
      spd: 0.45 + (i % 5) * 0.16,
      phase: i * 0.61,
    });
    scene.add(mote);
  }

  // Dramatic studio lighting (warm amber overhead + cool sapphire fill + emerald rim)
  const key = new THREE.PointLight(0xffdf9a, 8.5, 24, 1.2);
  key.position.set(0.8, 10.5, 3.2);
  scene.add(key);
  const fill = new THREE.PointLight(0x60a5fa, 5.2, 20, 1.3);
  fill.position.set(-5.0, 5.2, 4.5);
  scene.add(fill);
  const em = new THREE.PointLight(0x34d399, 4.8, 18, 1.3);
  em.position.set(3.2, 4.0, 2.8);
  scene.add(em);

  refs.update = (t, beat, beatProg) => {
    const ease = 1 - Math.pow(1 - Math.min(1, Math.max(0, beatProg)), 3);

    // Progressive illumination & rising growth across milestones
    const activeIdx =
      beat === 'hook' ? 4
      : beat === 'first_100k' ? 0
      : beat === 'climb_500k' ? 2
      : beat === 'summit_1m' || beat === 'speed_twist' || beat === 'verdict_cta' ? 4
      : 4;

    refs.steps.forEach((st, i) => {
      const lit = i <= activeIdx;
      const targetScale = beat === 'hook' ? 0.55 + 0.45 * (i / 4) : lit ? 1.0 : 0.18;
      const curScale = i === activeIdx && beat !== 'verdict_cta' ? Math.max(0.25, targetScale * (0.4 + 0.6 * ease)) : targetScale;
      st.col.scale.y = curScale;
      st.col.position.y = (st.spec.h * curScale) / 2;
      st.slab.position.y = st.spec.h * curScale + 0.07;
      st.plaque.position.y = st.spec.h * curScale + (st.spec.summit ? 0.92 : 0.68);
      st.plaque.visible = lit || beat === 'hook';
      st.glassMat.emissiveIntensity = lit ? (i === activeIdx ? 0.85 : 0.45) : 0.08;
      st.glassMat.opacity = lit ? 0.92 : 0.35;
    });

    // Summit crown & vertical light beam blaze at $1M!
    const beamOn = beat === 'summit_1m' || beat === 'speed_twist' || beat === 'verdict_cta';
    refs.summitBeam.material.opacity = beamOn ? 0.22 + 0.10 * Math.sin(t * 4.0) : 0.0;
    refs.summitRings.forEach((sr, i) => {
      sr.visible = beamOn || beat === 'hook';
      sr.rotation.z = t * (i % 2 === 0 ? 1.4 : -1.1);
      sr.position.y = 7.8 + i * 0.38 + Math.sin(t * 2.5 + i) * 0.12;
      const pulse = 1 + (beamOn ? 0.08 * Math.sin(t * 4.5 + i) : 0);
      sr.scale.setScalar(pulse);
    });

    // Gently spiraling gold dust motes
    refs.motes.forEach((m) => {
      const y = ((t * m.spd + m.phase) % 11.5) + 0.3;
      const a = m.ang + t * 0.18;
      m.mesh.position.set(Math.cos(a) * m.rad, y, Math.sin(a) * m.rad - 0.5);
      m.mesh.rotation.y = t * 1.6 + m.phase;
    });
  };

  return refs;
}
