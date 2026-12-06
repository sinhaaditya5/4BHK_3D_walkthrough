"""Materials from [finishes] in dimensions.toml (Principled BSDF, Cycles).

    import materials
    m = materials.get(D, "marble_floor")      # -> bpy material MAT_marble_floor (cached)
    led = materials.emission(D, "cove", kelvin, strength)

Textures are CC0 sets in assets/textures/<id>/ (color, roughness, normal).
UVs are not needed: every textured material maps Object coordinates through a
box projection at real-world scale (finish `size` = one texture tile).
"""
from __future__ import annotations

import pathlib

import bpy

ROOT = pathlib.Path(__file__).resolve().parents[2]
TEX = ROOT / "assets" / "textures"
_IMG: dict[str, bpy.types.Image] = {}


def _image(path: pathlib.Path, non_color: bool) -> bpy.types.Image | None:
    if not path.exists():
        return None
    key = str(path)
    if key not in _IMG:
        img = bpy.data.images.load(key, check_existing=True)
        img.colorspace_settings.name = "Non-Color" if non_color else "sRGB"
        _IMG[key] = img
    return _IMG[key]


def _new(name: str) -> tuple[bpy.types.Material, bpy.types.NodeTree, bpy.types.Node, bpy.types.Node]:
    m = bpy.data.materials.new(name)
    if m.node_tree is None:
        m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF") or nt.nodes.new("ShaderNodeBsdfPrincipled")
    out = nt.nodes.get("Material Output") or nt.nodes.new("ShaderNodeOutputMaterial")
    return m, nt, bsdf, out


def _tex(nt, vec, img, x, y, blend=0.2):
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = img
    t.projection = "BOX"
    t.projection_blend = blend
    t.interpolation = "Cubic"
    t.location = (x, y)
    nt.links.new(vec, t.inputs["Vector"])
    return t


def get(D, fid: str) -> bpy.types.Material:
    name = f"MAT_{fid}"
    m = bpy.data.materials.get(name)
    if m is not None:
        return m
    f = D.finishes[fid]
    m, nt, bsdf, out = _new(name)
    links = nt.links
    rough = getattr(f, "roughness", 0.5)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = getattr(f, "metallic", 0.0)
    if hasattr(f, "coat"):
        bsdf.inputs["Coat Weight"].default_value = f.coat
        bsdf.inputs["Coat Roughness"].default_value = 0.05
    if hasattr(f, "sheen"):
        bsdf.inputs["Sheen Weight"].default_value = f.sheen
    color = tuple(getattr(f, "color", (0.8, 0.8, 0.8))) + (1.0,)
    bsdf.inputs["Base Color"].default_value = color

    if getattr(f, "glass", False):
        _glass(nt, bsdf, out, f)
        return m

    tex_id = getattr(f, "texture", None)
    if tex_id:
        folder = TEX / tex_id
        col = _image(folder / "color.jpg", False)
        rgh = _image(folder / "roughness.jpg", True)
        nrm = _image(folder / "normal.jpg", True)
        coord = nt.nodes.new("ShaderNodeTexCoord"); coord.location = (-1400, 0)
        mapping = nt.nodes.new("ShaderNodeMapping"); mapping.location = (-1200, 0)
        s = 1.0 / f.size
        mapping.inputs["Scale"].default_value = (s, s, s)
        links.new(coord.outputs["Object"], mapping.inputs["Vector"])
        vec = mapping.outputs["Vector"]
        tint = tuple(getattr(f, "tint", (1, 1, 1))) + (1.0,)
        if col and getattr(f, "color_map", True):          # color_map = false: weave only (normal/roughness)
            tc = _tex(nt, vec, col, -900, 300)
            mul = nt.nodes.new("ShaderNodeMix"); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"
            mul.location = (-500, 300)
            mul.inputs["Factor"].default_value = 1.0
            links.new(tc.outputs["Color"], mul.inputs["A"])
            mul.inputs["B"].default_value = tint
            base = mul.outputs["Result"]
            base = _tile_joints(nt, f, coord, base)
            links.new(base, bsdf.inputs["Base Color"])
        if rgh:
            tr = _tex(nt, vec, rgh, -900, 0)
            mth = nt.nodes.new("ShaderNodeMath"); mth.operation = "MULTIPLY"; mth.use_clamp = True
            mth.location = (-500, 0)
            mth.inputs[1].default_value = 2.0 * rough       # texture mean ~0.5 -> finish roughness
            links.new(tr.outputs["Color"], mth.inputs[0])
            links.new(mth.outputs["Value"], bsdf.inputs["Roughness"])
        if nrm:
            tn = _tex(nt, vec, nrm, -900, -300)
            nm = nt.nodes.new("ShaderNodeNormalMap"); nm.location = (-500, -300)
            nm.inputs["Strength"].default_value = getattr(f, "normal_strength", 0.6)
            links.new(tn.outputs["Color"], nm.inputs["Color"])
            links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])

    if hasattr(f, "translucent"):
        tr = nt.nodes.new("ShaderNodeBsdfTranslucent")
        tr.inputs["Color"].default_value = color
        mix = nt.nodes.new("ShaderNodeMixShader")
        mix.inputs["Fac"].default_value = f.translucent
        links.new(bsdf.outputs["BSDF"], mix.inputs[1])
        links.new(tr.outputs["BSDF"], mix.inputs[2])
        links.new(mix.outputs["Shader"], out.inputs["Surface"])
    return m


def _tile_joints(nt, f, coord, base):
    """Darken thin joint lines on a tile grid (floor slabs), from finish.tile/joint."""
    if not hasattr(f, "tile"):
        return base
    tw, th = f.tile
    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.location = (-700, 600)
    brick.offset = 0.0
    brick.inputs["Scale"].default_value = 1.0
    brick.inputs["Mortar Size"].default_value = f.joint
    brick.inputs["Mortar Smooth"].default_value = 0.3
    brick.inputs["Brick Width"].default_value = tw
    brick.inputs["Row Height"].default_value = th
    brick.inputs["Color1"].default_value = (1, 1, 1, 1)
    brick.inputs["Color2"].default_value = (1, 1, 1, 1)
    brick.inputs["Mortar"].default_value = (0.55, 0.52, 0.48, 1)
    nt.links.new(coord.outputs["Object"], brick.inputs["Vector"])
    mul = nt.nodes.new("ShaderNodeMix"); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"
    mul.location = (-300, 500)
    mul.inputs["Factor"].default_value = 1.0
    nt.links.new(base, mul.inputs["A"])
    nt.links.new(brick.outputs["Color"], mul.inputs["B"])
    return mul.outputs["Result"]


def _glass(nt, bsdf, out, f):
    """Solid glass for camera/glossy rays; transparent to shadow rays so sun
    and lamps light through it (otherwise Cycles treats it as a caustic)."""
    links = nt.links
    col = tuple(f.color) + (1.0,)
    bsdf.inputs["Base Color"].default_value = col
    bsdf.inputs["Transmission Weight"].default_value = 1.0
    bsdf.inputs["IOR"].default_value = getattr(f, "ior", 1.5)
    bsdf.inputs["Roughness"].default_value = getattr(f, "roughness", 0.0)
    if getattr(f, "thin", False):                  # hollow shell (pendant globes), not a solid lens
        bsdf.inputs["Thin Wall"].default_value = True
    transp = nt.nodes.new("ShaderNodeBsdfTransparent")
    transp.inputs["Color"].default_value = col
    lp = nt.nodes.new("ShaderNodeLightPath")
    mx = nt.nodes.new("ShaderNodeMath"); mx.operation = "MAXIMUM"
    links.new(lp.outputs["Is Shadow Ray"], mx.inputs[0])
    links.new(lp.outputs["Is Diffuse Ray"], mx.inputs[1])
    mix = nt.nodes.new("ShaderNodeMixShader")
    links.new(mx.outputs["Value"], mix.inputs["Fac"])
    links.new(bsdf.outputs["BSDF"], mix.inputs[1])
    links.new(transp.outputs["BSDF"], mix.inputs[2])
    links.new(mix.outputs["Shader"], out.inputs["Surface"])


def emission(D, name: str, kelvin: float, strength: float, visible_color=None) -> bpy.types.Material:
    """Emissive material with a blackbody colour (LED strips, filaments, downlight lenses)."""
    mname = f"MAT_led_{name}"
    m = bpy.data.materials.get(mname)
    if m is not None:
        return m
    m, nt, bsdf, out = _new(mname)
    nt.nodes.remove(bsdf)
    em = nt.nodes.new("ShaderNodeEmission")
    bb = nt.nodes.new("ShaderNodeBlackbody")
    bb.inputs["Temperature"].default_value = kelvin
    nt.links.new(bb.outputs["Color"], em.inputs["Color"])
    em.inputs["Strength"].default_value = strength
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return m


def simple(name: str, color, roughness=0.5, metallic=0.0) -> bpy.types.Material:
    """Small one-off material (not a house finish), e.g. a black shadow gap."""
    mname = f"MAT_{name}"
    m = bpy.data.materials.get(mname)
    if m is not None:
        return m
    m, nt, bsdf, out = _new(mname)
    bsdf.inputs["Base Color"].default_value = tuple(color) + (1.0,)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    return m
