// Dog-leg stair in the main entry hall + walkable floor heights.
import * as THREE from 'three';
import { STAIR, RISER, H, SLAB } from './plan.js';
import { M } from './materials.js';
import { box, aabbCol, cyl, put, boxGeo } from './geom.js';

export const FLOORS = [];   // {x0,x1,z0,z1,h}
const S = STAIR;
const N = 7;
const TREAD = (S.zBot - S.zLand) / N;

export function buildStair() {
  // right flight (climbs toward -Z from the hall)
  for (let k = 1; k <= N; k++) {
    const z1 = S.zBot - (k - 1) * TREAD, z0 = S.zBot - k * TREAD, h = k * RISER;
    box(M.granite, S.x1 - S.div1, h, z1 - z0, (S.div1 + S.x1) / 2, 0, (z0 + z1) / 2);
    box(M.threshold, S.x1 - S.div1, 0.03, 0.12, (S.div1 + S.x1) / 2, h - 0.02, z1 - 0.06);   // dark nosing strip
    FLOORS.push({ x0: S.div1, x1: S.x1, z0, z1, h });
  }
  // mid landing
  const hl = (N + 1) * RISER;
  box(M.granite, S.x1 - S.x0, hl, S.zLand - S.zTop, (S.x0 + S.x1) / 2, 0, (S.zTop + S.zLand) / 2);
  FLOORS.push({ x0: S.x0, x1: S.x1, z0: S.zTop, z1: S.zLand, h: hl });
  // left flight (returns toward +Z), solid underneath
  for (let k = 1; k <= N; k++) {
    const z0 = S.zLand + (k - 1) * TREAD, z1 = S.zLand + k * TREAD, h = (N + 1 + k) * RISER;
    box(M.pCommon, S.div0 - S.x0, h - RISER, z1 - z0, (S.x0 + S.div0) / 2, 0, (z0 + z1) / 2);
    box(M.granite, S.div0 - S.x0, RISER, z1 - z0, (S.x0 + S.div0) / 2, h - RISER, (z0 + z1) / 2);
    box(M.threshold, S.div0 - S.x0, 0.03, 0.12, (S.x0 + S.div0) / 2, h - 0.02, z0 + 0.06);
    FLOORS.push({ x0: S.x0, x1: S.div0, z0, z1, h });
  }
  // upper landing (slab top)
  FLOORS.push({ x0: S.x0, x1: S.x1, z0: S.zBot, z1: S.zHall, h: H + SLAB });
  // central dividing wall, stepped top following the upper flight + rail height
  for (let k = 0; k <= N; k++) {
    const z0 = k === 0 ? 2.25 : S.zLand + (k - 1) * TREAD, z1 = k === 0 ? S.zLand : S.zLand + k * TREAD;
    const top = (N + 1 + k) * RISER + 3.0;
    box(M.pCommon, S.div1 - S.div0, top, z1 - z0, (S.div0 + S.div1) / 2, 0, (z0 + z1) / 2);
  }
  box(M.pCommon, S.div1 - S.div0, (2 * N + 1) * RISER + 3.0, S.zBot + 0.042 - (S.zLand + N * TREAD), (S.div0 + S.div1) / 2, 0, (S.zLand + N * TREAD + S.zBot + 0.042) / 2);
  aabbCol(S.div0, S.div1, 2.25, S.zBot + 0.042, 0, 40, 'wall');
  // block the void under the upper flight for someone standing in the hall
  aabbCol(S.x0, S.div0, S.zLand, S.zBot, -1, 5.0, 'stairmass');
  // handrails (steel) — right wall for the first flight, divider for the second
  addRail(S.x1 - 0.18, S.zBot + 0.3, 3.0, S.zLand, 3.0 + N * RISER);
  addRail(S.div0 - 0.18, S.zLand, 3.0 + (N + 1) * RISER, S.zBot, 3.0 + (2 * N + 1) * RISER);
  // upper landing glass railing over the first flight
  const yU = H + SLAB;
  box(M.glassClear, S.x1 - S.div1, 3.2, 0.05, (S.div1 + S.x1) / 2, yU, S.zBot + 0.06);
  box(M.steel, S.x1 - S.div1, 0.12, 0.12, (S.div1 + S.x1) / 2, yU + 3.2, S.zBot + 0.06);
  for (let i = 0; i <= 3; i++) box(M.steel, 0.08, 3.2, 0.08, S.div1 + 0.1 + i * (S.x1 - S.div1 - 0.2) / 3, yU, S.zBot + 0.06);
  aabbCol(S.div1, S.x1, S.zBot - 0.05, S.zBot + 0.15, yU - 0.5, yU + 6, 'rail');
  // a small wall light and doormat
  box(M.fabricBrown, 2.6, 0.03, 1.6, 45.04, 0, 12.25);
}
function addRail(x, zA, yA, zB, yB) {
  const len = Math.hypot(zB - zA, yB - yA);
  const g = new THREE.CylinderGeometry(0.055, 0.055, len, 10);
  // cylinder axis = local Y; rotate so it points from A to B in the YZ plane
  const dir = new THREE.Vector3(0, yB - yA, zB - zA).normalize();
  const q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), dir);
  const e = new THREE.Euler().setFromQuaternion(q);
  put(g, M.steel, x, (yA + yB) / 2, (zA + zB) / 2, e.x, e.y, e.z);
  // brackets
  for (let i = 0; i <= 3; i++) {
    const t = i / 3;
    box(M.steel, 0.2, 0.05, 0.05, x + 0.08, yA + (yB - yA) * t - 0.05, zA + (zB - zA) * t);
  }
}

export function heightAt(x, z, y) {
  let best = 0;
  for (const f of FLOORS) {
    if (x >= f.x0 && x <= f.x1 && z >= f.z0 && z <= f.z1 && f.h <= y + 0.95 && f.h > best) best = f.h;
  }
  return best;
}
