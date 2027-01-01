// Sub-stepped Newtonian physics engine for The Wealth Desk (Ep. 03)
export const GRAVITY = -9.81;

export class Spring1D {
  constructor(stiffness = 140, damping = 16, initial = 0) {
    this.k = stiffness;
    this.c = damping;
    this.x = initial;
    this.v = 0;
  }
  step(target, dt) {
    const sub = 4;
    const h = dt / sub;
    for (let i = 0; i < sub; i++) {
      const a = -this.k * (this.x - target) - this.c * this.v;
      this.v += a * h;
      this.x += this.v * h;
    }
    return this.x;
  }
}

export class GoldCoinPhysics {
  constructor(tableY = 0.785, trayX = 1.48, trayZ = 0.88) {
    this.tableY = tableY;
    this.trayX = trayX;
    this.trayZ = trayZ;
    this.radius = 0.055;
    this.thickness = 0.014;
    this.reset();
  }
  reset() {
    this.active = false;
    this.x = this.trayX - 0.16;
    this.y = this.tableY + 0.62;
    this.z = this.trayZ - 0.14;
    this.vx = 0.31;
    this.vy = 0.18;
    this.vz = 0.25;
    this.rx = 0.35;
    this.rz = 0.12;
    this.wx = 11.5;
    this.wz = 6.2;
    this.bounces = 0;
    this.rest = false;
  }
  simulateAt(t, dropStart) {
    this.reset();
    if (dropStart == null || t < dropStart) {
      return { visible: false, x: this.x, y: this.y, z: this.z, rx: 0, rz: 0, rested: false };
    }
    const elapsed = Math.min(t - dropStart, 4.0);
    const dt = 1 / 240;
    const steps = Math.floor(elapsed / dt);
    const floorY = this.tableY + this.thickness * 0.5 + 0.012; // inside brass tray
    this.active = true;

    for (let i = 0; i < steps; i++) {
      if (this.rest) break;
      this.vy += GRAVITY * dt;
      this.x += this.vx * dt;
      this.y += this.vy * dt;
      this.z += this.vz * dt;
      this.rx += this.wx * dt;
      this.rz += this.wz * dt;

      if (this.y <= floorY) {
        this.y = floorY;
        if (Math.abs(this.vy) > 0.22) {
          this.vy = -this.vy * 0.44; // metallic restitution
          this.vx *= 0.68;
          this.vz *= 0.68;
          this.wx *= 0.56;
          this.wz *= 0.52;
          this.bounces++;
        } else {
          this.vy = 0;
          this.vx *= 0.85;
          this.vz *= 0.85;
          this.wx *= 0.72;
          this.wz *= 0.72;
          this.rx *= 0.82;
          this.rz *= 0.82;
          if (Math.hypot(this.vx, this.vz) < 0.01 && Math.abs(this.rx) < 0.02 && Math.abs(this.rz) < 0.02) {
            this.rx = 0;
            this.rz = 0;
            this.rest = true;
          }
        }
      }
    }
    return {
      visible: true,
      x: this.x,
      y: this.y,
      z: this.z,
      rx: this.rx,
      rz: this.rz,
      rested: this.rest,
      bounces: this.bounces,
    };
  }
}

export function pendulumAngle(t, length = 1.6, amp = 0.022, phase = 0) {
  const omega = Math.sqrt(Math.abs(GRAVITY) / length);
  return amp * Math.sin(omega * t * 0.48 + phase);
}
