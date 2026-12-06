"""Utility area (Phase 2, room 11): counter with a utility sink under the 3'-4"
window W4, a front-loading washer, a tall store cabinet, a ceiling drying rack.
Beam B3 crosses overhead at 7'-11". Sizes: [furniture.utility]."""
from __future__ import annotations

import furniture as fu
import materials
import pieces as pc
import shell
from pieces import MB, Frame


def build(D, coll, lights):
    K = D.furniture("utility")
    room = D.room["utility"]
    M = {k: materials.get(D, f) for k, f in {"greige": "cabinet_greige", "top": "marble_counter", "steel": "steel", "white": "ceramic_white",
                                               "black": "black_matte", "glass": "glass_frosted", "interior": "cabinet_interior"}.items()}
    ye = D.wall["E"].rect[3]                  # east wall face (9")
    xs = D.wall["S"].rect[2]                  # south wall face (9")
    x0, x1, dp, h = K.counter
    F = Frame.on_wall(0, ye, (0, 1))          # u = -x (facing the east wall, +u runs south)
    t = dp * 0.04
    MB().box(-x1, -dp + t * 3, 0, -x0, 0, h - t, M["greige"]).obj("utility__counter_body", coll, F)
    top = MB().box(-x1, -dp, h - t, -x0, 0, h, M["top"]).obj("utility__counter_top", coll, F, bevel=(t * 0.2, 1))
    sw, sd, sdep = K.sink
    su = -K.sink_x
    MB().box(su - sw / 2, -dp / 2 - sd / 2, h - sdep, su + sw / 2, -dp / 2 + sd / 2, h + 0.002, M["steel"]).obj("utility__sink", coll, F)
    MB().cyl(su, -t * 2, h, t * 0.5, sdep * 1.4, M["steel"], seg=12).cyl(su, -t * 2, h + sdep * 1.3, t * 0.4, sd * 0.4, M["steel"],
                                                                     seg=12, axis="v").obj("utility__tap", coll, F, smooth=40)
    ww, wd, wh = K.washer
    wu = -K.washer_x
    MB().box(wu - ww / 2, -wd, 0, wu + ww / 2, 0, wh, M["white"]).obj("utility__washer", coll, F, bevel=(ww * 0.03, 3))
    MB().cyl(wu, -wd, wh * 0.45, ww * 0.3, t, M["steel"], seg=40, axis="v").cyl(wu, -wd - t * 0.5, wh * 0.45, ww * 0.24, t,
                                                                                 M["glass"], seg=40, axis="v").obj(
        "utility__washer_door", coll, F, smooth=40)
    MB().box(wu - ww * 0.35, -wd - t * 0.2, wh * 0.82, wu + ww * 0.35, -wd + 0.001, wh * 0.92, M["black"]).obj("utility__washer_panel", coll, F)
    sw2, sd2, sh2 = K.store
    Fs = Frame.on_wall(xs, K.store_y, (1, 0))
    MB().box(-sw2 / 2, -sd2, 0, sw2 / 2, 0, sh2, M["interior"]).obj("utility__store", coll, Fs)
    for k, s in enumerate((-1, 1), 1):
        a, b = (-sw2 / 2, -0.002) if s < 0 else (0.002, sw2 / 2)
        pc.hinged_leaf(f"utility__store__door_{k}", coll, Fs, a, b, t, sh2 - t, -sd2 - t * 0.8, t * 0.8, M["greige"], s < 0,
                       D.furniture("kitchen").door_swing_deg,
                       extra=lambda mb, a=a, b=b, s=s: mb.box((b - t * 3) if s < 0 else (a + t * 2), -sd2 - t * 2.5, sh2 * 0.45,
                                                              (b - t * 2) if s < 0 else (a + t * 3), -sd2 - t * 0.8, sh2 * 0.6,
                                                              M["black"]))
    rl, rw, rh = K.rack
    rx, ry = K.rack_centre
    rack = MB()
    for k in range(5):
        y = ry - rw / 2 + rw * k / 4
        rack.cyl(rx - rl / 2, y, rh, t * 0.25, rl, M["steel"], seg=8, axis="u")
    for s in (-1, 1):
        rack.box(rx + s * rl * 0.4 - t * 0.2, ry - rw / 2, rh, rx + s * rl * 0.4 + t * 0.2, ry + rw / 2, rh + t * 0.4, M["steel"])
        rack.cyl(rx + s * rl * 0.4, ry, rh, t * 0.15, room.ceiling - rh, M["steel"], seg=8)
    rack.obj("utility__drying_rack", coll, smooth=40)
    _ = top
    fu.downlight("utility__downlight_1", K.downlight[0], K.downlight[1], room.ceiling, D, coll, lights)
    shell.portals(D, lights, ["W4"])
