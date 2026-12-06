"""The shell: walls, openings, floors, ceilings, beams, coves, skirting,
thresholds, doors and windows, built ONLY from dimensions.toml.

No dimension literals live here (blender/tools/test_no_literals.py): every
size comes from `D` (blender/lib/dims.py). Allowed bare numbers: 0, 1, 2, 0.5.
"""
from __future__ import annotations

import math

import bmesh
import bpy
from mathutils import Vector

import dims
import geo
import materials


# ---------------------------------------------------------------- wall frame
class Frame:
    """Coordinates along / across a wall. a = along the wall axis, c = across."""

    def __init__(self, w: dims.Wall):
        self.w = w
        x0, y0, x1, y1 = w.rect
        if w.axis == "x":
            self.c_lo, self.c_hi = y0, y1
            self.start, self.end = x0, x1
        else:
            self.c_lo, self.c_hi = x0, x1
            self.start, self.end = y0, y1
        self.c_mid = (self.c_lo + self.c_hi) / 2

    def xy(self, a, c):
        return (a, c) if self.w.axis == "x" else (c, a)

    def rect(self, a0, c0, z0, a1, c1, z1):
        """Wall-frame box -> world (x0, y0, z0, x1, y1, z1)."""
        (xa, ya), (xb, yb) = self.xy(a0, c0), self.xy(a1, c1)
        return (min(xa, xb), min(ya, yb), z0, max(xa, xb), max(ya, yb), z1)

    def side_of(self, D, room_id, a):
        """+1 if `room_id` lies on the c_hi side of the wall at `a`, -1 if on c_lo."""
        off = D.build.sample_offset
        hx, hy = self.xy(a, self.c_hi + off)
        return 1 if D.room[room_id].contains(hx, hy) else -1

    def inside_room(self, D, a):
        """(room, side) for the indoor room beside the wall at `a` (prefers non-outdoor)."""
        off = D.build.sample_offset
        found = []
        for side, c in ((1, self.c_hi + off), (-1, self.c_lo - off)):
            r = D.room_at(*self.xy(a, c))
            if r is not None:
                found.append((r, side))
        found.sort(key=lambda rs: rs[0].outdoor)
        return found[0] if found else (None, 1)


def _mat_index(obj, mat):
    mats = obj.data.materials
    for i, m in enumerate(mats):
        if m == mat:
            return i
    mats.append(mat)
    return len(mats) - 1


# ---------------------------------------------------------------- walls
def walls(D, coll):
    lv, b = D.levels, D.build
    z0, z1 = -lv.slab, lv.ceiling + lv.slab
    out = []
    for w in D.walls:
        x0, y0, x1, y1 = w.rect
        obj = geo.box(f"WALL_{w.id}", x0, y0, z0, x1, y1, z1, coll)
        obj["class"] = w.cls
        if w.openings:
            bm = bmesh.new()
            for o in w.openings:
                _cutter(D, w, o, bm, z0)
            cut = geo.from_bmesh(f"CUT_{w.id}", bm, coll)
            geo.boolean(obj, cut)
            geo.remove(cut)
        _paint(D, obj, w, z0, z1)
        out.append(obj)
    return out


def _cutter(D, w, o, bm, z0):
    b = D.build
    F = Frame(w)
    a0, a1 = o.a0, o.a1
    e0 = a0 - b.cutter_overshoot if abs(a0 - F.start) < b.gap_tolerance else a0
    e1 = a1 + b.cutter_overshoot if abs(a1 - F.end) < b.gap_tolerance else a1
    zb = o.sill if o.sill > 0 else z0 - b.cutter_overshoot
    c0, c1 = F.c_lo - b.cutter_overshoot, F.c_hi + b.cutter_overshoot
    if o.kind == "arch":
        spring = o.get("spring")
        curve = geo.arch_profile(a0, a1, zb, spring, o.head, b.arch_segments)
        curve = curve[curve.index((a1, spring)):]          # a1 -> over the top -> a0, at the spring line
        prof = [(e0, zb), (e1, zb), (e1, spring)] + [p for p in curve if p != (e1, spring)]
        if prof[-1] != (e0, spring):
            prof.append((e0, spring))
        geo.add_prism(bm, prof, w.axis, c0, c1)
    else:
        geo.add_box(bm, *F.rect(e0, c0, zb, e1, c1, o.head))


def _paint(D, obj, w, z0, z1):
    """Material per face: the finish of the room each face looks into."""
    b = D.build
    reveal_room = next((D.room[r] for r in w.rooms if r in D.room and not D.room[r].outdoor), None)
    reveal = materials.get(D, "paint_reveal" if reveal_room is None or reveal_room.wall != "tile_bath" else "tile_bath")
    ext = materials.get(D, "paint_ext")
    for p in obj.data.polygons:
        c, n = p.center, p.normal
        if abs(n.z) > 0.5:
            hidden = c.z >= z1 - b.gap_tolerance or c.z <= z0 + b.gap_tolerance
            mat = ext if hidden else reveal
        else:
            sx, sy = c.x + n.x * b.sample_offset, c.y + n.y * b.sample_offset
            r = D.room_at(sx, sy)
            if r is not None:
                mat = materials.get(D, r.wall)
            elif D.wall_at(sx, sy) is not None:
                mat = reveal
            else:
                mat = ext
        p.material_index = _mat_index(obj, mat)


# ---------------------------------------------------------------- floors, ceilings
def floors_ceilings(D, room_colls):
    lv = D.levels
    for r in D.rooms:
        coll = room_colls[r.id]
        xs, ys, cov = geo.poly_cells(r.polygon)
        geo.cells_slab(f"FLOOR_{r.id}", xs, ys, cov, -lv.slab, 0, coll, materials.get(D, r.floor))
        geo.cells_slab(f"CEIL_{r.id}", xs, ys, cov, r.ceiling, r.ceiling + lv.slab, coll,
                       materials.get(D, "paint_ceiling"))


def beams(D, coll):
    lv = D.levels
    mat = materials.get(D, "paint_ceiling")
    for bm_ in D.beams:
        x0, y0, x1, y1 = bm_.rect
        geo.box(f"BEAM_{bm_.id}", x0, y0, lv.beam_underside, x1, y1, lv.ceiling, coll, mat)


def thresholds(D, coll):
    lv = D.levels
    mat = materials.get(D, "threshold")
    for o in D.openings:
        if o.sill > 0:
            continue
        F = Frame(o.wall)
        geo.box(f"THRESHOLD_{o.id}", *F.rect(o.a0, F.c_lo, -lv.slab, o.a1, F.c_hi, 0), coll, mat)


# ---------------------------------------------------------------- coves
def _inward_strips(poly, width):
    """Rectangles along each edge of a rectilinear polygon, `width` deep, inward."""
    area2 = sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]))
    ccw = area2 > 0
    rects = []
    for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
        dx, dy = x1 - x0, y1 - y0
        L = math.hypot(dx, dy)
        nx, ny = (-dy / L, dx / L) if ccw else (dy / L, -dx / L)
        xa, ya = x0 + nx * width, y0 + ny * width
        xb, yb = x1 + nx * width, y1 + ny * width
        rects.append((min(x0, x1, xa, xb), min(y0, y1, ya, yb), max(x0, x1, xa, xb), max(y0, y1, ya, yb)))
    return rects


def coves(D, room_colls, kelvin, power_per_m):
    """Perimeter false ceiling: band, lip (fascia), and an LED strip behind the lip."""
    lv, b, li = D.levels, D.build, D.lighting
    ceil_mat = materials.get(D, "paint_ceiling")
    for r in D.rooms:
        if r.cove is None:
            continue
        cv = r.cove
        coll = room_colls[r.id]
        strips = _inward_strips(r.polygon, cv.width)
        poly_xs = [x for x, _ in r.polygon]
        poly_ys = [y for _, y in r.polygon]
        all_rects = strips + [(min(poly_xs), min(poly_ys), max(poly_xs), max(poly_ys))]
        xs, ys, _ = geo.cells(all_rects)
        band, inner = set(), set()
        for i in range(len(xs) - 1):
            for j in range(len(ys) - 1):
                cx, cy = (xs[i] + xs[i + 1]) / 2, (ys[j] + ys[j + 1]) / 2
                if not r.contains(cx, cy):
                    continue
                if any(x0 <= cx <= x1 and y0 <= cy <= y1 for x0, y0, x1, y1 in strips):
                    band.add((i, j))
                else:
                    inner.add((i, j))
        z_under = r.ceiling - cv.drop
        z_top = z_under + b.lip_thickness
        geo.cells_slab(f"{r.id}__cove_band", xs, ys, band, z_under, z_top, coll, ceil_mat)
        edges = geo.boundary_edges(xs, ys, band, inner)
        lips, leds = [], []
        for (xa, ya), (xb, yb), (nx, ny) in edges:
            # lip stands on the band side of the edge; LED sits just behind it
            t, wled = b.lip_thickness, li.cove_led_width
            if nx:
                x = xa
                lips.append((x - nx * t, ya, z_top, x, yb, z_top + cv.lip))
                leds.append((x - nx * (t + wled), ya, z_top, x - nx * t, yb, z_top + t))
            else:
                y = ya
                lips.append((xa, y - ny * t, z_top, xb, y, z_top + cv.lip))
                leds.append((xa, y - ny * (t + wled), z_top, xb, y - ny * t, z_top + t))
        geo.boxes(f"{r.id}__cove_lip", lips, coll, ceil_mat)
        strength = power_per_m / li.cove_led_width
        geo.boxes(f"{r.id}__cove_led", leds, coll, materials.emission(D, f"cove_{r.id}", kelvin, strength))


def band_centreline(D, r):
    """Points every `downlight_spacing` along the middle of a room's cove band."""
    cv, li = r.cove, D.lighting
    pts = []
    for (x0, y0, x1, y1) in _inward_strips(r.polygon, cv.width):
        sx, sy = x1 - x0, y1 - y0
        along_x = sx >= sy
        length = sx if along_x else sy
        if length < cv.width * 2:
            continue
        inner = length - cv.width * 2
        n = max(1, round(inner / li.downlight_spacing) + 1)
        for k in range(n):
            t = cv.width + (inner * k / (n - 1) if n > 1 else inner / 2)
            p = (x0 + t, (y0 + y1) / 2) if along_x else ((x0 + x1) / 2, y0 + t)
            if r.contains(*p) and all(math.dist(p, q) > li.downlight_spacing / 2 for q in pts):
                pts.append(p)
    return pts


# ---------------------------------------------------------------- skirting
def skirting(D, room_colls):
    lv, b = D.levels, D.build
    mat = materials.get(D, "skirting")
    t, h = lv.skirting_thickness, lv.skirting_height
    for r in D.rooms:
        if r.outdoor or r.wall == "tile_bath":
            continue
        poly = r.polygon
        area2 = sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]))
        ccw = area2 > 0
        n = len(poly)
        rects = []
        for k in range(n):
            (x0, y0), (x1, y1) = poly[k], poly[(k + 1) % n]
            dx, dy = x1 - x0, y1 - y0
            L = math.hypot(dx, dy)
            ux, uy = dx / L, dy / L
            nx, ny = (-uy, ux) if ccw else (uy, -ux)          # inward normal
            along_x = abs(ux) > 0.5
            # intervals (in t along the edge) backed by a wall and not by a floor-level opening
            ivs = []
            for w in D.walls:
                wx0, wy0, wx1, wy1 = w.rect
                if along_x:
                    face = wy1 if ny > 0 else wy0
                    if abs(face - y0) > b.gap_tolerance:
                        continue
                    lo, hi = max(min(x0, x1), wx0), min(max(x0, x1), wx1)
                else:
                    face = wx1 if nx > 0 else wx0
                    if abs(face - x0) > b.gap_tolerance:
                        continue
                    lo, hi = max(min(y0, y1), wy0), min(max(y0, y1), wy1)
                if hi - lo <= b.gap_tolerance:
                    continue
                pieces = [(lo, hi)]
                if (w.axis == "x") == along_x:
                    for o in w.openings:
                        if o.sill > 0:
                            continue
                        oa, ob = sorted((o.a0, o.a1))
                        nxt = []
                        for pa, pb in pieces:
                            if ob <= pa or oa >= pb:
                                nxt.append((pa, pb))
                                continue
                            if oa > pa:
                                nxt.append((pa, oa))
                            if ob < pb:
                                nxt.append((ob, pb))
                        pieces = nxt
                ivs += [p for p in pieces if p[1] - p[0] > b.gap_tolerance]
            for pa, pb in ivs:
                if not along_x:
                    # trim Y pieces at convex corners so they never overlap the X pieces
                    lo_v, hi_v = min(y0, y1), max(y0, y1)
                    if abs(pa - lo_v) < b.gap_tolerance:
                        pa += t
                    if abs(pb - hi_v) < b.gap_tolerance:
                        pb -= t
                    if pb - pa <= b.gap_tolerance:
                        continue
                    xa, xb = sorted((x0, x0 + nx * t))
                    rects.append((xa, pa, 0, xb, pb, h))
                else:
                    ya, yb = sorted((y0, y0 + ny * t))
                    rects.append((pa, ya, 0, pb, yb, h))
        geo.boxes(f"{r.id}__skirting", rects, room_colls[r.id], mat)


# ---------------------------------------------------------------- doors
def doors(D, coll):
    for o in D.openings:
        if o.kind == "door":
            _hinged(D, o, coll)
        elif o.kind == "slider":
            _slider(D, o, coll)
        elif o.kind == "shutter":
            _shutters(D, o, coll)


def _clip(F, a0, a1):
    return max(a0, F.start), min(a1, F.end)


def _hinged(D, o, coll):
    dr = D.doors
    F = Frame(o.wall)
    finish = materials.get(D, o.get("finish"))
    a0, a1, head = o.a0, o.a1, o.head
    jt, ex = dr.jamb_thickness, dr.jamb_depth_extra
    aw, at = dr.architrave_width, dr.architrave_thickness
    # frame: lining (two jambs + head) and architraves on both faces
    parts = [
        F.rect(a0, F.c_lo - ex, 0, a0 + jt, F.c_hi + ex, head),
        F.rect(a1 - jt, F.c_lo - ex, 0, a1, F.c_hi + ex, head),
        F.rect(a0 + jt, F.c_lo - ex, head - jt, a1 - jt, F.c_hi + ex, head),
    ]
    for c_face, s in ((F.c_hi, 1), (F.c_lo, -1)):
        ca, cb = sorted((c_face, c_face + s * at))
        for lo, hi in (_clip(F, a0 - aw, a0), _clip(F, a1, a1 + aw)):
            if hi - lo > D.build.gap_tolerance:
                parts.append(F.rect(lo, ca, 0, hi, cb, head + aw))
        lo, hi = _clip(F, a0 - aw, a1 + aw)
        parts.append(F.rect(lo, ca, head, hi, cb, head + aw))
    frame = geo.boxes(f"DOOR_{o.id}__frame", parts, coll, finish)
    frame["plan_id"] = o.id

    # leaf: origin exactly on the hinge axis
    swing = o.get("swings_into")
    s = F.side_of(D, swing, (a0 + a1) / 2)
    c_face = F.c_hi if s > 0 else F.c_lo
    lt = dr.main_leaf_thickness if o.get("finish") == "door_main" else dr.leaf_thickness
    gap = dr.leaf_gap
    lw = (a1 - a0) - jt * 2 - gap * 2
    d = 1 if o.get("hinge") == "start" else -1
    ah = a0 + jt + gap if d > 0 else a1 - jt - gap
    hx, hy = F.xy(ah, c_face)
    top = head - jt - gap
    leaf = geo.box(f"DOOR_{o.id}", *F.rect(ah, c_face, dr.undercut, ah + d * lw, c_face - s * lt, top),
                   coll, finish, origin=(hx, hy, 0))
    sign = d * s if o.wall.axis == "x" else -d * s
    leaf["plan_id"] = o.id
    leaf["hinge_axis"] = (0.0, 0.0, 1.0)
    leaf["swing_sign"] = sign
    leaf["max_swing_deg"] = dr.max_swing_deg
    leaf["swings_into"] = swing
    leaf.rotation_euler.z = sign * math.radians(dr.open_angle_deg)

    # handle (both faces), a child of the leaf
    metal = materials.get(D, "brass" if o.get("finish") == "door_main" else "steel")
    al = ah + d * (lw - dr.handle_inset)
    hz = dr.handle_height
    hd, hl, hp = dr.handle_diameter, dr.handle_length, dr.handle_projection
    rr, rd = dr.rose_diameter / 2, dr.rose_depth
    hparts = []
    for cf, sd in ((c_face, s), (c_face - s * lt, -s)):
        hparts.append(F.rect(al - rr, cf, hz - rr, al + rr, cf + sd * rd, hz + rr))          # rose
        hparts.append(F.rect(al - hd / 2, cf, hz - hd / 2, al + hd / 2, cf + sd * hp, hz + hd / 2))  # neck
        la, lb = sorted((al, al - d * hl))
        hparts.append(F.rect(la, cf + sd * (hp - hd), hz - hd / 2, lb, cf + sd * hp, hz + hd / 2))  # lever
    handle = geo.boxes(f"DOOR_{o.id}__handle", hparts, coll, metal, origin=(hx, hy, 0))
    handle.parent = leaf
    handle.location = (0, 0, 0)


def _slider(D, o, coll):
    win = D.windows
    F = Frame(o.wall)
    black = materials.get(D, o.get("finish"))
    glass = materials.get(D, "glass_clear")
    fw, depth = win.slider_frame_width, win.frame_depth
    a0, a1, head = o.a0, o.a1, o.head
    c0, c1 = F.c_mid - depth / 2, F.c_mid + depth / 2
    geo.boxes(f"DOOR_{o.id}__frame", [
        F.rect(a0, c0, 0, a0 + fw, c1, head), F.rect(a1 - fw, c0, 0, a1, c1, head),
        F.rect(a0 + fw, c0, head - fw, a1 - fw, c1, head), F.rect(a0 + fw, c0, 0, a1 - fw, c1, fw / 2)],
        coll, black)
    n = o.get("leaves")
    pw = ((a1 - a0) - fw * 2 + win.slider_overlap * (n - 1)) / n
    pt = depth / n
    for k in range(n):
        pa = a0 + fw + k * (pw - win.slider_overlap)
        pc0 = c0 + k * pt
        pc1 = pc0 + pt
        z0, z1 = fw / 2, head - fw
        org = F.xy(pa, pc0)
        panel = geo.boxes(f"DOOR_{o.id}__panel_{k + 1}", [
            F.rect(pa, pc0, z0, pa + fw, pc1, z1), F.rect(pa + pw - fw, pc0, z0, pa + pw, pc1, z1),
            F.rect(pa + fw, pc0, z0, pa + pw - fw, pc1, z0 + fw),
            F.rect(pa + fw, pc0, z1 - fw, pa + pw - fw, pc1, z1)], coll, black, origin=(*org, 0))
        g = geo.box(f"DOOR_{o.id}__panel_{k + 1}__glass",
                    *F.rect(pa + fw, (pc0 + pc1) / 2 - win.glass_thickness / 2, z0 + fw,
                            pa + pw - fw, (pc0 + pc1) / 2 + win.glass_thickness / 2, z1 - fw),
                    coll, glass, origin=(*org, 0))
        g.parent = panel
        g.location = (0, 0, 0)
        axis = (1.0, 0.0, 0.0) if o.wall.axis == "x" else (0.0, 1.0, 0.0)
        panel["plan_id"] = o.id
        panel["slide_axis"] = tuple(v * (1 if k == 0 else -1) for v in axis)
        panel["travel"] = pw - win.slider_overlap


def _shutters(D, o, coll):
    dr = D.doors
    F = Frame(o.wall)
    mat = materials.get(D, o.get("finish"))
    black = materials.get(D, "frame_black")
    n = o.get("leaves")
    a0, a1, head = o.a0, o.a1, o.head
    pw = (a1 - a0) / n
    st, tr = dr.shutter_thickness, dr.shutter_track
    geo.box(f"DOOR_{o.id}__track", *F.rect(a0, F.c_mid - st, head - tr, a1, F.c_mid + st, head), coll, black)
    for k in range(n):
        c0 = F.c_mid - st if k % 2 == 0 else F.c_mid
        pa = a0 + k * pw
        org = F.xy(pa, c0)
        p = geo.box(f"DOOR_{o.id}__shutter_{k + 1}", *F.rect(pa, c0, dr.undercut, pa + pw, c0 + st, head - tr),
                    coll, mat, origin=(*org, 0))
        p["plan_id"] = o.id
        sgn = -1.0 if k == n - 1 else 1.0          # each slides over its neighbour; the last one back over the one before
        p["slide_axis"] = (sgn, 0.0, 0.0) if o.wall.axis == "x" else (0.0, sgn, 0.0)
        p["travel"] = pw


# ---------------------------------------------------------------- windows
def windows(D, coll):
    win, lv = D.windows, D.levels
    black = materials.get(D, "frame_black")
    sill_mat = materials.get(D, "threshold")
    counts: dict[str, int] = {}
    for o in D.openings:
        if o.kind not in ("window", "vent", "french"):
            continue
        F = Frame(o.wall)
        room, s_in = F.inside_room(D, (o.a0 + o.a1) / 2)
        rid = room.id if room else "x"
        counts[rid] = counts.get(rid, 0) + 1
        name = f"WIN_{rid}_{counts[rid]}"
        a0, a1, z0, z1 = o.a0, o.a1, o.sill, o.head
        fw, fd, gt = win.frame_width, win.frame_depth, win.glass_thickness
        c0, c1 = F.c_mid - fd / 2, F.c_mid + fd / 2
        width = a1 - a0
        panes = max(1, math.ceil(width / win.max_pane_width)) if o.kind != "vent" else 1
        parts = [F.rect(a0, c0, z0, a0 + fw, c1, z1), F.rect(a1 - fw, c0, z0, a1, c1, z1),
                 F.rect(a0 + fw, c0, z1 - fw, a1 - fw, c1, z1), F.rect(a0 + fw, c0, z0, a1 - fw, c1, z0 + fw)]
        pane_w = (width - fw * 2 - fw * (panes - 1)) / panes
        for k in range(1, panes):
            pa = a0 + fw + k * pane_w + (k - 1) * fw
            parts.append(F.rect(pa, c0, z0 + fw, pa + fw, c1, z1 - fw))
        rows = [(z0 + fw, z1 - fw)]
        if o.kind == "french":
            tz = win.french_transom
            parts.append(F.rect(a0 + fw, c0, tz - fw / 2, a1 - fw, c1, tz + fw / 2))
            rows = [(z0 + fw, tz - fw / 2), (tz + fw / 2, z1 - fw)]
        frame = geo.boxes(name, parts, coll, black)
        frame["plan_id"] = o.id
        gmat = materials.get(D, "glass_frosted" if o.kind == "vent" else "glass_clear")
        glass = []
        for k in range(panes):
            pa = a0 + fw + k * (pane_w + fw)
            for ra, rb in rows:
                glass.append(F.rect(pa, F.c_mid - gt / 2, ra, pa + pane_w, F.c_mid + gt / 2, rb))
        geo.boxes(f"{name}__glass", glass, coll, gmat)
        if o.kind == "vent":
            n = win.vent_louvres
            step = (z1 - z0) / (n + 1)
            lv_parts = [F.rect(a0 + fw, c0 - s_in * fw, z0 + step * k, a1 - fw, c0, z0 + step * k + fw / 2)
                        for k in range(1, n + 1)]
            geo.boxes(f"{name}__louvres", lv_parts, coll, gmat)
        # marble sill board inside (reveal part + projecting nosing)
        face_in = F.c_hi if s_in > 0 else F.c_lo
        if z0 > 0:
            t = win.sill_board_thickness
            ca, cb = sorted((F.c_mid + s_in * fd / 2, face_in))
            na, nb = sorted((face_in, face_in + s_in * win.sill_board_projection))
            lo, hi = _clip(F, a0 - win.sill_board_ear, a1 + win.sill_board_ear)
            geo.boxes(f"{name}__sill", [F.rect(a0, ca, z0 - t, a1, cb, z0), F.rect(lo, na, z0 - t, hi, nb, z0)],
                      coll, sill_mat)
        if o.kind == "french":
            _juliet(D, F, o, -s_in, coll, black)


def _juliet(D, F, o, s_out, coll, mat):
    win, lv = D.windows, D.levels
    face = F.c_hi if s_out > 0 else F.c_lo
    c = face + s_out * win.juliet_offset
    bar, sp = win.railing_bar, win.railing_spacing
    ca, cb = sorted((c, c + s_out * bar))
    a0, a1 = o.a0, o.a1
    h = lv.juliet_railing_height
    parts = [F.rect(a0, ca, h - bar, a1, cb, h), F.rect(a0, ca, sp, a1, cb, sp + bar)]
    n = max(2, math.floor((a1 - a0) / sp))
    for k in range(n + 1):
        a = a0 + (a1 - a0 - bar) * k / n
        parts.append(F.rect(a, ca, 0, a + bar, cb, h))
    geo.boxes(f"WIN_rail_{o.id}", parts, coll, mat)


# ---------------------------------------------------------------- portal lights
def portals(D, coll, opening_ids):
    """Area-light portals in the given windows (guide sky sampling indoors)."""
    out = []
    for oid in opening_ids:
        o = D.opening[oid]
        F = Frame(o.wall)
        room, s_in = F.inside_room(D, (o.a0 + o.a1) / 2)
        pad = D.lighting.portal_padding
        face_in = F.c_hi if s_in > 0 else F.c_lo
        x, y = F.xy((o.a0 + o.a1) / 2, face_in)
        ld = bpy.data.lights.new(f"PORTAL_{oid}", "AREA")
        ld.shape = "RECTANGLE"
        ld.size = (o.a1 - o.a0) + pad * 2
        ld.size_y = (o.head - o.sill) + pad * 2
        ld.cycles.is_portal = True
        ob = bpy.data.objects.new(f"PORTAL_{oid}", ld)
        ob.location = (x, y, (o.sill + o.head) / 2)
        # area light emits along its local -Z: point it into the room
        nx, ny = F.xy(0, s_in)
        direction = Vector((nx, ny, 0)).normalized()
        ob.rotation_euler = (-direction).to_track_quat("Z", "Y").to_euler()
        coll.objects.link(ob)
        out.append(ob)
    return out
