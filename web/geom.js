// Geometry helpers, static batching, a transform stack for placing furniture, colliders.
import * as THREE from 'three';

const clamp = (v, a, b) => Math.max(a, Math.min(b, v));

// ---------- primitive geometries with UVs in FEET (textures keep real scale) ----------
export function boxGeo(w, h, d) {
  const g = new THREE.BoxGeometry(w, h, d);
  const uv = g.attributes.uv;
  const dims = [[d, h], [d, h], [w, d], [w, d], [w, h], [w, h]];
  for (let f = 0; f < 6; f++) for (let k = 0; k < 4; k++) {
    const i = f * 4 + k;
    uv.setXY(i, uv.getX(i) * dims[f][0], uv.getY(i) * dims[f][1]);
  }
  return g;
}

export function rboxGeo(width, height, depth, radius, seg = 2) {
  const segments = seg * 2 + 1;
  radius = Math.max(0.001, Math.min(width / 2 - 0.001, height / 2 - 0.001, depth / 2 - 0.001, radius));
  const base = new THREE.BoxGeometry(1, 1, 1, segments, segments, segments).toNonIndexed();
  const positions = base.attributes.position.array;
  const normals = base.attributes.normal.array;
  const uvs = base.attributes.uv.array;
  const box = new THREE.Vector3(width, height, depth).divideScalar(2).subScalar(radius);
  const p = new THREE.Vector3(), n = new THREE.Vector3();
  const half = 0.5 / segments;
  const faceLen = positions.length / 6;
  for (let i = 0, j = 0; i < positions.length; i += 3, j += 2) {
    p.fromArray(positions, i);
    n.copy(p);
    n.x -= Math.sign(n.x) * half; n.y -= Math.sign(n.y) * half; n.z -= Math.sign(n.z) * half;
    n.normalize();
    const X = box.x * Math.sign(p.x) + n.x * radius;
    const Y = box.y * Math.sign(p.y) + n.y * radius;
    const Z = box.z * Math.sign(p.z) + n.z * radius;
    positions[i] = X; positions[i + 1] = Y; positions[i + 2] = Z;
    normals[i] = n.x; normals[i + 1] = n.y; normals[i + 2] = n.z;
    const side = Math.floor(i / faceLen);
    if (side < 2) { uvs[j] = Z; uvs[j + 1] = Y; }
    else if (side < 4) { uvs[j] = X; uvs[j + 1] = Z; }
    else { uvs[j] = X; uvs[j + 1] = Y; }
  }
  return base;
}

export function scaleUV(g, su, sv) {
  const uv = g.attributes.uv;
  if (!uv) return g;
  for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * su, uv.getY(i) * sv);
  return g;
}
export function cylGeo(rt, rb, h, seg = 20, open = false) {
  return scaleUV(new THREE.CylinderGeometry(rt, rb, h, seg, 1, open), Math.PI * (rt + rb), h);
}
export function sphGeo(r, ws = 16, hs = 12) {
  return scaleUV(new THREE.SphereGeometry(r, ws, hs), Math.PI * 2 * r, Math.PI * r);
}
export function planeGeo(w, h) { return new THREE.PlaneGeometry(w, h); }

// ---------- static batch: merges geometry by material (+ spatial zone) ----------
export class Batch {
  constructor(name, zoneSize = 28) { this.name = name; this.zoneSize = zoneSize; this.map = new Map(); this.meshes = []; this.group = new THREE.Group(); this.group.name = name; this.tris = 0; }
  add(geo, mat, matrix) {
    let g = geo.index ? geo.toNonIndexed() : geo;
    if (!g.attributes.normal) g.computeVertexNormals();
    const pos = g.attributes.position.array, nor = g.attributes.normal.array, uv = g.attributes.uv ? g.attributes.uv.array : null;
    const n = pos.length / 3;
    const e = matrix.elements;
    const nm = new THREE.Matrix3().getNormalMatrix(matrix).elements;
    const flip = matrix.determinant() < 0;
    const P = new Float32Array(n * 3), N = new Float32Array(n * 3), U = new Float32Array(n * 2);
    let minx = Infinity, maxx = -Infinity;
    for (let i = 0; i < n; i++) {
      const a = pos[i * 3], b = pos[i * 3 + 1], c = pos[i * 3 + 2];
      const X = e[0] * a + e[4] * b + e[8] * c + e[12];
      P[i * 3] = X; P[i * 3 + 1] = e[1] * a + e[5] * b + e[9] * c + e[13]; P[i * 3 + 2] = e[2] * a + e[6] * b + e[10] * c + e[14];
      if (X < minx) minx = X; if (X > maxx) maxx = X;
      const na = nor[i * 3], nb = nor[i * 3 + 1], nc = nor[i * 3 + 2];
      const NX = nm[0] * na + nm[3] * nb + nm[6] * nc, NY = nm[1] * na + nm[4] * nb + nm[7] * nc, NZ = nm[2] * na + nm[5] * nb + nm[8] * nc;
      const l = Math.hypot(NX, NY, NZ) || 1;
      N[i * 3] = NX / l; N[i * 3 + 1] = NY / l; N[i * 3 + 2] = NZ / l;
      if (uv) { U[i * 2] = uv[i * 2]; U[i * 2 + 1] = uv[i * 2 + 1]; }
    }
    if (flip) {
      for (let t = 0; t < n; t += 3) {
        for (const [A, S] of [[P, 3], [N, 3], [U, 2]]) {
          for (let k = 0; k < S; k++) { const i1 = (t + 1) * S + k, i2 = (t + 2) * S + k; const tmp = A[i1]; A[i1] = A[i2]; A[i2] = tmp; }
        }
      }
    }
    const zone = (maxx - minx) > this.zoneSize * 1.5 ? 'all' : clamp(Math.floor((minx + maxx) / 2 / this.zoneSize), 0, 4);
    const key = mat.uuid + ':' + zone;
    let entry = this.map.get(key);
    if (!entry) { entry = { mat, P: [], N: [], U: [], count: 0 }; this.map.set(key, entry); }
    entry.P.push(P); entry.N.push(N); entry.U.push(U); entry.count += n;
    this.tris += n / 3;
  }
  // raw world-space triangles (arrays of numbers)
  addRaw(mat, P, N, U, zoneHint = 'all') {
    const key = mat.uuid + ':' + zoneHint;
    let entry = this.map.get(key);
    if (!entry) { entry = { mat, P: [], N: [], U: [], count: 0 }; this.map.set(key, entry); }
    entry.P.push(new Float32Array(P)); entry.N.push(new Float32Array(N)); entry.U.push(new Float32Array(U));
    entry.count += P.length / 3;
    this.tris += P.length / 9;
  }
  build() {
    // materials with little geometry: merge their zones into one mesh (fewer draw calls)
    const byMat = new Map();
    for (const [k, e] of this.map) { const a = byMat.get(e.mat) || []; a.push([k, e]); byMat.set(e.mat, a); }
    for (const [mat, list] of byMat) {
      if (list.length < 2) continue;
      const total = list.reduce((s, [, e]) => s + e.count, 0);
      if (total > 24000) continue;
      const merged = { mat, P: [], N: [], U: [], count: 0 };
      for (const [k, e] of list) { merged.P.push(...e.P); merged.N.push(...e.N); merged.U.push(...e.U); merged.count += e.count; this.map.delete(k); }
      this.map.set(mat.uuid + ':merged', merged);
    }
    for (const [, e] of this.map) {
      const P = new Float32Array(e.count * 3), N = new Float32Array(e.count * 3), U = new Float32Array(e.count * 2);
      let o3 = 0, o2 = 0;
      for (let i = 0; i < e.P.length; i++) { P.set(e.P[i], o3); N.set(e.N[i], o3); U.set(e.U[i], o2); o3 += e.P[i].length; o2 += e.U[i].length; }
      const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.BufferAttribute(P, 3));
      g.setAttribute('normal', new THREE.BufferAttribute(N, 3));
      g.setAttribute('uv', new THREE.BufferAttribute(U, 2));
      g.computeBoundingSphere(); g.computeBoundingBox();
      const m = new THREE.Mesh(g, e.mat);
      m.castShadow = !e.mat.userData.noShadow;
      m.receiveShadow = !e.mat.userData.noReceive;
      m.matrixAutoUpdate = false; m.updateMatrix();
      if (e.mat.transparent) m.renderOrder = 2;
      this.group.add(m);
      this.meshes.push(m);
    }
    this.map.clear();
    return this.group;
  }
}

// ---------- transform stack / placement API ----------
export const ctx = { batch: null, stack: [new THREE.Matrix4()], colliders: [], scene: null, dynParent: null, blobs: null, room: null };
const top = () => ctx.stack[ctx.stack.length - 1];
export function useBatch(b, fn) { const prev = ctx.batch; ctx.batch = b; try { fn(); } finally { ctx.batch = prev; } }
export function at(x, z, ry, fn, y = 0) {
  const m = new THREE.Matrix4().makeRotationY(ry); m.setPosition(x, y, z);
  ctx.stack.push(top().clone().multiply(m));
  try { fn(); } finally { ctx.stack.pop(); }
}
const _m = new THREE.Matrix4(), _q = new THREE.Quaternion(), _e = new THREE.Euler(), _v = new THREE.Vector3(), _s = new THREE.Vector3();
export function localMatrix(x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0, sx = 1, sy = 1, sz = 1) {
  _e.set(rx, ry, rz); _q.setFromEuler(_e); _v.set(x, y, z); _s.set(sx, sy, sz);
  return top().clone().multiply(_m.compose(_v, _q, _s));
}
export function put(geo, mat, x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0, sx = 1, sy = 1, sz = 1) {
  ctx.batch.add(geo, mat, localMatrix(x, y, z, rx, ry, rz, sx, sy, sz));
}
// y = bottom for box / rbox / cyl
export function box(mat, w, h, d, x = 0, y = 0, z = 0, ry = 0) { put(boxGeo(w, h, d), mat, x, y + h / 2, z, 0, ry, 0); }
export function rbox(mat, w, h, d, r, x = 0, y = 0, z = 0, ry = 0, seg = 2) { put(rboxGeo(w, h, d, r, seg), mat, x, y + h / 2, z, 0, ry, 0); }
export function cyl(mat, rt, rb, h, x = 0, y = 0, z = 0, seg = 20) { put(cylGeo(rt, rb, h, seg), mat, x, y + h / 2, z); }
export function sph(mat, r, x = 0, y = 0, z = 0, sx = 1, sy = 1, sz = 1, ws = 16, hs = 12) { put(sphGeo(r, ws, hs), mat, x, y, z, 0, 0, 0, sx, sy, sz); }
// vertical plane facing local +z (centre at x,y,z)
export function panel(mat, w, h, x = 0, y = 0, z = 0, ry = 0) { put(planeGeo(w, h), mat, x, y, z, 0, ry, 0); }
export function flat(mat, w, d, x = 0, y = 0, z = 0) { put(planeGeo(w, d), mat, x, y, z, -Math.PI / 2, 0, 0); }

// world-space point from local
export function worldPoint(x, y, z) { return new THREE.Vector3(x, y, z).applyMatrix4(top()); }
export function worldYaw(ry = 0) { const e = top().elements; return Math.atan2(e[8], e[0]) + ry; }

// ---------- colliders (oriented rectangles in XZ with a Y range) ----------
export function makeOBB(cx, cz, ang, hx, hz, y0 = 0, y1 = 6.5, tag = null) {
  // ang = rotation about Y (three.js convention): local x -> (cos, -sin), local z -> (sin, cos)
  const c = Math.cos(ang), s = Math.sin(ang);
  const o = { cx, cz, ux: c, uz: -s, vx: s, vz: c, hx, hz, y0, y1, tag, enabled: true };
  updateAABB(o);
  return o;
}
export function updateAABB(o) {
  const ex = Math.abs(o.ux) * o.hx + Math.abs(o.vx) * o.hz, ez = Math.abs(o.uz) * o.hx + Math.abs(o.vz) * o.hz;
  o.minx = o.cx - ex; o.maxx = o.cx + ex; o.minz = o.cz - ez; o.maxz = o.cz + ez;
}
export function col(w, d, x = 0, z = 0, ry = 0, y0 = 0, y1 = 6.5, tag = null) {
  const m = localMatrix(x, 0, z, 0, ry, 0);
  const e = m.elements;
  const ang = Math.atan2(e[8], e[0]);
  const yb = e[13];
  const o = makeOBB(e[12], e[14], ang, w / 2, d / 2, yb + y0, yb + y1, tag);
  ctx.colliders.push(o);
  return o;
}
export function aabbCol(x0, x1, z0, z1, y0 = 0, y1 = 30, tag = null) {
  const o = makeOBB((x0 + x1) / 2, (z0 + z1) / 2, 0, (x1 - x0) / 2, (z1 - z0) / 2, y0, y1, tag);
  ctx.colliders.push(o);
  return o;
}

// soft contact shadow under furniture
export function blob(w, d, x = 0, z = 0, ry = 0) {
  if (!ctx.blobs) return;
  put(planeGeo(w, d), ctx.blobs, x, 0.012, z, -Math.PI / 2, 0, ry);
}

// dynamic group at the current transform (for interactive parts)
export function dynGroup(x = 0, y = 0, z = 0, ry = 0) {
  const g = new THREE.Group();
  const m = localMatrix(x, y, z, 0, ry, 0);
  m.decompose(g.position, g.quaternion, g.scale);
  ctx.dynParent.add(g);
  return g;
}
export function dmesh(parent, geo, mat, x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0) {
  const m = new THREE.Mesh(geo, mat);
  m.position.set(x, y, z); m.rotation.set(rx, ry, rz);
  m.castShadow = false; m.receiveShadow = true;
  parent.add(m);
  return m;
}
export function dbox(parent, mat, w, h, d, x = 0, y = 0, z = 0) { return dmesh(parent, boxGeo(w, h, d), mat, x, y + h / 2, z); }
