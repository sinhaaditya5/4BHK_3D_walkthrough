// Room-by-room furnishing. World coordinates in feet (see plan.js).
import * as THREE from 'three';
import { M } from './materials.js';
import { H } from './plan.js';
import * as TX from './textures.js';
import { ctx, at, box, rbox, cyl, sph, put, panel, flat, col, aabbCol, blob, boxGeo, rboxGeo, cylGeo, sphGeo, useBatch } from './geom.js';
import { coveTray, downlight, hface } from './architecture.js';
import {
  lamp, bed, headboardChannel, nightstand, rug, curtain, windowDressing, sofaRun, armchair, boucleChair, diningChair, stool, bench,
  beanBag, gamingChair, roundTable, plant, smallPlant, vase, books, frameArt, tv, fan, pendantGlobe, pendantStack, chandelierRing,
  linearPendant, ledLine, tableLamp, wcWallHung, healthFaucet, vanity, backlitMirror, rainShower, handShower, towel, niche,
  hangingClothes, glassWardrobe, roundedRectShape, archShape, slab, vpanel, pillow,
} from './pieces.js';
import { drawer, cabDoor, slidePanel } from './interact.js';
import { dmesh } from './geom.js';

const PI = Math.PI, HP = Math.PI / 2;
let CEIL;
const ceil = (fn) => useBatch(CEIL, fn);

export function buildRooms(ceilBatch) {
  CEIL = ceilBatch;
  living(); kitchen(); utility(); master(); closet(); masterToilet(); commonToilet(); kids();
  guest(); guestToilet(); gaming(); balcony(); corridorLobby(); entry();
}

// ============================================================ LIVING
function living() {
  ctx.room = 'living';
  const zf = 14.167; // TV wall face
  box(M.panelBeige, 8.8, H - 0.75, 0.15, 37.8, 0, zf + 0.075);
  box(M.panelBeige, 1.342, H - 0.75, 0.15, 42.871, 0, zf + 0.075);
  box(M.marbleBlack, 2.192, H - 0.75, 0.25, 32.304, 0, zf + 0.125);
  for (const y of [3.4, 5.4]) {
    box(M.marbleBlack, 1.7, 0.08, 0.55, 32.304, y, zf + 0.5);
    box(M.shelfLED, 1.6, 0.025, 0.05, 32.304, y - 0.03, zf + 0.72);
  }
  vase(0.75, M.potWhite, 32.1, 3.48, zf + 0.5, 'flowers');
  smallPlant(32.5, 5.48, zf + 0.5, 0.45, M.potWhite, 'trail');
  box(M.shelfLED, 0.04, H - 0.9, 0.04, 33.42, 0.1, zf + 0.18);
  tv(5.4, 3.05, M.tvMountain, 37.8, 6.65, zf + 0.22);
  // floating marble console + drawers
  box(M.marbleSlab, 8.4, 1.0, 1.35, 37.8, 0.75, zf + 0.15 + 0.675);
  flat(M.halo, 9.4, 2.6, 37.8, 0.02, zf + 1.1);
  for (let i = 0; i < 4; i++) drawer(2.05, 0.9, 1.2, 34.65 + i * 2.1, 0.8, zf + 1.48, M.marbleSlab, null, 'TV unit drawer');
  col(8.4, 1.4, 37.8, zf + 0.85, 0, 0, 1.8);
  box(M.black, 3.2, 0.24, 0.35, 37.8, 1.75, zf + 0.7);
  box(M.black, 1.1, 1.2, 1.1, 42.55, 0, zf + 0.85); col(1.1, 1.1, 42.55, zf + 0.85, 0, 0, 1.2);
  vase(0.6, M.potDark, 34.6, 1.75, zf + 0.8, 'pampas');
  at(41.2, zf + 0.8, 0, () => { put(new THREE.TorusGeometry(0.28, 0.08, 10, 24), M.gold, 0, 2.15, 0); box(M.gold, 0.4, 0.08, 0.3, 0, 1.75, 0); });
  cyl(M.cream, 0.12, 0.12, 0.35, 40.5, 1.75, zf + 0.8); cyl(M.cream, 0.1, 0.1, 0.25, 40.75, 1.75, zf + 0.75);
  // L sofa (main run on outer wall + return on gaming wall)
  at(37.935, 28.33, PI, () => sofaRun(9.77, 3.2, M.fabricCream, { armL: false, armR: true }));
  at(44.42, 25.715, -HP, () => sofaRun(8.43, 3.2, M.fabricCream, { armL: true, armR: false }));
  for (const [x, z, m, ry] of [[34.2, 28.6, M.fabricBeige, 0.2], [36.3, 28.6, M.fabricBrown, -0.1], [41.6, 28.6, M.fabricBeige, 0], [45.25, 23.2, M.fabricBrown, Math.PI / 2 + 0.1], [45.25, 25.0, M.fabricBeige, Math.PI / 2]]) {
    put(rboxGeo(1.5, 1.3, 0.45, 0.2), m, x, 2.25, z, -0.2, ry, 0);
  }
  rbox(M.fabricGrey, 1.8, 0.08, 2.6, 0.04, 44.0, 1.5, 28.4, 0.15);
  // coffee tables, ottoman, rug
  rug(10.5, 7.6, M.rugLiving, 38.4, 23.6);
  at(37.6, 23.2, 0, () => roundTable(1.6, 1.3, M.marbleBlack, M.gold, { pedestal: false }));
  at(40.1, 24.3, 0, () => roundTable(1.1, 1.05, M.marbleSlab, M.gold));
  books(3, 37.1, 1.3, 23.0, 0.35);
  vase(0.55, M.potWhite, 38.2, 1.3, 23.4, 'flowers');
  cyl(M.cream, 0.18, 0.18, 0.3, 40.2, 1.05, 24.2);
  at(33.6, 22.8, 0, () => stool(1.0, 1.35, M.fabricBeige));
  at(27.0, 28.9, 0, () => plant({ kind: 'tall', s: 1.15, pot: M.potStone }));
  frameArt(5.0, 2.8, M.art1, 46.11, 7.4, 25.7, -HP);
  at(37.375, 30.083, PI, () => windowDressing(-3.0, 3.0, 0));
  // ceiling
  ceil(() => {
    coveTray(CEIL, [25.833, 46.167, 14.167, 30.083], { band: 1.6 });
    chandelierRing(36.0, 22.1);
    fan(30.4, 22.1, { blade: M.darkWood, light: false });
    fan(41.6, 22.1, { blade: M.darkWood, light: false });
    box(M.blackMatte, 6.0, 0.03, 0.22, 36.0, H - 0.78, 15.3);
    for (const x of [34.5, 37.8, 41.1]) downlight(CEIL, x, 15.0, H - 0.755);
    downlight(CEIL, 29.2, 10.4); downlight(CEIL, 29.2, 12.6);
  });
  lamp(31, 8.2, 18.5, 0.7); lamp(41, 8.2, 18.5, 0.7); lamp(36, 8.4, 27, 0.6); lamp(29.2, 8.4, 11.5, 0.4);
}

// ============================================================ KITCHEN & DINING
function kitchen() {
  ctx.room = 'kitchen';
  const zw = 30.083, zf = 28.083; // wall face, counter front
  // base run
  box(M.blackMatte, 9.667, 0.33, 1.8, 20.25, 0, 29.2);
  box(M.greige, 9.667, 2.6, 1.95, 20.25, 0.33, 29.108);
  box(M.counter, 9.75, 0.12, 2.1, 20.29, 2.93, 29.033);
  at(23.6, zf, PI, () => { for (let i = 0; i < 3; i++) drawer(2.25, 0.82, 1.7, 0, 0.36 + i * 0.86, 0, M.greige, M.blackMetal, 'kitchen drawer'); });
  for (let k = 0; k < 4; k++) { const x = 15.75 + k * 1.55; box(M.greigeDark, 0.02, 2.5, 0.02, x + 1.5, 0.38, zf - 0.005); box(M.blackMetal, 0.9, 0.04, 0.04, x + 0.75, 2.75, zf - 0.03); }
  // sink + tap
  box(M.steel, 2.3, 0.02, 1.35, 20.25, 3.05, 28.95);
  box(M.blackMatte, 2.0, 0.015, 1.1, 20.25, 3.06, 28.95);
  cyl(M.blackMatte, 0.06, 0.06, 1.2, 20.25, 3.05, 29.75);
  box(M.blackMatte, 0.08, 0.08, 0.75, 20.25, 4.2, 29.4);
  // hob
  box(M.screenOff, 2.4, 0.03, 1.6, 23.4, 3.05, 28.95);
  for (const [dx, dz, r] of [[-0.6, -0.35, 0.28], [0.6, -0.35, 0.28], [0, 0.35, 0.35]]) put(new THREE.TorusGeometry(r, 0.03, 6, 24), M.steel, 23.4 + dx, 3.1, 28.95 + dz, HP, 0, 0);
  // backsplash
  box(M.counter, 9.667, 0.45, 0.05, 20.25, 3.05, zw - 0.025);
  box(M.counter, 2.833, 1.25, 0.05, 16.834, 3.5, zw - 0.025);
  box(M.counter, 2.833, 1.25, 0.05, 23.667, 3.5, zw - 0.025);
  // uppers: left glass display, right greige with hood
  at(16.76, zw - 0.6, PI, () => {
    box(M.greige, 2.68, 2.85, 1.15, 0, 4.75, 0);
    box(M.shelfLED, 2.5, 0.03, 0.9, 0, 5.75, 0.05); box(M.shelfLED, 2.5, 0.03, 0.9, 0, 6.65, 0.05);
    for (let i = 0; i < 6; i++) { cyl(M.white, 0.28, 0.28, 0.04, -1.0 + i * 0.4, 4.85, 0.0); cyl(M.whiteGloss, 0.1, 0.08, 0.35, -1.0 + i * 0.4, 5.8, 0.1); }
    cabDoor(1.33, 2.8, -0.67, 4.77, 0.6, false, null, 'kitchen cabinet', { glass: true, glassMat: M.glassBronze });
    cabDoor(1.33, 2.8, 0.67, 4.77, 0.6, true, null, 'kitchen cabinet', { glass: true, glassMat: M.glassBronze });
  });
  at(23.74, zw - 0.6, PI, () => {
    box(M.greige, 2.68, 2.2, 1.15, 0, 5.4, 0);
    box(M.screenOff, 2.3, 0.6, 1.2, 0.05, 4.8, 0.0);
    cabDoor(1.33, 2.15, -0.67, 5.42, 0.6, false, M.greige, 'kitchen cabinet', { handleMat: M.blackMetal, handleY: 0.12 });
    cabDoor(1.33, 2.15, 0.67, 5.42, 0.6, true, M.greige, 'kitchen cabinet', { handleMat: M.blackMetal, handleY: 0.12 });
  });
  box(M.ledStrip, 2.5, 0.03, 0.06, 16.76, 4.72, 29.0); box(M.ledStrip, 2.0, 0.03, 0.06, 23.74, 4.76, 29.0);
  box(M.linen, 4.0, 1.1, 0.03, 20.25, 5.9, 29.9);
  col(9.667, 2.1, 20.25, 29.03, 0, 0, 3.1);
  // fridge column
  box(M.greige, 2.5, 7.6, 2.5, 14.167, 0, 28.833);
  box(M.steel, 1.12, 5.6, 0.08, 13.6, 0.35, 27.56); box(M.steel, 1.12, 5.6, 0.08, 14.74, 0.35, 27.56);
  box(M.blackMetal, 0.04, 1.5, 0.06, 14.12, 2.5, 27.5); box(M.blackMetal, 0.04, 1.5, 0.06, 14.22, 2.5, 27.5);
  col(2.5, 2.5, 14.167, 28.833, 0, 0, 7.6);
  // counter decor
  smallPlant(16.0, 3.05, 29.6, 0.45, M.potWhite);
  box(M.oak, 1.2, 0.07, 0.8, 18.1, 3.05, 29.55);
  cyl(M.steel, 0.25, 0.28, 0.7, 24.6, 3.05, 29.6);
  for (let i = 0; i < 3; i++) cyl(i === 1 ? M.glassBronze : M.potDark, 0.08, 0.08, 0.6, 21.9 + i * 0.22, 3.05, 29.75);
  // crockery unit on closet wall (front faces +x)
  at(13.23, 17.8, HP, () => {
    box(M.greige, 7.0, 2.8, 1.375, 0, 0, 0);
    box(M.counter, 7.0, 0.1, 1.45, 0, 2.8, 0.04);
    for (let i = 0; i < 4; i++) cabDoor(1.73, 2.6, -2.62 + i * 1.75, 0.15, 0.7, i % 2 === 1, M.greige, 'crockery cabinet', { handleMat: M.blackMetal, handleY: 0.85 });
    box(M.counter, 7.0, 1.6, 0.05, 0, 2.9, -0.66);
    // glass display above
    box(M.greige, 7.0, 3.6, 1.2, 0, 4.5, -0.08);
    for (let i = 0; i < 3; i++) box(M.shelfLED, 6.8, 0.03, 0.95, 0, 5.4 + i * 0.9, -0.05);
    for (let i = 0; i < 10; i++) { cyl(M.white, 0.26, 0.26, 0.04, -3.0 + i * 0.65, 4.6, -0.1); cyl(M.whiteGloss, 0.12, 0.1, 0.4, -3.0 + i * 0.65, 5.45, -0.1); cyl(M.glassBronze, 0.1, 0.1, 0.35, -3.0 + i * 0.65, 6.35, -0.1); }
    for (let i = 0; i < 4; i++) cabDoor(1.73, 3.5, -2.62 + i * 1.75, 4.55, 0.55, i % 2 === 1, null, 'display cabinet', { glass: true, glassMat: M.glassBronze });
    box(M.blackMatte, 0.9, 1.1, 0.9, 2.5, 2.9, 0.0);
    vase(0.5, M.potWhite, -2.4, 2.9, 0.1, 'flowers');
  });
  col(1.4, 7.0, 13.23, 17.8, 0, 0, 8);
  // dining
  rug(7.2, 9.6, M.rugDining, 18.8, 18.6);
  at(18.8, 18.6, 0, () => {
    slab(roundedRectShape(3.4, 6.4, 0.6), 0.14, M.counter, 0, 2.38, 0);
    for (const z of [-1.7, 1.7]) { box(M.darkWood, 0.8, 2.3, 0.8, 0, 0.08, z); box(M.darkWood, 1.8, 0.08, 1.4, 0, 0, z); }
    col(3.4, 6.4, 0, 0, 0, 0, 2.5);
    blob(4.2, 7.2, 0, 0);
    vase(0.55, M.potWhite, 0, 2.52, 0, 'flowers');
    box(M.walnut, 1.6, 0.05, 0.7, 0, 2.52, 1.5);
    for (const z of [-2, 0, 2]) {
      at(-2.15, z, HP, () => diningChair());
      at(2.15, z, -HP, () => diningChair());
    }
  });
  ceil(() => {
    coveTray(CEIL, [12.542, 25.083, 13.0, 30.083], { band: 1.3 });
    linearPendant(18.8, 18.6, 4.6, 3, 2.3);
    box(M.blackMatte, 3.5, 0.03, 0.2, 20.25, H - 0.76, 27.0);
  });
  lamp(19, 8.2, 25.8, 0.8); lamp(15.5, 8.2, 16, 0.5);
}

// ============================================================ UTILITY
function utility() {
  ctx.room = 'utility';
  box(M.greigeDark, 7.85, 2.75, 1.95, 4.675, 0, 29.1);
  box(M.threshold, 7.95, 0.12, 2.05, 4.675, 2.75, 29.06);
  box(M.steel, 2.0, 0.03, 1.4, 5.1, 2.87, 29.0);
  cyl(M.steel, 0.05, 0.05, 1.0, 5.1, 2.87, 29.85); box(M.steel, 0.06, 0.06, 0.6, 5.1, 3.8, 29.6);
  for (let i = 0; i < 4; i++) box(M.blackMetal, 0.6, 0.04, 0.04, 1.6 + i * 1.95, 2.45, 28.1);
  col(7.95, 2.05, 4.675, 29.06, 0, 0, 2.9);
  // washing machine
  box(M.white, 2.2, 2.8, 2.0, 10.1, 0, 29.05);
  put(cylGeo(0.75, 0.75, 0.08, 28), M.steel, 10.1, 1.35, 28.04, HP, 0, 0);
  put(cylGeo(0.6, 0.6, 0.09, 28), M.glassFrost, 10.1, 1.35, 28.03, HP, 0, 0);
  box(M.screenOff, 1.6, 0.25, 0.02, 10.1, 2.45, 28.04);
  col(2.2, 2.0, 10.1, 29.05, 0, 0, 2.8);
  box(M.greige, 2.6, 0.08, 1.0, 10.1, 4.8, 29.55);
  for (let i = 0; i < 3; i++) box([M.navy, M.white, M.fabricRust][i], 0.35, 0.8, 0.35, 9.4 + i * 0.6, 4.88, 29.55);
  // tall store cabinet (front faces +x)
  at(1.75, 24.75, HP, () => {
    box(M.greigeDark, 3.6, 7.5, 2.0, 0, 0, 0);
    cabDoor(1.78, 7.3, -0.9, 0.1, 1.02, false, M.greige, 'store cabinet', { handleMat: M.blackMetal });
    cabDoor(1.78, 7.3, 0.9, 0.1, 1.02, true, M.greige, 'store cabinet', { handleMat: M.blackMetal });
  });
  col(2.0, 3.6, 1.75, 24.75, 0, 0, 7.5);
  cyl(M.navy, 0.45, 0.38, 0.9, 8.6, 0, 25.0);
  // ceiling drying rack + light
  ceil(() => {
    for (let i = 0; i < 5; i++) box(M.steel, 4.6, 0.05, 0.05, 4.3, 7.4, 25.6 + i * 0.6);
    for (const x of [2.1, 6.5]) box(M.steel, 0.05, 2.5, 0.05, x, 7.4, 26.8);
    ledLine(4.0, 24.2, 4.0, 27.0);
  });
  lamp(5, 8.3, 26, 0.6);
}

// ============================================================ MASTER BEDROOM
function master() {
  ctx.room = 'master';
  const xf = 7.792, zc = 5.7;
  box(M.cream, 0.15, H - 0.75, 4.4, xf + 0.075, 0, zc);
  box(M.fluteWood, 0.18, H - 0.75, 0.9, xf + 0.09, 0, zc - 2.65);
  box(M.fluteWood, 0.18, H - 0.75, 0.9, xf + 0.09, 0, zc + 2.65);
  box(M.floral, 0.06, H - 0.75, 1.85, xf + 0.03, 0, 1.675);
  box(M.floral, 0.06, H - 0.75, 12.083 - 8.8, xf + 0.03, 0, (8.8 + 12.083) / 2);
  box(M.ledStrip, 0.04, H - 0.95, 0.04, xf + 0.17, 0.1, zc - 2.2);
  box(M.ledStrip, 0.04, H - 0.95, 0.04, xf + 0.17, 0.1, zc + 2.2);
  at(8.17, zc, HP, () => headboardChannel(7.4, 3.0, 0.42, M.fabricTaupe, 1.0, 9));
  at(8.38 + 3.415, zc, HP, () => bed({ w: 6.33, l: 6.83 }));
  at(8.65, 1.6, HP, () => { nightstand({ w: 1.5, d: 1.35, h: 1.85 }); smallPlant(0.4, 1.85, -0.1, 0.3, M.potWhite); books(2, -0.4, 1.85, 0, 0.18); });
  at(8.65, 9.8, HP, () => { nightstand({ w: 1.5, d: 1.35, h: 1.85 }); vase(0.4, M.potDark, 0.2, 1.85, 0, 'pampas'); });
  at(16.0, zc, HP, () => bench(3.0, 1.4, 1.5));
  rug(9.2, 8.6, M.rugMaster, 13.6, zc);
  // seating by the window
  at(19.6, 3.1, 0.75, () => armchair());
  at(23.4, 3.1, -0.75, () => armchair());
  at(21.5, 2.3, 0, () => { roundTable(0.8, 1.6, M.white, M.gold); vase(0.4, M.potWhite, 0, 1.6, 0, 'flowers'); });
  at(21.0, 0.75, 0, () => windowDressing(-2.5, 2.5, 0));
  // dresser on right wall (front −x)
  at(25.73, 3.5, -HP, () => {
    rbox(M.cream, 4.0, 2.5, 1.45, 0.05, 0, 0.2, 0);
    box(M.gold, 3.9, 0.2, 1.35, 0, 0, 0);
    for (let i = 0; i < 3; i++) drawer(3.8, 0.76, 1.3, 0, 0.25 + i * 0.8, 0.7, M.cream, M.gold, 'dresser drawer');
    tableLamp(-1.3, 2.7, 0, 1.1);
    vase(0.7, M.potStone, 1.2, 2.7, 0.1, 'pampas');
    col(4.0, 1.45, 0, 0, 0, 0, 2.7);
    blob(4.4, 1.8, 0, 0);
  });
  frameArt(2.4, 3.0, M.artLandscape, 26.41, 7.6, 3.5, -HP);
  // floating console + oval mirrors + AC on the bottom wall (front −z)
  at(18.25, 12.083 - 0.55, PI, () => {
    box(M.cream, 5.5, 0.45, 1.1, 0, 2.3, 0);
    box(M.ledStrip, 5.3, 0.03, 0.05, 0, 2.27, 0.4);
    flat(M.halo, 6.2, 1.8, 0, 0.02, 0.2);
    col(5.5, 1.1, 0, 0, 0, 2.2, 2.8);
    for (const x of [-1.15, 1.15]) {
      vpanel(roundedRectShape(1.75, 3.8, 0.87), 0.08, M.oak, x, 5.0, -0.55);
      vpanel(roundedRectShape(1.5, 3.55, 0.74), 0.1, M.mirror, x, 5.0, -0.52);
    }
    vase(0.5, M.potWhite, -2.0, 2.75, 0.1, 'flowers');
    smallPlant(2.1, 2.75, 0.1, 0.35, M.potDark);
  });
  box(M.white, 3.2, 1.0, 0.75, 18.25, 7.75, 11.7);
  box(M.blackMatte, 2.8, 0.06, 0.05, 18.25, 7.85, 11.31);
  ceil(() => {
    coveTray(CEIL, [7.792, 26.458, 0.75, 12.083], { band: 1.5 });
    box(M.blackMatte, 0.3, 0.06, 7.5, 25.2, H - 0.8, 6.4);
    for (let i = 0; i < 6; i++) box(M.ledStrip, 0.12, 0.03, 0.25, 25.2, H - 0.83, 3.4 + i * 1.2);
    fan(17.1, 6.4, { blade: M.darkWood, light: true });
    pendantStack(8.95, 1.6, 4.1);
    pendantStack(8.95, 9.8, 4.1);
  });
  lamp(12, 8.2, 6, 0.6); lamp(22, 8.2, 6, 0.6);
}

// ============================================================ WALK-IN CLOSET
function closet() {
  ctx.room = 'closet';
  for (const zc of [14.15, 17.25, 20.35]) at(1.75, zc, HP, () => glassWardrobe(3.08, 8.0, 2.0));
  for (const zc of [18.03, 20.68]) at(11.167, zc, -HP, () => glassWardrobe(2.62, 8.0, 2.0));
  // back wall: LED mirror, flutes, open shelves (front −z)
  box(M.mirrorGlow, 1.65, 6.3, 0.04, 6.45, 0.85, 22.17);
  box(M.mirror, 1.48, 6.12, 0.06, 6.45, 0.94, 22.15);
  box(M.fluteBeige, 1.2, 8.2, 0.12, 5.02, 0, 22.148);
  box(M.fluteBeige, 1.2, 8.2, 0.12, 7.88, 0, 22.148);
  for (const xc of [3.6, 9.3]) at(xc, 21.7, PI, () => {
    glassWardrobe(1.7, 8.2, 1.0, { shelvesOnly: true, nDoors: 0 });
    box(M.fabricBrown, 0.8, 0.6, 0.4, -0.2, 1.7, 0);
    box(M.cream, 0.7, 0.45, 0.6, 0.2, 3.35, 0); books(4, -0.5, 4.95, 0, 0.12);
    smallPlant(0, 6.6, 0, 0.35, M.potWhite, 'trail');
    box(M.fabricTaupe, 0.7, 0.5, 0.4, 0, 0.12, 0);
  });
  // island
  at(6.45, 18.9, 0, () => {
    rbox(M.walnut, 3.1, 2.85, 1.6, 0.22, 0, 0, 0);
    slab(roundedRectShape(3.25, 1.75, 0.3), 0.12, M.counter, 0, 2.85, 0);
    box(M.ledStrip, 2.9, 0.03, 0.03, 0, 2.82, 0.82);
    drawer(1.4, 0.6, 0.75, -0.75, 1.95, 0.8, M.walnut, M.gold, 'island drawer', 0.6);
    drawer(1.4, 0.6, 0.75, 0.75, 1.95, 0.8, M.walnut, M.gold, 'island drawer', 0.6);
    vase(0.55, M.potWhite, -0.6, 2.97, 0, 'flowers');
    cyl(M.cream, 0.15, 0.15, 0.35, 0.5, 2.97, 0.15); cyl(M.glassBronze, 0.1, 0.12, 0.45, 0.9, 2.97, -0.15);
    box(M.walnut, 1.1, 0.05, 0.6, 0.6, 2.97, 0);
    col(3.1, 1.6, 0, 0, 0, 0, 3);
    blob(3.6, 2.1, 0, 0);
  });
  ceil(() => {
    ledLine(3.7, 13.4, 3.7, 21.4); ledLine(9.3, 13.4, 9.3, 21.4);
    for (const z of [14.5, 18, 21.2]) downlight(CEIL, 6.45 + (z === 18 ? 1.8 : 0), z);
  });
  lamp(6.4, 8.3, 17.5, 0.8);
}

// ============================================================ MASTER TOILET
function masterToilet() {
  ctx.room = 'mtoilet';
  box(M.leafTile, 0.03, H - 0.05, 3.5, 7.401, 0, 2.5);
  box(M.glassClear, 4.0, 7.2, 0.04, 5.41, 0, 4.25);
  box(M.blackMatte, 4.0, 0.06, 0.08, 5.41, 7.2, 4.25);
  aabbCol(3.4, 7.42, 4.2, 4.3, 0, 7.2, 'glass');
  box(M.steel, 6.4, 0.012, 0.12, 4.08, 0, 1.05);
  at(7.417, 2.5, -HP, () => { rainShower(0, 8.2, 0, 1.7); handShower(0.6, 3.2, 0); niche(1.4, 1.1, -0.9, 4.3, 0, 0); });
  at(7.417, 6.25, -HP, () => {
    wcWallHung(); healthFaucet(1.0, 2.7, 0.05);
    box(M.blackMatte, 0.05, 0.05, 0.35, -1.0, 2.5, 0.15); cyl(M.white, 0.22, 0.22, 0.4, -1.0, 2.2, 0.32);
    niche(2.2, 0.95, 0, 4.5, 0, 0, true);
  });
  smallPlant(7.1, 4.5, 6.85, 0.32, M.potWhite, 'trail');
  at(7.417, 9.5, -HP, () => { vanity({ w: 2.6, d: 1.55 }); backlitMirror(2.0, 2.8, 0, 6.6, 0.03); smallPlant(0.95, 2.7, 0.6, 0.3, M.potStone); });
  at(0.75, 9.6, HP, () => { towel(0, 5.7, 0); towel(1.2, 5.7, 0, 0.8, 1.6, M.fabricCream); });
  at(1.5, 11.3, 0, () => plant({ s: 0.6, kind: 'bush', pot: M.potStone }));
  box(M.fabricCream, 2.2, 0.025, 1.3, 4.9, 0, 9.5);
  ceil(() => { coveTray(CEIL, [0.75, 7.417, 0.75, 12.083], { band: 0.6, drop: 0.35, dlStep: 4 }); });
  lamp(4.1, 8.3, 6.5, 0.6);
}

// ============================================================ COMMON TOILET (shared by kids room & lobby)
function commonToilet() {
  ctx.room = 'ctoilet';
  at(27.208, 4.35, HP, () => { wcWallHung(); healthFaucet(-0.95, 2.7, 0.05); niche(1.4, 0.9, 0, 4.6, 0, 0, true); });
  at(27.208, 1.85, HP, () => {
    rbox(M.ceramic, 1.3, 0.45, 0.95, 0.2, 0, 2.35, 0.48);
    box(M.blackMatte, 0.06, 0.06, 0.4, 0, 3.1, 0.2);
    backlitMirror(1.25, 2.1, 0, 6.1, 0.03);
    col(1.3, 1.0, 0, 0.5, 0, 2.0, 2.8);
  });
  box(M.leafTile, 4.0, 5.95, 0.03, 29.208, 0, -0.9);
  at(29.4, -0.917, 0, () => { rainShower(0, 8.0, 0, 0.8); handShower(0.9, 3.3, 0); });
  box(M.steel, 3.6, 0.012, 0.12, 29.208, 0, -0.35);
  at(31.208, 5.6, -HP, () => towel(0, 5.6, 0));
  ceil(() => { coveTray(CEIL, [27.208, 31.208, -0.917, 7.5], { band: 0.5, drop: 0.3, dlStep: 4 }); });
  lamp(29.2, 8.3, 3.5, 0.5);
}

// ============================================================ KIDS ROOM
function kids() {
  ctx.room = 'kids';
  const xf = 42.792;
  box(M.space, 0.04, H, 2.65, xf - 0.02, 0, 2.075);
  box(M.blueGrid, 0.08, H - 0.75, 8.017, xf - 0.04, 0, 7.408);
  for (let z = 3.6; z <= 11.3; z += 2.0) box(M.blueGridStrip, 0.06, H - 0.75, 0.1, xf - 0.11, 0, z);
  for (let y = 0.3; y <= 9.0; y += 2.2) box(M.blueGridStrip, 0.06, 0.1, 8.0, xf - 0.11, y, 7.408);
  at(42.55, 7.2, -HP, () => headboardChannel(5.6, 3.8, 0.4, M.fabricPink, 0.6, 10));
  at(42.35 - 3.3, 7.2, -HP, () => {
    bed({ w: 5.2, l: 6.6, baseMat: M.fabricPink, duvet: M.linen, throwMat: M.fabricGrey, pillowA: M.linen, pillowB: M.fabricBeige, accent: M.fabricPink });
    // plush bunny
    sph(M.white, 0.28, 1.6, 2.15, -2.0); sph(M.white, 0.2, 1.6, 2.6, -2.0);
    sph(M.white, 0.06, 1.52, 2.95, -2.0, 0.8, 3, 0.8); sph(M.white, 0.06, 1.68, 2.95, -2.0, 0.8, 3, 0.8);
  });
  const deco = (bunny) => {
    if (bunny) { sph(M.lampShade, 0.25, -0.3, 2.15, 0); sph(M.lampShade, 0.06, -0.38, 2.5, 0, 0.8, 2.5, 0.8); sph(M.lampShade, 0.06, -0.22, 2.5, 0, 0.8, 2.5, 0.8); }
    else { sph(M.white, 0.2, -0.35, 2.12, 0); sph(M.white, 0.15, -0.35, 2.45, 0); sph(M.screenOff, 0.09, -0.35, 2.47, 0.08); sph(M.globe, 0.18, 0.35, 2.1, 0); }
    frameArt(0.5, 0.65, M.art3, 0.3, 2.65, -0.2, 0, M.white);
  };
  at(41.95, 3.65, -HP, () => { nightstand({ w: 1.4, d: 1.3, h: 1.9, body: M.taupe, floating: true }); deco(true); });
  at(41.95, 10.65, -HP, () => { nightstand({ w: 1.3, d: 1.3, h: 1.9, body: M.taupe, floating: true }); deco(false); });
  // wardrobe with painted sliding doors (front −z)
  const art = new THREE.MeshStandardMaterial({ map: TX.kidsWardrobeArt(), roughness: 0.45 });
  at(39.196, 12.417, PI, () => {
    box(M.cream, 7.19, 7.6, 2.0, 0, 0, 0);
    for (let i = 0; i < 4; i++) drawer(1.74, 1.25, 1.7, -2.7 + i * 1.8, 0.25, 1.0, M.white, M.blackMetal, 'drawer');
    const mk = (u0) => (parent, w, h) => {
      const g = new THREE.PlaneGeometry(w, h);
      const uv = g.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setX(i, u0 + uv.getX(i) * 0.5);
      dmesh(parent, boxGeo(w, h, 0.06), M.cream, 0, h / 2, 0);
      dmesh(parent, g, art, 0, h / 2, 0.035);
      dmesh(parent, cylGeo(0.12, 0.12, 0.04, 16), M.blackMetal, u0 === 0 ? w / 2 - 0.3 : -w / 2 + 0.3, h * 0.45, 0.06, HP, 0, 0);
    };
    slidePanel(3.6, 5.95, -1.8, 1.55, 1.1, 3.4, mk(0), 'wardrobe');
    slidePanel(3.6, 5.95, 1.8, 1.55, 1.02, -3.4, mk(0.5), 'wardrobe');
    col(7.19, 2.0, 0, 0, 0, 0, 7.6);
  });
  at(36.0, 0.75, 0, () => windowDressing(-3.0, 3.0, 0));
  rug(6.6, 7.2, M.rugKids, 37.6, 7.2);
  at(34.4, 4.0, 0, () => stool(0.85, 1.15, M.fabricCream));
  smallPlant(33.0, 0, 11.9, 0.8, M.potStone);
  ceil(() => {
    cloudCeiling([31.958, 42.792, 0.75, 13.417]);
    fan(37.375, 7.08, { blade: M.darkWood, light: true, drop: 0.9 });
  });
  lamp(37.4, 8.0, 7.0, 0.8);
}
function cloudCeiling(rect) {
  const [x0, x1, z0, z1] = rect, cx = (x0 + x1) / 2, cz = (z0 + z1) / 2, W = x1 - x0, D = z1 - z0;
  const shape = new THREE.Shape();
  shape.moveTo(-W / 2, -D / 2); shape.lineTo(W / 2, -D / 2); shape.lineTo(W / 2, D / 2); shape.lineTo(-W / 2, D / 2); shape.lineTo(-W / 2, -D / 2);
  const hole = new THREE.Path(), pts = [];
  const N = 72;
  for (let i = 0; i < N; i++) {
    const t = (i / N) * Math.PI * 2;
    const k = 1 + 0.09 * Math.sin(6 * t) + 0.04 * Math.sin(11 * t + 1);
    pts.push([Math.cos(t) * W * 0.36 * k, Math.sin(t) * D * 0.35 * k]);
  }
  hole.moveTo(pts[0][0], pts[0][1]); for (const p of pts.slice(1)) hole.lineTo(p[0], p[1]); hole.lineTo(pts[0][0], pts[0][1]);
  shape.holes.push(hole);
  const g = new THREE.ExtrudeGeometry(shape, { depth: 0.5, bevelEnabled: false, curveSegments: 1 });
  // shape XY -> world XZ, extrusion downwards from ceiling
  put(g, M.ceilingWarm, cx, H, cz, HP, 0, 0);
  // glow ring just inside the hole on the ceiling
  const P = [], Nn = [], U = [];
  for (let i = 0; i < N; i++) {
    const a = pts[i], b = pts[(i + 1) % N];
    const ia = [a[0] * 0.8, a[1] * 0.8], ib = [b[0] * 0.8, b[1] * 0.8];
    const y = H - 0.01;
    const v = [[a, 0], [b, 0], [ib, 1], [a, 0], [ib, 1], [ia, 1]];
    for (const [p, vv] of v) { P.push(cx + p[0], y, cz + p[1]); Nn.push(0, -1, 0); U.push(0.5, vv); }
  }
  // ensure triangles face down
  for (let t = 0; t < P.length; t += 9) {
    const ax = P[t + 3] - P[t], az = P[t + 5] - P[t + 2], bx = P[t + 6] - P[t], bz = P[t + 8] - P[t + 2];
    const ny = az * bx - ax * bz;
    if (ny > 0) { for (let k = 0; k < 3; k++) { const tmp = P[t + 3 + k]; P[t + 3 + k] = P[t + 6 + k]; P[t + 6 + k] = tmp; } const ui = (t / 9) * 6; const u1 = U[ui + 3]; U[ui + 3] = U[ui + 5]; U[ui + 5] = u1; const u0 = U[ui + 2]; U[ui + 2] = U[ui + 4]; U[ui + 4] = u0; }
  }
  CEIL.addRaw(M.cove, P, Nn, U, 1);
  for (let i = 0; i < 8; i++) { const t = i / 8 * Math.PI * 2; downlight(CEIL, cx + Math.cos(t) * W * 0.44, cz + Math.sin(t) * D * 0.43, H - 0.505); }
}

// ============================================================ GUEST BEDROOM
function guest() {
  ctx.room = 'guest';
  const zf = 3.667, cx = 69.08;
  box(M.fluteBeige, 5.56, H - 0.75, 0.14, cx, 0, zf + 0.07);
  box(M.marbleAmber, 1.7, H - 0.75, 0.16, 65.45, 0, zf + 0.08);
  box(M.marbleAmber, 1.7, H - 0.75, 0.16, 72.71, 0, zf + 0.08);
  box(M.ledStrip, 0.04, H - 0.95, 0.04, 66.3, 0.1, zf + 0.17); box(M.ledStrip, 0.04, H - 0.95, 0.04, 71.86, 0.1, zf + 0.17);
  at(cx, zf + 0.34, 0, () => headboardChannel(6.6, 3.2, 0.4, M.fabricBeige, 1.0, 11));
  at(cx, zf + 0.54 + 3.415, 0, () => bed({ w: 6.0, l: 6.83, baseMat: M.fabricBeige, throwMat: M.fabricRust, accent: M.fabricRust }));
  at(64.55, 4.55, 0, () => { nightstand({ w: 1.5, d: 1.3, h: 1.9, body: M.creamLacquer }); vase(0.45, M.potWhite, 0.2, 1.9, 0, 'flowers'); });
  at(73.6, 4.55, 0, () => { nightstand({ w: 1.5, d: 1.3, h: 1.9, body: M.creamLacquer }); smallPlant(0.2, 1.9, 0, 0.3); });
  at(cx, 11.85, 0, () => bench(4.5, 1.4, 1.5, M.fabricBeige));
  rug(9.6, 8.2, M.rugGuest, cx, 8.6);
  // TV wall (front −z)
  box(M.marbleRust, 5.4, H - 0.75, 0.18, 69.1, 0, 18.75 - 0.09);
  box(M.gold, 0.08, H - 0.75, 0.05, 66.38, 0, 18.55); box(M.gold, 0.08, H - 0.75, 0.05, 71.82, 0, 18.55);
  box(M.ledStrip, 5.2, 0.04, 0.04, 69.1, H - 0.95, 18.55);
  tv(4.0, 2.3, M.screenOff, 69.1, 6.4, 18.56 - 0.07, PI);
  at(69.1, 18.57 - 0.65, PI, () => {
    box(M.creamLacquer, 5.0, 1.0, 1.3, 0, 0.9, 0);
    flat(M.halo, 5.8, 2.2, 0, 0.02, 0.2);
    for (let i = 0; i < 3; i++) drawer(1.62, 0.9, 1.15, -1.66 + i * 1.66, 0.95, 0.63, M.creamLacquer, M.gold, 'TV unit drawer');
    col(5.0, 1.3, 0, 0, 0, 0, 1.9);
    vase(0.5, M.potDark, -2.0, 1.9, 0, 'pampas');
  });
  // wardrobe left of TV (front −z)
  at(73.96, 17.75, PI, () => {
    box(M.creamLacquer, 2.9, 8.0, 2.0, 0, 0, 0);
    hangingClothes(2.6, 0, 7.2, -0.1, 0.35);
    cabDoor(1.44, 7.8, -0.73, 0.1, 1.02, false, M.creamLacquer, 'wardrobe', { round: true, handleMat: M.gold });
    cabDoor(1.44, 7.8, 0.73, 0.1, 1.02, true, M.creamLacquer, 'wardrobe', { round: true, handleMat: M.gold });
    col(2.9, 2.0, 0, 0, 0, 0, 8);
  });
  // open lit shelves right of TV
  at(64.95, 18.25, PI, () => {
    glassWardrobe(2.5, 8.0, 1.0, { shelvesOnly: true, nDoors: 0 });
    books(5, -0.9, 1.65, 0, 0.13); vase(0.45, M.potWhite, 0.6, 3.25, 0); smallPlant(0, 4.85, 0, 0.35, M.potWhite, 'trail'); books(3, 0.2, 6.45, 0, 0.13);
  });
  // dressing table + arched mirror on left wall (front +x)
  at(63.5, 9.9, HP, () => {
    box(M.white, 3.4, 0.15, 1.5, 0, 2.45, 0);
    drawer(1.4, 0.4, 1.3, -0.85, 2.0, 0.72, M.white, M.gold, 'dressing table drawer');
    drawer(1.4, 0.4, 1.3, 0.85, 2.0, 0.72, M.white, M.gold, 'dressing table drawer');
    box(M.white, 3.4, 0.45, 1.45, 0, 1.98, -0.02);
    for (const sx of [-1.6, 1.6]) box(M.gold, 0.08, 1.98, 0.08, sx, 0, 0.6);
    vpanel(archShape(1.9, 3.8), 0.08, M.blackMetal, 0, 5.0, -0.7);
    vpanel(archShape(1.7, 3.6), 0.1, M.mirror, 0, 4.98, -0.68);
    col(3.4, 1.5, 0, 0, 0, 0, 2.6);
    smallPlant(1.3, 2.6, 0, 0.3, M.potWhite);
  });
  at(63.75, 9.9, 0, () => stool(0.6, 1.25, M.fabricCream));
  // armchairs near the window
  at(74.0, 11.1, 0, () => boucleChair());
  at(74.0, 14.0, PI, () => boucleChair());
  at(74.1, 12.55, 0, () => roundTable(0.6, 1.7, M.white, M.gold));
  at(75.417, 11.208, -HP, () => windowDressing(-4.0, 4.0, 0));
  ceil(() => {
    coveTray(CEIL, [62.75, 75.417, 3.667, 18.75], { band: 1.5 });
    fan(69.08, 11.2, { blade: M.darkWood, light: true });
    pendantGlobe(64.55, 4.55, 4.7, 0.3);
    pendantGlobe(73.6, 4.55, 4.7, 0.3);
  });
  lamp(69, 8.2, 8, 0.6); lamp(69, 8.2, 15.5, 0.6);
}

// ============================================================ GUEST TOILET
function guestToilet() {
  ctx.room = 'gtoilet';
  box(M.leafTile, 0.03, H - 0.05, 4.916, 52.432, 0, 6.125);
  box(M.glassClear, 0.04, 7.2, 3.133, 55.9, 0, 5.233);
  box(M.blackMatte, 0.08, 0.06, 3.133, 55.9, 7.2, 5.233);
  aabbCol(55.85, 55.95, 3.667, 6.8, 0, 7.2, 'glass');
  at(52.417, 6.1, HP, () => { rainShower(0, 8.0, 0, 1.5); handShower(-0.7, 3.3, 0); });
  at(54.2, 3.667, 0, () => niche(1.5, 1.1, 0, 4.3, 0, 0, true));
  box(M.steel, 0.12, 0.012, 4.6, 53.1, 0, 6.1);
  at(57.6, 3.667, 0, () => { wcWallHung(); healthFaucet(1.0, 2.7, 0.05); niche(1.8, 0.9, 0, 4.6, 0, 0, true); });
  at(57.9, 8.583, PI, () => { vanity({ w: 2.5, d: 1.45 }); backlitMirror(2.0, 2.6, 0, 6.5, 0.03); });
  at(62.0, 7.7, -HP, () => towel(0, 5.6, 0));
  ceil(() => { coveTray(CEIL, [52.417, 62.0, 3.667, 8.583], { band: 0.5, drop: 0.3, dlStep: 4 }); });
  lamp(57.5, 8.3, 6.1, 0.5);
}

// ============================================================ GAMING ROOM
function gaming() {
  ctx.room = 'gaming';
  box(M.panelAcoustic, 8.0, 7.4, 0.15, 56.5, 0.8, 19.575);
  put(boxGeo(0.28, 8.6, 0.05), M.taupe, 53.4, 4.5, 19.66, 0, 0, 0.42);
  box(M.oak, 1.0, 7.4, 1.0, 61.1, 0.8, 20.0);
  for (let i = 1; i < 5; i++) box(M.shelfLED, 0.9, 0.03, 0.9, 61.1, 0.8 + i * 1.5, 20.0);
  smallPlant(61.1, 3.85, 20.0, 0.3, M.potWhite, 'trail'); books(4, 60.85, 5.35, 20.0, 0.1);
  tv(5.4, 3.05, M.tvNebula, 56.5, 6.55, 19.65 + 0.07);
  box(M.white, 6.0, 0.12, 1.45, 56.5, 1.5, 20.3);
  box(M.oak, 6.0, 0.6, 1.35, 56.5, 0.9, 20.25);
  flat(M.halo, 6.8, 2.2, 56.5, 0.02, 20.6);
  drawer(2.9, 0.55, 1.2, 55.0, 0.93, 20.94, M.oak, null, 'console drawer');
  drawer(2.9, 0.55, 1.2, 58.0, 0.93, 20.94, M.oak, null, 'console drawer');
  col(6.0, 1.45, 56.5, 20.25, 0, 0, 1.7);
  cyl(M.glassBronze, 0.12, 0.14, 0.4, 54.0, 1.62, 20.3);
  box(M.fabricRust, 0.25, 0.6, 0.2, 58.8, 1.62, 20.3); sph(M.fabricRust, 0.14, 58.8, 2.35, 20.3);
  smallPlant(59.2, 1.62, 20.4, 0.32, M.potWhite, 'trail');
  // desk on outer wall (front −z → person faces +z)
  at(62.8, 28.88, PI, () => {
    box(M.white, 6.0, 0.1, 2.4, 0, 2.4, 0);
    for (const sx of [-2.25, 2.25]) {
      box(M.navy, 1.4, 2.35, 2.2, sx, 0.05, 0.05);
      for (let i = 0; i < 3; i++) drawer(1.3, 0.7, 1.9, sx, 0.1 + i * 0.76, 1.16, M.navy, M.steel, 'desk drawer');
    }
    box(M.blackMetal, 0.3, 0.05, 0.4, 0.3, 2.5, -0.55); box(M.blackMetal, 0.08, 0.7, 0.08, 0.3, 2.5, -0.6);
    box(M.black, 2.9, 1.25, 0.1, 0.3, 3.1, -0.55); panel(M.monitor, 2.8, 1.15, 0.3, 3.725, -0.495);
    box(M.black, 1.5, 0.05, 0.5, 0.3, 2.5, 0.4); box(M.black, 0.2, 0.04, 0.3, 1.4, 2.5, 0.45);
    box(M.black, 0.8, 1.6, 1.6, -2.4, 2.5, -0.3);
    box(M.rgb, 0.03, 1.4, 0.03, -2.0, 2.6, 0.2); box(M.rgb2, 0.03, 1.4, 0.03, -2.0, 2.6, -0.8);
    for (let i = 0; i < 3; i++) put(new THREE.TorusGeometry(0.18, 0.025, 6, 20), i === 1 ? M.rgb2 : M.rgb, -1.98, 2.95 + i * 0.42, -0.3, 0, HP, 0);
    box(M.glassClear, 0.02, 1.5, 1.5, -1.99, 2.55, -0.3);
    for (const y of [5.0, 6.4]) { box(M.oak, 4.6, 0.15, 0.9, 0.3, y, -0.75); box(M.shelfLED, 4.4, 0.02, 0.05, 0.3, y - 0.02, -0.35); }
    books(6, -1.6, 5.15, -0.75, 0.12); smallPlant(1.9, 5.15, -0.75, 0.3, M.potWhite, 'trail');
    box(M.white, 0.25, 0.5, 0.2, 0.9, 6.55, -0.75); sph(M.white, 0.13, 0.9, 7.15, -0.75);
    frameArt(0.8, 1.0, M.art3, -0.6, 7.6, -1.15, 0, M.black);
    col(6.0, 2.4, 0, 0, 0, 0, 2.5);
    blob(6.4, 2.8, 0, 0);
  });
  at(62.8, 26.4, 0, () => gamingChair());
  at(56.0, 25.4, PI, () => beanBag());
  rug(8.6, 5.6, M.rugGaming, 56.5, 25.0);
  at(58.7, 26.4, 0, () => { roundTable(0.55, 1.5, M.white, M.blackMetal); smallPlant(0, 1.5, 0, 0.3, M.potWhite); });
  for (let k = 0; k < 3; k++) frameArt(1.4, 1.95, M.poster[k], 50.5 + k * 1.85, 6.6, 30.04, PI, M.black);
  at(65.0, 20.35, 0, () => plant({ kind: 'tall', s: 0.85, pot: M.potWhite }));
  ceil(() => {
    for (let i = 0; i < 3; i++) ledLine(49 + i * 4, 20.5, 55 + i * 4, 29.2);
    for (const [x, z] of [[50, 22], [57, 21], [63, 22], [53, 28], [60, 28]]) downlight(CEIL, x, z);
    fan(56.5, 24.8, { blade: M.blackMatte, light: false });
  });
  lamp(53, 8.0, 24.8, 0.6); lamp(61, 8.0, 24.8, 0.6);
}

// ============================================================ BALCONY
function balcony() {
  ctx.room = 'balcony';
  box(M.glassClear, 0.04, 3.4, 11.3, 78.2, 0, 24.42);
  box(M.blackMetal, 0.14, 0.12, 11.4, 78.2, 3.4, 24.42);
  for (let i = 0; i <= 5; i++) box(M.blackMetal, 0.1, 3.4, 0.1, 78.2, 0, 18.8 + i * 2.25);
  box(M.glassClear, 2.15, 3.4, 0.04, 77.25, 0, 18.86);
  box(M.blackMetal, 2.2, 0.12, 0.14, 77.25, 3.4, 18.86);
  aabbCol(78.05, 78.6, 18.6, 30.2, 0, 6, 'rail');
  aabbCol(76.1, 78.6, 18.6, 19.0, 0, 6, 'rail');
  // planter box (2'-8" × 2'-10")
  box(M.potStone, 2.666, 2.0, 2.833, 77.0, 0, 28.667);
  box(M.soil, 2.5, 0.05, 2.65, 77.0, 1.95, 28.667);
  col(2.666, 2.833, 77.0, 28.667, 0, 0, 2);
  at(76.6, 28.2, 0, () => plant({ s: 0.8, kind: 'bush', potH: 1.95, potR: 0.01, pot: M.soil }));
  at(77.4, 29.2, 0, () => plant({ s: 0.7, kind: 'tall', potH: 1.95, potR: 0.01, pot: M.soil }));
  at(71.6, 22.6, 0.5, () => armchair({ seat: M.fabricCream, frame: M.rattan, back: M.rattan }));
  at(74.6, 25.6, PI + 0.5, () => armchair({ seat: M.fabricCream, frame: M.rattan, back: M.rattan }));
  at(73.1, 24.1, 0, () => { roundTable(0.8, 1.5, M.potStone, M.blackMetal); smallPlant(0, 1.5, 0, 0.3, M.potWhite); });
  at(77.3, 20.2, 0, () => plant({ s: 0.75, kind: 'bush', pot: M.potDark }));
  at(77.3, 22.6, 0, () => plant({ s: 0.6, kind: 'tall', pot: M.potStone }));
  ceil(() => { downlight(CEIL, 70, 22); downlight(CEIL, 74, 27); });
  lamp(72, 8.5, 24, 0.5);
}

// ============================================================ CORRIDOR, LOBBY, NICHE
function corridorLobby() {
  ctx.room = 'corridor';
  at(55.25, 18.25, PI, () => {
    box(M.walnut, 4.5, 0.12, 1.0, 0, 2.7, 0);
    for (const sx of [-2.1, 2.1]) box(M.gold, 0.08, 2.7, 0.8, sx, 0, 0);
    box(M.walnut, 4.3, 0.06, 0.85, 0, 0.6, 0);
    vase(0.6, M.potStone, -1.3, 2.82, 0, 'pampas'); books(3, 0.6, 2.82, 0, 0.3);
    col(4.5, 1.0, 0, 0, 0, 0, 2.8);
  });
  frameArt(3.2, 2.2, M.art2, 55.25, 6.8, 18.71, PI);
  ceil(() => {
    coveTray(CEIL, [46.917, 62.0, 14.0, 18.75], { band: 0.9, dlStep: 3.5 });
    coveTray(CEIL, [27.208, 31.208, 7.875, 13.0], { band: 0.7, dlStep: 3 });
  });
  lamp(54, 8.2, 16.4, 0.6); lamp(29.2, 8.2, 10.4, 0.4);
  // storage inside the niche
  ctx.room = 'niche';
  box(M.oak, 9.58, 8.2, 0.08, 57.208, 0, 9.0);
  box(M.oak, 9.58, 0.12, 1.6, 57.208, 0, 9.76); box(M.oak, 9.58, 0.1, 1.6, 57.208, 8.1, 9.76);
  for (const x of [55.0, 59.4]) box(M.oak, 0.06, 8.1, 1.55, x, 0.1, 9.78);
  for (let i = 1; i < 6; i++) box(M.oak, 9.4, 0.06, 1.5, 57.208, i * 1.35, 9.8);
  box(M.shelfLED, 9.4, 0.03, 0.05, 57.208, 8.0, 10.5);
  for (let i = 0; i < 12; i++) { const x = 53 + (i % 6) * 1.5, y = (Math.floor(i / 6) + 1) * 1.35 + 0.06; rbox([M.linen, M.fabricBeige, M.fabricGrey][i % 3], 1.2, 0.5, 1.1, 0.06, x, y, 9.85); }
  for (let i = 0; i < 6; i++) box([M.cream, M.fabricBrown, M.white][i % 3], 1.2, 0.8, 1.2, 53 + i * 1.5, 4.1, 9.85);
  for (let i = 0; i < 8; i++) box([M.black, M.fabricBrown, M.white, M.navy][i % 4], 0.45, 0.35, 0.95, 53.0 + i * 1.1, 0.06, 9.9);
  col(9.58, 1.6, 57.208, 9.76, 0, 0, 8.2);
  ceil(() => downlight(CEIL, 57.2, 11.4));
}

// ============================================================ ENTRY / STAIR HALL (shared)
function entry() {
  ctx.room = 'entry';
  at(45.35, 9.625, 0, () => {
    box(M.greige, 3.0, 2.8, 1.0, 0, 0, 0);
    cabDoor(1.48, 2.6, -0.75, 0.1, 0.52, false, M.greige, 'shoe cabinet', { handleMat: M.brass, handleY: 0.85 });
    cabDoor(1.48, 2.6, 0.75, 0.1, 0.52, true, M.greige, 'shoe cabinet', { handleMat: M.brass, handleY: 0.85 });
    col(3.0, 1.0, 0, 0, 0, 0, 2.8);
    vase(0.5, M.potStone, -0.9, 2.8, 0, 'pampas');
  });
  ceil(() => { downlight(CEIL, 47.6, 11.2); downlight(CEIL, 45.0, 11.2); });
  box(M.brass, 0.5, 0.7, 0.12, 51.6, 5.0, 11.2);
  lamp(47.6, 8.4, 11.2, 0.6); lamp(47.6, 18.5, 4.8, 0.8); lamp(47.6, 12.5, 11.2, 0.3);
}
