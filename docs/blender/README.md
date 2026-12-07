# Blender house: plan in 4 phases

**Status: Phase 1 done and approved by the owner (6 Dec 2026). Phases 2–4 run only when the owner says "execute phase N".**

Each phase file is an enhanced prompt. When the owner asks for a phase, it is executed exactly as written there.

| Phase | File | Ends with | Owner gate |
|---|---|---|---|
| 1 | [phase-1-dimensions-shell-kitchen.md](phase-1-dimensions-shell-kitchen.md) | `dimensions.toml`, the shell, the kitchen furnished, and side-by-sides | approve the kitchen |
| 2 | [phase-2-all-rooms-drawings-checks.md](phase-2-all-rooms-drawings-checks.md) | every room, a top view, the drawings PDF, the numbers check, and `interactions.json` | approve each room, then the whole set |
| 3 | [phase-3-walkthrough-film.md](phase-3-walkthrough-film.md) | a half-size draft contact sheet, then the final MP4 | approve the contact sheet |
| 4 | [phase-4-browser-export.md](phase-4-browser-export.md) | `.glb`, light maps, the new one-file walkthrough, the https server, and a Chrome test report | final report |

---

## Rules for every phase

1. **The plan is law.** Never move a wall, door or opening from `source/floor_plan.png` without the owner's approval.
   The plan readings the owner already approved are in `docs/ASSUMPTIONS.md` and `source/notes.md`. Use them as they are.
2. **One source of numbers.** Every measurement lives in `dimensions.toml`. Scripts read numbers from it and never hard-code them.
3. **Mark what is not given.** Every number the plan does not state carries `# ASSUMED` and appears in `docs/assumed_dimensions.md`.
   That list is generated from the TOML, so the two can never disagree.
4. **One room at a time.** Never build or render rooms in parallel. Finish a room, show it, and wait where a gate says so.
5. **Show, don't claim.** Every visual step ends by opening the image on the owner's screen (`open <file>`) and looking at it.
   Every check prints its numbers.
6. **Resumable.** Long jobs (renders, bakes, film) skip outputs that already exist, so they can stop and restart.
7. **Git:** commit at the end of each approved step. Commits carry **no Claude co-author line**.

## Conventions (fixed in Phase 1 and used everywhere after)

### Units and axes

- Blender works in **metres**. `dimensions.toml` is written in **feet-inches exactly as the plan writes them** (`"12'-2\""`).
  `blender/lib/dims.py` converts them (1 ft = 0.3048 m).
- **Origin:** the outer **bottom-left** corner of the building on the plan, at finished floor level.
- **+X** = plan right = **North**. **+Y** = plan up = **West**. **+Z** = up.
  So bottom = East and left = South, matching `source/notes.md`.
- glTF and three.js use Y-up: `(x, y, z)` in Blender becomes `(x, z, -y)` in glTF.
  `interactions.json` stores both forms.

### Names

| Thing | Pattern | Example |
|---|---|---|
| Room collection | `ROOM_<id>` | `ROOM_kitchen` |
| Wall | `WALL_<id>` | `WALL_kitchen_E` |
| Door leaf (origin at the hinge) | `DOOR_<plan id>` | `DOOR_D1` |
| Window | `WIN_<room>_<n>` | `WIN_kitchen_1` |
| Furniture | `<room>__<item>` | `kitchen__base_cab_03` |
| Moving part (origin at its pivot) | `<room>__<item>__<part>` | `kitchen__base_cab_03__drawer_2` |
| Material | `MAT_<finish>` | `MAT_marble_floor` |
| Saved view | `VIEW_<room>_<ref stem>` | `VIEW_kitchen_kitchen` |

Room ids: `entry, living, lobby, kitchen, utility, closet, mtoilet, master, ctoilet, kids, corridor, niche, gtoilet, guest, gaming, balcony`.
These are the same ids the web walkthrough (`web/plan.js`) uses.

### Folders

```
dimensions.toml                    every measurement (repo root)
docs/assumed_dimensions.md         generated list of every # ASSUMED number
blender/build.py                   shell from dimensions.toml
blender/rooms/<room>.py            furniture for one room
blender/views.toml                 saved views (camera per reference image)
blender/lib/                       dims.py, common.py, materials.py, camera.py, shell.py
blender/tools/                     pairs.py, list_assumed.py, check_numbers.py, drawings.py, …
assets/                            CC0 textures/models + LICENSES.md (binaries git-ignored, fetch script tracked)
data/interactions.json             doors, drawers, seats: hinge, axis, travel (for the game)
out/blend/house.blend              the built model (git-ignored)
out/renders/<room>/<ref>.png       Cycles renders
out/pairs/<room>/<ref>.png         reference | render side by side
out/drawings/                      drawings PDF
out/checks/                        numbers check report
out/film/                          film frames, draft, contact sheet, MP4
out/export/                        glb, light maps, manifest
web2/                              Phase 4 browser app source → site-realistic/ (own link) + out/share/house.html (one file)
```

## Decisions to confirm before executing (defaults in bold)

Confirmed by the owner on 6 Dec 2026, at the start of Phase 1: decisions 1, 2 and 7 as their defaults (approved kitchen layout, `dining.png` rendered now and again in Phase 2, CC0 assets). Decisions 3–6 are confirmed when their phase starts.

1. **Kitchen layout vs the references.** All kitchen images show an L-kitchen with an island and bar stools.
   The approved layout is the **straight counter as drawn + a 6-seat table, with no island**.
   Default: **keep the approved layout** and copy finishes, lights and mood from the images. The side-by-sides will differ where the island is.
2. **`dining.png`** is shot from the living room. Default: **render it in Phase 1 with the living room empty, then re-render it in Phase 2**.
3. **Phase 2 gates.** Default: **wait for approval after every room**, as in Phase 1.
4. **Film, "in through the arch".** Default: **from the living room through the 9'-8" elliptical arch into the kitchen and dining**.
5. **Film engine.** Default: **Cycles, if the draft shows the full film fits in about 12 hours of rendering. Otherwise ask** (EEVEE takes about 2–3 hours).
6. **Quest.** Default: **also add a basic WebXR "Enter VR" mode** (teleport by pointing at the floor) to the Phase 4 page.
7. **Textures and decor.** Default: **CC0 textures and small props from Poly Haven / ambientCG**, recorded in `assets/LICENSES.md`.
   Furniture is modelled from parameters, so it stays light enough for the browser.
8. **Old and new web walkthroughs.** Confirmed by the owner on 6 Dec 2026: **two separate links**.
   The old walkthrough (`web/` → `site/`) stays live and unchanged at https://4bhk-3d-walkthrough.kraditya9241.workers.dev.
   The Phase 4 walkthrough gets its own Worker (`4bhk-realistic`, from `wrangler.realistic.jsonc`). See Phase 4, section 4.
