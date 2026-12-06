"""Guest bedroom: furniture, decor and lights (Phase 2, room 7).

Approved layout (docs/ASSUMPTIONS.md §F, as in the web walkthrough): bed on the
west wall, TV on the gaming-room (east) wall, dressing table between D9 and D10
with its stool tucked in, armchairs by the window W1. From
source/references/guest_bedroom/: a rust-marble TV wall with gold edges and LED,
a floating cream TV unit, a cream panelled wardrobe with round gold handles,
open lit shelves, two arched LED mirrors over a floating dressing table, a
fluted bed wall with warm marble panels, a channel headboard, globe pendants, a
bench, a rug, a fan with a light, sheer and drape curtains.

Every size is in [furniture.guest]. Called by build.py: build(D, coll, lights)
"""
from __future__ import annotations

import math
import pathlib

import art
import furniture as fu
import materials
import pieces as pc
import shell
from pieces import MB, Frame

ASSETS = pathlib.Path(__file__).resolve().parents[2] / "assets" / "models"


def build(D, coll, lights):
    K = D.furniture("guest")
    room = D.room["guest"]
    li = D.lighting
    M = {k: materials.get(D, f) for k, f in {
        "rust": "marble_rust_wall", "floral": "marble_floral", "flute": "lacquer_cream", "head": "fabric_greige",
        "plinth": "black_matte", "sheet": "linen_white", "duvet": "linen_white", "runner": "velvet_rust",
        "euro": "fabric_taupe", "cushion_a": "linen_white", "cushion_b": "fabric_taupe", "accent": "velvet_rust",
        "lacquer": "lacquer_cream", "interior": "cabinet_interior", "gold": "gold", "fabric": "boucle_cream",
        "legs": "wood_walnut", "wood": "wood_walnut", "rug": "rug_greige", "mirror": "mirror", "white": "ceramic_white",
        "milk": "glass_milk", "black": "black_matte", "blade": "wood_blade", "sheer": "linen_sheer", "drape": "linen_drape",
        "rod": "gold", "wax": "wax", "marble": "marble_console", "ceramic": "ceramic_white", "walnut": "walnut",
        "towel": "linen_white", "c2": "cloth_beige", "tan": "leather_tan", "cream": "leather_cream",
    }.items()}
    M["groove"] = materials.simple("groove_shadow", (0.02, 0.018, 0.015), 0.6)
    ls = D.furniture("living").led_strip
    led = materials.emission(D, "guest_strip", li.kelvin, li.shelf_led_power_per_m / ls)

    x0 = D.wall["guest_S"].rect[2]            # south wall face (D9, D10)
    x1 = D.wall["guest_N"].rect[0]            # north wall face (W1)
    y0 = D.wall["guest_E"].rect[3]            # TV wall face
    y1 = D.wall["guest_W"].rect[1]            # bed wall face
    z_under = room.ceiling - room.cove.drop
    Fb = Frame.on_wall(x0, y1, (0, -1))       # bed wall: u = x - 62'-9"
    Ft = Frame.on_wall(x1, y0, (0, 1))        # TV wall: u = 75'-5" - x
    ub = K.bed_axis - x0

    _bed_wall(D, K, M, coll, lights, Fb, ub, x1 - x0, z_under, led)
    _tv_wall(D, K, M, coll, Ft, x1 - K.bed_axis, z_under, led)
    _dressing(D, K, M, coll, x0, led)
    _window(D, K, M, coll, x1)
    fx, fy = K.fan_centre
    F_ = D.furniture("living").fan
    pc.ceiling_fan("guest__fan", coll, fx, fy, room.ceiling, K.fan_blade_height, K.fan_diameter, F_, M, phase=1.1)
    pc.fan_light("guest__fan_light", coll, fx, fy, K.fan_blade_height - F_.motor_h * 0.5, F_.motor_d * 0.8, M, li.kelvin,
                 li.fan_light_strength)
    for k, (px, py) in enumerate(shell.band_centreline(D, room), 1):
        fu.downlight(f"guest__downlight_{k}", px, py, z_under, D, coll, lights)
    shell.portals(D, lights, ["W1"])


def _bed_wall(D, K, M, coll, lights, F, ub, width, z_top, led):
    t, c, mw = K.hw_t, K.hw_fluted_centre, K.hw_marble
    a, b = ub - c / 2, ub + c / 2
    pc.fluted_panel("guest__wall_fluted_centre", coll, F, a, b, 0, z_top, K.flute, M["flute"], backer=M["groove"])
    MB().box(a - mw, -t, 0, a, 0, z_top, M["floral"]).box(b, -t, 0, b + mw, 0, z_top, M["floral"]).obj("guest__wall_marble", coll, F)
    pc.fluted_panel("guest__wall_fluted_L", coll, F, 0, a - mw, 0, z_top, K.flute, M["flute"], backer=M["groove"])
    pc.fluted_panel("guest__wall_fluted_R", coll, F, b + mw, width, 0, z_top, K.flute, M["flute"], backer=M["groove"])
    ls = D.furniture("living").led_strip
    for k, u in enumerate((a - mw, a, b, b + mw), 1):
        MB().box(u - ls / 2, -t - ls, 0, u + ls / 2, -t, z_top, led).obj(f"guest__wall_led_{k}", coll, F)
    od, idp = K.headboard_outer[3], K.headboard_inner[3]
    pc.channel_headboard("guest__headboard", coll, F.sub(0, -t * 1.5), ub, K.headboard_outer, K.headboard_inner,
                         K.headboard_channels, M)
    v_head = -t * 1.5 - od - idp
    pc.bed("guest__bed", coll, F, ub, v_head, K.bed, M)
    N = K.nightstand
    li = D.lighting
    v_ns = -t * 1.5
    for k, s in enumerate((-1, 1), 1):
        u = ub + s * K.nightstand_offset
        pc.nightstand(f"guest__nightstand_{k}", coll, F.sub(0, v_ns), u, N, M, K.drawer_travel)
        x, y, _ = F.w(u, v_ns - N.size[1] * 0.45)
        model = "ceramic_vase_02" if k == 1 else "potted_plant_04"
        pc.place_model(ASSETS / model / f"{model}.gltf", f"guest__ns_decor_{k}", coll, (x, y, N.size[2]), K.vase_height)
        px, py, _ = F.w(u, -K.pendant_from_wall)
        pc.pendant_stack(f"guest__pendant_{k}", coll, lights, px, py, z_top, K.pendant_bottom, K.pendant, M, li.pendant_kelvin,
                         li.bedside_pendant_power)
    bw, bd, bh = K.bench
    v_b = v_head - K.bed.length - K.bench_gap - bd / 2
    pc.bench("guest__bench", coll, F, ub, v_b, K.bench, K.bench_leg, M)
    rx, ry, rt = K.rug
    pc.rug("guest__rug", coll, K.bed_axis, K.rug_centre_y, rx, ry, rt, M["rug"])


def _tv_wall(D, K, M, coll, F, u_axis, z_top, led):
    li = D.lighting
    ls = D.furniture("living").led_strip
    m0, m1 = K.tv_marble
    t = K.hw_t
    MB().box(m0, -t, 0, m1, 0, z_top, M["rust"]).obj("guest__tv_marble", coll, F)
    MB().box(m0 - ls * 2, -t * 1.2, 0, m0, 0, z_top, M["gold"]).box(m1, -t * 1.2, 0, m1 + ls * 2, 0, z_top, M["gold"]).obj(
        "guest__tv_gold", coll, F)
    MB().box(m0 + t, -t - ls, z_top - ls * 3, m1 - t, -t, z_top - ls * 2, led).obj("guest__tv_led_top", coll, F)
    for k, u in enumerate((m0 + ls, m1 - ls), 1):
        MB().box(u - ls / 2, -t - ls, 0, u + ls / 2, -t, z_top, led).obj(f"guest__tv_led_{k}", coll, F)
    tw, th, td = K.tv_size
    img = art.image("guest_tv", art.mountain(1280, 720, seed=9))
    pc.tv("guest__tv", coll, F.sub(0, -t), u_axis, K.tv_centre_z, tw, th, td, M,
          art.screen_material("guest_tv", img, li.tv_strength * 0.6, li.screen_kelvin), D.furniture("living").tv_bezel)
    cl, cd, cz0, cz1 = K.console
    ft, gap = D.furniture("living").front_thickness, D.furniture("living").front_gap
    u0, u1 = u_axis - cl / 2, u_axis + cl / 2
    v_f = -t - cd
    MB().box(u0, v_f + ft, cz0, u1, -t, cz1, M["interior"]).box(u0, v_f, cz1 - ft, u1, -t, cz1, M["lacquer"]).obj(
        "guest__console_body", coll, F, bevel=(ft * 0.2, 1))
    n = K.console_drawers
    dw = cl / n
    for k in range(n):
        a, b = u0 + k * dw + gap / 2, u0 + (k + 1) * dw - gap / 2
        pc.drawer(f"guest__console__drawer_{k + 1}", coll, F, a, b, cz0 + gap / 2, cz1 - ft - gap / 2, v_f, cd * 0.8, ft,
                  M["lacquer"], M["interior"], K.drawer_travel, pull=(M["gold"], (b - a) * 0.3, gap * 4, gap * 4))
    MB().box(u0 + ft, v_f + ft * 3, cz0 - ls * 0.3, u1 - ft, v_f + ft * 3 + ls, cz0, led).obj("guest__console_led", coll, F)
    x, y, _ = F.w(u0 + cl * 0.1, v_f + cd * 0.5)
    pc.place_model(ASSETS / "brass_vase_02" / "brass_vase_02.gltf", "guest__console_vase", coll, (x, y, cz1), K.vase_height)
    # wardrobe in the window corner: two panelled doors with round gold handles, clothes inside
    w0, w1, wd, wh = K.wardrobe
    mwid, mproj, minset = K.wardrobe_moulding
    rd, rb = K.wardrobe_ring
    MB().box(w0 + ft, -ft, 0, w1 - ft, 0, wh, M["interior"]).box(w0, -wd, wh - ft, w1, 0, wh, M["lacquer"]).box(
        w0, -wd, 0, w0 + ft, 0, wh, M["lacquer"]).box(w1 - ft, -wd, 0, w1, 0, wh, M["lacquer"]).obj("guest__wardrobe_carcass", coll, F)
    G = D.furniture("closet").wardrobe.garment
    pc.garments("guest__wardrobe_clothes", coll, F, w0 + ft, w1 - ft, -wd * 0.5, wh * 0.82, G,
                [M["sheet"], M["c2"], M["black"], M["euro"]], seed=77)
    half = (w1 - w0) / 2
    for k in range(2):
        a, b = w0 + k * half + gap / 2, w0 + (k + 1) * half - gap / 2
        hinge_left = k == 0

        def deco(mb, a=a, b=b, hinge_left=hinge_left):
            for (za, zb) in ((minset, wh * 0.62), (wh * 0.62 + minset, wh - ft - minset)):
                ua, ub_ = a + minset, b - minset
                vv = -wd - ft
                mb.box(ua, vv - mproj, za, ub_, vv, za + mwid, M["lacquer"]).box(ua, vv - mproj, zb - mwid, ub_, vv, zb, M["lacquer"])
                mb.box(ua, vv - mproj, za, ua + mwid, vv, zb, M["lacquer"]).box(ub_ - mwid, vv - mproj, za, ub_, vv, zb, M["lacquer"])
            hu = b - rd * 0.5 if hinge_left else a + rd * 0.5
            mb.torus(hu, -wd - ft - rb * 2, wh * 0.48, rd / 2, rb / 2, M["gold"], seg=32, sides=8, axis="v")
        pc.hinged_leaf(f"guest__wardrobe__door_{k + 1}", coll, F, a, b, gap, wh - ft - gap, -wd - ft, ft, M["lacquer"],
                       hinge_left, D.furniture("closet").wardrobe.swing_deg, extra=deco)
    # open lit shelves by D9
    s0, s1 = K.shelves_u
    S = K.shelves
    tops = pc.open_shelves("guest__shelves", coll, F, s0, s1, S.depth, S.bottom, S.top, S.count, S.t, M, led, ls)
    for k, z in enumerate(tops):
        x, y, _ = F.w((s0 + s1) / 2, -S.depth * 0.5)
        if k % 3 == 0:
            pc.books(f"guest__shelf_books_{k}", coll, x, y, z, [(0.24, 0.17, 0.03), (0.22, 0.16, 0.035)], [M["black"], M["ceramic"]],
                     rot=F.rot)
        elif k % 3 == 1:
            pc.place_model(ASSETS / "ceramic_vase_01" / "ceramic_vase_01.gltf", f"guest__shelf_vase_{k}", coll, (x, y, z),
                           K.vase_height * 0.8)
        else:
            pc.place_model(ASSETS / "fern_02" / "fern_02.gltf", f"guest__shelf_plant_{k}", coll, (x, y, z), K.vase_height * 1.3,
                           variant="_b")


def _dressing(D, K, M, coll, x0, led):
    """Floating dressing table on the south wall, two arched LED mirrors, the stool tucked in."""
    F = Frame.on_wall(x0, K.dresser_y, (1, 0))          # u = y - dresser_y
    w, d, h, ap = K.dresser
    ft, gap = D.furniture("living").front_thickness, D.furniture("living").front_gap
    MB().box(-w / 2, -d, h - ft, w / 2, 0, h, M["lacquer"]).box(-w / 2, -d + ft, h - ap, w / 2, 0, h - ft, M["interior"]).obj(
        "guest__dresser", coll, F, bevel=(ft * 0.2, 1))
    for k in range(2):
        a, b = -w / 2 + k * w / 2 + gap / 2, -w / 2 + (k + 1) * w / 2 - gap / 2
        pc.drawer(f"guest__dresser__drawer_{k + 1}", coll, F, a, b, h - ap + gap, h - ft - gap, -d, d * 0.8, ft, M["lacquer"],
                  M["interior"], K.drawer_travel, pull=(M["gold"], (b - a) * 0.25, gap * 4, gap * 4))
    ls = D.furniture("living").led_strip
    MB().box(-w / 2 + ft, -d + ft * 3, h - ap - ls * 0.3, w / 2 - ft, -d + ft * 3 + ls, h - ap, led).obj("guest__dresser_led", coll, F)
    mw, mh, mz, sp = K.arch_mirror
    for k, s in enumerate((-1, 1), 1):
        uc = s * sp / 2
        prof = [(uc - mw / 2, mz - mh / 2), (uc + mw / 2, mz - mh / 2)]
        r = mw / 2
        for i in range(17):
            a = math.pi * i / 16
            prof.append((uc + r * math.cos(a), mz + mh / 2 - r + r * math.sin(a)))
        MB().prism(prof, "u", -0.03, -0.012, M["mirror"]).obj(f"guest__arch_mirror_{k}", coll, F)
        halo = 0.03
        prof2 = [(uc - mw / 2 - halo, mz - mh / 2 - halo), (uc + mw / 2 + halo, mz - mh / 2 - halo)]
        for i in range(17):
            a = math.pi * i / 16
            prof2.append((uc + (r + halo) * math.cos(a), mz + mh / 2 - r + (r + halo) * math.sin(a)))
        MB().prism(prof2, "u", -0.012, -0.006, led).obj(f"guest__arch_mirror_{k}__halo", coll, F)
    sd, sh = K.stool
    x, y, _ = F.w(0, -d * 0.45)
    MB().cyl(x, y, 0, sd / 2, sh, M["fabric"], seg=40).obj("guest__stool", coll, bevel=(sh * 0.25, 5), smooth=50)
    pc.seat_marker("guest__stool__seat_1", coll, Frame(x, y, F.rot), 0, 0, sh, kind="stool")
    x, y, _ = F.w(-w * 0.35, -d * 0.5)
    pc.place_model(ASSETS / "brass_vase_01" / "brass_vase_01.gltf", "guest__dresser_vase", coll, (x, y, h), K.vase_height * 0.8)
    x, y, _ = F.w(w * 0.35, -d * 0.5)
    pc.place_model(ASSETS / "potted_plant_04" / "potted_plant_04.gltf", "guest__dresser_plant", coll, (x, y, h), K.vase_height * 0.9)


def _window(D, K, M, coll, x1):
    A = K.armchair
    for k, (cx, cy, deg) in enumerate(K.armchairs, 1):
        a = math.radians(deg)
        pc.armchair(f"guest__armchair_{k}", coll, Frame.on_wall(cx, cy, (math.cos(a), math.sin(a))), A, M)
    d, h, t = K.side_table
    sx, sy = K.side_table_centre
    pc.round_table("guest__side_table", coll, sx, sy, d, h, t, M["marble"], M["gold"], base="pedestal")
    pc.place_model(ASSETS / "ceramic_vase_04" / "ceramic_vase_04.gltf", "guest__table_vase", coll, (sx, sy, h), K.vase_height * 0.8)
    w1 = D.opening["W1"]
    ov = K.curtain_overhang
    ya = max(w1.a0, w1.a1) + ov
    F = Frame.on_wall(x1, ya, (-1, 0))       # facing the north wall: u runs east (-y)
    pc.curtains("guest__curtains", coll, F, 0, abs(w1.a1 - w1.a0) + ov * 2, K.curtain_rod_height, K.curtain_hem,
                D.furniture("living").curtain, M, sheer=True)
