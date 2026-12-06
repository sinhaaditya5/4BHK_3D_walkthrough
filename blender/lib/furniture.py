"""Parametric furniture builders: cabinets, drawer stacks, glass cabinets,
tables, chairs, pendants. Sizes come from the caller (a [furniture.<room>]
table in dimensions.toml); proportions inside a piece are derived from them.

Moving parts are separate objects:
  drawers  -> origin at the centre of the drawer front's outer face,
              custom props slide_axis (world), travel (m)
  doors    -> origin on the hinge axis, props hinge_axis, swing_sign, max_swing_deg
"""
from __future__ import annotations

import math

import bmesh
import bpy

import geo
import materials


class Run:
    """A run of units against a wall that runs along X with the room on +Y."""

    def __init__(self, y_wall: float):
        self.y = y_wall


def drawer(name, x0, x1, z0, z1, y_front, depth, K, coll, front_mat, body_mat):
    """One drawer: front panel + body, origin at the middle of the front face."""
    ft = K.front_thickness
    org = ((x0 + x1) / 2, y_front, (z0 + z1) / 2)
    inset = ft
    parts = [(x0, y_front - ft, z0, x1, y_front, z1, 0)]
    # body (sides, back, bottom) behind the front
    bx0, bx1 = x0 + inset, x1 - inset
    by0 = y_front - ft - depth
    bz1 = z1 - (z1 - z0) * 0.25
    parts += [(bx0, by0, z0 + inset, bx0 + ft, y_front - ft, bz1, 1),
              (bx1 - ft, by0, z0 + inset, bx1, y_front - ft, bz1, 1),
              (bx0, by0, z0 + inset, bx1, by0 + ft, bz1, 1),
              (bx0, by0, z0 + inset, bx1, y_front - ft, z0 + inset + ft, 1)]
    bm = bmesh.new()
    for r in parts:
        x0_, y0_, z0_, x1_, y1_, z1_, mi = r
        geo.add_box(bm, x0_ - org[0], y0_ - org[1], z0_ - org[2], x1_ - org[0], y1_ - org[1], z1_ - org[2], mi)
    obj = geo.from_bmesh(name, bm, coll, front_mat, org)
    obj.data.materials.append(body_mat)
    obj["slide_axis"] = (0.0, 1.0, 0.0)
    obj["travel"] = K.drawer_travel
    return obj


def door_leaf(name, x0, x1, z0, z1, y_front, thickness, hinge_left: bool, coll, mat, max_deg):
    """Cabinet door: origin on the hinge (vertical axis at the hinge edge, front face)."""
    hx = x0 if hinge_left else x1
    obj = geo.box(name, x0, y_front - thickness, z0, x1, y_front, z1, coll, mat, origin=(hx, y_front, z0))
    obj["hinge_axis"] = (0.0, 0.0, 1.0)
    obj["swing_sign"] = -1 if hinge_left else 1          # front opens toward +Y
    obj["max_swing_deg"] = max_deg
    return obj


def groove_strip(name, x0, x1, z0, z1, y_front, depth, coll, mat):
    """Dark recessed groove (handle-less pull) between fronts."""
    return geo.box(name, x0, y_front - depth, z0, x1, y_front - depth * 0.5, z1, coll, mat)


def glass_cabinet(name, x0, x1, y0, y1, z0, z1, K, coll, M, led_mat, doors=None, contents=None):
    """Dark-framed glass cabinet with glass shelves, warm internal LED and two/one glass doors."""
    f = K.glass_frame
    ft = K.front_thickness
    w = x1 - x0
    # carcass: back, sides, top, bottom (interior finish), bronze outer frame
    geo.boxes(f"{name}__carcass", [
        (x0, y0, z0, x1, y0 + ft, z1),
        (x0, y0, z0, x0 + ft, y1 - ft, z1), (x1 - ft, y0, z0, x1, y1 - ft, z1),
        (x0, y0, z1 - ft, x1, y1 - ft, z1), (x0, y0, z0, x1, y1 - ft, z0 + ft)], coll, M["interior"])
    n_doors = doors or (2 if w > K.chair_width else 1)
    dw = w / n_doors
    leaves = []
    for k in range(n_doors):
        a, b = x0 + k * dw, x0 + (k + 1) * dw
        hinge_left = (k == 0)
        hx = a if hinge_left else b
        org = (hx, y1, z0)
        bm = bmesh.new()
        frame = [(a, y1 - ft, z0, a + f, y1, z1), (b - f, y1 - ft, z0, b, y1, z1),
                 (a + f, y1 - ft, z0, b - f, y1, z0 + f), (a + f, y1 - ft, z1 - f, b - f, y1, z1)]
        for r in frame:
            geo.add_box(bm, r[0] - org[0], r[1] - org[1], r[2] - org[2], r[3] - org[0], r[4] - org[1], r[5] - org[2], 0)
        gt = ft / 3
        geo.add_box(bm, a + f - org[0], y1 - ft / 2 - gt / 2 - org[1], z0 + f - org[2],
                    b - f - org[0], y1 - ft / 2 + gt / 2 - org[1], z1 - f - org[2], 1)
        leaf = geo.from_bmesh(f"{name}__door_{k + 1}", bm, coll, M["bronze"], org)
        leaf.data.materials.append(M["smoked"])
        leaf["hinge_axis"] = (0.0, 0.0, 1.0)
        leaf["swing_sign"] = -1 if hinge_left else 1
        leaf["max_swing_deg"] = K.door_swing_deg
        leaves.append(leaf)
    # glass shelves and LED strips (vertical, inside the front of each side)
    n = K.glass_shelves
    shelves = []
    zs = [z0 + (z1 - z0) * (k + 1) / (n + 1) for k in range(n)]
    for z in zs:
        shelves.append((x0 + ft, y0 + ft, z, x1 - ft, y1 - ft * 2, z + K.shelf_thickness))
    geo.boxes(f"{name}__shelves", shelves, coll, M["clear"])
    lw = K.led_strip_width
    geo.boxes(f"{name}__led", [
        (x0 + ft, y1 - ft * 2 - lw, z0 + ft, x0 + ft + lw / 2, y1 - ft * 2, z1 - ft),
        (x1 - ft - lw / 2, y1 - ft * 2 - lw, z0 + ft, x1 - ft, y1 - ft * 2, z1 - ft)] +
        [(x0 + ft, y0 + ft, z - lw / 2, x1 - ft, y0 + ft + lw / 2, z) for z in zs],
        coll, led_mat)
    if contents:
        contents(name, x0 + ft, x1 - ft, y0 + ft, y1 - ft * 2, [z0 + ft] + [z + K.shelf_thickness for z in zs], z1 - ft)
    return leaves


def dishes(name, x0, x1, y0, y1, levels, top, coll, M):
    """Stacks of plates, bowls and glasses on each shelf (simple, light)."""
    rng = (x1 - x0)
    k = 0
    for i, z in enumerate(levels):
        h_avail = (levels[i + 1] if i + 1 < len(levels) else top) - z
        y = (y0 + y1) / 2
        r = min((y1 - y0) * 0.38, h_avail * 0.45)
        if i % 2 == 0:            # plate stack + bowl
            cx = x0 + rng * 0.3
            geo.cylinder(f"{name}__plates_{k}", r, h_avail * 0.18, 24, coll, M["ceramic"], (cx, y, z)); k += 1
            geo.cylinder(f"{name}__bowl_{k}", r * 0.6, h_avail * 0.25, 24, coll, M["ceramic"], (x0 + rng * 0.72, y, z),
                         radius2=r * 0.8); k += 1
        else:                     # glasses
            for j in range(3):
                geo.cylinder(f"{name}__glass_{k}", r * 0.28, h_avail * 0.45, 16, coll, M["clear"],
                             (x0 + rng * (0.25 + 0.25 * j), y, z), radius2=r * 0.33); k += 1


def table(name, cx, cy, K, coll, M):
    sx, sy = K.table_size
    h, t = K.table_height, K.table_top_thickness
    top = geo.rounded_rect_slab(f"{name}__top", cx, cy, sx, sy, h - t, h, K.table_corner_radius, 6, coll, M["table"])
    geo.bevel(top, t * 0.2, 3)
    px, py = K.pedestal_size
    qx, qy, qt = K.pedestal_plate
    geo.rounded_rect_slab(f"{name}__plate", cx, cy, qx, qy, 0, qt, qx / 2, 8, coll, M["wood"])
    ped = geo.rounded_rect_slab(f"{name}__pedestal", cx, cy, px, py, qt, h - t, px / 2, 8, coll, M["wood"])
    geo.smooth(ped)
    return top


def chair(name, x, y, facing_deg, K, coll, M):
    """Tub dining chair: upholstered seat and wrap-around back on dark tapered legs.
    Built facing +Y at the origin, then turned to `facing_deg` and moved to (x, y)."""
    w, d = K.chair_width, K.chair_depth
    sh, st, bh, lg = K.chair_seat_height, K.chair_seat_thickness, K.chair_back_height, K.chair_leg
    parts = []
    seat = geo.rounded_rect_slab(f"{name}__seat", 0, 0, w, d, sh - st, sh, w * 0.3, 6, coll, M["fabric"])
    geo.bevel(seat, st * 0.35, 3)
    parts.append(seat)
    # back: annular arc behind the seat
    r_out = w / 2
    tb = st * 0.8
    bm = bmesh.new()
    seg = 24
    a0, a1 = math.radians(-25), math.radians(205)
    cy0 = -d * 0.05
    ring_o = [(r_out * math.cos(a0 + (a1 - a0) * k / seg), cy0 - r_out * math.sin(a0 + (a1 - a0) * k / seg)) for k in range(seg + 1)]
    ring_i = [((r_out - tb) * math.cos(a0 + (a1 - a0) * k / seg), cy0 - (r_out - tb) * math.sin(a0 + (a1 - a0) * k / seg)) for k in range(seg + 1)]
    prof = ring_o + list(reversed(ring_i))
    zb, zt = sh - st * 0.5, bh
    bot = [bm.verts.new((px, py, zb)) for px, py in prof]
    topv = [bm.verts.new((px, py, zt)) for px, py in prof]
    n = len(prof)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new([bot[i], bot[j], topv[j], topv[i]])
    for i in range(seg):
        # caps as quads between outer and inner rings
        oi, oj = i, i + 1
        ii, ij = n - 1 - i, n - 2 - i
        bm.faces.new([topv[oi], topv[oj], topv[ij], topv[ii]])
        bm.faces.new([bot[ii], bot[ij], bot[oj], bot[oi]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    back = geo.from_bmesh(f"{name}__back", bm, coll, M["fabric"])
    # lower the front of the arms: slope the top towards the front
    for v in back.data.vertices:
        if v.co.z > (zb + zt) / 2:
            frac = max(0.0, min(1.0, (v.co.y - cy0 + r_out * 0.2) / (r_out * 1.2)))
            v.co.z = zt - (zt - sh - st) * frac
    geo.bevel(back, tb * 0.35, 3)
    geo.smooth(back, 50)
    parts.append(back)
    # legs, slightly tapered
    lx, ly = w / 2 - lg * 2.5, d / 2 - lg * 2.5
    for k, (sx_, sy_) in enumerate(((1, 1), (-1, 1), (1, -1), (-1, -1))):
        leg = geo.cylinder(f"{name}__leg_{k}", lg / 2, sh - st, 12, coll, M["wood"], (sx_ * lx, sy_ * ly, 0),
                           radius2=lg * 0.32)
        parts.append(leg)
    for p in parts:
        p.parent = None
    root = bpy.data.objects.new(name, None)
    root.empty_display_size = w / 2
    coll.objects.link(root)
    for p in parts:
        p.parent = root
    root.location = (x, y, 0)
    root.rotation_euler.z = math.radians(facing_deg)
    root["pull_axis"] = "local +Y back"
    return root


def pendant_set(name, cx, cy, z_ceiling, z_table, K, coll, lights, M, kelvin, power, filament_strength, along="y"):
    """Linear canopy with `pendant_count` amber glass globes over the table."""
    bw, bl, bh = K.pendant_bar
    n, sp, g = K.pendant_count, K.pendant_spacing, K.pendant_globe
    if along == "y":
        geo.box(f"{name}__canopy", cx - bw / 2, cy - bl / 2, z_ceiling - bh, cx + bw / 2, cy + bl / 2, z_ceiling, coll, M["black"])
    else:
        geo.box(f"{name}__canopy", cx - bl / 2, cy - bw / 2, z_ceiling - bh, cx + bl / 2, cy + bw / 2, z_ceiling, coll, M["black"])
    zc = z_table + K.pendant_drop_above_table + g / 2
    fil = materials.emission(None, "filament", kelvin, filament_strength)
    out = []
    for k in range(n):
        off = (k - (n - 1) / 2) * sp
        px, py = (cx, cy + off) if along == "y" else (cx + off, cy)
        geo.cylinder(f"{name}__cord_{k}", K.pendant_cord / 2, z_ceiling - bh - (zc + g / 2), 8, coll, M["black"],
                     (px, py, zc + g / 2))
        geo.cylinder(f"{name}__cap_{k}", g * 0.12, g * 0.12, 16, coll, M["bronze"], (px, py, zc + g / 2 - g * 0.06))
        glob = geo.uv_sphere(f"{name}__globe_{k}", g / 2, 32, 16, coll, M["amber"], (px, py, zc))
        geo.smooth(glob, 80)
        geo.cylinder(f"{name}__filament_{k}", g * 0.012, g * 0.22, 8, coll, fil, (px, py, zc - g * 0.11))
        ld = bpy.data.lights.new(f"{name}__light_{k}", "POINT")
        ld.energy = power
        ld.shadow_soft_size = g * 0.08
        ld.use_temperature = True
        ld.temperature = kelvin
        ob = bpy.data.objects.new(f"{name}__light_{k}", ld)
        ob.visible_camera = False                 # the filament is what the eye sees
        ob.location = (px, py, zc)
        lights.objects.link(ob)
        out.append(ob)
    return out


def downlight(name, x, y, z_under, D, coll, lights):
    li = D.lighting
    r = li.downlight_diameter / 2
    trim = li.downlight_trim
    lens = materials.emission(D, "downlight_lens", li.kelvin, li.downlight_power * 4)
    geo.cylinder(f"{name}__lens", r, trim, 24, coll, lens, (x, y, z_under - trim / 4))
    ld = bpy.data.lights.new(f"{name}__light", "SPOT")
    ld.energy = li.downlight_power
    ld.spot_size = math.radians(li.downlight_spot_deg)
    ld.spot_blend = li.downlight_blend
    ld.shadow_soft_size = li.downlight_radius
    ld.use_temperature = True
    ld.temperature = li.kelvin
    ob = bpy.data.objects.new(f"{name}__light", ld)
    ob.visible_camera = False                     # the emissive lens is what the eye sees
    ob.location = (x, y, z_under - trim / 2)
    lights.objects.link(ob)
    return ob


def import_gltf(path, name, coll, location, rotation_z=0.0, scale=1.0, target_height=None):
    """Import a CC0 glTF prop, join it under one empty, place it on (x, y, z)."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(path))
    new = [o for o in bpy.data.objects if o not in before]
    root = bpy.data.objects.new(name, None)
    coll.objects.link(root)
    meshes = [o for o in new if o.type == "MESH"]
    for o in new:
        for c in o.users_collection:
            c.objects.unlink(o)
        coll.objects.link(o)
        if o.parent is None:
            o.parent = root
    if target_height and meshes:
        bpy.context.view_layer.update()
        zs = [(o.matrix_world @ v.co).z for o in meshes for v in o.data.vertices]
        h = max(zs) - min(zs)
        if h > 0:
            scale = target_height / h
    root.scale = (scale, scale, scale)
    root.rotation_euler.z = rotation_z
    root.location = location
    return root
