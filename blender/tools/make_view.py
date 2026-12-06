"""Viewer copy of the built house for the owner: every saved camera (VIEW_*) added.

    ./blender/run.sh blender/tools/make_view.py -- [--blend out/blend/house.blend] [--view master_warm-luxury-bedroom-retreat-3]

Writes out/blend/house_view.blend. Open it with blender/tools/view_ui.py to
start in Material Preview looking through the chosen camera.
"""
import argparse
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE / "lib"))

import bpy  # noqa: E402

import camera  # noqa: E402
import common  # noqa: E402
import dims  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--blend", default="out/blend/house.blend")
ap.add_argument("--view", default="")
a = ap.parse_args(common.script_args())
bpy.ops.wm.open_mainfile(filepath=str(common.ROOT / a.blend))
D = dims.load()
V = camera.load_views()
V.pop("_render")
for name, v in V.items():
    camera.apply(D, name, v)
if a.view and f"VIEW_{a.view}" in bpy.data.objects:
    camera.apply(D, a.view, V[a.view])
out = common.ROOT / "out" / "blend" / "house_view.blend"
bpy.ops.wm.save_as_mainfile(filepath=str(out), compress=True)
print(f"SAVED {out.relative_to(common.ROOT)} with {len(V)} cameras; active {bpy.context.scene.camera.name}")
