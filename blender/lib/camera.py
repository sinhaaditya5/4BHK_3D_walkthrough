"""Level cameras from blender/views.toml.

    import camera
    V = camera.load_views()                    # {name: view dict, ...}, plus V["_render"]
    cam = camera.apply(D, "kitchen_kitchen", V["kitchen_kitchen"])

A camera is level: pitch 90° (horizontal) and roll 0. Framing up/down is lens
shift only, so vertical edges stay vertical. heading_deg is a compass bearing
(0 = North = +X, 90 = East = -Y).
"""
from __future__ import annotations

import math
import pathlib
import tomllib

import bpy

import dims

ROOT = pathlib.Path(__file__).resolve().parents[2]
VIEWS = ROOT / "blender" / "views.toml"
SENSOR_MM = 36.0


def load_views():
    with open(VIEWS, "rb") as f:
        raw = tomllib.load(f)
    out = {k: v for k, v in raw["view"].items()}
    out["_render"] = raw["render"]
    return out


def heading_to_rz(heading_deg: float) -> float:
    """Blender camera Z rotation (with X = 90°) that looks along a compass bearing."""
    return -math.radians(heading_deg + 90)


def direction(heading_deg: float):
    h = math.radians(heading_deg)
    return (math.cos(h), -math.sin(h), 0.0)


def apply(D, name: str, v: dict) -> bpy.types.Object:
    scene = bpy.context.scene
    cname = f"VIEW_{name}"
    cam = bpy.data.objects.get(cname)
    if cam is None:
        cam = bpy.data.objects.new(cname, bpy.data.cameras.new(cname))
        scene.collection.objects.link(cam)
    x, y, z = (dims.L(p) for p in v["position"])
    cam.location = (x, y, z)
    cam.rotation_euler = (math.radians(90), 0.0, heading_to_rz(v["heading_deg"]))
    cd = cam.data
    cd.sensor_fit = "HORIZONTAL"
    cd.sensor_width = SENSOR_MM
    cd.lens = v["lens_mm"]
    cd.shift_x = v.get("shift_x", 0.0)
    cd.shift_y = v.get("shift_y", 0.0)
    cd.clip_start = 0.05
    cd.clip_end = 500
    scene.camera = cam
    w, h = v["resolution"]
    scene.render.resolution_x, scene.render.resolution_y = w, h
    vs = scene.view_settings
    vs.exposure = v.get("exposure", 0.0)
    if "white_balance_k" in v:
        vs.use_white_balance = True
        vs.white_balance_temperature = v["white_balance_k"]
        vs.white_balance_tint = v.get("white_balance_tint", 10.0)
    cam["ref"] = v["ref"]
    return cam


def render_settings(R: dict):
    scene = bpy.context.scene
    c = scene.cycles
    c.use_adaptive_sampling = True
    c.adaptive_threshold = R["noise_threshold"]
    c.samples = R["max_samples"]
    c.adaptive_min_samples = R["min_samples"]
    c.sample_clamp_indirect = R["clamp_indirect"]
    c.use_light_tree = R["light_tree"]
    c.use_denoising = R["denoise"]
    try:
        c.denoiser = "OPENIMAGEDENOISE"
        c.denoising_input_passes = "RGB_ALBEDO_NORMAL"
    except TypeError:
        pass
    scene.view_settings.view_transform = R["view_transform"]
    try:
        scene.view_settings.look = R["look"]
    except TypeError:
        pass
