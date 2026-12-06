"""Master bedroom: furniture, decor and lights (Phase 2, room 2).

Approved layout (docs/ASSUMPTIONS.md §F): bed against the toilet wall (south),
armchairs by the window W2. From source/references/master_bedroom/: a feature
wall of cream panels, fluted strips with LED lines and floral marble side
panels; a wide channel-tufted headboard; cream lacquer nightstands under
stacked milky pendants; a boucle bench and a greige rug; two boucle armchairs
in walnut frames with a round side table by the window; oval gold mirrors over
a lit floating ledge; a split AC; a wooden-bladed fan with a light; linear slot
lights; sheer and drape curtains; a landscape print (the couple portrait of the
references becomes a landscape, owner's rule).

Every size is in [furniture.master]. Called by build.py: build(D, coll, lights)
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
    K = D.furniture("master")
    room = D.room["master"]
    li = D.lighting
    M = {k: materials.get(D, f) for k, f in {
        "floral": "marble_floral", "panel": "lacquer_cream", "flute": "lacquer_cream", "head": "fabric_greige",
        "plinth": "black_matte", "sheet": "linen_white", "duvet": "linen_white", "runner": "velvet_brown",
        "euro": "fabric_sage", "cushion_a": "fabric_taupe", "cushion_b": "linen_white", "accent": "velvet_rust",
        "lacquer": "lacquer_cream", "interior": "cabinet_interior", "gold": "gold", "fabric": "boucle_cream",
        "legs": "wood_walnut", "wood": "wood_walnut", "rug": "rug_greige", "mirror": "mirror", "white": "ceramic_white",
        "milk": "glass_milk", "black": "black_matte", "blade": "wood_blade", "sheer": "linen_sheer", "drape": "linen_drape",
        "rod": "gold", "wax": "wax", "marble": "marble_console", "ceramic": "ceramic_white",
    }.items()}
    M["groove"] = materials.simple("groove_shadow", (0.02, 0.018, 0.015), 0.6)
    led = materials.emission(D, "master_strip", li.kelvin, li.shelf_led_power_per_m / D.furniture("living").led_strip)

    x0 = D.wall["mtoilet_N"].rect[2]          # south wall face (headboard wall)
    x1 = D.wall["alcove_S"].rect[0]           # north wall face (D1)
    y0 = D.wall["master_E"].rect[3]           # east wall face (D2)
    y1 = D.wall["W_master"].rect[1]           # west wall face (W2)
    z_under = room.ceiling - room.cove.drop
    Fh = Frame.on_wall(x0, y0, (1, 0))        # headboard wall: u = y - y0, front toward +x
    ub = K.bed_axis - y0

    _feature_wall(D, K, M, coll, Fh, ub, y1 - y0, z_under, led)
    _bed_group(D, K, M, coll, lights, Fh, ub, x0)
    _window_corner(D, K, M, coll, x0, x1, y1)
    _east_wall(D, K, M, coll, y0, led)
    _ceiling(D, K, M, coll, lights, room)
    _dresser(D, K, M, coll, x1, li)

    for k, (px, py) in enumerate(shell.band_centreline(D, room), 1):
        fu.downlight(f"master__downlight_{k}", px, py, z_under, D, coll, lights)
    shell.portals(D, lights, ["W2"])


# ---------------------------------------------------------------- feature wall
def _feature_wall(D, K, M, coll, F, ub, width, z_top, led):
    t, c, fl = K.hw_panel_t, K.hw_centre, K.hw_fluted
    a, b = ub - c / 2, ub + c / 2                       # cream panels
    MB().box(0, -t, 0, a - fl, 0, z_top, M["floral"]).box(b + fl, -t, 0, width, 0, z_top, M["floral"]).obj(
        "master__wall_marble", coll, F)
    g = K.hw_flute * 0.3
    MB().box(a, -t, 0, ub - g / 2, 0, z_top, M["panel"]).box(ub + g / 2, -t, 0, b, 0, z_top, M["panel"]).box(
        ub - g / 2, -t * 0.4, 0, ub + g / 2, 0, z_top, M["groove"]).obj("master__wall_panels", coll, F)
    for k, (u0, u1) in enumerate(((a - fl, a), (b, b + fl)), 1):
        pc.fluted_panel(f"master__wall_fluted_{k}", coll, F, u0, u1, 0, z_top, K.hw_flute, M["flute"], backer=M["groove"])
    ls = D.furniture("living").led_strip
    for k, u in enumerate((a - fl, b + fl), 1):         # LED lines between the marble and the fluting
        MB().box(u - ls / 2, -t - ls, 0, u + ls / 2, -t, z_top, led).obj(f"master__wall_led_{k}", coll, F)


# ---------------------------------------------------------------- bed, nightstands, bench, rug
def _bed_group(D, K, M, coll, lights, F, ub, x0):
    od = K.headboard_outer[3]
    idp = K.headboard_inner[3]
    pc.channel_headboard("master__headboard", coll, F.sub(0, -K.hw_panel_t), ub, K.headboard_outer, K.headboard_inner,
                         K.headboard_channels, M)
    v_head = -K.hw_panel_t - od - idp
    B = K.bed
    pc.bed("master__bed", coll, F, ub, v_head, B, M)
    # light glow under the bed base (floating look in the references)
    li = D.lighting
    ls = D.furniture("living").led_strip
    led_u = materials.emission(D, "master_under_bed", li.kelvin, li.console_led_power_per_m / ls)
    MB().box(ub - B.width / 2 + B.plinth * 1.2, v_head - B.length + B.plinth * 1.1, B.plinth * 0.3,
             ub + B.width / 2 - B.plinth * 1.2, v_head - B.length + B.plinth * 1.1 + ls, B.plinth * 0.3 + ls * 0.3, led_u).obj(
        "master__bed_led", coll, F)
    N = K.nightstand
    v_ns = -K.hw_panel_t - od
    vh = K.vase_height
    for k, s in enumerate((-1, 1), 1):
        u = ub + s * K.nightstand_offset
        pc.nightstand(f"master__nightstand_{k}", coll, F.sub(0, v_ns), u, N, M, K.drawer_travel)
        x, y, _ = F.w(u, v_ns - N.size[1] * 0.45)
        z = N.size[2]
        if k == 1:
            pc.place_model(ASSETS / "calathea_orbifolia_01" / "calathea_orbifolia_01.gltf", f"master__ns_plant_{k}", coll,
                           (x, y, z), vh * 1.3, rot=0.5, variant="_b")
        else:
            pc.place_model(ASSETS / "ceramic_vase_01" / "ceramic_vase_01.gltf", f"master__ns_vase_{k}", coll, (x, y, z), vh * 0.8)
        x, y, _ = F.w(u + s * N.size[0] * 0.25, v_ns - N.size[1] * 0.7)
        pc.candle(f"master__ns_candle_{k}", coll, x, y, z, D.furniture("living").candle[0], D.furniture("living").candle[1], M,
                  li.pendant_kelvin, li.candle_strength)
        px, py, _ = F.w(u, -K.pendant_from_wall)
        pc.pendant_stack(f"master__pendant_{k}", coll, lights, px, py, D.room["master"].ceiling - D.room["master"].cove.drop,
                         K.pendant_bottom, K.pendant, M, li.pendant_kelvin, li.bedside_pendant_power)
    bw, bd, bh = K.bench
    v_b = v_head - B.length - K.bench_gap - bd / 2
    pc.bench("master__bench", coll, F, ub, v_b, K.bench, K.bench_leg, M)
    # tray on the bench: vase with white flowers, a candle, a bowl
    tx, ty, _ = F.w(ub - bw * 0.12, v_b)
    tray = MB().box(-bw * 0.17, -bd * 0.22, 0, bw * 0.17, bd * 0.22, ls * 2, M["black"])
    tray.box(-bw * 0.17, -bd * 0.22, ls * 2, bw * 0.17, -bd * 0.2, ls * 5, M["black"]).box(-bw * 0.17, bd * 0.2, ls * 2, bw * 0.17,
                                                                                          bd * 0.22, ls * 5, M["black"])
    tray.obj("master__tray", coll, Frame(tx, ty, F.rot, bh), bevel=(ls * 0.3, 1))
    pc.place_model(ASSETS / "ceramic_vase_04" / "ceramic_vase_04.gltf", "master__tray_vase", coll, (tx - 0.12, ty - 0.05, bh + ls * 2),
                   vh * 0.6)
    pc.candle("master__tray_candle", coll, tx + 0.1, ty + 0.02, bh + ls * 2, D.furniture("living").candle[0] * 0.8,
              D.furniture("living").candle[1] * 0.6, M, li.pendant_kelvin, li.candle_strength)
    rx, ry, rt = K.rug
    pc.rug("master__rug", coll, K.rug_centre_x, K.bed_axis, rx, ry, rt, M["rug"])


# ---------------------------------------------------------------- window corner
def _window_corner(D, K, M, coll, x0, x1, y1):
    A = K.armchair
    for k, (cx, cy, deg) in enumerate(K.armchairs, 1):
        a = math.radians(deg)
        pc.armchair(f"master__armchair_{k}", coll, Frame.on_wall(cx, cy, (math.cos(a), math.sin(a))), A, M)
    d, h, t = K.side_table
    sx, sy = K.side_table_centre
    pc.round_table("master__side_table", coll, sx, sy, d, h, t, M["marble"], M["gold"], base="drum")
    pc.place_model(ASSETS / "potted_plant_04" / "potted_plant_04.gltf", "master__table_plant", coll, (sx, sy, h),
                   K.vase_height * 1.2)
    # curtains on W2 (west wall): u runs north along the wall from the south end of the rod
    w2 = D.opening["W2"]
    ov = K.curtain_overhang
    xa = min(w2.a0, w2.a1) - ov
    F = Frame.on_wall(xa, y1, (0, -1))                       # facing the west wall from inside, +u = north (+x)
    pc.curtains("master__curtains", coll, F, 0, abs(w2.a1 - w2.a0) + ov * 2, K.curtain_rod_height, K.curtain_hem,
                D.furniture("living").curtain, M, sheer=True)
    # landscape print north of the window
    aw, ah = K.art
    ax, az = K.art_at
    fw, fd, mount = K.art_frame
    img = art.image("master_art", art.misty_hills(600, 820, seed=12))
    pc.framed_art("master__art", coll, Frame.on_wall(ax, y1, (0, -1)), 0, az, aw, ah, fd, fw, M["black"],
                  art.canvas_material("master_art", img), mat_board=M["white"], mount=mount)


# ---------------------------------------------------------------- east wall
def _east_wall(D, K, M, coll, y0, led):
    L, dp, t, zt = K.ledge
    xc = K.ledge_centre_x
    F = Frame.on_wall(xc, y0, (0, 1))                        # facing the east wall, +u = south (-x)
    pc.ledge("master__ledge", coll, F, -L / 2, L / 2, zt, dp, t, M["lacquer"], led, D.furniture("living").led_strip)
    mw, mh, mf, md = K.mirror
    for k, s in enumerate((-1, 1), 1):
        pc.oval_mirror(f"master__mirror_{k}", coll, F, s * K.mirror_spacing / 2, K.mirror_centre_z, mw, mh, mf, md, M["gold"],
                       M["mirror"])
    vh = K.vase_height
    for k, (u, model, hh, var) in enumerate(((-L * 0.36, "potted_plant_02", vh * 1.6, None), (L * 0.05, "ceramic_vase_02", vh * 0.9, None),
                                            (L * 0.38, "brass_vase_02", vh * 0.7, None)), 1):
        x, y, _ = F.w(u, -dp * 0.5)
        pc.place_model(ASSETS / model / f"{model}.gltf", f"master__ledge_decor_{k}", coll, (x, y, zt), hh, variant=var)
    acx, acz = K.ac_at
    pc.split_ac("master__ac", coll, Frame.on_wall(acx, y0, (0, 1)), 0, acz, K.ac, M)


# ---------------------------------------------------------------- ceiling
def _ceiling(D, K, M, coll, lights, room):
    li = D.lighting
    fx, fy = K.fan_centre
    F_ = D.furniture("living").fan
    pc.ceiling_fan("master__fan", coll, fx, fy, room.ceiling, K.fan_blade_height, K.fan_diameter, F_, M, phase=0.6)
    pc.fan_light("master__fan_light", coll, fx, fy, K.fan_blade_height - F_.motor_h * 0.5, F_.motor_d * 0.8, M,
                 li.kelvin, li.fan_light_strength)
    slot_led = materials.emission(D, "slot", li.kelvin, li.slot_led_strength)
    for k, (ax, ay, bx, by) in enumerate(K.slots, 1):
        pc.slot_light(f"master__slot_{k}", coll, ax, ay, bx, by, room.ceiling, K.slot_width, M, slot_led, 6)


# ---------------------------------------------------------------- dresser (north wall)
def _dresser(D, K, M, coll, x1, li):
    F = Frame.on_wall(x1, K.dresser_centre_y, (-1, 0))
    pc.dresser("master__dresser", coll, F, 0, K.dresser, M, K.drawer_travel)
    h = K.dresser.size[2]
    dp = K.dresser.size[1]
    for k, (u, model, hh) in enumerate(((-0.35, "brass_vase_01", K.vase_height), (0.4, "ceramic_vase_03", K.vase_height * 1.2)), 1):
        x, y, _ = F.w(u, -dp * 0.5)
        pc.place_model(ASSETS / model / f"{model}.gltf", f"master__dresser_decor_{k}", coll, (x, y, h), hh)
    x, y, _ = F.w(0.05, -dp * 0.5)
    pc.candle("master__dresser_candle", coll, x, y, h, D.furniture("living").candle[0], D.furniture("living").candle[1], M,
              li.pendant_kelvin, li.candle_strength)
