"""Master toilet (Phase 2, room 4): no entrance door (open under beam B1), the
shower behind a fixed glass screen at the vent end, a wall-hung WC under a lit
niche, a floating vanity with a backlit mirror by the entrance. Everything is on
the north wall (the partition to the master bedroom), as in the web walkthrough.
Sizes: [furniture.bath] + [furniture.mtoilet]. Called by build.py.
"""
from __future__ import annotations

import bath
from pieces import Frame


def build(D, coll, lights):
    K = D.furniture("mtoilet")
    r = D.room["mtoilet"]
    xn = D.wall["mtoilet_N"].rect[0]          # north wall face (7'-5")
    yw = D.wall["W_master"].rect[1]           # west wall face (30'-1")
    F = Frame.on_wall(xn, yw, (-1, 0))        # u = 30'-1" - y
    bath.leaf_panel(D, "mtoilet__leaf_tile", coll, F, K.shower[0], K.shower[1], r.ceiling - r.cove.drop)
    bath.build(D, "mtoilet", K, coll, lights, r.ceiling, F, F, F)
