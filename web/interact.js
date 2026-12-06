// Clickable doors, drawers, wardrobe doors, sliding panels.
import * as THREE from 'three';
import { DOORS, DOOR_H } from './plan.js';
import { M } from './materials.js';
import { ctx, boxGeo, rboxGeo, makeOBB, updateAABB, dynGroup, dmesh, cylGeo, Batch } from './geom.js';

// merge many small parts into one mesh per material (fewer draw calls)
const _q = new THREE.Quaternion(), _e = new THREE.Euler(), _p = new THREE.Vector3(), _one = new THREE.Vector3(1, 1, 1);
export function bake(parent, parts) {
  const b = new Batch('item', 1e9);
  for (const [geo, mat, x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0] of parts) {
    const m = new THREE.Matrix4().compose(_p.set(x, y, z), _q.setFromEuler(_e.set(rx, ry, rz)), _one);
    b.add(geo, mat, m);
  }
  const g = b.build();
  const meshes = [...g.children];
  for (const m of meshes) { m.castShadow = false; m.matrixAutoUpdate = false; parent.add(m); }
  return meshes;
}

export const ITEMS = [];        // all interactive items
export const PICKABLES = [];    // meshes for raycasting (userData.item)
export const DOOR_COLLIDERS = [];

const ease = (t) => t * t * (3 - 2 * t);

class Item {
  constructor(label, kind) { this.label = label; this.kind = kind; this.t = 0; this.target = 0; this.speed = 1.6; ITEMS.push(this); }
  get isOpen() { return this.target > 0.5; }
  toggle() { this.target = this.isOpen ? 0 : 1; return this.isOpen; }
  set(open) { this.target = open ? 1 : 0; }
  snap(open) { this.target = this.t = open ? 1 : 0; this.apply(open ? 1 : 0); }
  update(dt) {
    if (this.t === this.target) return false;
    const s = Math.sign(this.target - this.t);
    this.t = Math.max(0, Math.min(1, this.t + s * dt * this.speed));
    this.apply(ease(this.t));
    return true;
  }
  hint() { return (this.isOpen ? 'Close ' : 'Open ') + this.label; }
}
function pick(mesh, item) { mesh.userData.item = item; PICKABLES.push(mesh); }
function pickAll(group, item) { group.traverse(o => { if (o.isMesh) pick(o, item); }); }

// ---------------------------------------------------------------- room doors
function lever(parent, x, y, z, side, mat) {
  const g = new THREE.Group(); g.position.set(x, y, z * side);
  dmesh(g, cylGeo(0.05, 0.05, 0.08, 12), mat, 0, 0, 0.04 * side, Math.PI / 2, 0, 0);
  dmesh(g, boxGeo(0.42, 0.05, 0.05), mat, -0.2, 0, 0.1 * side);
  dmesh(g, boxGeo(0.12, 0.38, 0.02), mat, 0, -0.05, 0.005 * side);
  parent.add(g);
}
export function makeRoomDoor(d, scene) {
  const [hx, hz] = d.hinge, C = d.closed, O = d.open;
  const px = hx - O[0] * 0.12 + C[0] * 0.09, pz = hz - O[1] * 0.12 + C[1] * 0.09;
  const len = d.w - 0.18, hgt = DOOR_H - 0.09, th = 0.14;
  const angC = Math.atan2(-C[1], C[0]), angO = Math.atan2(-O[1], O[0]);
  let delta = angO - angC;
  while (delta > Math.PI) delta -= 2 * Math.PI;
  while (delta < -Math.PI) delta += 2 * Math.PI;
  const pivot = new THREE.Group(); pivot.position.set(px, 0, pz); pivot.rotation.y = angC;
  scene.add(pivot);
  const leafMat = d.kind === 'main' ? M.teak : d.kind === 'bath' ? M.doorGrey : M.doorDark;
  const handleMat = d.kind === 'main' ? M.brass : d.kind === 'bath' ? M.blackMetal : M.steel;
  const item = new Item(d.name, 'door');
  const parts = [[boxGeo(len, hgt, th), leafMat, len / 2, hgt / 2 + 0.03, 0]];
  if (d.kind === 'main') {
    for (let i = 0; i < 6; i++) parts.push([boxGeo(len - 0.5, 0.04, th + 0.02), M.darkWood, len / 2, 1.0 + i * 1.0, 0]);
    parts.push([boxGeo(0.7, 0.3, th + 0.04), M.brass, len / 2, 5.3, 0]);
    for (const s of [1, -1]) parts.push([boxGeo(0.06, 1.4, 0.06), M.brass, len - 0.3, 3.4, 0.16 * s]);
  } else {
    parts.push([boxGeo(0.03, hgt - 0.6, th + 0.01), d.kind === 'bath' ? M.black : M.darkWood, len * 0.32, hgt / 2, 0]);
    for (const s of [1, -1]) {
      const x = len - 0.28, y = 3.3, z = 0.07 * s;
      parts.push([cylGeo(0.05, 0.05, 0.08, 12), handleMat, x, y, z + 0.04 * s, Math.PI / 2, 0, 0]);
      parts.push([boxGeo(0.42, 0.05, 0.05), handleMat, x - 0.2, y, z + 0.1 * s]);
      parts.push([boxGeo(0.12, 0.38, 0.02), handleMat, x, y - 0.05, z + 0.005 * s]);
    }
  }
  for (const m of bake(pivot, parts)) pick(m, item);
  const col = makeOBB(px, pz, angC, len / 2, 0.1, 0, 7.2, 'door');
  DOOR_COLLIDERS.push(col);
  item.apply = (t) => {
    const a = angC + delta * t;
    pivot.rotation.y = a;
    const c = Math.cos(a), s = Math.sin(a);
    col.cx = px + c * len / 2; col.cz = pz - s * len / 2;
    col.ux = c; col.uz = -s; col.vx = s; col.vz = c;
    updateAABB(col);
  };
  item.apply(0);
  item.door = d; item.pivot = pivot; item.speed = 1.3;
  item.center = new THREE.Vector3(hx + C[0] * d.w / 2, 3.5, hz + C[1] * d.w / 2);
  return item;
}

// ---------------------------------------------------------------- generic furniture parts
// drawer front sliding along local +z
export function drawer(w, h, d, x, y, z, frontMat, handleMat = M.gold, label = 'drawer', pull = 0.9) {
  const g = dynGroup(x, y, z);
  const inner = new THREE.Group(); g.add(inner);
  const parts = [[boxGeo(w - 0.02, h - 0.03, 0.06), frontMat, 0, h / 2, 0.03], [boxGeo(w - 0.12, h * 0.7, d - 0.12), frontMat, 0, h * 0.45, -d / 2 + 0.06]];
  if (handleMat) parts.push([boxGeo(Math.min(0.5, w * 0.4), 0.04, 0.05), handleMat, 0, h * 0.62, 0.085]);
  bake(inner, parts);
  const it = new Item(label, 'drawer');
  pickAll(inner, it);
  it.apply = (t) => { inner.position.z = t * Math.min(pull, d * 0.8); };
  it.speed = 2.4;
  return it;
}
// hinged cabinet door; hinge on local left (-x) or right (+x) edge, opening toward +z
export function cabDoor(w, h, x, y, z, hingeRight, mat, label = 'wardrobe', opts = {}) {
  const g = dynGroup(x + (hingeRight ? w / 2 : -w / 2), y, z);
  const s = hingeRight ? -1 : 1;
  const leaf = new THREE.Group(); g.add(leaf);
  const th = opts.th || 0.06;
  const parts = [];
  if (opts.glass) {
    const f = 0.1, fm = opts.frame || M.blackMetal;
    parts.push([boxGeo(f, h, th), fm, s * f / 2, h / 2, 0], [boxGeo(f, h, th), fm, s * (w - f / 2), h / 2, 0], [boxGeo(w, f, th), fm, s * w / 2, f / 2, 0], [boxGeo(w, f, th), fm, s * w / 2, h - f / 2, 0]);
    parts.push([new THREE.PlaneGeometry(w - 2 * f, h - 2 * f), opts.glassMat || M.glassBronze, s * w / 2, h / 2, 0]);
  } else {
    parts.push([boxGeo(w - 0.02, h, th), mat, s * w / 2, h / 2, 0]);
  }
  if (opts.handle !== false) {
    const hm = opts.handleMat || M.gold;
    if (opts.round) parts.push([cylGeo(0.12, 0.12, 0.05, 20), hm, s * (w - 0.25), h * 0.5, th / 2 + 0.03, Math.PI / 2, 0, 0]);
    else parts.push([boxGeo(0.04, Math.min(1.4, h * 0.3), 0.05), hm, s * (w - 0.12), h * (opts.handleY || 0.5), th / 2 + 0.04]);
  }
  for (const m of bake(leaf, parts)) if (m.material.transparent) m.renderOrder = 3;
  const it = new Item(label, 'cab');
  pickAll(leaf, it);
  const maxA = (opts.angle || 100) * Math.PI / 180;
  it.apply = (t) => { leaf.rotation.y = -s * maxA * t; };
  it.speed = 1.8;
  return it;
}
// sliding panel along local x by dx
export function slidePanel(w, h, x, y, z, dx, buildFn, label = 'wardrobe') {
  const g = dynGroup(x, y, z);
  const inner = new THREE.Group(); g.add(inner);
  buildFn(inner, w, h);
  const it = new Item(label, 'slide');
  pickAll(inner, it);
  it.apply = (t) => { inner.position.x = dx * t; };
  it.speed = 1.4;
  return it;
}

// ---------------------------------------------------------------- D11 glazed sliding door (gaming → balcony)
export function makeBalconySlider(scene) {
  // opening z 20.625 → 28.958 in wall x 66.0–66.75 ; moving panel = room-side half (z 20.625–24.79)
  const W = (28.958 - 20.625) / 2 + 0.1, Hh = 6.9;
  const build = (parent, xOff) => {
    const f = 0.16;
    dmesh(parent, boxGeo(0.12, Hh, f), M.blackMetal, xOff, Hh / 2 + 0.05, -W / 2 + f / 2);
    dmesh(parent, boxGeo(0.12, Hh, f), M.blackMetal, xOff, Hh / 2 + 0.05, W / 2 - f / 2);
    dmesh(parent, boxGeo(0.12, f, W), M.blackMetal, xOff, 0.05 + f / 2, 0);
    dmesh(parent, boxGeo(0.12, f, W), M.blackMetal, xOff, Hh + 0.05 - f / 2, 0);
    const gl = dmesh(parent, new THREE.PlaneGeometry(W - 2 * f, Hh - 2 * f), M.glassClear, xOff, Hh / 2 + 0.05, 0, 0, Math.PI / 2, 0);
    gl.renderOrder = 3;
    dmesh(parent, boxGeo(0.08, 1.2, 0.06), M.blackMetal, xOff - 0.1, 3.4, W / 2 - 0.35);
  };
  // fixed outer panel
  const fixed = new THREE.Group(); fixed.position.set(66.5, 0, 28.958 - W / 2 + 0.05); scene.add(fixed); build(fixed, 0);
  const pivot = new THREE.Group(); pivot.position.set(66.25, 0, 20.625 + W / 2 - 0.05); scene.add(pivot);
  const inner = new THREE.Group(); pivot.add(inner); build(inner, 0);
  const it = new Item('balcony sliding door', 'slider');
  pickAll(inner, it); pickAll(fixed, it);
  const col = makeOBB(66.25, 20.625 + W / 2, 0, 0.12, W / 2, 0, 7, 'door');
  const colFixed = makeOBB(66.5, 28.958 - W / 2, 0, 0.12, W / 2, 0, 7, 'door');
  DOOR_COLLIDERS.push(col, colFixed);
  it.apply = (t) => { inner.position.z = t * (W - 0.35); col.cz = 20.625 + W / 2 + t * (W - 0.35); updateAABB(col); };
  it.speed = 1.0; it.apply(0);
  it.center = new THREE.Vector3(66.4, 3.5, 22.7);
  return it;
}

// ---------------------------------------------------------------- D12 niche shutters (4 × 2')
export function makeShutters(scene) {
  const items = [];
  const z = 13.62, Hh = 6.85;
  const panel = (parent, w, h) => {
    dmesh(parent, boxGeo(w, h, 0.07), M.creamLacquer, 0, h / 2 + 0.05, 0);
    dmesh(parent, boxGeo(0.04, 1.6, 0.05), M.gold, w / 2 - 0.15, 3.4, 0.06);
    dmesh(parent, boxGeo(0.04, 1.6, 0.05), M.gold, -w / 2 + 0.15, 3.4, 0.06);
  };
  // left pair: panel A (front) slides over panel B
  const mk = (x0, front, dx, label) => {
    ctx.dynParent = scene;
    const g = new THREE.Group(); g.position.set(x0, 0, front ? z + 0.09 : z - 0.02); scene.add(g);
    const inner = new THREE.Group(); g.add(inner); panel(inner, 2.02, Hh);
    return { g, inner };
  };
  const A = mk(54.0, true), B = mk(56.0, false), Cc = mk(58.0, false), D = mk(60.0, true);
  const left = new Item('storage shutters', 'slide');
  pickAll(A.inner, left); pickAll(B.inner, left);
  left.apply = (t) => { A.inner.position.x = 1.98 * t; };
  const right = new Item('storage shutters', 'slide');
  pickAll(Cc.inner, right); pickAll(D.inner, right);
  right.apply = (t) => { D.inner.position.x = -1.98 * t; };
  left.speed = right.speed = 1.4;
  items.push(left, right);
  return items;
}

export function makeInfoItem(mesh, label, message) {
  const it = new Item(label, 'info');
  it.toggle = () => { it.onInfo && it.onInfo(message); return false; };
  it.hint = () => label;
  it.apply = () => { };
  pick(mesh, it);
  return it;
}

export function updateItems(dt) {
  let moved = false;
  for (const it of ITEMS) if (it.update(dt)) moved = true;
  return moved;
}
