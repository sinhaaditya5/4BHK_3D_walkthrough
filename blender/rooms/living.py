"""Living room: furniture, decor and lights (Phase 2, room 1).

Approved layout (docs/ASSUMPTIONS.md §F): the TV on the wall backing onto the
kids' room (the kids_E face), the L-sofa on the east wall and the gaming-room
wall. From source/references/living_room/: beige panel TV wall with a black,
gold-veined marble panel and lit floating shelves, a floating white marble
console with LED under it, a gold ring chandelier between two wooden-bladed
fans, a cream boucle L-sofa with pillows and a throw, round marble coffee
tables, a boucle ottoman, a shaggy rug, mouldings and a framed print on the
side wall, a linear AC grille, and a perimeter LED cove (the shell's).

Every size is in [furniture.living]; anchors are wall faces from the TOML walls.
Called by blender/build.py:  build(D, coll, lights)
"""
from __future__ import annotations

import math
import pathlib
from types import SimpleNamespace

import art
import furniture as fu
import materials
import pieces as pc
import shell
from pieces import MB, Frame

ASSETS = pathlib.Path(__file__).resolve().parents[2] / "assets" / "models"


def build(D, coll, lights):
    K = D.furniture("living")
    room = D.room["living"]
    li = D.lighting
    M = {k: materials.get(D, f) for k, f in {
        "marble_black": "marble_black", "panel": "panel_beige", "console": "marble_console",
        "fabric": "boucle_cream", "taupe": "fabric_taupe", "brown": "fabric_brown", "throw": "knit_throw",
        "rug": "rug_shag", "gold": "gold", "black": "black_matte", "blade": "wood_blade", "interior": "cabinet_interior",
        "ceramic": "ceramic_white", "sheer": "linen_sheer", "drape": "linen_drape", "rod": "gold", "wax": "wax",
        "wall": room.wall, "plinth": "black_matte", "clear": "glass_clear",
    }.items()}
    M["groove"] = materials.simple("groove_shadow", (0.02, 0.018, 0.015), 0.6)
    led_shelf = materials.emission(D, "living_shelf", li.kelvin, li.shelf_led_power_per_m / K.led_strip)
    led_under = materials.emission(D, "living_console", li.kelvin, li.console_led_power_per_m / K.led_strip)

    # anchors (wall faces)
    y_e = D.wall["E"].rect[3]                 # east wall, inner face
    y_tv = D.wall["kids_E"].rect[1]           # TV wall face
    x_tv0 = D.wall["kids_S"].rect[0]          # lobby corner (south end of the TV wall)
    x_n = D.wall["gaming_S"].rect[0]          # gaming wall (north), inner face
    y_gw1 = D.wall["gaming_S"].rect[3]        # west end of the gaming wall (the corridor arch starts here)
    z_under = room.ceiling - room.cove.drop   # cove band underside

    _tv_wall(D, K, M, coll, lights, Frame.on_wall(x_tv0, y_tv, (0, -1)), z_under, led_shelf, led_under)
    _sofa(D, K, M, coll, y_e, x_n)
    _tables(D, K, M, coll, lights)
    _ceiling(D, K, M, coll, lights, room)
    _gaming_wall(D, K, M, coll, x_n, y_e, y_gw1)
    _curtains(D, K, M, coll, y_e)
    pc.place_model(ASSETS / "pachira_aquatica_01" / "pachira_aquatica_01.gltf", "living__plant_tall", coll,
                   (K.plant_tall[0], K.plant_tall[1], 0), K.plant_tall[2], rot=0.4, variant="_b")

    # lights: downlights in the cove band (washers over the TV panels instead of plain ones there), a window portal
    x_tv1 = D.wall["kids_N"].rect[2]
    k = 0
    for px, py in shell.band_centreline(D, room):
        if abs(py - y_tv) < room.cove.width and x_tv0 - room.cove.width < px < x_tv1 + room.cove.width:
            continue
        k += 1
        fu.downlight(f"living__downlight_{k}", px, py, z_under, D, coll, lights)
    po, pw = K.tv_wall_panel
    for j in range(K.panel_columns):
        px = x_tv0 + po + pw * (j + 0.5) / K.panel_columns
        ob = fu.downlight(f"living__wall_washer_{j + 1}", px, y_tv - K.wash_offset, z_under, D, coll, lights)
        ob.data.energy = li.wash_power
        ob.data.spot_size = math.radians(li.wash_beam_deg)
        ob.rotation_euler.x = math.radians(K.wash_tilt_deg)       # spot points -Z; +X rotation tips it toward +Y (the TV wall)
    for px in (x_tv0 + K.tv_wall_marble[0] + K.tv_wall_marble[1] / 2,):
        ob = fu.downlight("living__wall_washer_marble", px, y_tv - K.wash_offset, z_under, D, coll, lights)
        ob.data.energy = li.wash_power * 0.6
        ob.data.spot_size = math.radians(li.wash_beam_deg)
        ob.rotation_euler.x = math.radians(K.wash_tilt_deg)
    shell.portals(D, lights, ["W6"])


# ---------------------------------------------------------------- TV wall
def _tv_wall(D, K, M, coll, lights, F, z_top, led_shelf, led_under):
    mo, mw = K.tv_wall_marble
    po, pw = K.tv_wall_panel
    pt, gr, mt = K.panel_thickness, K.panel_groove, K.marble_thickness
    # black marble panel, full height
    MB().box(mo, -mt, 0, mo + mw, 0, z_top, M["marble_black"]).obj("living__tv_wall_marble", coll, F)
    # beige panel grid on a dark groove backer
    MB().box(po, -pt * 0.4, 0, po + pw, 0, z_top, M["groove"]).obj("living__tv_wall_backer", coll, F)
    cols = K.panel_columns
    rows = [0.0] + list(K.panel_joints) + [z_top]
    mb = MB()
    for i in range(cols):
        u0 = po + pw * i / cols + (gr / 2 if i else 0)
        u1 = po + pw * (i + 1) / cols - (gr / 2 if i < cols - 1 else 0)
        for j in range(len(rows) - 1):
            z0 = rows[j] + (gr / 2 if j else 0)
            z1 = rows[j + 1] - (gr / 2 if j < len(rows) - 2 else 0)
            mb.box(u0, -pt, z0, u1, -pt * 0.4, z1, M["panel"])
    mb.obj("living__tv_wall_panels", coll, F, bevel=(gr * 0.3, 1))
    # LED ledge across the panels (washes the panels and the console below)
    sz, sh, sp = K.led_slot
    MB().box(po, -pt - sp, sz, po + pw, -pt, sz + sh, M["panel"]).obj("living__led_ledge", coll, F)
    ls = K.led_strip
    MB().box(po + sh, -pt - sp + ls * 0.5, sz - ls * 0.3, po + pw - sh, -pt - ls * 0.5, sz, led_shelf).obj(
        "living__led_ledge_strip", coll, F)

    # TV with the mountain picture
    tw, th, td = K.tv_size
    tu, tz = K.tv_centre
    img = art.image("living_tv", art.mountain(1280, 720, seed=4))
    pc.tv("living__tv", coll, F.sub(0, -pt), tu, tz, tw, th, td, M, art.screen_material("living_tv", img, D.lighting.tv_strength, D.lighting.screen_kelvin),
          K.tv_bezel)

    # floating console: drawers + an open bay at the north end
    co, cl, cd = K.console
    cz0, cz1 = K.console_z
    ft, gap = K.front_thickness, K.front_gap
    bay = K.console_bay
    u0, u1 = co, co + cl
    ud = u1 - bay                                   # drawers end, bay starts
    v_f = -pt - cd                                  # console front (in front of the panels)
    MB().box(u0, v_f + ft, cz0, ud, -pt, cz1 - ft, M["interior"]).obj("living__console_carcass", coll, F)
    top = MB().box(u0, v_f, cz1 - ft, u1, -pt, cz1, M["console"])
    top.box(u1 - ft, v_f, 0, u1, -pt, cz1 - ft, M["console"])                  # end panel down to the floor
    top.box(ud - ft, v_f + ft, cz0, ud, -pt, cz1 - ft, M["console"])            # bay divider
    top.obj("living__console_top", coll, F, bevel=(ft * 0.15, 1))
    n = K.console_drawers
    dw = (ud - u0) / n
    for k in range(n):
        a, b = u0 + k * dw + gap / 2, u0 + (k + 1) * dw - gap / 2
        pc.drawer(f"living__console__drawer_{k + 1}", coll, F, a, b, cz0 + gap / 2, cz1 - ft - gap / 2, v_f, K.console_drawer_depth,
                  ft, M["console"], M["interior"], K.console_drawer_travel)
    ls = K.led_strip
    MB().box(u0 + ft, v_f + ft * 4, cz0 - ls * 0.3, ud - ft, v_f + ft * 4 + ls, cz0, led_under).obj(
        "living__console_led", coll, F)
    # subwoofer in the bay, soundbar on the top under the TV
    sw, sd, shh = K.subwoofer
    sub = MB().box((ud + u1) / 2 - sw / 2, -pt - sd - (cd - sd) / 2, 0, (ud + u1) / 2 + sw / 2, -pt - (cd - sd) / 2, shh, M["black"])
    sub.cyl((ud + u1) / 2, -pt - sd - (cd - sd) / 2 - ft * 0.2, shh * 0.45, sw * 0.32, ft * 0.5, M["groove"], seg=32, axis="v")
    sub.obj("living__subwoofer", coll, F, bevel=(ft * 0.3, 2))
    bw, bd, bh = K.soundbar
    MB().box(tu - bw / 2, -pt - bd - ft, cz1, tu + bw / 2, -pt - ft, cz1 + bh, M["black"]).obj(
        "living__soundbar", coll, F, bevel=(bh * 0.3, 3), smooth=40)

    # floating marble shelves on the black panel, LED underneath
    sl, sdp, st = K.shelf_size
    for k, z in enumerate(K.shelves, 1):
        cu = mo + mw / 2
        MB().box(cu - sl / 2, -mt - sdp, z - st, cu + sl / 2, -mt, z, M["marble_black"]).obj(
            f"living__shelf_{k}", coll, F, bevel=(st * 0.08, 1))
        MB().box(cu - sl / 2 + st, -mt - sdp + st * 0.5, z - st - ls * 0.3, cu + sl / 2 - st, -mt - sdp + st * 0.5 + ls, z - st,
                 led_shelf).obj(f"living__shelf_{k}__led", coll, F)
    _tv_decor(D, K, M, coll, F, mo, mw, mt, sdp, u0, ud, u1, v_f, cz1, pt)


def _tv_decor(D, K, M, coll, F, mo, mw, mt, sdp, u0, ud, u1, v_f, cz1, pt):
    cu = mo + mw / 2
    z_lo, z_hi = K.shelves
    vh = K.vase_height
    # upper shelf: white ring vase + small plant; lower shelf: books + brass vase
    x, y, _ = F.w(cu - mw * 0.18, -mt - sdp / 2)
    ring = MB().torus(0, 0, 0, vh * 0.26, vh * 0.09, M["ceramic"], seg=40, sides=14, axis="v")
    ring.cyl(0, 0, -vh * 0.37, vh * 0.12, vh * 0.04, M["ceramic"], seg=24)
    ob = ring.obj("living__ring_vase", coll, Frame(x, y, F.rot, z_hi + vh * 0.37), smooth=60)
    x, y, _ = F.w(cu + mw * 0.22, -mt - sdp / 2)
    pc.place_model(ASSETS / "anthurium_botany_01" / "anthurium_botany_01.gltf", "living__shelf_plant", coll, (x, y, z_hi),
                   vh * 0.9, rot=1.2, variant="_b")
    bw, bd, bt = K.book
    x, y, _ = F.w(cu - mw * 0.12, -mt - sdp / 2)
    pc.books("living__shelf_books", coll, x, y, z_lo, [(bw * 0.8, bd * 0.8, bt), (bw * 0.7, bd * 0.75, bt * 0.8)],
             [M["taupe"], M["ceramic"]], rot=F.rot + 0.1)
    x, y, _ = F.w(cu + mw * 0.25, -mt - sdp / 2)
    pc.place_model(ASSETS / "brass_vase_01" / "brass_vase_01.gltf", "living__shelf_brass_vase", coll, (x, y, z_lo),
                   vh * 0.55)
    # console: vase with stems on the left, gold sculpture on books on the right
    x, y, _ = F.w(u0 + (ud - u0) * 0.08, v_f + (-pt - v_f) / 2)
    pc.place_model(ASSETS / "ceramic_vase_03" / "ceramic_vase_03.gltf", "living__console_vase", coll, (x, y, cz1), vh)
    _stems(D, "living__console_stems", coll, x, y, cz1 + vh * 0.85, vh * 1.1)
    x, y, _ = F.w(ud - (ud - u0) * 0.06, v_f + (-pt - v_f) / 2)
    pc.books("living__console_books", coll, x, y, cz1, [(bw, bd, bt), (bw * 0.9, bd * 0.9, bt)], [M["black"], M["taupe"]],
             rot=F.rot)
    sh_ = K.sculpture_height
    sc = MB().torus(0, 0, sh_ * 0.62, sh_ * 0.28, sh_ * 0.05, M["gold"], seg=40, sides=10, axis="v")
    sc.torus(0, 0, sh_ * 0.42, sh_ * 0.22, sh_ * 0.05, M["gold"], seg=40, sides=10, axis="u")
    sc.box(-sh_ * 0.18, -sh_ * 0.12, 0, sh_ * 0.18, sh_ * 0.12, sh_ * 0.14, M["black"])
    sc.cyl(0, 0, sh_ * 0.14, sh_ * 0.03, sh_ * 0.1, M["gold"], seg=10)
    sc.obj("living__sculpture", coll, Frame(x, y, F.rot + 0.3, cz1 + bt * 1.9), smooth=50)
    x, y, _ = F.w(u0 + (ud - u0) * 0.2, v_f + (-pt - v_f) / 2)
    pc.candle("living__console_candle", coll, x, y, cz1, K.candle[0], K.candle[1], M, D.lighting.pendant_kelvin,
              D.lighting.candle_strength)


def _stems(D, name, coll, x, y, z, length):
    """A loose bunch of white flowers on thin stems (vase arrangement)."""
    import random
    rnd = random.Random(3)
    stem = materials.get(D, "stem")
    flower = materials.get(D, "flower_white")
    leaf = materials.get(D, "leaf")
    mb = MB()
    for k in range(9):
        a = rnd.uniform(0, 2 * math.pi)
        tilt = rnd.uniform(0.1, 0.5)
        L = length * rnd.uniform(0.6, 1.0)
        tx, ty = math.cos(a) * math.sin(tilt) * L, math.sin(a) * math.sin(tilt) * L
        tz = math.cos(tilt) * L
        steps = 6
        for i in range(steps):
            t0, t1 = i / steps, (i + 1) / steps
            mb.cyl(tx * t0, ty * t0, tz * t0, length * 0.008, tz / steps, stem, seg=5)
        for j in range(4):
            mb.sphere(tx + rnd.uniform(-1, 1) * length * 0.05, ty + rnd.uniform(-1, 1) * length * 0.05,
                      tz + rnd.uniform(-1, 1) * length * 0.04, length * rnd.uniform(0.035, 0.05), flower, seg=10, rings=6)
        for j in range(2):
            t = rnd.uniform(0.3, 0.7)
            mb.sphere(tx * t, ty * t, tz * t, length * 0.05, leaf, seg=8, rings=4, scale=(1, 0.4, 0.15))
    return mb.obj(name, coll, Frame(x, y, 0, z), smooth=60)


# ---------------------------------------------------------------- sofa
def _sofa(D, K, M, coll, y_e, x_n):
    S = SimpleNamespace(depth=K.sofa_depth, seat_height=K.sofa_seat_height, back_height=K.sofa_back_height,
                        back_thickness=K.sofa_back_thickness, arm_width=K.sofa_arm_width, arm_height=K.sofa_arm_height,
                        plinth_height=K.sofa_plinth_height, seat_cushion=K.sofa_seat_cushion,
                        seat_cushion_width=K.sofa_seat_cushion_width)
    Fm = Frame.on_wall(x_n, y_e, (0, 1))                     # main run: u runs south from the gaming wall
    Lm = x_n - K.sofa_main_start
    pc.sofa_run("living__sofa_main", coll, Fm, Lm, S, M, arm_right=True)
    Fr = Frame.on_wall(x_n, K.sofa_return_end, (-1, 0))     # return: u runs east from its open end
    Lr = K.sofa_return_end - (y_e + S.depth)
    bt = S.back_thickness
    pc.sofa_run("living__sofa_return", coll, Fr, Lr, S, M, arm_left=True, back_extend=(0.0, S.depth - bt * 1.45))
    # pillows leaning on the back cushions
    ps, pt_ = K.pillow
    zc = S.seat_height + ps / 2 - pt_ * 0.3
    vb = -bt * 1.45 - pt_ * 0.45
    for k, (F, u, m, rz) in enumerate(((Fm, bt * 1.45 + ps * 0.6, "taupe", 0.15), (Fm, bt * 1.45 + ps * 1.55, "fabric", -0.1),
                                       (Fm, Lm - S.arm_width - ps * 0.7, "brown", 0.1),
                                       (Fm, Lm - S.arm_width - ps * 1.55, "fabric", -0.12),
                                       (Fr, S.arm_width + ps * 0.7, "taupe", -0.1), (Fr, S.arm_width + ps * 1.6, "brown", 0.12))):
        x, y, _ = F.w(u, vb)
        pc.pillow(f"living__pillow_{k + 1}", coll, x, y, zc, ps, pt_, M[m], rot_z=F.rot + rz, tilt=-0.28)
    tw, tf, tt = K.throw
    pc.throw("living__throw", coll, Fr, S.arm_width * 0.2, S.arm_width * 0.2 + tw * 0.55, -S.depth * 0.2, -S.depth * 0.8,
             S.seat_height + tt, tf * 0.7, tt, M["throw"])


# ---------------------------------------------------------------- tables, ottoman, rug
def _tables(D, K, M, coll, lights):
    rx, ry, rt = K.rug
    pc.rug("living__rug", coll, K.rug_centre[0], K.rug_centre[1], rx, ry, rt, M["rug"])
    d, h, t = K.coffee_large
    cx, cy = K.coffee_large_centre
    pc.round_table("living__coffee_table_large", coll, cx, cy, d, h, t, M["marble_black"], M["black"], base="drum",
                   band_mat=M["gold"])
    d2, h2, t2 = K.coffee_small
    sx, sy = K.coffee_small_centre
    pc.round_table("living__coffee_table_small", coll, sx, sy, d2, h2, t2, M["console"], M["gold"], base="pedestal")
    ow, od, oh = K.ottoman
    ox, oy = K.ottoman_centre
    pc.soft_box("living__ottoman", coll, Frame(ox, oy, 0.08), -ow / 2, -od / 2, 0, ow / 2, od / 2, oh, M["fabric"],
                round_=oh * 0.25, segs=5)
    pc.seat_marker("living__ottoman__seat_1", coll, Frame(ox, oy, 0.08), 0, 0, oh, kind="ottoman")
    # coffee-table decor: books, a tray with a candle, greenery in a glass vase
    bw, bd, bt = K.book
    pc.books("living__table_books", coll, cx - d * 0.18, cy - d * 0.05, h, [(bw, bd, bt), (bw * 0.85, bd * 0.9, bt * 1.2)],
             [M["ceramic"], M["black"]], rot=0.25)
    tray = MB().disc(0, 0, 0, t * 0.25, d * 0.2, M["black"]).torus(0, 0, t * 0.4, d * 0.2, t * 0.15, M["gold"], seg=48, sides=8)
    tray.obj("living__tray", coll, Frame(cx + d * 0.17, cy + d * 0.1, 0, h), smooth=40)
    pc.candle("living__candle", coll, cx + d * 0.22, cy + d * 0.13, h + t * 0.25, K.candle[0], K.candle[1], M,
              D.lighting.pendant_kelvin, D.lighting.candle_strength)
    pc.place_model(ASSETS / "ceramic_vase_04" / "ceramic_vase_04.gltf", "living__table_vase", coll,
                   (cx + d * 0.08, cy + d * 0.22, h), K.vase_height * 0.7)


# ---------------------------------------------------------------- ceiling
def _ceiling(D, K, M, coll, lights, room):
    li = D.lighting
    cx, cy = K.chandelier_centre
    pc.chandelier_ring("living__chandelier", coll, lights, cx, cy, room.ceiling, K.chandelier_ring_height, K.chandelier, M,
                       li.chandelier_kelvin, li.chandelier_power, li.chandelier_bulb_strength)
    for k, (fx, fy) in enumerate(K.fan_centres, 1):
        pc.ceiling_fan(f"living__fan_{k}", coll, fx, fy, room.ceiling, K.fan_blade_height, K.fan_diameter, K.fan, M,
                       phase=math.radians(20 + 35 * k))


# ---------------------------------------------------------------- gaming wall
def _gaming_wall(D, K, M, coll, x_n, y_e, y_gw1):
    """Mouldings, the framed print and the AC grille. Distances along the wall
    are measured from the east wall face (y_e)."""
    def F_at(d):
        return Frame.on_wall(x_n, y_e + d, (-1, 0))

    mw, mp = K.moulding
    for k, (d0, z0, d1, z1) in enumerate(K.moulding_frames, 1):
        F = F_at(0)
        # facing the wall, +u runs east: distance d from the east wall is u = -d
        mb = MB()
        u0, u1 = -d1, -d0
        mb.box(u0, -mp, z0, u1, 0, z0 + mw, M["wall"]).box(u0, -mp, z1 - mw, u1, 0, z1, M["wall"])
        mb.box(u0, -mp, z0, u0 + mw, 0, z1, M["wall"]).box(u1 - mw, -mp, z0, u1, 0, z1, M["wall"])
        mb.obj(f"living__moulding_{k}", coll, F, bevel=(mp * 0.4, 2))
    aw, ah = K.art_size
    ad, az = K.art_centre
    fw, fd = K.art_frame
    img = art.image("living_art", art.abstract(1200, 760, seed=5))
    pc.framed_art("living__art", coll, F_at(ad), 0, az, aw, ah, fd, fw, M["black"], art.canvas_material("living_art", img))
    gl, gh, gd = K.ac_grille
    gc, gz = K.ac_grille_at
    mb = MB().box(-gl / 2, -gd, gz - gh / 2, gl / 2, 0, gz + gh / 2, M["ceramic"])
    n = 6
    for k in range(n):
        z = gz - gh / 2 + gh * (k + 0.5) / n
        mb.box(-gl / 2 + gd, -gd - 0.001, z - gh * 0.04, gl / 2 - gd, -gd * 0.2, z + gh * 0.04, M["groove"])
    mb.obj("living__ac_grille", coll, F_at(gc))


# ---------------------------------------------------------------- curtains
def _curtains(D, K, M, coll, y_e):
    w6 = D.opening["W6"]
    ov = K.curtain_overhang
    x_n_end = max(w6.a0, w6.a1) + ov
    F = Frame.on_wall(x_n_end, y_e, (0, 1))                  # u runs south along the east wall
    L = abs(w6.a1 - w6.a0) + ov * 2
    pc.curtains("living__curtains", coll, F, 0, L, K.curtain_rod_height, K.curtain_hem, K.curtain, M, sheer=True)
