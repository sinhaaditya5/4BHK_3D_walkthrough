// Sun (real position for Patna), sky, lights, lamps pool, outdoor context.
import * as THREE from 'three';
import { LAT, LON, TZ } from './plan.js';
import { M, setLampLevel } from './materials.js';
import { LAMPS } from './pieces.js';
import { rng, IS_MOBILE } from './textures.js';
import { boxGeo, scaleUV } from './geom.js';
import { GROUND_Y } from './architecture.js';

const D2R = Math.PI / 180;
export function sunPosition(date) {
  const d = date.getTime() / 86400000 + 2440587.5 - 2451545.0;
  const g = ((357.529 + 0.98560028 * d) % 360) * D2R;
  const q = (280.459 + 0.98564736 * d) % 360;
  const L = (q + 1.915 * Math.sin(g) + 0.020 * Math.sin(2 * g)) * D2R;
  const e = (23.439 - 0.00000036 * d) * D2R;
  const ra = Math.atan2(Math.cos(e) * Math.sin(L), Math.cos(L));
  const dec = Math.asin(Math.sin(e) * Math.sin(L));
  const gmst = ((18.697374558 + 24.06570982441908 * d) % 24 + 24) % 24;
  const lst = gmst * 15 + LON;
  const H = (lst * D2R - ra);
  const lat = LAT * D2R;
  const el = Math.asin(Math.sin(lat) * Math.sin(dec) + Math.cos(lat) * Math.cos(dec) * Math.cos(H));
  let az = Math.atan2(-Math.sin(H) * Math.cos(dec), Math.sin(dec) * Math.cos(lat) - Math.cos(dec) * Math.sin(lat) * Math.cos(H));
  if (az < 0) az += Math.PI * 2;
  return { el, az };   // az from north, clockwise (radians)
}
// local IST clock time (hours) on a date (y,m,d) -> Date
export function istDate(y, m, d, hours) {
  return new Date(Date.UTC(y, m, d, 0, 0, 0) + (hours - TZ) * 3600000);
}
// world direction toward the sun: north = +X, east = +Z
export function sunDir(el, az) {
  return new THREE.Vector3(Math.cos(el) * Math.cos(az), Math.sin(el), Math.cos(el) * Math.sin(az)).normalize();
}

const sstep = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); };

export const OUTDOOR = [];  // {mat, base: Color}
function outdoor(mat) { OUTDOOR.push({ mat, base: mat.color.clone() }); return mat; }

export class Environment {
  constructor(scene, renderer) {
    this.scene = scene; this.renderer = renderer;
    this.center = new THREE.Vector3(39, 0, 15);
    // sun
    const sun = this.sun = new THREE.DirectionalLight(0xffffff, 3);
    sun.castShadow = true;
    const sz = IS_MOBILE ? 1024 : 2048;
    sun.shadow.mapSize.set(sz, sz);
    const sc = sun.shadow.camera;
    sc.left = -52; sc.right = 52; sc.top = 52; sc.bottom = -52; sc.near = 1; sc.far = 320;
    sun.shadow.bias = -0.0004; sun.shadow.normalBias = 0.06;
    sun.target.position.copy(this.center);
    scene.add(sun, sun.target);
    // sky fill
    this.hemi = new THREE.HemisphereLight(0xbcd4ec, 0x8a7d6a, 0.8);
    scene.add(this.hemi);
    this.warm = new THREE.AmbientLight(0xffc98f, 0);
    scene.add(this.warm);
    // lamp light pool
    this.pool = [];
    const n = IS_MOBILE ? 4 : 7;
    for (let i = 0; i < n; i++) {
      const l = new THREE.PointLight(0xffd2a0, 0, 20, 2);
      l.position.set(0, -100, 0);
      scene.add(l);
      this.pool.push({ light: l, lamp: null, cur: 0 });
    }
    this.lampLevel = 0; this.lampMode = 'auto'; this.windows = []; this.dayFactor = 1;
    this.makeSky();
    this.makeEnvMap();
  }

  makeSky() {
    const geo = new THREE.SphereGeometry(3500, 32, 16);
    const mat = new THREE.ShaderMaterial({
      side: THREE.BackSide, depthWrite: false, fog: false,
      uniforms: {
        sunDir: { value: new THREE.Vector3(0, 1, 0) }, zenith: { value: new THREE.Color() }, horizon: { value: new THREE.Color() },
        groundC: { value: new THREE.Color(0x5b5f4a) }, sunVis: { value: 1 }, stars: { value: 0 },
      },
      vertexShader: `varying vec3 vDir; void main(){ vDir = normalize(position); vec4 p = projectionMatrix * modelViewMatrix * vec4(position,1.0); gl_Position = p.xyww; }`,
      fragmentShader: `uniform vec3 sunDir; uniform vec3 zenith; uniform vec3 horizon; uniform vec3 groundC; uniform float sunVis; uniform float stars; varying vec3 vDir;
        float hash(vec3 p){ p = fract(p*0.3183099+.1); p*=17.0; return fract(p.x*p.y*p.z*(p.x+p.y+p.z)); }
        void main(){ vec3 d = normalize(vDir); float h = d.y;
          vec3 col = mix(horizon, zenith, pow(clamp(h,0.0,1.0), 0.55));
          if (h < 0.0) col = mix(horizon, groundC, clamp(-h*6.0,0.0,1.0));
          float s = max(dot(d, normalize(sunDir)), 0.0);
          col += sunVis * (pow(s, 900.0)*vec3(30.0,26.0,20.0) + pow(s, 12.0)*vec3(0.5,0.35,0.18)*0.6);
          if (stars > 0.0 && h > 0.0) { vec3 q = floor(d*420.0); float st = step(0.9975, hash(q)); col += vec3(st*stars*1.4); }
          gl_FragColor = vec4(col, 1.0);
          #include <tonemapping_fragment>
          #include <colorspace_fragment>
        }`,
    });
    this.sky = new THREE.Mesh(geo, mat);
    this.sky.renderOrder = -10; this.sky.frustumCulled = false;
    this.scene.add(this.sky);
    this.scene.fog = new THREE.Fog(0xcfdde9, 400, 2600);
  }

  makeEnvMap() {
    // simple bright room for reflections on marble / glass
    const pm = new THREE.PMREMGenerator(this.renderer);
    const s = new THREE.Scene();
    const room = new THREE.Mesh(new THREE.BoxGeometry(30, 12, 30), new THREE.MeshBasicMaterial({ color: 0xb9ae9f, side: THREE.BackSide }));
    s.add(room);
    const floor = new THREE.Mesh(new THREE.BoxGeometry(30, 0.2, 30), new THREE.MeshBasicMaterial({ color: 0x9a8f82 }));
    floor.position.y = -5.9; s.add(floor);
    const light = (w, h, d, x, y, z, c) => { const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), new THREE.MeshBasicMaterial({ color: c })); m.position.set(x, y, z); s.add(m); };
    light(10, 0.2, 10, 0, 5.8, 0, 0xfff2e0);
    light(0.2, 6, 8, 14.8, 1, 0, 0xdfeaff);
    light(8, 6, 0.2, 0, 1, -14.8, 0xfff0dc);
    light(4, 4, 0.2, -6, 1, 14.8, 0xffe7c8);
    this.envMap = pm.fromScene(s, 0.035).texture;
    this.scene.environment = this.envMap;
    pm.dispose();
  }

  setTime(date, opts = {}) {
    const { el, az } = sunPosition(date);
    this.el = el; this.az = az;
    const elDeg = el / D2R;
    const dir = sunDir(el, az);
    this.sunDirV = dir;
    const day = sstep(-5, 10, elDeg);
    const golden = 1 - sstep(4, 22, elDeg);
    const sunUp = sstep(-1, 4, elDeg);
    this.sun.position.copy(this.center).addScaledVector(dir, 160);
    this.sun.intensity = 3.6 * sunUp * (0.35 + 0.65 * sstep(0, 25, elDeg));
    this.sun.color.setRGB(1, 0.92 - 0.3 * golden, 0.84 - 0.45 * golden);
    this.sun.visible = this.sun.intensity > 0.01;
    // sky colours (linear)
    const zDay = new THREE.Color(0.16, 0.34, 0.72), hDay = new THREE.Color(0.62, 0.74, 0.88);
    const zDusk = new THREE.Color(0.10, 0.12, 0.30), hDusk = new THREE.Color(0.95, 0.52, 0.32);
    const zNight = new THREE.Color(0.004, 0.006, 0.018), hNight = new THREE.Color(0.02, 0.025, 0.05);
    const twilight = sstep(-12, -2, elDeg);
    const zen = zNight.clone().lerp(zDusk, twilight).lerp(zDay, day);
    const hor = hNight.clone().lerp(hDusk, twilight).lerp(hDay, sstep(2, 16, elDeg));
    const u = this.sky.material.uniforms;
    u.zenith.value.copy(zen); u.horizon.value.copy(hor); u.sunDir.value.copy(dir);
    u.sunVis.value = sstep(-3, 1, elDeg); u.stars.value = 1 - sstep(-14, -6, elDeg);
    u.groundC.value.setRGB(0.25 * day + 0.02, 0.26 * day + 0.02, 0.2 * day + 0.02);
    this.scene.fog.color.copy(hor);
    // fills: warm bounce light indoors (floors and walls are warm), cooler at dusk
    this.hemi.color.setRGB(1.0, 0.95, 0.88).lerp(hor, 0.25 * (1 - day));
    this.hemi.groundColor.setRGB(0.62 * day + 0.04, 0.53 * day + 0.035, 0.43 * day + 0.03);
    this.hemi.intensity = 0.07 + 1.1 * day;
    this.skyLight = day * (0.55 + 0.45 * sstep(0, 30, elDeg));
    this.dayFactor = day;
    const nf = 0.06 + 0.94 * sstep(-8, 6, elDeg);
    for (const o of OUTDOOR) o.mat.color.copy(o.base).multiplyScalar(nf);
    this.applyLamps();
  }

  setLampMode(mode) { this.lampMode = mode; this.applyLamps(); }
  applyLamps() {
    const elDeg = (this.el || 0) / D2R;
    const auto = sstep(8, -3, elDeg);
    const lv = this.lampMode === 'on' ? 1 : this.lampMode === 'off' ? 0 : auto;
    this.lampLevel = lv;
    setLampLevel(lv);
    const day = this.dayFactor ?? 1;
    this.warm.intensity = 0.5 * lv * (1 - 0.6 * day) + 0.18 * day;
    this.scene.environmentIntensity = 0.2 + 0.75 * day + 0.25 * lv;
    this.renderer.toneMappingExposure = 1.0 + 0.25 * (1 - day) * lv;
  }

  // assign the nearest lamps to the light pool (call every few frames)
  updatePool(camPos, roomId, force = false) {
    const lv = this.lampLevel, sky = this.skyLight || 0;
    const cands = [];
    if (lv > 0.001) for (const l of LAMPS) cands.push({ l, s: 46 * l.power * lv });
    if (sky > 0.01) for (const w of this.windows) cands.push({ l: w, s: 60 * w.power * sky });
    for (const c of cands) {
      const d = Math.max(2, c.l.pos.distanceTo(camPos));
      c.score = c.s / (d * d) * (c.l.room === roomId ? 8 : 1);
    }
    cands.sort((a, b) => b.score - a.score);
    const top = cands.slice(0, this.pool.length);
    const strength = new Map(top.map(c => [c.l, c.s]));
    const chosen = new Set(top.map(c => c.l));
    // keep lights already on a chosen lamp; reassign the rest
    const free = [];
    for (const p of this.pool) { if (p.lamp && chosen.has(p.lamp)) chosen.delete(p.lamp); else free.push(p); }
    for (const l of chosen) { const p = free.pop(); if (!p) break; p.lamp = l; p.light.position.copy(l.pos); p.light.color.set(l.color); }
    for (const p of free) p.lamp = null;
    for (const p of this.pool) {
      const target = p.lamp ? (strength.get(p.lamp) || 0) : 0;
      p.light.intensity = force ? target : p.light.intensity + (target - p.light.intensity) * 0.35;
      p.light.visible = p.light.intensity > 0.05;
    }
  }
  // dollhouse: spread lights over room centres
  poolOverview(lampsByRoom) {
    const lv = this.lampLevel;
    const picks = lampsByRoom.slice(0, this.pool.length);
    this.pool.forEach((p, i) => {
      const l = picks[i];
      if (l && lv > 0) { p.lamp = l; p.light.position.copy(l.pos); p.light.intensity = 70 * lv; p.light.visible = true; }
      else { p.light.intensity = 0; p.light.visible = false; }
    });
  }
  follow(camera) { this.sky.position.copy(camera.position); }
}

// ---------------------------------------------------------------- outdoor context
export function buildOutside(scene) {
  const R = rng(4242);
  const g = scaleUV(new THREE.PlaneGeometry(4000, 4000), 4000, 4000);
  outdoor(M.grass); outdoor(M.road); outdoor(M.trunk); outdoor(M.building);
  const ground = new THREE.Mesh(g, M.grass);
  ground.rotation.x = -Math.PI / 2; ground.position.y = GROUND_Y; ground.receiveShadow = false;
  scene.add(ground);
  // roads
  const road = (w, d, x, z) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, d), M.road); m.rotation.x = -Math.PI / 2; m.position.set(x, GROUND_Y + 0.05, z); scene.add(m); };
  road(4000, 26, 0, 62); road(26, 4000, 112, 0); road(4000, 18, 0, -70);
  // trees (instanced)
  const N = IS_MOBILE ? 70 : 140;
  const crownG = new THREE.IcosahedronGeometry(1, 2), trunkG = new THREE.CylinderGeometry(0.6, 0.9, 1, 7);
  { const p = crownG.attributes.position, v = new THREE.Vector3(); for (let k = 0; k < p.count; k++) { v.fromBufferAttribute(p, k); const n = 1 + 0.16 * Math.sin(v.x * 5.1 + v.y * 3.3) * Math.cos(v.z * 4.7); p.setXYZ(k, v.x * n, v.y * n, v.z * n); } crownG.computeVertexNormals(); }
  const leafMat = outdoor(new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.95 }));
  const crowns = new THREE.InstancedMesh(crownG, leafMat, N), crowns2 = new THREE.InstancedMesh(crownG, leafMat, N), trunks = new THREE.InstancedMesh(trunkG, M.trunk, N);
  const tc = new THREE.Color();
  const m = new THREE.Matrix4(), q = new THREE.Quaternion(), s = new THREE.Vector3(), p = new THREE.Vector3();
  let i = 0;
  while (i < N) {
    const x = -260 + R() * 600, z = -220 + R() * 500;
    if (x > -18 && x < 96 && z > -16 && z < 48) continue;      // keep clear of the building
    if (Math.abs(z - 62) < 16 || Math.abs(x - 112) < 16 || Math.abs(z + 70) < 12) continue; // roads
    const near = Math.hypot(x - 39, z - 15) < 110;
    const h = (near ? 32 : 26) + R() * 18, r = 9 + R() * 9;
    p.set(x, GROUND_Y + h * 0.45, z); s.set(1.2, h * 0.9, 1.2); m.compose(p, q, s); trunks.setMatrixAt(i, m);
    q.setFromEuler(new THREE.Euler(R() * 0.4, R() * 6, R() * 0.4));
    p.set(x, GROUND_Y + h, z); s.set(r, r * (0.8 + R() * 0.4), r); m.compose(p, q, s); crowns.setMatrixAt(i, m);
    tc.setHSL(0.22 + R() * 0.07, 0.38 + R() * 0.2, 0.22 + R() * 0.1); crowns.setColorAt(i, tc);
    p.set(x + (R() - 0.5) * r, GROUND_Y + h - r * 0.4, z + (R() - 0.5) * r); s.set(r * 0.75, r * 0.7, r * 0.75); m.compose(p, q, s); crowns2.setMatrixAt(i, m);
    tc.offsetHSL(0.01, 0, -0.04); crowns2.setColorAt(i, tc);
    q.identity();
    i++;
  }
  scene.add(crowns, crowns2, trunks);
  // neighbouring buildings
  const bmMat = outdoor(new THREE.MeshStandardMaterial({ map: M.building.map.clone(), roughness: 0.9 }));
  bmMat.map.repeat.set(2, 3); bmMat.map.needsUpdate = true;
  const bm = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1), bmMat, 46);
  for (let k = 0; k < 46; k++) {
    const a = R() * Math.PI * 2, rad = 170 + R() * 650;
    const x = 39 + Math.cos(a) * rad, z = 15 + Math.sin(a) * rad;
    const w = 40 + R() * 70, d = 35 + R() * 60, h = 30 + R() * (rad < 300 ? 40 : 90);
    p.set(x, GROUND_Y + h / 2, z); s.set(w, h, d); q.setFromEuler(new THREE.Euler(0, R() * 0.6, 0)); m.compose(p, q, s); bm.setMatrixAt(k, m);
  }
  scene.add(bm);
}
