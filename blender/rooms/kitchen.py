"""Kitchen & Dining: furniture, decor and lights (Phase 1).

Approved layout: the straight 12'-2" counter along the east wall, as drawn, and a
6-seat table. No island, no bar stools. Finishes, lights and mood follow
source/references/kitchen_and_dining/. Every size is in [furniture.kitchen].

Called by blender/build.py:  build(D, coll, lights)
"""
from __future__ import annotations

import math
import pathlib
import random

import bpy

import furniture as fu
import geo
import materials
import shell

ASSETS = pathlib.Path(__file__).resolve().parents[2] / "assets" / "models"


def build(D, coll, lights):
    K = D.furniture("kitchen")
    room = D.room["kitchen"]
    li = D.lighting
    M = {
        "greige": materials.get(D, "cabinet_greige"),
        "interior": materials.get(D, "cabinet_interior"),
        "bronze": materials.get(D, "bronze"),
        "smoked": materials.get(D, "glass_smoked"),
        "clear": materials.get(D, "glass_clear"),
        "amber": materials.get(D, "glass_amber"),
        "ceramic": materials.get(D, "ceramic_white"),
        "table": materials.get(D, "marble_table"),
        "counter": materials.get(D, "marble_counter"),
        "splash": materials.get(D, "marble_backsplash"),
        "wood": materials.get(D, "wood_dark"),
        "fabric": materials.get(D, "fabric_cream"),
        "black": materials.get(D, "frame_black"),
        "steel": materials.get(D, "steel"),
        "blackglass": materials.get(D, "black_glass"),
        "granite": materials.get(D, "black_granite"),
        "groove": materials.simple("groove_shadow", (0.02, 0.018, 0.015), 0.6),
    }
    led_cab = materials.emission(D, "cabinet", li.kelvin, li.cabinet_led_power_per_m / K.led_strip_width)
    led_under = materials.emission(D, "under_cabinet", li.kelvin, li.under_cabinet_power_per_m / K.led_strip_width)

    xs = D.wall["kitchen_S"].rect[2]          # 12'-11": counter starts at the stub
    xe = D.wall["kitchen_N"].rect[0]          # 25'-1":  and runs to the arch wall
    yw = D.wall["E"].rect[3]                  # 9": inner face of the east wall
    run = sum(w for _, w in K.base_run)
    assert abs(run - (xe - xs)) < D.build.gap_tolerance, f"base run {D.fmt(run)} != counter {D.fmt(xe - xs)}"

    ch, tt, cd, ov, ft = K.counter_height, K.counter_top_thickness, K.counter_depth, K.counter_overhang, K.front_thickness
    tk, gap, gh = K.toe_kick_height, K.front_gap, K.groove_height
    y_front = yw + cd - ov                    # face of the base fronts
    y_carc = y_front - ft
    z_top = ch - tt

    # ---------------------------------------------------------------- base run
    x = xs
    base_mods = []
    for i, (kind, w) in enumerate(K.base_run, 1):
        base_mods.append((i, kind, x, x + w))
        x += w
    tall = next(m for m in base_mods if m[1] == "tall_glass")
    x_counter_end = tall[2]
    geo.box("kitchen__toe_kick", xs, yw, 0, xe, y_front - K.toe_kick_recess, tk, coll, M["groove"])
    geo.box("kitchen__base_carcass", xs, yw, tk, x_counter_end, y_carc, z_top, coll, M["interior"])
    sink_mod = hob_mod = None
    for i, kind, x0, x1 in base_mods:
        nm = f"kitchen__base_cab_{i:02d}"
        a, b = x0 + gap / 2, x1 - gap / 2
        if kind in ("drawers3", "hob", "pullout"):
            hs = [K.drawer_heights[-1] * 3] if kind == "pullout" else list(K.drawer_heights)
            avail = z_top - tk
            scale = avail / sum(hs)
            z = z_top
            for j, hgt in enumerate(hs, 1):
                slot = hgt * scale
                fu.groove_strip(f"{nm}__groove_{j}", a, b, z - gh, z, y_front, K.groove_depth, coll, M["groove"])
                fu.drawer(f"{nm}__drawer_{j}", a, b, z - slot + gap / 2, z - gh, y_front, cd * 0.7, K, coll,
                          M["greige"], M["interior"])
                z -= slot
            if kind == "hob":
                hob_mod = (x0, x1)
        elif kind == "sink":
            sink_mod = (x0, x1)
            fu.groove_strip(f"{nm}__groove", a, b, z_top - gh, z_top, y_front, K.groove_depth, coll, M["groove"])
            mid = (a + b) / 2
            fu.door_leaf(f"{nm}__door_1", a, mid - gap / 2, tk + gap, z_top - gh, y_front, ft, True, coll, M["greige"], K.door_swing_deg)
            fu.door_leaf(f"{nm}__door_2", mid + gap / 2, b, tk + gap, z_top - gh, y_front, ft, False, coll, M["greige"], K.door_swing_deg)
        elif kind == "tall_glass":
            fu.glass_cabinet(nm, x0, x1, yw, y_front, tk, K.tall_top, K, coll, M, led_cab,
                             contents=lambda n, *a: fu.dishes(n, *a, coll, M))

    # countertop with the sink cut-out
    top = geo.box("kitchen__countertop", xs, yw, z_top, x_counter_end, yw + cd, ch, coll, M["counter"])
    geo.bevel(top, tt * 0.08, 2)
    sw, sd, sdep = K.sink_bowl
    scx, scy = (sink_mod[0] + sink_mod[1]) / 2, yw + cd / 2
    cutter = geo.box("kitchen__sink_cut", scx - sw / 2, scy - sd / 2, ch - sdep, scx + sw / 2, scy + sd / 2, ch + tt, coll)
    top.modifiers.clear()
    geo.boolean(top, cutter)
    geo.remove(cutter)
    geo.bevel(top, tt * 0.08, 2)
    t = ft / 2
    geo.boxes("kitchen__sink_bowl", [
        (scx - sw / 2, scy - sd / 2, ch - sdep, scx + sw / 2, scy + sd / 2, ch - sdep + t),
        (scx - sw / 2, scy - sd / 2, ch - sdep, scx - sw / 2 + t, scy + sd / 2, z_top),
        (scx + sw / 2 - t, scy - sd / 2, ch - sdep, scx + sw / 2, scy + sd / 2, z_top),
        (scx - sw / 2, scy - sd / 2, ch - sdep, scx + sw / 2, scy - sd / 2 + t, z_top),
        (scx - sw / 2, scy + sd / 2 - t, ch - sdep, scx + sw / 2, scy + sd / 2, z_top)], coll, M["granite"])
    _tap(scx, yw + (cd - sd) / 4, ch, K, coll, M)

    # hob and pot
    hx, hy = K.hob_size
    hcx, hcy = (hob_mod[0] + hob_mod[1]) / 2, yw + cd / 2
    geo.box("kitchen__hob", hcx - hx / 2, hcy - hy / 2, ch, hcx + hx / 2, hcy + hy / 2, ch + K.hob_thickness, coll, M["blackglass"])
    br = K.burner_diameter / 2
    for k, (dx, dy) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1))):
        geo.cylinder(f"kitchen__hob__burner_{k}", br, K.hob_thickness, 24, coll, M["steel"],
                     (hcx + dx * hx / 4, hcy + dy * hy / 4, ch + K.hob_thickness))
    _pot(hcx - hx / 4, hcy - hy / 4, ch + K.hob_thickness * 2, K, D, coll)

    # backsplash (full height from the counter to the wall cabinets; under the window up to its sill)
    bs = K.backsplash_thickness
    w5 = D.opening["W5"]
    sill_t = D.windows.sill_board_thickness
    geo.boxes("kitchen__backsplash", [
        (xs, yw, ch, w5.a0, yw + bs, K.wall_cab_bottom),
        (w5.a1, yw, ch, x_counter_end, yw + bs, K.wall_cab_bottom),
        (w5.a0, yw, ch, w5.a1, yw + bs, w5.sill - sill_t)], coll, M["splash"])
    sill = bpy.data.objects.get("WIN_kitchen_1__sill")
    if sill is not None:                       # the marble backsplash replaces the generic sill nosing
        geo.remove(sill)
    yr = D.wall["E"].rect
    geo.box("kitchen__window_sill", w5.a0, (yr[1] + yr[3]) / 2 + D.windows.frame_depth / 2, w5.sill - sill_t,
            w5.a1, yw + bs, w5.sill, coll, M["splash"])

    # ---------------------------------------------------------------- wall run
    zb, ztop, wd = K.wall_cab_bottom, K.wall_cab_top, K.wall_cab_depth
    yfw = yw + wd
    x = xs
    under = []
    for i, (kind, w) in enumerate(K.wall_run, 1):
        x0, x1 = x, x + w
        x += w
        nm = f"kitchen__wall_cab_{i:02d}"
        a, b = x0 + gap / 2, x1 - gap / 2
        if kind == "glass":
            fu.glass_cabinet(nm, x0, x1, yw, yfw, zb, ztop, K, coll, M, led_cab,
                             contents=lambda n, *a: fu.dishes(n, *a, coll, M))
            under.append((x0, x1))
        elif kind == "hood":
            hb, hh = K.hood_bottom, K.hood_height
            geo.box(f"{nm}__carcass", x0, yw, hb + hh, x1, yfw - ft, ztop, coll, M["interior"])
            mid = (a + b) / 2
            fu.door_leaf(f"{nm}__door_1", a, mid - gap / 2, hb + hh + gap, ztop - gap / 2, yfw, ft, True, coll, M["greige"], K.door_swing_deg)
            fu.door_leaf(f"{nm}__door_2", mid + gap / 2, b, hb + hh + gap, ztop - gap / 2, yfw, ft, False, coll, M["greige"], K.door_swing_deg)
            hood = geo.box(f"{nm}__hood", x0, yw, hb, x1, yw + K.hood_depth, hb + hh, coll, M["steel"])
            geo.bevel(hood, hh * 0.05, 2)
            geo.box(f"{nm}__hood_glass", x0, yw + K.hood_depth - ft, hb - ft / 2, x1, yw + K.hood_depth, hb + hh, coll, M["blackglass"])
        elif kind in ("filler", "solid"):
            geo.box(f"{nm}__carcass", x0, yw, zb, x1, yfw - ft, ztop, coll, M["interior"])
            fu.door_leaf(f"{nm}__door_1", a, b, zb + gap / 2, ztop - gap / 2, yfw, ft, kind == "solid", coll, M["greige"], K.door_swing_deg)
            under.append((x0, x1))
    # loft over the whole run, up to the false ceiling
    geo.box("kitchen__loft_carcass", xs, yw, ztop, xe, yfw - ft, K.loft_top, coll, M["interior"])
    x = xs
    for i, (kind, w) in enumerate(K.wall_run, 1):
        n = 2 if w > K.chair_width else 1
        for k in range(n):
            a = x + w * k / n + gap / 2
            b = x + w * (k + 1) / n - gap / 2
            fu.door_leaf(f"kitchen__loft_{i:02d}__door_{k + 1}", a, b, ztop + gap / 2, K.loft_top - gap / 2, yfw, ft,
                         k == 0, coll, M["greige"], K.door_swing_deg)
        x += w
    lw = K.led_strip_width
    geo.boxes("kitchen__under_cabinet_led",
              [(x0, yfw - ft - lw * 3, zb - lw / 2, x1, yfw - ft - lw * 2, zb) for x0, x1 in under], coll, led_under)

    # ---------------------------------------------------------------- dining
    cx, cy = K.table_centre
    fu.table("kitchen__table", cx, cy, K, coll, M)
    sx, sy = K.table_size
    po = K.chair_pull_out
    seats = [(cx + sx / 2 + po, cy - K.chair_side_spacing / 2, 90), (cx + sx / 2 + po, cy + K.chair_side_spacing / 2, 90),
             (cx - sx / 2 - po, cy - K.chair_side_spacing / 2, -90), (cx - sx / 2 - po, cy + K.chair_side_spacing / 2, -90),
             (cx, cy - sy / 2 - po, 0), (cx, cy + sy / 2 + po, 180)]
    for k, (x_, y_, f_) in enumerate(seats, 1):
        fu.chair(f"kitchen__chair_{k}", x_, y_, f_, K, coll, M)
    fu.pendant_set("kitchen__pendants", cx, cy, room.ceiling, K.table_height, K, coll, lights, M,
                   li.pendant_kelvin, li.pendant_power, li.pendant_filament_strength, along="y")

    # ---------------------------------------------------------------- decor
    _decor(D, K, coll, M, xs, x_counter_end, yw, ch, cx, cy, base_mods)

    # ---------------------------------------------------------------- lights
    z_under = room.ceiling - room.cove.drop
    for k, (px, py) in enumerate(shell.band_centreline(D, room), 1):
        fu.downlight(f"kitchen__downlight_{k}", px, py, z_under, D, coll, lights)
    shell.portals(D, lights, ["W5", "W6"])


def _tap(x, y, z, K, coll, M):
    h, reach = K.tap_height, K.tap_reach
    r = K.chair_leg / 2
    geo.cylinder("kitchen__tap_base", r * 1.6, r * 2, 16, coll, M["steel"], (x, y, z))
    geo.cylinder("kitchen__tap_riser", r, h, 16, coll, M["steel"], (x, y, z))
    geo.cylinder("kitchen__tap_spout", r * 0.8, reach, 16, coll, M["steel"], (x, y, z + h - r), axis="y")
    geo.cylinder("kitchen__tap_nozzle", r * 0.8, h * 0.18, 16, coll, M["steel"], (x, y + reach - r, z + h - h * 0.18))
    geo.cylinder("kitchen__tap_lever", r * 0.4, h * 0.3, 8, coll, M["steel"], (x + r * 2, y, z + h * 0.6), axis="x")


def _pot(x, y, z, K, D, coll):
    d, h = K.pot_size
    red = materials.get(D, "cast_iron_red")
    p = geo.cylinder("kitchen__pot", d / 2, h, 32, coll, red, (x, y, z))
    geo.bevel(p, h * 0.06, 3)
    lid = geo.uv_sphere("kitchen__pot_lid", d / 2 * 0.98, 32, 12, coll, red, (x, y, z + h))
    lid.scale = (1, 1, 0.18)
    geo.smooth(lid, 80)
    geo.cylinder("kitchen__pot_knob", d * 0.06, d * 0.08, 16, coll, materials.get(D, "steel"), (x, y, z + h + d * 0.08))
    for s in (-1, 1):
        geo.box(f"kitchen__pot_handle_{s}", x + s * d / 2, y - d * 0.08, z + h * 0.7, x + s * (d / 2 + d * 0.09), y + d * 0.08,
                z + h * 0.82, coll, red)


def _decor(D, K, coll, M, xs, xce, yw, ch, cx, cy, base_mods):
    rnd = random.Random(7)
    # plant on the counter, beside the tall glass unit
    m = next(mm for mm in base_mods if mm[1] == "drawers3" and mm[2] > xs)
    pm = ASSETS / "potted_plant_02" / "potted_plant_02.gltf"
    if pm.exists():
        fu.import_gltf(pm, "kitchen__plant", coll, ((m[2] + m[3]) / 2, yw + K.counter_depth * 0.45, ch),
                       rotation_z=0.6, target_height=K.plant_height)
    # south module: a white jar, cutting boards leaning on the backsplash, a second jar in front;
    # a small succulent on the pull-out between the hob and the sink
    south = base_mods[0]
    sw_ = south[3] - south[2]
    for name, fx, fy, hgt in (("ceramic_vase_01", 0.2, 0.3, K.vase_height), ("ceramic_vase_02", 0.85, 0.62, K.vase_height * 0.75)):
        p = ASSETS / name / f"{name}.gltf"
        if p.exists():
            fu.import_gltf(p, f"kitchen__{name}", coll, (south[2] + sw_ * fx, yw + K.counter_depth * fy, ch), target_height=hgt)
    pull = next(mm for mm in base_mods if mm[1] == "pullout")
    sp = ASSETS / "potted_plant_04" / "potted_plant_04.gltf"
    if sp.exists():
        fu.import_gltf(sp, "kitchen__succulent", coll, ((pull[2] + pull[3]) / 2, yw + K.counter_depth * 0.3, ch),
                       target_height=K.vase_height * 0.7)
    bw, bh, bt = K.board_size
    wood = materials.get(D, "wood_board")
    for k, (fx, lean) in enumerate(((0.5, 0.16), (0.68, 0.1))):
        b = geo.rounded_rect_slab(f"kitchen__board_{k}", 0, 0, bw, bt, 0, bh * (1 - 0.25 * k), bw * 0.2, 4, coll, wood)
        b.location = (south[2] + sw_ * fx, yw + K.backsplash_thickness + bt * (2 + 2 * k), ch)
        b.rotation_euler.x = -lean
    # table: fruit bowl with apples, glass vase with green stems
    th = K.table_height
    bd, bhh = K.fruit_bowl
    bowl = geo.uv_sphere("kitchen__fruit_bowl", bd / 2, 32, 16, coll, M["ceramic"], (cx, cy - K.table_size[1] * 0.22, th + bhh))
    bowl.scale = (1, 1, bhh / (bd / 2))
    for v in bowl.data.vertices:
        if v.co.z > 0:
            v.co.z = -v.co.z * 0.02
    geo.smooth(bowl, 80)
    ap = ASSETS / "food_apple_01" / "food_apple_01.gltf"
    if ap.exists():
        for k in range(4):
            a = k * math.pi / 2 + 0.3
            fu.import_gltf(ap, f"kitchen__apple_{k}", coll,
                           (cx + math.cos(a) * bd * 0.18, cy - K.table_size[1] * 0.22 + math.sin(a) * bd * 0.18, th + bhh * 0.25),
                           rotation_z=a, target_height=bhh * 0.9)
    vh = K.vase_height
    vx, vy = cx, cy + K.table_size[1] * 0.12
    geo.cylinder("kitchen__vase", vh * 0.22, vh, 32, coll, M["clear"], (vx, vy, th), radius2=vh * 0.16)
    leaf = materials.get(D, "leaf")
    stem = materials.get(D, "stem")
    from mathutils import Euler, Vector
    for k in range(7):
        ang = k * 2 * math.pi / 7 + rnd.uniform(-0.3, 0.3)
        tilt = rnd.uniform(0.15, 0.45)
        L = vh * rnd.uniform(1.6, 2.3)
        base = Vector((vx, vy, th + vh * 0.05))
        rot = Euler((tilt * math.sin(ang), -tilt * math.cos(ang), 0))
        s_ = geo.cylinder(f"kitchen__stem_{k}", vh * 0.012, L, 6, coll, stem, tuple(base))
        s_.rotation_euler = rot
        for j in range(6):
            pos = base + rot.to_matrix() @ Vector((0, 0, L * (0.45 + 0.09 * j)))
            lf = geo.ico(f"kitchen__leaf_{k}_{j}", vh * 0.09, 1, coll, leaf, tuple(pos), scale=(1.0, 0.45, 0.12))
            lf.rotation_euler = (rnd.uniform(-0.6, 0.6), rnd.uniform(-0.6, 0.6), rnd.uniform(0, math.pi))
