"""Build the flat from dimensions.toml and save out/blend/house.blend.

    ./blender/run.sh blender/build.py -- [--rooms kitchen] [--no-furniture] [--save out/blend/house.blend]

The full shell (walls, floors, ceilings, beams, coves, doors, windows, outside)
is built every time, because neighbouring rooms show through doors and arches.
Then blender/rooms/<room>.py furnishes and lights each requested room.
Every number comes from dimensions.toml through blender/lib/dims.py.
"""
import argparse
import importlib.util
import pathlib
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "lib"))

import bpy  # noqa: E402

import common  # noqa: E402
import dims  # noqa: E402
import exterior  # noqa: E402
import geo  # noqa: E402
import shell  # noqa: E402


def parse():
    ap = argparse.ArgumentParser(prog="build.py")
    ap.add_argument("--rooms", default="", help="comma-separated room ids to furnish (e.g. kitchen)")
    ap.add_argument("--no-furniture", action="store_true", help="shell only")
    ap.add_argument("--save", default="out/blend/house.blend")
    return ap.parse_args(common.script_args())


def furnish(D, room_id, colls):
    path = HERE / "rooms" / f"{room_id}.py"
    if not path.exists():
        print(f"  no furniture script for {room_id} ({path.relative_to(common.ROOT)})")
        return
    spec = importlib.util.spec_from_file_location(f"room_{room_id}", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.build(D, colls[f"ROOM_{room_id}"], colls["LIGHTS"])
    print(f"  furnished {room_id}")


PLANTS = ("fern", "pachira", "anthurium", "calathea", "potted_plant", "shrub")


def trim_plants(D, colls):
    """CC0 plants are wider than some niches and shelves: fronds that a straight line from the plant's base can
    only reach THROUGH a wall would show in the next room. Drop those faces (leaves through arches and doors stay)."""
    import bmesh
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    walls = [o for o in colls["SHELL"].objects if o.name.startswith("WALL_")]
    verts, polys = [], []
    for o in walls:
        b = len(verts)
        verts += [o.matrix_world @ v.co for v in o.data.vertices]
        polys += [[b + i for i in p.vertices] for p in o.data.polygons]
    bvh = BVHTree.FromPolygons(verts, polys)
    total = 0
    for name, c in colls.items():
        if not name.startswith("ROOM_"):
            continue
        for o in c.all_objects:
            if o.type != "MESH" or not o.name.lower().startswith(PLANTS):
                continue
            root = o
            while root.parent is not None:
                root = root.parent
            base = root.matrix_world.translation + Vector((0, 0, D.build.sample_offset))
            if o.data.users > 1:
                o.data = o.data.copy()
            mw = o.matrix_world
            bm = bmesh.new()
            bm.from_mesh(o.data)
            bad = []
            for f in bm.faces:
                p = mw @ f.calc_center_median()
                d = p - base
                L = d.length
                if L > D.build.gap_tolerance:
                    hit = bvh.ray_cast(base, d / L, L)
                    if hit[0] is not None:
                        bad.append(f)
            if bad:
                bmesh.ops.delete(bm, geom=bad, context="FACES")
                bm.to_mesh(o.data)
                total += len(bad)
            bm.free()
    print(f"  trimmed {total} plant faces that reached through a wall")


def main():
    args = parse()
    t0 = time.time()
    common.clear_scene()
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.length_unit = "METERS"
    D = dims.load()

    colls = {name: geo.collection(name) for name in ("SHELL", "OPENINGS", "EXTERIOR", "LIGHTS")}
    rooms = {}
    for r in D.rooms:
        c = geo.collection(f"ROOM_{r.id}")
        colls[c.name] = c
        rooms[r.id] = c

    print("shell")
    shell.walls(D, colls["SHELL"])
    shell.beams(D, colls["SHELL"])
    shell.floors_ceilings(D, rooms)
    shell.coves(D, rooms, D.lighting.kelvin, D.lighting.cove_power_per_m)
    shell.skirting(D, rooms)
    shell.thresholds(D, colls["OPENINGS"])
    shell.doors(D, colls["OPENINGS"])
    shell.windows(D, colls["OPENINGS"])
    print("exterior")
    exterior.build(D, colls["EXTERIOR"], colls["LIGHTS"])

    if not args.no_furniture:
        for rid in [r for r in args.rooms.split(",") if r]:
            if rid not in D.room:
                raise SystemExit(f"unknown room id {rid!r}; ids: {', '.join(D.room)}")
            furnish(D, rid, colls)
        trim_plants(D, colls)

    common.setup_cycles()
    out = pathlib.Path(args.save)
    if not out.is_absolute():
        out = common.ROOT / out
    out.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out), compress=True)
    n = len([o for o in bpy.data.objects if o.type == "MESH"])
    print(f"SAVED {out.relative_to(common.ROOT)}: {n} mesh objects, {time.time() - t0:.1f} s")


main()
