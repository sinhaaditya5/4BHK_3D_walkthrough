# Blender build

Claude runs Blender **headless** from the command line: Python scripts in, renders and files out.
You never need to open the Blender window, but you can open any `.blend` in `out/blend/` to look around.

## Setup (done, tested 6 Dec 2026)

| Item | Value |
|---|---|
| Blender | **5.3.0** at `/Volumes/Aditya ssd/Applications/Blender.app` (the old 5.0.1 is kept as `Blender-5.0.1.app`) |
| Render device | Cycles on the **Apple M4 GPU (Metal)**, denoised with OpenImageDenoise |
| Blender's Python | 3.13, with numpy and tomllib built in |
| Tools Python | `.venv/` (Pillow, reportlab, numpy), used for side-by-sides, contact sheets and PDFs: `python3 -m venv .venv && .venv/bin/pip install -r requirements.txt` |
| Video | ffmpeg 9 (Homebrew) |
| Smoke test | `./blender/run.sh blender/scripts/test_cube.py` → `out/test.png`. The first ever run takes about 3 minutes because macOS compiles the GPU shaders once; after that it takes **5 seconds**. |

## How to run it

```
.venv/bin/python assets/fetch.py                       # once: CC0 textures and props (git-ignored)
.venv/bin/python blender/tools/check_dims.py           # closure checks + cross-check with web/plan.js
.venv/bin/python blender/tools/list_assumed.py         # -> docs/assumed_dimensions.md
.venv/bin/python blender/tools/test_no_literals.py     # build.py / shell.py hold no sizes
./blender/run.sh blender/build.py -- --rooms kitchen   # shell + kitchen -> out/blend/house.blend
./blender/run.sh blender/render.py -- --room kitchen --test    # framing tests (half size, seconds)
./blender/run.sh blender/render.py -- --room kitchen           # full Cycles renders (skips existing; --force)
.venv/bin/python blender/tools/match_camera.py         # camera solver report (--write VIEW to store)
.venv/bin/python blender/tools/pairs.py --room kitchen # reference | render side-by-sides -> out/pairs/
```

`run.sh` starts Blender with `--background --factory-startup`, so your personal Blender settings never affect a build.
Each script sets up its own GPU and render settings through `blender/lib/common.py`.

## Layout

```
dimensions.toml          every measurement (repo root); the only source of numbers
blender/
  run.sh                 headless runner
  build.py               shell (walls, floors, ceilings, beam, coves, doors, windows, outside) + room scripts
  render.py              renders the views of a room
  views.toml             one level camera per reference image
  rooms/kitchen.py       kitchen furniture, decor and lights
  lib/dims.py            loads dimensions.toml, ft-in -> metres (no bpy: the tools use it too)
  lib/shell.py           the shell builder (no dimension literals)
  lib/geo.py             mesh helpers (bmesh)
  lib/materials.py       finishes -> Principled materials, CC0 textures at real scale
  lib/furniture.py       cabinets, drawers, glass cabinets, table, chairs, pendants, downlights
  lib/exterior.py        roof overhang, floors below, ground, trees, balcony railing, sky + sun
  lib/sun.py             Patna sun position
  lib/camera.py          level cameras from views.toml, render settings
  tools/                 check_dims, list_assumed, test_no_literals, match_camera, pairs
assets/                  fetch.py + LICENSES.md (textures/ and models/ are git-ignored)
out/                     blend/ (ignored), renders/, pairs/
```

## The plan

The build runs in four phases. Each phase has a detailed prompt in [`docs/blender/`](../docs/blender/):

1. [Phase 1](../docs/blender/phase-1-dimensions-shell-kitchen.md): `dimensions.toml`, the shell, the kitchen, and side-by-sides with the references
2. [Phase 2](../docs/blender/phase-2-all-rooms-drawings-checks.md): every room, a top view, PDF drawings, a numbers check, and `interactions.json`
3. [Phase 3](../docs/blender/phase-3-walkthrough-film.md): a 60–90 s walkthrough film
4. [Phase 4](../docs/blender/phase-4-browser-export.md): a compressed `.glb`, baked light, and the new browser walkthrough

Nothing in a phase runs until you say so.
