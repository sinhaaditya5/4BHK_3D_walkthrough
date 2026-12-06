"""Lobby outside the master, kids' and common-toilet doors (Phase 2, room 11):
slim LED cove (shell), a small print on the pier beside D1, downlights.
Sizes: [furniture.lobby]."""
from __future__ import annotations

import art
import furniture as fu
import materials
import pieces as pc
import shell
from pieces import Frame


def build(D, coll, lights):
    K = D.furniture("lobby")
    room = D.room["lobby"]
    M = {"black": materials.get(D, "black_matte")}
    xs = D.wall["alcove_S"].rect[2]           # south side face (27'-2½"), D1 in it
    d1 = D.opening["D1"]
    pier_y = (room.polygon[0][1] + min(d1.a0, d1.a1)) / 2      # between the living edge and D1
    aw, ah, az = K.art
    img = art.image("lobby_art", art.misty_hills(500, 700, seed=3))
    pc.framed_art("lobby__art", coll, Frame.on_wall(xs, pier_y, (1, 0)), 0, az, aw, ah, 0.03, 0.025, M["black"],
                  art.canvas_material("lobby_art", img))
    for k, (px, py) in enumerate(shell.band_centreline(D, room), 1):
        fu.downlight(f"lobby__downlight_{k}", px, py, room.ceiling - room.cove.drop, D, coll, lights)
