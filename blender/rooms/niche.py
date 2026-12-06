"""Storage niche behind the 8' sliding shutters D12 (Phase 2, room 11): oak
shelving on the back wall with linens, boxes and shoes, one downlight. Sizes:
[furniture.niche]."""
from __future__ import annotations

import furniture as fu
import materials
import pieces as pc
from pieces import MB, Frame


def build(D, coll, lights):
    K = D.furniture("niche")
    room = D.room["niche"]
    li = D.lighting
    M = {k: materials.get(D, f) for k, f in {"walnut": "oak", "linen": "linen_white", "beige": "cloth_beige", "grey": "cloth_grey",
                                               "box": "ceramic_white", "black": "black_matte"}.items()}
    ls = D.furniture("living").led_strip
    led = materials.emission(D, "niche_strip", li.kelvin, li.shelf_led_power_per_m / ls)
    x0, x1 = D.wall["stair_N"].rect[2], D.wall["guest_S"].rect[0]
    yb = D.wall["gtoilet_E"].rect[1]          # back wall face (21'-10½")
    F = Frame.on_wall(x0, yb, (0, -1))        # u = x - 52'-5"
    S = K.shelves
    n = max(1, round((x1 - x0) / K.bay))
    bw = (x1 - x0) / n
    bx, bd, bh = K.box_size
    for k in range(n):
        tops = pc.open_shelves(f"niche__bay_{k + 1}", coll, F, k * bw, (k + 1) * bw, S.depth, S.bottom, S.top, S.count, S.t, M, led, ls)
        for j, z in enumerate(tops):
            x, y, _ = F.w((k + 0.5) * bw, -S.depth * 0.5)
            m = [M["linen"], M["beige"], M["grey"], M["box"]][(j + k) % 4]
            if j == 0:
                for i in range(3):
                    xx, yy, _ = F.w(k * bw + bw * (0.2 + 0.3 * i), -S.depth * 0.45)
                    sw, sl, sh = K.shoe
                    MB().box(-sw / 2, -sl / 2, 0, sw / 2, sl / 2, sh, M["black"]).obj(f"niche__shoe_{k}_{i}", coll,
                                                                               Frame(xx, yy, F.rot, z), bevel=(sw * 0.3, 2), smooth=40)
            elif (j + k) % 4 == 3:
                MB().box(-bx / 2, -bd / 2, 0, bx / 2, bd / 2, bh, m).obj(f"niche__box_{k}_{j}", coll, Frame(x, y, F.rot, z),
                                                                     bevel=(0.004, 1))
            else:
                MB().box(-bx / 2, -bd / 2, 0, bx / 2, bd / 2, bh * 0.45, m).box(-bx / 2, -bd / 2, bh * 0.45, bx / 2, bd / 2, bh * 0.9,
                                                                                m).obj(f"niche__linen_{k}_{j}", coll,
                                                                                       Frame(x, y, F.rot, z), bevel=(bh * 0.12, 3),
                                                                                       smooth=50)
    fu.downlight("niche__downlight_1", (x0 + x1) / 2, (room.polygon[0][1] + yb) / 2, room.ceiling, D, coll, lights)
