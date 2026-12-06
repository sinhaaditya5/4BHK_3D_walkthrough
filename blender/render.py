"""Render the views of a room (Cycles, Metal GPU) from out/blend/house.blend.

    ./blender/run.sh blender/render.py -- --room kitchen [--views a,b] [--test] [--force]

--test renders at [render].test_scale % with few samples into out/renders/<room>/test/
(framing checks in seconds). Full renders go to out/renders/<room>/<ref stem>.png and
are skipped if they exist (resumable) unless --force. Each render writes a
<stem>.json beside it (camera, samples, time) for the side-by-side captions.
"""
import argparse
import json
import pathlib
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "lib"))

import bpy  # noqa: E402

import camera  # noqa: E402
import common  # noqa: E402
import dims  # noqa: E402


def _device_name(scene):
    prefs = bpy.context.preferences.addons["cycles"].preferences
    if scene.cycles.device == "CPU":
        import os
        return f"CPU {os.cpu_count()} threads"
    return f"{prefs.compute_device_type} {', '.join(d.name for d in prefs.devices if d.use)}"


def main():
    ap = argparse.ArgumentParser(prog="render.py")
    ap.add_argument("--room", required=True)
    ap.add_argument("--views", default="")
    ap.add_argument("--test", action="store_true")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--blend", default="out/blend/house.blend")
    args = ap.parse_args(common.script_args())

    bpy.ops.wm.open_mainfile(filepath=str(common.ROOT / args.blend))
    D = dims.load()
    V = camera.load_views()
    R = V.pop("_render")
    common.setup_cycles()
    camera.render_settings(R)
    scene = bpy.context.scene
    names = [n for n, v in V.items() if v["room"] == args.room]
    if args.views:
        wanted = set(args.views.split(","))
        names = [n for n in names if n in wanted or n.split("_", 1)[1] in wanted]
    out_dir = common.ROOT / "out" / "renders" / args.room / ("test" if args.test else "")
    out_dir.mkdir(parents=True, exist_ok=True)
    for n in names:
        v = V[n]
        stem = pathlib.Path(v["ref"]).stem
        out = out_dir / f"{stem}.png"
        if out.exists() and not args.force:
            print(f"SKIP {out.relative_to(common.ROOT)} (exists)")
            continue
        camera.apply(D, n, v)
        if args.test:
            scene.render.resolution_percentage = R["test_scale"]
            scene.cycles.samples = R["test_max_samples"]
        else:
            scene.render.resolution_percentage = 100
            scene.cycles.samples = R["max_samples"]
        t0 = time.time()
        common.render_to(out)
        dt = time.time() - t0
        meta = {"view": f"VIEW_{n}", "ref": v["ref"], "position": v["position"], "heading_deg": v["heading_deg"],
                "lens_mm": v["lens_mm"], "shift_x": v.get("shift_x", 0.0), "shift_y": v.get("shift_y", 0.0),
                "max_samples": scene.cycles.samples, "noise_threshold": scene.cycles.adaptive_threshold,
                "seconds": round(dt, 1), "resolution": [scene.render.resolution_x * scene.render.resolution_percentage // 100,
                                                        scene.render.resolution_y * scene.render.resolution_percentage // 100],
                "note": v.get("note", ""),
                "device": _device_name(scene)}
        out.with_suffix(".json").write_text(json.dumps(meta, indent=2))
        print(f"TIME {n} {dt:.1f} s")


main()
