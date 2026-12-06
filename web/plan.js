// ---------------------------------------------------------------------------
// FLOOR PLAN DATA  —  single source of truth for every wall, opening and room.
// Units: feet.  X = drawing right (= NORTH), Z = drawing down (= EAST), Y = up.
// Origin = outer face of the left (south) wall / outer face of the top (west) wall.
// Values come from the plan's dimension labels; unlabelled values were measured
// off the drawing (≈32.9 px per foot) and are listed in docs/ASSUMPTIONS.md.
// ---------------------------------------------------------------------------

export const H = 10;            // finished ceiling height (given)
export const DOOR_H = 7;        // door height (given)
export const SLAB = 5 / 12;     // ASSUMED 5" slab
export const RISERS = 16;
export const RISER = (H + SLAB) / RISERS;   // ≈ 7.8"

export const NORTH = { x: 1, z: 0 };  // drawing right
export const LAT = 25.5941, LON = 85.1376, TZ = 5.5; // Patna, IST

// --------------------------------------------------------------------------
// ROOMS  (rects = [x0, x1, z0, z1]; first rect gives the size label unless
// `size` is supplied)
// --------------------------------------------------------------------------
export const ROOMS = [
  { id: 'entry', name: 'Main Entry & Stair Hall', rects: [[43.542, 51.667, 0.375, 13.25]], floor: 'granite', wall: 'pCommon', color: '#d6cfc4', note: 'shared lobby' },
  { id: 'living', name: 'Living Room', rects: [[25.833, 46.167, 14.167, 30.083], [25.833, 31.208, 13.0, 14.167], [43.542, 46.167, 14.0, 14.167]], floor: 'marble', wall: 'pLiving', color: '#f1e1c6' },
  { id: 'lobby', name: 'Lobby', rects: [[27.208, 31.208, 7.875, 13.0]], floor: 'marble', wall: 'pLiving', color: '#ece2d2' },
  { id: 'kitchen', name: 'Kitchen & Dining', rects: [[12.542, 25.083, 13.0, 30.083]], size: [12.167, 17.083], floor: 'marble', wall: 'pLiving', color: '#efd9bd' },
  { id: 'utility', name: 'Utility Area', rects: [[0.75, 12.167, 22.583, 30.083]], floor: 'utilTile', wall: 'pUtility', color: '#e1dbd0' },
  { id: 'closet', name: 'Walk-in Closet', rects: [[0.75, 6.75, 12.458, 22.208], [6.75, 12.167, 13.0, 22.208]], size: [11.417, 9.75], floor: 'marble', wall: 'pCloset', color: '#e7d3bb' },
  { id: 'mtoilet', name: 'Master Toilet', rects: [[0.75, 7.417, 0.75, 12.083]], floor: 'bathFloor', wall: 'tile', color: '#dce5e8' },
  { id: 'master', name: 'Master Bedroom', rects: [[7.792, 26.458, 0.75, 12.083]], floor: 'wood', wall: 'pMaster', color: '#ead1b8' },
  { id: 'ctoilet', name: 'Common Toilet', rects: [[27.208, 31.208, -0.917, 7.5]], floor: 'bathFloor', wall: 'tile', color: '#dce5e8' },
  { id: 'kids', name: "Kids' Room", rects: [[31.958, 42.792, 0.75, 13.417]], floor: 'marbleLight', wall: 'pKids', color: '#f0d6d1' },
  { id: 'corridor', name: 'Arch Corridor', rects: [[46.167, 62.0, 14.0, 18.75]], size: [15.083, 4.75], floor: 'marble', wall: 'pLiving', color: '#ece2d2' },
  { id: 'niche', name: 'Storage Niche', rects: [[52.417, 62.0, 8.958, 13.25]], floor: 'marble', wall: 'pCloset', color: '#e2d9cc' },
  { id: 'gtoilet', name: 'Guest Toilet', rects: [[52.417, 62.0, 3.667, 8.583]], floor: 'bathFloor', wall: 'tile', color: '#dce5e8' },
  { id: 'guest', name: 'Guest Bedroom', rects: [[62.75, 75.417, 3.667, 18.75]], floor: 'wood', wall: 'pGuest', color: '#ead1b8' },
  { id: 'gaming', name: 'Gaming Room', rects: [[46.917, 66.0, 19.5, 30.083]], floor: 'wood2', wall: 'pGaming', color: '#d9dbe6' },
  { id: 'balcony', name: 'Balcony / Sitting Area', rects: [[66.75, 78.333, 19.5, 30.083], [76.167, 78.333, 18.75, 19.5]], floor: 'deck', wall: 'pExt', color: '#d3e2cc', outdoor: true },
];
export const ROOM_BY_ID = Object.fromEntries(ROOMS.map(r => [r.id, r]));

// --------------------------------------------------------------------------
// WALLS  [x0, x1, z0, z1, openings]
// opening = [a0, a1, sill, head, kind, id]  (a = coordinate along wall's long axis)
// kinds: door | opening | window | vent | french | slide | shutter | arch
// --------------------------------------------------------------------------
export const WALLS = [
  // ---- exterior ----
  [0, 0.75, 0, 30.833, []],                                                        // left (south) wall
  [0.75, 26.458, 0, 0.75, [[2.5, 4.5, 6.0, 7.5, 'vent', 'V1'], [18.5, 23.5, 3, 7, 'window', 'W2']]], // top-left: toilet vent, master window
  [26.458, 27.208, -1.667, 13.0, [[8.333, 11.833, 0, 7, 'door', 'D1']]],           // alcove-left / master right wall
  [27.208, 31.208, -1.667, -0.917, [[28.208, 30.208, 6.0, 7.5, 'vent', 'V2']]],    // alcove top (common toilet)
  [31.208, 31.958, -1.667, 14.167, [[0.75, 3.75, 0, 7, 'door', 'D6'], [9.5, 12.833, 0, 7, 'door', 'D4']]], // kids left wall
  [31.958, 42.792, 0, 0.75, [[33.0, 39.0, 0, 7, 'french', 'W3']]],               // kids top wall (French window)
  [42.792, 43.542, 0, 14.167, []],                                                 // kids right / stair left
  [43.542, 51.667, 0, 0.375, []],                                                  // stair hall top (4½")
  [51.667, 52.417, 0, 14.0, []],                                                   // stair right wall
  [52.417, 76.167, 2.917, 3.667, [[53.0, 55.0, 6.0, 7.5, 'vent', 'V3']]],          // guest block top wall
  [75.417, 76.167, 3.667, 18.75, [[7.208, 15.208, 3, 7, 'window', 'W1']]],         // guest right (north) wall — drawn window
  [46.917, 76.167, 18.75, 19.5, [[46.917, 50.25, 0, 7, 'door', 'D8']]],            // guest/gaming/balcony wall
  [46.167, 46.917, 18.75, 30.083, []],                                             // gaming left wall
  [66.0, 66.75, 19.5, 30.083, [[20.625, 28.958, 0, 7, 'slide', 'D11']]],          // gaming / balcony (glazed slider)
  [0.75, 78.333, 30.083, 30.833, [[3.417, 6.75, 3, 7, 'window', 'W4'], [18.25, 22.25, 3.5, 7, 'window', 'W5'], [34.375, 40.375, 3, 7, 'window', 'W6']]], // bottom (east) wall
  // ---- interior ----
  [7.417, 7.792, 0.75, 12.083, []],                                                // toilet / master partition
  [0.75, 3.417, 12.083, 12.458, []],                                               // toilet bottom partition
  [6.75, 7.792, 12.083, 13.0, []],                                                 // column C1 (11")
  [7.792, 26.458, 12.083, 13.0, [[7.792, 11.292, 0, 7, 'door', 'D2']]],            // master bottom wall
  [12.167, 12.542, 13.0, 22.208, []],                                              // closet right partition
  [0.75, 12.542, 22.208, 22.583, []],                                              // closet / utility partition
  [12.167, 12.917, 22.583, 30.083, [[22.583, 25.917, 0, 7, 'opening', 'O2']]],     // kitchen left stub + utility opening
  [25.083, 25.833, 13.0, 30.083, [[13.0, 22.667, 0, 9.25, 'arch', 'A1', 7.25]]],   // kitchen right wall + 9'-8" arch
  [27.208, 31.208, 7.5, 7.875, [[27.708, 30.708, 0, 7, 'door', 'D5']]],            // common toilet door partition
  [31.958, 42.792, 13.417, 14.167, []],                                            // kids bottom wall (living TV wall)
  [43.542, 51.667, 13.25, 14.0, [[43.542, 46.542, 0, 7, 'door', 'D7']]],           // main entry bottom wall + MAIN DOOR
  [52.417, 62.0, 13.25, 14.0, [[53.0, 61.0, 0, 7, 'shutter', 'D12']]],             // niche front (8' sliding shutters)
  [62.0, 62.75, 3.667, 18.75, [[3.667, 6.667, 0, 7, 'door', 'D10'], [14.0, 17.333, 0, 7, 'door', 'D9']]], // guest left wall
  [52.417, 62.0, 8.583, 8.958, []],                                                // guest toilet / niche partition
  [46.167, 46.917, 14.0, 18.75, [[14.0, 18.75, 0, 9.25, 'arch', 'A2', 6.875]]],    // corridor arch ("ARCH DESIGN")
];

// Toilet-entrance header under the 25" drop, and the 11"-wide beam (bottom at 7'-11")
export const BEAM_BOTTOM = H - 25 / 12;
export const BEAMS = [
  [3.417, 6.75, 12.083, 13.0],     // over master-toilet entrance (D3)
  [6.75, 7.667, 13.0, 22.208],     // through walk-in closet
  [6.75, 7.667, 22.583, 30.083],   // through utility
];
// D3 = open entrance from closet to master toilet (no leaf), height = beam bottom
export const OPEN_D3 = [3.417, 6.75, 12.083, 12.458];

// --------------------------------------------------------------------------
// HINGED DOORS: hinge corner, closed direction, open direction, swing face.
//  (all 7' high; directions are unit vectors in XZ)
// --------------------------------------------------------------------------
export const DOORS = [
  { id: 'D1', name: 'Master Bedroom door', w: 3.5, hinge: [26.458, 8.333], face: 'x', closed: [0, 1], open: [-1, 0], kind: 'room' },
  { id: 'D2', name: 'Walk-in Closet door', w: 3.5, hinge: [7.792, 13.0], face: 'z', closed: [1, 0], open: [0, 1], kind: 'room' },
  { id: 'D4', name: "Kids' Room door", w: 3.333, hinge: [31.958, 12.833], face: 'x', closed: [0, -1], open: [1, 0], kind: 'room' },
  { id: 'D5', name: 'Common Toilet door', w: 3.0, hinge: [30.708, 7.5], face: 'z', closed: [-1, 0], open: [0, -1], kind: 'bath' },
  { id: 'D6', name: 'Common Toilet door (kids side)', w: 3.0, hinge: [31.208, 0.75], face: 'x', closed: [0, 1], open: [-1, 0], kind: 'bath' },
  { id: 'D7', name: 'Main door', w: 3.0, hinge: [43.542, 14.0], face: 'z', closed: [1, 0], open: [0, 1], kind: 'main' },
  { id: 'D8', name: 'Gaming Room door', w: 3.333, hinge: [46.917, 19.5], face: 'z', closed: [1, 0], open: [0, 1], kind: 'room' },
  { id: 'D9', name: 'Guest Bedroom door', w: 3.333, hinge: [62.75, 17.333], face: 'x', closed: [0, -1], open: [1, 0], kind: 'room' },
  { id: 'D10', name: 'Guest Toilet door', w: 3.0, hinge: [62.0, 3.667], face: 'x', closed: [0, 1], open: [-1, 0], kind: 'bath' },
];

// Roof slab outline (the dashed projection line on the plan) and stairwell hole
export const ROOF_RECTS = [
  [0, 43.542, -1.73, 31.87],
  [43.542, 51.667, 9.125, 31.87],
  [51.667, 78.333, 1.43, 31.87],
];
export const STAIRWELL = [43.542, 51.667, 0.375, 9.125];

// Stair (dog-leg): right flight climbs toward -Z, left flight returns toward +Z
export const STAIR = {
  x0: 43.542, x1: 51.667, div0: 47.167, div1: 47.75,
  zTop: 0.375, zLand: 2.375, zBot: 9.125, zHall: 13.25,
};

// Footprint used to tell "outside" from "inside a doorway"
export const FOOTPRINT = [[0, 76.167, 0, 30.833], [26.458, 31.958, -1.667, 0], [66.75, 78.333, 18.75, 30.833]];

export function fmtFt(ft) {
  const inches = Math.round(ft * 12 * 2) / 2;
  let f = Math.floor(inches / 12 + 1e-6);
  let i = inches - f * 12;
  if (i >= 11.999) { f += 1; i = 0; }
  const whole = Math.floor(i + 1e-6), half = i - whole > 0.25;
  return `${f}'-${whole}${half ? '½' : ''}"`;
}
export function roomSize(r) {
  const [x0, x1, z0, z1] = r.rects[0];
  const [w, d] = r.size || [x1 - x0, z1 - z0];
  return `${fmtFt(w)} × ${fmtFt(d)}`;
}
export function inRect(x, z, r, pad = 0) {
  return x >= r[0] - pad && x <= r[1] + pad && z >= r[2] - pad && z <= r[3] + pad;
}
export function roomAt(x, z) {
  for (const r of ROOMS) for (const rc of r.rects) if (inRect(x, z, rc)) return r;
  return null;
}
