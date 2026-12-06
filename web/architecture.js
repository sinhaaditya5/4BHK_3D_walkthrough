// Walls (with exact openings), floors, ceilings, false ceilings, beams, windows,
// door frames, roof, stair-well enclosure and the building shell.
import * as THREE from 'three';
import { WALLS, ROOMS, roomAt, inRect, H, DOOR_H, BEAMS, BEAM_BOTTOM, OPEN_D3, ROOF_RECTS, FOOTPRINT, SLAB, DOORS } from './plan.js';
import { M, lampMat } from './materials.js';
import { Batch, ctx, boxGeo, aabbCol, at, box, put, planeGeo } from './geom.js';

const EPS = 0.05;
export const OPENINGS = [];      // {rect, wall, op, axis}
const WALL_RECTS = WALLS.map(w => [w[0], w[1], w[2], w[3]]);

export function axisOf(w) { return (w[1] - w[0]) >= (w[3] - w[2]) ? 'x' : 'z'; }

for (const w of WALLS) {
  const ax = axisOf(w);
  for (const op of w[4]) {
    const rect = ax === 'x' ? [op[0], op[1], w[2], w[3]] : [w[0], w[1], op[0], op[1]];
    OPENINGS.push({ rect, wall: w, op, axis: ax, kind: op[4], id: op[5] });
  }
}
OPENINGS.push({ rect: OPEN_D3, wall: null, op: [OPEN_D3[0], OPEN_D3[1], 0, BEAM_BOTTOM, 'opening', 'D3'], axis: 'x', kind: 'opening', id: 'D3' });

function strictlyIn(x, z, r) { return x > r[0] + 1e-4 && x < r[1] - 1e-4 && z > r[2] + 1e-4 && z < r[3] - 1e-4; }
function classify(x, z) {
  const r = roomAt(x, z);
  if (r) return { mat: M[r.wall], room: r };
  for (const o of OPENINGS) if (strictlyIn(x, z, o.rect)) return { mat: M.reveal, reveal: true };
  for (const wr of WALL_RECTS) if (strictlyIn(x, z, wr)) return null;
  return { mat: M.extPaint, ext: true };
}

// ---- quad emission with automatic winding ----
const tmpA = new THREE.Vector3(), tmpB = new THREE.Vector3(), tmpC = new THREE.Vector3();
export function quad(batch, mat, a, b, c, d, n, uvs) {
  tmpA.set(b[0] - a[0], b[1] - a[1], b[2] - a[2]);
  tmpB.set(c[0] - a[0], c[1] - a[1], c[2] - a[2]);
  tmpC.crossVectors(tmpA, tmpB);
  let pts = [a, b, c, d], uv = uvs;
  if (tmpC.x * n[0] + tmpC.y * n[1] + tmpC.z * n[2] < 0) { pts = [a, d, c, b]; uv = [uvs[0], uvs[3], uvs[2], uvs[1]]; }
  const P = [], N = [], U = [];
  for (const i of [0, 1, 2, 0, 2, 3]) { P.push(...pts[i]); N.push(...n); U.push(...uv[i]); }
  const zx = (a[0] + c[0]) / 2;
  const zone = Math.abs(a[0] - c[0]) > 30 ? 'all' : Math.max(0, Math.min(4, Math.floor(zx / 20)));
  batch.addRaw(mat, P, N, U, zone);
}
// axis-aligned vertical face. axis: the face's constant axis ('x' or 'z'), at value v, spanning s0..s1 along the other axis, y0..y1, normal sign
function vface(batch, mat, axis, v, s0, s1, y0, y1, sign) {
  if (s1 - s0 < 1e-4 || y1 - y0 < 1e-4) return;
  if (axis === 'x') {
    quad(batch, mat, [v, y0, s0], [v, y0, s1], [v, y1, s1], [v, y1, s0], [sign, 0, 0], [[s0, y0], [s1, y0], [s1, y1], [s0, y1]]);
  } else {
    quad(batch, mat, [s0, y0, v], [s1, y0, v], [s1, y1, v], [s0, y1, v], [0, 0, sign], [[s0, y0], [s1, y0], [s1, y1], [s0, y1]]);
  }
}
export function hface(batch, mat, x0, x1, z0, z1, y, up) {
  quad(batch, mat, [x0, y, z0], [x1, y, z0], [x1, y, z1], [x0, y, z1], [0, up ? 1 : -1, 0], [[x0, z0], [x1, z0], [x1, z1], [x0, z1]]);
}

const BREAKS_X = new Set(), BREAKS_Z = new Set();
for (const r of ROOMS) for (const rc of r.rects) { BREAKS_X.add(rc[0]); BREAKS_X.add(rc[1]); BREAKS_Z.add(rc[2]); BREAKS_Z.add(rc[3]); }
for (const w of WALL_RECTS) { BREAKS_X.add(w[0]); BREAKS_X.add(w[1]); BREAKS_Z.add(w[2]); BREAKS_Z.add(w[3]); }
for (const o of OPENINGS) { BREAKS_X.add(o.rect[0]); BREAKS_X.add(o.rect[1]); BREAKS_Z.add(o.rect[2]); BREAKS_Z.add(o.rect[3]); }
const BX = [...BREAKS_X].sort((a, b) => a - b), BZ = [...BREAKS_Z].sort((a, b) => a - b);

const NO_SKIRT = new Set(['tile', 'pExt']);
// long face of a wall piece split by room boundaries
function longFace(batch, axis, v, s0, s1, y0, y1, sign, skirting) {
  // axis = constant axis of the face; s runs along the other axis
  const brk = (axis === 'x' ? BZ : BX).filter(b => b > s0 + 1e-4 && b < s1 - 1e-4);
  const pts = [s0, ...brk, s1];
  let runStart = s0, runCls = null;
  const flush = (end) => {
    if (runCls && end - runStart > 1e-4) {
      vface(batch, runCls.mat, axis, v, runStart, end, y0, y1, sign);
      if (skirting && y0 === 0 && runCls.room && !NO_SKIRT.has(runCls.room.wall)) {
        const sm = (runCls.room.floor === 'wood' || runCls.room.floor === 'wood2') ? M.skirtingDark : M.skirting;
        const off = v + sign * 0.04;
        vface(batch, sm, axis, off, runStart, end, 0, 0.33, sign);
        if (axis === 'x') hface(batch, sm, Math.min(v, off), Math.max(v, off), runStart, end, 0.33, true);
        else hface(batch, sm, runStart, end, Math.min(v, off), Math.max(v, off), 0.33, true);
      }
    }
  };
  for (let i = 0; i < pts.length - 1; i++) {
    const m = (pts[i] + pts[i + 1]) / 2;
    const cls = axis === 'x' ? classify(v + sign * EPS, m) : classify(m, v + sign * EPS);
    const same = (cls && runCls && cls.mat === runCls.mat && cls.room === runCls.room) || (!cls && !runCls);
    if (!same) { flush(pts[i]); runStart = pts[i]; runCls = cls; }
  }
  flush(s1);
}

function emitPiece(batch, w, ax, a0, a1, y0, y1, ends) {
  const [x0, x1, z0, z1] = w;
  let X0, X1, Z0, Z1;
  if (ax === 'x') { X0 = a0; X1 = a1; Z0 = z0; Z1 = z1; } else { X0 = x0; X1 = x1; Z0 = a0; Z1 = a1; }
  if (ax === 'x') {
    longFace(batch, 'z', Z0, X0, X1, y0, y1, -1, true);
    longFace(batch, 'z', Z1, X0, X1, y0, y1, +1, true);
  } else {
    longFace(batch, 'x', X0, Z0, Z1, y0, y1, -1, true);
    longFace(batch, 'x', X1, Z0, Z1, y0, y1, +1, true);
  }
  // end faces
  const endFace = (atStart, range) => {
    const [ey0, ey1] = range || [y0, y1];
    if (ax === 'x') {
      const xv = atStart ? X0 : X1, sg = atStart ? -1 : 1;
      const cls = classify(xv + sg * EPS, (Z0 + Z1) / 2);
      if (cls) vface(batch, cls.mat, 'x', xv, Z0, Z1, ey0, ey1, sg);
    } else {
      const zv = atStart ? Z0 : Z1, sg = atStart ? -1 : 1;
      const cls = classify((X0 + X1) / 2, zv + sg * EPS);
      if (cls) vface(batch, cls.mat, 'z', zv, X0, X1, ey0, ey1, sg);
    }
  };
  if (ends.start !== false) endFace(true, ends.start);
  if (ends.end !== false) endFace(false, ends.end);
  if (y1 >= H - 1e-4) hface(ctx.capBatch, M.wallCap, X0, X1, Z0, Z1, H, true);
  else hface(batch, ends.topMat || M.reveal, X0, X1, Z0, Z1, y1, true);
  if (y0 > 1e-4) hface(batch, M.reveal, X0, X1, Z0, Z1, y0, false);
}

function archHeader(batch, w, ax, op) {
  const [a0, a1, , crown, , , spring] = op;
  const wid = a1 - a0, b = crown - spring, segs = 28;
  const shape = new THREE.Shape();
  shape.moveTo(0, spring);
  for (let i = 1; i <= segs; i++) {
    const t = Math.PI - (i / segs) * Math.PI;
    shape.lineTo(wid / 2 + Math.cos(t) * wid / 2, spring + Math.sin(t) * b);
  }
  shape.lineTo(wid, H); shape.lineTo(0, H); shape.lineTo(0, spring);
  const th = ax === 'x' ? w[3] - w[2] : w[1] - w[0];
  const g = new THREE.ExtrudeGeometry(shape, { depth: th, bevelEnabled: false, curveSegments: 1 });
  const m = new THREE.Matrix4();
  if (ax === 'x') m.set(1, 0, 0, a0, 0, 1, 0, 0, 0, 0, 1, w[2], 0, 0, 0, 1);
  else m.set(0, 0, 1, w[0], 0, 1, 0, 0, 1, 0, 0, a0, 0, 0, 0, 1);
  batch.add(g, M.pLiving, m);
  // collider for the arch header is above head height — none needed
}

export function buildWalls(batch) {
  for (const w of WALLS) {
    const ax = axisOf(w);
    const A0 = ax === 'x' ? w[0] : w[2], A1 = ax === 'x' ? w[1] : w[3];
    const ops = [...w[4]].sort((p, q) => p[0] - q[0]);
    let cur = A0;
    const pieces = [];
    for (const op of ops) {
      if (op[0] > cur + 1e-4) pieces.push({ a0: cur, a1: op[0], y0: 0, y1: H, ends: { end: [op[2], op[3]] } });
      // mark neighbours
      const kind = op[4];
      if (kind === 'arch') archHeader(batch, w, ax, op);
      else {
        if (op[2] > 1e-4) pieces.push({ a0: op[0], a1: op[1], y0: 0, y1: op[2], ends: { start: false, end: false, topMat: M.reveal } });
        if (op[3] < H - 1e-4) pieces.push({ a0: op[0], a1: op[1], y0: op[3], y1: H, ends: { start: false, end: false } });
      }
      // previous full piece's end range already set; next full piece starts after the opening
      pieces.push({ marker: true, after: op });
      cur = op[1];
    }
    if (A1 > cur + 1e-4) pieces.push({ a0: cur, a1: A1, y0: 0, y1: H, ends: {} });
    // fix start ranges of full pieces that follow an opening
    for (let i = 0; i < pieces.length; i++) {
      if (pieces[i].marker) {
        const op = pieces[i].after;
        for (let j = i + 1; j < pieces.length; j++) {
          if (pieces[j].marker) break;
          if (pieces[j].y0 === 0 && pieces[j].y1 === H) { pieces[j].ends.start = [op[2], op[3] === undefined ? H : (op[4] === 'arch' ? op[6] : op[3])]; break; }
        }
      }
    }
    for (const p of pieces) {
      if (p.marker) continue;
      if (p.ends.end && Array.isArray(p.ends.end)) {
        // find the opening right after this piece to know if it's an arch
        const op = ops.find(o => Math.abs(o[0] - p.a1) < 1e-4);
        if (op && op[4] === 'arch') p.ends.end = [0, op[6]];
      }
      emitPiece(batch, w, ax, p.a0, p.a1, p.y0, p.y1, p.ends);
      // collider (only parts that can block a walker)
      const X0 = ax === 'x' ? p.a0 : w[0], X1 = ax === 'x' ? p.a1 : w[1], Z0 = ax === 'x' ? w[2] : p.a0, Z1 = ax === 'x' ? w[3] : p.a1;
      if (p.y0 < 6.5) aabbCol(X0, X1, Z0, Z1, p.y0, p.y1 >= H ? 30 : p.y1, 'wall');
    }
  }
  // D3 header (25" drop) and beams
  for (const b of BEAMS) beamBox(ctx.ceilBatch, b);
}

function beamBox(batch, b) {
  const [x0, x1, z0, z1] = b, y0 = BEAM_BOTTOM;
  hface(batch, M.ceiling, x0, x1, z0, z1, y0, false);
  vface(batch, M.ceiling, 'x', x0, z0, z1, y0, H, -1);
  vface(batch, M.ceiling, 'x', x1, z0, z1, y0, H, 1);
  vface(batch, M.ceiling, 'z', z0, x0, x1, y0, H, -1);
  vface(batch, M.ceiling, 'z', z1, x0, x1, y0, H, 1);
  hface(ctx.capBatch, M.wallCap, x0, x1, z0, z1, H - 0.002, true);
}

export function buildFloorsCeilings(batch, ceilBatch) {
  for (const r of ROOMS) {
    for (const rc of r.rects) {
      hface(batch, M[r.floor], rc[0], rc[1], rc[2], rc[3], 0, true);
      if (r.id === 'entry') continue;
      hface(ceilBatch, M.ceiling, rc[0], rc[1], rc[2], rc[3], H, false);
    }
  }
  // entry hall: ceiling only under the upper landing
  hface(ceilBatch, M.ceiling, 43.542, 51.667, 9.125, 13.25, H, false);
  // thresholds
  for (const o of OPENINGS) {
    const [x0, x1, z0, z1] = o.rect;
    if (o.kind === 'window' || o.kind === 'vent') continue;
    const mat = (o.kind === 'arch' || o.kind === 'opening') ? M.marble : M.threshold;
    hface(batch, o.id === 'D3' ? M.bathFloor : mat, x0, x1, z0, z1, 0, true);
    // ceiling inside arch / opening above lintel handled by wall pieces
  }
}

// ---------------- false ceilings with cove glow ----------------
export function coveTray(ceilBatch, rect, { band = 1.5, drop = 0.75, glow = M.cove, downlights = true, dlStep = 4.5, skip = [] } = {}) {
  const [x0, x1, z0, z1] = rect;
  const y = H - drop;
  const sides = [
    [x0, x1, z0, z0 + band, 'n'], [x0, x1, z1 - band, z1, 's'],
    [x0, x0 + band, z0 + band, z1 - band, 'w'], [x1 - band, x1, z0 + band, z1 - band, 'e'],
  ];
  for (const s of sides) {
    if (skip.includes(s[4])) continue;
    const [a, b, c, d] = s;
    hface(ceilBatch, M.ceiling, a, b, c, d, y, false);
  }
  // inner vertical faces
  const ix0 = x0 + band, ix1 = x1 - band, iz0 = z0 + band, iz1 = z1 - band;
  if (!skip.includes('n')) vface(ceilBatch, M.ceiling, 'z', iz0, ix0 - (skip.includes('w') ? band : 0), ix1 + (skip.includes('e') ? band : 0), y, H, 1);
  if (!skip.includes('s')) vface(ceilBatch, M.ceiling, 'z', iz1, ix0 - (skip.includes('w') ? band : 0), ix1 + (skip.includes('e') ? band : 0), y, H, -1);
  if (!skip.includes('w')) vface(ceilBatch, M.ceiling, 'x', ix0, iz0, iz1, y, H, 1);
  if (!skip.includes('e')) vface(ceilBatch, M.ceiling, 'x', ix1, iz0, iz1, y, H, -1);
  // glow wash on the recessed ceiling just inside the band
  const gw = 1.4;
  const gy = H - 0.01;
  const strip = (ax, v, s0, s1, dir) => {
    // gradient texture v: 0 at edge (bright) → 1 inward
    if (ax === 'z') {
      const za = v, zb = v + dir * gw;
      quad(ceilBatch, glow, [s0, gy, za], [s1, gy, za], [s1, gy, zb], [s0, gy, zb], [0, -1, 0], [[0, 0], [1, 0], [1, 1], [0, 1]]);
    } else {
      const xa = v, xb = v + dir * gw;
      quad(ceilBatch, glow, [xa, gy, s0], [xa, gy, s1], [xb, gy, s1], [xb, gy, s0], [0, -1, 0], [[0, 0], [1, 0], [1, 1], [0, 1]]);
    }
  };
  if (!skip.includes('n')) strip('z', iz0, ix0, ix1, 1);
  if (!skip.includes('s')) strip('z', iz1, ix0, ix1, -1);
  if (!skip.includes('w')) strip('x', ix0, iz0, iz1, 1);
  if (!skip.includes('e')) strip('x', ix1, iz0, iz1, -1);
  // also the face of the band glows a little (LED lip)
  if (downlights) {
    for (const s of sides) {
      if (skip.includes(s[4])) continue;
      const [a, b, c, d, k] = s;
      const horiz = k === 'n' || k === 's';
      const len = horiz ? b - a : d - c;
      const n = Math.max(1, Math.round(len / dlStep));
      for (let i = 0; i < n; i++) {
        const t = (i + 0.5) / n;
        const px = horiz ? a + t * (b - a) : (a + b) / 2;
        const pz = horiz ? (c + d) / 2 : c + t * (d - c);
        downlight(ceilBatch, px, pz, y - 0.005);
      }
    }
  }
}
const dlGeo = new THREE.CircleGeometry(0.16, 16);
const dlRing = new THREE.RingGeometry(0.16, 0.22, 16);
export function downlight(batch, x, z, y = H - 0.005) {
  const m = new THREE.Matrix4().makeRotationX(Math.PI / 2); m.setPosition(x, y, z);
  batch.add(dlGeo, M.downlight, m);
  const m2 = m.clone(); m2.setPosition(x, y + 0.001, z);
  batch.add(dlRing, M.blackMatte, m2);
}

// ---------------- door frames ----------------
export function buildDoorFrames(batch) {
  for (const o of OPENINGS) {
    if (o.kind !== 'door') continue;
    const d = DOORS.find(dd => dd.id === o.id);
    const frameMat = d && d.kind === 'main' ? M.teak : (d && d.kind === 'bath' ? M.doorGrey : M.doorDark);
    const [x0, x1, z0, z1] = o.rect;
    const ft = 0.06, aw = 0.28, head = DOOR_H;
    if (o.axis === 'x') {
      // jambs
      box(frameMat, ft, head, z1 - z0, x0 + ft / 2, 0, (z0 + z1) / 2);
      box(frameMat, ft, head, z1 - z0, x1 - ft / 2, 0, (z0 + z1) / 2);
      box(frameMat, x1 - x0, ft, z1 - z0, (x0 + x1) / 2, head - ft, (z0 + z1) / 2);
      for (const [zf, s] of [[z0, -1], [z1, 1]]) {
        box(frameMat, aw, head + aw, ft, x0 - aw / 2 + ft, 0, zf + s * ft / 2);
        box(frameMat, aw, head + aw, ft, x1 + aw / 2 - ft, 0, zf + s * ft / 2);
        box(frameMat, x1 - x0 + 2 * aw - 2 * ft, aw, ft, (x0 + x1) / 2, head, zf + s * ft / 2);
      }
    } else {
      box(frameMat, x1 - x0, head, ft, (x0 + x1) / 2, 0, z0 + ft / 2);
      box(frameMat, x1 - x0, head, ft, (x0 + x1) / 2, 0, z1 - ft / 2);
      box(frameMat, x1 - x0, ft, z1 - z0, (x0 + x1) / 2, head - ft, (z0 + z1) / 2);
      for (const [xf, s] of [[x0, -1], [x1, 1]]) {
        box(frameMat, ft, head + aw, aw, xf + s * ft / 2, 0, z0 - aw / 2 + ft);
        box(frameMat, ft, head + aw, aw, xf + s * ft / 2, 0, z1 + aw / 2 - ft);
        box(frameMat, ft, aw, z1 - z0 + 2 * aw - 2 * ft, xf + s * ft / 2, head, (z0 + z1) / 2);
      }
    }
  }
}

// ---------------- windows ----------------
export function buildWindows(batch) {
  for (const o of OPENINGS) {
    if (!['window', 'vent', 'french', 'slide'].includes(o.kind)) continue;
    const [x0, x1, z0, z1] = o.rect;
    const sill = o.op[2], head = o.op[3];
    const along = o.axis;            // along-axis of opening
    const a0 = along === 'x' ? x0 : z0, a1 = along === 'x' ? x1 : z1;
    const b0 = along === 'x' ? z0 : x0, b1 = along === 'x' ? z1 : x1;
    // exterior side: the side classified as outside
    const outsideAtB0 = (() => { const c = along === 'x' ? classify((a0 + a1) / 2, b0 - 0.1) : classify(b0 - 0.1, (a0 + a1) / 2); return !c || c.ext || (c.room && c.room.outdoor); })();
    const bFrame = outsideAtB0 ? b0 + (b1 - b0) * 0.35 : b1 - (b1 - b0) * 0.35;
    const bIn = outsideAtB0 ? b1 : b0, inSign = outsideAtB0 ? 1 : -1;
    const fw = o.kind === 'vent' ? 0.12 : 0.15, fd = 0.14;
    const W = a1 - a0, Hh = head - sill;
    const P = (a, y, b) => along === 'x' ? [a, y, b] : [b, y, a];
    const bx = (mat, aC, yB, bC, la, hh, lb) => { // centre a, bottom y, centre b, lengths
      const g = along === 'x' ? boxGeo(la, hh, lb) : boxGeo(lb, hh, la);
      const p = P(aC, yB + hh / 2, bC);
      put(g, mat, p[0], p[1], p[2]);
    };
    if (o.kind === 'slide') {
      // static outer frame only (panels are interactive)
      bx(M.blackMetal, a0 + fw / 2, sill, bFrame, fw, Hh, 0.3);
      bx(M.blackMetal, a1 - fw / 2, sill, bFrame, fw, Hh, 0.3);
      bx(M.blackMetal, (a0 + a1) / 2, head - fw, bFrame, W, fw, 0.3);
      bx(M.blackMetal, (a0 + a1) / 2, 0, bFrame, W, 0.05, 0.3);
      continue;
    }
    // frame
    bx(M.blackMetal, a0 + fw / 2, sill, bFrame, fw, Hh, fd);
    bx(M.blackMetal, a1 - fw / 2, sill, bFrame, fw, Hh, fd);
    bx(M.blackMetal, (a0 + a1) / 2, head - fw, bFrame, W, fw, fd);
    bx(M.blackMetal, (a0 + a1) / 2, sill, bFrame, W, fw, fd);
    const panes = o.kind === 'vent' ? 1 : Math.max(2, Math.round(W / 2.8));
    for (let i = 1; i < panes; i++) bx(M.blackMetal, a0 + (W * i) / panes, sill, bFrame, 0.1, Hh, fd);
    if (o.kind === 'french') bx(M.blackMetal, (a0 + a1) / 2, sill + 3.2, bFrame, W, 0.08, fd);
    // glass
    const gm = o.kind === 'vent' ? M.glassFrost : M.glass;
    const g = new THREE.PlaneGeometry(W - 2 * fw, Hh - 2 * fw);
    const mtx = new THREE.Matrix4();
    const pc = P((a0 + a1) / 2, sill + Hh / 2, bFrame);
    if (along === 'x') mtx.makeTranslation(pc[0], pc[1], pc[2]);
    else { mtx.makeRotationY(Math.PI / 2); mtx.setPosition(pc[0], pc[1], pc[2]); }
    batch.add(g, gm, mtx);
    if (o.kind === 'vent') {
      for (let k = 1; k < 5; k++) bx(M.glassFrost, (a0 + a1) / 2, sill + Hh * k / 5, bFrame + inSign * 0.05, W - 0.3, 0.04, 0.12);
    }
    // interior marble sill board
    if (sill > 0.1) {
      const depth = Math.abs(bIn - bFrame) + 0.12;
      bx(M.counter, (a0 + a1) / 2, sill - 0.06, (bFrame + bIn + inSign * 0.12) / 2, W + 0.4, 0.06, depth);
    }
    // collider for French window glass (sill 0)
    if (o.kind === 'french') {
      const c = along === 'x' ? aabbCol(a0, a1, bFrame - 0.1, bFrame + 0.1, 0, 7, 'glass') : aabbCol(bFrame - 0.1, bFrame + 0.1, a0, a1, 0, 7, 'glass');
      // Juliet railing outside
      const bOut = outsideAtB0 ? b0 - 0.25 : b1 + 0.25;
      for (const y of [0.5, 1.6, 2.6, 3.5]) bx(M.blackMetal, (a0 + a1) / 2, y, bOut, W + 0.3, 0.06, 0.06);
      for (let i = 0; i <= 6; i++) bx(M.blackMetal, a0 - 0.15 + (W + 0.3) * i / 6, 0, bOut, 0.06, 3.55, 0.06);
      // small ledge
      bx(M.counter, (a0 + a1) / 2, -0.25, outsideAtB0 ? b0 - 0.2 : b1 + 0.2, W + 0.6, 0.25, 0.45);
    }
  }
}

// ---------------- roof, slab, stairwell enclosure, building below ----------------
export const GROUND_Y = -34;
export function buildShell(mainBatch, ceilBatch, upperBatch, extBatch, belowBatch = extBatch) {
  // roof slab (bottom slightly above the ceiling planes to avoid z-fighting)
  for (const r of ROOF_RECTS) {
    let [x0, x1, z0, z1] = r;
    if (x0 === 51.667) x0 = 51.7;
    if (x1 === 43.542) x1 = 43.5;
    slabBox(ceilBatch, M.pExt, M.ceiling, x0, x1, z0, z1, H + 0.01, H + SLAB);
  }
  // upper landing finish + its edge
  hface(upperBatch, M.granite, 43.542, 51.667, 9.125, 13.25, H + SLAB + 0.004, true);
  // stairwell enclosure walls up to the next floor
  const top = H + SLAB + H;
  const wallsUp = [
    [42.792, 43.542, 0, 14.0], [51.667, 52.417, 0, 10.0], [51.667, 52.417, 13.0, 14.0],
    [42.792, 52.417, 0, 0.375], [43.542, 51.667, 13.25, 14.0],
  ];
  for (const w of wallsUp) solidBox(upperBatch, M.pCommon, w[0], w[1], H, top, w[2], w[3]);
  // door opening header on the right wall
  solidBox(upperBatch, M.pCommon, 51.667, 52.417, H + SLAB + 7, top, 10.0, 13.0);
  solidBox(upperBatch, M.pCommon, 51.667, 52.417, H, H + SLAB, 10.0, 13.0);
  // window in the stairwell top wall: cut by a glass panel (visual)
  slabBox(upperBatch, M.pExt, M.ceiling, 42.792, 52.417, 0, 14.0, top, top + SLAB);
  aabbCol(42.792, 43.542, 0, 14.0, 10, 40, 'wall');
  aabbCol(51.667, 52.417, 0, 14.0, 10, 40, 'wall');
  aabbCol(43.542, 51.667, 13.25, 14.0, 10, 40, 'wall');
  // closed terrace door on upper landing
  const prevB = ctx.batch; ctx.batch = upperBatch;
  at(51.62, 11.5, -Math.PI / 2, () => {
    box(M.teak, 3.0, 7.0, 0.15, 0, H + SLAB, 0);
    box(M.brass, 0.4, 0.06, 0.08, 1.0, H + SLAB + 3.3, 0.12);
  });
  ctx.batch = prevB;
  // stairwell light
  downlight(upperBatch, 47.6, 5.0, top - 0.01);
  // floor slab under the flat
  for (const f of FOOTPRINT) slabBox(extBatch, M.pExt, M.pExt, f[0], f[1], f[2], f[3], -SLAB, -0.012);
  // balcony slab edge extends to the railing line
  // building below (several floors, facade texture)
  solidBox(belowBatch, M.building, 0.3, 75.9, GROUND_Y, -SLAB, 0.3, 30.5);
  solidBox(belowBatch, M.building, 66.75, 78.0, GROUND_Y, -SLAB, 19.0, 30.5);
}

function slabBox(batch, topMat, botMat, x0, x1, z0, z1, y0, y1) {
  hface(batch, topMat, x0, x1, z0, z1, y1, true);
  hface(batch, botMat, x0, x1, z0, z1, y0, false);
  vface(batch, topMat, 'x', x0, z0, z1, y0, y1, -1);
  vface(batch, topMat, 'x', x1, z0, z1, y0, y1, 1);
  vface(batch, topMat, 'z', z0, x0, x1, y0, y1, -1);
  vface(batch, topMat, 'z', z1, x0, x1, y0, y1, 1);
}
function solidBox(batch, mat, x0, x1, y0, y1, z0, z1) {
  slabBox(batch, mat, mat, x0, x1, z0, z1, y0, y1);
}
export { solidBox, slabBox, vface };
