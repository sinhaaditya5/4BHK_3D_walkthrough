"""Procedural pictures for screens and wall art (numpy, packed into the .blend).

No outside image files: every picture is painted here from a seed, so a fresh
clone builds the same house. Pictures are generic (owner's rule: no people, no
licensed characters).

    import art
    img = art.image("tv_mountain", art.mountain(1280, 720, seed=4))
    mat = art.screen_material("tv_living", img, strength)      # emissive TV screen
    mat = art.canvas_material("art_living", img)               # matte print

The `seed`/palette numbers below are look-dev, not house dimensions.
"""
from __future__ import annotations

import bpy
import numpy as np


# ---------------------------------------------------------------- helpers
def _ridge(n, rng, octaves=6, rough=0.55):
    """1D fractal noise in [0, 1], length n."""
    out = np.zeros(n)
    amp, total = 1.0, 0.0
    for o in range(octaves):
        k = 2 ** (o + 2)
        pts = rng.random(k + 1)
        xs = np.linspace(0, k, n)
        out += amp * np.interp(xs, np.arange(k + 1), pts)
        total += amp
        amp *= rough
    out /= total
    return (out - out.min()) / max(1e-6, out.max() - out.min())


def _blur(a, r):
    """Cheap separable box blur (r px) on an HxW or HxWxC array."""
    if r < 1:
        return a
    k = np.ones(2 * r + 1) / (2 * r + 1)
    out = np.apply_along_axis(lambda m: np.convolve(m, k, mode="same"), 0, a)
    return np.apply_along_axis(lambda m: np.convolve(m, k, mode="same"), 1, out)


def _lerp(a, b, t):
    return a + (b - a) * t


def _grad(h, w, stops):
    """Vertical gradient. stops [(pos 0..1 from top, (r, g, b))...]."""
    y = np.linspace(0, 1, h)
    pos = [p for p, _ in stops]
    img = np.zeros((h, w, 3))
    for c in range(3):
        img[:, :, c] = np.interp(y, pos, [col[c] for _, col in stops])[:, None]
    return img


# ---------------------------------------------------------------- pictures
def mountain(w, h, seed=4, warm=1.0):
    """Snow peaks at dusk (the TV picture in the living-room references)."""
    rng = np.random.default_rng(seed)
    img = _grad(h, w, [(0.0, (0.22, 0.20, 0.30)), (0.32, (0.52, 0.42, 0.52)), (0.52, (0.92, 0.62, 0.55)),
                       (0.68, (1.0, 0.74, 0.48)), (1.0, (0.60, 0.46, 0.40))])
    X = np.arange(w, dtype=float)
    Y = np.arange(h, dtype=float)[:, None]
    # far range: sharp triangular peaks + rough noise
    peaks = [(0.52, 0.46, 0.17), (0.36, 0.30, 0.11), (0.68, 0.26, 0.10), (0.18, 0.16, 0.10), (0.85, 0.15, 0.09)]
    prof = np.zeros(w)
    for c, a, s_ in peaks:
        prof = np.maximum(prof, a * np.clip(1 - np.abs(X - w * c) / (w * s_), 0, 1) ** 1.4)
    rough = _ridge(w, rng, 9, 0.72)
    prof = h * (0.72 - prof * (0.75 + 0.35 * rough) - 0.05 * rough)
    mask = Y > prof[None, :]
    slope = np.gradient(prof)
    lit = np.clip(0.5 - np.sign(slope) * np.minimum(np.abs(slope) * 0.5, 0.45), 0, 1)
    lit = _blur(lit[None, :], 1)[0]
    lit_c = np.stack([_lerp(0.55, 1.0, lit) * warm, _lerp(0.50, 0.82, lit), _lerp(0.60, 0.74, lit)], -1)[None]
    # patchy snow: 2D noise decides where rock shows through
    n2 = _blur(rng.random((h // 4 + 1, w // 4 + 1)), 2)
    n2 = np.kron(n2, np.ones((4, 4)))[:h, :w]
    n2 = (n2 - n2.min()) / (n2.max() - n2.min())
    depth = np.clip((Y - prof[None, :]) / (h * 0.45), 0, 1)
    snow_amt = np.clip(1.25 - depth * 1.3 - (n2 - 0.5) * 1.2, 0, 1)[..., None]
    rock = np.array([0.20, 0.19, 0.24]) * (0.7 + 0.6 * lit[None, :, None])
    col = rock * (1 - snow_amt) + lit_c * snow_amt
    img = np.where(mask[..., None], np.clip(col, 0, 1), img)
    # mist band
    mist = np.exp(-((Y - h * 0.75) / (h * 0.045)) ** 2)[..., None] * 0.6
    img = img * (1 - mist) + np.array([0.88, 0.74, 0.70]) * mist
    # mid and near ridges, darker and bluer
    for lev, amp, colr in ((0.81, 0.09, (0.17, 0.16, 0.22)), (0.91, 0.07, (0.07, 0.07, 0.09))):
        r = _ridge(w, rng, 8, 0.6)
        pr = h * (lev - amp * r)
        img = np.where((Y > pr[None, :])[..., None], np.array(colr), img)
    return np.clip(img, 0, 1)


def misty_hills(w, h, seed=9, palette=None):
    """Soft layered hills and a lake (bedroom landscape print)."""
    rng = np.random.default_rng(seed)
    pal = palette or [(0.86, 0.84, 0.78), (0.70, 0.70, 0.64), (0.52, 0.55, 0.50), (0.36, 0.40, 0.36), (0.22, 0.25, 0.23)]
    img = _grad(h, w, [(0.0, (0.80, 0.80, 0.78)), (0.5, (0.93, 0.90, 0.84)), (1.0, (0.86, 0.84, 0.78))])
    Y = np.arange(h)[:, None]
    for k, col in enumerate(pal[1:]):
        r = _ridge(w, rng, 6, 0.55)
        lev = 0.38 + 0.11 * k
        pr = h * (lev - 0.14 * r)
        m = (Y > pr[None, :])[..., None]
        fade = np.clip(1 - (Y - pr[None, :]) / (h * 0.5), 0.6, 1)[..., None]
        img = np.where(m, np.array(col) * fade + np.array(pal[0]) * (1 - fade), img)
    return np.clip(_blur(img, 1), 0, 1)


def abstract(w, h, seed=5, palette=None):
    """Warm abstract: soft colour fields, brush strokes and gold-leaf streaks."""
    rng = np.random.default_rng(seed)
    pal = palette or [(0.93, 0.89, 0.82), (0.78, 0.66, 0.50), (0.55, 0.40, 0.28), (0.25, 0.20, 0.17), (0.82, 0.62, 0.30)]
    img = np.ones((h, w, 3)) * np.array(pal[0])
    Y, X = np.mgrid[0:h, 0:w]
    for k in range(14):
        cx, cy = rng.uniform(0, w), rng.uniform(h * 0.2, h * 0.9)
        sx, sy = rng.uniform(w * 0.08, w * 0.35), rng.uniform(h * 0.03, h * 0.12)
        ang = rng.uniform(-0.5, 0.5)
        xr = (X - cx) * np.cos(ang) + (Y - cy) * np.sin(ang)
        yr = -(X - cx) * np.sin(ang) + (Y - cy) * np.cos(ang)
        a = np.exp(-(xr / sx) ** 2 - (yr / sy) ** 2)[..., None] * rng.uniform(0.35, 0.8)
        col = np.array(pal[1 + rng.integers(0, len(pal) - 2)])
        img = img * (1 - a) + col * a
    # gold streaks
    for k in range(5):
        y0 = rng.uniform(h * 0.3, h * 0.8)
        th = rng.uniform(-0.25, 0.25)
        d = np.abs((Y - y0) - np.tan(th) * (X - w / 2))
        a = np.clip(1 - d / rng.uniform(1.5, 4.0), 0, 1)[..., None] * (rng.random((h, w, 1)) > 0.35)
        img = img * (1 - a) + np.array(pal[-1]) * a
    grain = rng.normal(0, 0.012, (h, w, 1))
    return np.clip(img + grain, 0, 1)


# ---------------------------------------------------------------- blender glue
def image(name: str, rgb: np.ndarray) -> bpy.types.Image:
    """numpy HxWx3 (sRGB 0..1, row 0 = top) -> packed Blender image."""
    img = bpy.data.images.get(name)
    if img is not None:
        return img
    h, w, _ = rgb.shape
    img = bpy.data.images.new(name, w, h, alpha=False)
    rgba = np.concatenate([rgb[::-1], np.ones((h, w, 1))], axis=2).astype(np.float32)
    img.pixels.foreach_set(rgba.ravel())
    img.update()
    img.pack()
    return img


def _uv_image_node(nt, img):
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = img
    t.interpolation = "Cubic"
    uv = nt.nodes.new("ShaderNodeTexCoord")
    nt.links.new(uv.outputs["UV"], t.inputs["Vector"])
    return t


def screen_material(name, img, strength, kelvin=None):
    """Glossy black glass with the picture glowing through it. `kelvin`: the
    views' white balance; the picture is pre-warmed by that blackbody colour so
    it reads with its own colours after the view's correction."""
    m = bpy.data.materials.get(f"MAT_{name}")
    if m is not None:
        return m
    m = bpy.data.materials.new(f"MAT_{name}")
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    t = _uv_image_node(nt, img)
    bsdf.inputs["Base Color"].default_value = (0.005, 0.005, 0.005, 1)
    bsdf.inputs["Roughness"].default_value = 0.2
    bsdf.inputs["Coat Weight"].default_value = 0.25
    bsdf.inputs["Coat Roughness"].default_value = 0.15
    col = t.outputs["Color"]
    if kelvin:
        bb = nt.nodes.new("ShaderNodeBlackbody")
        bb.inputs["Temperature"].default_value = kelvin
        mul = nt.nodes.new("ShaderNodeMix")
        mul.data_type = "RGBA"
        mul.blend_type = "MULTIPLY"
        mul.inputs["Factor"].default_value = 1.0
        nt.links.new(col, mul.inputs["A"])
        nt.links.new(bb.outputs["Color"], mul.inputs["B"])
        col = mul.outputs["Result"]
    nt.links.new(col, bsdf.inputs["Emission Color"])
    bsdf.inputs["Emission Strength"].default_value = strength
    return m


def canvas_material(name, img, roughness=0.8):
    m = bpy.data.materials.get(f"MAT_{name}")
    if m is not None:
        return m
    m = bpy.data.materials.new(f"MAT_{name}")
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    t = _uv_image_node(nt, img)
    nt.links.new(t.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = roughness
    return m


def leaves(w, h, seed=7, n=34, palette=None):
    """Seamless tile of soft olive/sage leaves on a transparent ground (RGBA)."""
    rng = np.random.default_rng(seed)
    pal = palette or [(0.55, 0.58, 0.36), (0.66, 0.66, 0.42), (0.47, 0.52, 0.32), (0.72, 0.70, 0.50), (0.60, 0.55, 0.36)]
    rgba = np.zeros((h, w, 4))
    for k in range(n):
        cx, cy = rng.uniform(0, w), rng.uniform(0, h)
        L = rng.uniform(0.11, 0.2) * w
        Wd = L * rng.uniform(0.42, 0.6)
        ang = rng.uniform(0, 2 * np.pi)
        col = np.array(pal[rng.integers(0, len(pal))]) * rng.uniform(0.9, 1.08)
        lobes = rng.integers(0, 2)
        for ox in (-w, 0, w):
            for oy in (-h, 0, h):
                x0, x1 = int(max(0, cx + ox - L)), int(min(w, cx + ox + L + 1))
                y0, y1 = int(max(0, cy + oy - L)), int(min(h, cy + oy + L + 1))
                if x0 >= x1 or y0 >= y1:
                    continue
                Y, X = np.mgrid[y0:y1, x0:x1]
                dx, dy = X - (cx + ox), Y - (cy + oy)
                s = (dx * np.cos(ang) + dy * np.sin(ang)) / L + 0.5
                t = -dx * np.sin(ang) + dy * np.cos(ang)
                half = Wd / 2 * np.clip(np.sin(np.pi * np.clip(s, 0, 1)), 0, 1) ** 0.85
                if lobes:      # maple-like: three soft lobes
                    half = half * (1 + 0.35 * np.cos(np.clip(s, 0, 1) * np.pi * 5) ** 2)
                inside = (s >= 0) & (s <= 1) & (np.abs(t) <= half)
                edge = np.clip((half - np.abs(t)) / 2.5, 0, 1) * inside
                shade = 0.88 + 0.12 * np.sign(t)
                vein = np.exp(-(t / 1.3) ** 2) * (s > 0.05) * (s < 0.95) * 0.35
                c = col[None, None, :] * shade[..., None] * (1 - vein[..., None])
                a = (edge * 0.92)[..., None]
                dst = rgba[y0:y1, x0:x1]
                dst[..., :3] = dst[..., :3] * (1 - a) + c * a
                dst[..., 3:] = dst[..., 3:] + a * (1 - dst[..., 3:])
    return np.clip(rgba, 0, 1)


def image_rgba(name, rgba):
    img = bpy.data.images.get(name)
    if img is not None:
        return img
    h, w, _ = rgba.shape
    img = bpy.data.images.new(name, w, h, alpha=True)
    img.pixels.foreach_set(rgba[::-1].astype(np.float32).ravel())
    img.update()
    img.pack()
    return img


def overlay_material(name, base_mat, img, size):
    """Copy of a textured house finish with a packed RGBA picture laid over its colour
    (box-projected on object coordinates, one picture tile = `size` metres)."""
    m = bpy.data.materials.get(f"MAT_{name}")
    if m is not None:
        return m
    m = base_mat.copy()
    m.name = f"MAT_{name}"
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    link = bsdf.inputs["Base Color"].links
    base_col = link[0].from_socket if link else None
    coord = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1 / size, 1 / size, 1 / size)
    nt.links.new(coord.outputs["Object"], mp.inputs["Vector"])
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = img
    t.projection = "BOX"
    t.projection_blend = 0.1
    nt.links.new(mp.outputs["Vector"], t.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    if base_col is not None:
        nt.links.new(base_col, mix.inputs["A"])
    else:
        mix.inputs["A"].default_value = bsdf.inputs["Base Color"].default_value
    nt.links.new(t.outputs["Color"], mix.inputs["B"])
    nt.links.new(t.outputs["Alpha"], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    return m


def planets(w, h, seed=21):
    """Kids' wallpaper: orange, peach and dusty-blue planets (some ringed) and small stars on cream."""
    rng = np.random.default_rng(seed)
    img = np.ones((h, w, 3)) * np.array([0.96, 0.90, 0.80])
    Y, X = np.mgrid[0:h, 0:w]
    pal = [(0.90, 0.55, 0.30), (0.95, 0.68, 0.45), (0.55, 0.65, 0.78), (0.85, 0.45, 0.28), (0.98, 0.80, 0.55)]
    cell = w / 4.2
    for gy in np.arange(cell * 0.5, h, cell * 0.95):
        for gx in np.arange(cell * 0.5, w, cell):
            cx, cy = gx + rng.uniform(-0.3, 0.3) * cell, gy + rng.uniform(-0.3, 0.3) * cell
            r = rng.uniform(0.12, 0.24) * cell
            col = np.array(pal[rng.integers(0, len(pal))])
            d = np.sqrt((X - cx) ** 2 + (Y - cy) ** 2)
            m = np.clip(r - d + 1, 0, 1)
            shade = np.clip(1 - ((X - cx + r * 0.4) ** 2 + (Y - cy + r * 0.4) ** 2) / (r * r * 4), 0.75, 1)
            band = 0.9 + 0.1 * np.sin((Y - cy) / max(r, 1) * 6)
            c = col[None, None, :] * (shade * band)[..., None]
            img = img * (1 - m[..., None]) + c * m[..., None]
            if rng.random() < 0.4:                         # ring
                ang = rng.uniform(-0.5, 0.5)
                xr = (X - cx) * np.cos(ang) + (Y - cy) * np.sin(ang)
                yr = -(X - cx) * np.sin(ang) + (Y - cy) * np.cos(ang)
                e = np.abs(np.sqrt((xr / (r * 1.8)) ** 2 + (yr / (r * 0.45)) ** 2) - 1)
                ring = np.clip(1 - e / 0.07, 0, 1) * ((yr > 0) | (d > r))
                img = img * (1 - ring[..., None] * 0.9) + np.array([0.82, 0.62, 0.38]) * ring[..., None] * 0.9
            for s in range(2):                             # stars
                sx, sy = cx + rng.uniform(0.4, 0.6) * cell * rng.choice([-1, 1]), cy + rng.uniform(0.3, 0.5) * cell
                sr = rng.uniform(2.5, 5)
                star = np.clip(1 - (np.abs(X - sx) * np.abs(Y - sy)) ** 0.5 / sr - np.hypot(X - sx, Y - sy) / (sr * 3), 0, 1)
                img = img * (1 - star[..., None]) + np.array([0.92, 0.72, 0.42]) * star[..., None]
    return np.clip(img, 0, 1)


def shapes(w, h, seed=31):
    """Wardrobe doors: big soft abstract shapes in peach, cream and dusty blue."""
    rng = np.random.default_rng(seed)
    img = np.ones((h, w, 3)) * np.array([0.93, 0.87, 0.80])
    Y, X = np.mgrid[0:h, 0:w]
    for cx, cy, rx, ry, col in ((0.15, 0.25, 0.55, 0.33, (0.88, 0.55, 0.42)), (0.85, 0.82, 0.6, 0.35, (0.40, 0.50, 0.66)),
                                (0.55, 0.55, 0.35, 0.22, (0.95, 0.88, 0.80)), (0.1, 0.9, 0.3, 0.2, (0.86, 0.70, 0.58))):
        wob = 1 + 0.12 * np.sin(np.arctan2(Y / h - cy, X / w - cx) * 3 + rng.uniform(0, 6))
        d = np.sqrt(((X / w - cx) / rx) ** 2 + ((Y / h - cy) / ry) ** 2) / wob
        m = np.clip((1 - d) * 60, 0, 1)[..., None]
        img = img * (1 - m) + np.array(col) * m
    return np.clip(img, 0, 1)


def nebula(w, h, seed=13):
    """Space nebula: purple-blue clouds, a warm core and stars (gaming TV)."""
    rng = np.random.default_rng(seed)
    img = np.zeros((h, w, 3)) + np.array([0.02, 0.02, 0.05])
    Y, X = np.mgrid[0:h, 0:w]
    for k in range(10):
        cx, cy = rng.uniform(0.2, 0.8) * w, rng.uniform(0.25, 0.75) * h
        sx, sy = rng.uniform(0.1, 0.3) * w, rng.uniform(0.08, 0.2) * h
        a = np.exp(-((X - cx) / sx) ** 2 - ((Y - cy) / sy) ** 2)[..., None]
        col = np.array([(0.45, 0.20, 0.75), (0.20, 0.35, 0.85), (0.95, 0.45, 0.25), (0.85, 0.25, 0.55)][k % 4])
        img = img + col * a * rng.uniform(0.3, 0.7)
    noise = _blur(rng.random((h // 4 + 1, w // 4 + 1)), 2)
    noise = np.kron(noise, np.ones((4, 4)))[:h, :w]
    img = img * (0.6 + 0.8 * noise[..., None])
    stars = (rng.random((h, w)) > 0.997)[..., None] * rng.uniform(0.6, 1.0, (h, w, 1))
    return np.clip(img + stars, 0, 1)


def neon(w, h, kind=0):
    """Generic neon-line art on black (no characters): ring, triangle, or wave."""
    img = np.zeros((h, w, 3)) + 0.015
    Y, X = np.mgrid[0:h, 0:w]
    cx, cy = w / 2, h / 2
    col = np.array([(0.15, 0.85, 1.0), (1.0, 0.25, 0.75), (1.0, 0.6, 0.15)][kind % 3])
    if kind % 3 == 0:
        d = np.abs(np.hypot(X - cx, Y - cy) - w * 0.3)
    elif kind % 3 == 1:
        pts = [(cx, cy - h * 0.25), (cx + w * 0.3, cy + h * 0.18), (cx - w * 0.3, cy + h * 0.18)]
        d = np.full((h, w), 1e9)
        for (ax, ay), (bx, by) in zip(pts, pts[1:] + pts[:1]):
            vx, vy = bx - ax, by - ay
            t = np.clip(((X - ax) * vx + (Y - ay) * vy) / (vx * vx + vy * vy), 0, 1)
            d = np.minimum(d, np.hypot(X - ax - t * vx, Y - ay - t * vy))
    else:
        d = np.abs(Y - (cy + h * 0.12 * np.sin((X - cx) / w * np.pi * 4)))
    core = np.clip(1 - d / (w * 0.012), 0, 1)[..., None]
    glow = np.exp(-(d / (w * 0.06)) ** 2)[..., None] * 0.45
    return np.clip(img + col * glow + (col * 0.4 + 0.6) * core, 0, 1)
