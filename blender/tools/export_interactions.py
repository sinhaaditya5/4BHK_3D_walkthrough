"""Every door, shutter, drawer and seat with its hinge, axis and travel, for the game: data/interactions.json.

    ./blender/run.sh blender/tools/export_interactions.py      # export + clearance sweep (inside Blender)
    .venv/bin/python blender/tools/validate_interactions.py    # schema check + counts (run by the line above too)

Everything is read from the BUILT model (out/blend/house.blend): pivots are the
objects' origins (moving parts are built with the origin on the hinge or at the
middle of the drawer front), axes and travel are their custom properties
(hinge_axis, swing_sign, max_swing_deg, slide_axis, travel; seats are the
"<piece>__seat_<k>" empties).

Clearance: each moving part is swept from closed to fully open in
[interactions].sweep_steps poses. At each pose its mesh (and its handle/glass)
is tested against every other mesh near it (BVH overlap). Faces it already
touches when closed (its own carcass or frame) do not count. If it hits
something, the item records how far it does get (reach) and what stops it.
Nothing is ever moved to make it fit.

Hinged parts: the opening direction is found from the model (the side where a
small opening hits nothing). `travel.sign` is the rotation direction about
`axis` by the right-hand rule, so the open pose is a rotation of sign*open_deg.
"""
from __future__ import annotations

import collections
import json
import math
import pathlib
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "lib"))

import bpy  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

import common  # noqa: E402
import dims  # noqa: E402

OUT = common.ROOT / "data" / "interactions.json"


def r6(v):
    return [round(float(c), 4) + 0.0 for c in v]          # + 0.0: no "-0.0"


def sides(D, op):
    """The two rooms an opening joins: the rooms just either side of its middle."""
    w = op.wall
    m = (op.a0 + op.a1) / 2
    c = w.start[1] if w.axis == "x" else w.start[0]
    out = []
    for s_ in (-1, 1):
        off = c + s_ * (w.thickness / 2 + 0.15)
        x, y = (m, off) if w.axis == "x" else (off, m)
        rm = D.room_at(x, y)
        out.append(rm.id if rm else "outside")
    return out


def gl(v):
    """Blender (+X north, +Y west, +Z up) -> glTF (+X north, +Y up, +Z east)."""
    return r6((v[0], v[2], -v[1]))


def gl_dir(v):
    return gl(v)


def both(v, direction=False):
    return {"blender": r6(v), "gltf": gl_dir(v) if direction else gl(v)}


def compass(ccw_deg):
    """World angle CCW from +X (Blender) -> compass bearing (0 = North = +X, 90 = East = -Y)."""
    return round((-ccw_deg) % 360.0, 1) % 360.0


def room_of(o):
    for c in o.users_collection:
        if c.name.startswith("ROOM_"):
            return c.name[5:]
    p = o.parent
    return room_of(p) if p else None


# ----------------------------------------------------------------- geometry
def world_polys(objs):
    """World-space vertices and polygons of meshes, plus the owner of each polygon."""
    verts, polys, owner = [], [], []
    dg = bpy.context.evaluated_depsgraph_get()
    for o in objs:
        ev = o.evaluated_get(dg)
        me = ev.to_mesh()
        mw = o.matrix_world
        b = len(verts)
        verts += [mw @ v.co for v in me.vertices]
        for p in me.polygons:
            polys.append([b + i for i in p.vertices])
            owner.append(o.name)
        ev.to_mesh_clear()
    return verts, polys, owner


def shrink(verts, tol):
    """Pull vertices toward the set's box centre by `tol` on each axis (flush neighbours stop touching)."""
    if not verts:
        return verts
    lo = Vector([min(v[i] for v in verts) for i in range(3)])
    hi = Vector([max(v[i] for v in verts) for i in range(3)])
    c = (lo + hi) / 2
    out = []
    for v in verts:
        w = v.copy()
        for i in range(3):
            half = (hi[i] - lo[i]) / 2
            if half > 2 * tol:
                w[i] = c[i] + (v[i] - c[i]) * (half - tol) / half
        out.append(w)
    return out


def bbox(verts, pad=0.0):
    lo = [min(v[i] for v in verts) - pad for i in range(3)]
    hi = [max(v[i] for v in verts) + pad for i in range(3)]
    return lo, hi


def box_hit(a, b):
    return all(a[0][i] <= b[1][i] and b[0][i] <= a[1][i] for i in range(3))


SOFT = ("rug", "mat", "towel", "curtain", "drape", "sheer", "throw", "cushion", "pillow", "duvet", "runner", "cloth",
        "garment", "hanger", "fern", "leaves", "leaf", "plant", "pachira", "anthurium", "calathea", "potted", "shrub",
        "led", "slot", "light", "lamp_glow", "flame")


def soft(o):
    """Things a door or drawer pushes aside or that are only light (rugs, towels, curtains, plants, clothes, LED strips)."""
    n = o.name.lower()
    return any(f"_{k}" in n or n.startswith(k) for k in SOFT)


class Scene:
    """Static obstacle meshes with their world boxes (built once). Soft things are not obstacles."""

    def __init__(self, skip):
        self.objs = [o for o in bpy.data.objects if o.type == "MESH" and o.visible_get() and o.name not in skip
                     and not soft(o)]
        self.boxes = {}
        for o in self.objs:
            cs = [o.matrix_world @ Vector(c) for c in o.bound_box]
            self.boxes[o.name] = bbox(cs)


def piece_of(name):
    """'closet__wardrobe_N__unit_1__drawer_2' -> 'closet__wardrobe_N': parts of one piece open one at a time."""
    return "__".join(name.split("__")[:2])


def sweep(item_objs, scene: Scene, pose, steps, tol, detail=False):
    """pose(f) -> 4x4 world transform at fraction f of the travel. Returns (reach fraction, blockers).
    The piece's own other moving parts (its doors, when a drawer is tested) count as open, so not as obstacles."""
    verts, polys, _ = world_polys(item_objs)
    if not polys:
        return (1.0, [], 0) if detail else (1.0, [])
    verts = shrink(verts, tol)
    names = {o.name for o in item_objs}
    pc_ = piece_of(item_objs[0].name)
    if not item_objs[0].name.startswith("DOOR_"):
        sib = [o for o in scene.objs if piece_of(o.name) == pc_ and ("hinge_axis" in o.keys() or "slide_axis" in o.keys())]
        for o in sib:
            names |= {x.name for x in movers(o)}
    swept = []
    for k in range(steps + 1):
        T = pose(k / steps)
        swept += [T @ v for v in verts]
    sb = bbox(swept, tol)
    near = [o for o in scene.objs if o.name not in names and box_hit(sb, scene.boxes[o.name])]
    if not near:
        return (1.0, [], 0) if detail else (1.0, [])
    ov, op, owner = world_polys(near)
    obst = BVHTree.FromPolygons(ov, op, epsilon=0.0)
    ignore = set()
    for k in range(steps + 1):
        T = pose(k / steps)
        moving = BVHTree.FromPolygons([T @ v for v in verts], polys, epsilon=0.0)
        hits = {j for _i, j in moving.overlap(obst)}
        if k == 0:
            ignore = hits                    # already touching when closed: its own carcass / frame
            continue
        new = hits - ignore
        if new:
            who = collections.Counter(owner[j] for j in new)
            r = ((k - 1) / steps, [n for n, _ in who.most_common(3)])
            return (*r, len(new)) if detail else r
    return (1.0, [], 0) if detail else (1.0, [])


def hinge_pose(o, sign, deg):
    org = o.matrix_world.translation.copy()
    ax = (o.matrix_world.to_3x3() @ Vector(o["hinge_axis"])).normalized()

    def pose(f):
        return Matrix.Translation(org) @ Matrix.Rotation(math.radians(deg * f) * sign, 4, ax) @ Matrix.Translation(-org)
    return pose, org, ax


def slide_pose(axis, travel):
    ax = Vector(axis).normalized()

    def pose(f):
        return Matrix.Translation(ax * travel * f)
    return pose, ax


MOVING_PARTS = ("handle", "glass", "pull", "knob", "lever", "rose")      # DOOR_D7__frame stays put


def movers(o):
    """The object, its children, and its handle/glass (named after it) that move with it."""
    out = [o] + [c for c in o.children_recursive if c.type == "MESH"]
    pre = o.name + "__"
    out += [x for x in bpy.data.objects if x.type == "MESH" and x.name.startswith(pre) and x not in out
            and x.name[len(pre):].split("_")[0] in MOVING_PARTS]
    return [x for x in out if x.type == "MESH"]


def front_sign(o):
    """The rotation sign that swings the leaf away from its own piece's body (carcass, shelves), or None."""
    pc_ = piece_of(o.name)
    body = [x for x in bpy.data.objects if x.type == "MESH" and (x.name == pc_ or x.name.startswith(pc_ + "__"))
            and "hinge_axis" not in x.keys() and "slide_axis" not in x.keys() and x.parent is None
            and not any(x.name.startswith(m.name + "__") for m in bpy.data.objects
                        if "hinge_axis" in m.keys() or "slide_axis" in m.keys())]
    if not body:
        return None
    cs = [b.matrix_world @ Vector(c) for b in body for c in b.bound_box]
    bc = sum(cs, Vector()) / len(cs)
    lc = sum((o.matrix_world @ Vector(c) for c in o.bound_box), Vector()) / 8
    front = (lc - bc)
    front.z = 0
    if front.length < 1e-6:
        return None
    pose, _, _ = hinge_pose(o, 1, 5.0)
    move = pose(1.0) @ lc - lc
    return 1 if move.dot(front) > 0 else -1


def opening_sign(o, scene, deg, steps, tol):
    """Which way a hinged part opens: away from its own carcass; without one, the side that opens further."""
    f = front_sign(o)
    if f is not None:
        return f
    stored = int(o.get("swing_sign", 1))
    res = {}
    for s in (stored, -stored):
        pose, _, _ = hinge_pose(o, s, deg)
        reach, _, n_new = sweep(movers(o), scene, pose, steps, tol, detail=True)
        res[s] = (reach, -n_new)             # further is better; when both stop, the side cutting less material
    return stored if res[stored] >= res[-stored] else -stored


# ----------------------------------------------------------------- items
def size_of(o):
    d = o.dimensions
    w, t = (d.x, d.y) if d.x >= d.y else (d.y, d.x)
    return {"width": round(w, 4), "height": round(d.z, 4), "thickness": round(t, 4)}


def main():
    bpy.ops.wm.open_mainfile(filepath=str(common.ROOT / "out" / "blend" / "house.blend"))
    D = dims.load()
    I = D.raw["interactions"]
    steps, tol = int(I["sweep_steps"]), dims.L(I["contact_tolerance"])
    eye = dims.L(I["seated_eye_above_seat"])
    skip = {o.name for o in bpy.data.collections["EXTERIOR"].all_objects}
    scene = Scene(skip)
    items, notes = [], []

    def clear(it, reach, who, full, unit):
        it["clearance_ok"] = reach >= 1.0
        if reach < 1.0:
            it["reach"] = round(full * reach, 4 if unit == "m" else 1)
            it["blocked_by"] = who
            notes.append(f"{it['id']}: opens {it['reach']} {unit} of {round(full, 4 if unit == 'm' else 1)} {unit}, "
                         f"stopped by {', '.join(who)}")

    # plan doors (hinged) --------------------------------------------------
    for op in D.openings:
        o = bpy.data.objects.get(f"DOOR_{op.id}")
        if not o or "hinge_axis" not in o.keys():
            continue
        deg = float(o["max_swing_deg"])
        sign_stored = int(o["swing_sign"])
        pose, org, ax = hinge_pose(o, sign_stored, deg)
        h = bpy.data.objects.get(f"DOOR_{op.id}__handle")
        hc = None
        if h:
            cs = [h.matrix_world @ Vector(c) for c in h.bound_box]
            hc = sum(cs, Vector()) / 8
        it = {"id": op.id, "type": "hinged_door", "object": o.name, "rooms": sides(D, op),
              "opens_into": o.get("swings_into"), "hinge": both(org), "axis": both(ax, True),
              "travel": {"kind": "rotate", "closed_deg": 0, "open_deg": deg, "sign": sign_stored},
              "size": size_of(o)}
        if hc is not None:
            it["handle"] = both(hc)
        reach, who = sweep(movers(o), scene, pose, steps, tol)
        clear(it, reach, who, deg, "deg")
        items.append(it)

    # sliders and shutters (plan openings with panels) ----------------------
    for op in D.openings:
        panels = sorted((o for o in bpy.data.objects if o.get("plan_id") == op.id and "slide_axis" in o.keys()),
                        key=lambda o: o.name)
        if not panels:
            continue
        typ = "sliding_door" if op.kind == "slider" else "shutter"
        it = {"id": op.id, "type": typ, "rooms": sides(D, op), "panels": []}
        ok = True
        for p in panels:
            trav = float(p["travel"])
            pose, ax = slide_pose(p["slide_axis"], trav)
            pe = {"object": p.name, "origin": both(p.matrix_world.translation), "axis": both(ax, True),
                  "travel": {"kind": "slide", "closed_m": 0, "open_m": round(trav, 4)}, "size": size_of(p)}
            reach, who = sweep(movers(p), scene, pose, steps, tol)
            pe["clearance_ok"] = reach >= 1.0
            if reach < 1.0:
                ok = False
                pe["reach"], pe["blocked_by"] = round(trav * reach, 4), who
                notes.append(f"{p.name}: slides {pe['reach']} m of {trav:.4f} m, stopped by {', '.join(who)}")
            it["panels"].append(pe)
        it["clearance_ok"] = ok
        items.append(it)

    # furniture: wardrobe/cabinet doors, sliders, drawers -------------------
    for o in sorted(bpy.data.objects, key=lambda x: x.name):
        if o.name.startswith("DOOR_") or o.type != "MESH":
            continue
        room = room_of(o)
        if "hinge_axis" in o.keys():
            deg = float(o.get("max_swing_deg", 90))
            sign = opening_sign(o, scene, deg, steps, tol)
            pose, org, ax = hinge_pose(o, sign, deg)
            typ = "wardrobe_door" if "wardrobe" in o.name else "cabinet_door"
            it = {"id": o.name, "type": typ, "object": o.name, "room": room, "hinge": both(org), "axis": both(ax, True),
                  "travel": {"kind": "rotate", "closed_deg": 0, "open_deg": deg, "sign": sign}, "size": size_of(o)}
            reach, who = sweep(movers(o), scene, pose, steps, tol)
            clear(it, reach, who, deg, "deg")
            items.append(it)
        elif "slide_axis" in o.keys():
            trav = float(o["travel"])
            pose, ax = slide_pose(o["slide_axis"], trav)
            typ = "drawer" if "drawer" in o.name else ("wardrobe_door" if "wardrobe" in o.name else "cabinet_door")
            it = {"id": o.name, "type": typ, "object": o.name, "room": room, "origin": both(o.matrix_world.translation),
                  "axis": both(ax, True), "travel": {"kind": "slide", "closed_m": 0, "open_m": round(trav, 4)},
                  "size": size_of(o)}
            reach, who = sweep(movers(o), scene, pose, steps, tol)
            clear(it, reach, who, trav, "m")
            items.append(it)

    # seats -----------------------------------------------------------------
    for e in sorted((o for o in bpy.data.objects if "seat" in o.keys()), key=lambda x: x.name):
        p = e.matrix_world.translation
        f = float(e["facing_deg"])
        d = Vector((math.cos(math.radians(f)), math.sin(math.radians(f)), 0))
        sh = float(e["seat_height"])
        items.append({"id": e.name, "type": "seat", "kind": e["seat"], "room": room_of(e), "object": e.name,
                      "sit_point": both(p), "facing_deg": compass(f), "facing": both(d, True),
                      "seat_height_m": round(sh, 4), "eye_height_m": round(sh + eye, 4)})
    # kitchen chairs (Phase 1): the chair empty is on the floor, its back is local +Y
    K = D.furniture("kitchen")
    for e in sorted((o for o in bpy.data.objects if "pull_axis" in o.keys()), key=lambda x: x.name):
        sh = K.chair_seat_height
        rot = e.matrix_world.to_euler().z
        f = math.degrees(rot) - 90.0
        d = Vector((math.cos(math.radians(f)), math.sin(math.radians(f)), 0))
        p = e.matrix_world.translation + Vector((0, 0, sh))
        items.append({"id": e.name, "type": "seat", "kind": "chair", "room": room_of(e), "object": e.name,
                      "sit_point": both(p), "facing_deg": compass(f), "facing": both(d, True),
                      "seat_height_m": round(sh, 4), "eye_height_m": round(sh + eye, 4),
                      "pull": {"axis": both((e.matrix_world.to_3x3() @ Vector((0, 1, 0))).normalized(), True)}})

    sha = subprocess.run(["git", "-C", str(common.ROOT), "rev-parse", "--short", "HEAD"], capture_output=True,
                         text=True).stdout.strip() or "unknown"
    doc = {
        "version": 1,
        "units": "metres",
        "source": f"out/blend/house.blend (git {sha}), blender/tools/export_interactions.py",
        "frames": {
            "blender": "+X north (plan right), +Y west (plan up), +Z up; origin = outer bottom-left corner, finished floor",
            "gltf": "+X north, +Y up, +Z east; gltf = (bx, bz, -by)",
            "rotation": "travel.sign is the rotation direction about `axis` by the right-hand rule; open = sign * open_deg",
            "facing_deg": "compass bearing the sitter faces: 0 = North (+X), 90 = East (-Y), 180 = South, 270 = West (+Y)",
        },
        "clearance": f"swept closed -> open in {steps} poses against every other mesh (BVH overlap); faces touched "
                     f"when closed do not count; soft things (rugs, mats, towels, curtains, plants, clothes) and LED "
                     f"strips are not obstacles; reach/blocked_by are given when an item cannot open fully",
        "items": items,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(doc, indent=1) + "\n")
    print(f"WROTE {OUT.relative_to(common.ROOT)}: {len(items)} items")
    for n in notes:
        print("LIMIT", n)
    venv = common.ROOT / ".venv" / "bin" / "python"
    if venv.exists():
        r = subprocess.run([str(venv), str(HERE / "validate_interactions.py")])
        sys.exit(r.returncode)


main()
