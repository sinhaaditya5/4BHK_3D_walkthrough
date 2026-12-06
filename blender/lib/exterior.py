"""Outside the flat: roof/sunshade slab, building below, ground, tree masses,
balcony railing, and the Sky Texture world with the Patna sun. All sizes from
dimensions.toml ([exterior], [roof], [levels]); everything is a low-poly placeholder.
"""
from __future__ import annotations

import math
import random

import bpy
from mathutils import Vector

import geo
import materials
import sun


def build(D, coll, lights_coll):
    lv, ex = D.levels, D.exterior
    ext = materials.get(D, "paint_ext")

    # roof / sunshade: the dashed outline, minus what the rooms' ceilings already cover
    rf = D.roof
    sx0, sx1 = rf.stair_split_x
    y_east = -rf.east_projection
    guest_w = D.wall["guest_W"].rect[3] + rf.west_projection_guest
    stair_w = D.wall["stair_W"].rect[3]
    outline = [(0.0, y_east, sx0, rf.west_edge_main), (sx0, y_east, sx1, stair_w), (sx1, y_east, rf.north_edge, guest_w)]
    indoor = lambda x, y: D.room_at(x, y) is not None or D.wall_at(x, y) is not None  # noqa: E731
    xs, ys, cov = geo.cells(outline + [w.rect for w in D.walls] + [r.bbox for r in D.rooms],
                            keep=lambda x, y: any(a <= x <= c and b <= y <= d for a, b, c, d in outline) and not indoor(x, y))
    geo.cells_slab("EXT_roof_overhang", xs, ys, cov, lv.ceiling, lv.ceiling + lv.slab, coll, ext)

    # floors below: one block under the footprint
    fx = [w.rect for w in D.walls] + [r.bbox for r in D.rooms]
    x0, y0 = min(r[0] for r in fx), min(r[1] for r in fx)
    x1, y1 = max(r[2] for r in fx), max(r[3] for r in fx)
    inset = ex.building_below_inset
    geo.box("EXT_building_below", x0 + inset, y0 + inset, -lv.ground_below_floor, x1 - inset, y1 - inset, -lv.slab,
            coll, materials.get(D, "building"))

    # ground
    g = ex.ground_size / 2
    geo.box("EXT_ground", -g, -g, -lv.ground_below_floor - lv.slab, g, g, -lv.ground_below_floor, coll,
            materials.get(D, "ground"))

    # trees: trunk + a cluster of canopy blobs (lumpy silhouette)
    trunk_m, leaf_m = materials.get(D, "trunk"), materials.get(D, "tree")
    rnd = random.Random(11)
    for k, (tx, ty, th, cr) in enumerate(ex.trees):
        zg = -lv.ground_below_floor
        trunk_h = th - cr * 1.6
        geo.cylinder(f"EXT_tree_{k}_trunk", ex.trunk_radius, trunk_h, 8, coll, trunk_m, (tx, ty, zg))
        for j in range(7):
            a = rnd.uniform(0, 2 * math.pi)
            rr = 0 if j == 0 else rnd.uniform(0.35, 0.7)
            s_ = 1.0 if j == 0 else rnd.uniform(0.45, 0.7)
            dz = 0 if j == 0 else rnd.uniform(-0.45, 0.25)
            geo.ico(f"EXT_tree_{k}_canopy_{j}", cr * s_, ex.canopy_detail, coll, leaf_m,
                    (tx + math.cos(a) * rr * cr, ty + math.sin(a) * rr * cr, zg + th - cr + dz * cr), scale=(1, 1, 0.85))

    _balcony_railing(D, coll)
    _world(D, lights_coll)


def _balcony_railing(D, coll):
    lv, win = D.levels, D.windows
    r = D.room["balcony"]
    black = materials.get(D, "frame_black")
    bar, sp, h = win.railing_bar, win.railing_spacing, lv.balcony_railing_height
    xmax = max(x for x, _ in r.polygon)
    ys = [y for x, y in r.polygon if abs(x - xmax) < 1e-6]
    y0, y1 = min(ys), max(ys)
    xs_w = [x for x, y in r.polygon if abs(y - y1) < 1e-6]
    x0w = min(xs_w)
    parts = [(xmax - bar, y0, h - bar, xmax, y1, h), (xmax - bar, y0, sp, xmax, y1, sp + bar),
             (x0w, y1 - bar, h - bar, xmax - bar, y1, h), (x0w, y1 - bar, sp, xmax - bar, y1, sp + bar)]
    n = max(2, math.floor((y1 - y0) / sp))
    for k in range(n + 1):
        y = y0 + (y1 - y0 - bar) * k / n
        parts.append((xmax - bar, y, 0, xmax, y + bar, h))
    m = max(1, math.floor((xmax - x0w) / sp))
    for k in range(m):
        x = x0w + (xmax - bar - x0w) * k / m
        parts.append((x, y1 - bar, 0, x + bar, y1, h))
    geo.boxes("EXT_balcony_railing", parts, coll, black)


def _world(D, lights_coll):
    s = D.sun
    scene = bpy.context.scene
    world = bpy.data.worlds.new("WORLD_patna")
    scene.world = world
    if world.node_tree is None:
        world.use_nodes = True
    nt = world.node_tree
    bg = nt.nodes.get("Background") or nt.nodes.new("ShaderNodeBackground")
    out = nt.nodes.get("World Output") or nt.nodes.new("ShaderNodeOutputWorld")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = s.sky_type
    el, az = sun.position(D)
    sky.sun_disc = False
    sky.sun_elevation = max(el, 0.0)
    d = sun.direction(D)
    sky.sun_rotation = math.atan2(d[0], d[1])     # sky puts the sun at (sin r, cos r): tested with a marker at +X
    sky.air_density = s.air
    sky.aerosol_density = s.aerosol
    sky.ozone_density = s.ozone
    sky.altitude = D.levels.ground_below_floor
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = s.sky_strength
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    ld = bpy.data.lights.new("SUN", "SUN")
    ld.energy = s.strength
    ld.angle = math.radians(s.angle_deg)
    ld.use_temperature = True
    ld.temperature = 4300 if el > math.radians(10) else 3600     # low afternoon sun reads warm
    ob = bpy.data.objects.new("SUN", ld)
    ob.rotation_euler = Vector(d).to_track_quat("Z", "Y").to_euler()
    lights_coll.objects.link(ob)
    print(f"SUN Patna {s.date} {s.time} IST: elevation {math.degrees(el):.1f}°, azimuth {math.degrees(az):.1f}° from N")
    return ob
