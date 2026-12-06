"""Bathroom fixtures and one shared layout for the three toilets (Phase 2).

source/references/bathroom/ is used for all three toilets (docs/ASSUMPTIONS.md
§F): warm beige marble on every wall (the shell's tile_bath finish), a leaf-
pattern feature tile in the shower, black rain shower, hand shower and mixer,
a lit niche over a wall-hung WC, a floating vanity with a vessel basin and a
backlit mirror, towel hooks, a plant.

A toilet's room script makes a Frame on its fixture wall (local -v = into the
room, +u to the right when facing it) and calls build(); every size and
position comes from its [furniture.<toilet>] table.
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


def mats(D):
    M = {k: materials.get(D, f) for k, f in {
        "black": "black_matte", "ceramic": "ceramic_white", "vanity": "vanity_taupe", "marble": "marble_console",
        "mirror": "mirror", "glass": "glass_clear", "steel": "steel", "towel": "towel_cream", "towel2": "linen_white",
        "tile": "tile_bath", "mat": "rug_greige", "amber": "glass_bronze", "gold": "gold", "wax": "wax",
    }.items()}
    M["groove"] = materials.simple("groove_shadow", (0.02, 0.018, 0.015), 0.6)
    img = art.image_rgba("leaf_tile", art.leaves(1024, 1024, seed=7))
    M["leaf"] = art.overlay_material("leaf_tile", materials.get(D, "tile_bath"), img, D.furniture("bath").leaf_tile)
    return M


# ---------------------------------------------------------------- fixtures
def rain_shower(name, coll, x, y, z_ceiling, z_head, B, M):
    s, t = B.rain_head
    mb = MB().cyl(x, y, z_head + t, B.pipe / 2, z_ceiling - z_head - t, M["black"], seg=12)
    mb.cyl(x, y, z_ceiling - t * 0.6, B.pipe * 1.4, t * 0.6, M["black"], seg=16)
    mb.box(x - s / 2, y - s / 2, z_head, x + s / 2, y + s / 2, z_head + t, M["black"])
    return mb.obj(name, coll, bevel=(t * 0.25, 2), smooth=40)


def hand_shower(name, coll, F, u, z_holder, B, M):
    """Wall outlet, a looping hose and the hand shower resting in its holder."""
    p = B.pipe
    mb = MB()
    mb.cyl(u, 0, z_holder, p * 0.9, p * 1.6, M["black"], seg=12, axis="v")      # holder boss (into the wall)
    mb.box(u - p * 0.6, -p * 2.0, z_holder - p * 1.2, u + p * 0.6, -p * 0.4, z_holder + p * 0.4, M["black"])
    hl = B.hand_len
    mb.cyl(u, -p * 1.6, z_holder - hl * 0.35, p * 0.75, hl, M["black"], seg=12)  # handle, head up
    mb.cyl(u, -p * 1.6, z_holder + hl * 0.65, p * 1.6, p * 0.9, M["black"], seg=16)
    out_z = z_holder - B.hose_drop * 0.25
    mb.cyl(u - B.hose_drop * 0.25, 0, out_z, p * 0.8, p * 1.4, M["black"], seg=12, axis="v")
    ob = mb.obj(f"{name}__body", coll, F, smooth=40)
    # hose: a U loop from the outlet down and back up into the handle's foot
    pts = []
    n = 24
    a0 = (u - B.hose_drop * 0.25, out_z)
    a1 = (u, z_holder - hl * 0.35)
    for k in range(n + 1):
        t = k / n
        uu = a0[0] + (a1[0] - a0[0]) * t
        zz = (a0[1] + (a1[1] - a0[1]) * t) - math.sin(math.pi * t) * B.hose_drop
        pts.append((uu, zz))
    hose = MB()
    for (ua, za), (ub, zb) in zip(pts, pts[1:]):
        L = math.hypot(ub - ua, zb - za)
        ang = math.atan2(zb - za, ub - ua)
        before = len(hose.bm.verts)
        hose.cyl(0, 0, 0, p * 0.35, L, M["black"], seg=8, axis="u")
        hose.bm.verts.ensure_lookup_table()
        for i in range(before, len(hose.bm.verts)):       # turn the new segment into place (u-z plane)
            v = hose.bm.verts[i]
            x0, z0 = v.co.x, v.co.z
            v.co.x = ua + x0 * math.cos(ang) - z0 * math.sin(ang)
            v.co.z = za + x0 * math.sin(ang) + z0 * math.cos(ang)
            v.co.y -= p * 1.2
    hose.obj(f"{name}__hose", coll, F, smooth=60)
    return ob


def mixer(name, coll, F, u, z, B, M):
    s = B.mixer_plate
    mb = MB().box(u - s / 2, -B.pipe * 0.4, z - s * 0.75, u + s / 2, 0, z + s * 0.75, M["black"])
    mb.cyl(u, -B.pipe * 0.4, z + s * 0.25, B.pipe * 0.7, B.pipe * 1.2, M["black"], seg=16, axis="v")
    mb.box(u - B.pipe * 0.25, -B.pipe * 1.8, z + s * 0.25 - B.pipe * 0.25, u + B.pipe * 0.25, -B.pipe * 1.3, z + s * 0.25 + s * 0.6,
           M["black"])
    return mb.obj(name, coll, F, bevel=(B.pipe * 0.1, 1), smooth=40)


def wc(name, coll, F, u, B, M):
    """Wall-hung WC: a rounded bowl off the wall, a seat, the flush plate above."""
    w, d, top = B.wc
    zb = top - B.wc_height
    bowl = MB().rrect(u, -d / 2, w, d, zb, top - B.seat_t, w * 0.48, M["ceramic"], seg=10)
    bowl.obj(f"{name}__bowl", coll, F, bevel=(B.seat_t * 0.8, 4), smooth=50)
    seat = MB().rrect(u, -d / 2 - B.seat_t * 0.2, w * 1.01, d * 1.0, top - B.seat_t, top, w * 0.48, M["ceramic"], seg=10)
    seat.obj(f"{name}__seat", coll, F, bevel=(B.seat_t * 0.45, 3), smooth=50)
    fw, fh = B.flush_plate
    fz = B.flush_z
    plate = MB().box(u - fw / 2, -B.pipe * 0.3, fz - fh / 2, u + fw / 2, 0, fz + fh / 2, M["black"])
    for s in (-1, 1):
        plate.cyl(u + s * fw * 0.2, -B.pipe * 0.3, fz, fh * 0.28, B.pipe * 0.15, M["steel"], seg=20, axis="v")
    plate.obj(f"{name}__flush", coll, F, bevel=(B.pipe * 0.05, 1))
    pc.seat_marker(f"{name}__seat_1", coll, F, u, -d * 0.55, top, kind="wc")


def health_faucet(name, coll, F, u, z, B, M):
    p = B.pipe
    mb = MB().cyl(u, 0, z, p * 0.8, p * 1.5, M["black"], seg=12, axis="v")
    mb.box(u - p * 0.5, -p * 1.8, z - p * 0.5, u + p * 0.5, -p * 1.2, z + p * 2.5, M["black"])
    mb.cyl(u, -p * 1.5, z - B.hand_len * 0.55, p * 0.6, B.hand_len * 0.55, M["black"], seg=12)
    return mb.obj(name, coll, F, smooth=40)


def paper_holder(name, coll, F, u, z, B, M):
    r = B.paper_roll
    mb = MB().box(u - B.pipe * 0.3, -B.pipe * 1.2, z - B.pipe * 0.3, u + r * 1.2, -B.pipe * 0.6, z + B.pipe * 0.3, M["black"])
    mb.box(u - B.pipe * 0.4, -B.pipe * 0.6, z - B.pipe * 0.6, u + B.pipe * 0.4, 0, z + B.pipe * 0.6, M["black"])
    mb.cyl(u + B.pipe * 0.3, -B.pipe * 0.9, z, r * 0.5, r, M["ceramic"], seg=24, axis="u")
    return mb.obj(name, coll, F, smooth=40)


def niche(name, coll, F, u_c, z0, w, h, depth, B, M, led_mat):
    """Lit wall niche built out in marble: frame, a dark-gold back, an LED along the top."""
    t = B.niche_frame
    mb = MB()
    mb.box(u_c - w / 2 - t, -depth, z0 - t, u_c + w / 2 + t, -depth + t, z0, M["tile"])         # sill
    mb.box(u_c - w / 2 - t, -depth, z0 + h, u_c + w / 2 + t, 0, z0 + h + t, M["tile"])        # head
    mb.box(u_c - w / 2 - t, -depth, z0 - t, u_c - w / 2, 0, z0 + h + t, M["tile"])            # jambs
    mb.box(u_c + w / 2, -depth, z0 - t, u_c + w / 2 + t, 0, z0 + h + t, M["tile"])
    mb.box(u_c - w / 2, -depth, z0 - t, u_c + w / 2, 0, z0, M["tile"])                       # base
    mb.box(u_c - w / 2, -t * 0.5, z0, u_c + w / 2, 0, z0 + h, M["gold_back"])                 # back
    mb.obj(f"{name}__box", coll, F, bevel=(t * 0.1, 1))
    MB().box(u_c - w / 2, -depth + t * 0.5, z0 + h - B.led * 0.3, u_c + w / 2, -depth + t * 0.5 + B.led, z0 + h, led_mat).obj(
        f"{name}__led", coll, F)


def vanity(name, coll, F, u_c, B, M, led_mat, travel):
    """Floating vanity with two drawers, a vessel basin and a deck tap; LED under it."""
    w, d, h_top, body = B.vanity
    z0 = h_top - body
    tt = B.vanity_top
    MB().box(u_c - w / 2, -d, h_top - tt, u_c + w / 2, 0, h_top, M["marble"]).obj(f"{name}__top", coll, F, bevel=(tt * 0.2, 2))
    MB().box(u_c - w / 2, -d + B.front, z0, u_c + w / 2, 0, h_top - tt, M["vanity"]).obj(f"{name}__body", coll, F)
    gap = B.gap
    for k in range(2):
        a = u_c - w / 2 + k * w / 2 + gap / 2
        b = u_c - w / 2 + (k + 1) * w / 2 - gap / 2
        pc.drawer(f"{name}__drawer_{k + 1}", coll, F, a, b, z0 + gap, h_top - tt - gap, -d, d * 0.7, B.front, M["vanity"],
                  M["groove"], travel)
    MB().box(u_c - w / 2 + B.front, -d + B.front * 3, z0 - B.led * 0.3, u_c + w / 2 - B.front, -d + B.front * 3 + B.led, z0,
             led_mat).obj(f"{name}__led", coll, F)
    bw, bd, bh = B.basin
    bu, bv = u_c, -d * 0.52
    basin = MB().rrect(bu, bv, bw, bd, h_top, h_top + bh, bd * 0.48, M["ceramic"], seg=10)
    basin.obj(f"{name}__basin", coll, F, bevel=(bh * 0.3, 4), smooth=50)
    tap = MB().cyl(bu + bw * 0.38, -d * 0.12, h_top, B.pipe * 0.5, B.tap_h, M["black"], seg=12)
    tap.cyl(bu + bw * 0.38, -d * 0.12, h_top + B.tap_h - B.pipe * 0.5, B.pipe * 0.4, B.tap_reach, M["black"], seg=12, axis="v")
    tap.obj(f"{name}__tap", coll, F, smooth=40)


def backlit_mirror(name, coll, F, u_c, z_c, w, h, B, M, led_mat):
    r = min(w, h) * 0.12
    prof = pc.rrect_pts(0, 0, w, h, r, 6)
    prof_uz = [(u_c + a, z_c + b) for a, b in prof]
    MB().prism(prof_uz, "u", -B.mirror_depth, -B.mirror_depth * 0.4, M["mirror"]).obj(f"{name}__glass", coll, F)
    halo = B.halo
    prof2 = [(u_c + a, z_c + b) for a, b in pc.rrect_pts(0, 0, w + halo * 2, h + halo * 2, r + halo, 6)]
    MB().prism(prof2, "u", -B.mirror_depth * 0.4, -B.mirror_depth * 0.2, led_mat).obj(f"{name}__halo", coll, F)


def glass_screen(name, coll, x0, y0, x1, y1, z_top, B, M):
    """Fixed glass panel standing on the floor from (x0, y0) to (x1, y1), black top profile + wall channel."""
    gt = B.glass
    along_x = abs(x1 - x0) >= abs(y1 - y0)
    if along_x:
        g = (min(x0, x1), y0 - gt / 2, 0, max(x0, x1), y0 + gt / 2, z_top)
        prof = (min(x0, x1), y0 - B.profile / 2, z_top - B.profile, max(x0, x1), y0 + B.profile / 2, z_top)
    else:
        g = (x0 - gt / 2, min(y0, y1), 0, x0 + gt / 2, max(y0, y1), z_top)
        prof = (x0 - B.profile / 2, min(y0, y1), z_top - B.profile, x0 + B.profile / 2, max(y0, y1), z_top)
    MB().box(*g, M["glass"]).obj(f"{name}__glass", coll)
    MB().box(*prof, M["black"]).obj(f"{name}__profile", coll)


def linear_drain(name, coll, x0, y0, x1, y1, B, M):
    w = B.drain
    along_x = abs(x1 - x0) >= abs(y1 - y0)
    if along_x:
        r = (min(x0, x1), y0 - w / 2, -0.002, max(x0, x1), y0 + w / 2, 0.002)
    else:
        r = (x0 - w / 2, min(y0, y1), -0.002, x0 + w / 2, max(y0, y1), 0.002)
    MB().box(*r, M["steel"]).obj(name, coll)


def towel_hooks(name, coll, F, u, z, B, M, towels=1):
    p = B.pipe
    mb = MB()
    for k in range(2):
        uu = u + (k - 0.5) * B.hook_spacing
        mb.cyl(uu, 0, z, p * 0.35, p * 2.2, M["black"], seg=8, axis="v")
        mb.cyl(uu, -p * 2.2, z, p * 0.35, p * 1.2, M["black"], seg=8)
    mb.obj(f"{name}__hooks", coll, F, smooth=40)
    tw, tl, tt = B.towel
    for k in range(towels):
        uu = u + (k - 0.5) * B.hook_spacing if towels > 1 else u - B.hook_spacing * 0.5
        t = MB().box(uu - tw / 2, -p * 2.0 - tt, z - tl, uu + tw / 2, -p * 2.0, z + p, M["towel"])
        t.obj(f"{name}__towel_{k + 1}", coll, F, bevel=(tt * 0.45, 3), smooth=50)
    return mb


# ---------------------------------------------------------------- shared layout
def leaf_panel(D, name, coll, F, u0, u1, z_top):
    B = D.furniture("bath")
    M = mats(D)
    MB().box(u0, -B.feature_t, 0, u1, 0, z_top, M["leaf"]).obj(name, coll, F)


def build(D, room_id, K, coll, lights, z_ceiling, F_wc, F_shower, F_vanity=None):
    """One toilet. F_wc: the WC wall; F_shower: the wall with the shower controls;
    F_vanity: the vanity wall (None = no vanity). K = [furniture.<room_id>], B = [furniture.bath].
    Screens, drains and downlights are given in plan coordinates [x, y]."""
    B = D.furniture("bath")
    M = mats(D)
    M["gold_back"] = materials.get(D, "niche_back")
    li = D.lighting
    led = materials.emission(D, "bath_led", li.kelvin, li.shelf_led_power_per_m / B.led)
    # shower: rain head, hand shower, mixer, screen, drain
    ru, rv = K.rain
    rx, ry, _ = F_shower.w(ru, -rv)
    rain_shower(f"{room_id}__rain_shower", coll, rx, ry, z_ceiling, B.rain_height, B, M)
    Fs = F_shower.sub(0, -B.feature_t)
    hand_shower(f"{room_id}__hand_shower", coll, Fs, K.hand_u, B.holder_z, B, M)
    mixer(f"{room_id}__mixer", coll, Fs, K.mixer_u, B.mixer_z, B, M)
    if K.screen:
        x0, y0, x1, y1 = K.screen
        glass_screen(f"{room_id}__screen", coll, x0, y0, x1, y1, B.screen_top, B, M)
    if K.drain:
        x0, y0, x1, y1 = K.drain
        linear_drain(f"{room_id}__drain", coll, x0, y0, x1, y1, B, M)
    # WC, health faucet, paper, lit niche above
    wc(f"{room_id}__wc", coll, F_wc, K.wc_u, B, M)
    health_faucet(f"{room_id}__health_faucet", coll, F_wc, K.wc_u + B.faucet_offset, B.faucet_z, B, M)
    paper_holder(f"{room_id}__paper", coll, F_wc, K.wc_u - B.paper_offset, B.paper_z, B, M)
    nw, nh, nd = K.niche
    niche(f"{room_id}__niche", coll, F_wc, K.wc_u, B.niche_z, nw, nh, nd, B, M, led)
    _niche_decor(D, room_id, coll, F_wc, K.wc_u, B.niche_z, nw, nd, M)
    # vanity + backlit mirror
    if F_vanity is not None:
        Bv = _with(B, vanity=getattr(K, "vanity", B.vanity), basin=getattr(K, "basin", B.basin),
                   mirror=getattr(K, "mirror", B.mirror))
        vanity(f"{room_id}__vanity", coll, F_vanity, K.vanity_u, Bv, M, led, B.drawer_travel)
        mw, mh = Bv.mirror
        backlit_mirror(f"{room_id}__mirror", coll, F_vanity, K.vanity_u, B.mirror_z, mw, mh, B, M, led)
        w, d, h = Bv.vanity[0], Bv.vanity[1], Bv.vanity[2]
        x, y, _ = F_vanity.w(K.vanity_u - w * 0.36, -d * 0.5)
        pc.place_model(ASSETS / "potted_plant_04" / "potted_plant_04.gltf", f"{room_id}__vanity_plant", coll, (x, y, h),
                       B.plant_small)
        x, y, _ = F_vanity.w(K.vanity_u + w * 0.4, -d * 0.35)
        _bottle(f"{room_id}__soap", coll, x, y, h, B, M)
        mx, my, _ = F_vanity.w(K.vanity_u, -d - B.mat[1] / 2 - B.gap * 8)
        pc.rug(f"{room_id}__bath_mat", coll, mx, my, B.mat[0], B.mat[1], B.mat[2], M["mat"], rot=F_vanity.rot)
    # towel hooks
    if getattr(K, "towel_hooks", None):
        hx, hy, nx, ny, hz = K.towel_hooks
        towel_hooks(f"{room_id}__towel", coll, Frame.on_wall(hx, hy, (nx, ny)), 0, hz, B, M, towels=1)
    # lights
    for k, (x, y) in enumerate(K.downlights, 1):
        fu.downlight(f"{room_id}__downlight_{k}", x, y, z_ceiling, D, coll, lights)
    return M


def _with(ns, **kw):
    from types import SimpleNamespace
    d = dict(vars(ns))
    d.update(kw)
    return SimpleNamespace(**d)


def _bottle(name, coll, x, y, z, B, M):
    h = B.bottle
    mb = MB().cyl(x, y, z, h * 0.22, h * 0.72, M["amber"], seg=20)
    mb.cyl(x, y, z + h * 0.72, h * 0.08, h * 0.12, M["black"], seg=10)
    mb.box(x - h * 0.03, y - h * 0.18, z + h * 0.84, x + h * 0.03, y, z + h * 0.9, M["black"])
    mb.cyl(x, y, z + h * 0.84, h * 0.04, h * 0.16, M["black"], seg=8)
    return mb.obj(name, coll, smooth=50)


def _niche_decor(D, room_id, coll, F, u_c, z0, w, depth, M):
    B = D.furniture("bath")
    tw, tl, tt = B.towel
    x, y, _ = F.w(u_c - w * 0.28, -depth * 0.5)
    MB().box(-w * 0.17, -depth * 0.3, 0, w * 0.17, depth * 0.3, tt * 2.2, M["towel"]).box(
        -w * 0.17, -depth * 0.3, tt * 2.2, w * 0.17, depth * 0.3, tt * 4.4, M["towel"]).obj(
        f"{room_id}__niche_towels", coll, Frame(x, y, F.rot, z0), bevel=(tt * 0.9, 3), smooth=50)
    for k, du in enumerate((0.02, 0.1)):
        x, y, _ = F.w(u_c + w * du, -depth * 0.5)
        _bottle(f"{room_id}__niche_bottle_{k + 1}", coll, x, y, z0, B, M)
    x, y, _ = F.w(u_c + w * 0.33, -depth * 0.5)
    pc.place_model(ASSETS / "fern_02" / "fern_02.gltf", f"{room_id}__niche_plant", coll, (x, y, z0), B.plant_small * 1.3,
                   variant="_b")
