// Reusable furniture pieces. Local frame: origin = footprint centre on the floor, FRONT = +Z.
import * as THREE from 'three';
import { M } from './materials.js';
import { box, rbox, cyl, sph, put, panel, flat, at, col, blob, worldPoint, ctx, boxGeo, rboxGeo, cylGeo, sphGeo, useBatch } from './geom.js';
import { drawer, cabDoor, slidePanel } from './interact.js';
import { rng } from './textures.js';
import { dmesh } from './geom.js';

export const LAMPS = [];   // virtual lamp positions for the dynamic light pool
export function lamp(x, y, z, power = 1, color = 0xffd2a0) {
  const p = worldPoint(x, y, z);
  LAMPS.push({ pos: p, power, color, room: ctx.room });
}
const R = rng(777);
const rr = (a, b) => a + R() * (b - a);

// ------------------------------------------------------------------ soft goods
export function pillow(w, h, d, mat, x, y, z, tilt = 0.25) {
  put(rboxGeo(w, h, d, Math.min(0.18, h / 2.2), 2), mat, x, y + h / 2, z, -tilt, 0, 0);
}
export function bed({ w = 6.33, l = 6.83, baseMat = M.fabricTaupe, duvet = M.linen, throwMat = M.fabricBrown, pillowA = M.linen, pillowB = M.fabricBeige, accent = M.fabricRust, baseH = 1.1, glow = true } = {}) {
  box(M.blackMatte, w - 0.6, 0.18, l - 0.6, 0, 0, 0);
  rbox(baseMat, w, baseH - 0.18, l, 0.12, 0, 0.18, 0);
  if (glow) flat(M.halo, w + 2.2, l + 2.2, 0, 0.02, 0.2);
  rbox(M.linen, w - 0.2, 0.7, l - 0.2, 0.15, 0, baseH, 0.02);
  rbox(duvet, w + 0.05, 0.22, l * 0.66, 0.1, 0, baseH + 0.58, l * 0.17);
  rbox(throwMat, w + 0.12, 0.1, 1.5, 0.05, 0, baseH + 0.76, l / 2 - 1.15);
  const top = baseH + 0.7;
  pillow(w / 2 - 0.25, 1.35, 0.42, pillowA, -w / 4, top - 0.12, -l / 2 + 0.5, -0.32);
  pillow(w / 2 - 0.25, 1.35, 0.42, pillowA, w / 4, top - 0.12, -l / 2 + 0.5, -0.32);
  pillow(w / 2 - 0.55, 1.15, 0.38, pillowB, -w / 4 + 0.05, top - 0.12, -l / 2 + 0.95, -0.25);
  pillow(w / 2 - 0.55, 1.15, 0.38, pillowB, w / 4 - 0.05, top - 0.12, -l / 2 + 0.95, -0.25);
  pillow(1.5, 0.75, 0.35, accent, 0, top - 0.12, -l / 2 + 1.35, -0.18);
  col(w + 0.2, l + 0.1, 0, 0, 0, 0, 2.6);
  blob(w + 0.8, l + 0.8, 0, 0);
}
export function headboardChannel(w, h, d, mat, y0 = 0, channels = 9, rounded = true) {
  rbox(mat, w, h, d, rounded ? 0.3 : 0.08, 0, y0, 0);
  for (let i = 1; i < channels; i++) box(M.fabricBrown, 0.02, h - 0.4, 0.02, -w / 2 + (w * i) / channels, y0 + 0.2, d / 2 + 0.005);
}
export function nightstand({ w = 1.6, d = 1.35, h = 1.85, body = M.cream, handle = M.gold, floating = false, label = 'bedside drawer' } = {}) {
  const y0 = floating ? 0.75 : 0;
  rbox(body, w, h - y0, d, 0.06, 0, y0, 0);
  if (!floating) box(M.gold, w - 0.1, 0.04, d - 0.1, 0, 0.0, 0);
  drawer(w - 0.16, (h - y0) * 0.42, d - 0.1, 0, y0 + (h - y0) * 0.5, d / 2 - 0.02, body, handle, label);
  col(w, d, 0, 0, 0, 0, h);
  blob(w + 0.4, d + 0.4, 0, 0);
}
export function rug(w, d, mat, x = 0, z = 0, ry = 0) {
  put(new THREE.PlaneGeometry(w, d), mat, x, 0.022, z, -Math.PI / 2, 0, ry);
  box(mat, w, 0.02, d, x, 0, z, ry);
}
export function curtain(w, h, mat, x, y, z, ry = 0, folds = 6, amp = 0.12) {
  const g = new THREE.PlaneGeometry(w, h, folds * 6, 1);
  const p = g.attributes.position;
  for (let i = 0; i < p.count; i++) p.setZ(i, Math.sin((p.getX(i) / w) * folds * Math.PI * 2) * amp);
  g.computeVertexNormals();
  put(g, mat, x, y + h / 2, z, 0, ry, 0);
}
// curtains + rod for a window spanning wall-local a0..a1 at plane z (room side), height to ceiling
export function windowDressing(a0, a1, zFace, { sheer = true, drapes = true, rodY = 9.15, inward = 1, drapeMat = M.curtain } = {}) {
  const w = a1 - a0;
  box(M.blackMetal, w + 1.4, 0.06, 0.06, (a0 + a1) / 2, rodY, zFace + inward * 0.35);
  if (sheer) curtain(w + 0.6, rodY - 0.05, M.sheer, (a0 + a1) / 2, 0.05, zFace + inward * 0.28, 0, Math.round(w * 1.5), 0.06);
  if (drapes) {
    curtain(1.5, rodY - 0.05, drapeMat, a0 - 0.45, 0.05, zFace + inward * 0.42, 0, 3, 0.1);
    curtain(1.5, rodY - 0.05, drapeMat, a1 + 0.45, 0.05, zFace + inward * 0.42, 0, 3, 0.1);
  }
}

// ------------------------------------------------------------------ seating
export function sofaRun(len, d = 3.1, mat = M.fabricCream, { armL = true, armR = true, backH = 2.65, seatH = 1.45, cushion = M.fabricCream } = {}) {
  const arm = 0.55;
  rbox(mat, len, seatH - 0.35, d, 0.12, 0, 0.25, 0);
  box(M.blackMatte, len - 0.4, 0.25, d - 0.4, 0, 0, 0);
  rbox(mat, len, backH - 0.25, 0.75, 0.2, 0, 0.25, -d / 2 + 0.375);
  const inner = len - (armL ? arm : 0) - (armR ? arm : 0);
  const n = Math.max(1, Math.round(inner / 2.6));
  const cw = inner / n, x0 = -len / 2 + (armL ? arm : 0);
  for (let i = 0; i < n; i++) {
    rbox(cushion, cw - 0.06, 0.45, d - 0.85, 0.15, x0 + cw * (i + 0.5), seatH - 0.12, 0.38);
    rbox(cushion, cw - 0.1, 1.35, 0.55, 0.22, x0 + cw * (i + 0.5), seatH, -d / 2 + 0.95);
  }
  if (armL) rbox(mat, arm, 2.05 - 0.25, d, 0.18, -len / 2 + arm / 2, 0.25, 0);
  if (armR) rbox(mat, arm, 2.05 - 0.25, d, 0.18, len / 2 - arm / 2, 0.25, 0);
  col(len, d, 0, 0, 0, 0, backH);
  blob(len + 0.6, d + 0.6, 0, 0);
}
export function armchair({ seat = M.fabricCream, frame = M.darkWood, back = M.rattan } = {}) {
  const w = 2.4, d = 2.5;
  for (const sx of [-1, 1]) {
    rbox(frame, 0.22, 2.0, d - 0.2, 0.08, sx * (w / 2 - 0.11), 0.0, 0);
  }
  rbox(back, w - 0.3, 1.7, 0.25, 0.1, 0, 0.9, -d / 2 + 0.3);
  rbox(seat, w - 0.4, 0.45, d - 0.6, 0.15, 0, 1.0, 0.15);
  rbox(seat, w - 0.5, 1.2, 0.4, 0.18, 0, 1.4, -d / 2 + 0.55);
  box(frame, w - 0.3, 0.12, d - 0.4, 0, 0.88, 0);
  col(w, d, 0, 0, 0, 0, 3);
  blob(w + 0.4, d + 0.4, 0, 0);
}
export function boucleChair() {
  rbox(M.fabricCream, 2.4, 1.2, 2.3, 0.45, 0, 0.3, 0);
  rbox(M.fabricCream, 2.4, 1.5, 0.7, 0.35, 0, 1.0, -0.8);
  for (const sx of [-1, 1]) rbox(M.fabricCream, 0.5, 1.0, 2.0, 0.25, sx * 1.0, 1.0, 0.1);
  for (const [sx, sz] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) cyl(M.darkWood, 0.05, 0.05, 0.3, sx * 0.9, 0, sz * 0.8);
  col(2.4, 2.3, 0, 0, 0, 0, 2.6);
  blob(2.8, 2.7, 0, 0);
}
export function diningChair({ seat = M.fabricCream, leg = M.darkWood } = {}) {
  const w = 1.6, d = 1.65;
  for (const [sx, sz] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) put(cylGeo(0.04, 0.035, 1.5, 8), leg, sx * 0.6, 0.75, sz * 0.62, sz * 0.05, 0, -sx * 0.05);
  rbox(seat, w, 0.35, d, 0.12, 0, 1.45, 0.05);
  // curved shell back
  const g = new THREE.CylinderGeometry(0.85, 0.82, 1.35, 16, 1, true, -Math.PI * 0.42, Math.PI * 0.84);
  put(g, seat, 0, 2.45, 0.2, 0, Math.PI, 0);
  const g2 = new THREE.CylinderGeometry(0.75, 0.72, 1.3, 16, 1, true, -Math.PI * 0.42, Math.PI * 0.84);
  put(g2, seat, 0, 2.45, 0.2, 0, Math.PI, 0);
  col(w, d, 0, 0, 0, 0, 3);
  blob(1.9, 1.9, 0, 0);
}
export function stool(r = 0.85, h = 1.4, mat = M.fabricCream) {
  rbox(mat, r * 2, h, r * 2, r * 0.9, 0, 0, 0);
  col(r * 1.8, r * 1.8, 0, 0, 0, 0, h);
  blob(r * 2.4, r * 2.4, 0, 0);
}
export function bench(w, d, h, mat = M.fabricBeige) {
  rbox(mat, w, h - 0.25, d, Math.min(0.45, d / 2.1), 0, 0.25, 0);
  box(M.darkWood, w - 0.6, 0.25, d - 0.5, 0, 0, 0);
  col(w, d, 0, 0, 0, 0, h);
  blob(w + 0.4, d + 0.4, 0, 0);
}
export function beanBag() {
  sph(M.fabricNavy, 1.5, 0, 1.0, 0, 1.1, 0.68, 1.1, 20, 14);
  sph(M.fabricNavy, 1.2, 0, 1.55, -0.6, 1.05, 0.8, 0.7, 18, 12);
  col(3.0, 3.0, 0, 0, 0, 0, 2.2);
  blob(3.6, 3.6, 0, 0);
}
export function gamingChair() {
  cyl(M.blackMetal, 0.06, 0.06, 1.1, 0, 0.3, 0);
  for (let i = 0; i < 5; i++) { const a = i * Math.PI * 2 / 5; put(boxGeo(1.0, 0.08, 0.12), M.black, Math.cos(a) * 0.5, 0.2, Math.sin(a) * 0.5, 0, -a, 0); sph(M.black, 0.08, Math.cos(a) * 0.95, 0.08, Math.sin(a) * 0.95); }
  rbox(M.black, 1.8, 0.4, 1.8, 0.12, 0, 1.4, 0);
  rbox(M.black, 1.7, 3.0, 0.4, 0.2, 0, 1.75, -0.85);
  rbox(M.white, 0.45, 2.6, 0.42, 0.15, -0.55, 1.95, -0.84);
  rbox(M.white, 0.45, 2.6, 0.42, 0.15, 0.55, 1.95, -0.84);
  for (const sx of [-1, 1]) rbox(M.black, 0.25, 0.15, 1.0, 0.05, sx * 0.95, 2.2, 0);
  col(2.0, 2.0, 0, 0, 0, 0, 4.5);
  blob(2.2, 2.2, 0, 0);
}

// ------------------------------------------------------------------ tables
export function roundTable(r, h, top = M.white, base = M.gold, { pedestal = true } = {}) {
  cyl(top, r, r, 0.12, 0, h - 0.12, 0, 32);
  if (pedestal) { cyl(base, 0.12, 0.12, h - 0.12, 0, 0, 0, 16); cyl(base, r * 0.55, r * 0.6, 0.08, 0, 0, 0, 24); }
  else cyl(base, r * 0.85, r * 0.85, h - 0.12, 0, 0, 0, 28);
  col(r * 1.7, r * 1.7, 0, 0, 0, 0, h);
  blob(r * 2.4, r * 2.4, 0, 0);
}

// ------------------------------------------------------------------ plants & decor
export function plant({ s = 1, pot = M.potWhite, kind = 'bush', potH = 1.2, potR = 0.55 } = {}) {
  cyl(pot, potR * s, potR * 0.78 * s, potH * s, 0, 0, 0, 18);
  cyl(M.soil, potR * 0.92 * s, potR * 0.92 * s, 0.02, 0, potH * s - 0.06, 0, 16);
  const top = potH * s;
  const leaves = kind === 'tall' ? 34 : kind === 'trail' ? 22 : 26;
  for (let i = 0; i < leaves; i++) {
    const a = R() * Math.PI * 2;
    let rad, y, len = rr(0.35, 0.6) * s, tilt;
    if (kind === 'tall') { y = top + rr(0.8, 4.6) * s; rad = rr(0.1, 0.9) * s * (0.4 + (y - top) / (5 * s)); tilt = rr(-0.6, 0.6); }
    else if (kind === 'trail') { y = top - rr(-0.2, 1.4) * s; rad = (potR + rr(0, 0.35)) * s; tilt = rr(0.8, 1.4); len *= 0.7; }
    else { y = top + rr(0.1, 1.3) * s; rad = rr(0, 0.75) * s; tilt = rr(-0.8, 0.8); }
    const mat = R() < 0.35 ? M.leafLight : (R() < 0.5 ? M.leafDark : M.leaf);
    put(sphGeo(1, 6, 4), mat, Math.cos(a) * rad, y, Math.sin(a) * rad, tilt, a, 0, len * 0.5, 0.03 * s + 0.02, len);
  }
  if (kind === 'tall') for (let k = 0; k < 3; k++) cyl(M.trunk, 0.03 * s, 0.04 * s, 4.2 * s, rr(-0.1, 0.1), top, rr(-0.1, 0.1), 6);
  col(potR * 2 * s, potR * 2 * s, 0, 0, 0, 0, 3);
  blob(potR * 3 * s, potR * 3 * s, 0, 0);
}
export function smallPlant(x, y, z, s = 0.5, pot = M.potWhite, kind = 'bush') {
  at(x, z, 0, () => {
    cyl(pot, 0.3 * s * 2, 0.24 * s * 2, 0.5 * s * 2, 0, 0, 0, 14);
    for (let i = 0; i < 12; i++) {
      const a = R() * Math.PI * 2, rad = rr(0, 0.45) * s * 2;
      const yy = kind === 'trail' ? 1.0 * s * 2 - rr(0, 1.3) * s * 2 : 1.0 * s * 2 + rr(0, 0.7) * s * 2;
      put(sphGeo(1, 6, 4), R() < 0.5 ? M.leaf : M.leafLight, Math.cos(a) * rad, yy, Math.sin(a) * rad, rr(-1, 1), a, 0, 0.22 * s * 2, 0.02, 0.32 * s * 2);
    }
  }, y);
}
export function vase(h = 1.0, mat = M.potWhite, x = 0, y = 0, z = 0, stems = null) {
  const pts = [];
  for (let i = 0; i <= 10; i++) { const t = i / 10; pts.push(new THREE.Vector2(0.12 + Math.sin(t * Math.PI) * 0.22 * h + (t > 0.85 ? 0.04 : 0), t * h)); }
  put(new THREE.LatheGeometry(pts, 16), mat, x, y, z);
  if (stems === 'pampas') for (let i = 0; i < 9; i++) { const a = R() * 6.28, tl = rr(0.1, 0.45); put(cylGeo(0.01, 0.01, 1.6 * h, 4), M.pampas, x + Math.sin(a) * 0.15, y + h + 0.7 * h, z + Math.cos(a) * 0.15, Math.cos(a) * tl, 0, Math.sin(a) * tl); sph(M.pampas, 0.12, x + Math.sin(a) * (0.15 + tl * 1.4 * h), y + h + 1.45 * h, z + Math.cos(a) * (0.15 + tl * 1.4 * h), 0.6, 2.2, 0.6, 6, 5); }
  if (stems === 'flowers') for (let i = 0; i < 9; i++) { const a = R() * 6.28, rad = rr(0, 0.35); sph(M.flower, 0.16, x + Math.sin(a) * rad, y + h + rr(0.1, 0.45), z + Math.cos(a) * rad, 1, 0.8, 1, 8, 6); }
}
export function books(n, x, y, z, w = 0.12) {
  let xx = x;
  const mats = [M.book1, M.book2, M.book3, M.book2];
  for (let i = 0; i < n; i++) { const h = rr(0.7, 0.95); box(mats[i % 4], w, h, 0.6, xx, y, z); xx += w + 0.01; }
}
export function frameArt(w, h, mat, x, y, z, ry = 0, frame = M.gold) {
  at(x, z, ry, () => {
    box(frame, w + 0.12, h + 0.12, 0.08, 0, -h / 2 - 0.06, 0);
    panel(mat, w, h, 0, 0, 0.045);
  }, y);
}
export function tv(w, h, screen, x, y, z, ry = 0) {
  at(x, z, ry, () => {
    box(M.black, w, h, 0.12, 0, -h / 2, 0);
    panel(screen, w - 0.08, h - 0.08, 0, 0, 0.065);
  }, y);
}

// ------------------------------------------------------------------ lights / ceiling fixtures (to ceiling batch)
export function fan(x, z, { blade = M.darkWood, light = true, y = 10, drop = 1.2 } = {}) {
  at(x, z, 0, () => {
    cyl(M.blackMetal, 0.25, 0.25, 0.12, 0, -0.12, 0);
    cyl(M.blackMetal, 0.04, 0.04, drop, 0, -drop, 0);
    cyl(M.blackMetal, 0.38, 0.32, 0.38, 0, -drop - 0.3, 0);
    for (let i = 0; i < 3; i++) {
      const a = i * Math.PI * 2 / 3 + 0.3;
      const g = rboxGeo(2.4, 0.06, 0.55, 0.03, 1);
      put(g, blade, Math.cos(a) * 1.55, -drop - 0.16, -Math.sin(a) * 1.55, 0, a, -0.06);
    }
    if (light) { sph(M.globe, 0.32, 0, -drop - 0.38, 0, 1, 0.5, 1, 16, 8); lamp(0, -drop - 0.8, 0, 0.6); }
  }, y);
}
export function pendantGlobe(x, z, drop, r = 0.35, mat = M.globe, y = 10) {
  at(x, z, 0, () => {
    cyl(M.blackMetal, 0.12, 0.12, 0.05, 0, -0.05, 0);
    cyl(M.blackMetal, 0.01, 0.01, drop, 0, -drop, 0);
    sph(mat, r, 0, -drop - r * 0.9, 0, 1, 1, 1, 18, 12);
    lamp(0, -drop - r, 0, 0.35);
  }, y);
}
export function pendantStack(x, z, drop, y = 10) {
  at(x, z, 0, () => {
    cyl(M.blackMetal, 0.01, 0.01, drop, 0, -drop, 0);
    sph(M.globe, 0.32, 0, -drop - 0.3, 0, 1, 0.75, 1, 16, 10);
    sph(M.globe, 0.42, 0, -drop - 0.85, 0, 1, 0.8, 1, 16, 10);
    lamp(0, -drop - 0.7, 0, 0.35);
  }, y);
}
export function chandelierRing(x, z, y = 10, r = 1.6) {
  at(x, z, 0, () => {
    cyl(M.gold, 0.25, 0.25, 0.06, 0, -0.06, 0);
    for (let i = 0; i < 3; i++) { const a = i * Math.PI * 2 / 3; put(cylGeo(0.01, 0.01, 1.6, 4), M.gold, Math.cos(a) * r * 0.5, -0.8, Math.sin(a) * r * 0.5, Math.sin(a) * 0.5, 0, -Math.cos(a) * 0.5); }
    for (const [rad, yy, n, len] of [[r, -1.75, 34, 0.9], [r * 0.78, -2.3, 26, 0.8], [r * 0.55, -2.75, 18, 0.7]]) {
      put(new THREE.TorusGeometry(rad, 0.035, 6, 48), M.gold, 0, yy, 0, Math.PI / 2, 0, 0);
      for (let i = 0; i < n; i++) {
        const a = i * Math.PI * 2 / n;
        put(cylGeo(0.035, 0.035, len, 6), M.crystal, Math.cos(a) * rad, yy - len / 2 + 0.2, Math.sin(a) * rad);
      }
    }
    lamp(0, -2.4, 0, 1.4);
  }, y);
}
export function linearPendant(x, z, len, n, drop, y = 10) {
  at(x, z, 0, () => {
    box(M.blackMetal, 0.15, 0.08, len, 0, -0.08, 0);
    for (let i = 0; i < n; i++) {
      const zz = -len / 2 + len * (i + 0.5) / n;
      cyl(M.blackMetal, 0.01, 0.01, drop, 0, -drop, zz);
      cyl(M.blackMetal, 0.06, 0.06, 0.15, 0, -drop - 0.12, zz);
      sph(M.amberGlass, 0.36, 0, -drop - 0.45, zz, 1, 1, 1, 18, 12);
      sph(M.bulb, 0.08, 0, -drop - 0.42, zz, 1, 1.4, 1, 8, 6);
      lamp(0, -drop - 0.5, zz, 0.45, 0xffb070);
    }
  }, y);
}
export function ledLine(x0, z0, x1, z1, y = 9.99, w = 0.12) {
  const len = Math.hypot(x1 - x0, z1 - z0), ang = Math.atan2(x1 - x0, z1 - z0);
  put(boxGeo(w, 0.04, len), M.ledStrip, (x0 + x1) / 2, y - 0.02, (z0 + z1) / 2, 0, ang, 0);
  put(boxGeo(w + 0.08, 0.03, len + 0.08), M.blackMatte, (x0 + x1) / 2, y - 0.005, (z0 + z1) / 2, 0, ang, 0);
}
export function tableLamp(x, y, z, s = 1) {
  at(x, z, 0, () => {
    cyl(M.gold, 0.18 * s, 0.22 * s, 0.06, 0, 0, 0);
    cyl(M.gold, 0.03, 0.03, 1.0 * s, 0, 0.06, 0);
    cyl(M.lampShade, 0.3 * s, 0.42 * s, 0.6 * s, 0, 0.9 * s, 0, 20);
    lamp(0, 1.1 * s, 0, 0.25);
  }, y);
}

// ------------------------------------------------------------------ bathroom
export function wcWallHung() {
  // concealed cistern panel is part of the wall; bowl projects to +z
  rbox(M.ceramic, 1.2, 1.05, 1.85, 0.4, 0, 0.6, 0.92 - 0.0);
  rbox(M.ceramic, 1.25, 0.12, 1.85, 0.4, 0, 1.62, 0.92);
  box(M.blackMatte, 0.75, 0.42, 0.05, 0, 3.15, 0.02);
  sph(M.white, 0.1, -0.15, 3.36, 0.06, 1, 1, 0.3, 10, 6); sph(M.white, 0.1, 0.15, 3.36, 0.06, 1, 1, 0.3, 10, 6);
  col(1.25, 1.9, 0, 0.95, 0, 0, 1.8);
  blob(1.5, 2.2, 0, 0.95);
}
export function healthFaucet(x, y, z) {
  box(M.blackMatte, 0.12, 0.12, 0.08, x, y, z);
  put(cylGeo(0.012, 0.012, 1.4, 5), M.blackMatte, x + 0.05, y - 0.55, z + 0.06, 0, 0, 0.12);
  box(M.blackMatte, 0.08, 0.3, 0.08, x - 0.03, y + 0.12, z + 0.08);
}
export function vanity({ w = 2.6, d = 1.6, basin = 'vessel', front = M.fluteTaupe } = {}) {
  box(front, w, 1.2, d - 0.05, 0, 1.4, d / 2);
  box(M.counter, w + 0.05, 0.1, d, 0, 2.6, d / 2);
  flat(M.halo, w + 1.0, d + 1.0, 0, 0.02, d / 2);
  if (basin === 'vessel') {
    const pts = []; for (let i = 0; i <= 8; i++) { const t = i / 8; pts.push(new THREE.Vector2(0.55 + Math.sin(t * Math.PI / 2) * 0.35 - (i === 8 ? 0.02 : 0), t * 0.45)); }
    put(new THREE.LatheGeometry(pts, 24), M.ceramic, 0, 2.7, d / 2 + 0.05, 0, 0, 0, 1, 1, 0.75);
    cyl(M.white, 0.6, 0.6, 0.02, 0, 2.72, d / 2 + 0.05, 24);
  }
  box(M.blackMatte, 0.08, 0.08, 0.6, 0, 3.6, 0.3);
  box(M.blackMatte, 0.1, 0.3, 0.08, 0, 3.5, 0.6);
  col(w, d, 0, d / 2, 0, 1.4, 2.7);
}
export function backlitMirror(w, h, x, y, z) {
  at(x, z, 0, () => {
    rbox(M.mirrorGlow, w + 0.14, h + 0.14, 0.05, 0.35, 0, -h / 2 - 0.07, -0.02);
    rbox(M.mirror, w, h, 0.06, 0.3, 0, -h / 2, 0.01);
  }, y);
}
export function rainShower(x, y, z, armLen = 1.0) {
  box(M.blackMatte, 0.06, 0.06, armLen, x, y, z + armLen / 2);
  box(M.blackMatte, 1.0, 0.06, 1.0, x, y - 0.06, z + armLen);
}
export function handShower(x, y, z) {
  box(M.blackMatte, 0.45, 0.6, 0.06, x, y + 0.6, z + 0.03);
  rbox(M.blackMatte, 0.2, 0.2, 0.08, 0.04, x, y + 0.7, z + 0.08);
  box(M.blackMatte, 0.06, 1.3, 0.06, x - 0.7, y - 0.4, z + 0.06);
  box(M.blackMatte, 0.12, 0.35, 0.1, x - 0.7, y + 0.85, z + 0.1);
  for (let i = 0; i < 10; i++) { const t = i / 10; box(M.blackMatte, 0.03, 0.03, 0.03, x - 0.7 + Math.sin(t * Math.PI) * 0.35, y + 0.6 - t * 1.6, z + 0.12); }
}
export function towel(x, y, z, w = 1.0, h = 2.0, mat = M.fabricBeige) {
  box(M.blackMatte, 0.08, 0.15, 0.2, x, y + 0.05, z + 0.1);
  rbox(mat, w, h, 0.12, 0.05, x, y - h + 0.1, z + 0.15);
}
export function niche(w, h, x, y, z, ry = 0, decor = true) {
  at(x, z, ry, () => {
    box(M.marbleWarm, w + 0.25, 0.1, 0.45, 0, -0.05, 0.2);
    box(M.marbleWarm, w + 0.25, 0.1, 0.45, 0, h, 0.2);
    box(M.marbleWarm, 0.12, h + 0.1, 0.45, -w / 2 - 0.06, -0.05, 0.2);
    box(M.marbleWarm, 0.12, h + 0.1, 0.45, w / 2 + 0.06, -0.05, 0.2);
    box(M.shelfLED, w, 0.03, 0.05, 0, h - 0.04, 0.38);
    box(M.marbleWarm, w, h, 0.02, 0, 0, 0.0);
    if (decor) {
      for (let i = 0; i < 3; i++) rbox(M.fabricCream, 0.9, 0.16, 0.36, 0.05, -w / 2 + 0.6, 0.05 + i * 0.17, 0.2);
      cyl(M.black, 0.08, 0.08, 0.55, w / 2 - 0.6, 0.05, 0.2); cyl(M.black, 0.08, 0.08, 0.5, w / 2 - 0.35, 0.05, 0.2);
      cyl(M.brass, 0.03, 0.03, 0.08, w / 2 - 0.6, 0.6, 0.2);
    }
  }, y);
}

// ------------------------------------------------------------------ storage
export function hangingClothes(len, x, y, z, depth = 0.4) {
  box(M.steel, len, 0.04, 0.04, x, y, z);
  const n = Math.floor(len / 0.17);
  const mats = [M.clothes1, M.clothes2, M.clothes1, M.clothes3, M.clothes4, M.clothes1];
  for (let i = 0; i < n; i++) {
    const h = rr(2.1, 3.0);
    rbox(mats[i % mats.length], 0.1, h, depth * 2, 0.04, x - len / 2 + 0.1 + i * (len - 0.2) / Math.max(1, n - 1), y - h - 0.1, z);
  }
}
export function glassWardrobe(w, h, d, { label = 'wardrobe', shelvesOnly = false, nDoors = 2 } = {}) {
  // carcass (walnut) open at front (+z)
  box(M.walnut, w, 0.12, d, 0, 0, 0);
  box(M.walnut, w, 0.1, d, 0, h - 0.1, 0);
  box(M.walnut, 0.08, h, d, -w / 2 + 0.04, 0, 0);
  box(M.walnut, 0.08, h, d, w / 2 - 0.04, 0, 0);
  box(M.walnut, w, h, 0.05, 0, 0, -d / 2 + 0.025);
  box(M.shelfLED, 0.05, h - 0.4, 0.05, -w / 2 + 0.12, 0.2, d / 2 - 0.15);
  box(M.shelfLED, 0.05, h - 0.4, 0.05, w / 2 - 0.12, 0.2, d / 2 - 0.15);
  if (!shelvesOnly) {
    hangingClothes(w - 0.3, 0, h - 0.6, 0, d * 0.35);
    // drawers
    for (let i = 0; i < 3; i++) drawer(w - 0.25, 0.42, d - 0.2, 0, 0.18 + i * 0.46, d / 2 - 0.2, M.walnut, M.gold, 'drawer', 0.8);
  } else {
    for (let i = 1; i < 5; i++) box(M.walnut, w - 0.16, 0.06, d - 0.1, 0, i * h / 5, 0);
  }
  const dw = w / nDoors;
  for (let i = 0; i < nDoors; i++) {
    const hingeRight = i >= nDoors / 2;
    cabDoor(dw - 0.02, h - 0.1, -w / 2 + dw * (i + 0.5), 0.05, d / 2 + 0.04, hingeRight, null, label, { glass: true, frame: M.blackMetal, handleMat: M.gold, handleY: 0.5 });
  }
  col(w, d, 0, 0, 0, 0, h);
  blob(w + 0.4, d + 0.4, 0, 0);
}

// ------------------------------------------------------------------ shaped panels (rounded / arched)
export function roundedRectShape(w, h, r) {
  r = Math.min(r, w / 2 - 0.001, h / 2 - 0.001);
  const s = new THREE.Shape(), x = -w / 2, y = -h / 2;
  s.moveTo(x + r, y); s.lineTo(x + w - r, y); s.absarc(x + w - r, y + r, r, -Math.PI / 2, 0, false);
  s.lineTo(x + w, y + h - r); s.absarc(x + w - r, y + h - r, r, 0, Math.PI / 2, false);
  s.lineTo(x + r, y + h); s.absarc(x + r, y + h - r, r, Math.PI / 2, Math.PI, false);
  s.lineTo(x, y + r); s.absarc(x + r, y + r, r, Math.PI, Math.PI * 1.5, false);
  return s;
}
export function archShape(w, h) {
  const s = new THREE.Shape(), r = w / 2;
  s.moveTo(-r, -h / 2); s.lineTo(r, -h / 2); s.lineTo(r, h / 2 - r);
  s.absarc(0, h / 2 - r, r, 0, Math.PI, false);
  s.lineTo(-r, -h / 2);
  return s;
}
// horizontal slab (table top) with its bottom at y
export function slab(shape, thick, mat, x, y, z, ry = 0) {
  const g = new THREE.ExtrudeGeometry(shape, { depth: thick, bevelEnabled: false, curveSegments: 10 });
  put(g, mat, x, y, z, -Math.PI / 2, ry, 0);
}
// vertical panel in local XY plane, centred at (x,y), protruding toward +z from z
export function vpanel(shape, thick, mat, x, y, z, ry = 0) {
  const g = new THREE.ExtrudeGeometry(shape, { depth: thick, bevelEnabled: false, curveSegments: 12 });
  put(g, mat, x, y, z, 0, ry, 0);
}
