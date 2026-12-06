import * as THREE from 'three';
import * as TX from './textures.js';

export const M = {};
export const T = {};
export const LAMP_MATS = [];   // materials that glow when lamps are on: {mat, on:Color, off:Color, kind}

const std = (o) => new THREE.MeshStandardMaterial(o);
function col(hex) { return new THREE.Color(hex); }

export function lampMat(onHex, offHex = '#d9d4cc', opts = {}) {
  const m = new THREE.MeshBasicMaterial({ color: col(offHex), ...opts });
  LAMP_MATS.push({ mat: m, on: col(onHex), off: col(offHex), kind: 'basic' });
  m.userData.noShadow = true;
  return m;
}
export function glowMat(map, hex = '#ffcf8a', opts = {}) {
  const m = new THREE.MeshBasicMaterial({ map, color: col(hex), transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide, ...opts });
  LAMP_MATS.push({ mat: m, kind: 'glow', max: opts.max ?? 0.9 });
  m.userData.noShadow = true;
  return m;
}

export function initMaterials(renderer) {
  TX.setMaxAniso(renderer.capabilities.getMaxAnisotropy());
  // ---------- textures ----------
  T.marble = TX.marble({ base: '#efe9e1', veinCol: 'rgba(150,140,128,1)', seed: 2, sizeFt: 4 });
  T.marbleWarm = TX.marble({ base: '#ecdfcc', veinCol: 'rgba(160,138,110,1)', gold: 'rgba(196,160,96,1)', seed: 4, sizeFt: 4 });
  T.marbleLight = TX.marble({ base: '#f1ebe3', veinCol: 'rgba(170,160,150,1)', seed: 6, veins: 4, sizeFt: 3 });
  T.marbleSlab = TX.marble({ base: '#e9e2d8', veinCol: 'rgba(130,122,112,1)', seed: 8, veins: 9, sizeFt: 6, joint: null });
  T.marbleCounter = TX.marble({ base: '#ebe3d7', veinCol: 'rgba(140,128,112,1)', gold: 'rgba(190,160,110,1)', seed: 10, veins: 8, sizeFt: 5, joint: null, size: 512 });
  T.marbleBlack = TX.marble({ base: '#1d1c1b', cloudCols: ['rgba(60,58,55,A)', 'rgba(0,0,0,A)'], veinCol: 'rgba(235,230,220,1)', gold: 'rgba(200,170,110,1)', seed: 12, veins: 8, minor: 25, sizeFt: 4, joint: null, dark: true, size: 512 });
  T.marbleRust = TX.marble({ base: '#9a5a3e', cloudCols: ['rgba(190,120,80,A)', 'rgba(90,40,25,A)', 'rgba(220,160,120,A)'], veinCol: 'rgba(250,235,215,1)', seed: 14, veins: 9, minor: 20, sizeFt: 4, joint: null, size: 512 });
  T.marbleAmber = TX.marble({ base: '#c79a6a', cloudCols: ['rgba(230,190,140,A)', 'rgba(140,90,50,A)'], veinCol: 'rgba(255,245,230,1)', seed: 16, veins: 7, sizeFt: 4, joint: null, size: 512 });
  T.wood = TX.wood({ base: [28, 42, 44], seed: 3, sizeFt: 4 });
  T.wood2 = TX.wood({ base: [30, 34, 50], seed: 5, sizeFt: 4 });
  T.walnut = TX.woodVeneer({ base: [24, 42, 28], seed: 9 });
  T.oak = TX.woodVeneer({ base: [33, 38, 58], seed: 19 });
  T.darkWood = TX.woodVeneer({ base: [22, 32, 21], seed: 29 });
  T.teak = TX.woodVeneer({ base: [27, 52, 32], seed: 39 });
  T.fabricCream = TX.fabric({ base: '#e6dccd', seed: 5 });
  T.fabricBeige = TX.fabric({ base: '#cbb79b', seed: 6 });
  T.fabricTaupe = TX.fabric({ base: '#a9927a', seed: 7 });
  T.fabricPink = TX.fabric({ base: '#c98a83', seed: 8, weave: 0.12 });
  T.fabricNavy = TX.fabric({ base: '#2b3550', seed: 9 });
  T.fabricGrey = TX.fabric({ base: '#8e8a86', seed: 10 });
  T.fabricRust = TX.fabric({ base: '#b06038', seed: 11 });
  T.fabricBrown = TX.fabric({ base: '#6e5038', seed: 12 });
  T.linen = TX.fabric({ base: '#f3eee6', seed: 13, weave: 0.05 });
  T.granite = TX.granite({ base: '#8d857a' });
  T.graniteDark = TX.granite({ base: '#3e3a36', seed: 12 });
  T.utilTile = TX.tiles({ base: '#d8cfc0', grout: '#b3a898', tw: 2, th: 2, sizeFt: 4, var: 8 });
  T.bathFloor = TX.tiles({ base: '#d9ccb6', grout: '#b9aa92', tw: 2, th: 2, sizeFt: 4, marbleVeins: 5, veinCol: 'rgba(170,140,100,1)', seed: 17 });
  T.bathWall = TX.tiles({ base: '#e6d9c3', grout: '#cbbba1', tw: 2, th: 4, sizeFt: 4, marbleVeins: 7, veinCol: 'rgba(185,150,95,1)', seed: 18 });
  T.leafTile = TX.leafTile({});
  T.deck = TX.wood({ base: [26, 30, 38], seed: 23, sizeFt: 3, planks: 6, gap: 'rgba(20,15,10,0.7)' });
  T.space = TX.spaceWallpaper({});
  T.floral = TX.floralWall({});
  T.panelBeige = TX.panelGrid({ base: '#d8c6aa', cols: 2, rows: 2, sizeFt: 4 });
  T.panelAcoustic = TX.panelGrid({ base: '#d9cdbd', cols: 1, rows: 1, sizeFt: 2, joint: 'rgba(120,100,80,0.25)' });
  T.flute = TX.fluteNormal({}); T.flute.repeat.set(0.55, 1);
  T.plasterExt = TX.plaster({ base: '#e7dfd2', sizeFt: 6, amount: 12 });
  T.blob = TX.radialBlob();
  T.glowStrip = TX.glowStrip();
  T.radialGlow = TX.radialGlow();
  T.facade = TX.facade();
  T.grass = TX.grass();

  // ---------- floors ----------
  M.marble = std({ map: T.marble, roughness: 0.14, metalness: 0, envMapIntensity: 1.0 });
  M.marbleLight = std({ map: T.marbleLight, roughness: 0.16, envMapIntensity: 1.0 });
  M.wood = std({ map: T.wood, roughness: 0.42, envMapIntensity: 0.6 });
  M.wood2 = std({ map: T.wood2, roughness: 0.45, envMapIntensity: 0.6 });
  M.granite = std({ map: T.granite, roughness: 0.35 });
  M.utilTile = std({ map: T.utilTile, roughness: 0.75 });
  M.bathFloor = std({ map: T.bathFloor, roughness: 0.35, envMapIntensity: 0.8 });
  M.deck = std({ map: T.deck, roughness: 0.7 });
  M.threshold = std({ map: T.graniteDark, roughness: 0.25 });

  // ---------- walls ----------
  const paint = (hex, rough = 0.92) => std({ color: col(hex), roughness: rough, envMapIntensity: 0.35 });
  M.pLiving = paint('#efe6da');
  M.pCommon = paint('#e0d8cb');
  M.pUtility = paint('#ebe5db');
  M.pCloset = paint('#eadfd0');
  M.pMaster = paint('#e9dccb');
  M.pKids = paint('#f2e3d8');
  M.pGuest = paint('#eadccb');
  M.pGaming = paint('#e7e2da');
  M.pExt = std({ map: T.plasterExt, roughness: 0.95, envMapIntensity: 0.3 });
  M.tile = std({ map: T.bathWall, roughness: 0.25, envMapIntensity: 0.8 });
  M.reveal = paint('#ece4d8');
  M.wallCap = std({ color: col('#4a4540'), roughness: 0.9 });
  M.ceiling = std({ color: col('#f4f1ec'), roughness: 0.95, envMapIntensity: 0.3 });
  M.ceilingWarm = std({ color: col('#f2ebe0'), roughness: 0.95, envMapIntensity: 0.3 });
  M.skirting = std({ color: col('#e8e0d4'), roughness: 0.5 });
  M.skirtingDark = std({ color: col('#4b3a2c'), roughness: 0.5 });

  // ---------- finishes ----------
  M.marbleSlab = std({ map: T.marbleSlab, roughness: 0.12, envMapIntensity: 1.0 });
  M.marbleWarm = std({ map: T.marbleWarm, roughness: 0.15, envMapIntensity: 1.0 });
  M.counter = std({ map: T.marbleCounter, roughness: 0.12, envMapIntensity: 1.0 });
  M.marbleBlack = std({ map: T.marbleBlack, roughness: 0.1, envMapIntensity: 1.1 });
  M.marbleRust = std({ map: T.marbleRust, roughness: 0.15, envMapIntensity: 1.0 });
  M.marbleAmber = std({ map: T.marbleAmber, roughness: 0.18, envMapIntensity: 1.0 });
  M.leafTile = std({ map: T.leafTile, roughness: 0.25, envMapIntensity: 0.8 });
  M.space = std({ map: T.space, roughness: 0.85 });
  M.floral = std({ map: T.floral, roughness: 0.8 });
  M.panelBeige = std({ map: T.panelBeige, roughness: 0.55, envMapIntensity: 0.5 });
  M.panelAcoustic = std({ map: T.panelAcoustic, roughness: 0.9 });
  M.fluteBeige = std({ color: col('#e3d3bc'), normalMap: T.flute, roughness: 0.6 });
  M.fluteWood = std({ color: col('#c9a77f'), map: T.oak, normalMap: T.flute, roughness: 0.55 });
  M.fluteTaupe = std({ color: col('#a59482'), normalMap: T.flute, roughness: 0.55 });
  M.blueGrid = std({ color: col('#7f9fc4'), roughness: 0.75 });
  M.blueGridStrip = std({ color: col('#90add0'), roughness: 0.7 });

  // ---------- furniture ----------
  M.walnut = std({ map: T.walnut, roughness: 0.45, envMapIntensity: 0.6 });
  M.oak = std({ map: T.oak, roughness: 0.5 });
  M.darkWood = std({ map: T.darkWood, roughness: 0.45 });
  M.teak = std({ map: T.teak, roughness: 0.4 });
  M.doorDark = std({ color: col('#e8dccd'), map: T.darkWood, roughness: 0.42, envMapIntensity: 0.7 });
  M.doorGrey = std({ color: col('#6c6b69'), roughness: 0.4 });
  M.greige = std({ color: col('#cbbfae'), roughness: 0.5, envMapIntensity: 0.5 });
  M.greigeDark = std({ color: col('#a8998a'), roughness: 0.5 });
  M.taupe = std({ color: col('#8f8172'), roughness: 0.5 });
  M.cream = std({ color: col('#efe6d6'), roughness: 0.45, envMapIntensity: 0.5 });
  M.creamLacquer = std({ color: col('#efe7da'), roughness: 0.25, envMapIntensity: 0.7 });
  M.white = std({ color: col('#f6f4ef'), roughness: 0.35 });
  M.whiteGloss = std({ color: col('#fbfaf7'), roughness: 0.12, envMapIntensity: 1.0 });
  M.ceramic = std({ color: col('#fbfbf8'), roughness: 0.08, envMapIntensity: 1.0 });
  M.navy = std({ color: col('#26314b'), roughness: 0.5 });
  M.black = std({ color: col('#1b1b1c'), roughness: 0.4 });
  M.blackMatte = std({ color: col('#202022'), roughness: 0.7 });
  M.blackMetal = std({ color: col('#1c1c1d'), roughness: 0.35, metalness: 0.6 });
  M.gold = std({ color: col('#e3c07a'), roughness: 0.28, metalness: 1.0, envMapIntensity: 1.6 });
  M.brass = std({ color: col('#b8924f'), roughness: 0.3, metalness: 1.0 });
  M.steel = std({ color: col('#c9c9c7'), roughness: 0.25, metalness: 1.0, envMapIntensity: 1.1 });
  M.chrome = std({ color: col('#e8e8e8'), roughness: 0.08, metalness: 1.0, envMapIntensity: 1.2 });
  M.mirror = std({ color: col('#f4f6f7'), roughness: 0.03, metalness: 1.0, envMapIntensity: 2.2 });
  M.glass = std({ color: col('#d7e6ea'), roughness: 0.05, metalness: 0, transparent: true, opacity: 0.16, envMapIntensity: 1.3, depthWrite: false });
  M.glassBronze = std({ color: col('#6b5137'), roughness: 0.08, transparent: true, opacity: 0.35, envMapIntensity: 1.2, depthWrite: false });
  M.glassFrost = std({ color: col('#eef2f2'), roughness: 0.6, transparent: true, opacity: 0.75 });
  M.glassClear = std({ color: col('#e5f1f3'), roughness: 0.03, transparent: true, opacity: 0.12, envMapIntensity: 1.3, depthWrite: false });
  for (const g of [M.glass, M.glassBronze, M.glassClear, M.glassFrost]) { g.userData.noShadow = true; g.side = THREE.DoubleSide; }
  M.fabricCream = std({ map: T.fabricCream, roughness: 0.95 });
  M.fabricBeige = std({ map: T.fabricBeige, roughness: 0.95 });
  M.fabricTaupe = std({ map: T.fabricTaupe, roughness: 0.95 });
  M.fabricPink = std({ map: T.fabricPink, roughness: 0.9 });
  M.fabricNavy = std({ map: T.fabricNavy, roughness: 0.95 });
  M.fabricGrey = std({ map: T.fabricGrey, roughness: 0.95 });
  M.fabricRust = std({ map: T.fabricRust, roughness: 0.95 });
  M.fabricBrown = std({ map: T.fabricBrown, roughness: 0.95 });
  M.linen = std({ map: T.linen, roughness: 0.95 });
  M.rattan = std({ color: col('#b48a5a'), roughness: 0.8 });
  M.leaf = std({ color: col('#4d6b34'), roughness: 0.7, side: THREE.DoubleSide });
  M.leafLight = std({ color: col('#6f8a45'), roughness: 0.7, side: THREE.DoubleSide });
  M.leafDark = std({ color: col('#34502a'), roughness: 0.7, side: THREE.DoubleSide });
  M.soil = std({ color: col('#3b2d22'), roughness: 1 });
  M.potWhite = std({ color: col('#e9e4dc'), roughness: 0.6 });
  M.potStone = std({ color: col('#bfb4a4'), roughness: 0.85 });
  M.potDark = std({ color: col('#3b3632'), roughness: 0.6 });
  M.flower = std({ color: col('#fbf8f2'), roughness: 0.8 });
  M.pampas = std({ color: col('#d8c09a'), roughness: 0.9 });
  M.curtain = std({ color: col('#d8c6ad'), roughness: 0.95, side: THREE.DoubleSide });
  M.sheer = std({ color: col('#f4efe6'), roughness: 0.9, side: THREE.DoubleSide, transparent: true, opacity: 0.55, depthWrite: false });
  M.sheer.userData.noShadow = true;
  M.book1 = std({ color: col('#8c5a3c'), roughness: 0.8 });
  M.book2 = std({ color: col('#d8cbb3'), roughness: 0.8 });
  M.book3 = std({ color: col('#3d4a5c'), roughness: 0.8 });
  M.clothes1 = std({ color: col('#f1ece4'), roughness: 0.95 });
  M.clothes2 = std({ color: col('#b9a68c'), roughness: 0.95 });
  M.clothes3 = std({ color: col('#5a5550'), roughness: 0.95 });
  M.clothes4 = std({ color: col('#8f9aa6'), roughness: 0.95 });
  M.rubber = std({ color: col('#2a2a2a'), roughness: 0.9 });
  M.appliance = std({ color: col('#d8d8d6'), roughness: 0.3, metalness: 0.7 });
  M.screenOff = std({ color: col('#0b0c0e'), roughness: 0.08, envMapIntensity: 1.0 });
  M.blob = new THREE.MeshBasicMaterial({ map: T.blob, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 });
  M.blob.userData.noShadow = true;
  M.rugLiving = std({ map: TX.rug({ base: '#d6cbbb', border: '#c2b39e', seed: 61 }), roughness: 1 });
  M.rugMaster = std({ map: TX.rug({ base: '#cfc6ba', border: '#a99d8d', seed: 62, pattern: 'lines' }), roughness: 1 });
  M.rugKids = std({ map: TX.rug({ base: '#ece2d5', border: '#e2d4c3', seed: 63 }), roughness: 1 });
  M.rugGuest = std({ map: TX.rug({ base: '#d7c7b3', border: '#b49d82', seed: 64, pattern: 'lines' }), roughness: 1 });
  M.rugGaming = std({ map: TX.rug({ base: '#d6d1c9', border: '#bdb6ac', seed: 65 }), roughness: 1 });
  M.rugDining = std({ map: TX.rug({ base: '#cfc3b2', border: '#b8a993', seed: 66, pattern: 'lines' }), roughness: 1 });
  M.extPaint = M.pExt;
  M.facade = std({ map: T.facade, roughness: 0.9 });
  M.grass = std({ map: T.grass, roughness: 1 });
  M.road = std({ color: col('#5d5a55'), roughness: 0.95 });
  M.tree = std({ color: col('#4f6a33'), roughness: 0.9, flatShading: true });
  M.tree2 = std({ color: col('#3d5a2a'), roughness: 0.9, flatShading: true });
  M.trunk = std({ color: col('#5b4632'), roughness: 1 });
  M.building = std({ map: T.facade, roughness: 0.9 });

  // screens / art (unlit)
  M.tvMountain = new THREE.MeshBasicMaterial({ map: TX.mountainScreen({}) }); M.tvMountain.map.colorSpace = THREE.SRGBColorSpace;
  M.tvNebula = new THREE.MeshBasicMaterial({ map: TX.nebulaScreen({}) }); M.tvNebula.map.colorSpace = THREE.SRGBColorSpace;
  M.monitor = new THREE.MeshBasicMaterial({ map: TX.nebulaScreen({ seed: 83, hue: 285 }) }); M.monitor.map.colorSpace = THREE.SRGBColorSpace;
  const art = (o) => { const t = TX.abstractArt(o); t.colorSpace = THREE.SRGBColorSpace; return std({ map: t, roughness: 0.85 }); };
  M.art1 = art({ seed: 91 });
  M.art2 = art({ seed: 92, palette: ['#d6b48c', '#7a5c44', '#f1e9dc', '#a37a55', '#2e2a26'] });
  M.art3 = art({ seed: 93, palette: ['#9eb0a3', '#5f6e66', '#efe8dc', '#c8b59b', '#3a3a36'] });
  M.artLandscape = std({ map: (() => { const t = TX.mountainScreen({ seed: 77, dusk: false }); t.colorSpace = THREE.SRGBColorSpace; return t; })(), roughness: 0.8 });
  M.poster = [0, 1, 2].map(k => { const t = TX.neonPoster({ kind: k }); t.colorSpace = THREE.SRGBColorSpace; return new THREE.MeshBasicMaterial({ map: t }); });

  // ---------- lamps / glow ----------
  M.cove = glowMat(T.glowStrip, '#ffc98a', { max: 0.85 });
  M.coveCool = glowMat(T.glowStrip, '#ffd9b0', { max: 0.7 });
  M.halo = glowMat(T.radialGlow, '#ffcf96', { max: 0.55 });
  M.ledStrip = lampMat('#fff1d6', '#d8d3ca');
  M.downlight = lampMat('#fff6e8', '#d9d6d0');
  M.bulb = lampMat('#ffe2b0', '#d8d2c8');
  M.lampShade = lampMat('#fbe6c4', '#e8e1d6');
  M.amberGlass = std({ color: col('#7a4e24'), roughness: 0.1, transparent: true, opacity: 0.7, emissive: col('#ff9a3c'), emissiveIntensity: 0 });
  LAMP_MATS.push({ mat: M.amberGlass, kind: 'emissive', max: 1.6 });
  M.globe = std({ color: col('#f4f0ea'), roughness: 0.4, emissive: col('#ffdcae'), emissiveIntensity: 0 });
  LAMP_MATS.push({ mat: M.globe, kind: 'emissive', max: 1.2 });
  M.crystal = std({ color: col('#fff7e6'), roughness: 0.05, metalness: 0.2, emissive: col('#ffd59a'), emissiveIntensity: 0, envMapIntensity: 1.5 });
  LAMP_MATS.push({ mat: M.crystal, kind: 'emissive', max: 1.4 });
  M.mirrorGlow = lampMat('#fff0d8', '#cfd5d8');
  M.rgb = new THREE.MeshBasicMaterial({ color: col('#a35cff') });
  M.rgb2 = new THREE.MeshBasicMaterial({ color: col('#36c9ff') });
  M.shelfLED = lampMat('#ffd9a0', '#cdbfae');
  for (const k of ['rgb', 'rgb2']) M[k].userData.noShadow = true;
  return M;
}

export function setLampLevel(level) {
  for (const L of LAMP_MATS) {
    if (L.kind === 'basic') L.mat.color.copy(L.off).lerp(L.on, level);
    else if (L.kind === 'glow') { L.mat.opacity = L.max * level; L.mat.visible = level > 0.01; }
    else if (L.kind === 'emissive') L.mat.emissiveIntensity = L.max * level;
  }
}
