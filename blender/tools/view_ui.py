"""GUI start-up for the viewer: every 3D view in Material Preview, looking through the scene camera."""
import bpy


def setup():
    for win in bpy.context.window_manager.windows:
        for area in win.screen.areas:
            if area.type == "VIEW_3D":
                sp = area.spaces.active
                sp.shading.type = "MATERIAL"
                sp.overlay.show_overlays = False
                sp.region_3d.view_perspective = "CAMERA"
    return None


bpy.app.timers.register(setup, first_interval=1.5)
