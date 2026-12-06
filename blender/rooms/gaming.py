"""Gaming room: furniture, decor and lights (Phase 2, room 9).

Approved layout (docs/ASSUMPTIONS.md §F, as in the web walkthrough): TV on the
long inner (west) wall, the desk with the RGB setup on the east wall near the
balcony slider D11. From source/references/gaming_room/: a fabric acoustic
panel with a diagonal strip behind the TV, a floating console with LED, a lit
oak shelf tower, a white desk on navy drawer pedestals with a wide monitor and
an RGB tower, floating lit shelves, a gaming chair, a navy bean bag, a rug, a
black fan, linear ceiling lights. The superhero posters become generic neon art.

Every size is in [furniture.gaming]. Called by build.py: build(D, coll, lights)
"""
from __future__ import annotations

import math
import pathlib

import bpy

import art
import furniture as fu
import materials
import pieces as pc
from pieces import MB, Frame

ASSETS = pathlib.Path(__file__).resolve().parents[2] / "assets" / "models"


def rgb_emission(name, rgb, strength):
    m = bpy.data.materials.get(f"MAT_{name}")
    if m is not None:
        return m
    m = bpy.data.materials.new(f"MAT_{name}")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes.get("Principled BSDF"))
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*rgb, 1)
    em.inputs["Strength"].default_value = strength
    nt.links.new(em.outputs["Emission"], nt.nodes.get("Material Output").inputs["Surface"])
    return m


def build(D, coll, lights):
    K = D.furniture("gaming")
    room = D.room["gaming"]
    li = D.lighting
    M = {k: materials.get(D, f) for k, f in {
        "acoustic": "acoustic", "taupe": "fabric_taupe", "oak": "oak", "white": "ceramic_white", "navy": "navy",
        "navy_fabric": "navy_fabric", "black": "black_matte", "steel": "steel", "glass": "glass_clear", "interior": "cabinet_interior",
        "rug": "rug_greige", "blade": "black_matte", "gold": "gold", "ceramic": "ceramic_white", "wax": "wax",
    }.items()}
    M["groove"] = materials.simple("groove_shadow", (0.02, 0.018, 0.015), 0.6)
    ls = D.furniture("living").led_strip
    led = materials.emission(D, "gaming_strip", li.kelvin, li.shelf_led_power_per_m / ls)
    rgb_c = rgb_emission("rgb_cyan", (0.1, 0.8, 1.0), 12.0)
    rgb_m = rgb_emission("rgb_magenta", (1.0, 0.15, 0.7), 12.0)

    x0 = D.wall["gaming_S"].rect[2]           # south wall face (46'-11")
    x1 = D.wall["balcony_S"].rect[0]          # north wall face with D11 (66'-0")
    y0 = D.wall["E"].rect[3]                  # east wall face (9")
    y1 = D.wall["guest_E"].rect[1]            # TV wall face (11'-4")
    Ft = Frame.on_wall(x0, y1, (0, -1))       # TV wall: u = x - 46'-11"
    Fd = Frame.on_wall(x1, y0, (0, 1))        # east wall: u = 66'-0" - x

    # ---- TV wall
    a0, a1, az0, az1, at_ = K.acoustic
    MB().box(a0, -at_, az0, a1, 0, az1, M["acoustic"]).obj("gaming__acoustic", coll, Ft, bevel=(at_ * 0.2, 2))
    sw, tilt = K.acoustic_strip[0], math.radians(float(K.acoustic_strip[1]))
    h = az1 - az0
    cx = a0 + (a1 - a0) * 0.22
    strip = MB().box(-sw / 2, -at_ * 1.6, -h / 2 / math.cos(tilt), sw / 2, -at_, h / 2 / math.cos(tilt), M["taupe"])
    ob = strip.obj("gaming__acoustic_strip", coll, Ft.sub(cx, 0, z=(az0 + az1) / 2))
    ob.rotation_mode = "XYZ"
    ob.rotation_euler = (0.0, tilt, Ft.rot)
    tw, th, td = K.tv_size
    tu, tz = K.tv_centre
    img = art.image("gaming_tv", art.nebula(1280, 720))
    pc.tv("gaming__tv", coll, Ft.sub(0, -at_), tu, tz, tw, th, td, M, art.screen_material("gaming_tv", img, li.tv_strength,
                                                                                         li.screen_kelvin),
          D.furniture("living").tv_bezel)
    cl, cd, cz0, cz1 = K.console
    ft, gap = D.furniture("living").front_thickness, D.furniture("living").front_gap
    u0, u1 = tu - cl / 2, tu + cl / 2
    MB().box(u0, -cd + ft, cz0, u1, 0, cz1 - ft, M["interior"]).box(u0, -cd, cz1 - ft, u1, 0, cz1, M["white"]).obj(
        "gaming__console", coll, Ft, bevel=(ft * 0.2, 1))
    for k in range(2):
        a, b = u0 + k * cl / 2 + gap / 2, u0 + (k + 1) * cl / 2 - gap / 2
        pc.drawer(f"gaming__console__drawer_{k + 1}", coll, Ft, a, b, cz0 + gap, cz1 - ft - gap, -cd, cd * 0.8, ft, M["oak"],
                  M["interior"], D.furniture("master").drawer_travel)
    MB().box(u0 + ft, -cd + ft * 3, cz0 - ls * 0.3, u1 - ft, -cd + ft * 3 + ls, cz0, led).obj("gaming__console_led", coll, Ft)
    x, y, _ = Ft.w(u0 + cl * 0.12, -cd * 0.5)
    pc.place_model(ASSETS / "potted_plant_04" / "potted_plant_04.gltf", "gaming__console_plant", coll, (x, y, cz1), K.vase_height)
    x, y, _ = Ft.w(u0 + cl * 0.85, -cd * 0.5)
    pc.candle("gaming__console_candle", coll, x, y, cz1, D.furniture("living").candle[0], D.furniture("living").candle[1], M,
              li.pendant_kelvin, li.candle_strength)
    su, sw_, sd, sh = K.side_shelf
    tops = pc.open_shelves("gaming__shelf_tower", coll, Ft, su - sw_ / 2, su + sw_ / 2, sd, 0, sh, 5, ft * 1.3, {"walnut": M["oak"]},
                           led, ls)
    for k, z in enumerate(tops[1:], 1):
        x, y, _ = Ft.w(su, -sd * 0.5)
        if k % 2:
            pc.books(f"gaming__tower_books_{k}", coll, x, y, z, [(0.2, 0.15, 0.03), (0.18, 0.14, 0.03)], [M["black"], M["white"]],
                     rot=Ft.rot)
        else:
            pc.place_model(ASSETS / "fern_02" / "fern_02.gltf", f"gaming__tower_plant_{k}", coll, (x, y, z), K.vase_height,
                           variant="_b")

    # ---- desk on the east wall
    dw, dd, dh = K.desk
    du = K.desk_u
    pw, nd = K.pedestal
    nd = int(nd)
    MB().box(du - dw / 2, -dd, dh - ft * 1.5, du + dw / 2, 0, dh, M["white"]).obj("gaming__desk_top", coll, Fd, bevel=(ft * 0.2, 1))
    for s in (-1, 1):
        pu = du + s * (dw / 2 - pw / 2)
        MB().box(pu - pw / 2, -dd + ft, 0, pu + pw / 2, 0, dh - ft * 1.5, M["navy"]).obj(f"gaming__pedestal_{s}", coll, Fd)
        zh = (dh - ft * 1.5) / nd
        for j in range(nd):
            pc.drawer(f"gaming__pedestal_{'L' if s < 0 else 'R'}__drawer_{j + 1}", coll, Fd, pu - pw / 2 + gap, pu + pw / 2 - gap,
                      j * zh + gap, (j + 1) * zh - gap, -dd + ft, dd * 0.7, ft, M["navy"], M["interior"],
                      D.furniture("master").drawer_travel, pull=(M["steel"], pw * 0.4, gap * 4, gap * 4))
    mw, mh = K.monitor
    img2 = art.image("gaming_monitor", art.nebula(800, 340, seed=21))
    MB().box(du - mw / 2, -ft * 6, dh + mh * 0.25, du + mw / 2, -ft * 4, dh + mh * 1.25, M["black"]).box(
        du - ft, -ft * 4, dh, du + ft, -ft * 2, dh + mh * 0.6, M["black"]).box(du - mw * 0.12, -ft * 8, dh, du + mw * 0.12, -ft * 2,
                                                                         dh + ft * 0.5, M["black"]).obj("gaming__monitor", coll, Fd)
    pc.image_quad("gaming__monitor_screen", coll, Fd, du - mw / 2 + ft * 0.5, du + mw / 2 - ft * 0.5, dh + mh * 0.25 + ft * 0.5,
                  dh + mh * 1.25 - ft * 0.5, -ft * 6 - 0.001, art.screen_material("gaming_monitor", img2, li.tv_strength, li.screen_kelvin))
    MB().box(du - mw * 0.32, -dd * 0.55, dh, du + mw * 0.32, -dd * 0.3, dh + ft, M["black"]).box(
        du + mw * 0.38, -dd * 0.5, dh, du + mw * 0.45, -dd * 0.38, dh + ft * 1.2, M["black"]).obj("gaming__keyboard", coll, Fd)
    tw_, tdp, th_ = K.tower
    tu_ = du - dw / 2 + pw * 0.5
    MB().box(tu_ - tw_ / 2, -tdp - ft * 2, dh, tu_ + tw_ / 2, -ft * 2, dh + th_, M["black"]).obj("gaming__tower", coll, Fd,
                                                                                               bevel=(ft * 0.2, 1))
    fans = MB()
    for k in range(3):
        fans.torus(tu_ - tw_ / 2 - 0.002, -ft * 2 - tdp * 0.5, dh + th_ * (0.25 + 0.27 * k), th_ * 0.1, th_ * 0.012,
                   rgb_m if k == 1 else rgb_c, seg=32, sides=6, axis="u")
    fans.obj("gaming__tower_rgb", coll, Fd)
    sl, sd2, st, *heights = K.desk_shelves
    for k, z in enumerate(heights, 1):
        MB().box(du - sl / 2, -sd2, z - st, du + sl / 2, 0, z, M["oak"]).obj(f"gaming__desk_shelf_{k}", coll, Fd)
        MB().box(du - sl / 2 + st, -sd2 + st * 0.5, z - st - ls * 0.3, du + sl / 2 - st, -sd2 + st * 0.5 + ls, z - st, led).obj(
            f"gaming__desk_shelf_{k}__led", coll, Fd)
        x, y, _ = Fd.w(du - sl * 0.32, -sd2 * 0.5)
        pc.books(f"gaming__desk_books_{k}", coll, x, y, z, [(0.22, 0.16, 0.03), (0.2, 0.15, 0.03), (0.21, 0.15, 0.025)],
                 [M["black"], M["white"], M["navy"]], rot=Fd.rot + 0.05)
        x, y, _ = Fd.w(du + sl * 0.3, -sd2 * 0.5)
        if k == 1:
            pc.place_model(ASSETS / "gaming_console" / "gaming_console.gltf", "gaming__console_prop", coll, (x, y, z), K.vase_height * 0.5)
        else:
            pc.place_model(ASSETS / "anthurium_botany_01" / "anthurium_botany_01.gltf", "gaming__shelf_plant", coll, (x, y, z),
                           K.vase_height, variant="_b")
    # chair, bean bag, rug, side table, plant
    cw, csh, cbt = K.chair
    cxw, cyw = K.chair_at
    Fc = Frame.on_wall(cxw, cyw, (0, -1))
    ch = MB().box(-cw / 2, -cw * 0.45, csh - 0.08, cw / 2, cw * 0.45, csh, M["black"])
    ch.box(-cw * 0.4, cw * 0.4, csh, cw * 0.4, cw * 0.52, cbt, M["black"])
    ch.box(-cw * 0.16, cw * 0.38, csh + (cbt - csh) * 0.25, cw * 0.16, cw * 0.4, cbt - 0.05, rgb_m)
    ch.cyl(0, 0, 0.08, 0.03, csh - 0.16, M["steel"], seg=12)
    ch.box(-cw * 0.45, -0.025, 0.04, cw * 0.45, 0.025, 0.08, M["black"]).box(-0.025, -cw * 0.45, 0.04, 0.025, cw * 0.45, 0.08, M["black"])
    ob = ch.obj("gaming__chair", coll, Fc, bevel=(0.02, 3), smooth=40)
    pc.seat_marker("gaming__chair__seat_1", coll, Fc, 0, 0, csh, kind="gaming_chair")
    bd, bh = K.bean_bag
    bx, by = K.bean_bag_at
    bb = MB().sphere(bx, by, bh * 0.45, bd / 2, M["navy_fabric"], seg=40, rings=20, scale=(1, 1, bh / bd * 1.1))
    bb.obj("gaming__bean_bag", coll, smooth=80)
    pc.seat_marker("gaming__bean_bag__seat_1", coll, Frame(bx, by, math.pi / 2), 0, 0, bh * 0.6, kind="bean_bag")
    rx, ry, rt = K.rug
    pc.rug("gaming__rug", coll, K.rug_centre[0], K.rug_centre[1], rx, ry, rt, M["rug"])
    sd_, sh_, st_ = K.side_table
    sx, sy = K.side_table_centre
    pc.round_table("gaming__side_table", coll, sx, sy, sd_, sh_, st_, M["white"], M["black"], base="pedestal")
    px, py, ph = K.plant
    pc.place_model(ASSETS / "pachira_aquatica_01" / "pachira_aquatica_01.gltf", "gaming__plant", coll, (px, py, 0), ph,
                   rot=1.0, variant="_c")

    # ---- neon art on the east wall
    nw, nh, nz = K.neon
    for k, xx in enumerate(K.neon_x):
        F = Frame.on_wall(xx, y0, (0, 1))
        img = art.image(f"gaming_neon_{k}", art.neon(400, 540, kind=k))
        pc.framed_art(f"gaming__neon_{k + 1}", coll, F, 0, nz, nw, nh, ft * 2, ft * 1.2, M["black"],
                      art.screen_material(f"gaming_neon_{k}", img, li.tv_strength * 1.5, li.screen_kelvin))

    # ---- ceiling: linear lights, downlights, fan
    slot = materials.emission(D, "slot", li.kelvin, li.slot_led_strength)
    for k, (ax, ay, bx_, by_) in enumerate(K.led_lines, 1):
        pc.slot_light(f"gaming__line_{k}", coll, ax, ay, bx_, by_, room.ceiling, D.furniture("master").slot_width, M, slot, 1)
        ld = bpy.data.lights.new(f"gaming__line_{k}__light", "AREA")
        ld.shape = "RECTANGLE"
        ld.size, ld.size_y = abs(bx_ - ax), 0.06
        ld.energy = li.slot_led_strength * abs(bx_ - ax) * 0.5
        ld.use_temperature = True
        ld.temperature = li.kelvin
        lo = bpy.data.objects.new(f"gaming__line_{k}__light", ld)
        lo.location = ((ax + bx_) / 2, ay, room.ceiling - 0.03)
        lo.visible_camera = False
        lights.objects.link(lo)
    fx, fy = K.fan_centre
    pc.ceiling_fan("gaming__fan", coll, fx, fy, room.ceiling, K.fan_blade_height, K.fan_diameter, D.furniture("living").fan, M,
                   phase=0.2)
    for k, (dx, dy) in enumerate(K.downlights, 1):
        fu.downlight(f"gaming__downlight_{k}", dx, dy, room.ceiling, D, coll, lights)
    _ = ob
