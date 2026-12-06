# Phase 2 progress

Updated as work goes. If the session stops, this file is the summary.

**Resumed 6 Dec 2026 (evening): "continue and complete the phase 2".** Running now:
- `us-east-2` c7a.4xlarge (16 vCPU, $0.82/h): framing test renders. Powers off by itself after 4 h.
- `us-east-1` c7a.48xlarge (192 vCPU, ~$9.85/h): final renders, top views, elevation line renders. Powers off after 4 h.
  The 192-vCPU CPU quota in us-east-1 was approved; GPU quota requests are still in review.
If the session stops, terminate both: `blender/tools/cloud.py terminate --region us-east-2` and `--region us-east-1`.

Done since the pause:
- Test renders reviewed for every room. Fixed: kids' cloud ceiling holes (corner geometry), closet walnut (new
  `walnut_dark`), the closet wardrobes' solid interior block (clothes, rods and drawers were buried in it), end-unit
  drawers overlapping the end panels, wardrobe door pivots (front face), the last D12 shutter sliding into the wall,
  the kids' back-track slider pull, the balcony "shrub" (a 4.4 m hedge asset: now a fern), cameras inside the
  utility store and a closet door leaf, per-room exposure (measured against the references), daylight white balance
  on the balcony and utility.
- Part D `blender/tools/check_numbers.py`: 514 checks, 0 unexplained differences (entry ceiling explained: stair hall).
- Part E `blender/tools/export_interactions.py` + `validate_interactions.py` + `data/interactions.schema.json`:
  154 items, schema-valid; items that cannot open fully are listed with what stops them.
- Part B `blender/tools/topview.py` + `topview_labels.py`; Part C `blender/tools/drawings_extract.py` + `drawings.py`
  (96 A3 sheets): written and checked on the model; the renders run on the big box.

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

| # | Room | State |
|---|---|---|
| 1 | living | done: 4 full renders + pairs; `dining.png` re-render still to do (stopped when rendering moved to EC2) |
| 2 | master | built, first test pairs reviewed, framing fixed |
| 3 | closet | built, testing on EC2 |
| 4 | mtoilet | built, testing on EC2 |
| 5 | kids | built, testing on EC2 |
| 6 | ctoilet | built, testing on EC2 |
| 7 | guest | built, testing on EC2 |
| 8 | gtoilet | built, testing on EC2 |
| 9 | gaming | built (build-checked) |
| 10 | balcony | built (build-checked) |
| 11 | corridor, niche, lobby, utility, entry | built (build-checked); the entry has the dog-leg stair and an opened stairwell to a closed door above D7 |

`docs/assumed_dimensions.md`: 608 assumed numbers (210 after Phase 1). `check_dims.py` and `test_no_literals.py` pass.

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
