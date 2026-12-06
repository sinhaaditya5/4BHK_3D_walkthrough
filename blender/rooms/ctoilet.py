"""Common toilet (Phase 2, room 6): as the master toilet but with no glass
screen (D5 and D6 both swing in, as approved). The WC and a compact basin sit
on the x = 27'-2½" wall outside both door swings; the shower is in the alcove
with the leaf tile on its end wall. Sizes: [furniture.bath] + [furniture.ctoilet].
"""
from __future__ import annotations

import bath
from pieces import Frame


def build(D, coll, lights):
    K = D.furniture("ctoilet")
    r = D.room["ctoilet"]
    xw = D.wall["alcove_S"].rect[2]           # WC wall face (27'-2½")
    ye = D.wall["ctoilet_E"].rect[3]          # D5 wall face (23'-4")
    ya = D.wall["alcove_W"].rect[1]           # alcove end wall face (31'-9")
    F_wc = Frame.on_wall(xw, ye, (1, 0))      # u = y - 23'-4"
    F_sh = Frame.on_wall(xw, ya, (0, -1))     # u = x - 27'-2½"
    width = D.wall["kids_S"].rect[0] - xw
    bath.leaf_panel(D, "ctoilet__leaf_tile", coll, F_sh, 0, width, r.ceiling - r.cove.drop)
    bath.build(D, "ctoilet", K, coll, lights, r.ceiling, F_wc, F_sh, F_wc)
