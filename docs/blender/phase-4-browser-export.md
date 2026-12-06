# Phase 4: export for the browser walk (Level 2)

> **Owner's request (verbatim):**
> Export the house for the browser walk:
> 1. One compressed .glb, plus the materials, rooms, standing spots, seats, lamps, a walking grid (where a person can stand) and the finish options.
> 2. Bake the light with Cycles into light maps per room, lamps and daylight separately, so lamps can switch off and the sun can dim. Denoise them.
> 3. Rebuild the walkthrough on it: everything from Level 1, plus click-the-floor walking round the furniture, doors that open as I reach them, finish swaps (cabinets, counter, floor, walls, doors, handles), a 2D plan drawn from the model, and the real sky outside the windows.
> 4. Make ONE file that opens with a double-click, and a small local https server so a phone and a Meta Quest on the same Wi-Fi can open it.
> 5. Test it yourself in Chrome by script: every room reachable on foot, every door opens, no errors, phone layout. Then tell me.

**Prerequisite:** Phases 1–2 are done (Phase 3 is not needed). **Level 1** = today's `site/index.html` (source in `web/`). Follow `docs/blender/README.md`.

**Tools to install at the start of this phase:**

- `@gltf-transform/cli` (npm), for meshopt compression and KTX2 textures
- `ktx-software` (brew, provides `toktx`), for KTX2/Basis textures
- `mkcert` (brew). Running `mkcert -install` asks the owner for the Mac password once.
- `playwright` with Chromium (npm), for the scripted test

---

## Enhanced prompt

### 1. Export: one `.glb` and one manifest

`blender/tools/export_web.py` writes **`out/export/house.glb`** and **`out/export/house.json`**.

**Geometry**

- Apply all modifiers, then join static meshes **per room per material** to keep draw calls low (target: under 300 draw calls for the whole flat).
- Moving parts stay as separate nodes, named as in `interactions.json`, with their origin on the pivot.
- Mesh budget: about 400k triangles in total.
  Decimate furniture details that cannot be seen at walking distance, and keep silhouettes sharp.
  Small decor gets a low-poly version.

**Each mesh has two UV maps**

- `UV0` is the material UV.
- `UV1` is the **light-map UV**, unwrapped per room with no overlaps, 4 px padding, and an even texel density of **about 2.5 cm per texel**.

**Materials**

- glTF PBR (metal/rough).
- Textures are converted to **KTX2** (UASTC for normal maps, ETC1S for colour) with gltf-transform, at 1K by default (2K for hero surfaces).
- Mesh compression: **meshopt** (`EXT_meshopt_compression`), plus quantization.
- Budget: **`house.glb` ≤ 25 MB**, excluding light maps.

**`house.json` (manifest)**

| Section | Contents |
|---|---|
| `materials` | id, glTF material name, room(s) |
| `rooms` | id, name, size in ft-in, floor polygon, ceiling height, light-map file ids |
| `standing_spots` | every saved view from `views.toml` (position, yaw, lens), plus one entry point per room |
| `seats` | from `interactions.json`: sit point, facing, eye height |
| `interactives` | doors, drawers, sliders and shutters, with hinge, axis and travel (copied from `data/interactions.json`) |
| `lamps` | id, room, type (cove, downlight, pendant, chandelier, LED), position, colour temperature, lumens, light-map channel |
| `walk_grid` | an occupancy grid of **10 cm cells**: origin, width, height, and a bitmask (base64 PNG) of where a person (radius 25 cm) can stand. Also the door cells, marked separately, so they are walkable when open. |
| `finishes` | categories (`cabinets`, `counter`, `floor`, `walls`, `doors`, `handles`). Each has 3–5 options (id, name, swatch colour, texture ids, PBR values) and lists the material names it replaces. |
| `sun` | lat/lon, timezone, north = +X, and the bake time of day |

**How the walking grid is made:** in Blender, cast rays down at every cell from 1.8 m, keeping cells that hit a floor.
Remove cells within 25 cm of any wall or furniture between 5 cm and 1.8 m high (BVH overlap test).
Stair treads count as walkable, with their heights stored.

### 2. Baked light: separate daylight and lamps

`blender/tools/bake_lightmaps.py` (Cycles, Metal GPU, one room at a time, resumable: existing bakes are skipped):

- **Bake type:** Diffuse, **direct + indirect, no colour**: lighting only, in linear HDR, into UV1.
- **Separate layers per room:**
  - `daylight`: the sky and sun at the manifest's bake time (about 3:30 PM), with all lamps off
  - `lamps`: all lamps on, with the sky black
  - optional `evening`: the sky at dusk, with no sun

  In the browser: `final = albedo × (daylight × sun_strength + lamps × lamp_on)`.
  Lamps can switch off and the sun can dim. **Limitation (state it to the owner):** the baked shadows stay at the bake time.
  The live sun only adds a soft directional term and does not move the baked shadows.
- Bake at 2× size, **denoise with OpenImageDenoise** (compositor Denoise node, with albedo and normal guides from extra bakes), then downsample.
- Store each layer as **RGBM-encoded PNG → KTX2** (or half-float KTX2 if the size allows), per room and layer:
  `out/export/lightmaps/<room>_<layer>.ktx2`. Budget: about 1K × 1K per room per layer, and **≤ 20 MB for all light maps**.
- Check the seams: render the bake on its own in Blender and look for dark seams or leaks at wall–floor joins.
  Fix them by padding or by moving UV islands.

### 3. The new walkthrough (Level 2): `web2/` → `site/house.html`

Build on three.js (same version as `web/`), reusing Level 1's modules where possible.

**Everything from Level 1:**

- start screen with the contact card (Aditya, 92415 51201)
- guided tour, Walk freely, and Dollhouse
- minimap with teleport, and Jump to room
- the Patna time-of-day slider and date picker
- the lamps button (Auto / On / Off)
- clickable doors, drawers, wardrobes and shutters
- phone controls (hold to walk, drag to look) and mouse-look
- Hide UI, help, adaptive resolution
- `WT.selfTest()`

**New in Level 2:**

- **Click (or tap) the floor to walk:** A* pathfinding on `walk_grid`, smoothed (string-pulling). The person walks round the furniture at a natural speed, with a target marker.
  Unreachable points snap to the nearest reachable cell.
- **Doors open as you reach them:** when the path or the player comes within 1.2 m of a closed door facing it, the door swings open along its hinge, axis and travel. It closes again after you pass, unless you opened it by hand.
- **Finish swaps:** a panel with categories for cabinets, counter, floor, walls, doors and handles. Swaps happen live, keep the light maps, and are saved in `localStorage`. Add a "copy my selection" summary for the owner.
- **2D plan drawn from the model:** an SVG generated at load time from the glTF: the floor polygons and a wall slice at 4'-0".
  It shows room names and sizes and the door swing arcs from `interactives`, with your position and heading live. Click it to walk there.
  This replaces the hand-made minimap.
- **Real sky:** a physical sky shader (three.js `Sky`, Preetham) driven by the Patna sun position for the chosen date and time, seen through every window.
  It also drives the light-map blend: `sun_strength` comes from the sun elevation, and the lamps turn on at dusk in Auto.
- **Quest (README decision 6):** an "Enter VR" button (WebXR `immersive-vr`), shown only when supported. You teleport by pointing a controller at the walk grid, with snap-turn, and your seated or standing height comes from the device.

### 4. One file plus a local https server

- `web2/build.mjs` inlines **everything** into `site/house.html`: JS, the glb (base64), the KTX2 transcoder WASM, the meshopt decoder and the light maps.
  - It opens with a **double-click** from Finder (`file://`, no fetch calls: everything is decoded from inline data).
  - **Budget: ≤ 60 MB.** If it is larger, report it and offer a "lite" version with 512 px light maps.
  - Keep `site/index.html` (Level 1) as it is until the owner says to switch the live site.
- `tools/serve_https.mjs` (Node, no extra deps beyond mkcert's certificate):
  - serves `site/` on `https://<mac-LAN-IP>:8443`
  - prints the URL and a **QR code** in the terminal
  - makes the certificate with mkcert for the LAN IP and `<hostname>.local`
- Write `docs/phone-and-quest.md`. On a phone the certificate warning can be accepted, or the mkcert root CA installed.
  On Quest, open the URL in the Meta Quest Browser and accept the warning once. WebXR needs https, which this server provides.

### 5. Scripted test in Chrome: `web2/test/e2e.spec.mjs` (Playwright)

Run headed Chrome (GPU) and also headless, against both `file://site/house.html` and `https://localhost:8443/house.html`.

1. **No errors:** collect console errors, page errors and failed requests. **Zero allowed.**
2. **Every room reachable on foot:** from the entry, **click the floor** to walk to each of the 16 rooms' standing spots in turn.
   Pass means the player's position reaches the target within 30 cm, inside the room's polygon. Doors must open automatically on the way.
3. **Every door opens:** each door, slider and shutter opens to its full travel by click, and by approach. Check that the leaf's rotation or offset matches `interactions.json`.
   Each drawer and wardrobe door opens by click.
4. **Finish swaps:** every option of every category applies without errors, and a pixel diff shows the screen changed.
5. **Sky and light:** at 10:30, 16:30 and 19:30, screenshot the living room. Brightness must fall as time moves, and lamps must turn on in Auto.
6. **Phone layout:**
   - iPhone 14 (390×844) and Pixel 7 emulation with touch, in portrait and landscape
   - no overlapping UI elements, every button ≥ 44 px
   - tap to walk works, and tapping a door opens it
7. Run `WT.selfTest()` inside the page and require it to pass.
8. **Speed:** the median FPS on the M4 over the tour, and load time to first frame for the file and the server. Report both.

Save screenshots to `out/test/`, plus `out/test/report.md`: pass/fail per check, with numbers.
Fix every failure and re-run until all pass. **Then tell the owner:** what passed, what was fixed, the file sizes, the FPS, and how to open it on a phone and a Quest.

### Done when

- [ ] `out/export/house.glb` (≤ 25 MB) and `house.json`, with every section filled.
- [ ] Light maps are baked, denoised and seam-checked, with daylight and lamps separate.
- [ ] `site/house.html` opens with a double-click and has every Level 1 feature plus every new one.
- [ ] The https server works from a phone on the Wi-Fi. The Quest is tested by the owner, with a checklist provided.
- [ ] The Playwright report is all green and shown. Commit (no Claude co-author). Ask before deploying `house.html` live.

### Time estimate

Export and manifest take about 3–4 hours. Bakes take about 2–5 hours (16 rooms × 2–3 layers). The app takes about 6–10 hours, and testing and fixing about 2–4 hours.
