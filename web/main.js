import * as THREE from 'three';
import { ROOMS, ROOM_BY_ID, DOORS, WALLS, roomSize, roomAt, inRect, H, STAIR } from './plan.js';
import { initMaterials, M } from './materials.js';
import { Batch, ctx } from './geom.js';
import { buildWalls, buildFloorsCeilings, buildDoorFrames, buildWindows, buildShell, OPENINGS, axisOf } from './architecture.js';
import { buildStair, heightAt } from './stair.js';
import { buildRooms } from './rooms.js';
import { makeRoomDoor, makeBalconySlider, makeShutters, makeInfoItem, ITEMS, PICKABLES, DOOR_COLLIDERS, updateItems } from './interact.js';
import { Environment, buildOutside, istDate } from './env.js';
import { Player, EYE, RADIUS } from './player.js';
import { VIEWS, VIEW_BY_ID, TOUR } from './views.js';
import { IS_MOBILE } from './textures.js';
import { LAMPS } from './pieces.js';

const $ = (id) => document.getElementById(id);
const S = { mode: 'boot', errors: [], locked: false, pointer: { x: 0, y: 0, inside: false }, hoverItem: null, room: null, frame: 0, uiHidden: false };
window.addEventListener('error', (e) => report(e.message || String(e)));
window.addEventListener('unhandledrejection', (e) => report((e.reason && e.reason.message) || String(e.reason)));
function report(msg) { S.errors.push(String(msg)); console.error('[walkthrough]', msg); }
let toastTimer = 0;
function toast(msg, ms = 2600) { const t = $('toast'); if (!t) return; t.textContent = msg; t.style.display = 'block'; clearTimeout(toastTimer); toastTimer = setTimeout(() => (t.style.display = 'none'), ms); }
const tick = (msg, p) => { $('loadBar').style.width = p + '%'; $('loadMsg').textContent = msg; return new Promise((r) => setTimeout(r, 16)); };
const lerp = (a, b, t) => a + (b - a) * t;
const ease = (t) => t * t * (3 - 2 * t);

let renderer, scene, camera, env, player, batches = {}, outside, hfov = 80;
const raycaster = new THREE.Raycaster();

async function boot() {
  if (IS_MOBILE) document.body.classList.add('mobile');
  const canvas = $('c');
  try {
    renderer = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance', preserveDrawingBuffer: /shot/.test(location.hash) });
  } catch (e) {
    $('loading').style.display = 'none';
    $('err').style.display = 'block';
    $('err').textContent = 'This browser cannot show 3D (WebGL is off or unsupported). Try Chrome, Edge, Safari or Firefox with hardware acceleration on.';
    return;
  }
  S.maxPR = Math.min(window.devicePixelRatio || 1, IS_MOBILE ? 1.5 : 2);
  S.pr = S.maxPR;
  renderer.setPixelRatio(S.pr);
  renderer.setSize(innerWidth, innerHeight, false);
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = IS_MOBILE ? THREE.PCFShadowMap : THREE.PCFSoftShadowMap;
  renderer.shadowMap.autoUpdate = false;
  scene = new THREE.Scene();
  scene.background = new THREE.Color(0x1d1915);
  camera = new THREE.PerspectiveCamera(50, innerWidth / innerHeight, 0.12, 7000);

  await tick('Preparing marble, wood and fabric…', 8);
  initMaterials(renderer);
  await tick('Raising walls from the floor plan…', 26);
  const main = new Batch('main'), ceil = new Batch('ceil'), upper = new Batch('upper'), ext = new Batch('ext'), below = new Batch('below');
  batches = { main, ceil, upper, ext, below };
  const dyn = new THREE.Group(); dyn.name = 'interactive'; scene.add(dyn);
  ctx.batch = main; ctx.ceilBatch = ceil; ctx.capBatch = main; ctx.upperBatch = upper; ctx.dynParent = dyn; ctx.blobs = M.blob;
  buildWalls(main);
  buildFloorsCeilings(main, ceil);
  buildDoorFrames(main);
  buildWindows(main);
  buildShell(main, ceil, upper, ext, below);
  await tick('Laying the stair…', 38);
  buildStair();
  await tick('Furnishing every room…', 50);
  buildRooms(ceil);
  await tick('Hanging doors…', 66);
  for (const d of DOORS) makeRoomDoor(d, dyn);
  makeBalconySlider(dyn);
  makeShutters(dyn);
  // closed upper door (not part of this home)
  const updoor = new THREE.Mesh(new THREE.BoxGeometry(0.2, 7, 3), new THREE.MeshBasicMaterial({ visible: false }));
  updoor.position.set(51.6, H + 0.42 + 3.5, 11.5); dyn.add(updoor);
  const info = makeInfoItem(updoor, 'Door to the upper floor', 'This stair is shared — the floor above is not part of this home.');
  info.onInfo = (m) => toast(m, 3500);
  await tick('Merging geometry for smooth walking…', 76);
  for (const b of Object.values(batches)) scene.add(b.build());
  await tick('Placing the sun over Patna…', 86);
  env = new Environment(scene, renderer);
  outside = new THREE.Group(); scene.add(outside);
  buildOutside(outside);
  env.windows = OPENINGS.filter((o) => ['window', 'french', 'slide'].includes(o.kind)).map((o) => {
    const [x0, x1, z0, z1] = o.rect, cx = (x0 + x1) / 2, cz = (z0 + z1) / 2;
    const indoor = (x, z) => { const r = roomAt(x, z); return r && !r.outdoor; };
    let nx = 0, nz = 0;
    if (o.axis === 'x') nz = indoor(cx, z1 + 1) ? 1 : -1; else nx = indoor(x1 + 1, cz) ? 1 : -1;
    const sill = o.op[2], head = o.op[3];
    const pos = new THREE.Vector3(cx + nx * 2.6, (sill + head) / 2 + 0.6, cz + nz * 2.6);
    const r = roomAt(pos.x, pos.z);
    return { pos, power: ((o.axis === 'x' ? x1 - x0 : z1 - z0) * (head - sill)) / 30, color: 0xfff0dc, room: r && r.id };
  });
  player = new Player(camera, ctx.colliders, DOOR_COLLIDERS);
  setupUI();
  setTimeNow();
  resize();
  await tick('Almost there…', 96);
  // warm-up render (compiles shaders)
  player.setPose(45.04, 10.95, Math.PI, -0.04);
  setFov(80);
  renderer.shadowMap.needsUpdate = true;
  renderer.compile(scene, camera);
  renderer.render(scene, camera);
  $('loading').style.display = 'none';
  S.mode = 'start';
  const hp = parseHash();
  if (hp.view || hp.doll || hp.selftest || hp.tour || hp.walk) {
    enterHome(true);
    if (hp.t) setTime(+hp.t);
    if (hp.lamps) setLamps(hp.lamps);
    if (hp.view) gotoView(hp.view, true);
    if (hp.doll) enterDoll();
    if (hp.tour) startTour();
    if (hp.ui === '0') setUiHidden(true);
  } else {
    showWelcome();
  }
  window.WT.ready = true;
  requestAnimationFrame(frame);
}

function showWelcome() {
  const v = VIEW_BY_ID.living;
  player.setPose(v.pos[0], v.pos[1], v.yaw, v.pitch);
  camera.position.y = v.y;
  setFov(v.fov);
  S.mode = 'start'; S.welcomeT = 0;
  $('start').style.display = 'flex';
}
function startWalk() {
  enterHome();
  player.setPose(45.04, 10.95, Math.PI, -0.04);
  S.viewLock = false;
  setFov(80);
  updateRoomHud(true);
}
function openContact() {
  if (document.pointerLockElement) document.exitPointerLock();
  $('contact').classList.add('open');
  S.walkHold = S.walkBack = false; S.recompute && S.recompute();
}
function closeContact() { $('contact').classList.remove('open'); }
function parseHash() {
  const o = {};
  location.hash.replace(/^#/, '').split('&').forEach((kv) => { if (!kv) return; const [k, v] = kv.split('='); o[k] = v === undefined ? '1' : decodeURIComponent(v); });
  return o;
}

// ------------------------------------------------------------------ camera / fov
function setFov(h) {
  hfov = h;
  const a = camera.aspect;
  let v = 2 * Math.atan(Math.tan((h * Math.PI) / 360) / a) * 180 / Math.PI;
  camera.fov = Math.max(34, Math.min(a < 1 ? 86 : 100, v));
  camera.updateProjectionMatrix();
}
function resize() {
  renderer.setSize(innerWidth, innerHeight, false);
  camera.aspect = innerWidth / innerHeight;
  setFov(hfov);
  drawMinimapStatic();
}
window.addEventListener('resize', () => renderer && resize());

// ------------------------------------------------------------------ modes
function enterHome(skipFade) {
  $('start').style.display = 'none';
  $('hud').style.display = 'block';
  S.mode = 'walk';
  document.body.classList.remove('doll', 'touring');
  setDollVisible(false);
  if (!skipFade) toast(IS_MOBILE ? 'Drag to look around · tap the door to open it · hold ▲ to walk' : 'Click the main door to open it, then walk with W A S D (drag to look around).', 6000);
}
function gotoView(id, instant) {
  const v = VIEW_BY_ID[id];
  if (!v) return;
  if (S.mode === 'doll') exitDoll(true);
  if (S.mode === 'tour') stopTour(true);
  S.mode = 'walk';
  const go = () => {
    player.setPose(v.pos[0], v.pos[1], v.yaw, v.pitch);
    camera.position.y = v.y + player.smooth;
    S.viewLock = true;
    setFov(v.fov);
    if (v.open) for (const it of ITEMS) if (it.label === 'storage shutters') it.set(true);
    S.room = null;
    updateRoomHud(true);
    env.updatePool(camera.position, v.room, true);
  };
  if (instant) go(); else fadeThen(go);
}
function fadeThen(fn) {
  const f = $('fade');
  f.style.opacity = 1;
  setTimeout(() => { fn(); setTimeout(() => (f.style.opacity = 0), 60); }, 430);
}

// ------------------------------------------------------------------ time of day
function istNow() {
  const now = new Date(Date.now() + 5.5 * 3600000);
  return { y: now.getUTCFullYear(), m: now.getUTCMonth(), d: now.getUTCDate(), h: now.getUTCHours() + now.getUTCMinutes() / 60 };
}
function setTimeNow() {
  const n = istNow();
  S.date = { y: n.y, m: n.m, d: n.d };
  $('date').value = `${n.y}-${String(n.m + 1).padStart(2, '0')}-${String(n.d).padStart(2, '0')}`;
  setTime(n.h);
}
function setTime(h) {
  h = Math.max(0, Math.min(24, h));
  S.hour = h;
  $('time').value = h;
  const tot = Math.round(h * 60), hh = Math.floor(tot / 60) % 24, mm = tot % 60;
  const H12 = ((hh + 11) % 12) + 1;
  $('timeLabel').textContent = `${H12}:${String(mm).padStart(2, '0')} ${hh < 12 ? 'AM' : 'PM'}`;
  env.setTime(istDate(S.date.y, S.date.m, S.date.d, h));
  renderer.shadowMap.needsUpdate = true;
  updateLampBtn();
}
function setLamps(mode) { env.setLampMode(mode); updateLampBtn(); env.updatePool(camera.position, S.room && S.room.id, true); }
function updateLampBtn() {
  const m = env.lampMode;
  $('btnLamps').textContent = m === 'auto' ? (env.lampLevel > 0.5 ? '💡 Auto (on)' : '💡 Auto') : m === 'on' ? '💡 On' : '💡 Off';
}

// ------------------------------------------------------------------ dollhouse
const doll = { theta: -0.5, phi: 0.6, radius: 82, target: new THREE.Vector3(38.5, 0, 15), auto: false, drag: null, pinch: null };
const clipPlane = new THREE.Plane(new THREE.Vector3(0, -1, 0), H + 0.05);
function setDollVisible(on) {
  batches.ceil.group.visible = !on;
  batches.upper.group.visible = !on;
  batches.below.group.visible = !on;
  outside.visible = !on;
  env.sky.visible = !on;
  renderer.clippingPlanes = on ? [clipPlane] : [];
  renderer.shadowMap.needsUpdate = true;
  $('labels').style.display = on ? 'block' : 'none';
}
function enterDoll(auto = false) {
  if (S.mode === 'tour' && !auto) stopTour(true);
  S.mode = 'doll';
  doll.auto = auto;
  document.body.classList.add('doll');
  $('dollHint').style.display = 'flex';
  $('dollText').textContent = auto ? 'Dollhouse view — the whole home, roof off' : (IS_MOBILE ? 'Drag to rotate · pinch to zoom · tap a room to walk in' : 'Drag to rotate · scroll to zoom · click a room to walk in');
  setDollVisible(true);
  setFov(60);
  buildLabels();
  updateRoomHud(true);
  if (document.pointerLockElement) document.exitPointerLock();
}
function exitDoll(silent) {
  document.body.classList.remove('doll');
  $('dollHint').style.display = 'none';
  setDollVisible(false);
  S.mode = 'walk';
  setFov(80);
  if (!silent) player.applyCamera();
}
function dollCamera(dt) {
  if (doll.auto) doll.theta += dt * 0.12;
  const r = doll.radius, p = doll.phi, t = doll.theta;
  camera.position.set(doll.target.x + r * Math.sin(p) * Math.sin(t), r * Math.cos(p), doll.target.z + r * Math.sin(p) * Math.cos(t));
  camera.lookAt(doll.target);
  placeLabels();
}
let labelEls = [];
function buildLabels() {
  const box = $('labels');
  if (labelEls.length) return;
  for (const r of ROOMS) {
    const el = document.createElement('div');
    el.className = 'lbl';
    el.innerHTML = `${r.name}<small>${roomSize(r)}</small>`;
    el.addEventListener('click', () => { exitDoll(true); gotoView(VIEWS.find((v) => v.room === r.id)?.id || 'living'); });
    box.appendChild(el);
    const rc = r.rects[0];
    labelEls.push({ el, p: new THREE.Vector3((rc[0] + rc[1]) / 2, 1.5, (rc[2] + rc[3]) / 2) });
  }
}
const _v = new THREE.Vector3();
function placeLabels() {
  for (const L of labelEls) {
    _v.copy(L.p).project(camera);
    if (_v.z > 1) { L.el.style.display = 'none'; continue; }
    L.el.style.display = 'block';
    L.el.style.left = ((_v.x + 1) / 2) * innerWidth + 'px';
    L.el.style.top = ((1 - _v.y) / 2) * innerHeight + 'px';
  }
}

// ------------------------------------------------------------------ tour
const tour = { i: -1, t: 0, A: null, B: null, dur: 6.5 };
function startTour() {
  if (S.mode === 'doll') exitDoll(true);
  S.mode = 'tour';
  document.body.classList.add('touring');
  $('tourContact').classList.add('hidden');
  $('tourStop').textContent = 'Stop tour';
  if (document.pointerLockElement) document.exitPointerLock();
  tour.i = -1;
  nextTourStep();
}
function poseOf(v, k = 0) {
  const fwd = 1.4 * k, yaw = v.yaw + 0.16 * k;
  return { x: v.pos[0] - Math.sin(v.yaw) * fwd, z: v.pos[1] - Math.cos(v.yaw) * fwd, y: v.y, yaw, pitch: v.pitch, fov: v.fov };
}
function nextTourStep() {
  tour.i++;
  if (tour.i >= TOUR.length) {
    fadeThen(() => {
      $('tourCap').style.display = 'block';
      $('tourName').textContent = 'Dollhouse view';
      $('tourSize').textContent = 'The whole home, roof off · 78\'-4" × 29\'-4" overall';
      $('tourProg').firstChild.style.width = '100%';
      $('tourContact').classList.remove('hidden');
      $('tourStop').textContent = 'Close';
      document.body.classList.remove('touring');
      enterDoll(true);
      setTimeout(() => { if (S.mode === 'doll') $('tourCap').style.display = 'none'; }, 15000);
    });
    return;
  }
  const v = VIEW_BY_ID[TOUR[tour.i]];
  fadeThen(() => {
    tour.A = poseOf(v, 0); tour.B = poseOf(v, 1); tour.t = 0;
    const r = ROOM_BY_ID[v.room];
    $('tourCap').style.display = 'block';
    $('tourName').textContent = r.name;
    $('tourSize').textContent = roomSize(r) + (r.note ? ` · ${r.note}` : '');
    $('tourProg').firstChild.style.width = ((tour.i + 1) / (TOUR.length + 1)) * 100 + '%';
    if (v.open) for (const it of ITEMS) if (it.label === 'storage shutters') it.set(true);
    player.setPose(v.pos[0], v.pos[1], v.yaw, v.pitch);
    S.room = null; S.tourRoom = r.id;
  });
}
function tourUpdate(dt) {
  if (!tour.A) return;
  tour.t += dt;
  const k = ease(Math.min(1, tour.t / tour.dur));
  const A = tour.A, B = tour.B;
  camera.position.set(lerp(A.x, B.x, k), lerp(A.y, B.y, k), lerp(A.z, B.z, k));
  camera.rotation.set(lerp(A.pitch, B.pitch, k), lerp(A.yaw, B.yaw, k), 0, 'YXZ');
  setFov(A.fov);
  if (tour.t > tour.dur && !tour.waiting) { tour.waiting = true; nextTourStep(); setTimeout(() => (tour.waiting = false), 500); }
}
function stopTour(silent) {
  document.body.classList.remove('touring');
  $('tourCap').style.display = 'none';
  if (S.mode === 'doll') return;
  tour.A = null;
  if (S.mode === 'tour') S.mode = 'walk';
  if (!silent) { player.applyCamera(); setFov(80); }
}

// ------------------------------------------------------------------ picking
function pickAt(ndcX, ndcY) {
  raycaster.setFromCamera({ x: ndcX, y: ndcY }, camera);
  raycaster.far = 11;
  const hits = raycaster.intersectObjects(PICKABLES, false);
  for (const h of hits) {
    if (!h.object.visible) continue;
    const it = h.object.userData.item;
    if (!it) continue;
    if (occluded(camera.position, h.point)) return null;
    return it;
  }
  return null;
}
function occluded(a, b) {
  const dx = b.x - a.x, dz = b.z - a.z, L = Math.hypot(dx, dz);
  const n = Math.floor((L - 0.45) / 0.25);
  for (let i = 1; i <= n; i++) {
    const t = (i * 0.25) / L, x = a.x + dx * t, z = a.z + dz * t, y = a.y + (b.y - a.y) * t;
    for (const c of player.near(x, z)) {
      if (c.tag !== 'wall' || y < c.y0 || y > c.y1) continue;
      const ex = x - c.cx, ez = z - c.cz;
      if (Math.abs(ex * c.ux + ez * c.uz) < c.hx && Math.abs(ex * c.vx + ez * c.vz) < c.hz) return true;
    }
  }
  return false;
}
function interact(ndcX, ndcY) {
  const it = pickAt(ndcX, ndcY);
  if (it) { it.toggle(); S.hoverItem = null; return true; }
  return false;
}
function updateHover() {
  if (S.mode !== 'walk' || IS_MOBILE) { $('hint').style.display = 'none'; return; }
  let it = null;
  if (S.locked) it = pickAt(0, 0);
  else if (S.pointer.inside && !S.drag) it = pickAt((S.pointer.x / innerWidth) * 2 - 1, -(S.pointer.y / innerHeight) * 2 + 1);
  S.hoverItem = it;
  const h = $('hint');
  if (it) {
    h.textContent = (S.locked ? 'Click: ' : '') + it.hint();
    h.style.display = 'block';
    if (!S.locked) { h.style.left = S.pointer.x + 'px'; h.style.top = S.pointer.y + 24 + 'px'; } else { h.style.left = '50%'; h.style.top = 'calc(50% + 26px)'; }
    $('c').style.cursor = 'pointer';
  } else {
    $('c').style.cursor = S.drag ? 'grabbing' : 'grab';
    // closed door right in front?
    const msg = nearClosedDoor();
    if (msg) { h.textContent = msg; h.style.display = 'block'; h.style.left = '50%'; h.style.top = 'calc(50% + 40px)'; }
    else h.style.display = 'none';
  }
}
function nearClosedDoor() {
  for (const it of ITEMS) {
    if (it.kind !== 'door' || it.isOpen || !it.center) continue;
    const dx = it.center.x - player.pos.x, dz = it.center.z - player.pos.z;
    const d = Math.hypot(dx, dz);
    if (d > 3.2 || Math.abs(player.feet) > 1) continue;
    const fx = -Math.sin(player.yaw), fz = -Math.cos(player.yaw);
    if ((dx * fx + dz * fz) / d > 0.55) return (IS_MOBILE ? 'Tap' : 'Click') + ' the door to open it';
  }
  return null;
}

// ------------------------------------------------------------------ minimap
const MM = { x0: -2.5, x1: 80.8, z0: -2.6, z1: 34.0 };
let mmStatic = null;
const SHORT = { entry: 'Entry · Stair', living: 'Living', lobby: 'Lobby', kitchen: 'Kitchen · Dining', utility: 'Utility', closet: 'Walk-in', mtoilet: 'Toilet', master: 'Master Bed', ctoilet: 'Toilet', kids: "Kids'", corridor: 'Corridor', niche: 'Store', gtoilet: 'Toilet', guest: 'Guest Bed', gaming: 'Gaming', balcony: 'Balcony' };
function mmXf(cv) {
  const W = cv.width, Hh = cv.height;
  const s = Math.min(W / (MM.x1 - MM.x0), Hh / (MM.z1 - MM.z0));
  const ox = (W - s * (MM.x1 - MM.x0)) / 2, oz = (Hh - s * (MM.z1 - MM.z0)) / 2;
  return { s, X: (x) => ox + (x - MM.x0) * s, Z: (z) => oz + (z - MM.z0) * s, ix: (px) => (px - ox) / s + MM.x0, iz: (py) => (py - oz) / s + MM.z0 };
}
function drawMinimapStatic() {
  const cv = $('minimap');
  if (!cv) return;
  const dpr = Math.min(2, window.devicePixelRatio || 1);
  cv.width = Math.round(cv.clientWidth * dpr) || 330; cv.height = Math.round(cv.clientHeight * dpr) || 150;
  mmStatic = document.createElement('canvas'); mmStatic.width = cv.width; mmStatic.height = cv.height;
  const g = mmStatic.getContext('2d'), T = mmXf(cv);
  g.fillStyle = 'rgba(20,17,14,0.0)'; g.fillRect(0, 0, cv.width, cv.height);
  for (const r of ROOMS) for (const rc of r.rects) { g.fillStyle = r.color; g.globalAlpha = 0.92; g.fillRect(T.X(rc[0]), T.Z(rc[2]), (rc[1] - rc[0]) * T.s, (rc[3] - rc[2]) * T.s); }
  g.globalAlpha = 1;
  g.fillStyle = '#2b241d';
  for (const w of WALLS) g.fillRect(T.X(w[0]), T.Z(w[2]), (w[1] - w[0]) * T.s, (w[3] - w[2]) * T.s);
  for (const o of OPENINGS) {
    const [x0, x1, z0, z1] = o.rect;
    g.fillStyle = o.kind === 'window' || o.kind === 'vent' || o.kind === 'french' ? '#9fd0e6' : '#efe5d4';
    if (o.kind === 'window' || o.kind === 'vent' || o.kind === 'french' || o.kind === 'slide') {
      const ax = o.axis; const pad = 0.3 * ((ax === 'x' ? z1 - z0 : x1 - x0));
      if (ax === 'x') g.fillRect(T.X(x0), T.Z(z0 + pad), (x1 - x0) * T.s, (z1 - z0 - 2 * pad) * T.s); else g.fillRect(T.X(x0 + pad), T.Z(z0), (x1 - x0 - 2 * pad) * T.s, (z1 - z0) * T.s);
    } else g.fillRect(T.X(x0), T.Z(z0), (x1 - x0) * T.s, (z1 - z0) * T.s);
  }
  // stair treads
  g.strokeStyle = 'rgba(60,50,40,0.55)'; g.lineWidth = Math.max(1, T.s * 0.06);
  for (let k = 0; k <= 7; k++) { const z = STAIR.zLand + k * (STAIR.zBot - STAIR.zLand) / 7; g.beginPath(); g.moveTo(T.X(STAIR.x0), T.Z(z)); g.lineTo(T.X(STAIR.x1), T.Z(z)); g.stroke(); }
  // labels
  const fs = Math.max(8, Math.round(T.s * 1.25));
  g.font = `600 ${fs}px -apple-system, Segoe UI, sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle';
  for (const r of ROOMS) {
    const rc = r.rects[0], cx = (rc[0] + rc[1]) / 2, cz = (rc[2] + rc[3]) / 2;
    const w = (rc[1] - rc[0]) * T.s;
    let label = SHORT[r.id] || r.name;
    if (g.measureText(label).width > w * 0.95) { if (w < fs * 3) continue; }
    g.fillStyle = 'rgba(40,30,22,0.9)'; g.fillText(label, T.X(cx), T.Z(cz));
  }
  // north arrow (plan right)
  g.fillStyle = '#f3d9ae'; g.font = `700 ${fs + 1}px sans-serif`; g.textAlign = 'right';
  g.fillText('N →', cv.width - 6, Math.round(fs * 0.9));
}
function drawMinimap() {
  const cv = $('minimap');
  if (!cv || !mmStatic) return;
  const g = cv.getContext('2d'), T = mmXf(cv);
  g.clearRect(0, 0, cv.width, cv.height);
  g.drawImage(mmStatic, 0, 0);
  let x, z, yaw;
  if (S.mode === 'doll') { x = doll.target.x; z = doll.target.z; yaw = Math.atan2(-(doll.target.x - camera.position.x), -(doll.target.z - camera.position.z)); }
  else { x = camera.position.x; z = camera.position.z; yaw = camera.rotation.y; }
  const px = T.X(x), pz = T.Z(z), R = Math.max(26, T.s * 6);
  const fx = -Math.sin(yaw), fz = -Math.cos(yaw);
  const half = (hfov * Math.PI) / 360;
  g.fillStyle = 'rgba(231,192,136,0.33)';
  g.beginPath(); g.moveTo(px, pz);
  const a0 = Math.atan2(fz, fx) - half, a1 = Math.atan2(fz, fx) + half;
  g.arc(px, pz, R, a0, a1); g.closePath(); g.fill();
  g.fillStyle = '#e7a347'; g.strokeStyle = '#fff'; g.lineWidth = Math.max(1.5, T.s * 0.18);
  g.beginPath(); g.arc(px, pz, Math.max(4, T.s * 0.75), 0, Math.PI * 2); g.fill(); g.stroke();
}
function minimapClick(ev) {
  const cv = $('minimap'), rect = cv.getBoundingClientRect();
  const T = mmXf(cv);
  const px = ((ev.clientX - rect.left) / rect.width) * cv.width, py = ((ev.clientY - rect.top) / rect.height) * cv.height;
  const x = T.ix(px), z = T.iz(py);
  const r = roomAt(x, z);
  if (!r) return;
  if (S.mode === 'tour') stopTour(true);
  const go = () => {
    if (S.mode === 'doll') exitDoll(true);
    S.mode = 'walk';
    const yaw = player.yaw;
    player.setPose(x, z, yaw, -0.05, 0);
    player.ensureFree();
    player.applyCamera();
    setFov(80);
    S.viewLock = false;
    updateRoomHud(true);
  };
  fadeThen(go);
}

// ------------------------------------------------------------------ HUD
function updateRoomHud(force) {
  let r;
  if (S.mode === 'tour') r = ROOM_BY_ID[S.tourRoom];
  else if (S.mode === 'doll') r = null;
  else r = player.room();
  if (!force && r && S.room && r.id === S.room.id) return;
  if (!r && !force) return;
  S.room = r;
  $('roomName').textContent = r ? r.name : S.mode === 'doll' ? 'Dollhouse view' : '—';
  $('roomSize').textContent = r ? (r.rects ? roomSize(r) + (r.note ? ' · ' + r.note : '') : 'shared stair, outside the home') : S.mode === 'doll' ? 'roof off · 16 spaces' : '';
}
function setUiHidden(h) { S.uiHidden = h; document.body.classList.toggle('noui', h); }

// ------------------------------------------------------------------ input
function setupUI() {
  const cv = $('c');
  const jump = $('jump');
  for (const v of VIEWS) { const o = document.createElement('option'); o.value = v.id; o.textContent = ROOM_BY_ID[v.room].name + (v.id === 'niche' ? '' : ''); jump.appendChild(o); }
  jump.addEventListener('change', () => { if (jump.value) gotoView(jump.value); jump.value = ''; jump.blur(); closeMenu(); });
  $('btnEnter').onclick = () => { fadeThen(startWalk); cv.focus(); };
  $('btnStartTour').onclick = () => { enterHome(true); startTour(); };
  $('btnStartDoll').onclick = () => { enterHome(true); enterDoll(); };
  for (const id of ['btnContactW', 'btnContact', 'tourContact']) $(id).addEventListener('click', () => { closeMenu(); openContact(); });
  $('contactClose').onclick = closeContact;
  $('contact').addEventListener('click', (e) => { if (e.target.id === 'contact') closeContact(); });
  $('btnTour').onclick = () => { closeMenu(); S.mode === 'tour' ? stopTour() : startTour(); };
  $('btnDoll').onclick = () => { closeMenu(); S.mode === 'doll' ? exitDoll() : enterDoll(); };
  $('dollExit').onclick = () => { $('tourCap').style.display = 'none'; exitDoll(); };
  $('tourStop').onclick = () => stopTour();
  $('time').addEventListener('input', (e) => setTime(+e.target.value));
  $('btnNow').onclick = () => setTimeNow();
  $('date').addEventListener('change', (e) => { const [y, m, d] = e.target.value.split('-').map(Number); if (y) { S.date = { y, m: m - 1, d }; setTime(S.hour); } });
  $('btnLamps').onclick = () => setLamps(env.lampMode === 'auto' ? 'on' : env.lampMode === 'on' ? 'off' : 'auto');
  $('btnHide').onclick = () => setUiHidden(true);
  $('showUi').onclick = () => setUiHidden(false);
  $('btnHelp').onclick = () => { $('help').style.display = 'block'; closeMenu(); };
  $('helpClose').onclick = () => ($('help').style.display = 'none');
  $('mmBtn').onclick = () => { $('mmWrap').classList.toggle('big'); setTimeout(drawMinimapStatic, 0); };
  $('minimap').addEventListener('click', minimapClick);
  $('menuBtn').onclick = () => $('toolbar').classList.toggle('open');
  function closeMenu() { $('toolbar').classList.remove('open'); }
  $('btnLook').onclick = () => { if (!IS_MOBILE) cv.requestPointerLock?.(); };
  document.addEventListener('pointerlockchange', () => {
    S.locked = document.pointerLockElement === cv;
    $('crosshair').style.display = S.locked ? 'block' : 'none';
    $('btnLook').classList.toggle('on', S.locked);
  });
  // keyboard
  const K = {};
  const recompute = () => {
    const i = player.input;
    i.f = (K.KeyW || K.ArrowUp ? 1 : 0) - (K.KeyS || K.ArrowDown ? 1 : 0) + (S.walkHold ? 1 : 0) - (S.walkBack ? 1 : 0);
    i.s = (K.KeyD || K.ArrowRight ? 1 : 0) - (K.KeyA || K.ArrowLeft ? 1 : 0);
    i.turn = (K.KeyQ ? 1 : 0) - (K.KeyE ? 1 : 0);
    i.run = !!(K.ShiftLeft || K.ShiftRight);
    if (S.viewLock && (i.f || i.s)) { S.viewLock = false; player.ensureFree(); setFov(80); }
  };
  window.addEventListener('keydown', (e) => {
    if (e.target && (e.target.tagName === 'INPUT' || e.target.tagName === 'SELECT')) return;
    if (e.code === 'KeyH') { setUiHidden(!S.uiHidden); return; }
    if (e.code === 'Escape') { $('help').style.display = 'none'; closeContact(); if (S.mode === 'tour') stopTour(); }
    if (S.mode !== 'walk') return;
    if (e.code.startsWith('Arrow') || e.code === 'Space') e.preventDefault();
    K[e.code] = true; recompute();
  });
  window.addEventListener('keyup', (e) => { K[e.code] = false; recompute(); });
  window.addEventListener('blur', () => { for (const k in K) K[k] = false; S.walkHold = false; recompute(); });
  S.recompute = recompute;
  // pointer on canvas
  const ptrs = new Map();
  cv.addEventListener('pointerdown', (e) => {
    cv.focus();
    ptrs.set(e.pointerId, { x: e.clientX, y: e.clientY, sx: e.clientX, sy: e.clientY, t: performance.now() });
    try { cv.setPointerCapture(e.pointerId); } catch (_) { }
    if (ptrs.size === 2 && S.mode === 'doll') { const a = [...ptrs.values()]; doll.pinch = Math.hypot(a[0].x - a[1].x, a[0].y - a[1].y); }
    S.drag = true;
  });
  cv.addEventListener('pointermove', (e) => {
    S.pointer.x = e.clientX; S.pointer.y = e.clientY; S.pointer.inside = true;
    if (S.locked && S.mode === 'walk') {
      player.yaw -= e.movementX * 0.0022; player.pitch -= e.movementY * 0.0022;
      player.pitch = Math.max(-1.35, Math.min(1.35, player.pitch));
      return;
    }
    const p = ptrs.get(e.pointerId);
    if (!p) return;
    const dx = e.clientX - p.x, dy = e.clientY - p.y;
    p.x = e.clientX; p.y = e.clientY;
    if (S.mode === 'doll') {
      if (ptrs.size === 2 && doll.pinch) { const a = [...ptrs.values()]; const d = Math.hypot(a[0].x - a[1].x, a[0].y - a[1].y); doll.radius = Math.max(30, Math.min(230, doll.radius * doll.pinch / d)); doll.pinch = d; return; }
      doll.auto = false;
      doll.theta -= dx * 0.006; doll.phi = Math.max(0.12, Math.min(1.4, doll.phi - dy * 0.005));
    } else if (S.mode === 'walk') {
      const k = e.pointerType === 'touch' ? 0.0055 : 0.0042;
      player.yaw += dx * k; player.pitch += dy * k;
      player.pitch = Math.max(-1.35, Math.min(1.35, player.pitch));
      if (S.viewLock && Math.hypot(p.x - p.sx, p.y - p.sy) > 8) { /* looking keeps the view lock */ }
    }
  });
  const end = (e) => {
    const p = ptrs.get(e.pointerId);
    ptrs.delete(e.pointerId);
    if (ptrs.size < 2) doll.pinch = null;
    S.drag = ptrs.size > 0;
    if (!p) return;
    const moved = Math.hypot(e.clientX - p.sx, e.clientY - p.sy), dt = performance.now() - p.t;
    if (moved < 7 && dt < 500 && e.type === 'pointerup') {
      const nx = (e.clientX / innerWidth) * 2 - 1, ny = -(e.clientY / innerHeight) * 2 + 1;
      if (S.mode === 'walk') { if (S.locked) interact(0, 0); else interact(nx, ny); }
      else if (S.mode === 'doll') dollClick(nx, ny);
    }
  };
  cv.addEventListener('pointerup', end);
  cv.addEventListener('pointercancel', end);
  cv.addEventListener('pointerleave', () => { S.pointer.inside = false; });
  cv.addEventListener('wheel', (e) => { if (S.mode === 'doll') { e.preventDefault(); doll.radius = Math.max(30, Math.min(230, doll.radius * (1 + Math.sign(e.deltaY) * 0.08))); doll.auto = false; } }, { passive: false });
  // hold to walk
  const wb = $('walkBtn');
  const on = (e) => { e.preventDefault(); S.walkHold = true; wb.classList.add('active'); try { wb.setPointerCapture(e.pointerId); } catch (_) { } recompute(); };
  const off = () => { S.walkHold = false; wb.classList.remove('active'); recompute(); };
  wb.addEventListener('pointerdown', on); wb.addEventListener('pointerup', off); wb.addEventListener('pointercancel', off); wb.addEventListener('lostpointercapture', off);
  wb.addEventListener('contextmenu', (e) => e.preventDefault());
  const bb = $('backBtn');
  const bon = (e) => { e.preventDefault(); S.walkBack = true; bb.classList.add('active'); try { bb.setPointerCapture(e.pointerId); } catch (_) { } recompute(); };
  const boff = () => { S.walkBack = false; bb.classList.remove('active'); recompute(); };
  bb.addEventListener('pointerdown', bon); bb.addEventListener('pointerup', boff); bb.addEventListener('pointercancel', boff); bb.addEventListener('lostpointercapture', boff);
  bb.addEventListener('contextmenu', (e) => e.preventDefault());
  if (IS_MOBILE) { $('keysDesktop').style.display = 'none'; $('keysMobile').style.display = 'grid'; }
  drawMinimapStatic();
}
function dollClick(nx, ny) {
  raycaster.setFromCamera({ x: nx, y: ny }, camera);
  const t = -raycaster.ray.origin.y / raycaster.ray.direction.y;
  if (!(t > 0)) return;
  const p = raycaster.ray.origin.clone().addScaledVector(raycaster.ray.direction, t);
  const r = roomAt(p.x, p.z);
  if (!r) return;
  $('tourCap').style.display = 'none';
  const v = VIEWS.find((vv) => vv.room === r.id);
  exitDoll(true);
  if (v) gotoView(v.id);
}

// ------------------------------------------------------------------ main loop
let last = performance.now(), fpsAcc = 0, fpsN = 0, fpsT = 0;
function frame(now) {
  requestAnimationFrame(frame);
  const dt = Math.min(0.1, (now - last) / 1000);
  last = now;
  S.frame++;
  try {
    if (S.mode === 'walk') {
      player.update(dt, !S.viewLock);
      if (S.viewLock) camera.rotation.set(player.pitch, player.yaw, 0, 'YXZ');
      if (S.frame % 3 === 0) updateHover();
    } else if (S.mode === 'start') {
      S.welcomeT += dt;
      camera.rotation.set(player.pitch, player.yaw + 0.07 * Math.sin(S.welcomeT * 0.18), 0, 'YXZ');
    } else if (S.mode === 'tour') tourUpdate(dt);
    else if (S.mode === 'doll') dollCamera(dt);
    updateItems(dt);
    env.follow(camera);
    if (S.frame % 6 === 0) {
      if (S.mode === 'doll') env.poolOverview(dollLamps());
      else env.updatePool(camera.position, (S.mode === 'tour' ? S.tourRoom : S.room && S.room.id));
    }
    if (S.frame % 10 === 0) updateRoomHud(false);
    if (S.frame % 2 === 0 && !S.uiHidden) drawMinimap();
    // adaptive resolution (before rendering, so a resize never shows a blank frame)
    fpsAcc += dt; fpsN++; fpsT += dt;
    if (fpsT > 2.5) {
      const avg = fpsAcc / fpsN;
      S.fps = 1 / avg;
      if (avg > 1 / 32 && S.pr > 0.75) { S.pr = Math.max(0.75, S.pr - 0.25); renderer.setPixelRatio(S.pr); resize(); }
      else if (avg < 1 / 57 && S.pr < S.maxPR) { S.pr = Math.min(S.maxPR, S.pr + 0.25); renderer.setPixelRatio(S.pr); resize(); }
      fpsAcc = 0; fpsN = 0; fpsT = 0;
    }
    renderer.render(scene, camera);
  } catch (e) { if (!S.loopErr) { S.loopErr = true; report(e.message); console.error(e); } }
}
let _dollLamps = null;
function dollLamps() {
  if (_dollLamps) return _dollLamps;
  const by = new Map();
  for (const l of LAMPS) if (!by.has(l.room) && l.pos.y < 10) by.set(l.room, l);
  const order = ['living', 'kitchen', 'master', 'guest', 'kids', 'gaming', 'closet', 'corridor'];
  _dollLamps = order.map((r) => by.get(r)).filter(Boolean);
  return _dollLamps;
}

// ------------------------------------------------------------------ test API / self-test
window.WT = {
  ready: false,
  get errors() { return S.errors; },
  gotoView: (id) => gotoView(id, true),
  setTime: (h) => setTime(h),
  setLamps: (m) => setLamps(m),
  dollhouse: (on = true) => (on ? enterDoll() : exitDoll()),
  hideUI: (h = true) => setUiHidden(h),
  enter: () => enterHome(true),
  info: () => ({ mode: S.mode, room: S.room && S.room.id, pos: player && player.pos.toArray(), yaw: player && player.yaw, feet: player && player.feet, hover: S.hoverItem && S.hoverItem.label, fps: S.fps, pr: S.pr, calls: renderer.info.render.calls, tris: renderer.info.render.triangles, items: ITEMS.length, colliders: ctx.colliders.length, lamps: LAMPS.length }),
  openAll: (open = true) => ITEMS.forEach((it) => it.kind === 'door' || it.kind === 'slider' ? it.snap(open) : null),
  render: () => renderer.render(scene, camera),
  selfTest,
  tourDur: (s) => (tour.dur = s),
  contact: (o = true) => (o ? openContact() : closeContact()),
  pose: (x, z, yaw = 0) => { if (S.mode === 'doll') exitDoll(true); S.mode = 'walk'; player.setPose(x, z, yaw); S.viewLock = false; setFov(80); },
  doorCenter: (id) => { const it = id === 'D11' ? ITEMS.find((x) => x.kind === 'slider') : ITEMS.find((x) => x.door && x.door.id === id); return it ? { x: it.center.x, z: it.center.z, open: it.isOpen } : null; },
};

function selfTest({ randomSeconds = 300 } = {}) {
  const out = { route: [], fails: [], visited: new Set(), random: null };
  const sim = (sec, fn) => { const dt = 1 / 60; for (let i = 0; i < sec * 60; i++) { fn && fn(i * dt); updateItems(dt); player.update(dt, false); } };
  const openDoor = (id, open = true) => { if (open === true) { const ex = ITEMS.find((x) => x.door && x.door.id === id); if (ex && ex.isOpen) return; } const it = ITEMS.find((x) => x.door && x.door.id === id) || (id === 'D11' ? ITEMS.find((x) => x.kind === 'slider') : null); if (it) { it.set(open); sim(1.2); } else out.fails.push('no door ' + id); };
  const walkTo = (x, z, label) => {
    let t = 0, best = Infinity, stall = 0;
    while (t < 25) {
      const dx = x - player.pos.x, dz = z - player.pos.z, d = Math.hypot(dx, dz);
      const r = player.room(); if (r) out.visited.add(r.id);
      if (d < 0.35) { player.input.f = 0; out.route.push(label || `${x},${z}`); return true; }
      player.yaw = Math.atan2(-dx, -dz);
      player.input.f = Math.min(1, d / 1.2 + 0.25); player.input.s = 0;
      sim(1 / 60 * 6);
      t += 0.1;
      if (d < best - 0.05) { best = d; stall = 0; } else if (++stall > 30) break;
    }
    player.input.f = 0;
    out.fails.push(`stuck going to ${label || ''} (${x},${z}) at (${player.pos.x.toFixed(2)},${player.pos.z.toFixed(2)}) feet ${player.feet.toFixed(2)}`);
    return false;
  };
  const W = (pts) => { for (const p of pts) { if (typeof p === 'string') openDoor(p); else if (!walkTo(p[0], p[1], p[2])) return false; } return true; };
  const prevMode = S.mode; S.mode = 'test';
  ITEMS.forEach((it) => it.snap(false));
  player.setPose(45.04, 10.95, Math.PI);
  const legs = [
    [['@', 45.04, 10.95], 'D7', [45.0, 15.6, 'living'], [40.0, 17.2], [31.5, 17.2], [29.2, 13.5, 'lobby'], [29.2, 10.4]],
    [['@', 29.2, 10.4], 'D1', [25.0, 10.1, 'master'], [16.0, 9.9], [10.4, 11.3], 'D2', [10.0, 14.6, 'closet'], [9.0, 17.2], [6.0, 17.3], [5.0, 14.6], [5.0, 12.8], [5.0, 11.0, 'master toilet'], [4.2, 7.2], [2.4, 5.6, 'shower']],
    [['@', 4.2, 7.2], [4.6, 8.5], [5.0, 11.2], [5.0, 14.6], [6.0, 17.3], [9.0, 17.2], [9.6, 14.3], [9.6, 12.0], [10.2, 11.3], [16.0, 9.9], [24.6, 10.2], [28.2, 10.2, 'lobby']],
    [['@', 28.2, 10.2], 'D4', [30.4, 11.2], [33.5, 11.2, 'kids'], [33.6, 7.5], [32.8, 2.4], 'D6', [30.2, 2.4, 'common toilet'], [30.0, 5.6], 'D5', [29.4, 6.8], [29.4, 9.2, 'lobby']],
    [['@', 29.4, 13.6], [35.0, 18.6, 'living'], [24.2, 19.0, 'kitchen'], [22.5, 23.5], [15.5, 24.2], [11.0, 24.2, 'utility'], [7.5, 25.6]],
    [['@', 11.0, 24.2], [13.6, 24.2], [22.0, 22.5], [35.0, 19.0], [44.5, 17.5], [48.0, 16.4, 'corridor']],
    [['@', 48.0, 16.4], 'D8', [48.6, 18.2], [48.6, 22.5, 'gaming'], [54.0, 22.3], [63.5, 22.6], 'D11', [65.6, 22.6], [68.2, 22.6, 'balcony'], [70.0, 26.6]],
    [['@', 63.5, 22.6], [48.6, 22.4], [48.6, 17.6], [57.0, 16.3], 'D9', [61.5, 15.6], [64.6, 15.6, 'guest'], [65.2, 13.0], [65.2, 6.2], 'D10', [63.4, 5.8], [59.6, 6.3, 'guest toilet']],
    [['@', 63.4, 5.8], [65.2, 6.6], [65.2, 13.0], [63.4, 15.6], [57.0, 16.3], [47.6, 16.3], [45.0, 16.2], [45.0, 12.0, 'entry']],
    [['@', 45.0, 10.95], [49.7, 10.6], [49.7, 3.0], [47.45, 1.3, 'landing'], [45.35, 2.2], [45.35, 8.6], [45.35, 11.2, 'upper landing'], [45.35, 3.0], [47.45, 1.3], [49.7, 3.0], [49.7, 10.6], [45.0, 11.2, 'entry']],
  ];
  for (const leg of legs) {
    if (Array.isArray(leg[0]) && leg[0][0] === '@') { player.setPose(leg[0][1], leg[0][2], player.yaw); leg.shift(); }
    W(leg);
  }
  out.upperOk = out.route.includes('upper landing');
  // random 5-minute walk with door toggling + jumps
  const R = (() => { let s = 99; return () => (s = (s * 16807) % 2147483647) / 2147483647; })();
  let bad = 0, nanCount = 0, outCount = 0, inWall = 0, steps = 0;
  ITEMS.forEach((it) => it.snap(it.kind === 'door' || it.kind === 'slider'));
  let nextChange = 0, nextJump = 20;
  for (let t = 0; t < randomSeconds; t += 1 / 60) {
    if (t > nextChange) {
      player.input.f = R() < 0.8 ? 1 : -1; player.input.s = R() < 0.3 ? (R() < 0.5 ? 1 : -1) : 0; player.input.run = R() < 0.3;
      player.yaw += (R() - 0.5) * 2.5;
      if (R() < 0.15) { const it = ITEMS[Math.floor(R() * ITEMS.length)]; it.toggle(); }
      nextChange = t + 0.4 + R() * 1.6;
    }
    if (t > nextJump) { const v = VIEWS[Math.floor(R() * VIEWS.length)]; player.setPose(v.pos[0], v.pos[1], v.yaw); player.ensureFree(); nextJump = t + 15 + R() * 20; }
    updateItems(1 / 60);
    player.update(1 / 60, false);
    steps++;
    const p = player.pos;
    if (!Number.isFinite(p.x) || !Number.isFinite(p.z)) nanCount++;
    if (p.x < -0.5 || p.x > 78.6 || p.z < -1.8 || p.z > 31.0) outCount++;
    if (player.feet < 0.3) {
      for (const c of player.near(p.x, p.z)) if (c.tag === 'wall' && c.y0 < 1) { const ex = p.x - c.cx, ez = p.z - c.cz; if (Math.abs(ex * c.ux + ez * c.uz) < c.hx - 0.05 && Math.abs(ex * c.vx + ez * c.vz) < c.hz - 0.05) { inWall++; break; } }
    }
    const r = player.room(); if (r) out.visited.add(r.id);
  }
  out.random = { steps, nanCount, outCount, inWall };
  out.visited = [...out.visited];
  out.ok = out.fails.length === 0 && nanCount === 0 && outCount === 0 && inWall === 0 && S.errors.length === 0;
  out.errors = S.errors.slice();
  player.input.f = player.input.s = 0; player.input.run = false;
  ITEMS.forEach((it) => it.snap(false));
  player.setPose(45.04, 10.95, Math.PI);
  S.mode = prevMode === 'test' ? 'walk' : prevMode;
  return out;
}

boot().catch((e) => { report(e.message); console.error(e); $('loadMsg').textContent = 'Error: ' + e.message; });
