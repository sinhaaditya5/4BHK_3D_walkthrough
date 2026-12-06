"""Kids' room: furniture, decor and lights (Phase 2, room 5).

Approved layout (docs/ASSUMPTIONS.md §F, as in the web walkthrough): bed against
the stair-hall wall, wardrobe on the living-room side, the French window W3
with its Juliet railing on the west wall. From source/references/kids_room/:
planet wallpaper and a blue grid-panel wall behind a pink channel-tufted bed,
taupe floating nightstands with bedside figurines, a sliding wardrobe painted
with soft abstract shapes over white drawers, a wavy "cloud" ceiling with a
cove, a fan, sheer curtains, a rug and a knit pouf.

Every size is in [furniture.kids]. Called by build.py: build(D, coll, lights)
"""
from __future__ import annotations

import math
import pathlib

import bmesh
import bpy

import art
import furniture as fu
import materials
import pieces as pc
from pieces import MB, Frame

ASSETS = pathlib.Path(__file__).resolve().parents[2] / "assets" / "models"


def build(D, coll, lights):
    K = D.furniture("kids")
    room = D.room["kids"]
    li = D.lighting
    M = {k: materials.get(D, f) for k, f in {
        "head": "velvet_pink", "plinth": "black_matte", "sheet": "linen_white", "duvet": "linen_white", "runner": "fabric_grey",
        "euro": "fabric_taupe", "cushion_a": "linen_white", "cushion_b": "fabric_taupe", "accent": "velvet_pink",
        "lacquer": "lacquer_taupe", "interior": "cabinet_interior", "gold": "gold", "blue": "paint_blue",
        "white": "ceramic_white", "black": "black_matte", "rug": "rug_greige", "knit": "knit_cream", "blade": "wood_blade",
        "sheer": "linen_sheer", "drape": "linen_drape", "rod": "gold", "ceiling": "paint_ceiling", "wall": room.wall,
    }.items()}
    M["groove"] = materials.simple("groove_shadow", (0.02, 0.018, 0.015), 0.6)
    ls = D.furniture("living").led_strip
    led = materials.emission(D, "kids_strip", li.kelvin, li.console_led_power_per_m / ls)

    x0 = D.wall["kids_S"].rect[2]             # south wall face (D4, D6)
    x1 = D.wall["kids_N"].rect[0]             # bed wall (stair hall)
    y0 = D.wall["kids_E"].rect[3]             # east wall (living side, wardrobe)
    y1 = D.wall["kids_W"].rect[1]             # west wall (W3)
    Fb = Frame.on_wall(x1, y1, (-1, 0))       # bed wall: u = 30'-1" - y
    ub = y1 - K.bed_axis

    _bed_wall(D, K, M, coll, Fb, room)
    _bed(D, K, M, coll, Fb, ub, led)
    _wardrobe(D, K, M, coll, Frame.on_wall(x1, y0, (0, 1)))
    _cloud_ceiling(D, K, M, coll, lights, x0, x1, y0, y1, room)
    _window(D, K, M, coll, y1)
    rx, ry, rt = K.rug
    pc.rug("kids__rug", coll, K.rug_centre[0], K.rug_centre[1], rx, ry, rt, M["rug"])
    pd, ph = K.pouf
    px, py = K.pouf_centre
    pf = MB().cyl(px, py, 0, pd / 2, ph, M["knit"], seg=40)
    pf.obj("kids__pouf", coll, bevel=(ph * 0.3, 5), smooth=50)
    pc.seat_marker("kids__pouf__seat_1", coll, Frame(px, py), 0, 0, ph, kind="pouf")


def _bed_wall(D, K, M, coll, F, room):
    zt = K.grid_top
    w0, w1 = K.wallpaper
    tile = K.wallpaper_tile
    img = art.image("kids_wallpaper", art.planets(800, 2000, seed=21))
    mat = art.canvas_material("kids_wallpaper", img, roughness=0.7)
    z = 0.0
    k = 0
    while z < zt - 1e-4:                      # stack picture tiles up the wall
        z1 = min(zt, z + tile * 2.5)
        pc.image_quad(f"kids__wallpaper_{k}", coll, F, w0, w1, z, z1, -0.002, mat)
        z = z1
        k += 1
    g0, g1 = K.grid_panel
    t = K.panel_t
    MB().box(g0, -t, 0, g1, 0, zt, M["blue"]).obj("kids__grid_panel", coll, F)
    sw, sp = K.grid_strip
    cx, cz = K.grid_cells
    mb = MB()
    n = max(1, round((g1 - g0) / cx))
    for i in range(1, n):
        u = g0 + (g1 - g0) * i / n
        mb.box(u - sw / 2, -t - sp, 0, u + sw / 2, -t, zt, M["blue"])
    nz = max(1, round(zt / cz))
    for j in range(1, nz):
        z = zt * j / nz
        mb.box(g0, -t - sp, z - sw / 2, g1, -t, z + sw / 2, M["blue"])
    mb.box(g0, -t - sp, 0, g0 + sw, -t, zt, M["blue"]).box(g1 - sw, -t - sp, 0, g1, -t, zt, M["blue"])
    mb.obj("kids__grid_strips", coll, F, bevel=(sp * 0.3, 1))


def _bed(D, K, M, coll, F, ub, led):
    li = D.lighting
    t = K.panel_t
    od, idp = K.headboard_outer[3], K.headboard_inner[3]
    pc.channel_headboard("kids__headboard", coll, F.sub(0, -t), ub, K.headboard_outer, K.headboard_inner, K.headboard_channels, M)
    v_head = -t - od - idp
    pc.bed("kids__bed", coll, F, ub, v_head, K.bed, M)
    N = K.nightstand
    dh = K.decor
    for k, s in enumerate((-1, 1), 1):
        u = ub + s * K.nightstand_offset
        Fn = F.sub(0, -t)
        pc.nightstand(f"kids__nightstand_{k}", coll, Fn, u, N, M, K.drawer_travel)
        MB().box(u - N.size[0] / 2 + N.gap * 8, -N.size[1] + N.gap * 8, N.plinth - ls_(D) * 0.3, u + N.size[0] / 2 - N.gap * 8,
                 -N.size[1] + N.gap * 8 + ls_(D), N.plinth, led).obj(f"kids__nightstand_{k}__led", coll, Fn)
        z = N.size[2]
        x, y, _ = Fn.w(u - N.size[0] * 0.18, -N.size[1] * 0.5)
        if k == 1:
            _bunny(D, f"kids__bunny_{k}", coll, x, y, z, dh, M, li)
        else:
            _astronaut(f"kids__astronaut_{k}", coll, x, y, z, dh, M, F.rot)
        x, y, _ = Fn.w(u + N.size[0] * 0.25, -N.size[1] * 0.25)
        img = art.image(f"kids_frame_{k}", art.mountain(240, 300, seed=40 + k) if k == 1 else art.misty_hills(240, 300, seed=50))
        Ff = Frame(x, y, F.rot, z)
        MB().box(-dh * 0.3, -dh * 0.05, 0, dh * 0.3, dh * 0.05, dh * 0.8, M["white"]).obj(f"kids__frame_{k}", coll, Ff)
        pc.image_quad(f"kids__frame_{k}__picture", coll, Ff, -dh * 0.24, dh * 0.24, dh * 0.08, dh * 0.72, -dh * 0.051,
                      art.canvas_material(f"kids_frame_{k}", img))


def ls_(D):
    return D.furniture("living").led_strip


def _bunny(D, name, coll, x, y, z, h, M, li):
    """Bunny night-light: a glowing body with ears."""
    glow = materials.emission(D, "bunny", li.pendant_kelvin, 6.0)
    mb = MB().sphere(x, y, z + h * 0.3, h * 0.3, glow, seg=24, rings=12, scale=(1, 0.9, 1))
    mb.sphere(x, y, z + h * 0.68, h * 0.2, glow, seg=20, rings=10)
    for s in (-1, 1):
        mb.sphere(x + s * h * 0.08, y, z + h * 0.92, h * 0.05, glow, seg=10, rings=6, scale=(1, 0.6, 3))
    mb.obj(name, coll, smooth=60)
    ld = bpy.data.lights.new(f"{name}__light", "POINT")
    ld.energy = 1.5
    ld.shadow_soft_size = h * 0.3
    ld.use_temperature = True
    ld.temperature = li.pendant_kelvin
    ob = bpy.data.objects.new(f"{name}__light", ld)
    ob.location = (x, y, z + h * 0.4)
    coll.objects.link(ob)


def _astronaut(name, coll, x, y, z, h, M, rot):
    mb = MB().sphere(0, 0, h * 0.78, h * 0.2, M["white"], seg=20, rings=10)
    mb.sphere(0, -h * 0.12, h * 0.78, h * 0.13, M["black"], seg=16, rings=8, scale=(1, 0.5, 0.8))
    mb.rrect(0, 0, h * 0.34, h * 0.22, h * 0.25, h * 0.6, h * 0.08, M["white"], seg=4)
    for s in (-1, 1):
        mb.cyl(s * h * 0.09, 0, 0, h * 0.07, h * 0.28, M["white"], seg=12)
        mb.cyl(s * h * 0.21, 0, h * 0.32, h * 0.055, h * 0.24, M["white"], seg=12)
    mb.obj(name, coll, Frame(x, y, rot, z), smooth=60)


def _wardrobe(D, K, M, coll, F):
    """East wall: u runs south from the bed wall. Drawer row at the bottom, two painted sliders above."""
    L, dp, H = K.wardrobe
    dh, n = K.wardrobe_drawers
    t = K.wardrobe_panel_t
    gap = K.nightstand.gap
    MB().box(t, -dp + t * 2, 0, L - t, 0, H, M["interior"]).box(0, -dp, 0, t, 0, H, M["white"]).box(L - t, -dp, 0, L, 0, H, M["white"]).box(
        0, -dp, H - t, L, 0, H, M["white"]).obj("kids__wardrobe_carcass", coll, F)
    dw = (L - t * 2) / n
    for k in range(n):
        a, b = t + k * dw + gap, t + (k + 1) * dw - gap
        pc.drawer(f"kids__wardrobe__drawer_{k + 1}", coll, F, a, b, gap, dh - gap, -dp, dp * 0.8, t * 0.75, M["white"], M["interior"],
                  K.drawer_travel, pull=(M["black"], t * 2.5, t * 2.5, t * 0.8))
    img = art.image("kids_wardrobe", art.shapes(900, 1000, seed=31))
    cm = art.canvas_material("kids_wardrobe", img, roughness=0.45)
    pw = (L - t * 2) / 2
    z0, z1 = dh + gap, H - t - gap
    for k in range(2):
        a = t + k * pw
        v0, v1 = (-dp - t, -dp) if k == 0 else (-dp + t * 0.2, -dp + t * 1.2)
        leaf = pc.sliding_leaf(f"kids__wardrobe__slider_{k + 1}", coll, F, a, a + pw + (t if k == 0 else 0), z0, z1, v0, v1,
                               M["white"], 1 if k == 0 else -1, K.wardrobe_travel,
                               extra=lambda mb, a=a, v0=v0, k=k: mb.box(a + pw * (0.85 if k == 0 else 0.1), v0 - t * (0.4 if k == 0 else 0.15), z0 + (z1 - z0) * 0.45,
                                                                       a + pw * (0.85 if k == 0 else 0.1) + t * 0.5, v0,
                                                                       z0 + (z1 - z0) * 0.6, M["black"]))
        # (the back-track door's pull is nearly flush so the front door slides past it)
        # painted face: the left half of the picture on one door, the right half on the other
        q = pc.image_quad(f"kids__wardrobe__slider_{k + 1}__art", coll, F, a + t * 0.2, a + pw - t * 0.2, z0 + t * 0.2, z1 - t * 0.2,
                          v0 - 0.0008, cm)
        uv = q.data.uv_layers[0].data
        for lp in uv:
            lp.uv.x = lp.uv.x * 0.5 + 0.5 * k
        bpy.context.view_layer.update()
        q.parent = leaf
        q.matrix_parent_inverse = leaf.matrix_world.inverted()


def _cloud_ceiling(D, K, M, coll, lights, x0, x1, y0, y1, room):
    """A lowered perimeter band whose inner edge waves like a cloud, LED behind a lip on that edge."""
    C = K.cloud
    zc = room.ceiling
    zb = zc - C.drop
    inner = []
    sides = [((x0, y0), (x1, y0), (0, 1)), ((x1, y0), (x1, y1), (-1, 0)), ((x1, y1), (x0, y1), (0, -1)), ((x0, y1), (x0, y0), (1, 0))]
    for (ax, ay), (bx, by), (nx, ny) in sides:
        L = math.hypot(bx - ax, by - ay)
        n = 24
        for i in range(n):
            t = i / n
            # band width eases into the corners and waves along the side
            ease = math.sin(math.pi * t) ** 0.35
            w = C.band + C.wave * math.sin(t * math.pi * 2 * C.waves) * ease
            # start and end each side one band in from the corner, so the hole never touches a wall
            ts = (C.band + (L - 2 * C.band) * t) / L
            px, py = ax + (bx - ax) * ts + nx * w, ay + (by - ay) * ts + ny * w
            inner.append((px, py))
    bm = bmesh.new()
    outer_v = [bm.verts.new((x, y, zb)) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
    inner_v = [bm.verts.new((x, y, zb)) for x, y in inner]
    edges = [bm.edges.new((outer_v[i], outer_v[(i + 1) % 4])) for i in range(4)]
    edges += [bm.edges.new((inner_v[i], inner_v[(i + 1) % len(inner_v)])) for i in range(len(inner_v))]
    bmesh.ops.triangle_fill(bm, use_beauty=True, use_dissolve=True, edges=edges)
    ret = bmesh.ops.extrude_face_region(bm, geom=bm.faces[:])
    vs = [v for v in ret["geom"] if isinstance(v, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, vec=(0, 0, C.t), verts=vs)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new("kids__cloud_band")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(M["ceiling"])
    ob = bpy.data.objects.new("kids__cloud_band", me)
    coll.objects.link(ob)
    # lip and LED along the inner edge
    lip, led_strip = MB(), MB()
    li = D.lighting
    ledm = materials.emission(D, f"cove_{room.id}", li.kelvin, li.cove_power_per_m / li.cove_led_width)
    n = len(inner)
    for i in range(n):
        (ax, ay), (bx, by) = inner[i], inner[(i + 1) % n]
        dx, dy = bx - ax, by - ay
        L = math.hypot(dx, dy) or 1e-6
        nx, ny = dy / L, -dx / L                     # points into the band (outward of the hole) for a CCW loop
        lw = li.cove_led_width
        quad = [(ax, ay), (bx, by), (bx + nx * C.t, by + ny * C.t), (ax + nx * C.t, ay + ny * C.t)]
        lip.slab(quad, zb + C.t, zb + C.t + C.lip, M["ceiling"])
        quad2 = [(ax + nx * C.t * 1.5, ay + ny * C.t * 1.5), (bx + nx * C.t * 1.5, by + ny * C.t * 1.5),
                 (bx + nx * (C.t * 1.5 + lw), by + ny * (C.t * 1.5 + lw)), (ax + nx * (C.t * 1.5 + lw), ay + ny * (C.t * 1.5 + lw))]
        led_strip.slab(quad2, zb + C.t, zb + C.t + C.t * 0.5, ledm)
    lip.obj("kids__cloud_lip", coll)
    led_strip.obj("kids__cloud_led", coll)
    # downlights in the band, fan in the middle
    for k, (dx_, dy_) in enumerate(((0.25, 0), (0.75, 0), (0.25, 1), (0.75, 1)), 1):
        x = x0 + (x1 - x0) * dx_
        y = (y0 + C.band * 0.5) if dy_ == 0 else (y1 - C.band * 0.5)
        fu.downlight(f"kids__downlight_{k}", x, y, zb, D, coll, lights)
    for k, xx in enumerate((x0 + C.band * 0.5, x1 - C.band * 0.5), 5):
        fu.downlight(f"kids__downlight_{k}", xx, (y0 + y1) / 2, zb, D, coll, lights)
    fx, fy = K.fan_centre
    F_ = D.furniture("living").fan
    pc.ceiling_fan("kids__fan", coll, fx, fy, zc, K.fan_blade_height, K.fan_diameter, F_, M, phase=0.3)
    pc.fan_light("kids__fan_light", coll, fx, fy, K.fan_blade_height - F_.motor_h * 0.5, F_.motor_d * 0.8, M, li.kelvin,
                 li.fan_light_strength)


def _window(D, K, M, coll, y1):
    w3 = D.opening["W3"]
    ov = K.curtain_overhang
    xa = min(w3.a0, w3.a1) - ov
    F = Frame.on_wall(xa, y1, (0, -1))        # u runs north along the west wall
    pc.curtains("kids__curtains", coll, F, 0, abs(w3.a1 - w3.a0) + ov * 2, K.curtain_rod_height, K.curtain_hem,
                D.furniture("living").curtain, M, sheer=True)
    import shell
    shell.portals(D, bpy.data.collections["LIGHTS"], ["W3"])
