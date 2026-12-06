"""Phase 2 shared builders: a local placement frame, a multi-material mesh
builder, and the pieces every room reuses (sofas, cushions, tables, rugs, fans,
chandeliers, TVs, art, curtains, shelves, drawers, doors, seat markers).

Sizes always come from the caller (a [furniture.<room>] table in
dimensions.toml). Nothing here knows a house dimension; the only numbers are
proportions inside a piece (for example a cushion's corner roundness).

Local frame of a piece (Frame):
    origin (x, y) on the floor, rot = Blender Z rotation (radians)
    local -v is the piece's FRONT (it faces the room); +u is to the right of a
    viewer standing in front of it, looking at it.
    Frame.on_wall(x, y, inward) puts the back of the piece on a wall face whose
    inward normal (into the room) is `inward`.

Moving parts (for data/interactions.json in Part E):
    drawers -> origin at the middle of the front face; slide_axis (world), travel
    hinged  -> origin on the hinge axis; hinge_axis, swing_sign, max_swing_deg
    seats   -> an empty "<name>__seat_<k>" with seat_height, facing_deg
"""
from __future__ import annotations

import math

import bmesh
import bpy
from mathutils import Matrix, Vector

import geo
import materials


# ---------------------------------------------------------------- frame
class Frame:
    def __init__(self, x: float, y: float, rot: float = 0.0, z: float = 0.0):
        self.x, self.y, self.z, self.rot = x, y, z, rot
        self.c, self.s = math.cos(rot), math.sin(rot)

    @classmethod
    def on_wall(cls, x, y, inward, z=0.0):
        nx, ny = inward
        return cls(x, y, math.atan2(nx, -ny), z)

    def w(self, u, v, z=0.0):
        return (self.x + u * self.c - v * self.s, self.y + u * self.s + v * self.c, self.z + z)

    def vec(self, du, dv, dz=0.0):
        return (du * self.c - dv * self.s, du * self.s + dv * self.c, dz)

    def sub(self, u, v, drot=0.0, z=0.0):
        """A frame inside this one: origin at local (u, v), turned by drot."""
        x, y, zz = self.w(u, v, z)
        return Frame(x, y, self.rot + drot, zz)

    @property
    def front_deg(self):
        """Compass-free facing: the world angle (deg, CCW from +X) the front points to."""
        fx, fy, _ = self.vec(0, -1)
        return math.degrees(math.atan2(fy, fx))


WORLD = Frame(0.0, 0.0, 0.0)


# ---------------------------------------------------------------- mesh builder
class MB:
    """Accumulate boxes, cylinders, prisms... in local coordinates, with one
    material slot per material, then make one object placed by a Frame."""

    def __init__(self):
        self.bm = bmesh.new()
        self.mats: list = []

    def mi(self, mat):
        if mat not in self.mats:
            self.mats.append(mat)
        return self.mats.index(mat)

    def _paint(self, faces, mat):
        i = self.mi(mat)
        for f in faces:
            f.material_index = i

    def box(self, u0, v0, z0, u1, v1, z1, mat):
        self._paint(geo.add_box(self.bm, u0, v0, z0, u1, v1, z1), mat)
        return self

    def cyl(self, cu, cv, z0, r, h, mat, seg=24, r2=None, axis="z"):
        """Cylinder/cone. axis z: base at z0. axis u/v: base centre at (cu, cv, z0), runs +h along u/v."""
        m = Matrix.Translation((0, 0, h / 2))
        if axis == "u":
            m = Matrix.Rotation(math.pi / 2, 4, "Y") @ m
        elif axis == "v":
            m = Matrix.Rotation(-math.pi / 2, 4, "X") @ m
        m = Matrix.Translation((cu, cv, z0)) @ m
        ret = bmesh.ops.create_cone(self.bm, cap_ends=True, cap_tris=False, segments=seg, radius1=r,
                                    radius2=r if r2 is None else r2, depth=h, matrix=m)
        self._paint({f for v in ret["verts"] for f in v.link_faces}, mat)
        return self

    def sphere(self, cu, cv, cz, r, mat, seg=24, rings=12, scale=(1, 1, 1)):
        m = Matrix.Translation((cu, cv, cz)) @ Matrix.Diagonal((*scale, 1))
        ret = bmesh.ops.create_uvsphere(self.bm, u_segments=seg, v_segments=rings, radius=r, matrix=m)
        self._paint({f for v in ret["verts"] for f in v.link_faces}, mat)
        return self

    def torus(self, cu, cv, cz, R, r, mat, seg=48, sides=12, axis="z"):
        """Torus of major radius R, tube radius r. axis = the ring's normal (z, u or v)."""
        rows = []
        for i in range(seg):
            a = 2 * math.pi * i / seg
            ring = []
            for j in range(sides):
                b = 2 * math.pi * j / sides
                p = Vector(((R + r * math.cos(b)) * math.cos(a), (R + r * math.cos(b)) * math.sin(a), r * math.sin(b)))
                if axis == "u":
                    p = Vector((p.z, p.y, p.x))
                elif axis == "v":
                    p = Vector((p.x, p.z, p.y))
                ring.append(self.bm.verts.new((cu + p.x, cv + p.y, cz + p.z)))
            rows.append(ring)
        faces = []
        for i in range(seg):
            for j in range(sides):
                a, b = rows[i], rows[(i + 1) % seg]
                faces.append(self.bm.faces.new((a[j], b[j], b[(j + 1) % sides], a[(j + 1) % sides])))
        bmesh.ops.recalc_face_normals(self.bm, faces=faces)
        self._paint(faces, mat)
        return self

    def prism(self, profile, axis, c0, c1, mat):
        """2D profile [(a, z)...] extruded across c0..c1. axis 'u': a = u, across = v; 'v': a = v, across = u."""
        faces = geo.add_prism(self.bm, profile, "x" if axis == "u" else "y", c0, c1)
        self._paint(faces, mat)
        return self

    def slab(self, pts, z0, z1, mat):
        """Polygon [(u, v)...] (CCW or CW) extruded from z0 to z1."""
        bot = [self.bm.verts.new((u, v, z0)) for u, v in pts]
        top = [self.bm.verts.new((u, v, z1)) for u, v in pts]
        faces = [self.bm.faces.new(top), self.bm.faces.new(list(reversed(bot)))]
        n = len(pts)
        for i in range(n):
            j = (i + 1) % n
            faces.append(self.bm.faces.new((bot[i], bot[j], top[j], top[i])))
        bmesh.ops.recalc_face_normals(self.bm, faces=faces)
        self._paint(faces, mat)
        return self

    def rrect(self, cu, cv, su, sv, z0, z1, radius, mat, seg=6):
        self.slab(rrect_pts(cu, cv, su, sv, radius, seg), z0, z1, mat)
        return self

    def disc(self, cu, cv, z0, z1, r, mat, seg=48):
        self.slab([(cu + r * math.cos(2 * math.pi * k / seg), cv + r * math.sin(2 * math.pi * k / seg)) for k in range(seg)],
                  z0, z1, mat)
        return self

    def obj(self, name, coll, F: Frame = WORLD, pivot=(0.0, 0.0, 0.0), bevel=None, smooth=None):
        pu, pv, pz = pivot
        if pu or pv or pz:
            bmesh.ops.translate(self.bm, vec=(-pu, -pv, -pz), verts=self.bm.verts[:])
        me = bpy.data.meshes.new(name)
        self.bm.normal_update()
        self.bm.to_mesh(me)
        self.bm.free()
        for m in self.mats:
            me.materials.append(m)
        ob = bpy.data.objects.new(name, me)
        ob.location = F.w(pu, pv, pz)
        ob.rotation_euler.z = F.rot
        coll.objects.link(ob)
        if bevel:
            w, segs = bevel
            m = ob.modifiers.new("bevel", "BEVEL")
            m.width = w
            m.segments = segs
            m.limit_method = "ANGLE"
            m.use_clamp_overlap = True
        if smooth is not None:
            geo.smooth(ob, smooth)
        return ob


def rrect_pts(cu, cv, su, sv, radius, seg=6):
    r = max(1e-5, min(radius, su / 2 - 1e-5, sv / 2 - 1e-5))
    pts = []
    for qx, qy, q in ((su / 2 - r, sv / 2 - r, 0), (-su / 2 + r, sv / 2 - r, 1), (-su / 2 + r, -sv / 2 + r, 2),
                      (su / 2 - r, -sv / 2 + r, 3)):
        for k in range(seg + 1):
            t = (q + k / seg) * math.pi / 2
            pts.append((cu + qx + r * math.cos(t), cv + qy + r * math.sin(t)))
    return pts


def soft_box(name, coll, F, u0, v0, z0, u1, v1, z1, mat, round_=None, segs=4, pivot=None):
    """Upholstered block (cushion, mattress, ottoman): a box with a soft bevel."""
    r = round_ if round_ is not None else min(u1 - u0, v1 - v0, z1 - z0) * 0.22
    ob = MB().box(u0, v0, z0, u1, v1, z1, mat).obj(name, coll, F, pivot or (0, 0, 0), bevel=(r, segs), smooth=60)
    return ob


def empty(name, coll, location, size=0.1):
    e = bpy.data.objects.new(name, None)
    e.empty_display_size = size
    e.location = location
    coll.objects.link(e)
    return e


def seat_marker(name, coll, F: Frame, u, v, seat_h, kind="seat"):
    """Empty at the sit point (seat top, centre), facing the piece's front."""
    e = empty(name, coll, F.w(u, v, seat_h))
    e.rotation_euler.z = F.rot
    e["seat"] = kind
    e["seat_height"] = seat_h
    e["facing_deg"] = F.front_deg
    return e


# ---------------------------------------------------------------- moving parts
def drawer(name, coll, F: Frame, u0, u1, z0, z1, v_front, depth, ft, front_mat, body_mat, travel, pull=None):
    """Drawer whose front face is at local v = v_front, opening toward -v (the room)."""
    org = ((u0 + u1) / 2, v_front, (z0 + z1) / 2)
    mb = MB().box(u0, v_front, z0, u1, v_front + ft, z1, front_mat)
    bu0, bu1, bz1 = u0 + ft, u1 - ft, z1 - (z1 - z0) * 0.25
    vb = v_front + ft + depth
    mb.box(bu0, v_front + ft, z0 + ft, bu0 + ft, vb, bz1, body_mat).box(bu1 - ft, v_front + ft, z0 + ft, bu1, vb, bz1, body_mat)
    mb.box(bu0, vb - ft, z0 + ft, bu1, vb, bz1, body_mat).box(bu0, v_front + ft, z0 + ft, bu1, vb, z0 + ft * 2, body_mat)
    if pull is not None:
        pm, pw, ph, pd = pull
        cu, cz = (u0 + u1) / 2, z1 - (z1 - z0) * 0.3
        mb.box(cu - pw / 2, v_front - pd, cz - ph / 2, cu + pw / 2, v_front, cz + ph / 2, pm)
    ob = mb.obj(name, coll, F, org)
    ob["slide_axis"] = F.vec(0, -1)
    ob["travel"] = travel
    return ob


def hinged_leaf(name, coll, F: Frame, u0, u1, z0, z1, v_front, t, mat, hinge_left, max_deg, extra=None):
    """Cabinet/wardrobe door: front face at v_front, hinge on its left or right edge."""
    hu = u0 if hinge_left else u1
    mb = MB().box(u0, v_front, z0, u1, v_front + t, z1, mat)
    if extra:
        extra(mb)
    ob = mb.obj(name, coll, F, (hu, v_front, z0))
    ob["hinge_axis"] = (0.0, 0.0, 1.0)
    ob["swing_sign"] = 1 if hinge_left else -1        # + = opens toward the front (-v) seen from above
    ob["max_swing_deg"] = max_deg
    return ob


def sliding_leaf(name, coll, F: Frame, u0, u1, z0, z1, v0, v1, mat, direction, travel, extra=None):
    """Sliding wardrobe panel: slides along local u (direction +1 / -1)."""
    mb = MB().box(u0, v0, z0, u1, v1, z1, mat)
    if extra:
        extra(mb)
    ob = mb.obj(name, coll, F, (u0 if direction > 0 else u1, v0, z0))
    ob["slide_axis"] = F.vec(direction, 0)
    ob["travel"] = travel
    return ob


# ---------------------------------------------------------------- upholstery
def sofa_run(name, coll, F: Frame, length, S, M, arm_left=False, arm_right=False, back_extend=(0.0, 0.0),
             seats=None, seat_markers=True):
    """One straight sofa run, back on local v = 0, front at v = -S.depth, from u = 0 to u = length.
    S: depth, seat_height, back_height, back_thickness, arm_width, arm_height, plinth_height,
       seat_cushion, seat_cushion_width.   M: fabric, plinth.
    back_extend = (before u = 0, after u = length): back cushions that run on past the seat (corner)."""
    d, sh, bh, bt = S.depth, S.seat_height, S.back_height, S.back_thickness
    aw, ah, ph, ct = S.arm_width, S.arm_height, S.plinth_height, S.seat_cushion
    rec = ph * 0.6
    ua = aw if arm_left else 0.0
    ub = length - (aw if arm_right else 0.0)
    out = []
    plinth = MB().box(rec, -d + rec, 0, length - rec, -rec, ph, M["plinth"]).obj(f"{name}__plinth", coll, F)
    out.append(plinth)
    out.append(soft_box(f"{name}__base", coll, F, 0, -d, ph, length, 0, sh - ct, M["fabric"], round_=(sh - ct - ph) * 0.3))
    # back: one long upholstered back on the frame + loose back cushions
    eb0, eb1 = back_extend
    out.append(soft_box(f"{name}__backrest", coll, F, ua - eb0, 0 - bt * 0.55, sh - ct, ub + eb1, 0, bh,
                        M["fabric"], round_=bt * 0.2))
    n = seats or max(1, round((ub - ua) / S.seat_cushion_width))
    wseg = (ub - ua) / n
    for k in range(n):
        a, b = ua + k * wseg, ua + (k + 1) * wseg
        out.append(soft_box(f"{name}__seat_cushion_{k + 1}", coll, F, a + 0.004, -d + 0.01, sh - ct, b - 0.004,
                            -bt * 0.55, sh, M["fabric"], round_=ct * 0.42, segs=5))
        bc = soft_box(f"{name}__back_cushion_{k + 1}", coll, F, a + 0.006, -bt * 1.45, sh, b - 0.006, -bt * 0.5,
                      bh - ct * 0.3, M["fabric"], round_=bt * 0.36, segs=5)
        out.append(bc)
        if seat_markers:
            seat_marker(f"{name}__seat_{k + 1}", coll, F, (a + b) / 2, -d * 0.55, sh)
    for extend, (s0, s1) in ((eb0, (ua - eb0, ua)), (eb1, (ub, ub + eb1))):
        if extend > 0:       # loose back cushion on the corner seat
            out.append(soft_box(f"{name}__corner_back_cushion_{len(out)}", coll, F, s0 + 0.006, -bt * 1.45, sh,
                                s1 - 0.006, -bt * 0.5, bh - ct * 0.3, M["fabric"], round_=bt * 0.36, segs=5))
    for flag, (u0, u1) in ((arm_left, (0, aw)), (arm_right, (length - aw, length))):
        if flag:
            out.append(soft_box(f"{name}__arm_{'L' if u0 == 0 else 'R'}", coll, F, u0, -d, ph, u1, 0, ah, M["fabric"],
                                round_=aw * 0.4, segs=5))
    return out


def pillow(name, coll, x, y, z, size, thickness, mat, rot_z=0.0, tilt=0.0):
    """Throw pillow, centre at (x, y, z), leaning back by `tilt` (rad) about its own width axis."""
    s, t = size, thickness
    ob = MB().box(-s / 2, -t / 2, -s / 2, s / 2, t / 2, s / 2, mat).obj(name, coll, WORLD, bevel=(t * 0.48, 5), smooth=80)
    # pinch the corners in (a stuffed pillow): pull edge mid-points in, corners stay
    for v in ob.data.vertices:
        ex, ez = abs(v.co.x) / (s / 2), abs(v.co.z) / (s / 2)
        v.co.y *= 1.0 - 0.55 * max(ex, ez) ** 3
    ob.location = (x, y, z)
    ob.rotation_euler = (tilt, 0.0, rot_z)
    return ob


def throw(name, coll, F: Frame, u0, u1, v_back, v_front, z_top, drop, t, mat):
    """Knitted throw draped over a seat back / arm: top run + hanging fall on the front."""
    mb = MB().box(u0, v_front, z_top - t, u1, v_back, z_top, mat)
    mb.box(u0, v_front - t, z_top - drop, u1, v_front, z_top, mat)
    return mb.obj(name, coll, F, bevel=(t * 0.45, 3), smooth=60)


# ---------------------------------------------------------------- tables, rugs
def round_table(name, coll, cx, cy, dia, h, top_t, top_mat, base_mat, base="drum", band_mat=None):
    mb = MB()
    r = dia / 2
    if base == "drum":
        mb.cyl(cx, cy, 0, r * 0.62, h - top_t, base_mat, seg=48)
    elif base == "pedestal":
        mb.cyl(cx, cy, 0, r * 0.45, top_t, base_mat, seg=48)
        mb.cyl(cx, cy, top_t, r * 0.12, h - top_t * 2, base_mat, seg=24)
    mb.cyl(cx, cy, h - top_t, r, top_t, top_mat, seg=64)
    if band_mat is not None:
        mb.cyl(cx, cy, h - top_t - top_t * 0.6, r * 1.004, top_t * 0.6, band_mat, seg=64)
    return mb.obj(name, coll, bevel=(top_t * 0.25, 2), smooth=40)


def rug(name, coll, cx, cy, su, sv, t, mat, rot=0.0, radius=None):
    ob = MB().rrect(0, 0, su, sv, 0, t, radius if radius is not None else t * 2, mat, seg=4).obj(
        name, coll, Frame(cx, cy, rot), bevel=(t * 0.45, 2))
    return ob


# ---------------------------------------------------------------- ceiling
def ceiling_fan(name, coll, cx, cy, z_ceiling, z_blades, dia, F_, M, blade_count=3, phase=0.0):
    """Modern 3-blade fan: canopy, downrod, motor, tapered wooden blades.
    F_: canopy_d, motor_d, motor_h, rod_d, blade_root_w, blade_tip_w, blade_t, blade_pitch_deg."""
    mb = MB()
    mh = F_.motor_h
    mb.cyl(cx, cy, z_ceiling - F_.canopy_h, F_.canopy_d / 2, F_.canopy_h, M["black"], seg=32)
    mb.cyl(cx, cy, z_blades + mh * 0.5, F_.rod_d / 2, z_ceiling - F_.canopy_h - (z_blades + mh * 0.5), M["black"], seg=12)
    mb.cyl(cx, cy, z_blades - mh * 0.5, F_.motor_d / 2, mh, M["black"], seg=40, r2=F_.motor_d / 2 * 0.82)
    mb.sphere(cx, cy, z_blades - mh * 0.5, F_.motor_d / 2 * 0.6, M["black"], scale=(1, 1, 0.35))
    body = mb.obj(f"{name}__motor", coll, smooth=40)
    R = dia / 2
    r0 = F_.motor_d / 2 * 0.7
    blades = []
    for k in range(blade_count):
        a = phase + 2 * math.pi * k / blade_count
        pts = []
        n = 12
        for i in range(n + 1):           # leading edge, root -> tip
            t = i / n
            w = F_.blade_root_w + (F_.blade_tip_w - F_.blade_root_w) * t
            sweep = math.sin(t * math.pi) * F_.blade_root_w * 0.35
            pts.append((r0 + (R - r0) * t, w / 2 + sweep))
        tip = pts[-1]
        for i in range(1, 6):            # rounded tip (half ellipse past the last section)
            th = math.pi / 2 - math.pi * i / 6
            pts.append((tip[0] + F_.blade_tip_w * 0.4 * math.cos(th), F_.blade_tip_w / 2 * math.sin(th)))
        for i in range(n, -1, -1):       # trailing edge, tip -> root
            t = i / n
            w = F_.blade_root_w + (F_.blade_tip_w - F_.blade_root_w) * t
            sweep = math.sin(t * math.pi) * F_.blade_root_w * 0.35
            pts.append((r0 + (R - r0) * t, -w / 2 + sweep))
        bmb = MB().slab(pts, -F_.blade_t / 2, F_.blade_t / 2, M["blade"])
        ob = bmb.obj(f"{name}__blade_{k + 1}", coll, bevel=(F_.blade_t * 0.45, 2), smooth=30)
        ob.location = (cx, cy, z_blades)
        ob.rotation_euler = (math.radians(F_.blade_pitch_deg), 0.0, a)
        blades.append(ob)
    return [body] + blades


def chandelier_ring(name, coll, lights, cx, cy, z_ceiling, z_ring, C, M, kelvin, power, bulb_strength):
    """Gold ring chandelier with vertical rods and small candle bulbs, hung on 4 wires.
    C: ring_d, ring_tube, rods, rod_d, rod_short, rod_long, canopy_d, wire_d, bulbs."""
    R = C.ring_d / 2
    mb = MB()
    mb.torus(cx, cy, z_ring, R, C.ring_tube, M["gold"], seg=64, sides=10)
    mb.torus(cx, cy, z_ring - C.rod_short * 0.35, R * 0.86, C.ring_tube * 0.6, M["gold"], seg=64, sides=8)
    mb.cyl(cx, cy, z_ceiling - C.canopy_h, C.canopy_d / 2, C.canopy_h, M["gold"], seg=32)
    for k in range(C.wires):
        a = 2 * math.pi * k / C.wires + math.pi / C.wires
        x0, y0 = cx + R * math.cos(a), cy + R * math.sin(a)
        dx, dy, dz = cx - x0, cy - y0, (z_ceiling - C.canopy_h) - z_ring
        L = math.sqrt(dx * dx + dy * dy + dz * dz)
        # a thin wire from the ring up to the canopy centre
        m = Matrix.Translation((x0, y0, z_ring)) @ Vector((dx, dy, dz)).to_track_quat("Z", "Y").to_matrix().to_4x4() @ \
            Matrix.Translation((0, 0, L / 2))
        ret = bmesh.ops.create_cone(mb.bm, cap_ends=True, segments=6, radius1=C.wire_d / 2, radius2=C.wire_d / 2,
                                    depth=L, matrix=m)
        mb._paint({f for v in ret["verts"] for f in v.link_faces}, M["gold"])
    n = C.rods
    for k in range(n):
        a = 2 * math.pi * k / n
        long_ = k % 2 == 0
        L = C.rod_long if long_ else C.rod_short
        rr = R + (C.ring_tube * 0.2 if long_ else -C.ring_tube * 0.2)
        x, y = cx + rr * math.cos(a), cy + rr * math.sin(a)
        z0 = z_ring - L * (0.3 if long_ else 0.2)          # rods stand up from the ring, as in the references
        mb.cyl(x, y, z0, C.rod_d / 2, L, M["gold"], seg=10)
    frame = mb.obj(f"{name}__frame", coll, smooth=40)
    bulb = materials.emission(None, f"{name}_bulb", kelvin, bulb_strength)
    bm2 = MB()
    nb = C.bulbs
    for k in range(nb):
        a = 2 * math.pi * (k + 0.5) / nb
        x, y = cx + R * 0.93 * math.cos(a), cy + R * 0.93 * math.sin(a)
        bm2.cyl(x, y, z_ring + C.ring_tube, C.rod_d * 0.35, C.rod_short * 0.25, M["gold"], seg=8)
        bm2.sphere(x, y, z_ring + C.ring_tube + C.rod_short * 0.25 + C.rod_d * 0.6, C.rod_d * 0.6, bulb, seg=12, rings=8,
                   scale=(1, 1, 1.6))
    bm2.obj(f"{name}__bulbs", coll, smooth=60)
    out = []
    for k in range(C.lights):
        a = 2 * math.pi * k / C.lights
        ld = bpy.data.lights.new(f"{name}__light_{k}", "POINT")
        ld.energy = power / C.lights
        ld.shadow_soft_size = C.rod_d * 2
        ld.use_temperature = True
        ld.temperature = kelvin
        ob = bpy.data.objects.new(f"{name}__light_{k}", ld)
        ob.visible_camera = False
        ob.location = (cx + R * 0.93 * math.cos(a), cy + R * 0.93 * math.sin(a), z_ring + C.ring_tube + C.rod_short * 0.35)
        lights.objects.link(ob)
        out.append(ob)
    return frame


# ---------------------------------------------------------------- screens, art, mirrors
def image_quad(name, coll, F: Frame, u0, u1, z0, z1, v, mat):
    """Quad facing local -v with UVs 0..1 (for screens and canvases)."""
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new()
    vs = [bm.verts.new((u0, v, z0)), bm.verts.new((u1, v, z0)), bm.verts.new((u1, v, z1)), bm.verts.new((u0, v, z1))]
    f = bm.faces.new(vs)
    for loop, co in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
        loop[uv].uv = co
    f.normal_update()
    if f.normal.y > 0:          # make it face -v
        f.normal_flip()
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    ob.location = (F.x, F.y, F.z)
    ob.rotation_euler.z = F.rot
    coll.objects.link(ob)
    return ob


def tv(name, coll, F: Frame, u_c, z_c, w, h, t, M, screen_mat, gap):
    """Wall-mounted TV with a thin black bezel; F on the wall face (v = 0)."""
    mb = MB().box(u_c - w / 2, -t, z_c - h / 2, u_c + w / 2, 0, z_c + h / 2, M["black"])
    body = mb.obj(f"{name}__body", coll, F, bevel=(t * 0.15, 1))
    b = gap
    image_quad(f"{name}__screen", coll, F, u_c - w / 2 + b, u_c + w / 2 - b, z_c - h / 2 + b * 1.6, z_c + h / 2 - b, -t - 0.0008,
               screen_mat)
    return body


def framed_art(name, coll, F: Frame, u_c, z_c, w, h, depth, frame_w, frame_mat, canvas_mat, mat_board=None, mount=0.0):
    """Framed picture on a wall (F on the wall face). mount = white mat board width."""
    mb = MB()
    u0, u1, z0, z1 = u_c - w / 2, u_c + w / 2, z_c - h / 2, z_c + h / 2
    mb.box(u0, -depth, z0, u1, -depth + frame_w * 0.25, z0 + frame_w, frame_mat)
    mb.box(u0, -depth, z1 - frame_w, u1, -depth + frame_w * 0.25, z1, frame_mat)
    mb.box(u0, -depth, z0, u0 + frame_w, -depth + frame_w * 0.25, z1, frame_mat)
    mb.box(u1 - frame_w, -depth, z0, u1, -depth + frame_w * 0.25, z1, frame_mat)
    mb.box(u0, -depth, z0, u1, 0, z1, frame_mat)          # box behind (sides)
    if mat_board is not None and mount > 0:
        mb.box(u0 + frame_w, -depth - 0.0005, z0 + frame_w, u1 - frame_w, -depth + frame_w * 0.25, z1 - frame_w, mat_board)
    ob = mb.obj(f"{name}__frame", coll, F)
    inset = frame_w + mount
    image_quad(f"{name}__canvas", coll, F, u0 + inset, u1 - inset, z0 + inset, z1 - inset, -depth - 0.001, canvas_mat)
    return ob


# ---------------------------------------------------------------- curtains
def curtains(name, coll, F: Frame, u0, u1, z_rod, z_hem, S, M, sheer=True, open_frac=0.75):
    """Rod across u0..u1 on the wall (F on the wall face), two gathered drapes at the ends and a
    sheer across the middle. S: rod_d, rod_offset, drape_width, fold_depth, fold_pitch, fabric_t."""
    out = []
    rod = MB().cyl(u0, -S.rod_offset, z_rod, S.rod_d / 2, u1 - u0, M["rod"], seg=16, axis="u")
    for uu in (u0, u1):
        rod.sphere(uu, -S.rod_offset, z_rod, S.rod_d * 0.9, M["rod"], seg=12, rings=8)
        rod.box(uu - S.rod_d * 0.3, -S.rod_offset, z_rod - S.rod_d * 0.3, uu + S.rod_d * 0.3, 0, z_rod + S.rod_d * 0.3, M["rod"])
    out.append(rod.obj(f"{name}__rod", coll, F, smooth=40))

    def pleated(nm, a0, a1, v_c, mat, amp, pitch):
        n = max(4, int((a1 - a0) / (pitch / 8)))
        front = []
        for i in range(n + 1):
            a = a0 + (a1 - a0) * i / n
            front.append((a, v_c + amp * math.sin(2 * math.pi * (a - a0) / pitch)))
        t = S.fabric_t
        pts = front + [(a, v + t) for a, v in reversed(front)]
        return MB().slab(pts, z_hem, z_rod - S.rod_d, mat).obj(nm, coll, F, smooth=70)

    dw = S.drape_width
    v_d = -S.rod_offset - S.fold_depth
    out.append(pleated(f"{name}__drape_L", u0, u0 + dw, v_d, M["drape"], S.fold_depth * 0.9, S.fold_pitch))
    out.append(pleated(f"{name}__drape_R", u1 - dw, u1, v_d, M["drape"], S.fold_depth * 0.9, S.fold_pitch))
    if sheer:
        out.append(pleated(f"{name}__sheer", u0 + dw * 0.6, u1 - dw * 0.6, -S.rod_offset + S.fold_depth * 0.2,
                           M["sheer"], S.fold_depth * 0.45, S.fold_pitch * 0.8))
    return out


# ---------------------------------------------------------------- small decor
def books(name, coll, x, y, z, sizes, mats, rot=0.0):
    """A stack of books lying flat: sizes [(w, d, t)...] bottom to top."""
    mb = MB()
    zz = 0.0
    for k, (w, d, t) in enumerate(sizes):
        mb.box(-w / 2, -d / 2, zz, w / 2, d / 2, zz + t, mats[k % len(mats)])
        zz += t
    return mb.obj(name, coll, Frame(x, y, rot, z), bevel=(min(t for _, _, t in sizes) * 0.12, 1))


def candle(name, coll, x, y, z, d, h, M, kelvin, strength):
    mb = MB().cyl(x, y, z, d / 2, h, M["wax"], seg=24)
    mb.cyl(x, y, z + h, d * 0.05, d * 0.18, M["black"], seg=6)
    ob = mb.obj(name, coll, smooth=40)
    flame = materials.emission(None, f"{name}_flame", kelvin, strength)
    f = MB().sphere(x, y, z + h + d * 0.28, d * 0.08, flame, seg=10, rings=6, scale=(1, 1, 2.2)).obj(f"{name}__flame", coll)
    f.visible_shadow = False
    return ob


def place_model(path, name, coll, location, height, rot=0.0, variant=None):
    """CC0 glTF prop (assets/models) scaled to `height`, its footprint centred on
    `location` (base at location z). Many Poly Haven sets hold several variants
    side by side: `variant` keeps only the top-level nodes whose name ends with it
    (for example "_b"). Skipped with a note if the asset was not fetched."""
    if not path.exists():
        print(f"  (missing model {path.name}; run assets/fetch.py)")
        return None
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(path))
    new = [o for o in bpy.data.objects if o not in before]
    tops = [o for o in new if o.parent is None or o.parent not in new]
    if variant:
        keep = [o for o in tops if o.name.split(".")[0].endswith(variant)]
        if not keep:
            raise ValueError(f"{path.name}: no top-level node ends with {variant!r}: {[o.name for o in tops]}")
        drop = set()
        for o in tops:
            if o not in keep:
                drop.add(o)
                drop.update(o.children_recursive)
        new = [o for o in new if o not in drop]
        tops = keep
        for o in drop:
            bpy.data.objects.remove(o, do_unlink=True)
    for o in new:
        for c in list(o.users_collection):
            c.objects.unlink(o)
        coll.objects.link(o)
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(b) for o in new if o.type == "MESH" for b in o.bound_box]
    if not pts:
        return None
    x0, x1 = min(p.x for p in pts), max(p.x for p in pts)
    y0, y1 = min(p.y for p in pts), max(p.y for p in pts)
    z0, z1 = min(p.z for p in pts), max(p.z for p in pts)
    root = bpy.data.objects.new(name, None)
    coll.objects.link(root)
    for o in tops:
        o.location = o.location - Vector(((x0 + x1) / 2, (y0 + y1) / 2, z0))
        o.parent = root
    s_ = height / max(1e-6, z1 - z0)
    root.scale = (s_, s_, s_)
    root.rotation_euler.z = rot
    root.location = location
    return root


# ---------------------------------------------------------------- bedroom pieces
def fluted_panel(name, coll, F: Frame, u0, u1, z0, z1, flute_w, mat, backer=None):
    """Vertical half-round fluting across u0..u1 on a thin backer; front at about v = -flute_w."""
    n = max(1, round((u1 - u0) / flute_w))
    w = (u1 - u0) / n
    mb = MB().box(u0, -w * 0.3, z0, u1, 0, z1, backer or mat)
    for k in range(n):
        mb.cyl(u0 + w * (k + 0.5), -w * 0.3, z0, w * 0.5, z1 - z0, mat, seg=10)
    return mb.obj(name, coll, F, smooth=60)


def stadium(u_c, z_c, w, h, seg=12):
    """Vertical stadium/oval outline [(u, z)...] (rounded top and bottom)."""
    r = w / 2
    pts = []
    for k in range(seg + 1):
        a = math.pi * k / seg
        pts.append((u_c + r * math.cos(a), z_c + h / 2 - r + r * math.sin(a)))
    for k in range(seg + 1):
        a = math.pi + math.pi * k / seg
        pts.append((u_c + r * math.cos(a), z_c - h / 2 + r + r * math.sin(a)))
    return pts


def oval_mirror(name, coll, F: Frame, u_c, z_c, w, h, frame_w, depth, frame_mat, mirror_mat):
    MB().prism(stadium(u_c, z_c, w, h), "u", -depth * 0.6, 0, frame_mat).obj(f"{name}__frame", coll, F, bevel=(depth * 0.2, 2))
    return MB().prism(stadium(u_c, z_c, w - frame_w * 2, h - frame_w * 2), "u", -depth, -depth * 0.6, mirror_mat).obj(
        f"{name}__glass", coll, F)


def channel_headboard(name, coll, F: Frame, u_c, outer, inner, channels, M):
    """Wide upholstered back panel with rounded top corners, and a channel-tufted
    inner panel. outer/inner = (width, bottom, top, depth)."""
    ow, oz0, oz1, od = outer
    r = min(ow, oz1 - oz0) * 0.12
    prof = [(u_c - ow / 2, oz0), (u_c + ow / 2, oz0)]
    for k in range(9):
        a = math.pi / 2 * k / 8
        prof.append((u_c + ow / 2 - r + r * math.cos(a), oz1 - r + r * math.sin(a)))
    for k in range(9):
        a = math.pi / 2 + math.pi / 2 * k / 8
        prof.append((u_c - ow / 2 + r + r * math.cos(a), oz1 - r + r * math.sin(a)))
    back = MB().prism(prof, "u", -od, 0, M["head"]).obj(f"{name}__panel", coll, F, bevel=(od * 0.35, 4), smooth=50)
    iw, iz0, iz1, idp = inner
    cw = iw / channels
    out = [back]
    for k in range(channels):
        a = u_c - iw / 2 + k * cw
        out.append(soft_box(f"{name}__channel_{k + 1}", coll, F, a + 0.002, -od - idp, iz0, a + cw - 0.002, -od, iz1,
                            M["head"], round_=min(cw, idp) * 0.45, segs=4))
    return out


def bed(name, coll, F: Frame, u_c, v_head, B, M):
    """Bed with its head at local v = v_head (toward the wall, +v), foot toward -v.
    B: width, length, base_top, plinth, mattress, duvet_t, overhang, fold, pillow sizes..."""
    W, L = B.width, B.length
    v0, v1 = v_head - L, v_head
    u0, u1 = u_c - W / 2, u_c + W / 2
    pl, bt, mh = B.plinth, B.base_top, B.mattress
    out = []
    out.append(MB().box(u0 + pl, v0 + pl, 0, u1 - pl, v1 - pl, pl, M["plinth"]).obj(f"{name}__plinth", coll, F))
    out.append(soft_box(f"{name}__base", coll, F, u0, v0, pl, u1, v1, bt, M["head"], round_=(bt - pl) * 0.25))
    ins = B.inset
    out.append(soft_box(f"{name}__mattress", coll, F, u0 + ins, v0 + ins, bt, u1 - ins, v1 - ins, bt + mh, M["sheet"],
                        round_=mh * 0.3))
    zt = bt + mh
    dt, ov = B.duvet_t, B.overhang
    vf = v1 - B.fold                                         # duvet folded back here
    duvet = MB().box(u0 + ins - dt, v0 + ins - dt, zt - ov, u1 - ins + dt, vf, zt + dt, M["duvet"])
    out.append(duvet.obj(f"{name}__duvet", coll, F, bevel=(dt * 0.9, 4), smooth=60))
    rw = B.runner
    out.append(MB().box(u0 + ins - dt * 2, v0 + ins + L * 0.12, zt - ov * 0.9, u1 - ins + dt * 2, v0 + ins + L * 0.12 + rw,
                        zt + dt * 2, M["runner"]).obj(f"{name}__runner", coll, F, bevel=(dt * 0.9, 3), smooth=60))
    # pillows: two sleeping pillows flat, two euro shams standing, cushions in front, a lumbar in the middle
    sw, sd, st = B.sleep_pillow
    for k, s in enumerate((-1, 1)):
        cu = u_c + s * (W / 4)
        out.append(soft_box(f"{name}__pillow_{k + 1}", coll, F, cu - sw / 2, v1 - ins - sd - B.pillow_gap, zt, cu + sw / 2,
                            v1 - ins - B.pillow_gap, zt + st, M["sheet"], round_=st * 0.45, segs=5))
    es, et = B.euro
    for k, s in enumerate((-1, 1)):
        cu = u_c + s * (W / 4)
        x, y, _ = F.w(cu, v1 - ins - et * 1.6)
        pillow(f"{name}__euro_{k + 1}", coll, x, y, zt + es / 2 - et * 0.1, es, et, M["euro"], rot_z=F.rot, tilt=-0.12)
    cs, ct = B.cushion
    for k, s in enumerate((-1.6, -0.55, 0.55, 1.6)):
        x, y, _ = F.w(u_c + s * cs * 0.62, v1 - ins - et * 3.2)
        pillow(f"{name}__cushion_{k + 1}", coll, x, y, zt + cs / 2 - ct * 0.1, cs * (0.95 if abs(s) > 1 else 0.85), ct,
               M["cushion_a" if abs(s) > 1 else "cushion_b"], rot_z=F.rot + 0.05 * s, tilt=-0.2)
    lw, lh, lt = B.lumbar
    x, y, _ = F.w(u_c, v1 - ins - et * 4.6)
    ob = MB().box(-lw / 2, -lt / 2, -lh / 2, lw / 2, lt / 2, lh / 2, M["accent"]).obj(f"{name}__lumbar", coll, WORLD,
                                                                                       bevel=(lt * 0.48, 4), smooth=80)
    ob.location = (x, y, zt + lh / 2)
    ob.rotation_euler = (-0.25, 0, F.rot)
    for k, s in enumerate((-1, 1)):
        seat_marker(f"{name}__seat_{k + 1}", coll, F, u_c + s * W / 4, v0 + L * 0.35, zt, kind="bed")
    return out


def nightstand(name, coll, F: Frame, u_c, N, M, drawer_travel):
    """Lacquer nightstand on a recessed plinth, one drawer with a gold knob; back on v = 0."""
    w, d, h = N.size
    pl = N.plinth
    u0, u1 = u_c - w / 2, u_c + w / 2
    MB().box(u0 + pl, -d + pl, 0, u1 - pl, -pl, pl, M["plinth"]).obj(f"{name}__plinth", coll, F)
    body = MB().box(u0, -d, pl, u1, 0, h, M["lacquer"])
    body.box(u0 + N.gap, -d - 0.002, pl + (h - pl) * 0.42, u1 - N.gap, -d + N.gap, pl + (h - pl) * 0.44, M["groove"])
    body.obj(f"{name}__body", coll, F, bevel=(N.gap * 1.5, 2))
    dz0, dz1 = pl + N.gap, pl + (h - pl) * 0.42
    knob = N.knob
    return drawer(f"{name}__drawer_1", coll, F, u0 + N.gap, u1 - N.gap, dz0, dz1, -d - N.gap * 0.5, d * 0.75, N.gap * 2,
                  M["lacquer"], M["interior"], drawer_travel, pull=(M["gold"], knob, knob, knob))


def bench(name, coll, F: Frame, u_c, v_c, size, leg, M, seats=2):
    w, d, h = size
    soft_box(f"{name}__cushion", coll, F, u_c - w / 2, v_c - d / 2, leg, u_c + w / 2, v_c + d / 2, h, M["fabric"],
             round_=min(d, h - leg) * 0.45, segs=6)
    mb = MB()
    for su in (-1, 1):
        for sv in (-1, 1):
            mb.cyl(u_c + su * (w / 2 - d * 0.18), v_c + sv * d * 0.3, 0, leg * 0.18, leg + 0.01, M["legs"], seg=12, r2=leg * 0.12)
    mb.obj(f"{name}__legs", coll, F, smooth=40)
    for k in range(seats):
        seat_marker(f"{name}__seat_{k + 1}", coll, F, u_c - w / 2 + w * (k + 0.5) / seats, v_c, h, kind="bench")


def armchair(name, coll, F: Frame, A, M):
    """Lounge chair: boucle body in a curved wooden frame. Origin = centre of the seat on the
    floor, front toward -v. A: width, depth, seat, back, arm, frame (bar thickness), leg."""
    w, d, sh, bh, ah, ft = A.width, A.depth, A.seat, A.back, A.arm, A.frame
    out = []
    out.append(soft_box(f"{name}__seat", coll, F, -w / 2 + ft, -d / 2, A.leg, w / 2 - ft, d / 2 - ft * 2, sh, M["fabric"],
                        round_=(sh - A.leg) * 0.4, segs=5))
    back = MB()
    seg = 14
    pts_o, pts_i = [], []
    R = w / 2 - ft * 0.5
    for k in range(seg + 1):                     # back shell: arc behind the seat
        a = math.pi * k / seg
        pts_o.append((R * math.cos(a), d / 2 - ft - R * 0.35 + R * 0.35 * math.sin(a) + ft))
        pts_i.append(((R - ft * 2.2) * math.cos(a), d / 2 - ft - R * 0.35 + (R * 0.35 - ft * 2.2) * math.sin(a) + ft))
    prof = pts_o + list(reversed(pts_i))
    back.slab(prof, sh - ft, bh, M["fabric"])
    out.append(back.obj(f"{name}__back", coll, F, bevel=(ft * 0.9, 4), smooth=60))
    fr = MB()
    for s in (-1, 1):                            # arms: wooden bars bending down into the legs
        fr.box(s * w / 2 - ft, -d / 2 + ft, ah - ft, s * w / 2, d / 2 - ft, ah, M["wood"])
        fr.box(s * w / 2 - ft, -d / 2 + ft, 0, s * w / 2, -d / 2 + ft * 2, ah, M["wood"])
        fr.box(s * w / 2 - ft, d / 2 - ft * 2, 0, s * w / 2, d / 2 - ft, ah, M["wood"])
    fr.box(-w / 2, -d / 2 + ft, A.leg - ft, w / 2, -d / 2 + ft * 2, A.leg, M["wood"])
    out.append(fr.obj(f"{name}__frame", coll, F, bevel=(ft * 0.4, 3), smooth=40))
    seat_marker(f"{name}__seat_1", coll, F, 0, -d * 0.1, sh, kind="armchair")
    return out


def dresser(name, coll, F: Frame, u_c, Dz, M, travel):
    """Low chest of drawers: rows x cols drawers with gold pulls on a recessed plinth; back on v = 0."""
    w, d, h = Dz.size
    pl, gap = Dz.plinth, Dz.gap
    u0, u1 = u_c - w / 2, u_c + w / 2
    MB().box(u0 + pl, -d + pl, 0, u1 - pl, -pl, pl, M["gold"]).obj(f"{name}__plinth", coll, F)
    MB().box(u0, -d + gap * 2, pl, u1, 0, h - Dz.top, M["interior"]).obj(f"{name}__carcass", coll, F)
    MB().box(u0, -d, h - Dz.top, u1, 0, h, M["lacquer"]).box(u0, -d + gap * 2, pl, u0 + gap * 2, 0, h, M["lacquer"]).box(
        u1 - gap * 2, -d + gap * 2, pl, u1, 0, h, M["lacquer"]).obj(f"{name}__case", coll, F, bevel=(gap, 2))
    rows, cols = Dz.rows, Dz.cols
    zh = (h - Dz.top - pl) / rows
    uw = (u1 - u0 - gap * 4) / cols
    pw, ph, pd = Dz.pull
    k = 0
    for r in range(rows):
        for c in range(cols):
            k += 1
            a = u0 + gap * 2 + c * uw + gap / 2
            b = a + uw - gap
            z0 = pl + r * zh + gap / 2
            drawer(f"{name}__drawer_{k}", coll, F, a, b, z0, z0 + zh - gap, -d + gap * 2, d * 0.8, gap * 2, M["lacquer"],
                   M["interior"], travel, pull=(M["gold"], pw, ph, pd))


def split_ac(name, coll, F: Frame, u_c, z_c, size, M):
    w, h, d = size
    mb = MB().box(u_c - w / 2, -d, z_c - h / 2, u_c + w / 2, 0, z_c + h / 2, M["white"])
    mb.box(u_c - w / 2 + d * 0.15, -d - 0.002, z_c - h / 2 + h * 0.08, u_c + w / 2 - d * 0.15, -d * 0.6, z_c - h / 2 + h * 0.3,
           M["groove"])
    for k in range(5):
        z = z_c - h / 2 + h * (0.11 + 0.04 * k)
        mb.box(u_c - w / 2 + d * 0.2, -d - 0.004, z, u_c + w / 2 - d * 0.2, -d - 0.001, z + h * 0.012, M["white"])
    return mb.obj(name, coll, F, bevel=(d * 0.12, 3), smooth=40)


def pendant_stack(name, coll, lights, x, y, z_ceiling, z_bottom, P, M, kelvin, power):
    """Two stacked milky globes on a thin rod (bedside pendant)."""
    g1, g2, gap = P.globe_low, P.globe_high, P.gap
    zc1 = z_bottom + g1 / 2
    zc2 = zc1 + g1 / 2 + gap + g2 / 2
    mb = MB().cyl(x, y, z_ceiling - P.canopy_h, P.canopy_d / 2, P.canopy_h, M["gold"], seg=24)
    mb.cyl(x, y, zc2 + g2 / 2, P.rod_d / 2, z_ceiling - P.canopy_h - (zc2 + g2 / 2), M["gold"], seg=8)
    mb.cyl(x, y, zc1 + g1 / 2, P.rod_d, gap, M["gold"], seg=8)
    mb.obj(f"{name}__rod", coll, smooth=40)
    glass = MB().sphere(x, y, zc1, g1 / 2, M["milk"], seg=32, rings=16, scale=(1, 1, 0.85))
    glass.sphere(x, y, zc2, g2 / 2, M["milk"], seg=32, rings=16, scale=(1, 1, 0.85))
    glass.obj(f"{name}__globes", coll, smooth=80)
    for k, (zc, g) in enumerate(((zc1, g1), (zc2, g2))):
        ld = bpy.data.lights.new(f"{name}__light_{k}", "POINT")
        ld.energy = power
        ld.shadow_soft_size = g * 0.3
        ld.use_temperature = True
        ld.temperature = kelvin
        ob = bpy.data.objects.new(f"{name}__light_{k}", ld)
        ob.location = (x, y, zc)
        lights.objects.link(ob)


def slot_light(name, coll, x0, y0, x1, y1, z_ceiling, width, M, led_mat, segments):
    """Black linear ceiling slot with LED segments (x0,y0)-(x1,y1), axis-aligned."""
    along_x = abs(x1 - x0) >= abs(y1 - y0)
    L = abs(x1 - x0) if along_x else abs(y1 - y0)
    mb = MB()
    if along_x:
        mb.box(min(x0, x1), y0 - width / 2, z_ceiling - width * 0.3, max(x0, x1), y0 + width / 2, z_ceiling, M["black"])
    else:
        mb.box(x0 - width / 2, min(y0, y1), z_ceiling - width * 0.3, x0 + width / 2, max(y0, y1), z_ceiling, M["black"])
    mb.obj(f"{name}__slot", coll)
    led = MB()
    for k in range(segments):
        t0, t1 = (k + 0.2) / segments, (k + 0.7) / segments
        if along_x:
            a, b = min(x0, x1) + L * t0, min(x0, x1) + L * t1
            led.box(a, y0 - width * 0.25, z_ceiling - width * 0.32, b, y0 + width * 0.25, z_ceiling - width * 0.3, led_mat)
        else:
            a, b = min(y0, y1) + L * t0, min(y0, y1) + L * t1
            led.box(x0 - width * 0.25, a, z_ceiling - width * 0.32, x0 + width * 0.25, b, z_ceiling - width * 0.3, led_mat)
    led.obj(f"{name}__led", coll)


def ledge(name, coll, F: Frame, u0, u1, z_top, depth, t, mat, led_mat=None, led_w=None):
    """Floating wall shelf / console ledge with an LED strip under its front edge."""
    MB().box(u0, -depth, z_top - t, u1, 0, z_top, mat).obj(name, coll, F, bevel=(t * 0.1, 1))
    if led_mat is not None:
        MB().box(u0 + t, -depth + t * 0.5, z_top - t - led_w * 0.3, u1 - t, -depth + t * 0.5 + led_w, z_top - t, led_mat).obj(
            f"{name}__led", coll, F)


def fan_light(name, coll, x, y, z_bottom, d, M, kelvin, strength):
    """LED light kit under a fan motor: an emissive disc."""
    em = materials.emission(None, f"{name}_disc", kelvin, strength)
    MB().cyl(x, y, z_bottom - d * 0.08, d / 2, d * 0.08, em, seg=32).obj(name, coll)


# ---------------------------------------------------------------- closet pieces
def garments(name, coll, F: Frame, u0, u1, v_c, z_rod, G, mats, seed=1):
    """Hanging clothes on a rod along u: thin soft slabs of mixed lengths and colours."""
    import random
    rnd = random.Random(seed)
    mb = MB()
    u = u0 + G.spacing
    k = 0
    while u < u1 - G.thickness:
        L = rnd.uniform(G.short, G.long)
        w = G.width * rnd.uniform(0.85, 1.0)
        t = G.thickness * rnd.uniform(0.7, 1.2)
        m = mats[rnd.randrange(len(mats))]
        mb.box(u - t / 2, v_c - w / 2, z_rod - G.hook - L, u + t / 2, v_c + w / 2, z_rod - G.hook, m)
        mb.box(u - t * 0.15, v_c - w * 0.42, z_rod - G.hook, u + t * 0.15, v_c + w * 0.42, z_rod - G.hook * 0.6, mats[0])
        u += G.spacing * rnd.uniform(0.8, 1.3)
        k += 1
    return mb.obj(name, coll, F, bevel=(G.thickness * 0.35, 2), smooth=50)


def wardrobe(name, coll, F: Frame, u0, u1, W, M, led_mat, travel, seed=1):
    """Wall wardrobe (back on v = 0, front at -W.depth): walnut carcass to the ceiling, bronze-glass
    hinged doors below a solid loft, inside a rod with clothes over a drawer stack, LED in the
    front edges. Doors and drawers are separate moving parts."""
    d, top, door_top, pl = W.depth, W.top, W.door_top, W.plinth
    t, fr, gap = W.panel, W.frame, W.gap
    n = max(1, round((u1 - u0) / W.door_width))
    dw = (u1 - u0) / n
    car = MB().box(u0, -t, 0, u1, 0, top, M["interior"])                   # back panel (dark interior)
    car.box(u0, -d, 0, u1, -d + t, pl, M["walnut"])                       # plinth front
    for k in range(n + 1):                                                 # side panels / dividers
        a = u0 + k * dw - (t / 2 if 0 < k < n else (0 if k == 0 else t))
        car.box(a, -d, pl, a + t, -t, top, M["walnut"])
    car.box(u0, -d, door_top, u1, -t, door_top + t, M["walnut"])           # shelf under the loft
    car.obj(f"{name}__carcass", coll, F)
    lw = W.led
    out = []
    for k in range(n):
        a, b = u0 + k * dw + t / 2, u0 + (k + 1) * dw - t / 2
        ia = a + (t / 2 if k == 0 else 0)                                  # inner faces: the end panels are a full t
        ib = b - (t / 2 if k == n - 1 else 0)
        MB().box(a + t, -d + t * 2, pl, a + t + lw, -d + t * 2 + lw, door_top - t, led_mat).box(
            b - t - lw, -d + t * 2, pl, b - t, -d + t * 2 + lw, door_top - t, led_mat).obj(f"{name}__unit_{k + 1}__led", coll, F)
        zr = W.rod
        MB().cyl(a + t, -d * 0.5, zr, W.rod_d / 2, b - a - t * 2, M["gold"], seg=12, axis="u").obj(
            f"{name}__unit_{k + 1}__rod", coll, F)
        garments(f"{name}__unit_{k + 1}__clothes", coll, F, a + t, b - t, -d * 0.5, zr, W.garment,
                 [M["c1"], M["c2"], M["c3"], M["c4"]], seed=seed * 10 + k)
        # drawer stack at the bottom
        nd = W.drawers
        zh = (W.drawer_top - pl) / nd
        for j in range(nd):
            z0 = pl + j * zh + gap
            drawer(f"{name}__unit_{k + 1}__drawer_{j + 1}", coll, F, ia + gap, ib - gap, z0, z0 + zh - gap, -d + t * 3,
                   d - t * 4, t, M["walnut"], M["interior"], travel, pull=(M["gold"], (b - a) * 0.3, gap * 4, gap * 3))
        # doors: bronze glass in a dark frame; two per unit if wide
        nleaf = 2 if dw > W.door_width * 0.75 and W.pairs else 1
        lw_ = (b - a) / nleaf
        for j in range(nleaf):
            la, lb = a + j * lw_ + gap / 2, a + (j + 1) * lw_ - gap / 2
            hinge_left = j == 0

            def glazing(mb, la=la, lb=lb):
                mb.box(la + fr, -d - t * 0.5 - t * 0.15, pl + fr, lb - fr, -d - t * 0.5 + t * 0.15, door_top - fr, M["glass"])
            leaf = MB()
            for (ua, ub_, za, zb) in ((la, la + fr, pl, door_top), (lb - fr, lb, pl, door_top), (la, lb, pl, pl + fr),
                                      (la, lb, door_top - fr, door_top)):
                leaf.box(ua, -d - t, za, ub_, -d, zb, M["frame"])
            glazing(leaf)
            hu = la if hinge_left else lb
            ob = leaf.obj(f"{name}__unit_{k + 1}__door_{j + 1}", coll, F, (hu, -d - t, pl))   # pivot on the front face
            ob["hinge_axis"] = (0.0, 0.0, 1.0)
            ob["swing_sign"] = 1 if hinge_left else -1
            ob["max_swing_deg"] = W.swing_deg
            out.append(ob)
        # loft doors (solid walnut)
        hinged_leaf(f"{name}__unit_{k + 1}__loft", coll, F, a + gap / 2, b - gap / 2, door_top + t + gap, top - gap, -d - t, t,
                    M["walnut"], True, W.swing_deg)
    return out


def open_shelves(name, coll, F: Frame, u0, u1, d, z0, z1, n, t, M, led_mat, led_w):
    """Open walnut shelf unit with an LED under each shelf; returns the shelf top heights."""
    mb = MB().box(u0, -d, z0, u0 + t, 0, z1, M["walnut"]).box(u1 - t, -d, z0, u1, 0, z1, M["walnut"])
    mb.box(u0, -t, z0, u1, 0, z1, M["walnut"])
    tops = []
    for k in range(n + 1):
        z = z0 + (z1 - z0 - t) * k / n
        mb.box(u0 + t, -d, z, u1 - t, -t, z + t, M["walnut"])
        tops.append(z + t)
    mb.obj(f"{name}__case", coll, F, bevel=(t * 0.08, 1))
    led = MB()
    for z in tops[1:]:
        led.box(u0 + t, -d + t, z - t - led_w * 0.3, u1 - t, -d + t + led_w, z - t, led_mat)
    led.obj(f"{name}__led", coll, F)
    return tops[:-1]


def handbag(name, coll, x, y, z, size, mat, handle_mat, rot=0.0):
    w, d, h = size
    mb = MB().box(-w / 2, -d / 2, 0, w / 2, d / 2, h, mat)
    mb.torus(0, 0, h, w * 0.28, d * 0.08, handle_mat, seg=24, sides=6, axis="v")
    ob = mb.obj(name, coll, Frame(x, y, rot, z), bevel=(d * 0.2, 3), smooth=50)
    return ob
