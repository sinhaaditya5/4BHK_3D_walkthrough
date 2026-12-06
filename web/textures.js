// Procedural canvas textures (no image files needed — the page stays self-contained)
import * as THREE from 'three';

export function rng(seed) {
  let s = seed >>> 0;
  return function () {
    s = (s + 0x6D2B79F5) >>> 0;
    let t = s;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

export const IS_MOBILE = /Android|iPhone|iPad|iPod|Mobile/i.test(navigator.userAgent) || (navigator.maxTouchPoints > 1 && /Macintosh/.test(navigator.userAgent));
const BIG = IS_MOBILE ? 512 : 1024;
const MED = IS_MOBILE ? 256 : 512;

function cv(w, h = w) {
  const c = document.createElement('canvas');
  c.width = w; c.height = h;
  return c;
}
let maxAniso = 4;
export function setMaxAniso(a) { maxAniso = a; }
function tex(c, sizeFt = 1, srgb = true) {
  const t = new THREE.CanvasTexture(c);
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  if (srgb) t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = Math.min(8, maxAniso);
  t.repeat.set(1 / sizeFt, 1 / sizeFt);
  t.userData.sizeFt = sizeFt;
  return t;
}
function hsl(h, s, l, a = 1) { return `hsla(${h},${s}%,${l}%,${a})`; }

// soft cloudy colour variation
function clouds(ctx, w, h, R, n, colors, aMax = 0.08, rMin = 0.05, rMax = 0.35) {
  for (let i = 0; i < n; i++) {
    const x = R() * w, y = R() * h, r = (rMin + R() * (rMax - rMin)) * w;
    const col = colors[Math.floor(R() * colors.length)];
    const g = ctx.createRadialGradient(x, y, 0, x, y, r);
    g.addColorStop(0, col.replace('A', (aMax * (0.4 + R() * 0.6)).toFixed(3)));
    g.addColorStop(1, col.replace('A', '0'));
    ctx.fillStyle = g;
    for (const dx of [-w, 0, w]) for (const dy of [-h, 0, h]) {
      ctx.save(); ctx.translate(dx, dy); ctx.fillRect(x - r, y - r, 2 * r, 2 * r); ctx.restore();
    }
  }
}
function grain(ctx, w, h, R, amount = 10, alpha = 0.06) {
  const img = ctx.getImageData(0, 0, w, h);
  const d = img.data;
  for (let i = 0; i < d.length; i += 4) {
    const n = (R() - 0.5) * amount;
    d[i] += n; d[i + 1] += n; d[i + 2] += n;
  }
  ctx.putImageData(img, 0, 0);
}
function vein(ctx, w, h, R, { color, width, alpha, blur = 0, wobble = 0.08, steps = 60, vertical = false }) {
  let x = vertical ? R() * w : -20, y = vertical ? -20 : R() * h;
  let ang = vertical ? Math.PI / 2 + (R() - 0.5) * 0.9 : (R() - 0.5) * 0.9;
  const pts = [[x, y]];
  const stepLen = (vertical ? h : w) / steps * 1.15;
  for (let i = 0; i < steps; i++) {
    ang += (R() - 0.5) * wobble * 4;
    x += Math.cos(ang) * stepLen; y += Math.sin(ang) * stepLen;
    pts.push([x, y]);
  }
  ctx.save();
  if (blur) ctx.filter = `blur(${blur}px)`;
  ctx.strokeStyle = color; ctx.globalAlpha = alpha; ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  ctx.beginPath();
  ctx.moveTo(pts[0][0], pts[0][1]);
  for (let i = 1; i < pts.length; i++) {
    ctx.lineWidth = width * (0.4 + 0.6 * Math.abs(Math.sin(i * 0.37 + R())));
    ctx.lineTo(pts[i][0], pts[i][1]);
  }
  ctx.stroke();
  ctx.restore();
  return pts;
}

// ---------------------------------------------------------------------------
export function marble({ base = '#efe7dc', cloudCols, veinCol = 'rgba(150,135,118,1)', gold = null, veins = 7, minor = 18, seed = 1, size = BIG, sizeFt = 4, joint = 'rgba(120,110,100,0.35)', dark = false } = {}) {
  const c = cv(size), ctx = c.getContext('2d'), R = rng(seed);
  ctx.fillStyle = base; ctx.fillRect(0, 0, size, size);
  clouds(ctx, size, size, R, 70, cloudCols || ['rgba(255,255,255,A)', 'rgba(205,190,170,A)', 'rgba(230,215,195,A)'], dark ? 0.18 : 0.12);
  for (let i = 0; i < veins; i++) {
    const vert = R() < 0.35;
    vein(ctx, size, size, R, { color: veinCol, width: size / 90, alpha: 0.25, blur: size / 200, vertical: vert });
    vein(ctx, size, size, R, { color: veinCol, width: size / 300, alpha: 0.55, vertical: vert });
  }
  for (let i = 0; i < minor; i++) vein(ctx, size, size, R, { color: veinCol, width: size / 600, alpha: 0.3, wobble: 0.15, steps: 30 });
  if (gold) for (let i = 0; i < 4; i++) vein(ctx, size, size, R, { color: gold, width: size / 450, alpha: 0.7, wobble: 0.1 });
  grain(ctx, size, size, R, 6);
  if (joint) { ctx.fillStyle = joint; ctx.fillRect(0, 0, size, Math.max(1, size / 512)); ctx.fillRect(0, 0, Math.max(1, size / 512), size); }
  return tex(c, sizeFt);
}

export function wood({ base = [30, 38, 48], seed = 3, size = BIG, sizeFt = 4, planks = 8, gap = 'rgba(40,25,15,0.55)', variation = 7 } = {}) {
  const c = cv(size), ctx = c.getContext('2d'), R = rng(seed);
  const ph = size / planks;
  for (let p = 0; p < planks; p++) {
    const y0 = p * ph;
    const off = R() * size;
    const segs = 1 + Math.floor(R() * 2);
    for (let s = 0; s <= segs; s++) {
      const x0 = (off + s * size / segs) % size;
      const L = size / segs;
      const hue = base[0] + (R() - 0.5) * 6, sat = base[1] + (R() - 0.5) * 8, lig = base[2] + (R() - 0.5) * variation;
      for (const dx of [0, -size]) {
        ctx.fillStyle = hsl(hue, sat, lig);
        ctx.fillRect(x0 + dx, y0, L, ph);
        // grain
        for (let g = 0; g < 26; g++) {
          const gy = y0 + R() * ph, amp = R() * 3, fr = 0.004 + R() * 0.01, ph0 = R() * 6;
          ctx.strokeStyle = hsl(hue, sat + 5, lig - 8 - R() * 10, 0.25 + R() * 0.25);
          ctx.lineWidth = 0.5 + R() * 1.6;
          ctx.beginPath();
          for (let x = 0; x <= L; x += 8) {
            const yy = gy + Math.sin((x0 + x) * fr + ph0) * amp;
            if (x === 0) ctx.moveTo(x0 + dx + x, yy); else ctx.lineTo(x0 + dx + x, yy);
          }
          ctx.stroke();
        }
        if (R() < 0.25) { // knot
          const kx = x0 + dx + R() * L, ky = y0 + ph * (0.3 + R() * 0.4);
          const g2 = ctx.createRadialGradient(kx, ky, 0, kx, ky, ph * 0.25);
          g2.addColorStop(0, hsl(hue, sat, lig - 22, 0.7)); g2.addColorStop(1, hsl(hue, sat, lig - 22, 0));
          ctx.fillStyle = g2; ctx.fillRect(kx - ph, ky - ph, 2 * ph, 2 * ph);
        }
        ctx.fillStyle = gap; ctx.fillRect(x0 + dx, y0, 1.5, ph);
      }
    }
    ctx.fillStyle = gap; ctx.fillRect(0, y0, size, Math.max(1, size / 400));
  }
  grain(ctx, size, size, R, 8);
  return tex(c, sizeFt);
}

export function woodVeneer({ base = [26, 40, 30], seed = 9, size = MED, sizeFt = 3 } = {}) {
  const c = cv(size), ctx = c.getContext('2d'), R = rng(seed);
  ctx.fillStyle = hsl(base[0], base[1], base[2]); ctx.fillRect(0, 0, size, size);
  for (let g = 0; g < 160; g++) {
    const gx = R() * size, amp = 2 + R() * 6, fr = 0.01 + R() * 0.02, p0 = R() * 6;
    ctx.strokeStyle = hsl(base[0], base[1] + 4, base[2] - 6 - R() * 10, 0.18 + R() * 0.3);
    ctx.lineWidth = 0.6 + R() * 2;
    ctx.beginPath();
    for (let y = 0; y <= size; y += 6) {
      const xx = gx + Math.sin(y * fr + p0) * amp;
      if (y === 0) ctx.moveTo(xx, y); else ctx.lineTo(xx, y);
    }
    ctx.stroke();
  }
  grain(ctx, size, size, R, 6);
  return tex(c, sizeFt);
}

export function fabric({ base = '#d9cbb8', seed = 5, size = 256, sizeFt = 1.5, weave = 0.08 } = {}) {
  const c = cv(size), ctx = c.getContext('2d'), R = rng(seed);
  ctx.fillStyle = base; ctx.fillRect(0, 0, size, size);
  for (let y = 0; y < size; y += 2) { ctx.fillStyle = `rgba(0,0,0,${weave * R()})`; ctx.fillRect(0, y, size, 1); }
  for (let x = 0; x < size; x += 2) { ctx.fillStyle = `rgba(255,255,255,${weave * R()})`; ctx.fillRect(x, 0, 1, size); }
  grain(ctx, size, size, R, 14);
  return tex(c, sizeFt);
}

export function tiles({ base = '#ddd5c8', grout = '#bdb3a5', tw = 2, th = 2, sizeFt = 4, seed = 7, size = MED, var: v = 6, marbleVeins = 0, veinCol = 'rgba(160,140,110,1)' } = {}) {
  const c = cv(size), ctx = c.getContext('2d'), R = rng(seed);
  ctx.fillStyle = base; ctx.fillRect(0, 0, size, size);
  const nx = Math.round(sizeFt / tw), ny = Math.round(sizeFt / th);
  const cw = size / nx, ch = size / ny;
  for (let i = 0; i < nx; i++) for (let j = 0; j < ny; j++) {
    const l = (R() - 0.5) * v;
    ctx.fillStyle = `rgba(${l > 0 ? 255 : 0},${l > 0 ? 255 : 0},${l > 0 ? 255 : 0},${Math.abs(l) / 100})`;
    ctx.fillRect(i * cw, j * ch, cw, ch);
  }
  clouds(ctx, size, size, R, 30, ['rgba(255,255,255,A)', 'rgba(190,175,150,A)'], 0.1);
  for (let k = 0; k < marbleVeins; k++) {
    vein(ctx, size, size, R, { color: veinCol, width: size / 220, alpha: 0.35, blur: 1.5 });
    vein(ctx, size, size, R, { color: veinCol, width: size / 700, alpha: 0.6 });
  }
  ctx.fillStyle = grout;
  for (let i = 0; i < nx; i++) ctx.fillRect(i * cw, 0, Math.max(1, size / 300), size);
  for (let j = 0; j < ny; j++) ctx.fillRect(0, j * ch, size, Math.max(1, size / 300));
  grain(ctx, size, size, R, 6);
  return tex(c, sizeFt);
}

export function granite({ base = '#8f877c', seed = 11, size = MED, sizeFt = 2 } = {}) {
  const c = cv(size), ctx = c.getContext('2d'), R = rng(seed);
  ctx.fillStyle = base; ctx.fillRect(0, 0, size, size);
  clouds(ctx, size, size, R, 40, ['rgba(255,255,255,A)', 'rgba(0,0,0,A)'], 0.12);
  const cols = ['#3b3632', '#d8d0c4', '#6b625a', '#a69a8b', '#1f1c1a'];
  for (let i = 0; i < size * size / 18; i++) {
    ctx.fillStyle = cols[Math.floor(R() * cols.length)];
    ctx.globalAlpha = 0.25 + R() * 0.6;
    const s = 0.7 + R() * 2.4;
    ctx.fillRect(R() * size, R() * size, s, s);
  }
  ctx.globalAlpha = 1;
  ctx.fillStyle = 'rgba(40,35,30,0.4)'; ctx.fillRect(0, 0, size, 1); ctx.fillRect(0, 0, 1, size);
  return tex(c, sizeFt);
}

export function plaster({ base = '#ece4d8', seed = 13, size = 256, sizeFt = 4, amount = 7 } = {}) {
  const c = cv(size), ctx = c.getContext('2d'), R = rng(seed);
  ctx.fillStyle = base; ctx.fillRect(0, 0, size, size);
  clouds(ctx, size, size, R, 20, ['rgba(255,255,255,A)', 'rgba(150,130,110,A)'], 0.05);
  grain(ctx, size, size, R, amount);
  return tex(c, sizeFt);
}

// Kids' wallpaper — planets, rings, stars on cream
export function spaceWallpaper({ size = MED, sizeFt = 4, seed = 21 } = {}) {
  const c = cv(size), ctx = c.getContext('2d'), R = rng(seed);
  ctx.fillStyle = '#f6ead9'; ctx.fillRect(0, 0, size, size);
  const cols = ['#f0b48c', '#f3cd8e', '#a9c3dd', '#e9a383', '#bcd0e2', '#efd3a0'];
  const items = [];
  for (let i = 0; i < 22; i++) items.push({ x: R() * size, y: R() * size, r: size * (0.012 + R() * 0.03), c: cols[Math.floor(R() * cols.length)], ring: R() < 0.4, t: 'p' });
  for (let i = 0; i < 40; i++) items.push({ x: R() * size, y: R() * size, r: size * (0.008 + R() * 0.012), c: R() < 0.5 ? '#f0b35e' : '#8fb0cf', t: 's' });
  for (const it of items) for (const dx of [-size, 0, size]) for (const dy of [-size, 0, size]) {
    const x = it.x + dx, y = it.y + dy;
    if (x < -60 || y < -60 || x > size + 60 || y > size + 60) continue;
    if (it.t === 'p') {
      const g = ctx.createRadialGradient(x - it.r * 0.3, y - it.r * 0.3, it.r * 0.1, x, y, it.r);
      g.addColorStop(0, '#fff6e8'); g.addColorStop(0.35, it.c); g.addColorStop(1, it.c);
      ctx.fillStyle = g; ctx.beginPath(); ctx.arc(x, y, it.r, 0, Math.PI * 2); ctx.fill();
      ctx.strokeStyle = 'rgba(120,90,70,0.25)'; ctx.lineWidth = 1;
      for (let b = -1; b <= 1; b++) { ctx.beginPath(); ctx.ellipse(x, y + b * it.r * 0.35, it.r * 0.92, it.r * 0.12, 0, 0, Math.PI * 2); ctx.stroke(); }
      if (it.ring) { ctx.strokeStyle = '#c98a5b'; ctx.lineWidth = Math.max(1.5, it.r * 0.12); ctx.beginPath(); ctx.ellipse(x, y, it.r * 1.7, it.r * 0.45, -0.35, 0, Math.PI * 2); ctx.stroke(); }
    } else {
      ctx.fillStyle = it.c; ctx.beginPath();
      for (let k = 0; k < 10; k++) {
        const a = -Math.PI / 2 + k * Math.PI / 5, rr = k % 2 ? it.r * 0.45 : it.r;
        ctx.lineTo(x + Math.cos(a) * rr, y + Math.sin(a) * rr);
      }
      ctx.closePath(); ctx.fill();
    }
  }
  for (let i = 0; i < 160; i++) { ctx.fillStyle = 'rgba(200,150,90,0.5)'; ctx.fillRect(R() * size, R() * size, 1.5, 1.5); }
  return tex(c, sizeFt);
}

// Botanical leaf tile for shower walls (olive/green leaves on beige marble)
export function leafTile({ size = MED, sizeFt = 4, seed = 31 } = {}) {
  const c = cv(size), ctx = c.getContext('2d'), R = rng(seed);
  ctx.fillStyle = '#e8dcc7'; ctx.fillRect(0, 0, size, size);
  clouds(ctx, size, size, R, 30, ['rgba(255,255,255,A)', 'rgba(200,180,150,A)'], 0.12);
  for (let k = 0; k < 4; k++) vein(ctx, size, size, R, { color: 'rgba(170,140,90,1)', width: 1.5, alpha: 0.5 });
  const greens = ['#8a9a5b', '#6f7f45', '#a3ad73', '#b6b98a', '#7b8a58'];
  for (let i = 0; i < 46; i++) {
    const x = R() * size, y = R() * size, L = size * (0.04 + R() * 0.09), a = R() * Math.PI * 2;
    for (const dx of [-size, 0, size]) for (const dy of [-size, 0, size]) {
      ctx.save(); ctx.translate(x + dx, y + dy); ctx.rotate(a);
      ctx.fillStyle = greens[Math.floor(R() * greens.length)]; ctx.globalAlpha = 0.55 + R() * 0.3;
      ctx.beginPath(); ctx.moveTo(0, 0);
      ctx.bezierCurveTo(L * 0.35, -L * 0.32, L * 0.75, -L * 0.25, L, 0);
      ctx.bezierCurveTo(L * 0.75, L * 0.25, L * 0.35, L * 0.32, 0, 0); ctx.fill();
      ctx.strokeStyle = 'rgba(240,235,210,0.5)'; ctx.lineWidth = 1; ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(L, 0); ctx.stroke();
      ctx.restore();
    }
  }
  ctx.globalAlpha = 1;
  ctx.fillStyle = 'rgba(150,135,110,0.6)';
  ctx.fillRect(0, 0, size, 1); ctx.fillRect(0, 0, 1, size); ctx.fillRect(0, size / 2, size, 1);
  return tex(c, sizeFt);
}

// Large beige panels with joints (TV wall panels)
export function panelGrid({ base = '#d9c8ae', joint = 'rgba(120,100,80,0.45)', cols = 2, rows = 2, sizeFt = 4, size = MED, seed = 41 } = {}) {
  const c = cv(size), ctx = c.getContext('2d'), R = rng(seed);
  ctx.fillStyle = base; ctx.fillRect(0, 0, size, size);
  clouds(ctx, size, size, R, 20, ['rgba(255,255,255,A)', 'rgba(150,120,90,A)'], 0.05);
  grain(ctx, size, size, R, 4);
  ctx.fillStyle = joint;
  for (let i = 0; i < cols; i++) ctx.fillRect(i * size / cols, 0, 2, size);
  for (let j = 0; j < rows; j++) ctx.fillRect(0, j * size / rows, size, 2);
  return tex(c, sizeFt);
}

// Floral textured wallpaper (master headboard sides)
export function floralWall({ size = MED, sizeFt = 3, seed = 51 } = {}) {
  const c = cv(size), ctx = c.getContext('2d'), R = rng(seed);
  ctx.fillStyle = '#d8c3a5'; ctx.fillRect(0, 0, size, size);
  clouds(ctx, size, size, R, 90, ['rgba(120,90,60,A)', 'rgba(255,245,230,A)', 'rgba(160,120,85,A)'], 0.35, 0.02, 0.12);
  for (let i = 0; i < 220; i++) {
    const x = R() * size, y = R() * size, r = 2 + R() * 7;
    ctx.fillStyle = R() < 0.5 ? 'rgba(110,80,55,0.35)' : 'rgba(250,240,225,0.45)';
    ctx.beginPath();
    for (let k = 0; k < 5; k++) { const a = k * 1.2566 + R(); ctx.ellipse(x + Math.cos(a) * r, y + Math.sin(a) * r, r * 0.7, r * 0.35, a, 0, Math.PI * 2); }
    ctx.fill();
  }
  grain(ctx, size, size, R, 10);
  return tex(c, sizeFt);
}

// Height → normal map for vertical flutes
export function fluteNormal({ size = 256, period = 16 } = {}) {
  const c = cv(size), ctx = c.getContext('2d');
  const img = ctx.createImageData(size, size);
  for (let x = 0; x < size; x++) {
    const ph = (x % period) / period * Math.PI * 2;
    const dh = Math.sin(ph) * 0.9; // derivative of -cos
    const nx = -dh, nz = 1; const l = Math.hypot(nx, nz);
    const r = ((nx / l) * 0.5 + 0.5) * 255, b = ((nz / l) * 0.5 + 0.5) * 255;
    for (let y = 0; y < size; y++) { const i = (y * size + x) * 4; img.data[i] = r; img.data[i + 1] = 128; img.data[i + 2] = b; img.data[i + 3] = 255; }
  }
  ctx.putImageData(img, 0, 0);
  const t = tex(c, 1, false);
  return t;
}

export function rug({ base = '#d8cdbd', border = '#b9ab96', seed = 61, size = MED, pattern = 'abstract' } = {}) {
  const c = cv(size), ctx = c.getContext('2d'), R = rng(seed);
  ctx.fillStyle = base; ctx.fillRect(0, 0, size, size);
  if (pattern === 'abstract') {
    for (let i = 0; i < 60; i++) {
      ctx.strokeStyle = `rgba(120,105,90,${0.06 + R() * 0.12})`; ctx.lineWidth = 2 + R() * 10;
      ctx.beginPath(); let x = R() * size, y = R() * size; ctx.moveTo(x, y);
      for (let k = 0; k < 5; k++) { x += (R() - 0.5) * size * 0.4; y += (R() - 0.5) * size * 0.15; ctx.lineTo(x, y); }
      ctx.stroke();
    }
  } else if (pattern === 'lines') {
    for (let y = 0; y < size; y += 6) { ctx.fillStyle = `rgba(90,80,70,${0.05 + R() * 0.08})`; ctx.fillRect(0, y, size, 2); }
  }
  grain(ctx, size, size, R, 26);
  ctx.strokeStyle = border; ctx.lineWidth = size / 40; ctx.strokeRect(size / 40, size / 40, size - size / 20, size - size / 20);
  const t = tex(c, 1); t.wrapS = t.wrapT = THREE.ClampToEdgeWrapping; t.repeat.set(1, 1);
  return t;
}

export function radialBlob(size = 128) {
  const c = cv(size), ctx = c.getContext('2d');
  const g = ctx.createRadialGradient(size / 2, size / 2, 0, size / 2, size / 2, size / 2);
  g.addColorStop(0, 'rgba(0,0,0,0.55)'); g.addColorStop(0.55, 'rgba(0,0,0,0.3)'); g.addColorStop(1, 'rgba(0,0,0,0)');
  ctx.fillStyle = g; ctx.fillRect(0, 0, size, size);
  const t = new THREE.CanvasTexture(c); return t;
}
export function glowStrip(size = 128) {
  const c = cv(4, size), ctx = c.getContext('2d');
  const g = ctx.createLinearGradient(0, 0, 0, size);
  g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(0.25, 'rgba(255,255,255,0.45)'); g.addColorStop(1, 'rgba(255,255,255,0)');
  ctx.fillStyle = g; ctx.fillRect(0, 0, 4, size);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}
export function radialGlow(size = 128) {
  const c = cv(size), ctx = c.getContext('2d');
  const g = ctx.createRadialGradient(size / 2, size / 2, 0, size / 2, size / 2, size / 2);
  g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(0.3, 'rgba(255,255,255,0.35)'); g.addColorStop(1, 'rgba(255,255,255,0)');
  ctx.fillStyle = g; ctx.fillRect(0, 0, size, size);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}

// TV / monitor / art images ---------------------------------------------------
export function mountainScreen({ w = 512, h = 288, seed = 71, dusk = true } = {}) {
  const c = cv(w, h), ctx = c.getContext('2d'), R = rng(seed);
  const g = ctx.createLinearGradient(0, 0, 0, h);
  g.addColorStop(0, dusk ? '#2c3d5c' : '#7aa6d8'); g.addColorStop(0.55, dusk ? '#c98f7a' : '#cfe0ef'); g.addColorStop(1, dusk ? '#f0b98a' : '#eef3f6');
  ctx.fillStyle = g; ctx.fillRect(0, 0, w, h);
  const ridge = (y0, amp, col, snow) => {
    ctx.fillStyle = col; ctx.beginPath(); ctx.moveTo(0, h);
    let y = y0; const pts = [];
    for (let x = 0; x <= w; x += 4) { y += (R() - 0.5) * amp; y = Math.min(h * 0.95, Math.max(h * 0.25, y + (y0 - y) * 0.02)); pts.push([x, y]); ctx.lineTo(x, y); }
    ctx.lineTo(w, h); ctx.closePath(); ctx.fill();
    if (snow) {
      ctx.fillStyle = 'rgba(255,250,245,0.85)';
      for (const [x, yy] of pts) if (yy < y0 - amp * 1.2) ctx.fillRect(x, yy, 4, (y0 - yy) * 0.35);
    }
  };
  ridge(h * 0.55, 14, '#5c6274', true);
  ridge(h * 0.7, 8, '#3a3f4d', false);
  ridge(h * 0.82, 5, '#22262f', false);
  return new THREE.CanvasTexture(c);
}
export function nebulaScreen({ w = 512, h = 288, seed = 81, hue = 270 } = {}) {
  const c = cv(w, h), ctx = c.getContext('2d'), R = rng(seed);
  ctx.fillStyle = '#05060c'; ctx.fillRect(0, 0, w, h);
  clouds(ctx, w, h, R, 50, [`hsla(${hue},80%,55%,A)`, `hsla(${hue + 60},80%,55%,A)`, 'hsla(200,90%,60%,A)'], 0.35, 0.05, 0.4);
  for (let i = 0; i < 300; i++) { ctx.fillStyle = `rgba(255,255,255,${R()})`; ctx.fillRect(R() * w, R() * h, 1, 1); }
  return new THREE.CanvasTexture(c);
}
export function abstractArt({ w = 256, h = 192, seed = 91, palette = ['#c9a77c', '#8a6a4a', '#efe6d8', '#b88a5a', '#3d342c'] } = {}) {
  const c = cv(w, h), ctx = c.getContext('2d'), R = rng(seed);
  ctx.fillStyle = palette[2]; ctx.fillRect(0, 0, w, h);
  for (let i = 0; i < 14; i++) {
    ctx.fillStyle = palette[Math.floor(R() * palette.length)]; ctx.globalAlpha = 0.35 + R() * 0.5;
    ctx.beginPath();
    const x = R() * w, y = R() * h, r = 20 + R() * 70;
    if (R() < 0.5) ctx.arc(x, y, r, R() * 6, R() * 6 + 2 + R() * 3); else ctx.ellipse(x, y, r, r * 0.4, R() * 3, 0, Math.PI * 2);
    ctx.fill();
  }
  ctx.globalAlpha = 1; grain(ctx, w, h, R, 10);
  return new THREE.CanvasTexture(c);
}
export function neonPoster({ w = 128, h = 176, kind = 0 } = {}) {
  const c = cv(w, h), ctx = c.getContext('2d');
  ctx.fillStyle = '#121216'; ctx.fillRect(0, 0, w, h);
  ctx.shadowBlur = 14; ctx.lineWidth = 5;
  const cols = ['#ff9b3d', '#43d1ff', '#ff4fb0'];
  ctx.strokeStyle = cols[kind % 3]; ctx.shadowColor = cols[kind % 3];
  ctx.beginPath();
  if (kind === 0) { ctx.arc(w / 2, h / 2, 34, 0, Math.PI * 2); ctx.moveTo(w / 2 + 18, h / 2); ctx.arc(w / 2, h / 2, 18, 0, Math.PI * 2); }
  else if (kind === 1) { ctx.moveTo(w / 2, h / 2 - 40); ctx.lineTo(w / 2 + 38, h / 2 + 30); ctx.lineTo(w / 2 - 38, h / 2 + 30); ctx.closePath(); }
  else { ctx.moveTo(w / 2 + 12, h / 2 - 45); ctx.lineTo(w / 2 - 14, h / 2 + 4); ctx.lineTo(w / 2 + 8, h / 2 + 4); ctx.lineTo(w / 2 - 12, h / 2 + 45); }
  ctx.stroke();
  return new THREE.CanvasTexture(c);
}
export function facade({ size = 256, seed = 101 } = {}) {
  const c = cv(size), ctx = c.getContext('2d'), R = rng(seed);
  ctx.fillStyle = '#e4dccf'; ctx.fillRect(0, 0, size, size);
  for (let fy = 0; fy < 4; fy++) for (let fx = 0; fx < 4; fx++) {
    ctx.fillStyle = R() < 0.7 ? '#4b5560' : '#c9b48f';
    ctx.fillRect(fx * size / 4 + size / 16, fy * size / 4 + size / 14, size / 8, size / 7);
  }
  grain(ctx, size, size, R, 8);
  return tex(c, 40);
}
export function grass({ size = 256, seed = 111 } = {}) {
  const c = cv(size), ctx = c.getContext('2d'), R = rng(seed);
  ctx.fillStyle = '#6f7d48'; ctx.fillRect(0, 0, size, size);
  clouds(ctx, size, size, R, 60, ['rgba(60,80,30,A)', 'rgba(150,140,90,A)', 'rgba(110,130,60,A)'], 0.35);
  grain(ctx, size, size, R, 20);
  return tex(c, 60);
}

export function kidsWardrobeArt({ w = 512, h = 512 } = {}) {
  const c = cv(w, h), ctx = c.getContext('2d');
  ctx.fillStyle = '#f2ebe2'; ctx.fillRect(0, 0, w, h);
  ctx.fillStyle = '#e59a7c';
  ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(w * 0.42, 0); ctx.bezierCurveTo(w * 0.5, h * 0.18, w * 0.18, h * 0.3, w * 0.25, h * 0.5); ctx.bezierCurveTo(w * 0.3, h * 0.62, w * 0.1, h * 0.7, 0, h * 0.68); ctx.closePath(); ctx.fill();
  ctx.fillStyle = '#6f8fb8';
  ctx.beginPath(); ctx.moveTo(w, h * 0.38); ctx.bezierCurveTo(w * 0.72, h * 0.4, w * 0.62, h * 0.55, w * 0.7, h * 0.68); ctx.bezierCurveTo(w * 0.78, h * 0.8, w * 0.55, h * 0.9, w * 0.6, h); ctx.lineTo(w, h); ctx.closePath(); ctx.fill();
  ctx.fillStyle = '#d9b48f';
  ctx.beginPath(); ctx.arc(w * 0.62, h * 0.18, w * 0.1, 0, Math.PI * 2); ctx.fill();
  ctx.fillStyle = 'rgba(40,40,40,0.25)'; ctx.fillRect(w / 2 - 1, 0, 2, h);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}
