// First-person walker: movement, collision (circle vs oriented rects), stairs.
import * as THREE from 'three';
import { heightAt } from './stair.js';
import { roomAt } from './plan.js';

export const EYE = 5.25, RADIUS = 0.7, BODY = 5.6;

export class Player {
  constructor(camera, staticColliders, dynamicColliders) {
    this.cam = camera;
    this.pos = new THREE.Vector3(45.04, 0, 10.95);
    this.vel = new THREE.Vector2();
    this.yaw = Math.PI; this.pitch = -0.04;
    this.feet = 0; this.smooth = 0; this.bob = 0;
    this.input = { f: 0, s: 0, turn: 0, run: false };
    this.cell = 4; this.grid = new Map();
    this.dyn = dynamicColliders;
    this.static = staticColliders;
    for (const c of staticColliders) this.insert(c);
    this.lastGood = this.pos.clone();
    this.lastGoodFeet = 0;
  }
  insert(c) {
    const s = this.cell;
    for (let gx = Math.floor(c.minx / s); gx <= Math.floor(c.maxx / s); gx++)
      for (let gz = Math.floor(c.minz / s); gz <= Math.floor(c.maxz / s); gz++) {
        const k = gx * 1000 + gz;
        let a = this.grid.get(k); if (!a) { a = []; this.grid.set(k, a); }
        a.push(c);
      }
  }
  near(x, z) {
    const s = this.cell, gx = Math.floor(x / s), gz = Math.floor(z / s);
    const out = new Set();
    for (let i = -1; i <= 1; i++) for (let j = -1; j <= 1; j++) { const a = this.grid.get((gx + i) * 1000 + gz + j); if (a) for (const c of a) out.add(c); }
    return out;
  }
  overlaps(c, feet) { return c.enabled !== false && c.y1 > feet + 0.35 && c.y0 < feet + BODY; }
  pushOut(c, p) {
    const dx = p.x - c.cx, dz = p.z - c.cz;
    const lx = dx * c.ux + dz * c.uz, lz = dx * c.vx + dz * c.vz;
    const qx = Math.max(-c.hx, Math.min(c.hx, lx)), qz = Math.max(-c.hz, Math.min(c.hz, lz));
    let ex = lx - qx, ez = lz - qz;
    const d2 = ex * ex + ez * ez;
    if (d2 > RADIUS * RADIUS) return false;
    let nx, nz, pen;
    if (d2 > 1e-10) { const d = Math.sqrt(d2); nx = ex / d; nz = ez / d; pen = RADIUS - d; }
    else { // centre inside the rect: leave via the nearest side
      const px = c.hx - Math.abs(lx), pz = c.hz - Math.abs(lz);
      if (px < pz) { nx = Math.sign(lx) || 1; nz = 0; pen = px + RADIUS; } else { nx = 0; nz = Math.sign(lz) || 1; pen = pz + RADIUS; }
    }
    p.x += (nx * c.ux + nz * c.vx) * (pen + 1e-4);
    p.z += (nx * c.uz + nz * c.vz) * (pen + 1e-4);
    return true;
  }
  resolve(p, feet) {
    for (let it = 0; it < 5; it++) {
      let any = false;
      for (const c of this.near(p.x, p.z)) if (this.overlaps(c, feet) && this.pushOut(c, p)) any = true;
      for (const c of this.dyn) if (this.overlaps(c, feet) && this.pushOut(c, p)) any = true;
      if (!any) break;
    }
  }
  blockedAt(x, z, feet) {
    const p = { x, z };
    for (const c of this.near(x, z)) if (this.overlaps(c, feet)) {
      const dx = x - c.cx, dz = z - c.cz;
      const lx = dx * c.ux + dz * c.uz, lz = dx * c.vx + dz * c.vz;
      if (Math.abs(lx) < c.hx && Math.abs(lz) < c.hz) return true;
    }
    return false;
  }
  isFree(x, z, feet) {
    const test = (c) => {
      if (!this.overlaps(c, feet)) return true;
      const dx = x - c.cx, dz = z - c.cz;
      const lx = dx * c.ux + dz * c.uz, lz = dx * c.vx + dz * c.vz;
      const ex = lx - Math.max(-c.hx, Math.min(c.hx, lx)), ez = lz - Math.max(-c.hz, Math.min(c.hz, lz));
      return ex * ex + ez * ez >= RADIUS * RADIUS * 1.02;
    };
    for (const c of this.near(x, z)) if (!test(c)) return false;
    for (const c of this.dyn) if (!test(c)) return false;
    return true;
  }
  ensureFree() {
    const { x, z } = this.pos;
    if (this.isFree(x, z, this.feet)) return;
    for (let r = 0.25; r < 8; r += 0.25) {
      const n = Math.max(8, Math.round(r * 12));
      for (let i = 0; i < n; i++) {
        const a = (i / n) * Math.PI * 2, px = x + Math.cos(a) * r, pz = z + Math.sin(a) * r;
        const f = heightAt(px, pz, this.feet);
        if (Math.abs(f - this.feet) < 0.7 && roomAt(px, pz) && this.isFree(px, pz, f)) { this.pos.x = px; this.pos.z = pz; this.feet = f; this.smooth = f; return; }
      }
    }
  }
  setPose(x, z, yaw, pitch = -0.05, feet = null) {
    this.pos.set(x, 0, z);
    this.feet = feet ?? heightAt(x, z, 0.5);
    this.smooth = this.feet;
    this.yaw = yaw; this.pitch = pitch;
    this.vel.set(0, 0);
    this.lastGood.copy(this.pos); this.lastGoodFeet = this.feet;
    this.applyCamera(0);
  }
  update(dt, applyCam = true) {
    dt = Math.min(dt, 0.1);
    const inp = this.input;
    this.yaw += inp.turn * 1.9 * dt;
    let f = inp.f, s = inp.s;
    const len = Math.hypot(f, s); if (len > 1) { f /= len; s /= len; }
    const speed = inp.run ? 9 : 5;
    const sy = Math.sin(this.yaw), cy = Math.cos(this.yaw);
    const tx = (-sy * f + cy * s) * speed, tz = (-cy * f - sy * s) * speed;
    const k = 1 - Math.exp(-10 * dt);
    this.vel.x += (tx - this.vel.x) * k; this.vel.y += (tz - this.vel.y) * k;
    const dx = this.vel.x * dt, dz = this.vel.y * dt;
    const dist = Math.hypot(dx, dz);
    if (dist > 1e-5) {
      const steps = Math.max(1, Math.ceil(dist / 0.18));
      for (let i = 0; i < steps; i++) {
        this.pos.x += dx / steps; this.pos.z += dz / steps;
        this.resolve(this.pos, this.feet);
        this.feet = heightAt(this.pos.x, this.pos.z, this.feet);
      }
      this.bob += dist * 1.35;
    } else {
      this.resolve(this.pos, this.feet);
    }
    if (!Number.isFinite(this.pos.x) || !Number.isFinite(this.pos.z) || !Number.isFinite(this.feet)) {
      this.pos.copy(this.lastGood); this.feet = this.lastGoodFeet; this.vel.set(0, 0);
    } else if (!this.blockedAt(this.pos.x, this.pos.z, this.feet)) {
      this.lastGood.copy(this.pos); this.lastGoodFeet = this.feet;
    }
    this.smooth += (this.feet - this.smooth) * (1 - Math.exp(-14 * dt));
    if (applyCam) this.applyCamera(dt);
  }
  applyCamera() {
    const moving = Math.hypot(this.vel.x, this.vel.y) > 0.5;
    const bob = moving ? Math.sin(this.bob * 2.2) * 0.035 : 0;
    this.cam.position.set(this.pos.x, this.smooth + EYE + bob, this.pos.z);
    this.cam.rotation.set(this.pitch, this.yaw, 0, 'YXZ');
  }
  room() {
    if (this.feet > 6) return { id: 'upper', name: 'Upper landing (shared stair)' };
    return roomAt(this.pos.x, this.pos.z);
  }
}
