"""Guest toilet (Phase 2, room 8), 9'-7" x 4'-11": WC and lit niche on the west
(outer) wall, the shower at the south end behind a fixed glass screen with the
leaf tile on its end wall, the vanity on the east partition opposite (clear of
D10's swing), as in the web walkthrough. Sizes: [furniture.bath] + [furniture.gtoilet].
"""
from __future__ import annotations

import bath
from pieces import Frame


def build(D, coll, lights):
    K = D.furniture("gtoilet")
    r = D.room["gtoilet"]
    xs = D.wall["stair_N"].rect[2]            # south end wall face (52'-5")
    yw = D.wall["guest_W"].rect[1]            # west wall face (27'-2")
    ye = D.wall["gtoilet_E"].rect[3]          # east partition face (22'-3")
    xn = D.wall["guest_S"].rect[0]            # north wall face, D10 (62'-0")
    F_wc = Frame.on_wall(xs, yw, (0, -1))     # u = x - 52'-5"
    F_sh = Frame.on_wall(xs, ye, (1, 0))      # u = y - 22'-3"
    F_v = Frame.on_wall(xn, ye, (0, 1))       # u = 62'-0" - x
    bath.leaf_panel(D, "gtoilet__leaf_tile", coll, F_sh, 0, yw - ye, r.ceiling - r.cove.drop)
    bath.build(D, "gtoilet", K, coll, lights, r.ceiling, F_wc, F_sh, F_v)
