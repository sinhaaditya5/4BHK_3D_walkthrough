# Phase 2 progress

Updated as work goes. If the session stops, this file is the summary.

**Phase 2 complete, 6 Dec 2026 (~22:40 IST). All EC2 instances are terminated (0 in us-east-1, us-east-2,
us-west-2, ap-south-1).** Waiting for the owner's review before Phase 3.

Delivered:
- 16 spaces built; final renders for every view, pairs with captions in `out/pairs/<room>/` (+ `_sheet.png`);
  `kitchen/dining` re-rendered with the living room furnished.
- Part B: `out/topview_ortho.png`, `out/topview_persp.png`.
- Part C: `out/drawings/house_drawings.pdf` (96 A3 sheets) + `out/drawings/<room>.pdf` + 3 sample pages.
- Part D: `out/checks/numbers_check.md` / `.csv`: 514 checks, 0 unexplained differences.
- Part E: `data/interactions.json` (154 items, schema-valid; 36 stop short and say what stops them).

EC2 used this session (on-demand, approximate):
- c7a.48xlarge (192 vCPU) in us-east-1, 14:11-16:57 UTC, about 2.8 h x $9.85/h = about $27.
- c7a.4xlarge (16 vCPU) in us-east-2 for framing tests, about 1.4 h x $0.82/h = about $1.2,
  plus about 15 min for the last elevation re-run.
- Total about $29, plus small EBS and transfer charges.

Fixed during the review of the renders (all in git history): kids' cloud-ceiling holes; closet walnut, the
wardrobes' solid interior block, end-unit drawers, door pivots; guest and kids wardrobe ends rendering black;
the entry stair divider rendering black; the D12 last shutter; the kids' slider pull; the balcony hedge asset;
plant fronds reaching through walls (closet fern on the utility wall, master-toilet fern into the master, gaming
pachira into the guest room); cameras inside a cabinet and a door leaf; per-room exposure and white balance.

## Decisions (6 Dec 2026)

- **Gates (README decision 3):** "Run the rooms, then stop". All 11 rooms are built straight through, one at a time, with a commit after each.
  The work stops before Parts B–E (top view, drawings PDF, numbers check, interactions.json) for the owner's review.
- **Rendering:** final renders on an AWS **g6e.12xlarge** (4× NVIDIA L40S), batched in one session, then the box is terminated.
  Rooms are built and framed here with half-size test renders.
  - Estimated cost: about $8–10 for all Phase 2 renders.
  - Price: $10.49/h in us-east-1, $12.60/h in Mumbai.
- **Cost guards:**
  - Every launch powers itself off after 4 h.
  - The box is terminated before any stop.
  - The AWS key file is git-ignored and never printed.

## Rendering on AWS

The owner asked for EC2, not the laptop GPU (6 Dec 2026).

- **GPU quota:** 0 vCPUs in every region. Requests for 8 vCPUs (us-east-1, ap-south-1) and 48 vCPUs (us-east-2, us-west-2) are all in manual AWS review.
  A request on 3 Nov in Mumbai was closed without an increase.
- **CPU quota:** a request for 192 standard vCPUs in us-east-1 is pending, for a c7a.48xlarge.
- **Running now:** a c7a.4xlarge (16 vCPUs, $0.82/h) in us-east-1, tagged `4bhk-render`. It powers itself off after 6 h.
  - Blender 5.3.0 comes from the Berkeley mirror, because download.blender.org refuses cloud IPs. The archive is checked against blender.org's SHA-256.
  - Half-size test renders take about 31 s each.
- **Laptop:** the four living renders were done on the laptop before the owner's request. Since then it only builds the model and shows the viewer (`out/blend/house_view.blend`, Material Preview).

## Rooms

All finals on the EC2 c7a.48xlarge (Cycles on 192 CPU threads, about 2.5 min per 1672x941 view).

| # | Room | State |
|---|---|---|
| 1 | living | done: 4 renders + pairs; `kitchen/dining` re-rendered with the living room furnished |
| 2 | master | done: 4 renders + pairs |
| 3 | closet | done: 4 renders + pairs |
| 4 | mtoilet | done: 4 renders + pairs |
| 5 | kids | done: 4 renders + pairs |
| 6 | ctoilet | done: 4 renders + pairs (re-rendered looking lower, to show the WC) |
| 7 | guest | done: 4 renders + pairs |
| 8 | gtoilet | done: 4 renders + pairs (re-rendered looking lower) |
| 9 | gaming | done: 3 renders + pairs |
| 10 | balcony | done: 2 captioned renders (no reference) |
| 11 | corridor, niche, lobby, utility, entry | done: 2 captioned renders each (no reference) |

`docs/assumed_dimensions.md`: regenerated. `check_dims.py` and `test_no_literals.py` pass.

## Parts B-E

- **B, top views:** `blender/tools/topview.py` (cut at 7'-6", dark caps, everything above hidden) and
  `topview_labels.py` (room names and clear sizes, north arrow, scale bar) -> `out/topview_ortho.png`,
  `out/topview_persp.png`.
- **C, drawings:** `blender/tools/drawings_extract.py` measures the built model (bisect at 4'-0", outlines,
  ray-cast sizes, ceiling items, Cycles + Freestyle elevation line renders) and `drawings.py` draws
  `out/drawings/house_drawings.pdf`: 16 rooms x 6 sheets (plan 1:50, reflected ceiling plan 1:50,
  N/E/S/W elevations 1:25), bookmarked, plus `out/drawings/<room>.pdf`.
- **D, numbers check:** `blender/tools/check_numbers.py` -> `out/checks/numbers_check.md` / `.csv`:
  514 checks, 0 unexplained differences (the entry ceiling is the open stair hall, explained).
- **E, interactions:** `blender/tools/export_interactions.py` -> `data/interactions.json` (154 items, valid
  against `data/interactions.schema.json`); 36 items stop short of full travel and say what stops them.

## For the owner to decide

- Closet: the back-wall shelves stand flush against the end wardrobe units, whose door cannot swing and whose
  drawers come out only 1¾". Option: stop the wardrobes 1'-0" short of the back wall (a filler), or narrower shelves.
- Closet: beam B1 (7'-11" underside) stands in front of the last south wardrobe unit; its 8'-0" glass door
  and loft door open only 7 degrees. Option: lower that door to 7'-10", make it sliding, or drop that unit.
- Master: armchair 2 stands in front of the dresser; its drawers open 1-4". Option: move the armchair.
- Kids: the bottom wardrobe drawer hits nightstand 2. Option: a narrower nightstand or a slider-only bottom.
- The exterior beyond the balcony and windows is Phase 1's simple low-poly one: improve with the film (Phase 3).

## New code this phase

- `blender/lib/pieces.py`: shared builders.
  - A local frame: a piece stands on any wall.
  - Sofas, pillows, throws, round tables, rugs.
  - Fans, ring chandeliers, TVs, framed art, curtains.
  - Drawers, hinged and sliding leaves, seat markers.
  - CC0 props, with only one variant kept and re-centred.
- `blender/lib/art.py`: procedural pictures (mountain at dusk, misty hills, warm abstract), packed into the .blend.
  TV screens are pre-warmed to the views' white balance.
- `blender/rooms/living.py`: room 1.
- `blender/tools/cloud.py`: EC2 launch, setup, push, run, pull, terminate, status and extend (resets the power-off guard).
  - Credentials come only from the environment.
  - CPU boxes use plain Ubuntu; GPU boxes use the NVIDIA image.
- `blender/lib/bath.py`: one shared layout for the three toilets, with fixtures, a lit niche, a backlit mirror and a leaf feature tile.
- `blender/rooms/*.py`: all 16 spaces.
- `blender/tools/make_view.py` + `view_ui.py`: the owner's viewer (every camera, Material Preview).
- `blender/lib/common.py`: Cycles now picks Metal, OptiX, CUDA or HIP, so the same scripts run on the Mac and on the cloud box.
- `assets/fetch.py`: new CC0 textures (black, rust, warm and floral marble; boucle, teddy, jute, velvet, linen, walnut) and props.
