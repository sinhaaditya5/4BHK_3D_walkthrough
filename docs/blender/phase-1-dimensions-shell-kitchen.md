# Phase 1: dimensions, shell, and the kitchen

> **Owner's request (verbatim):**
> In source/ are the plan, the reference images and notes.md (ceiling, door height, city, north, door swings).
> 1. Put EVERY measurement in one file, dimensions.toml. Every number the plan does not give gets "# ASSUMED" and goes in a list for me.
> 2. Write blender/build.py: it builds the shell (walls, floors, ceilings, doors, windows) only from that file, and one script per room for its furniture.
> 3. Build one room first: [the kitchen]. Furnish it from its images. Render it with Cycles from the same angle as each image. Keep the camera level (use lens shift) so walls stay straight.
> 4. Put each reference image next to your render in one image (out/pairs/) and show me.
> Do not start the next room until I approve this one.

---

## Enhanced prompt

You are building a to-scale Blender model of the 4 BHK flat in `source/floor_plan.png`. Blender 5.3 runs headless through `./blender/run.sh`.
Follow the rules and conventions in `docs/blender/README.md`: units, axes (+X = North = plan right), names and folders.

### Inputs (read all of them first)

- `source/floor_plan.png`: the plan. The overall size is 78'-4" × 29'-4"; the red labels are given numbers.
- `source/notes.md`: ceiling 10'-0", doors 7'-0", Patna 25.594° N 85.138° E (IST), north = plan right, and every door swing.
- `docs/ASSUMPTIONS.md`: every plan reading the owner approved (for example gaming 19'-1", guest toilet 9'-7", balcony 10'-7", the 25" beam, the windows, and the kitchen layout).
- `web/plan.js`: the web walkthrough's reconciled coordinates, in feet, origin top-left, z pointing down.
  Use it to **cross-check** the TOML. It is not the source of truth.
- `source/references/kitchen_and_dining/` (7 images):
  `kitchen.png`, `dining.png`, `warm-contemporary-kitchen-and-dining-retreat-3.png`, `warm-modern-kitchen-and-dining-interior-2.png`, `warm-modern-kitchen-and-dining-interior-3.png`, `warm-modern-kitchen-and-dining-retreat-1.png`, `warm-modern-kitchen-and-dining-space-2.png`.

### Step 1: `dimensions.toml` (repo root): every measurement, one file

Build it with these sections:

```toml
[meta]       # units = "ft-in", origin, axes, plan file, plan scale (px per ft), source notes
[levels]     # ceiling, door head, window sill/head, slab, beam depth/width/underside, skirting, false-ceiling drops
[walls]      # thickness classes: outer 9", inner 9", partition 4½", special (11" master/kitchen)
[[wall]]     # id, start [x, y], end [x, y], thickness, class, rooms either side
[[opening]]  # id (D1…D12, W…, arch…), wall id, offset from wall start, width, sill, head, kind, hinge side, swings into, leaf count
[[room]]     # id, name, polygon [[x, y]…], floor finish, wall finish, ceiling height and drops
[plan_labels]# every red label on the plan, verbatim (even the wrong ones), with what it measures
[furniture.kitchen]  # every furniture size: counter height/depth, toe kick, wall-cabinet bottom/top, table, chairs, pendants…
[finishes]   # finish ids with colour/roughness or texture ids (no numbers left hidden in scripts)
```

Rules:

- Write every length **as the plan writes it** (`"12'-2\""`, `"4½\""`). Coordinates are chains of plan dimensions.
  Each coordinate gets a trailing comment showing the chain, for example `# = 9" outer + 6'-8" toilet + 4½" partition`.
- A number gets **`# ASSUMED (<why>)`** if the plan does not state it. That includes numbers measured off the drawing, approved readings that override a label, and every furniture size.
  Example: `gaming_width = "19'-1\""  # ASSUMED (approved: label 15'-3" treated as a typo; drawing ≈ 19'-2")`.
- `blender/tools/list_assumed.py` scans the TOML and writes **`docs/assumed_dimensions.md`**: a table of key, value, reason and section.
  Run it at the end of the step and show the owner the count and the list.
- **Closure checks** (script, printed): the chains along the top and bottom must add up to 78'-4" and the cross-chains to 29'-4" / 26'-5".
  Room polygons must not overlap, and walls must enclose every room. Fail loudly on any gap above 1/8".
- Cross-check against `web/plan.js`: convert its coordinates and report every difference above ½".
  Each difference must be explained (an approved reading) or fixed in the TOML.

### Step 2: `blender/build.py`: the shell, only from the TOML

- `blender/lib/dims.py` loads the TOML (tomllib), parses ft-in strings to metres, and exposes typed records.
  There is **no other place numbers come from**. A unit test in `blender/tools/test_no_literals.py` fails if `build.py` or `lib/shell.py` contains a dimension literal (any number other than 0, 1, 2, 0.5 or a unit constant).
- What it builds:
  - **Walls** as clean solids, with openings cut by boolean (applied, so the mesh is clean). Corners are mitred, with no z-fighting and no overlaps.
    Walls get a skirting (height from TOML).
  - **Floors** per room polygon (5" slab), with the finish material per room.
  - **Ceilings** at 10'-0" per room, plus the 25" beam (underside 7'-11", 11" wide) through the closet, utility and master-toilet entrance.
  - **False-ceiling coves** where a room's TOML entry has them. The kitchen and living references show perimeter LED coves.
  - **Doors:** frame, leaf, and handle. The leaf origin sits **exactly on the hinge axis**, and its swing direction comes from TOML.
    The main door is teak, room doors dark wood, toilet doors grey.
  - **D11** is a 2-panel glazed slider. **D12** is 4 shutters of 2'-0".
  - **Arches:** the elliptical 9'-8" kitchen–living arch springs at 7'-3" with its top at 9'-3". The semicircular corridor arch springs at 6'-11" with its top at 9'-3".
  - **Windows:** frame, glass (thin solid with real thickness, so Cycles refracts correctly) and sill, as listed in `docs/ASSUMPTIONS.md` §E.
  - **Outside:** the floor slab edge, a simple parapet/railing for the balcony, a ground plane 34' below, simple tree masses (low poly), and a Sky Texture world with the Patna sun.
- Collections: one `ROOM_<id>` per room, plus `SHELL`, `OPENINGS`, `EXTERIOR` and `LIGHTS`. The file is saved to `out/blend/house.blend`.
- CLI: `./blender/run.sh blender/build.py -- [--rooms kitchen] [--no-furniture] [--save out/blend/house.blend]`.
  It builds the full shell every time, because neighbouring rooms show through doors. Then it runs the furniture script for each requested room.

### Step 3: the kitchen: furnish, light, render

**Furniture:** `blender/rooms/kitchen.py`, plus shared parametric builders in `blender/lib/furniture.py` (cabinet, drawer stack, glass cabinet, table, chair, pendant).

- **Layout:** the approved one. The **straight counter as drawn** runs 12'-2" along the east wall, 2'-0" deep, with the 4'-0" window over the sink (sill 3'-6").
  Add the **6-seat dining table**. **No island, no bar stools**, unless the owner changes decision 1 in the README.
- **From the images:**
  - greige flat-panel, handle-less base cabinets with groove pulls
  - tall dark-framed **glass display cabinets** with warm internal LED
  - marble countertop and full-height marble backsplash (warm white with grey-gold veining)
  - wall cabinets in the same greige
  - under-cabinet LED strip
  - **3 amber glass pendants** over the table
  - a white marble-top table with cream upholstered chairs on dark legs
  - a light marble floor with soft reflections
  - a perimeter **LED cove** and recessed downlights
  - a plant, a fruit bowl and a vase as small decor
  - the sink and tap, the hob, and the chimney/hood
- **Every size comes from `[furniture.kitchen]`** in the TOML (all marked `# ASSUMED`): counter 2'-10" high, toe kick 4", wall cabinets from 4'-8" to 7'-0", table 6'-0" × 3'-0" × 2'-6", chair seat 1'-6", pendant bottoms 2'-6" above the table, and so on.
- **Moving parts are built as separate objects**, ready for Phase 2's `interactions.json`:
  - every drawer: its origin at the drawer front, with a slide axis and travel
  - every cabinet door: its origin on the hinge
- **Materials:** Principled BSDF. CC0 PBR textures (Poly Haven / ambientCG) for the marble, wood and fabric, fetched by `assets/fetch.py` and listed in `assets/LICENSES.md`.
  Real-world UV scale (texture size in metres from TOML `[finishes]`).

**Lights:**

- Daylight from the Sky Texture with the Patna sun, at a time that matches the images' warm look (about 4:30 PM, early December).
- Window light portals.
- Interior lamps: emissive cove strips, downlights (spots with soft falloff), pendant bulbs, and the cabinet LEDs. Colour temperature about 2700–3000 K.
- One exposure value per view, in `views.toml`.

**Cameras (one per reference image), stored in `blender/views.toml`:**

- **Level camera:** pitch exactly 90° (looking horizontal) and roll 0. Framing up or down is done **only with lens shift** (`shift_y`, and `shift_x` if needed), so vertical edges stay vertical.
- **Matching method,** for each image:
  1. Find the horizon line: where horizontal edges parallel to the view converge (the vanishing point).
     Its row sets `shift_y = (H/2 − horizon_row) / W` for a landscape frame, and its column sets the yaw.
  2. Camera height = the height where the horizon crosses known objects (counter top 2'-10", door head 7'-0"). It is usually about 4'-6" to 5'-0".
  3. Focal length from the horizontal field of view, using the known widths in frame: counter run, arch 9'-8", window 4'-0".
  4. Refine with `blender/tools/match_camera.py`: a small least-squares solver (numpy) that takes 4–8 hand-picked image points of known 3D points and solves position, yaw, focal length and shift with pitch and roll fixed.
     Then make a final visual tweak.
- **Same aspect as the reference:** 1672×941 for the generated images, and the native size for `kitchen.png` / `dining.png`.
- The reference images are AI concept renders, so their rooms are not to scale. **Match the viewpoint, composition, materials and mood, never the size.**
  If the matching camera would sit outside the room or inside a wall, put it at the nearest valid spot (an adjacent room or the arch opening), widen the lens, and **note it in the pair caption**.

**Render:** Cycles on the Metal GPU, adaptive sampling (noise threshold 0.01, max 1024 samples), OpenImageDenoise with albedo and normal passes, light tree on, AgX view.
Clamp indirect light at 10 to avoid fireflies.
Output goes to `out/renders/kitchen/<ref stem>.png`, and existing renders are skipped unless `--force` is given.
Do a quick 25%-size test render of each view first, to check framing in seconds.

### Step 4: side-by-sides

- `blender/tools/pairs.py` (`.venv` Python, Pillow) writes `out/pairs/kitchen/<ref stem>.png`. Each pair image has:
  - the **reference on the left** and the **render on the right**, at the same height, with a thin gap
  - a caption bar: room, reference file, camera (position in ft-in, height, lens, shift), samples, render time, and any note such as "camera moved 2' back: room is smaller than in the image"
- Also write `out/pairs/kitchen/_sheet.png`: all pairs stacked, to review in one look.
- **Look at every pair yourself before showing it.** Write down what differs (materials, light, layout, framing) and fix what is fixable.
  Report what is left and why. For example, the island in the references is intentionally absent.
- Open the pairs on the owner's screen (`open`) and show them in chat.

### Done when

- [ ] `dimensions.toml` passes the closure checks and the cross-check, and `docs/assumed_dimensions.md` lists every ASSUMED number with a count.
- [ ] `build.py` builds the shell from the TOML alone, and `test_no_literals.py` passes.
- [ ] The kitchen is furnished, with drawers and doors as separate pivoted objects.
- [ ] 7 renders and 7 pairs, plus `_sheet.png`, are shown to the owner.
- [ ] One commit (no Claude co-author).
- [ ] **STOP. Do not start any other room until the owner approves the kitchen.**

### Time estimate

About 1.5–3 hours of work. Renders take about 1–4 minutes each on the M4 GPU at 1672×941.
