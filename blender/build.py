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

    common.setup_cycles()
    out = pathlib.Path(args.save)
    if not out.is_absolute():
        out = common.ROOT / out
    out.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out), compress=True)
    n = len([o for o in bpy.data.objects if o.type == "MESH"])
    print(f"SAVED {out.relative_to(common.ROOT)}: {n} mesh objects, {time.time() - t0:.1f} s")


main()
