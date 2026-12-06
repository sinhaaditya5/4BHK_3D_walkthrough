"""Smoke test: one cube, rendered with Cycles to out/test.png.

    ./blender/run.sh blender/scripts/test_cube.py
"""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "lib"))
import bpy  # noqa: E402
import common  # noqa: E402

common.clear_scene()
scene = common.setup_cycles(samples=64, width=1280, height=720)

# floor + cube
bpy.ops.mesh.primitive_plane_add(size=20)
floor = bpy.context.object
fm = bpy.data.materials.new("Floor"); fm.use_nodes = True
fm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.55, 0.50, 0.45, 1)
floor.data.materials.append(fm)

bpy.ops.mesh.primitive_cube_add(size=2, location=(0, 0, 1))
cube = bpy.context.object
cube.rotation_euler.z = math.radians(30)
bpy.ops.object.modifier_add(type="BEVEL"); cube.modifiers["Bevel"].width = 0.06; cube.modifiers["Bevel"].segments = 4
bpy.ops.object.shade_smooth()
cm = bpy.data.materials.new("Cube"); cm.use_nodes = True
bsdf = cm.node_tree.nodes["Principled BSDF"]
bsdf.inputs["Base Color"].default_value = (0.80, 0.42, 0.18, 1)   # warm copper
bsdf.inputs["Roughness"].default_value = 0.35
cube.data.materials.append(cm)

# light + sky
bpy.ops.object.light_add(type="AREA", location=(4, -3, 6))
key = bpy.context.object; key.data.energy = 1500; key.data.size = 4
key.rotation_euler = (math.radians(40), 0, math.radians(50))
world = bpy.data.worlds.new("World"); scene.world = world; world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.75, 0.82, 0.95, 1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.6

# camera looking at the cube
bpy.ops.object.camera_add(location=(6.5, -6.5, 4.2))
cam = bpy.context.object; scene.camera = cam
target = bpy.data.objects.new("Target", None); target.location = (0, 0, 0.9)
scene.collection.objects.link(target)
c = cam.constraints.new("TRACK_TO"); c.target = target; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"
cam.data.lens = 50

common.render_to("out/test.png")
