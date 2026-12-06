"""Download the CC0 textures and props the Blender build uses.

    .venv/bin/python assets/fetch.py            # skips files already there

Everything is CC0 (public domain): ambientCG and Poly Haven. The binaries are
git-ignored; this script and assets/LICENSES.md are tracked, so a fresh clone
gets the same files back. Texture ids here are the names dimensions.toml uses
in [finishes] (texture = "...").
"""
from __future__ import annotations

import io
import json
import pathlib
import sys
import urllib.request
import zipfile

ROOT = pathlib.Path(__file__).resolve().parent
TEX = ROOT / "textures"
MOD = ROOT / "models"
UA = {"User-Agent": "dream-house-build/1.0"}

# id used in dimensions.toml -> (source, asset id, resolution)
TEXTURES = {
    "marble_beige": ("ambientcg", "Marble014", "2K"),   # warm beige floor, gold-brown veins
    "marble_white": ("ambientcg", "Marble012", "2K"),   # white with grey veining: counter, backsplash
    "marble_soft": ("ambientcg", "Marble001", "2K"),    # soft white with faint veins: table
    "wood_dark": ("polyhaven", "dark_wood", "2k"),      # doors, pedestal, legs (tinted per finish)
    "wood_floor": ("polyhaven", "laminate_floor_02", "2k"),
    "fabric": ("polyhaven", "cotton_jersey", "1k"),     # chair upholstery
    # Phase 2
    "marble_black": ("ambientcg", "Marble016", "2K"),   # black with white veins (tinted gold): TV wall, side panels
    "marble_rust": ("ambientcg", "Marble022", "2K"),    # rust-brown with white veins: guest TV wall
    "marble_warm": ("ambientcg", "Marble020", "2K"),    # warm beige, fine veins: bathroom walls
    "marble_floral": ("ambientcg", "Marble008", "2K"),  # beige with brown blotches: master headboard-wall side panels
    "boucle": ("polyhaven", "wool_boucle", "1k"),       # sofa, armchairs, bench
    "teddy": ("polyhaven", "curly_teddy_natural", "1k"),  # shaggy rugs
    "jute": ("polyhaven", "hessian_230", "1k"),         # flat-weave rugs
    "velvet": ("polyhaven", "velour_velvet", "1k"),     # channel-tufted bed / headboards
    "linen": ("polyhaven", "rough_linen", "1k"),        # curtains, bedding
    "walnut": ("polyhaven", "black_walnut_veneer_01", "2k"),  # wardrobes, panels
}
MODELS = {
    "potted_plant_02": "1k",      # counter plant
    "potted_plant_04": "1k",      # small succulent in a white pot
    "ceramic_vase_01": "1k",      # white jar by the backsplash
    "ceramic_vase_02": "1k",
    "food_apple_01": "1k",        # fruit bowl
    "wooden_cutting_board": "1k",
    # Phase 2
    "pachira_aquatica_01": "1k",  # tall indoor plants
    "potted_plant_01": "1k",      # floor plants (balcony, corners)
    "brass_vase_01": "1k",        # gold decor
    "brass_vase_02": "1k",
    "ceramic_vase_03": "1k",
    "ceramic_vase_04": "1k",
    "anthurium_botany_01": "1k",  # small plants on shelves
    "calathea_orbifolia_01": "1k",
    "fern_02": "1k",
    "brass_candleholders": "1k",
    "gaming_console": "1k",
    "shrub_01": "1k",             # balcony planter
}
# Standard names the build looks for in assets/textures/<id>/
MAPS = ("color", "roughness", "normal", "displacement")


def get(url: str) -> bytes:
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read()


def fetch_ambientcg(tid: str, asset: str, res: str) -> None:
    out = TEX / tid
    if all((out / f"{m}.jpg").exists() for m in ("color", "roughness", "normal")):
        print(f"  have {tid} ({asset})")
        return
    out.mkdir(parents=True, exist_ok=True)
    data = get(f"https://ambientcg.com/get?file={asset}_{res}-JPG.zip")
    names = {"_Color.jpg": "color", "_Roughness.jpg": "roughness", "_NormalGL.jpg": "normal",
             "_Displacement.jpg": "displacement"}
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        for n in z.namelist():
            for suffix, std in names.items():
                if n.endswith(suffix):
                    (out / f"{std}.jpg").write_bytes(z.read(n))
    (out / "SOURCE.txt").write_text(f"ambientCG {asset} {res} CC0 https://ambientcg.com/a/{asset}\n")
    print(f"  got  {tid} <- ambientCG {asset} {res}")


def fetch_polyhaven_tex(tid: str, asset: str, res: str) -> None:
    out = TEX / tid
    if all((out / f"{m}.jpg").exists() for m in ("color", "roughness", "normal")):
        print(f"  have {tid} ({asset})")
        return
    out.mkdir(parents=True, exist_ok=True)
    files = json.loads(get(f"https://api.polyhaven.com/files/{asset}"))
    pick = {"Diffuse": "color", "Rough": "roughness", "nor_gl": "normal", "Displacement": "displacement"}
    for key, std in pick.items():
        if key in files and res in files[key] and "jpg" in files[key][res]:
            (out / f"{std}.jpg").write_bytes(get(files[key][res]["jpg"]["url"]))
    (out / "SOURCE.txt").write_text(f"Poly Haven {asset} {res} CC0 https://polyhaven.com/a/{asset}\n")
    print(f"  got  {tid} <- Poly Haven {asset} {res}")


def fetch_polyhaven_model(asset: str, res: str) -> None:
    out = MOD / asset
    gltf = out / f"{asset}.gltf"
    if gltf.exists():
        print(f"  have model {asset}")
        return
    files = json.loads(get(f"https://api.polyhaven.com/files/{asset}"))
    if "gltf" not in files or res not in files["gltf"]:
        print(f"  skip model {asset}: no {res} glTF on Poly Haven")
        return
    entry = files["gltf"][res]["gltf"]
    out.mkdir(parents=True, exist_ok=True)
    gltf.write_bytes(get(entry["url"]))
    for rel, f in entry.get("include", {}).items():
        p = out / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(get(f["url"]))
    (out / "SOURCE.txt").write_text(f"Poly Haven {asset} {res} CC0 https://polyhaven.com/a/{asset}\n")
    print(f"  got  model {asset} {res}")


def main() -> int:
    print("textures")
    for tid, (src, asset, res) in TEXTURES.items():
        (fetch_ambientcg if src == "ambientcg" else fetch_polyhaven_tex)(tid, asset, res)
    print("models")
    for asset, res in MODELS.items():
        fetch_polyhaven_model(asset, res)
    return 0


if __name__ == "__main__":
    sys.exit(main())
