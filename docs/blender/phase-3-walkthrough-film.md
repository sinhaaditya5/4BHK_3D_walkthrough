# Phase 3: walkthrough film

> **Owner's request (verbatim):**
> Make a 60–90 second walkthrough film in Blender, 1920x1080, 30 fps.
> Shots: [in through the arch, drawers opening by the kitchen sink, master bedroom, the living room going from afternoon into evening ...], with slow camera moves from the saved views.
> Skip frames that are already rendered, so it can stop and resume.
> First a quick half-size draft: show me a contact sheet of every shot. Fix what is wrong, then render the full film and join the frames into an MP4.

**Prerequisite:** Phase 2 is approved, so every room is built and `views.toml` and `data/interactions.json` exist. Follow `docs/blender/README.md`.

---

## Enhanced prompt

### 1. Shot list: `blender/film/shots.toml`

The owner named 4 shots and the "…" invites more. Proposed list, **about 84 s** (2520 frames at 30 fps).
Confirm or edit it before rendering.

| # | Shot | Start view → end view | Action | Sec |
|---|---|---|---|---|
| 1 | Arrival | entry stair hall → inside the main door | main door D7 swings open (from `interactions.json`), slow push in | 6 |
| 2 | **In through the arch** | living, facing the kitchen → through the 9'-8" elliptical arch → the dining table | slow dolly at eye height (5'-3") | 8 |
| 3 | **Drawers by the kitchen sink** | close 3/4 view of the base units by the sink | 2–3 drawers glide open one after another, then close | 6 |
| 4 | Dining | the pendants and table | slow lateral slide | 5 |
| 5 | Living, TV wall | `VIEW_living_*` (a matched view) | slow pan across the TV wall and chandelier | 6 |
| 6 | Corridor to guest | through the semicircular arch, along the corridor | guest door D9 opens on approach | 7 |
| 7 | Guest bedroom | `VIEW_guest_*` | slow push in | 6 |
| 8 | Gaming → balcony | `VIEW_gaming_*` | slider D11 opens, the camera drifts toward the balcony | 7 |
| 9 | Kids' room | `VIEW_kids_*` | slow push in | 6 |
| 10 | **Master bedroom** | `VIEW_master_*` | slow dolly from the door toward the bed wall | 7 |
| 11 | Walk-in closet | `VIEW_closet_*` | a wardrobe door and a drawer open | 6 |
| 12 | Master toilet | `VIEW_mtoilet_*` | slow pan | 4 |
| 13 | **Living, afternoon → evening** | wide living view | locked camera with a tiny drift; the sun moves from about 3:30 PM to after sunset (Patna, December). Lamps and coves fade on at dusk, and the sky goes deep blue in the windows. | 10 |
| | | | **Total** | **84** |

- **Camera moves:** each shot starts and/or ends **on a saved view**. Cameras stay **level**: pitch 90°, roll 0, with lens shift for framing.
  - Speed is at most 0.4 m/s walking and at most 8°/s panning, eased with ease-in/out Bézier curves.
  - Never pass through a wall or door leaf: the path is checked against the walking clearance.
- Each shot's door, drawer and slider animation uses its **hinge, axis and travel from `data/interactions.json`**, so the film and the game agree.
- **Time of day:** the sun position comes from the Patna solar formula for the shot's date and time, and drives the Sky Texture and the sun lamp.
  In shot 13, the lamps' strength is keyframed to rise as the sun's elevation falls below 8°.
- Each shot is its own scene, sharing the house collection (linked), so a shot can be re-rendered alone.

### 2. Resumable rendering: `blender/film/render_film.py`

- Output: `out/film/frames/shot_<nn>/####.png`.
- Turn on **Overwrite off + Placeholders on** (`render.use_overwrite = False`, `render.use_placeholder = True`). Already-rendered frames are skipped, and a crash or Ctrl-C loses at most one frame.
  Placeholders, and frames smaller than 1 KB, are treated as missing and re-rendered.
- `--draft` writes to `out/film/draft_frames/` at **50% (960×540)**, every 2nd frame, at low samples.
- `--shots 3,10` re-renders only some shots. `--status` prints done/total per shot, with an ETA.
- One Blender process at a time. Log per-frame times to `out/film/render_log.csv`.

### 3. Draft and contact sheet (gate)

1. Render the half-size draft of every shot.
2. `blender/tools/contact_sheet.py` writes `out/film/contact_sheet.png`: **one row per shot** with 6 frames evenly spaced, captioned with the shot number, name, timecode and duration.
   It also writes `out/film/draft.mp4` (the draft frames joined at 15 fps), for checking motion.
3. **Review it yourself first.** Check framing, level horizons, speed, clipping through walls, doors opening on time, exposure jumps between shots, fireflies and flicker. Fix what is wrong.
4. Open the contact sheet and the draft MP4 on the owner's screen.
5. **Measure** the average draft render time per frame and **estimate the full render time.**
   - If the full film in **Cycles** fits in about 12 hours, continue in Cycles.
   - If not, **ask the owner**: Cycles overnight (about N hours), or EEVEE (about 2–3 hours, slightly less realistic light). See README decision 5.
6. **STOP and wait for the owner's go-ahead.**

### 4. Full render and MP4

- Render at 1920×1080, 30 fps. Use Cycles adaptive sampling (threshold 0.02, max 256) with OIDN (albedo and normal passes).
  Keep the **seed fixed across frames**, so the denoised noise does not crawl, and clamp indirect light to stop fireflies.
- Afterwards check every frame: it exists, its size is above 100 KB, and none is black or blown out (mean-brightness outlier test).
  Re-render failures.
- **Join** with ffmpeg: each shot to `out/film/shots/shot_<nn>.mp4`, then concatenate with 12-frame cross-dissolves between rooms.
  Use a hard cut only where the camera continues through a door.
  - `libx264`, `-crf 16`, `-preset slow`, `-pix_fmt yuv420p`, `-r 30`, `-movflags +faststart`, BT.709 tags.
  - Output: **`out/film/walkthrough_1080p30.mp4`**, plus a small `walkthrough_720p.mp4` for WhatsApp.
- Print the duration, frame count, file size and ffprobe summary, and open the film on the owner's screen.
- Commit the scripts, shot list and contact sheet. Frames and MP4s are git-ignored.

### Done when

- [ ] The draft contact sheet is shown and approved, and fixes are listed.
- [ ] Every frame is rendered, with resume tested (stop the render mid-shot, restart, and confirm it continues).
- [ ] The MP4 is 60–90 s, 1920×1080, 30 fps, and has been checked with ffprobe.

### Time estimate

The draft takes about 1–2 hours. The full film takes about 8–20 hours of rendering in Cycles (2520 frames × 12–30 s), or about 2–3 hours in EEVEE.
The real figure comes from the draft.
