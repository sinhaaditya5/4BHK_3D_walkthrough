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

## How to run a script

```
./blender/run.sh blender/scripts/test_cube.py            # from the repo root
./blender/run.sh blender/build.py -- --room kitchen      # args after -- go to the script
```

`run.sh` starts Blender with `--background --factory-startup`, so your personal Blender settings never affect a build.
Each script sets up its own GPU and render settings through `blender/lib/common.py`.

## Layout

```
blender/
  run.sh           headless runner
  lib/common.py    paths, units (FT, INCH), Cycles-on-Metal setup, render_to()
  scripts/         one-off scripts (test_cube.py)
  rooms/           one furniture script per room          (Phase 1+)
  build.py         walls, floors, ceilings, doors, windows (Phase 1)
  tools/           pairs, checks, drawings, export helpers (Phase 1+)
dimensions.toml    every measurement (repo root)          (Phase 1)
out/               everything generated: renders, pairs, PDFs, film, exports
```

## The plan

The build runs in four phases. Each phase has a detailed prompt in [`docs/blender/`](../docs/blender/):

1. [Phase 1](../docs/blender/phase-1-dimensions-shell-kitchen.md): `dimensions.toml`, the shell, the kitchen, and side-by-sides with the references
2. [Phase 2](../docs/blender/phase-2-all-rooms-drawings-checks.md): every room, a top view, PDF drawings, a numbers check, and `interactions.json`
3. [Phase 3](../docs/blender/phase-3-walkthrough-film.md): a 60–90 s walkthrough film
4. [Phase 4](../docs/blender/phase-4-browser-export.md): a compressed `.glb`, baked light, and the new browser walkthrough

Nothing in a phase runs until you say so.
