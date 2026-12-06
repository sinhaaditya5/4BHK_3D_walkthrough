"""Shared helpers for every Blender script in this repo.

Import from a script with:
    import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "lib"))
    import common
"""
from __future__ import annotations

import pathlib
import sys

import bpy

ROOT = pathlib.Path(__file__).resolve().parents[2]   # repo root
OUT = ROOT / "out"
SOURCE = ROOT / "source"
FT = 0.3048                                           # 1 foot in metres (Blender works in metres)
INCH = FT / 12


def script_args() -> list[str]:
    """Arguments after `--` on the Blender command line."""
    return sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def clear_scene() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)


def setup_cycles(samples: int = 128, width: int = 1920, height: int = 1080,
                 percent: int = 100, denoise: bool = True) -> bpy.types.Scene:
    """Cycles on the Apple GPU (Metal), AgX view, denoised."""
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for kind in ("METAL", "OPTIX", "CUDA", "HIP"):       # Apple GPU here; NVIDIA on a cloud render box
        try:
            prefs.compute_device_type = kind
        except TypeError:
            continue
        prefs.get_devices()
        if any(d.type == kind for d in prefs.devices):
            break
    if not any(d.type == prefs.compute_device_type for d in prefs.devices):
        prefs.compute_device_type = "NONE"                 # no GPU (cloud CPU box): render on the CPU
    for d in prefs.devices:
        d.use = d.type == prefs.compute_device_type
    scene.cycles.device = "GPU" if any(d.use for d in prefs.devices) else "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = denoise
    scene.render.resolution_x = width
    scene.render.resolution_y = height
    scene.render.resolution_percentage = percent
    scene.view_settings.view_transform = "AgX"
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    return scene


def render_to(path: pathlib.Path | str) -> pathlib.Path:
    path = pathlib.Path(path)
    if not path.is_absolute():
        path = ROOT / path
    path.parent.mkdir(parents=True, exist_ok=True)
    bpy.context.scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)
    print(f"RENDERED {path}  (device={bpy.context.scene.cycles.device})")
    return path
