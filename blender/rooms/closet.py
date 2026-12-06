"""Walk-in closet: wardrobes, back wall, island and lights (Phase 2, room 3).

Layout as in the web walkthrough (docs/ASSUMPTIONS.md §F): glass wardrobes on
the south wall and on the kitchen-side wall (stopping short of D2's swing), the
back (east) wall with a backlit full-height mirror between fluted panels and
open lit shelves either side, and the approved 3'-1" x 1'-7" island. From
source/references/walk_in_closet/: walnut, bronze glass in dark frames, warm
LED in every edge, a white marble island top, linear ceiling lights.

Every size is in [furniture.closet]. Called by build.py: build(D, coll, lights)
"""
from __future__ import annotations

import pathlib

import bpy
from mathutils import Vector

import furniture as fu
import materials
import pieces as pc
from pieces import MB, Frame

ASSETS = pathlib.Path(__file__).resolve().parents[2] / "assets" / "models"


def build(D, coll, lights):
    K = D.furniture("closet")
    li = D.lighting
    M = {k: materials.get(D, f) for k, f in {
        "walnut": "walnut_dark", "interior": "cabinet_interior", "gold": "gold", "glass": "glass_bronze", "frame": "frame_black",
        "c1": "cloth_white", "c2": "cloth_beige", "c3": "cloth_grey", "c4": "cloth_black", "flute": "lacquer_cream",
        "mirror": "mirror", "marble": "marble_console", "black": "black_matte", "tan": "leather_tan", "cream": "leather_cream",
        "towel": "linen_white", "ceramic": "ceramic_white", "wax": "wax",
    }.items()}
    M["groove"] = materials.simple("groove_shadow", (0.02, 0.018, 0.015), 0.6)
    ls = D.furniture("living").led_strip
    led = materials.emission(D, "closet_strip", li.kelvin, li.shelf_led_power_per_m / ls)

    xs = D.wall["S"].rect[2]                  # south wall face (x = 9")
    xn = D.wall["closet_N"].rect[0]           # kitchen-side partition face (x = 12'-2")
    yb = D.wall["closet_E"].rect[3]           # back wall face (y = 8'-7½")
    W = K.wardrobe

    # wardrobes
    a, b = K.wardrobe_south
    pc.wardrobe("closet__wardrobe_S", coll, Frame.on_wall(xs, a, (1, 0)), 0, b - a, W, M, led, K.drawer_travel, seed=1)  # u -> +y
    a, b = K.wardrobe_north
    pc.wardrobe("closet__wardrobe_N", coll, Frame.on_wall(xn, b, (-1, 0)), 0, b - a, W, M, led, K.drawer_travel, seed=2)  # u -> -y

    # back wall: shelves | fluted | mirror | fluted | shelves; facing it, +u runs south, so u = xn - x
    Fb = Frame.on_wall(xn, yb, (0, 1))
    mw, mh, mz = K.back_mirror
    um = xn - K.back_mirror_x
    fl = K.back_fluted
    halo = K.mirror_halo
    em = materials.emission(D, "closet_mirror_halo", li.kelvin, li.shelf_led_power_per_m / ls * 0.6)
    MB().box(um - mw / 2 - halo, -0.012, mz - halo, um + mw / 2 + halo, -0.006, mz + mh + halo, em).obj(
        "closet__mirror_halo", coll, Fb)
    MB().box(um - mw / 2, -0.03, mz, um + mw / 2, -0.012, mz + mh, M["mirror"]).obj("closet__mirror", coll, Fb)
    MB().box(um - mw / 2, -0.012, mz - halo * 2, um + mw / 2, -0.004, mz + mh + halo * 2, M["black"]).obj(
        "closet__mirror_back", coll, Fb)
    for k, (u0, u1) in enumerate(((um - mw / 2 - halo * 2 - fl, um - mw / 2 - halo * 2), (um + mw / 2 + halo * 2,
                                                                                          um + mw / 2 + halo * 2 + fl)), 1):
        pc.fluted_panel(f"closet__fluted_{k}", coll, Fb, u0, u1, 0, K.back_fluted_top, K.flute, M["flute"], backer=M["groove"])
    S = K.shelves
    shelf_spans = ((W.depth, um - mw / 2 - halo * 2 - fl), (um + mw / 2 + halo * 2 + fl, (xn - xs) - W.depth))
    vh = K.vase_height
    for k, (u0, u1) in enumerate(shelf_spans, 1):
        tops = pc.open_shelves(f"closet__shelves_{k}", coll, Fb, u0, u1, S.depth, S.bottom, S.top, S.count, S.t, M, led, ls)
        _shelf_decor(D, K, M, coll, Fb, u0, u1, S.depth, tops, k)

    # island
    iw, idp, ih = K.island
    cx, cy = K.island_centre
    tt, ov = K.island_top
    Fi = Frame(cx, cy, 0.0)
    body = MB().box(-iw / 2 + ov, -idp / 2 + ov, 0, iw / 2 - ov, idp / 2 - ov, ih - tt, M["walnut"])
    body.obj("closet__island_body", coll, Fi, bevel=(ov * 0.6, 3), smooth=40)
    MB().rrect(0, 0, iw, idp, ih - tt, ih, ov * 2, M["marble"], seg=6).obj("closet__island_top", coll, Fi, bevel=(tt * 0.2, 2))
    MB().rrect(0, 0, iw - ov * 1.4, idp - ov * 1.4, ih - tt - ls * 0.3, ih - tt, ov * 1.6, led, seg=6).obj(
        "closet__island_led", coll, Fi)
    nd = K.island_drawers
    for side, rot in ((0, 0.0), (1, 3.14159265)):
        Fs = Frame(cx, cy, rot)
        for j in range(nd):
            a = -iw / 2 + ov + j * (iw - ov * 2) / nd + 0.003
            b = -iw / 2 + ov + (j + 1) * (iw - ov * 2) / nd - 0.003
            pc.drawer(f"closet__island__drawer_{side * nd + j + 1}", coll, Fs, a, b, ih - tt - (ih - tt) * 0.3, ih - tt - 0.004,
                      -idp / 2 + ov - 0.004, idp / 2 - ov - 0.01, 0.018, M["walnut"], M["interior"], K.drawer_travel * 0.6,
                      pull=(M["gold"], (b - a) * 0.4, 0.008, 0.012))
    pc.place_model(ASSETS / "ceramic_vase_03" / "ceramic_vase_03.gltf", "closet__island_vase", coll, (cx - iw * 0.22, cy, ih), vh)
    _flowers(D, "closet__island_flowers", coll, cx - iw * 0.22, cy, ih + vh * 0.85, vh)
    tray = MB().box(-0.14, -0.09, 0, 0.14, 0.09, 0.012, M["black"])
    tray.obj("closet__island_tray", coll, Frame(cx + iw * 0.18, cy, 0.1, ih), bevel=(0.004, 1))
    pc.candle("closet__island_candle", coll, cx + iw * 0.12, cy - 0.02, ih + 0.012, D.furniture("living").candle[0],
              D.furniture("living").candle[1], M, li.pendant_kelvin, li.candle_strength)
    pc.place_model(ASSETS / "brass_vase_02" / "brass_vase_02.gltf", "closet__island_diffuser", coll,
                   (cx + iw * 0.26, cy + 0.03, ih + 0.012), vh * 0.55)

    # ceiling: linear LED lines over the aisles (in the ceiling), a few downlights
    em_line = materials.emission(D, "slot", li.kelvin, li.slot_led_strength)
    for k, (ax, ay, bx, by) in enumerate(K.led_lines, 1):
        pc.slot_light(f"closet__line_{k}", coll, ax, ay, bx, by, D.room["closet"].ceiling, K.led_line_width, M, em_line, 1)
        bpy_area_light(f"closet__line_{k}__light", lights, (ax + bx) / 2, (ay + by) / 2, D.room["closet"].ceiling - 0.03,
                            abs(bx - ax) + K.led_line_width, abs(by - ay) + K.led_line_width, li)
    _ = fu


def bpy_area_light(name, lights, x, y, z, sx, sy, li):
    """Soft rectangular area light under a linear slot (the LED's actual light)."""
    import bpy
    ld = bpy.data.lights.new(name, "AREA")
    ld.shape = "RECTANGLE"
    ld.size, ld.size_y = max(sx, 0.05), max(sy, 0.05)
    ld.energy = li.slot_led_strength * max(sx, sy) * 0.5
    ld.use_temperature = True
    ld.temperature = li.kelvin
    ob = bpy.data.objects.new(name, ld)
    ob.location = (x, y, z)
    ob.visible_camera = False
    lights.objects.link(ob)
    return ob


def _flowers(D, name, coll, x, y, z, size):
    import random
    rnd = random.Random(5)
    fl = materials.get(D, "flower_white")
    lf = materials.get(D, "leaf")
    mb = MB()
    for k in range(14):
        mb.sphere(x + rnd.uniform(-1, 1) * size * 0.32, y + rnd.uniform(-1, 1) * size * 0.32, z + rnd.uniform(0, 0.4) * size,
                  size * rnd.uniform(0.11, 0.16), fl, seg=12, rings=8)
    for k in range(6):
        mb.sphere(x + rnd.uniform(-1, 1) * size * 0.35, y + rnd.uniform(-1, 1) * size * 0.35, z + size * 0.05,
                  size * 0.12, lf, seg=8, rings=4, scale=(1, 0.5, 0.2))
    return mb.obj(name, coll, smooth=60)


def _shelf_decor(D, K, M, coll, F, u0, u1, d, tops, side):
    """Bags, boxes, folded towels, books, a trailing plant and a figurine on the open shelves."""
    li = D.lighting
    cu = (u0 + u1) / 2
    bw, bd, bh = K.bag
    sw, sd, sh = K.box_size
    tw, td, th = K.towel_stack
    for k, z in enumerate(tops):
        x, y, _ = F.w(cu, -d * 0.5)
        kind = (k + side) % 5
        if kind == 0:
            MB().box(-tw / 2, -td / 2, 0, tw / 2, td / 2, th, M["towel"]).box(-tw / 2, -td / 2, th, tw / 2, td / 2, th * 2,
                                                                          M["towel"]).obj(
                f"closet__towels_{side}_{k}", coll, Frame(x, y, F.rot, z), bevel=(th * 0.3, 3), smooth=50)
        elif kind == 1:
            pc.handbag(f"closet__bag_{side}_{k}", coll, x, y, z, K.bag, M["tan"] if side == 1 else M["cream"], M["gold"], rot=F.rot)
        elif kind == 2:
            MB().box(-sw / 2, -sd / 2, 0, sw / 2, sd / 2, sh, M["ceramic"]).obj(f"closet__box_{side}_{k}", coll,
                                                                             Frame(x, y, F.rot, z), bevel=(0.004, 1))
        elif kind == 3:
            pc.books(f"closet__books_{side}_{k}", coll, x, y, z, [(0.24, 0.17, 0.03), (0.22, 0.16, 0.035), (0.2, 0.15, 0.03)],
                     [M["black"], M["ceramic"], M["c2"]], rot=F.rot + 0.08)
        else:
            if side == 1:
                root = pc.place_model(ASSETS / "fern_02" / "fern_02.gltf", f"closet__plant_{side}_{k}", coll, (x, y, z),
                                      K.vase_height * 1.6, variant="_b")
                if root is not None:                  # keep the fronds in front of the back wall (they reached the utility)
                    bpy.context.view_layer.update()
                    nx, ny = F.vec(0, -1)[:2]         # into the room
                    back = min((o.matrix_world @ Vector(c)).x * nx + (o.matrix_world @ Vector(c)).y * ny
                               for o in root.children_recursive if o.type == "MESH" for c in o.bound_box)
                    wall = F.w(0, 0)[0] * nx + F.w(0, 0)[1] * ny
                    over = wall + K.shelves.t - back
                    if over > 0:
                        root.location.x += nx * over
                        root.location.y += ny * over
            else:
                pc.place_model(ASSETS / "brass_vase_01" / "brass_vase_01.gltf", f"closet__figure_{side}_{k}", coll, (x, y, z),
                               K.vase_height * 0.8)
    _ = li
