# Phase 2: every room, top view, drawings, numbers check, interactions

> **Owner's request (verbatim):**
> Now do every room the same way, one at a time, with a side-by-side for each.
> Then:
> 1. Build the whole floor and render a top view with the roof off.
> 2. For each room: floor plan, ceiling plan and 4 wall elevations with dimensions, from the model, as one PDF.
> 3. A numbers check: every room size and opening against dimensions.toml. Report any difference.
> 4. Save every door, drawer and seat with its hinge, axis and travel in a JSON. We need it for the game.
> Run one room at a time, not many in parallel.

**Prerequisite:** the owner has approved the Phase 1 kitchen. Follow all of `docs/blender/README.md`.

---

## Enhanced prompt

### Part A: the rooms, one at a time

Repeat Phase 1, Step 3 and Step 4 for each room **in this order**. Before each room, add its furniture sizes to `dimensions.toml` under `[furniture.<room>]`, marking every one `# ASSUMED`.
Then regenerate `docs/assumed_dimensions.md`.

| # | Room | References | Main features to copy |
|---|---|---|---|
| 1 | living | `living_room/` (4) | TV wall with a black marble panel and LED shelf, gold ring chandelier, two ceiling fans, arches at both ends, L-sofa, round coffee tables, ottoman. Re-render `kitchen_and_dining/dining.png` now that the living room is furnished. |
| 2 | master | `master_bedroom/` (4) | channel-tufted headboard wall with fluted panels and marble/floral side panels, oval niche mirrors, bench, two armchairs with a side table, fan, AC unit, curtains. The couple portrait becomes a landscape print. |
| 3 | closet | `walk_in_closet/` (4) | walnut and bronze-glass wardrobes with LED, a lit full-height mirror, a fluted panel, and an island (3'-1" × 1'-7" so the door clears, as approved). Wardrobe doors and drawers move. |
| 4 | mtoilet | `bathroom/` (4) | leaf-pattern feature tile, glass shower screen, black rain shower and fixtures, lit niche, wall-hung WC, floating vanity, backlit mirror. No entrance door; the beam is overhead. |
| 5 | kids | `kids_room/` (4) | blue grid panel wall, planet wallpaper, pink channel bed, painted sliding wardrobe (abstract shapes), wavy cloud ceiling with a cove, fan, Juliet railing at the French window. |
| 6 | ctoilet | `bathroom/` (4) | as the master toilet, but no glass screen (both doors swing in, as approved). The shower is in the alcove. |
| 7 | guest | `guest_bedroom/` (4) | rust-marble TV wall with an LED niche shelf, arched black-framed mirror, dressing table with the stool tucked in, bench, fan, armchair. |
| 8 | gtoilet | `bathroom/` (4) | as above, sized to 9'-7" × 4'-11". |
| 9 | gaming | `gaming_room/` (3) | TV on the long inner wall, desk with RGB setup and gaming chair on the east wall, floating shelves, bean bag, fan, LED strips, neon art (no superhero posters). Glazed slider to the balcony. |
| 10 | balcony | none | deck floor, railing, planter (2'-8" × 2'-10" × 2' high), two chairs and a small table. Styled to match the home. |
| 11 | corridor, niche, lobby, utility, entry | none | finishes matching the home. Niche: 4 sliding shutters. Utility: washer, sink, shelves, the 3'-4" window. Entry: the dog-leg stair as drawn, the main door, granite. |

**For every room:**

1. Write `blender/rooms/<room>.py`, using only TOML numbers. Moving parts are separate objects with their origin on the pivot, and seats get a `seat` marker empty.
2. Add the room's views to `views.toml`: a level camera with lens shift, matched to each reference image, using the same method as Phase 1.
3. Render with Cycles to `out/renders/<room>/`. Existing renders are skipped.
4. Make the pairs: `out/pairs/<room>/<ref>.png` and `_sheet.png`.
   - Review every pair yourself and fix what you can.
   - Note what is left in the caption: for example "layout follows the plan: the window is on the west wall, not where the image has it".
5. Commit, then open the pairs on the owner's screen and show them in chat.
6. **Wait for the owner's approval before the next room** (README decision 3), unless the owner has said to run straight through.

Rooms without references get two views each: a level eye-height view from the doorway and one from the opposite corner. No pairs for them, just the renders.

**Never run two rooms or two renders at once.** One Blender process at a time.

### Part B: the whole floor, top view, roof off

- `blender/tools/topview.py` builds everything with all furniture, hides ceilings, the beam, coves, ceiling lamps, fans and the roof, and **cuts the walls at 7'-6"**.
  The cut faces get a dark cap, so the walls read like a plan.
- Two renders:
  - `out/topview_ortho.png`: a top-down **orthographic** camera, North (plan right) to the right as in the plan, at 4000 px wide.
    Room labels with sizes, a north arrow and a scale bar are added in post (Pillow).
  - `out/topview_persp.png`: a 3/4 bird's-eye perspective (dollhouse) view.
- Daylight is soft afternoon light plus the lamps on, so every room reads.
- Open both on the owner's screen.

### Part C: drawings, from the model, as ONE PDF

`blender/tools/drawings.py` measures the **built model in `out/blend/house.blend`**, not the TOML. That way the drawings prove the model.

**How:**

- **Plan cuts:** `bmesh.ops.bisect_plane` slices walls, doors and windows at **4'-0"** above the floor, giving vector polylines.
  Furniture below the cut is drawn as its outline from the top-view projection, in a lighter line.
- **Ceiling plan (reflected):** slice at 9'-11" and project the ceiling items: coves and false-ceiling edges, the beam, downlights, pendants, fans, and the chandelier with its height.
- **Elevations:** one per wall (N, E, S, W by compass, as in `notes.md`), seen from inside the room.
  Use an orthographic Freestyle line render (Workbench + Freestyle, hidden lines off) at a known scale. Overlay vector dimensions computed from the model.
- Draw everything with **reportlab** on **A3 landscape**. Each room gets 6 sheets: floor plan, ceiling plan, and 4 elevations.
  - **Plan:** 1:50. Show clear room sizes in ft-in, wall thicknesses, every opening (width, and position from the nearest corner), door swings as arcs, the north arrow, room area (sq ft), and a scale bar.
  - **Ceiling plan:** ceiling height, cove drop and width, beam underside, and fixture positions with heights.
  - **Elevations:** 1:25. Show wall length, ceiling height, door/window widths, sill and head heights, and cabinet/furniture heights.
- Each sheet has a title block: project, room, sheet title, scale, date, sheet n of N, and "measured from out/blend/house.blend (git <short sha>)".
- Output: **`out/drawings/house_drawings.pdf`** (one file, with PDF bookmarks per room) plus `out/drawings/<room>.pdf` copies for convenience.
- Render 3 sample pages to PNG and show them. Then report the page count.

### Part D: numbers check (model vs `dimensions.toml`)

`blender/tools/check_numbers.py` runs inside Blender against the built model.

- **Room sizes:** clear width and depth from wall face to wall face, measured by **ray casts at 1'-0", 3'-0" and 6'-0" heights**, at 3 stations along each wall. Also floor area from the floor polygon, and ceiling height by ray cast at the room centre.
- **Openings:** width, height, sill, offset from the wall start, swing direction, and that the hinge axis is vertical and on the jamb.
- **Shell sanity:** walls with no overlaps or gaps, every room closed, no flipped normals, and no objects outside the building envelope.
- **Tolerance:** ±1/8" (3 mm). Report a **table of every check** (expected, measured, diff, pass/fail) to `out/checks/numbers_check.md` and `.csv`.
  List **every difference** at the top, with its cause and fix. Also list the plan labels that differ from the built size on purpose, citing the approval in `ASSUMPTIONS.md`.
- Exit non-zero if any unexplained difference remains. Fix the model (not the TOML) unless the TOML itself is wrong; if so, say so.

### Part E: `data/interactions.json` (for the game)

`blender/tools/export_interactions.py` reads the pivots straight from the model:

```json
{
  "version": 1,
  "units": "metres",
  "frames": {
    "blender": "+X north (plan right), +Y west (plan up), +Z up; origin = outer bottom-left corner, finished floor",
    "gltf":    "+X north, +Y up, +Z east; gltf = (bx, bz, -by)"
  },
  "items": [
    { "id": "D1", "type": "hinged_door", "object": "DOOR_D1", "rooms": ["lobby", "master"], "opens_into": "master",
      "hinge": { "blender": [0,0,0], "gltf": [0,0,0] }, "axis": { "blender": [0,0,1], "gltf": [0,1,0] },
      "travel": { "kind": "rotate", "closed_deg": 0, "open_deg": 95, "sign": 1 },
      "size": { "width": 1.067, "height": 2.134, "thickness": 0.04 }, "handle": { "blender": [0,0,0], "gltf": [0,0,0] },
      "clearance_ok": true },
    { "id": "kitchen__base_cab_03__drawer_2", "type": "drawer", "room": "kitchen",
      "axis": { "blender": [0,1,0], "gltf": [0,0,-1] }, "travel": { "kind": "slide", "closed_m": 0, "open_m": 0.45 } },
    { "id": "D11", "type": "sliding_door", "panels": ["DOOR_D11_a", "DOOR_D11_b"], "axis": {}, "travel": { "kind": "slide", "open_m": 1.22 } },
    { "id": "kitchen__chair_1", "type": "seat", "room": "kitchen",
      "sit_point": { "blender": [], "gltf": [] }, "facing_deg": 90, "seat_height_m": 0.46, "eye_height_m": 1.15 }
  ]
}
```

- **Types:** hinged_door, sliding_door, shutter, wardrobe_door, cabinet_door, drawer and seat (chairs, sofa places, beds, bench, armchairs, bean bag, gaming chair, stools).
- **Every open position is tested:** the item opens to full travel without hitting a wall or furniture (bounding-box sweep in Blender).
  If it can't, record the travel limit it can reach and list it. Never move the item.
- Validate against a JSON Schema (`data/interactions.schema.json`), and print counts per type and per room.

### Done when

- [ ] 16 spaces are built. Every referenced room has its pairs, each shown and approved.
- [ ] `out/topview_ortho.png` and `out/topview_persp.png` are shown.
- [ ] `out/drawings/house_drawings.pdf` has 6 sheets × each room, from the model, and sample pages are shown.
- [ ] `out/checks/numbers_check.md` is reported, with every difference listed and explained.
- [ ] `data/interactions.json` is validated, with its counts reported.
- [ ] Commits after each room and after each part (no Claude co-author).

### Time estimate

About 1–2 hours per room including renders, 2–3 hours for Parts B–E, and about 12–25 hours in total spread over owner reviews.
