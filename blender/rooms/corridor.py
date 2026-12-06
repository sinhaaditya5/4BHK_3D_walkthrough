"""Arch corridor (Phase 2, room 11): a walnut wall console with brass legs and a
print over it on the east wall, facing the niche shutters; slim LED cove (shell).
Styled to match the home. Sizes: [furniture.corridor]."""
from __future__ import annotations

import pathlib

import art
import furniture as fu
import materials
import pieces as pc
import shell
from pieces import MB, Frame

ASSETS = pathlib.Path(__file__).resolve().parents[2] / "assets" / "models"


def build(D, coll, lights):
    K = D.furniture("corridor")
    room = D.room["corridor"]
    M = {k: materials.get(D, f) for k, f in {"walnut": "walnut", "gold": "gold", "black": "black_matte"}.items()}
    ye = D.wall["guest_E"].rect[3]            # east wall face (12'-1")
    F = Frame.on_wall(K.console_x, ye, (0, 1))
    w, d, h = K.console
    t = d * 0.08
    mb = MB().box(-w / 2, -d, h - t, w / 2, 0, h, M["walnut"]).box(-w / 2 + t, -d + t, h * 0.25, w / 2 - t, -t, h * 0.25 + t,
                                                                    M["walnut"])
    for s in (-1, 1):
        mb.box(s * (w / 2 - t * 2) - t / 2, -d + t, 0, s * (w / 2 - t * 2) + t / 2, -t, h - t, M["gold"])
    mb.obj("corridor__console", coll, F, bevel=(t * 0.2, 1))
    vh = K.vase_height
    x, y, _ = F.w(-w * 0.3, -d * 0.5)
    pc.place_model(ASSETS / "ceramic_vase_03" / "ceramic_vase_03.gltf", "corridor__vase", coll, (x, y, h), vh)
    x, y, _ = F.w(w * 0.25, -d * 0.5)
    pc.books("corridor__books", coll, x, y, h, [(0.28, 0.2, 0.035), (0.26, 0.19, 0.03)], [M["black"], M["walnut"]], rot=F.rot)
    aw, ah, az = K.art
    img = art.image("corridor_art", art.abstract(1000, 700, seed=8))
    pc.framed_art("corridor__art", coll, F, 0, az, aw, ah, d * 0.12, d * 0.1, M["black"], art.canvas_material("corridor_art", img))
    for k, (px, py) in enumerate(shell.band_centreline(D, room), 1):
        fu.downlight(f"corridor__downlight_{k}", px, py, room.ceiling - room.cove.drop, D, coll, lights)
