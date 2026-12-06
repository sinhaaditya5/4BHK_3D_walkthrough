"""Part B: the whole floor from above with the roof off.

    ./blender/run.sh blender/tools/topview.py [-- --test]

Opens out/blend/house.blend (every room furnished), then:
  - hides everything that lies wholly above the cut ([topview].cut = 7'-6"):
    ceilings, beams, coves, ceiling lamps, fans, the chandelier, sunshades, roof;
  - cuts every wall and tall piece AT the cut (bmesh bisect) and caps the cut
    faces dark, so the walls read like a plan;
  - hides the street and trees below the flat (the paper shows instead);
  - lights it with a soft afternoon sun plus every lamp on.
Renders out/topview_ortho_raw.png (top-down orthographic, North = plan right,
[topview].ortho_width_px wide) and out/topview_persp_raw.png (3/4 dollhouse
view), with a transparent background, and writes out/topview_ortho.json (the
world -> pixel mapping). blender/tools/topview_labels.py then adds the paper,
room names and sizes, a north arrow and a scale bar (Pillow).
"""
from __future__ import annotations

import argparse
import json
import math
import pathlib
import sys
import tomllib

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "lib"))

import bmesh  # noqa: E402
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

import camera  # noqa: E402
import common  # noqa: E402
import dims  # noqa: E402


def world_box(o):
    cs = [o.matrix_world @ Vector(c) for c in o.bound_box]
    return [min(c[i] for c in cs) for i in range(3)], [max(c[i] for c in cs) for i in range(3)]


def cap_material():
    m = bpy.data.materials.new("topview_cut_cap")
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (0.03, 0.028, 0.026, 1)
    b.inputs["Roughness"].default_value = 0.9
    return m


def cut(o, z, cap):
    """Bisect the mesh at world height z, drop what is above, fill the cut with the cap material."""
    if o.data.users > 1:
        o.data = o.data.copy()
    mw = o.matrix_world
    inv = mw.inverted()
    co = inv @ Vector((0, 0, z))
    no = (mw.to_3x3().transposed() @ Vector((0, 0, 1))).normalized()
    bm = bmesh.new()
    bm.from_mesh(o.data)
    res = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=co, plane_no=no,
                                 clear_outer=True, dist=1e-5)
    edges = [e for e in res["geom_cut"] if isinstance(e, bmesh.types.BMEdge) and e.is_boundary]
    if edges:
        if cap.name not in [m.name for m in o.data.materials if m]:
            o.data.materials.append(cap)
        mi = [m.name if m else "" for m in o.data.materials].index(cap.name)
        new = bmesh.ops.holes_fill(bm, edges=edges, sides=0)["faces"]
        for f in new:
            f.material_index = mi
        bmesh.ops.recalc_face_normals(bm, faces=new)
    bm.to_mesh(o.data)
    bm.free()


def prepare(D, T):
    zc = dims.L(T["cut"])
    cap = cap_material()
    ext = set(bpy.data.collections["EXTERIOR"].all_objects)
    hidden, cuts = 0, 0
    for o in list(bpy.data.objects):
        if o.type != "MESH" or o.hide_render:
            continue
        lo, hi = world_box(o)
        if lo[2] >= zc - 1e-4 or (o in ext and lo[2] < -dims.L("1'-0\"")):
            o.hide_render = True                 # ceilings, beams, lamps, roof; the street and trees below
            hidden += 1
        elif hi[2] > zc:
            cut(o, zc, cap)
            cuts += 1
    print(f"TOPVIEW hid {hidden} objects above the cut / below the flat, cut {cuts} at {T['cut']}")


def light(D, T):
    scene = bpy.context.scene
    e, a = math.radians(T["sun_elevation_deg"]), math.radians(T["sun_azimuth_deg"])
    d = Vector((math.cos(e) * math.cos(a), -math.cos(e) * math.sin(a), math.sin(e)))   # towards the sun
    for o in bpy.data.objects:
        if o.type == "LIGHT" and o.data.type == "SUN":
            o.rotation_mode = "QUATERNION"
            o.rotation_quaternion = d.to_track_quat("Z", "Y")
            o.data.angle = math.radians(T["sun_angle_deg"])
    w = scene.world
    if w and w.use_nodes:
        for n in w.node_tree.nodes:
            if n.type == "TEX_SKY":
                if hasattr(n, "sun_elevation"):
                    n.sun_elevation = e
                if hasattr(n, "sun_rotation"):
                    n.sun_rotation = math.atan2(d.x, d.y)
    scene.render.film_transparent = True
    vs = scene.view_settings
    vs.exposure = T["exposure"]
    try:
        vs.use_white_balance = True
        vs.white_balance_temperature = T["white_balance_k"]
        vs.white_balance_tint = 0.0
    except AttributeError:
        pass
    scene.render.image_settings.color_mode = "RGBA"


def plan_box(D):
    xs = [p[0] for rm in D.rooms for p in rm.polygon] + [v for w in D.walls for v in (w.rect[0], w.rect[2])]
    ys = [p[1] for rm in D.rooms for p in rm.polygon] + [v for w in D.walls for v in (w.rect[1], w.rect[3])]
    return min(xs), min(ys), max(xs), max(ys)


def ortho(D, T, test):
    scene = bpy.context.scene
    x0, y0, x1, y1 = plan_box(D)
    m = dims.L(T["margin"])
    x0, y0, x1, y1 = x0 - m, y0 - m, x1 + m, y1 + m
    W = T["ortho_width_px"] // (4 if test else 1)
    H = round(W * (y1 - y0) / (x1 - x0))
    cam = bpy.data.cameras.new("TOPVIEW_ortho")
    cam.type = "ORTHO"
    cam.ortho_scale = x1 - x0
    cam.clip_start, cam.clip_end = 0.1, 100.0
    ob = bpy.data.objects.new("TOPVIEW_ortho", cam)
    scene.collection.objects.link(ob)
    ob.location = ((x0 + x1) / 2, (y0 + y1) / 2, dims.L(T["cut"]) + 20.0)
    ob.rotation_euler = (0, 0, 0)                # image right = +X = North (plan right), image up = +Y (plan up)
    scene.camera = ob
    scene.render.resolution_x, scene.render.resolution_y, scene.render.resolution_percentage = W, H, 100
    out = common.ROOT / "out" / ("topview_ortho_raw_test.png" if test else "topview_ortho_raw.png")
    common.render_to(out)
    meta = {"x0": x0, "y0": y0, "x1": x1, "y1": y1, "width_px": W, "height_px": H, "px_per_m": W / (x1 - x0),
            "cut": T["cut"], "note": "pixel (u, v) = ((x - x0) * px_per_m, (y1 - y) * px_per_m); x = North, y = West"}
    (out.parent / (out.stem.replace("_raw", "") + ".json")).write_text(json.dumps(meta, indent=1))


def persp(D, T, test):
    scene = bpy.context.scene
    x0, y0, x1, y1 = plan_box(D)
    c = Vector(((x0 + x1) / 2, (y0 + y1) / 2, 0.0))
    off = Vector([dims.L(v) for v in T["persp_offset"]])
    cam = bpy.data.cameras.new("TOPVIEW_persp")
    cam.lens = T["persp_lens_mm"]
    cam.sensor_width = 36
    cam.clip_start, cam.clip_end = 0.1, 200.0
    ob = bpy.data.objects.new("TOPVIEW_persp", cam)
    scene.collection.objects.link(ob)
    ob.location = c + off
    ob.rotation_mode = "QUATERNION"
    ob.rotation_quaternion = (c - ob.location).to_track_quat("-Z", "Y")
    scene.camera = ob
    W, H = T["persp_resolution"]
    s = 4 if test else 1
    scene.render.resolution_x, scene.render.resolution_y, scene.render.resolution_percentage = W // s, H // s, 100
    common.render_to(common.ROOT / "out" / ("topview_persp_raw_test.png" if test else "topview_persp_raw.png"))


def main():
    ap = argparse.ArgumentParser(prog="topview.py")
    ap.add_argument("--test", action="store_true", help="quarter size, few samples")
    ap.add_argument("--only", choices=["ortho", "persp"], default=None)
    ap.add_argument("--dry", action="store_true", help="cut and light only, save out/blend/topview.blend, no render")
    a = ap.parse_args(common.script_args())
    bpy.ops.wm.open_mainfile(filepath=str(common.ROOT / "out" / "blend" / "house.blend"))
    D = dims.load()
    with open(camera.VIEWS, "rb") as f:
        raw = tomllib.load(f)
    T, R = raw["topview"], raw["render"]
    common.setup_cycles()
    camera.render_settings(R)
    bpy.context.scene.cycles.samples = 32 if a.test else T["max_samples"]
    prepare(D, T)
    light(D, T)
    if a.dry:
        bpy.ops.wm.save_as_mainfile(filepath=str(common.ROOT / "out" / "blend" / "topview.blend"))
        return
    if a.only in (None, "ortho"):
        ortho(D, T, a.test)
    if a.only in (None, "persp"):
        persp(D, T, a.test)


main()
