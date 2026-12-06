"""Balcony / sitting area (Phase 2, room 10): deck floor and railing (shell and
exterior), the planter as drawn (2'-8" x 2'-10" given; 2'-0" high assumed) with
ferns, two outdoor armchairs and a small table, potted plants. Styled to match
the home. Sizes: [furniture.balcony]."""
from __future__ import annotations

import math
import pathlib

import furniture as fu
import materials
import pieces as pc
from pieces import MB, Frame

ASSETS = pathlib.Path(__file__).resolve().parents[2] / "assets" / "models"


def build(D, coll, lights):
    K = D.furniture("balcony")
    M = {k: materials.get(D, f) for k, f in {"stone": "stone_planter", "soil": "soil", "fabric": "boucle_cream",
                                               "wood": "wood_walnut", "legs": "wood_walnut", "marble": "marble_console",
                                               "black": "black_matte"}.items()}
    x0, y0, x1, y1, h = K.planter
    t = K.planter_wall
    MB().box(x0, y0, 0, x1, y1, h, M["stone"]).obj("balcony__planter", coll, bevel=(t * 0.2, 1))
    MB().box(x0 + t, y0 + t, h - t, x1 - t, y1 - t, h + 0.002, M["soil"]).obj("balcony__soil", coll)
    # a fern in the planter, sized so its fronds stay inside the railing
    # (the CC0 shrub_01 is a 4.4 m hedge row: at planter height it ran past the railing)
    pc.place_model(ASSETS / "fern_02" / "fern_02.gltf", "balcony__planter_plant", coll,
                   ((x0 + x1) / 2, (y0 + y1) / 2, h), h * 0.75, variant="_a")
    for k, (cx, cy, deg) in enumerate(K.chairs, 1):
        a = math.radians(deg)
        pc.armchair(f"balcony__chair_{k}", coll, Frame.on_wall(cx, cy, (math.cos(a), math.sin(a))), K.armchair, M)
    d, th, tt = K.table
    tx, ty = K.table_centre
    pc.round_table("balcony__table", coll, tx, ty, d, th, tt, M["marble"], M["black"], base="pedestal")
    pc.place_model(ASSETS / "potted_plant_04" / "potted_plant_04.gltf", "balcony__table_plant", coll, (tx, ty, th), th * 0.5)
    for k, (px, py, ph) in enumerate(K.plants, 1):
        pc.place_model(ASSETS / "potted_plant_01" / "potted_plant_01.gltf", f"balcony__plant_{k}", coll, (px, py, 0), ph,
                       rot=k * 1.3)
    for k, (x, y) in enumerate(K.downlights, 1):
        fu.downlight(f"balcony__downlight_{k}", x, y, D.room["balcony"].ceiling, D, coll, lights)
