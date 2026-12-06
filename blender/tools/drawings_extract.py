"""Part C, step 1: measure the BUILT model for the drawings (inside Blender).

    ./blender/run.sh blender/tools/drawings_extract.py [-- --rooms living,kids] [--no-render]

Everything comes from out/blend/house.blend, not from the TOML:
  plan       bmesh.ops.bisect_plane of every wall, frame, window and fixed piece
             at [drawings].plan_cut (4'-0"): vector segments; furniture below the
             cut as its top-view outline (2D convex hull of the mesh); door leaves
             drawn open with their swing arcs from the pivots in the model;
             clear sizes, wall thicknesses and opening jambs by ray casts.
  ceiling    items above [drawings].ceiling_items_above (coves, beams, lamps,
             fans, chandelier): outlines + their lowest point; ceiling height,
             cove drop and width, beam underside measured by rays.
  elevations one per side (N, E, S, W) seen from inside: an orthographic
             Freestyle line render (hidden lines off) at [drawings].elev_px_per_m,
             cut through the room so the half nearest the wall is drawn,
             plus the openings and furniture heights on that wall for dimensions.
Writes out/drawings/model.json and out/drawings/elev/<room>_<side>.png.
blender/tools/drawings.py then draws the sheets (reportlab).
"""
from __future__ import annotations

import argparse
import json
import math
import pathlib
import subprocess
import sys
import tomllib

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "lib"))
sys.path.insert(0, str(HERE))

import bmesh  # noqa: E402
import bpy  # noqa: E402
from mathutils import Vector, geometry  # noqa: E402

import camera  # noqa: E402
import check_numbers as cn  # noqa: E402
import common  # noqa: E402
import dims  # noqa: E402

OUT = common.ROOT / "out" / "drawings"
SIDES = {  # view direction, image-right direction, which bbox edge is the wall
    "N": ((1, 0, 0), (0, -1, 0)),
    "S": ((-1, 0, 0), (0, 1, 0)),
    "E": ((0, -1, 0), (-1, 0, 0)),
    "W": ((0, 1, 0), (1, 0, 0)),
}
NOT_FURNITURE = ("cove", "led", "lip", "moulding", "skirting", "grille", "slot", "line_", "strip", "glow", "downlight",
                 "cloud", "panel_wall", "wallpaper", "grid", "pillow", "cushion", "throw", "lumbar", "vase", "book",
                 "candle", "frame", "picture", "towel", "bag", "box_", "figure", "tray", "decor", "remote", "mat")
SKIP_PLAN = ("FLOOR_", "CEIL_", "THRESHOLD", "skirting", "__seat_")
NOISY = ("fern", "leaves", "leaf", "plant", "pachira", "anthurium", "calathea", "potted", "cloth", "garment", "shrub",
         "flower", "bouquet")


def wbox(o):
    cs = [o.matrix_world @ Vector(c) for c in o.bound_box]
    return [min(c[i] for c in cs) for i in range(3)], [max(c[i] for c in cs) for i in range(3)]


def r4(v):
    return round(float(v), 4)


def section_segments(o, z):
    """World XY segments where the plane z cuts the object's (evaluated) mesh."""
    dg = bpy.context.evaluated_depsgraph_get()
    ev = o.evaluated_get(dg)
    me = ev.to_mesh()
    bm = bmesh.new()
    bm.from_mesh(me)
    ev.to_mesh_clear()
    bm.transform(o.matrix_world)
    res = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, z),
                                 plane_no=(0, 0, 1), dist=1e-6)
    segs = []
    for e in res["geom_cut"]:
        if isinstance(e, bmesh.types.BMEdge):
            a, b = e.verts[0].co, e.verts[1].co
            if (a.xy - b.xy).length > 1e-4:
                segs.append([r4(a.x), r4(a.y), r4(b.x), r4(b.y)])
    bm.free()
    return segs


def hull(o):
    dg = bpy.context.evaluated_depsgraph_get()
    ev = o.evaluated_get(dg)
    me = ev.to_mesh()
    mw = o.matrix_world
    pts = [(mw @ v.co).xy for v in me.vertices]
    ev.to_mesh_clear()
    if len(pts) < 3:
        return None
    idx = geometry.convex_hull_2d(pts)
    return [[r4(pts[i].x), r4(pts[i].y)] for i in idx]


def in_window(lo, hi, win):
    return lo[0] <= win[2] and hi[0] >= win[0] and lo[1] <= win[3] and hi[1] >= win[1]


def room_objects(rid):
    c = bpy.data.collections.get(f"ROOM_{rid}")
    return [o for o in c.all_objects if o.type == "MESH" and not o.hide_render] if c else []


def kind_of(name):
    n = name.lower()
    for k in ("chandelier", "pendant", "fan", "downlight", "spot", "slot", "cove", "cloud", "line", "beam", "ac", "track"):
        if k in n:
            return k
    return "fixture"


# ----------------------------------------------------------------- plan
def plan(D, rm, G, walls_bvh, z):
    x0, y0, x1, y1 = rm.bbox
    m = G["window_margin"]
    win = [x0 - m, y0 - m, x1 + m, y1 + m]
    cut_objs = [o for o in bpy.data.collections["SHELL"].all_objects] + \
               [o for o in bpy.data.collections["OPENINGS"].all_objects]
    segs = {"wall": [], "opening": [], "fixed": []}
    for o in cut_objs:
        if o.type != "MESH" or o.hide_render or o.name.startswith(SKIP_PLAN):
            continue
        if "hinge_axis" in o.keys() or "slide_axis" in o.keys() or o.parent and "hinge_axis" in o.parent.keys():
            continue                                   # door leaves are drawn open, below
        lo, hi = wbox(o)
        if not (lo[2] < z < hi[2]) or not in_window(lo, hi, win):
            continue
        key = "wall" if o.name.startswith(("WALL_", "BEAM_")) else "opening"
        segs[key] += section_segments(o, z)
    furn = []
    for o in room_objects(rm.id):
        if o.name.startswith(SKIP_PLAN) or "hinge_axis" in o.keys() and o.name.startswith("DOOR_"):
            continue
        lo, hi = wbox(o)
        if lo[2] >= z or (hi[0] - lo[0]) * (hi[1] - lo[1]) < G["min_outline_area"]:
            continue
        if hi[2] > z and not o.name.lower().startswith(tuple(NOISY)):
            segs["fixed"] += section_segments(o, z)    # tall pieces (wardrobes, panels) are cut too
        h = hull(o)
        if h:
            furn.append({"name": o.name, "hull": h, "top": r4(hi[2]),
                         "soft": any(k in o.name.lower() for k in NOISY + ("rug", "curtain", "drape"))})
    # doors drawn open at 90 degrees with the swing arc
    swings = []
    for o in bpy.data.objects:
        if not o.name.startswith("DOOR_") or "hinge_axis" not in o.keys():
            continue
        lo, hi = wbox(o)
        if not in_window(lo, hi, win):
            continue
        h = o.matrix_world.translation
        # closed leaf direction from the hinge to the far corner of the leaf
        far = max((o.matrix_world @ Vector(c) for c in o.bound_box), key=lambda p: (p.xy - h.xy).length)
        r = (far.xy - h.xy).length
        a_closed = math.degrees(math.atan2(far.y - h.y, far.x - h.x))
        sgn = int(o["swing_sign"])
        swings.append({"id": o.get("plan_id", o.name), "hinge": [r4(h.x), r4(h.y)], "r": r4(r),
                       "a_closed": round(a_closed, 2), "a_open": round(a_closed + 90 * sgn, 2)})
    # sliders / shutters: their cut is enough (they stay closed in plan)
    # clear sizes through the middle, by rays at the cut height
    clear = {}
    for axis in ("x", "y"):
        lo_c, hi_c = (y0, y1) if axis == "x" else (x0, x1)
        # the first station (middle out) where the ray stops at a wall on both sides, not in a door or arch
        for f in (0.5, 0.4, 0.6, 0.3, 0.7, 0.2, 0.8):
            c = lo_c + (hi_c - lo_c) * f
            ivs = cn.intervals(rm.polygon, axis, c)
            if not ivs:
                continue
            a, b = max(ivs, key=lambda t: t[1] - t[0])
            mid = (a + b) / 2
            hits = [(cn.cast(walls_bvh, cn.P(axis, mid, c, zz), cn.P(axis, 1, 0, 0)),
                     cn.cast(walls_bvh, cn.P(axis, mid, c, zz), cn.P(axis, -1, 0, 0))) for zz in (z, z * 0.25)]
            dp, dn = hits[0]
            if dp and dn and abs(dp + dn - (b - a)) <= G["clear_match"] and \
                    all(h[0] and h[1] and abs(h[0] + h[1] - dp - dn) <= G["clear_match"] for h in hits):
                clear[axis] = {"at": r4(c), "from": r4(mid - dn), "to": r4(mid + dp), "len": r4(dp + dn),
                               "plan": r4(b - a)}
                break
        if axis not in clear:                           # open on that side (lobby, corridor ends): outline size
            c = (lo_c + hi_c) / 2
            ivs = cn.intervals(rm.polygon, axis, c)
            if ivs:
                a, b = max(ivs, key=lambda t: t[1] - t[0])
                clear[axis] = {"at": r4(c), "from": r4(a), "to": r4(b), "len": r4(b - a), "plan": r4(b - a), "open": True}
    # openings on this room's walls: measured jambs, offset from the nearest room corner
    ops = []
    for o in D.openings:
        w = o.wall
        if rm.id not in w.rooms:
            continue
        ax = w.axis
        cl = w.start[1] if ax == "x" else w.start[0]
        lo_, hi_ = sorted((o.a0, o.a1))
        mid = (lo_ + hi_) / 2
        zm = (o.sill + o.head) / 2 if o.kind != "arch" else D.levels.door_head / 2

        def along(sgn):
            ds = [cn.cast(walls_bvh, cn.P(ax, mid, cl + k * w.thickness / 4, zm), cn.P(ax, sgn, 0, 0), o.width)
                  for k in (-1, 1)]
            ds = [d for d in ds if d is not None]
            return min(ds) if ds else None
        dp, dn = along(1), along(-1)
        if dp is None or dn is None:
            continue
        j0, j1 = mid - dn, mid + dp
        # only openings in this room's own edges (a long outer wall serves many rooms)
        n_ = len(rm.polygon)
        edges = []
        for k in range(n_):
            p_, q_ = rm.polygon[k], rm.polygon[(k + 1) % n_]
            on = (lambda pt: abs((pt[1] if ax == "x" else pt[0]) - cl) <= w.thickness / 2 + 0.01)
            if on(p_) and on(q_):
                ea, eb = sorted((p_[0], q_[0]) if ax == "x" else (p_[1], q_[1]))
                edges.append((ea, eb))
        if not any(min(j1, eb) - max(j0, ea) > 0.01 for ea, eb in edges):
            continue
        up = cn.cast(walls_bvh, cn.P(ax, mid, cl, zm), (0, 0, 1), 5.0)
        down = cn.cast(walls_bvh, cn.P(ax, mid, cl, zm), (0, 0, -1), 5.0)
        # nearest room corner on this wall line
        coords = [v for e in edges for v in e]
        near = None
        if coords:
            cands = [(abs(j0 - q), j0, q) for q in coords] + [(abs(j1 - q), j1, q) for q in coords]
            near = min(cands)
        ops.append({"id": o.id, "kind": o.kind, "wall": w.id, "axis": ax, "line": r4(cl), "thickness": r4(w.thickness),
                    "j0": r4(j0), "j1": r4(j1), "width": r4(j1 - j0),
                    "head": r4(zm + up) if up is not None else None,
                    "sill": r4(max(zm - down, 0.0)) if down is not None else 0.0,
                    "from_corner": r4(near[0]) if near else None, "corner": r4(near[2]) if near else None})
    # wall thicknesses (measured) for walls around the room
    thick = []
    for w in D.walls:
        if rm.id not in w.rooms:
            continue
        ax = w.axis
        cl = w.start[1] if ax == "x" else w.start[0]
        lo_, hi_ = sorted((w.start[0], w.end[0]) if ax == "x" else (w.start[1], w.end[1]))
        cuts = sorted((min(o.a0, o.a1), max(o.a0, o.a1)) for o in w.openings)
        free, cur = [], lo_ + w.thickness
        for a, b in cuts:
            if a > cur:
                free.append((cur, a))
            cur = max(cur, b)
        if hi_ - w.thickness > cur:
            free.append((cur, hi_ - w.thickness))
        if not free:
            continue
        a, b = max(free, key=lambda t: t[1] - t[0])
        mm_ = (a + b) / 2
        off = w.thickness / 2 + 0.3
        d1 = cn.cast(walls_bvh, cn.P(ax, mm_, cl - off, z), (0, 1, 0) if ax == "x" else (1, 0, 0), 1.0)
        d2 = cn.cast(walls_bvh, cn.P(ax, mm_, cl + off, z), (0, -1, 0) if ax == "x" else (-1, 0, 0), 1.0)
        if d1 is not None and d2 is not None:
            thick.append({"wall": w.id, "axis": ax, "line": r4(cl), "at": r4(mm_), "t": r4(2 * off - d1 - d2)})
    return {"window": [r4(v) for v in win], "segments": segs, "furniture": furn, "swings": swings, "clear": clear,
            "openings": ops, "walls": thick}


def area(rm):
    fl = bpy.data.objects.get(f"FLOOR_{rm.id}")
    if not fl:
        return None
    me = fl.data
    mw = fl.matrix_world
    ztop = max((mw @ v.co).z for v in me.vertices)
    a = sum(p.area for p in me.polygons if (mw.to_3x3() @ p.normal).normalized().z > 0.99
            and abs((mw @ p.center).z - ztop) < 1e-4)
    return a / 0.3048 ** 2


# ----------------------------------------------------------------- ceiling
def rcp(D, rm, G, ceil_bvh, walls_bvh, z_above):
    x0, y0, x1, y1 = rm.bbox
    items = []
    for o in room_objects(rm.id) + [b for b in bpy.data.objects if b.name.startswith("BEAM_")]:
        lo, hi = wbox(o)
        if lo[2] < z_above or o.name.startswith(("CEIL_", "FLOOR_")):
            continue
        if not in_window(lo, hi, [x0, y0, x1, y1]):
            continue
        h = hull(o)
        if h:
            items.append({"name": o.name, "kind": kind_of(o.name), "hull": h, "bottom": r4(lo[2]),
                          "centre": [r4((lo[0] + hi[0]) / 2), r4((lo[1] + hi[1]) / 2)]})
    for lt in bpy.data.objects:
        if lt.type != "LIGHT":
            continue
        p = lt.matrix_world.translation
        if rm.contains(p.x, p.y) and p.z > z_above:
            items.append({"name": lt.name, "kind": "light_" + lt.data.type.lower(), "point": [r4(p.x), r4(p.y)],
                          "bottom": r4(p.z)})
    # ceiling height and cove: rays from the room's open middle
    ivs = cn.intervals(rm.polygon, "x", (y0 + y1) / 2)
    a, b = max(ivs, key=lambda t: t[1] - t[0])
    px, py = (a + b) / 2, (y0 + y1) / 2
    if any(dims.in_rect(px, py, bm.rect, 0.05) for bm in D.beams):
        ivs = cn.intervals(rm.polygon, "y", px)
        a, b = max(ivs, key=lambda t: t[1] - t[0])
        py = a + (b - a) * 0.2
    hc = cn.cast(ceil_bvh, (px, py, 1.0), (0, 0, 1))
    out = {"ceiling": r4(hc + 1.0) if hc else None, "at": [r4(px), r4(py)], "items": items}
    cove = [o for o in room_objects(rm.id) if "cove" in o.name.lower() or "cloud_band" in o.name]
    if cove and hc:
        allc = cn.bvh_of(cove)
        zc = hc + 1.0
        bottoms = [wbox(o)[0][2] for o in cove]
        drop = zc - min(bottoms)
        zt = min(bottoms) + 0.006                       # through the cove board's inner edge
        widths = []
        for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0)):
            dc = cn.cast(allc, (px, py, zt), d)
            dw = cn.cast(walls_bvh, (px, py, zt), d)
            if dc is not None and dw is not None and dc < dw:
                widths.append(dw - dc)
        out["cove"] = {"drop": r4(drop), "width": r4(min(widths)) if widths else None, "bottom": r4(min(bottoms))}
    return out


# ----------------------------------------------------------------- elevations
def elev_setup():
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 1
    scene.cycles.use_denoising = False
    scene.cycles.use_adaptive_sampling = False
    scene.render.use_freestyle = True
    scene.render.line_thickness_mode = "ABSOLUTE"
    scene.render.line_thickness = 1.3
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "None"
    scene.view_settings.exposure = 0
    try:
        scene.view_settings.use_white_balance = False
    except AttributeError:
        pass
    white = bpy.data.materials.new("elev_white")
    white.use_nodes = True
    nt = white.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (1, 1, 1, 1)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(em.outputs[0], out.inputs[0])
    vl = scene.view_layers[0]
    vl.material_override = white
    fs = vl.freestyle_settings
    fs.crease_angle = math.radians(140)
    fs.use_culling = True
    ls = fs.linesets[0] if fs.linesets else fs.linesets.new("lines")
    ls.select_by_visibility = True
    ls.visibility = "VISIBLE"
    ls.select_by_edge_types = True
    ls.select_silhouette = ls.select_border = ls.select_crease = True
    ls.select_material_boundary = False
    if ls.linestyle is None:
        ls.linestyle = bpy.data.linestyles.new("elev_lines")
    ls.linestyle.color = (0.08, 0.07, 0.06)
    ls.linestyle.thickness = 1.3
    if scene.world is None:
        scene.world = bpy.data.worlds.new("elev")
    scene.world.use_nodes = True
    bg = scene.world.node_tree.nodes.get("Background")
    if bg is None:
        bg = scene.world.node_tree.nodes.new("ShaderNodeBackground")
        scene.world.node_tree.links.new(bg.outputs[0], scene.world.node_tree.nodes.new("ShaderNodeOutputWorld").inputs[0])
    for n in scene.world.node_tree.nodes:
        if n.type not in ("BACKGROUND", "OUTPUT_WORLD"):
            scene.world.node_tree.nodes.remove(n)
    bg.inputs["Color"].default_value = (1, 1, 1, 1)
    bg.inputs["Strength"].default_value = 1
    scene.render.film_transparent = False
    scene.render.image_settings.color_mode = "RGB"
    for o in bpy.data.objects:                              # dense plants and clothes make noise, not drawing
        if o.type == "MESH" and o.name.lower().startswith(NOISY) or any(k in o.name.lower() for k in ("garment", "__clothes")):
            o.hide_render = True
        if o.type == "LIGHT":
            o.hide_render = True


def elevations(D, rm, G, walls_bvh, ceiling, render):
    scene = bpy.context.scene
    x0, y0, x1, y1 = rm.bbox
    ppm = G["elev_px_per_m"]
    zc = ceiling or rm.ceiling
    out = {}
    objs = room_objects(rm.id)
    for side, (vd, rd) in SIDES.items():
        vd, rd = Vector(vd), Vector(rd)
        # wall plane and horizontal extent
        if side == "N":
            plane, far, hs = x1, x0, (y1, y0)
        elif side == "S":
            plane, far, hs = x0, x1, (y0, y1)
        elif side == "E":
            plane, far, hs = y0, y1, (x1, x0)
        else:
            plane, far, hs = y1, y0, (x0, x1)
        width = abs(hs[1] - hs[0])
        depth = abs(plane - far)
        mid_h = (hs[0] + hs[1]) / 2
        if side in ("N", "S"):
            cam_loc = Vector((far, mid_h, zc / 2))
        else:
            cam_loc = Vector((mid_h, far, zc / 2))
        back = 0.5
        cam_loc -= vd * back                                 # behind the room; the clip starts at the room's edge
        png = OUT / "elev" / f"{rm.id}_{side}.png"
        W, H = max(64, round(width * ppm)), max(64, round(zc * ppm))
        info = {"png": str(png.relative_to(common.ROOT)), "width": r4(width), "height": r4(zc), "px_per_m": ppm,
                "left": r4(hs[0]), "right": r4(hs[1]), "plane": r4(plane), "view": list(vd), "right_dir": list(rd)}
        if render:
            cam = bpy.data.cameras.new(f"ELEV_{rm.id}_{side}")
            cam.type = "ORTHO"
            cam.ortho_scale = max(width, zc * W / H)
            # section through the room: draw the half nearest this wall (at least elev_min_depth), so pieces on the
            # opposite wall (fluted panels, headboards) do not hide it from behind
            seen = min(depth, max(depth * 0.5, G["elev_min_depth"]))
            cam.clip_start = back + (depth - seen) + 0.02
            cam.clip_end = back + depth + 0.06
            ob = bpy.data.objects.new(cam.name, cam)
            scene.collection.objects.link(ob)
            ob.location = cam_loc
            ob.rotation_mode = "QUATERNION"
            ob.rotation_quaternion = vd.to_track_quat("-Z", "Y")       # camera looks down -Z, local Y is up
            scene.camera = ob
            scene.render.resolution_x, scene.render.resolution_y, scene.render.resolution_percentage = W, H, 100
            png.parent.mkdir(parents=True, exist_ok=True)
            scene.render.filepath = str(png)
            bpy.ops.render.render(write_still=True)
            bpy.data.objects.remove(ob)
        # openings on this side's wall plane, in image coordinates (u from the left, metres)
        ops = []
        for o in D.openings:
            w = o.wall
            if rm.id not in w.rooms:
                continue
            wl = w.start[1] if w.axis == "x" else w.start[0]
            if side in ("N", "S") and (w.axis != "y" or abs(wl - plane) > w.thickness / 2 + 0.02):
                continue
            if side in ("E", "W") and (w.axis != "x" or abs(wl - plane) > w.thickness / 2 + 0.02):
                continue
            a, b = sorted((o.a0, o.a1))
            sg = 1 if hs[1] >= hs[0] else -1               # image u runs from hs[0] toward hs[1]
            u0, u1 = sorted(((a - hs[0]) * sg, (b - hs[0]) * sg))
            if u1 <= 0.01 or u0 >= width - 0.01:
                continue                                    # on a shared wall, but outside this room
            ops.append({"id": o.id, "kind": o.kind, "u0": r4(max(u0, 0)), "u1": r4(min(u1, width)),
                        "sill": r4(o.sill), "head": r4(o.head)})
        # furniture against this wall: its top height
        items = []
        for o in objs:
            if o.name.startswith(SKIP_PLAN) or o.hide_render or any(k in o.name.lower() for k in NOT_FURNITURE):
                continue
            lo, hi = wbox(o)
            near = (hi[0] >= plane - G["elev_item_depth"]) if side == "N" else \
                   (lo[0] <= plane + G["elev_item_depth"]) if side == "S" else \
                   (lo[1] <= plane + G["elev_item_depth"]) if side == "E" else (hi[1] >= plane - G["elev_item_depth"])
            if not near or hi[2] > zc - 0.05 or hi[2] < G["elev_item_min_top"]:
                continue
            if o.parent is not None or o.name.count("__") >= 2:
                continue                                      # whole pieces only, not their sub-parts
            if side in ("N", "S"):
                ua, ub = sorted((abs(lo[1] - hs[0]), abs(hi[1] - hs[0])))
            else:
                ua, ub = sorted((abs(lo[0] - hs[0]), abs(hi[0] - hs[0])))
            if ub - ua < G["elev_item_min_width"]:
                continue
            items.append({"name": o.name, "u0": r4(max(ua, 0)), "u1": r4(min(ub, width)), "top": r4(hi[2]),
                          "bottom": r4(lo[2])})
        items.sort(key=lambda i: -(i["u1"] - i["u0"]))
        info["openings"] = ops
        info["items"] = items[:G["elev_max_items"]]
        out[side] = info
    return out


def main():
    ap = argparse.ArgumentParser(prog="drawings_extract.py")
    ap.add_argument("--rooms", default="")
    ap.add_argument("--no-render", action="store_true")
    a = ap.parse_args(common.script_args())
    bpy.ops.wm.open_mainfile(filepath=str(common.ROOT / "out" / "blend" / "house.blend"))
    D = dims.load()
    with open(camera.VIEWS, "rb") as f:
        G0 = tomllib.load(f)["drawings"]
    G = {k: (dims.L(v) if isinstance(v, str) else v) for k, v in G0.items()}
    walls = [o for o in bpy.data.collections["SHELL"].all_objects if o.name.startswith("WALL_")]
    ceil = [o for o in bpy.data.objects if o.name.startswith(("CEIL_", "BEAM_"))]
    walls_bvh, ceil_bvh = cn.bvh_of(walls), cn.bvh_of(ceil)
    rooms = [r for r in D.rooms if not a.rooms or r.id in a.rooms.split(",")]
    import os
    sha = os.environ.get("GIT_SHA") or subprocess.run(["git", "-C", str(common.ROOT), "rev-parse", "--short", "HEAD"],
                                                      capture_output=True, text=True).stdout.strip() or "unknown"
    data = {"sha": sha, "plan_cut": r4(G["plan_cut"]), "rooms": {}}
    for rm in rooms:
        p = plan(D, rm, G, walls_bvh, G["plan_cut"])
        c = rcp(D, rm, G, ceil_bvh, walls_bvh, G["ceiling_items_above"])
        data["rooms"][rm.id] = {"name": rm.name, "polygon": [[r4(x), r4(y)] for x, y in rm.polygon],
                                "outdoor": rm.outdoor, "area_sqft": round(area(rm) or 0, 2), "plan": p, "rcp": c}
        print(f"EXTRACT {rm.id}: {sum(len(v) for v in p['segments'].values())} cut segments, {len(p['furniture'])} outlines, "
              f"{len(c['items'])} ceiling items")
    if not a.no_render:
        elev_setup()
    for rm in rooms:
        R = data["rooms"][rm.id]
        R["elev"] = elevations(D, rm, G, walls_bvh, R["rcp"]["ceiling"], not a.no_render)
        print(f"ELEV {rm.id} done")
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "model.json").write_text(json.dumps(data))
    print(f"WROTE {(OUT / 'model.json').relative_to(common.ROOT)}")


main()
