import * as THREE from '../node_modules/three/build/three.module.js';

// Polished, warm, expressive 3D host rigs with rounded lip corners,
// blinking eyes, eyebrows, distinct tailored outfits, and clean table clearance.
const HOST_SPECS = [
  {
    id: 'maya', x: -1.92, z: -0.05, yaw: 0.22,
    skin: 0xd9a07b, hair: 0x1b1614, hairStyle: 'bob',
    jacket: 0xf1f5f9, shirt: 0x059669, accent: 0x34d399,
    glasses: false, mustache: false, earrings: true,
  },
  {
    id: 'aarav', x: -0.66, z: -0.18, yaw: 0.08,
    skin: 0xbe8256, hair: 0x171412, hairStyle: 'parted',
    jacket: 0x1e3a5f, shirt: 0x0f172a, accent: 0x60a5fa,
    glasses: true, mustache: false, earrings: false,
  },
  {
    id: 'elena', x: 0.66, z: -0.18, yaw: -0.08,
    skin: 0xe6b89c, hair: 0x5d3221, hairStyle: 'long',
    jacket: 0xc2410c, shirt: 0xfef3c7, accent: 0xfb923c,
    glasses: false, mustache: false, earrings: true,
  },
  {
    id: 'vikram', x: 1.92, z: -0.05, yaw: -0.22,
    skin: 0xc98f65, hair: 0x2c2b2f, hairStyle: 'silver_sides',
    jacket: 0xb68d5e, shirt: 0xf8fafc, accent: 0xfbbf24,
    glasses: false, mustache: true, earrings: false,
  },
];

function createMouthTexture() {
  const c = document.createElement('canvas');
  c.width = 256; c.height = 128;
  return { c, ctx: c.getContext('2d'), tex: new THREE.CanvasTexture(c) };
}

function drawRoundedMouth(m, openness, smile = 0.2) {
  const { ctx, tex } = m;
  ctx.clearRect(0, 0, 256, 128);
  const w = 132 + smile * 24 - openness * 14;
  const h = 14 + openness * 66;
  const cx = 128;
  const cy = 66 - smile * 6;

  // Soft outer lip ring (warm coral-brown)
  ctx.fillStyle = '#994c4c';
  ctx.beginPath();
  ctx.roundRect(cx - w / 2 - 8, cy - h / 2 - 6, w + 16, h + 12, (h + 12) / 2);
  ctx.fill();

  if (openness > 0.08) {
    // Inner dark mouth cavity with smooth rounded corners
    ctx.fillStyle = '#2d0c12';
    ctx.beginPath();
    ctx.roundRect(cx - w / 2, cy - h / 2, w, h, Math.min(w, h) / 2);
    ctx.fill();

    // Subtle upper teeth highlight
    ctx.fillStyle = '#f8fafc';
    ctx.beginPath();
    ctx.roundRect(cx - w * 0.34, cy - h / 2 + 2, w * 0.68, Math.min(13, h * 0.28), 6);
    ctx.fill();

    // Warm tongue hint
    if (openness > 0.32) {
      ctx.fillStyle = '#be5c65';
      ctx.beginPath();
      ctx.ellipse(cx, cy + h * 0.28, w * 0.28, h * 0.22, 0, 0, Math.PI * 2);
      ctx.fill();
    }
  } else {
    // Warm resting smile line
    ctx.strokeStyle = '#6d2d30';
    ctx.lineWidth = 6;
    ctx.lineCap = 'round';
    ctx.beginPath();
    ctx.moveTo(cx - w * 0.42, cy - 1);
    ctx.quadraticCurveTo(cx, cy + 12 + smile * 14, cx + w * 0.42, cy - 1);
    ctx.stroke();
  }
  tex.needsUpdate = true;
}

export function buildCharacters(scene) {
  const hosts = [];

  HOST_SPECS.forEach((spec, idx) => {
    const root = new THREE.Group();
    root.position.set(spec.x, 0, spec.z);
    root.rotation.y = spec.yaw;

    // Office executive chair
    const chairMat = new THREE.MeshStandardMaterial({ color: 0x1a1c21, roughness: 0.75, metalness: 0.2 });
    const seat = new THREE.Mesh(new THREE.BoxGeometry(0.64, 0.08, 0.56), chairMat);
    seat.position.set(0, 0.46, 0.02);
    root.add(seat);
    const back = new THREE.Mesh(new THREE.BoxGeometry(0.62, 0.88, 0.09), chairMat);
    back.position.set(0, 0.92, -0.25);
    root.add(back);
    const post = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.04, 0.46, 12), chairMat);
    post.position.set(0, 0.23, -0.02);
    root.add(post);

    // Legs (seated cleanly below desk)
    const pantsMat = new THREE.MeshStandardMaterial({ color: 0x1e2028, roughness: 0.82 });
    for (const sx of [-0.14, 0.14]) {
      const thigh = new THREE.Mesh(new THREE.CylinderGeometry(0.085, 0.075, 0.48, 12), pantsMat);
      thigh.rotation.x = Math.PI / 2;
      thigh.position.set(sx, 0.53, 0.20);
      root.add(thigh);
      const shin = new THREE.Mesh(new THREE.CylinderGeometry(0.072, 0.06, 0.44, 12), pantsMat);
      shin.position.set(sx, 0.28, 0.42);
      root.add(shin);
    }

    // Upper torso group (breathing, sway, nod)
    const torsoGroup = new THREE.Group();
    torsoGroup.position.set(0, 0.56, 0);
    root.add(torsoGroup);

    const jacketMat = new THREE.MeshStandardMaterial({ color: spec.jacket, roughness: 0.62, metalness: 0.06 });
    const shirtMat = new THREE.MeshStandardMaterial({ color: spec.shirt, roughness: 0.68 });
    const skinMat = new THREE.MeshStandardMaterial({ color: spec.skin, roughness: 0.58 });
    const hairMat = new THREE.MeshStandardMaterial({ color: spec.hair, roughness: 0.72 });

    const torso = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.24, 0.64, 24), jacketMat);
    torso.scale.set(1.08, 1, 0.65);
    torso.position.y = 0.33;
    torso.castShadow = true;
    torsoGroup.add(torso);

    // Inner shirt V-neck panel + crisp collar
    const shirtPanel = new THREE.Mesh(new THREE.BoxGeometry(0.15, 0.44, 0.12), shirtMat);
    shirtPanel.position.set(0, 0.40, 0.13);
    torsoGroup.add(shirtPanel);
    const collar = new THREE.Mesh(new THREE.TorusGeometry(0.105, 0.025, 10, 24), jacketMat);
    collar.rotation.x = Math.PI / 2;
    collar.position.set(0, 0.64, 0.01);
    torsoGroup.add(collar);

    // Shoulders
    for (const sx of [-1, 1]) {
      const sh = new THREE.Mesh(new THREE.SphereGeometry(0.105, 16, 14), jacketMat);
      sh.scale.set(1.05, 0.85, 0.92);
      sh.position.set(sx * 0.255, 0.54, 0.01);
      torsoGroup.add(sh);
    }

    // Subtle pocket accent / lapel pin
    const pin = new THREE.Mesh(
      new THREE.SphereGeometry(0.02, 10, 10),
      new THREE.MeshStandardMaterial({ color: spec.accent, emissive: spec.accent, emissiveIntensity: 0.35 })
    );
    pin.position.set(0.14, 0.47, 0.175);
    torsoGroup.add(pin);

    // Arms elevated smoothly OVER the table (y=0.805 world clearance -> NEVER clips desk!)
    const arms = [];
    for (const sx of [-1, 1]) {
      const armPivot = new THREE.Group();
      armPivot.position.set(sx * 0.265, 0.52, 0.04);
      const upperArm = new THREE.Mesh(new THREE.CylinderGeometry(0.066, 0.058, 0.36, 14), jacketMat);
      upperArm.position.set(0, -0.14, 0.09);
      upperArm.rotation.x = -0.58;
      upperArm.rotation.z = sx * -0.18;
      armPivot.add(upperArm);

      const foreArm = new THREE.Mesh(new THREE.CylinderGeometry(0.054, 0.046, 0.34, 14), jacketMat);
      foreArm.position.set(sx * -0.04, -0.22, 0.30);
      foreArm.rotation.x = Math.PI * 0.42;
      armPivot.add(foreArm);

      const hand = new THREE.Mesh(new THREE.SphereGeometry(0.048, 12, 12), skinMat);
      hand.position.set(sx * -0.05, -0.21, 0.47);
      armPivot.add(hand);

      torsoGroup.add(armPivot);
      arms.push(armPivot);
    }

    // Neck & Head group
    const neck = new THREE.Mesh(new THREE.CylinderGeometry(0.078, 0.088, 0.17, 16), skinMat);
    neck.position.set(0, 0.71, 0.02);
    torsoGroup.add(neck);

    const headGroup = new THREE.Group();
    headGroup.position.set(0, 0.94, 0.04);
    torsoGroup.add(headGroup);

    // Smooth sculpted oval head
    const head = new THREE.Mesh(new THREE.SphereGeometry(0.215, 28, 24), skinMat);
    head.scale.set(0.92, 1.07, 0.94);
    head.castShadow = true;
    headGroup.add(head);

    // Ears
    for (const sx of [-1, 1]) {
      const ear = new THREE.Mesh(new THREE.SphereGeometry(0.045, 12, 10), skinMat);
      ear.scale.set(0.55, 1.0, 0.8);
      ear.position.set(sx * 0.195, -0.01, -0.01);
      headGroup.add(ear);
      if (spec.earrings) {
        const er = new THREE.Mesh(
          new THREE.SphereGeometry(0.018, 10, 10),
          new THREE.MeshStandardMaterial({ color: 0xfde68a, metalness: 0.9, roughness: 0.2 })
        );
        er.position.set(sx * 0.20, -0.06, 0.01);
        headGroup.add(er);
      }
    }

    // Hair silhouettes per host (raised cleanly above eyebrows & forehead!)
    const hairCap = new THREE.Mesh(new THREE.SphereGeometry(0.222, 28, 20, 0, Math.PI * 2, 0, Math.PI * 0.42), hairMat);
    hairCap.scale.set(0.95, 1.02, 0.97);
    hairCap.position.set(0, 0.068, -0.025);
    hairCap.rotation.x = -0.18;
    headGroup.add(hairCap);

    // Soft back hairline for realism from every angle
    const hairBack = new THREE.Mesh(new THREE.SphereGeometry(0.216, 24, 18, Math.PI * 0.85, Math.PI * 1.3, 0, Math.PI * 0.68), hairMat);
    hairBack.scale.set(0.93, 1.02, 0.96);
    hairBack.position.set(0, 0.03, -0.045);
    headGroup.add(hairBack);

    if (spec.hairStyle === 'bob') {
      for (const sx of [-1, 1]) {
        const side = new THREE.Mesh(new THREE.CapsuleGeometry(0.075, 0.20, 8, 14), hairMat);
        side.position.set(sx * 0.175, -0.05, -0.06);
        headGroup.add(side);
      }
    } else if (spec.hairStyle === 'long') {
      const backHair = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.26, 0.44, 18), hairMat);
      backHair.position.set(0, -0.14, -0.11);
      headGroup.add(backHair);
    } else if (spec.hairStyle === 'silver_sides') {
      const silverMat = new THREE.MeshStandardMaterial({ color: 0xcbd5e1, roughness: 0.6 });
      for (const sx of [-1, 1]) {
        const temple = new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.12, 0.14), silverMat);
        temple.position.set(sx * 0.195, 0.03, -0.01);
        headGroup.add(temple);
      }
    }

    // Subtle nose
    const nose = new THREE.Mesh(new THREE.SphereGeometry(0.032, 12, 10), skinMat);
    nose.scale.set(0.85, 1.1, 1.3);
    nose.position.set(0, -0.012, 0.195);
    headGroup.add(nose);

    // Expressive eyes (sclera + dark iris + catchlight + eyelid blink)
    const eyeWhiteMat = new THREE.MeshBasicMaterial({ color: 0xf8fafc });
    const pupilMat = new THREE.MeshBasicMaterial({ color: 0x161214 });
    const glintMat = new THREE.MeshBasicMaterial({ color: 0xffffff });
    const lids = [];
    const pupils = [];
    for (const sx of [-1, 1]) {
      const ex = sx * 0.072;
      const white = new THREE.Mesh(new THREE.SphereGeometry(0.033, 14, 12), eyeWhiteMat);
      white.scale.set(1.05, 0.92, 0.55);
      white.position.set(ex, 0.042, 0.172);
      headGroup.add(white);

      const pupil = new THREE.Mesh(new THREE.SphereGeometry(0.019, 12, 10), pupilMat);
      pupil.position.set(ex, 0.042, 0.19);
      headGroup.add(pupil);
      pupils.push(pupil);

      const glint = new THREE.Mesh(new THREE.SphereGeometry(0.006, 8, 8), glintMat);
      glint.position.set(ex + 0.007, 0.05, 0.205);
      headGroup.add(glint);

      const lid = new THREE.Mesh(new THREE.BoxGeometry(0.074, 0.068, 0.03), skinMat);
      lid.position.set(ex, 0.044, 0.188);
      lid.scale.y = 0.01;
      headGroup.add(lid);
      lids.push(lid);
    }

    // Expressive eyebrows
    const browMat = new THREE.MeshStandardMaterial({ color: spec.hair, roughness: 0.8 });
    const brows = [];
    for (const sx of [-1, 1]) {
      const brow = new THREE.Mesh(new THREE.BoxGeometry(0.072, 0.016, 0.022), browMat);
      brow.position.set(sx * 0.074, 0.095, 0.184);
      brow.rotation.z = sx * -0.05;
      headGroup.add(brow);
      brows.push(brow);
    }

    // Aarav's crisp round eyeglasses
    if (spec.glasses) {
      const frameMat = new THREE.MeshStandardMaterial({ color: 0x0f172a, roughness: 0.3, metalness: 0.8 });
      for (const sx of [-1, 1]) {
        const rim = new THREE.Mesh(new THREE.TorusGeometry(0.052, 0.007, 8, 24), frameMat);
        rim.position.set(sx * 0.072, 0.042, 0.20);
        headGroup.add(rim);
      }
      const bridge = new THREE.Mesh(new THREE.BoxGeometry(0.042, 0.007, 0.008), frameMat);
      bridge.position.set(0, 0.048, 0.202);
      headGroup.add(bridge);
    }

    // Vikram's mustache
    if (spec.mustache) {
      const stache = new THREE.Mesh(new THREE.BoxGeometry(0.11, 0.022, 0.026), browMat);
      stache.position.set(0, -0.052, 0.194);
      headGroup.add(stache);
    }

    // Smooth canvas-textured rounded mouth (lip-synced at 24fps!)
    const mouthCanvas = createMouthTexture();
    drawRoundedMouth(mouthCanvas, 0.0, 0.25);
    const mouthMesh = new THREE.Mesh(
      new THREE.PlaneGeometry(0.145, 0.072),
      new THREE.MeshBasicMaterial({ map: mouthCanvas.tex, transparent: true })
    );
    mouthMesh.position.set(0, -0.092, 0.196);
    headGroup.add(mouthMesh);

    scene.add(root);
    hosts.push({
      id: spec.id,
      spec,
      root,
      torsoGroup,
      headGroup,
      arms,
      lids,
      pupils,
      brows,
      mouthCanvas,
    });
  });

  function update(t, activeSpeakerId, emotion, rmsByHost, ctaActive) {
    hosts.forEach((h, i) => {
      const isSpeaking = h.id === activeSpeakerId;
      const rms = rmsByHost[h.id] || 0;

      // Subtle breathing + attentive sway
      const breath = Math.sin(t * 1.9 + i * 1.3) * 0.012;
      h.torsoGroup.position.y = 0.56 + breath;

      // Turn slightly toward active speaker (or straight into lens on Aarav's CTA!)
      let targetYaw = h.spec.yaw;
      if (ctaActive && h.id === 'aarav') {
        targetYaw = 0.0;
      } else if (!isSpeaking) {
        const spkIdx = hosts.findIndex((o) => o.id === activeSpeakerId);
        if (spkIdx >= 0) {
          targetYaw = h.spec.yaw * 0.5 + (spkIdx - i) * 0.09;
        }
      }
      h.root.rotation.y += (targetYaw - h.root.rotation.y) * 0.14;

      // Head nod & tilt matching emotion
      const nod = isSpeaking ? Math.sin(t * 7.2 + i) * (0.025 + rms * 0.055) : Math.sin(t * 1.4 + i * 2) * 0.014;
      const tilt = isSpeaking && emotion === 'curious' ? 0.08 : isSpeaking && emotion === 'warm' ? 0.04 * Math.sin(t * 2.5) : 0.015 * Math.sin(t * 1.1 + i);
      h.headGroup.rotation.x = nod;
      h.headGroup.rotation.z = tilt;

      // Natural blinking every ~3.4s
      const blinkCycle = (t + i * 1.15) % 3.6;
      const blink = blinkCycle > 3.42 ? Math.sin(((blinkCycle - 3.42) / 0.18) * Math.PI) : 0;
      h.lids.forEach((lid) => {
        lid.scale.y = Math.max(0.01, blink * 1.12);
      });

      // Expressive eyebrows
      const browLift =
        isSpeaking && (emotion === 'amazed' || emotion === 'energetic') ? 0.024
        : isSpeaking && emotion === 'curious' ? 0.016
        : isSpeaking && emotion === 'confident' ? 0.008
        : 0.0;
      h.brows.forEach((brow, bi) => {
        const sx = bi === 0 ? -1 : 1;
        brow.position.y = 0.095 + browLift + (isSpeaking ? rms * 0.009 : 0);
        brow.rotation.z = sx * (emotion === 'curious' ? -0.14 : emotion === 'warm' ? 0.06 : -0.04);
      });

      // Lip sync with smooth rounded corners
      const smile = emotion === 'warm' || emotion === 'warm_proud' || emotion === 'energetic' ? 0.45 : isSpeaking ? 0.18 : 0.25;
      drawRoundedMouth(h.mouthCanvas, isSpeaking ? Math.min(1, rms * 1.15) : 0.0, smile);

      // Clean conversational arm gestures (kept well above table top!)
      h.arms.forEach((arm, ai) => {
        const gAmp = isSpeaking ? 0.14 + rms * 0.22 : 0.02;
        const side = ai === 0 ? -1 : 1;
        arm.rotation.x = -0.04 - Math.abs(Math.sin(t * 3.1 + ai * 1.5 + i)) * gAmp;
        arm.rotation.z = side * (Math.sin(t * 2.2 + ai + i) * gAmp * 0.4);
      });
    });
  }

  return { hosts, update };
}
