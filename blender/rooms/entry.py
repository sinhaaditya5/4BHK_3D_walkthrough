"""Main entry & stair hall (Phase 2, room 11): the dog-leg stair as drawn, the
main door D7 (shell), granite (shell), a shoe cabinet and a door mat.

Stair (docs/ASSUMPTIONS.md §C, as in the web walkthrough): the right-hand
flight (between the divider and the stair hall's north wall) climbs west from
the hall to the mid landing at the west wall; the left-hand flight returns east
to the storey above, 7 treads each, 16 equal risers of (ceiling + slab) / 16.
The flat is on an upper floor and the storey above is not modelled (approved):
the ceiling over the stair is opened into a plain stairwell up to the landing
above the hall, where the stair ends at a closed door over D7.
Sizes: [furniture.entry]. Called by build.py: build(D, coll, lights)
"""
from __future__ import annotations

import math
import pathlib

import bpy

import furniture as fu
import geo
import materials
import pieces as pc
from pieces import MB, Frame

ASSETS = pathlib.Path(__file__).resolve().parents[2] / "assets" / "models"


def build(D, coll, lights):
    K = D.furniture("entry")
    room = D.room["entry"]
    lv = D.levels
    M = {k: materials.get(D, f) for k, f in {
        "granite": "granite", "nosing": "black_granite", "wall": room.wall, "ceiling": "paint_ceiling", "steel": "steel",
        "glass": "glass_clear", "door": "door_main", "greige": "cabinet_greige", "brass": "brass", "mat": "rug_greige",
        "black": "black_matte", "skirting": "skirting",
    }.items()}
    x0, x1 = room.polygon[0][0], room.polygon[1][0]           # 43'-6½", 51'-8"
    y_hall, y_top = room.polygon[0][1], room.polygon[2][1]     # 17'-7", 30'-5½"
    d0, d1 = K.divider
    yb, yl = K.flight_start_y, K.landing_y
    n = K.treads
    R = (room.ceiling + lv.slab) / K.risers                     # riser
    T = (yl - yb) / n                                           # tread
    nd, nh = K.nosing

    # ---- right flight: climbs from the hall (y = yb) toward the landing, between the divider and the north wall
    mb = MB()
    for k in range(1, n + 1):
        ya, yc = yb + (k - 1) * T, yb + k * T
        mb.box(d1, ya, 0, x1, yc, k * R, M["granite"])
    mb.box(x0, yl, 0, x1, y_top, (n + 1) * R, M["granite"])        # mid landing
    # ---- left flight: returns from the landing toward the hall, solid underneath
    for k in range(1, n + 1):
        yc, ya = yl - (k - 1) * T, yl - k * T
        mb.box(x0, ya, 0, d0, yc, (n + 1 + k) * R, M["granite"])
    mb.obj("entry__stair", coll)
    nos = MB()
    for k in range(1, n + 1):
        ya = yb + (k - 1) * T
        nos.box(d1, ya, k * R - nh, x1, ya + nd, k * R + 0.0005, M["nosing"])
        yc = yl - (k - 1) * T
        nos.box(x0, yc - nd, (n + 1 + k) * R - nh, d0, yc, (n + 1 + k) * R + 0.0005, M["nosing"])
    nos.obj("entry__stair_nosing", coll)
    # divider wall between the flights, stepped to follow the upper flight + rail height
    rh, rd = K.rail
    dv = MB()
    for k in range(n + 1):
        ya = yb if k == 0 else yl - k * T
        yc = yl if k == 0 else yl - (k - 1) * T
        top = (n + 1 + max(k, 1)) * R + rh
        if k == 0:
            dv.box(d0, yb, 0, d1, yl, (n + 1) * R + rh, M["wall"])
        else:                                                   # steps sit on the base block: no coplanar overlap
            dv.box(d0, ya, (n + 1) * R + rh, d1, yc, top, M["wall"])
    dv.obj("entry__divider", coll)
    # handrails: on the north wall along the first flight, on the divider along the second
    _rail("entry__rail_1", coll, x1 - rd * 2, yb + T * 0.3, rh + R, yl, rh + (n + 1) * R, rd, M["steel"])
    _rail("entry__rail_2", coll, d0 - rd * 2, yl, rh + (n + 1) * R, yb, rh + (2 * n + 1) * R, rd, M["steel"])

    # ---- ceiling: keep it over the hall (it is the landing above), open the stairwell
    old = bpy.data.objects.get("CEIL_entry")
    if old is not None:
        geo.remove(old)
    up = room.ceiling + lv.slab                                 # floor level above
    geo.box("CEIL_entry_hall", x0, y_hall, room.ceiling, x1, yb, up, coll, M["ceiling"])
    top = up + K.upper_storey
    t = D.wall_classes.inner
    shaft = MB()
    shaft.box(x0 - t, y_hall - t, up, x0, y_top + t, top, M["wall"])         # walls of the storey above, plain
    shaft.box(x1, y_hall - t, up, x1 + t, y_top + t, top, M["wall"])
    shaft.box(x0, y_top, up, x1, y_top + t, top, M["wall"])
    shaft.box(x0, y_hall - t, up, x1, y_hall, top, M["wall"])
    shaft.box(x0 - t, y_hall - t, top, x1 + t, y_top + t, top + lv.slab, M["ceiling"])
    shaft.obj("entry__stairwell", coll)
    # glass guard on the landing above, along the stairwell edge over the first flight
    gh = K.glass_rail
    gt = D.furniture("bath").glass
    MB().box(d1, yb - gt, up, x1, yb, up + gh, M["glass"]).obj("entry__guard_glass", coll)
    MB().box(d1, yb - gt * 3, up + gh, x1, yb + gt, up + gh + rd, M["steel"]).obj("entry__guard_rail", coll)
    # the closed door at the top, above D7
    uo, uw, uh = K.upper_door
    dr = D.doors
    door = MB()
    a, b = x0 + uo, x0 + uo + uw
    door.box(a, y_hall, up, b, y_hall + dr.main_leaf_thickness, up + uh, M["door"])
    door.box(a - dr.architrave_width, y_hall + dr.main_leaf_thickness, up, a, y_hall + dr.main_leaf_thickness + dr.architrave_thickness,
             up + uh + dr.architrave_width, M["door"])
    door.box(b, y_hall + dr.main_leaf_thickness, up, b + dr.architrave_width, y_hall + dr.main_leaf_thickness + dr.architrave_thickness,
             up + uh + dr.architrave_width, M["door"])
    door.box(a, y_hall + dr.main_leaf_thickness, up + uh, b, y_hall + dr.main_leaf_thickness + dr.architrave_thickness,
             up + uh + dr.architrave_width, M["door"])
    hd = dr.handle_diameter
    door.box(a + uw * 0.85, y_hall + dr.main_leaf_thickness, up + dr.handle_height - hd / 2, a + uw * 0.85 + dr.handle_length,
             y_hall + dr.main_leaf_thickness + dr.handle_projection, up + dr.handle_height + hd / 2, M["brass"])
    door.obj("entry__upper_door", coll)

    # ---- shoe cabinet in front of the stair mass, door mat at D7
    sw, sd, sh = K.shoe_cabinet
    sx, sy = K.shoe_cabinet_at
    Fs = Frame.on_wall(sx, yb, (0, -1))
    MB().box(-sw / 2, -sd, 0, sw / 2, 0, sh, M["greige"]).obj("entry__shoe_cabinet", coll, Fs, bevel=(sd * 0.02, 1))
    ft = D.furniture("kitchen").front_thickness
    gap = D.furniture("kitchen").front_gap
    for k, s in enumerate((-1, 1), 1):
        a, b = (-sw / 2 + gap, -gap / 2) if s < 0 else (gap / 2, sw / 2 - gap)
        pc.hinged_leaf(f"entry__shoe_cabinet__door_{k}", coll, Fs, a, b, sh * 0.06, sh - sh * 0.02, -sd - ft, ft, M["greige"],
                       s < 0, D.furniture("kitchen").door_swing_deg,
                       extra=lambda mb, a=a, b=b, s=s: mb.box((b - ft * 3) if s < 0 else (a + ft * 2), -sd - ft * 2, sh * 0.62,
                                                              (b - ft * 2) if s < 0 else (a + ft * 3), -sd - ft, sh * 0.85, M["brass"]))
    x, y, _ = Fs.w(-sw * 0.3, -sd * 0.5)
    pc.place_model(ASSETS / "ceramic_vase_03" / "ceramic_vase_03.gltf", "entry__vase", coll, (x, y, sh), K.vase_height)
    d7 = D.opening["D7"]
    mw, ml = K.mat
    mt = D.furniture("bath").mat[2]
    pc.rug("entry__mat", coll, (d7.a0 + d7.a1) / 2, y_hall + ml / 2 + mt * 4, mw, ml, mt, M["mat"])
    for k, (x, y) in enumerate(K.downlights, 1):
        fu.downlight(f"entry__downlight_{k}", x, y, room.ceiling, D, coll, lights)
    # a pendant in the stairwell
    ld = bpy.data.lights.new("entry__stairwell_light", "POINT")
    ld.energy = D.lighting.downlight_power * 3
    ld.shadow_soft_size = 0.1
    ld.use_temperature = True
    ld.temperature = D.lighting.kelvin
    ob = bpy.data.objects.new("entry__stairwell_light", ld)
    ob.location = ((x0 + x1) / 2, (yl + y_top) / 2, up + K.upper_storey * 0.6)
    lights.objects.link(ob)


def _rail(name, coll, x, ya, za, yb_, zb, d, mat):
    """Straight sloping handrail from (x, ya, za) to (x, yb_, zb) with two wall brackets."""
    L = math.hypot(yb_ - ya, zb - za)
    mb = MB().cyl(0, 0, 0, d / 2, L, mat, seg=12, axis="v")
    ob = mb.obj(name, coll, smooth=40)
    ob.location = (x, ya, za)
    ob.rotation_euler.x = math.atan2(zb - za, yb_ - ya) if yb_ > ya else math.pi - math.atan2(zb - za, ya - yb_)
    return ob
