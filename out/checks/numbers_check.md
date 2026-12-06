# Numbers check: model vs dimensions.toml

Measured from `out/blend/house.blend` (git 87c1db4) by `blender/tools/check_numbers.py`. Tolerance ±1/8" (3 mm).

**514 checks: 373 pass, 0 fail, 1 explained, 140 skipped** (a ray that leaves the room through a door, arch or open edge measures nothing).

## Differences

- **EXPLAINED** ceiling height `entry`: floor to ceiling at (47'-7¼", 24'-0¼"): expected 10'-0", measured 0" (-3048.0 mm). on purpose: the entry is the stair hall, open up the flight to the closed door above D7 (docs/ASSUMPTIONS.md: the stair ends at a closed door), so it has no flat ceiling to measure.

## Plan labels that differ from the built size on purpose

These are approved readings of the drawing (docs/ASSUMPTIONS.md); the model follows the approval, not the label.

- `8'5"` (guest toilet width): overridden: built 9'-7" (approved)
- `4'-3"` (storage niche depth): built 4'-3½" (½" closes 26'-5")
- `4'-5"` (corridor width): overridden: built 4'-9" (follows the labelled rooms)
- `14'-11"` (corridor length): overridden: built 15'-1" (follows the labelled rooms)
- `13'` (balcony depth): overridden: built 10'-7" (approved)
- `15'3"` (gaming room width): overridden: built 19'-1" (approved typo)
- `16'2"` (living depth): overridden: built 15'-11" (labels disagree by 3")

## Every check

| section | item | check | expected | measured | diff | status | note |
|---|---|---|---|---|---|---|---|
| room size | entry | clear N-S (x) at y = 20'-9⅝", z = 1'-0" | 8'-1½" | 8'-1½" | +0.0 mm | PASS |  |
| room size | entry | clear N-S (x) at y = 20'-9⅝", z = 3'-0" | 8'-1½" | 8'-1½" | +0.0 mm | PASS |  |
| room size | entry | clear N-S (x) at y = 20'-9⅝", z = 6'-0" | 8'-1½" | 8'-1½" | +0.0 mm | PASS |  |
| room size | entry | clear N-S (x) at y = 24'-0¼", z = 1'-0" | 8'-1½" | 8'-1½" | +0.0 mm | PASS |  |
| room size | entry | clear N-S (x) at y = 24'-0¼", z = 3'-0" | 8'-1½" | 8'-1½" | +0.0 mm | PASS |  |
| room size | entry | clear N-S (x) at y = 24'-0¼", z = 6'-0" | 8'-1½" | 8'-1½" | +0.0 mm | PASS |  |
| room size | entry | clear N-S (x) at y = 27'-2⅞", z = 1'-0" | 8'-1½" | 8'-1½" | +0.0 mm | PASS |  |
| room size | entry | clear N-S (x) at y = 27'-2⅞", z = 3'-0" | 8'-1½" | 8'-1½" | +0.0 mm | PASS |  |
| room size | entry | clear N-S (x) at y = 27'-2⅞", z = 6'-0" | 8'-1½" | 8'-1½" | +0.0 mm | PASS |  |
| room size | entry | clear E-W (y) at x = 45'-6⅞", z = 1'-0" | 12'-10½" | 29'-8½" | +5130.8 mm | SKIP | ray leaves the room through opening D7 |
| room size | entry | clear E-W (y) at x = 45'-6⅞", z = 3'-0" | 12'-10½" | 29'-8½" | +5130.8 mm | SKIP | ray leaves the room through opening D7 |
| room size | entry | clear E-W (y) at x = 45'-6⅞", z = 6'-0" | 12'-10½" | 29'-8½" | +5130.8 mm | SKIP | ray leaves the room through opening D7 |
| room size | entry | clear E-W (y) at x = 47'-7¼", z = 1'-0" | 12'-10½" | 12'-10½" | +0.0 mm | PASS |  |
| room size | entry | clear E-W (y) at x = 47'-7¼", z = 3'-0" | 12'-10½" | 12'-10½" | -0.0 mm | PASS |  |
| room size | entry | clear E-W (y) at x = 47'-7¼", z = 6'-0" | 12'-10½" | 12'-10½" | +0.0 mm | PASS |  |
| room size | entry | clear E-W (y) at x = 49'-7⅝", z = 1'-0" | 12'-10½" | 12'-10½" | +0.0 mm | PASS |  |
| room size | entry | clear E-W (y) at x = 49'-7⅝", z = 3'-0" | 12'-10½" | 12'-10½" | +0.0 mm | PASS |  |
| room size | entry | clear E-W (y) at x = 49'-7⅝", z = 6'-0" | 12'-10½" | 12'-10½" | +0.0 mm | PASS |  |
| room area | entry | floor area (sq ft) | 104.61 sq ft | 104.61 sq ft | +0.000 | PASS |  |
| ceiling height | entry | floor to ceiling at (47'-7¼", 24'-0¼") | 10'-0" | 0" | -3048.0 mm | EXPLAINED | on purpose: the entry is the stair hall, open up the flight to the closed door above D7 (docs/ASSUMPTIONS.md: the stair ends at a closed door), so it has no flat ceiling to measure. |
| room size | living | clear N-S (x) at y = 5'-0¼", z = 1'-0" | 20'-4" | 20'-4" | -0.0 mm | PASS |  |
| room size | living | clear N-S (x) at y = 5'-0¼", z = 3'-0" | 20'-4" | 20'-4" | +0.0 mm | PASS |  |
| room size | living | clear N-S (x) at y = 5'-0¼", z = 6'-0" | 20'-4" | 20'-4" | +0.0 mm | PASS |  |
| room size | living | clear N-S (x) at y = 9'-3½", z = 1'-0" | 20'-4" | 33'-7½" | +4051.3 mm | SKIP | ray leaves the room through opening A1 |
| room size | living | clear N-S (x) at y = 9'-3½", z = 3'-0" | 20'-4" | 33'-7½" | +4051.3 mm | SKIP | ray leaves the room through opening A1 |
| room size | living | clear N-S (x) at y = 9'-3½", z = 6'-0" | 20'-4" | 33'-7½" | +4051.3 mm | SKIP | ray leaves the room through opening A1 |
| room size | living | clear N-S (x) at y = 13'-6¾", z = 1'-0" | 20'-4" | 62'-10½" | +12966.7 mm | SKIP | ray leaves the room through opening A2 and opening A1 |
| room size | living | clear N-S (x) at y = 13'-6¾", z = 3'-0" | 20'-4" | 62'-10½" | +12966.7 mm | SKIP | ray leaves the room through opening A2 and opening A1 |
| room size | living | clear N-S (x) at y = 13'-6¾", z = 6'-0" | 20'-4" | 62'-10½" | +12966.7 mm | SKIP | ray leaves the room through opening A2 and opening A1 |
| room size | living | clear E-W (y) at x = 30'-11", z = 1'-0" | 17'-1" | 22'-2½" | +1562.1 mm | SKIP | ray leaves the room through open edge (no wall on the plan here) |
| room size | living | clear E-W (y) at x = 30'-11", z = 3'-0" | 17'-1" | 22'-2½" | +1562.1 mm | SKIP | ray leaves the room through open edge (no wall on the plan here) |
| room size | living | clear E-W (y) at x = 30'-11", z = 6'-0" | 17'-1" | 22'-2½" | +1562.1 mm | SKIP | ray leaves the room through open edge (no wall on the plan here) |
| room size | living | clear E-W (y) at x = 36'-0", z = 1'-0" | 15'-11" | 15'-11" | +0.0 mm | PASS |  |
| room size | living | clear E-W (y) at x = 36'-0", z = 3'-0" | 15'-11" | 15'-11" | +0.0 mm | PASS |  |
| room size | living | clear E-W (y) at x = 36'-0", z = 6'-0" | 15'-11" | 0" | -4851.4 mm | SKIP | ray leaves the room through opening W6 |
| room size | living | clear E-W (y) at x = 41'-1", z = 1'-0" | 15'-11" | 15'-11" | +0.0 mm | PASS |  |
| room size | living | clear E-W (y) at x = 41'-1", z = 3'-0" | 15'-11" | 15'-11" | +0.0 mm | PASS |  |
| room size | living | clear E-W (y) at x = 41'-1", z = 6'-0" | 15'-11" | 15'-11" | +0.0 mm | PASS |  |
| room area | living | floor area (sq ft) | 330.35 sq ft | 330.35 sq ft | -0.000 | PASS |  |
| ceiling height | living | floor to ceiling at (36'-0", 9'-3½") | 10'-0" | 10'-0" | -0.0 mm | PASS |  |
| room size | lobby | clear N-S (x) at y = 19'-1⅜", z = 1'-0" | 4'-0" | 35'-0" | +9448.8 mm | SKIP | ray leaves the room through opening D4 and opening D1 |
| room size | lobby | clear N-S (x) at y = 19'-1⅜", z = 3'-0" | 4'-0" | 35'-0" | +9448.8 mm | SKIP | ray leaves the room through opening D4 and opening D1 |
| room size | lobby | clear N-S (x) at y = 19'-1⅜", z = 6'-0" | 4'-0" | 35'-0" | +9448.8 mm | SKIP | ray leaves the room through opening D4 and opening D1 |
| room size | lobby | clear N-S (x) at y = 20'-4¾", z = 1'-0" | 4'-0" | 35'-0" | +9448.8 mm | SKIP | ray leaves the room through opening D4 and opening D1 |
| room size | lobby | clear N-S (x) at y = 20'-4¾", z = 3'-0" | 4'-0" | 35'-0" | +9448.8 mm | SKIP | ray leaves the room through opening D4 and opening D1 |
| room size | lobby | clear N-S (x) at y = 20'-4¾", z = 6'-0" | 4'-0" | 35'-0" | +9448.8 mm | SKIP | ray leaves the room through opening D4 and opening D1 |
| room size | lobby | clear N-S (x) at y = 21'-8⅛", z = 1'-0" | 4'-0" | 23'-5" | +5918.2 mm | SKIP | ray leaves the room through opening D1 |
| room size | lobby | clear N-S (x) at y = 21'-8⅛", z = 3'-0" | 4'-0" | 23'-5" | +5918.2 mm | SKIP | ray leaves the room through opening D1 |
| room size | lobby | clear N-S (x) at y = 21'-8⅛", z = 6'-0" | 4'-0" | 23'-5" | +5918.2 mm | SKIP | ray leaves the room through opening D1 |
| room size | lobby | clear E-W (y) at x = 28'-2½", z = 1'-0" | 5'-1½" | 31'-0" | +7886.7 mm | SKIP | ray leaves the room through opening D5 and open edge (no wall on the plan here) |
| room size | lobby | clear E-W (y) at x = 28'-2½", z = 3'-0" | 5'-1½" | 31'-0" | +7886.7 mm | SKIP | ray leaves the room through opening D5 and open edge (no wall on the plan here) |
| room size | lobby | clear E-W (y) at x = 28'-2½", z = 6'-0" | 5'-1½" | 31'-0" | +7886.7 mm | SKIP | ray leaves the room through opening D5 and open edge (no wall on the plan here) |
| room size | lobby | clear E-W (y) at x = 29'-2½", z = 1'-0" | 5'-1½" | 31'-0" | +7886.7 mm | SKIP | ray leaves the room through opening D5 and open edge (no wall on the plan here) |
| room size | lobby | clear E-W (y) at x = 29'-2½", z = 3'-0" | 5'-1½" | 31'-0" | +7886.7 mm | SKIP | ray leaves the room through opening D5 and open edge (no wall on the plan here) |
| room size | lobby | clear E-W (y) at x = 29'-2½", z = 6'-0" | 5'-1½" | 31'-0" | +7886.7 mm | SKIP | ray leaves the room through opening D5 and open edge (no wall on the plan here) |
| room size | lobby | clear E-W (y) at x = 30'-2½", z = 1'-0" | 5'-1½" | 31'-0" | +7886.7 mm | SKIP | ray leaves the room through opening D5 and open edge (no wall on the plan here) |
| room size | lobby | clear E-W (y) at x = 30'-2½", z = 3'-0" | 5'-1½" | 31'-0" | +7886.7 mm | SKIP | ray leaves the room through opening D5 and open edge (no wall on the plan here) |
| room size | lobby | clear E-W (y) at x = 30'-2½", z = 6'-0" | 5'-1½" | 31'-0" | +7886.7 mm | SKIP | ray leaves the room through opening D5 and open edge (no wall on the plan here) |
| room area | lobby | floor area (sq ft) | 20.50 sq ft | 20.50 sq ft | -0.000 | PASS |  |
| ceiling height | lobby | floor to ceiling at (29'-2½", 20'-4¾") | 10'-0" | 10'-0" | +0.0 mm | PASS |  |
| room size | kitchen | clear N-S (x) at y = 5'-0¼", z = 1'-0" | 12'-2" | 24'-4" | +3708.4 mm | SKIP | ray leaves the room through opening O2 |
| room size | kitchen | clear N-S (x) at y = 5'-0¼", z = 3'-0" | 12'-2" | 24'-4" | +3708.4 mm | SKIP | ray leaves the room through opening O2 |
| room size | kitchen | clear N-S (x) at y = 5'-0¼", z = 6'-0" | 12'-2" | 24'-4" | +3708.4 mm | SKIP | ray leaves the room through opening O2 |
| room size | kitchen | clear N-S (x) at y = 9'-3½", z = 1'-0" | 12'-6½" | 33'-7½" | +6426.2 mm | SKIP | ray leaves the room through opening A1 |
| room size | kitchen | clear N-S (x) at y = 9'-3½", z = 3'-0" | 12'-6½" | 33'-7½" | +6426.2 mm | SKIP | ray leaves the room through opening A1 |
| room size | kitchen | clear N-S (x) at y = 9'-3½", z = 6'-0" | 12'-6½" | 33'-7½" | +6426.2 mm | SKIP | ray leaves the room through opening A1 |
| room size | kitchen | clear N-S (x) at y = 13'-6¾", z = 1'-0" | 12'-6½" | 62'-10½" | +15341.6 mm | SKIP | ray leaves the room through opening A1 |
| room size | kitchen | clear N-S (x) at y = 13'-6¾", z = 3'-0" | 12'-6½" | 62'-10½" | +15341.6 mm | SKIP | ray leaves the room through opening A1 |
| room size | kitchen | clear N-S (x) at y = 13'-6¾", z = 6'-0" | 12'-6½" | 62'-10½" | +15341.6 mm | SKIP | ray leaves the room through opening A1 |
| room size | kitchen | clear E-W (y) at x = 15'-8⅛", z = 1'-0" | 17'-1" | 17'-1" | +0.0 mm | PASS |  |
| room size | kitchen | clear E-W (y) at x = 15'-8⅛", z = 3'-0" | 17'-1" | 17'-1" | -0.0 mm | PASS |  |
| room size | kitchen | clear E-W (y) at x = 15'-8⅛", z = 6'-0" | 17'-1" | 17'-1" | -0.0 mm | PASS |  |
| room size | kitchen | clear E-W (y) at x = 18'-9¾", z = 1'-0" | 17'-1" | 17'-1" | +0.0 mm | PASS |  |
| room size | kitchen | clear E-W (y) at x = 18'-9¾", z = 3'-0" | 17'-1" | 17'-1" | -0.0 mm | PASS |  |
| room size | kitchen | clear E-W (y) at x = 18'-9¾", z = 6'-0" | 17'-1" | 0" | -5207.0 mm | SKIP | ray leaves the room through opening W5 |
| room size | kitchen | clear E-W (y) at x = 21'-11⅜", z = 1'-0" | 17'-1" | 17'-1" | +0.0 mm | PASS |  |
| room size | kitchen | clear E-W (y) at x = 21'-11⅜", z = 3'-0" | 17'-1" | 17'-1" | -0.0 mm | PASS |  |
| room size | kitchen | clear E-W (y) at x = 21'-11⅜", z = 6'-0" | 17'-1" | 0" | -5207.0 mm | SKIP | ray leaves the room through opening W5 |
| room area | kitchen | floor area (sq ft) | 211.44 sq ft | 211.44 sq ft | +0.000 | PASS |  |
| ceiling height | kitchen | floor to ceiling at (18'-9¾", 9'-3½") | 10'-0" | 10'-0" | +0.0 mm | PASS |  |
| room size | utility | clear N-S (x) at y = 2'-7½", z = 1'-0" | 11'-5" | 11'-5" | +0.0 mm | PASS |  |
| room size | utility | clear N-S (x) at y = 2'-7½", z = 3'-0" | 11'-5" | 11'-5" | -0.0 mm | PASS |  |
| room size | utility | clear N-S (x) at y = 2'-7½", z = 6'-0" | 11'-5" | 11'-5" | +0.0 mm | PASS |  |
| room size | utility | clear N-S (x) at y = 4'-6", z = 1'-0" | 11'-5" | 11'-5" | -0.0 mm | PASS |  |
| room size | utility | clear N-S (x) at y = 4'-6", z = 3'-0" | 11'-5" | 11'-5" | +0.0 mm | PASS |  |
| room size | utility | clear N-S (x) at y = 4'-6", z = 6'-0" | 11'-5" | 11'-5" | -0.0 mm | PASS |  |
| room size | utility | clear N-S (x) at y = 6'-4½", z = 1'-0" | 11'-5" | 24'-4" | +3937.0 mm | SKIP | ray leaves the room through opening O2 |
| room size | utility | clear N-S (x) at y = 6'-4½", z = 3'-0" | 11'-5" | 24'-4" | +3937.0 mm | SKIP | ray leaves the room through opening O2 |
| room size | utility | clear N-S (x) at y = 6'-4½", z = 6'-0" | 11'-5" | 24'-4" | +3937.0 mm | SKIP | ray leaves the room through opening O2 |
| room size | utility | clear E-W (y) at x = 3'-7¼", z = 1'-0" | 7'-6" | 7'-6" | +0.0 mm | PASS |  |
| room size | utility | clear E-W (y) at x = 3'-7¼", z = 3'-0" | 7'-6" | 7'-6" | +0.0 mm | PASS |  |
| room size | utility | clear E-W (y) at x = 3'-7¼", z = 6'-0" | 7'-6" | 0" | -2286.0 mm | SKIP | ray leaves the room through opening W4 |
| room size | utility | clear E-W (y) at x = 6'-5½", z = 1'-0" | 7'-6" | 7'-6" | +0.0 mm | PASS |  |
| room size | utility | clear E-W (y) at x = 6'-5½", z = 3'-0" | 7'-6" | 7'-6" | +0.0 mm | PASS |  |
| room size | utility | clear E-W (y) at x = 6'-5½", z = 6'-0" | 7'-6" | 0" | -2286.0 mm | SKIP | ray leaves the room through opening W4 |
| room size | utility | clear E-W (y) at x = 9'-3¾", z = 1'-0" | 7'-6" | 7'-6" | +0.0 mm | PASS |  |
| room size | utility | clear E-W (y) at x = 9'-3¾", z = 3'-0" | 7'-6" | 7'-6" | +0.0 mm | PASS |  |
| room size | utility | clear E-W (y) at x = 9'-3¾", z = 6'-0" | 7'-6" | 7'-6" | +0.0 mm | PASS |  |
| room area | utility | floor area (sq ft) | 85.62 sq ft | 85.63 sq ft | +0.000 | PASS |  |
| ceiling height | utility | floor to ceiling at (6'-5½", 4'-6") | 10'-0" | 10'-0" | +0.0 mm | PASS |  |
| room size | closet | clear N-S (x) at y = 11'-0¾", z = 1'-0" | 11'-5" | 11'-5" | -0.0 mm | PASS |  |
| room size | closet | clear N-S (x) at y = 11'-0¾", z = 3'-0" | 11'-5" | 11'-5" | -0.0 mm | PASS |  |
| room size | closet | clear N-S (x) at y = 11'-0¾", z = 6'-0" | 11'-5" | 11'-5" | -0.0 mm | PASS |  |
| room size | closet | clear N-S (x) at y = 13'-6", z = 1'-0" | 11'-5" | 11'-5" | -0.0 mm | PASS |  |
| room size | closet | clear N-S (x) at y = 13'-6", z = 3'-0" | 11'-5" | 11'-5" | -0.0 mm | PASS |  |
| room size | closet | clear N-S (x) at y = 13'-6", z = 6'-0" | 11'-5" | 11'-5" | -0.0 mm | PASS |  |
| room size | closet | clear N-S (x) at y = 15'-11¼", z = 1'-0" | 11'-5" | 11'-5" | -0.0 mm | PASS |  |
| room size | closet | clear N-S (x) at y = 15'-11¼", z = 3'-0" | 11'-5" | 11'-5" | -0.0 mm | PASS |  |
| room size | closet | clear N-S (x) at y = 15'-11¼", z = 6'-0" | 11'-5" | 11'-5" | -0.0 mm | PASS |  |
| room size | closet | clear E-W (y) at x = 3'-7¼", z = 1'-0" | 9'-9" | 21'-5½" | +3568.7 mm | SKIP | ray leaves the room through open edge (no wall on the plan here) |
| room size | closet | clear E-W (y) at x = 3'-7¼", z = 3'-0" | 9'-9" | 21'-5½" | +3568.7 mm | SKIP | ray leaves the room through open edge (no wall on the plan here) |
| room size | closet | clear E-W (y) at x = 3'-7¼", z = 6'-0" | 9'-9" | 21'-5½" | +3568.7 mm | SKIP | ray leaves the room through open edge (no wall on the plan here) |
| room size | closet | clear E-W (y) at x = 6'-5½", z = 1'-0" | 9'-9" | 21'-5½" | +3568.7 mm | SKIP | ray leaves the room through open edge (no wall on the plan here) |
| room size | closet | clear E-W (y) at x = 6'-5½", z = 3'-0" | 9'-9" | 21'-5½" | +3568.7 mm | SKIP | ray leaves the room through open edge (no wall on the plan here) |
| room size | closet | clear E-W (y) at x = 6'-5½", z = 6'-0" | 9'-9" | 21'-5½" | +3568.7 mm | SKIP | ray leaves the room through open edge (no wall on the plan here) |
| room size | closet | clear E-W (y) at x = 9'-3¾", z = 1'-0" | 9'-2½" | 21'-5½" | +3733.8 mm | SKIP | ray leaves the room through opening D2 |
| room size | closet | clear E-W (y) at x = 9'-3¾", z = 3'-0" | 9'-2½" | 21'-5½" | +3733.8 mm | SKIP | ray leaves the room through opening D2 |
| room size | closet | clear E-W (y) at x = 9'-3¾", z = 6'-0" | 9'-2½" | 21'-5½" | +3733.8 mm | SKIP | ray leaves the room through opening D2 |
| room area | closet | floor area (sq ft) | 108.33 sq ft | 108.33 sq ft | -0.000 | PASS |  |
| ceiling height | closet | floor to ceiling at (6'-5½", 13'-6") | 10'-0" | 10'-0" | +0.0 mm | PASS |  |
| room size | mtoilet | clear N-S (x) at y = 21'-3⅝", z = 1'-0" | 6'-8" | 6'-8" | +0.0 mm | PASS |  |
| room size | mtoilet | clear N-S (x) at y = 21'-3⅝", z = 3'-0" | 6'-8" | 6'-8" | +0.0 mm | PASS |  |
| room size | mtoilet | clear N-S (x) at y = 21'-3⅝", z = 6'-0" | 6'-8" | 6'-8" | +0.0 mm | PASS |  |
| room size | mtoilet | clear N-S (x) at y = 24'-2¾", z = 1'-0" | 6'-8" | 6'-8" | +0.0 mm | PASS |  |
| room size | mtoilet | clear N-S (x) at y = 24'-2¾", z = 3'-0" | 6'-8" | 6'-8" | +0.0 mm | PASS |  |
| room size | mtoilet | clear N-S (x) at y = 24'-2¾", z = 6'-0" | 6'-8" | 6'-8" | +0.0 mm | PASS |  |
| room size | mtoilet | clear N-S (x) at y = 27'-1⅞", z = 1'-0" | 6'-8" | 6'-8" | +0.0 mm | PASS |  |
| room size | mtoilet | clear N-S (x) at y = 27'-1⅞", z = 3'-0" | 6'-8" | 6'-8" | +0.0 mm | PASS |  |
| room size | mtoilet | clear N-S (x) at y = 27'-1⅞", z = 6'-0" | 6'-8" | 6'-8" | +0.0 mm | PASS |  |
| room size | mtoilet | clear E-W (y) at x = 2'-5", z = 1'-0" | 11'-4" | 11'-4" | -0.0 mm | PASS |  |
| room size | mtoilet | clear E-W (y) at x = 2'-5", z = 3'-0" | 11'-4" | 11'-4" | +0.0 mm | PASS |  |
| room size | mtoilet | clear E-W (y) at x = 2'-5", z = 6'-0" | 11'-4" | 11'-4" | +0.0 mm | PASS |  |
| room size | mtoilet | clear E-W (y) at x = 4'-1", z = 1'-0" | 11'-8½" | 21'-5½" | +2971.8 mm | SKIP | ray leaves the room through open edge (no wall on the plan here) |
| room size | mtoilet | clear E-W (y) at x = 4'-1", z = 3'-0" | 11'-8½" | 21'-5½" | +2971.8 mm | SKIP | ray leaves the room through open edge (no wall on the plan here) |
| room size | mtoilet | clear E-W (y) at x = 4'-1", z = 6'-0" | 11'-8½" | 21'-5½" | +2971.8 mm | SKIP | ray leaves the room through open edge (no wall on the plan here) |
| room size | mtoilet | clear E-W (y) at x = 5'-9", z = 1'-0" | 11'-8½" | 21'-5½" | +2971.8 mm | SKIP | ray leaves the room through open edge (no wall on the plan here) |
| room size | mtoilet | clear E-W (y) at x = 5'-9", z = 3'-0" | 11'-8½" | 21'-5½" | +2971.8 mm | SKIP | ray leaves the room through open edge (no wall on the plan here) |
| room size | mtoilet | clear E-W (y) at x = 5'-9", z = 6'-0" | 11'-8½" | 21'-5½" | +2971.8 mm | SKIP | ray leaves the room through open edge (no wall on the plan here) |
| room area | mtoilet | floor area (sq ft) | 76.81 sq ft | 76.81 sq ft | +0.000 | PASS |  |
| ceiling height | mtoilet | floor to ceiling at (4'-1", 24'-2¾") | 10'-0" | 10'-0" | +0.0 mm | PASS |  |
| room size | master | clear N-S (x) at y = 21'-7", z = 1'-0" | 18'-8" | 23'-5" | +1447.8 mm | SKIP | ray leaves the room through opening D1 |
| room size | master | clear N-S (x) at y = 21'-7", z = 3'-0" | 18'-8" | 23'-5" | +1447.8 mm | SKIP | ray leaves the room through opening D1 |
| room size | master | clear N-S (x) at y = 21'-7", z = 6'-0" | 18'-8" | 23'-5" | +1447.8 mm | SKIP | ray leaves the room through opening D1 |
| room size | master | clear N-S (x) at y = 24'-5", z = 1'-0" | 18'-8" | 18'-8" | -0.0 mm | PASS |  |
| room size | master | clear N-S (x) at y = 24'-5", z = 3'-0" | 18'-8" | 18'-8" | -0.0 mm | PASS |  |
| room size | master | clear N-S (x) at y = 24'-5", z = 6'-0" | 18'-8" | 18'-8" | -0.0 mm | PASS |  |
| room size | master | clear N-S (x) at y = 27'-3", z = 1'-0" | 18'-8" | 18'-8" | -0.0 mm | PASS |  |
| room size | master | clear N-S (x) at y = 27'-3", z = 3'-0" | 18'-8" | 18'-8" | -0.0 mm | PASS |  |
| room size | master | clear N-S (x) at y = 27'-3", z = 6'-0" | 18'-8" | 18'-8" | -0.0 mm | PASS |  |
| room size | master | clear E-W (y) at x = 12'-5½", z = 1'-0" | 11'-4" | 11'-4" | -0.0 mm | PASS |  |
| room size | master | clear E-W (y) at x = 12'-5½", z = 3'-0" | 11'-4" | 11'-4" | -0.0 mm | PASS |  |
| room size | master | clear E-W (y) at x = 12'-5½", z = 6'-0" | 11'-4" | 11'-4" | +0.0 mm | PASS |  |
| room size | master | clear E-W (y) at x = 17'-1½", z = 1'-0" | 11'-4" | 11'-4" | +0.0 mm | PASS |  |
| room size | master | clear E-W (y) at x = 17'-1½", z = 3'-0" | 11'-4" | 11'-4" | +0.0 mm | PASS |  |
| room size | master | clear E-W (y) at x = 17'-1½", z = 6'-0" | 11'-4" | 11'-4" | +0.0 mm | PASS |  |
| room size | master | clear E-W (y) at x = 21'-9½", z = 1'-0" | 11'-4" | 11'-4" | +0.0 mm | PASS |  |
| room size | master | clear E-W (y) at x = 21'-9½", z = 3'-0" | 11'-4" | 11'-4" | +0.0 mm | PASS |  |
| room size | master | clear E-W (y) at x = 21'-9½", z = 6'-0" | 11'-4" | 0" | -3454.4 mm | SKIP | ray leaves the room through opening W2 |
| room area | master | floor area (sq ft) | 211.56 sq ft | 211.56 sq ft | +0.000 | PASS |  |
| ceiling height | master | floor to ceiling at (17'-1½", 24'-5") | 10'-0" | 10'-0" | +0.0 mm | PASS |  |
| room size | ctoilet | clear N-S (x) at y = 25'-5¼", z = 1'-0" | 4'-0" | 4'-0" | -0.0 mm | PASS |  |
| room size | ctoilet | clear N-S (x) at y = 25'-5¼", z = 3'-0" | 4'-0" | 4'-0" | -0.0 mm | PASS |  |
| room size | ctoilet | clear N-S (x) at y = 25'-5¼", z = 6'-0" | 4'-0" | 4'-0" | -0.0 mm | PASS |  |
| room size | ctoilet | clear N-S (x) at y = 27'-6½", z = 1'-0" | 4'-0" | 15'-7" | +3530.6 mm | SKIP | ray leaves the room through opening D6 |
| room size | ctoilet | clear N-S (x) at y = 27'-6½", z = 3'-0" | 4'-0" | 15'-7" | +3530.6 mm | SKIP | ray leaves the room through opening D6 |
| room size | ctoilet | clear N-S (x) at y = 27'-6½", z = 6'-0" | 4'-0" | 15'-7" | +3530.6 mm | SKIP | ray leaves the room through opening D6 |
| room size | ctoilet | clear N-S (x) at y = 29'-7¾", z = 1'-0" | 4'-0" | 15'-7" | +3530.6 mm | SKIP | ray leaves the room through opening D6 |
| room size | ctoilet | clear N-S (x) at y = 29'-7¾", z = 3'-0" | 4'-0" | 15'-7" | +3530.6 mm | SKIP | ray leaves the room through opening D6 |
| room size | ctoilet | clear N-S (x) at y = 29'-7¾", z = 6'-0" | 4'-0" | 15'-7" | +3530.6 mm | SKIP | ray leaves the room through opening D6 |
| room size | ctoilet | clear E-W (y) at x = 28'-2½", z = 1'-0" | 8'-5" | 31'-0" | +6883.4 mm | SKIP | ray leaves the room through opening D5 |
| room size | ctoilet | clear E-W (y) at x = 28'-2½", z = 3'-0" | 8'-5" | 31'-0" | +6883.4 mm | SKIP | ray leaves the room through opening D5 |
| room size | ctoilet | clear E-W (y) at x = 28'-2½", z = 6'-0" | 8'-5" | 31'-0" | +6883.4 mm | SKIP | ray leaves the room through opening D5 |
| room size | ctoilet | clear E-W (y) at x = 29'-2½", z = 1'-0" | 8'-5" | 31'-0" | +6883.4 mm | SKIP | ray leaves the room through opening D5 |
| room size | ctoilet | clear E-W (y) at x = 29'-2½", z = 3'-0" | 8'-5" | 31'-0" | +6883.4 mm | SKIP | ray leaves the room through opening D5 |
| room size | ctoilet | clear E-W (y) at x = 29'-2½", z = 6'-0" | 8'-5" | 31'-0" | +6883.4 mm | SKIP | ray leaves the room through opening D5 |
| room size | ctoilet | clear E-W (y) at x = 30'-2½", z = 1'-0" | 8'-5" | 31'-0" | +6883.4 mm | SKIP | ray leaves the room through opening D5 |
| room size | ctoilet | clear E-W (y) at x = 30'-2½", z = 3'-0" | 8'-5" | 31'-0" | +6883.4 mm | SKIP | ray leaves the room through opening D5 |
| room size | ctoilet | clear E-W (y) at x = 30'-2½", z = 6'-0" | 8'-5" | 31'-0" | +6883.4 mm | SKIP | ray leaves the room through opening D5 |
| room area | ctoilet | floor area (sq ft) | 33.67 sq ft | 33.67 sq ft | -0.000 | PASS |  |
| ceiling height | ctoilet | floor to ceiling at (29'-2½", 27'-6½") | 10'-0" | 10'-0" | +0.0 mm | PASS |  |
| room size | kids | clear N-S (x) at y = 20'-7", z = 1'-0" | 10'-10" | 35'-0" | +7366.0 mm | SKIP | ray leaves the room through opening D4 |
| room size | kids | clear N-S (x) at y = 20'-7", z = 3'-0" | 10'-10" | 35'-0" | +7366.0 mm | SKIP | ray leaves the room through opening D4 |
| room size | kids | clear N-S (x) at y = 20'-7", z = 6'-0" | 10'-10" | 35'-0" | +7366.0 mm | SKIP | ray leaves the room through opening D4 |
| room size | kids | clear N-S (x) at y = 23'-9", z = 1'-0" | 10'-10" | 10'-10" | +0.0 mm | PASS |  |
| room size | kids | clear N-S (x) at y = 23'-9", z = 3'-0" | 10'-10" | 10'-10" | +0.0 mm | PASS |  |
| room size | kids | clear N-S (x) at y = 23'-9", z = 6'-0" | 10'-10" | 10'-10" | -0.0 mm | PASS |  |
| room size | kids | clear N-S (x) at y = 26'-11", z = 1'-0" | 10'-10" | 10'-10" | +0.0 mm | PASS |  |
| room size | kids | clear N-S (x) at y = 26'-11", z = 3'-0" | 10'-10" | 10'-10" | -0.0 mm | PASS |  |
| room size | kids | clear N-S (x) at y = 26'-11", z = 6'-0" | 10'-10" | 10'-10" | -0.0 mm | PASS |  |
| room size | kids | clear E-W (y) at x = 34'-8", z = 1'-0" | 12'-8" | 0" | -3860.8 mm | SKIP | ray leaves the room through opening W3 |
| room size | kids | clear E-W (y) at x = 34'-8", z = 3'-0" | 12'-8" | 0" | -3860.8 mm | SKIP | ray leaves the room through opening W3 |
| room size | kids | clear E-W (y) at x = 34'-8", z = 6'-0" | 12'-8" | 0" | -3860.8 mm | SKIP | ray leaves the room through opening W3 |
| room size | kids | clear E-W (y) at x = 37'-4½", z = 1'-0" | 12'-8" | 0" | -3860.8 mm | SKIP | ray leaves the room through opening W3 |
| room size | kids | clear E-W (y) at x = 37'-4½", z = 3'-0" | 12'-8" | 0" | -3860.8 mm | SKIP | ray leaves the room through opening W3 |
| room size | kids | clear E-W (y) at x = 37'-4½", z = 6'-0" | 12'-8" | 0" | -3860.8 mm | SKIP | ray leaves the room through opening W3 |
| room size | kids | clear E-W (y) at x = 40'-1", z = 1'-0" | 12'-8" | 12'-8" | +0.0 mm | PASS |  |
| room size | kids | clear E-W (y) at x = 40'-1", z = 3'-0" | 12'-8" | 12'-8" | +0.0 mm | PASS |  |
| room size | kids | clear E-W (y) at x = 40'-1", z = 6'-0" | 12'-8" | 12'-8" | +0.0 mm | PASS |  |
| room area | kids | floor area (sq ft) | 137.22 sq ft | 137.22 sq ft | -0.000 | PASS |  |
| ceiling height | kids | floor to ceiling at (37'-4½", 23'-9") | 10'-0" | 10'-0" | +0.0 mm | PASS |  |
| room size | corridor | clear N-S (x) at y = 13'-3¼", z = 1'-0" | 15'-1" | 49'-5½" | +10477.5 mm | SKIP | ray leaves the room through opening A2 |
| room size | corridor | clear N-S (x) at y = 13'-3¼", z = 3'-0" | 15'-1" | 49'-5½" | +10477.5 mm | SKIP | ray leaves the room through opening A2 |
| room size | corridor | clear N-S (x) at y = 13'-3¼", z = 6'-0" | 15'-1" | 49'-5½" | +10477.5 mm | SKIP | ray leaves the room through opening A2 |
| room size | corridor | clear N-S (x) at y = 14'-5½", z = 1'-0" | 15'-1" | 62'-10½" | +14566.9 mm | SKIP | ray leaves the room through opening D9 and opening A2 |
| room size | corridor | clear N-S (x) at y = 14'-5½", z = 3'-0" | 15'-1" | 62'-10½" | +14566.9 mm | SKIP | ray leaves the room through opening D9 and opening A2 |
| room size | corridor | clear N-S (x) at y = 14'-5½", z = 6'-0" | 15'-1" | 62'-10½" | +14566.9 mm | SKIP | ray leaves the room through opening D9 and opening A2 |
| room size | corridor | clear N-S (x) at y = 15'-7¾", z = 1'-0" | 15'-1" | 62'-10½" | +14566.9 mm | SKIP | ray leaves the room through opening D9 and opening A2 |
| room size | corridor | clear N-S (x) at y = 15'-7¾", z = 3'-0" | 15'-1" | 62'-10½" | +14566.9 mm | SKIP | ray leaves the room through opening D9 and opening A2 |
| room size | corridor | clear N-S (x) at y = 15'-7¾", z = 6'-0" | 15'-1" | 0" | -4597.4 mm | SKIP | ray leaves the room through opening D9 and opening A2 |
| room size | corridor | clear E-W (y) at x = 50'-8¼", z = 1'-0" | 4'-9" | 4'-9" | -0.0 mm | PASS |  |
| room size | corridor | clear E-W (y) at x = 50'-8¼", z = 3'-0" | 4'-9" | 4'-9" | -0.0 mm | PASS |  |
| room size | corridor | clear E-W (y) at x = 50'-8¼", z = 6'-0" | 4'-9" | 4'-9" | -0.0 mm | PASS |  |
| room size | corridor | clear E-W (y) at x = 54'-5½", z = 1'-0" | 4'-9" | 9'-9½" | +1536.7 mm | SKIP | ray leaves the room through opening D12 |
| room size | corridor | clear E-W (y) at x = 54'-5½", z = 3'-0" | 4'-9" | 9'-9½" | +1536.7 mm | SKIP | ray leaves the room through opening D12 |
| room size | corridor | clear E-W (y) at x = 54'-5½", z = 6'-0" | 4'-9" | 9'-9½" | +1536.7 mm | SKIP | ray leaves the room through opening D12 |
| room size | corridor | clear E-W (y) at x = 58'-2¾", z = 1'-0" | 4'-9" | 9'-9½" | +1536.7 mm | SKIP | ray leaves the room through opening D12 |
| room size | corridor | clear E-W (y) at x = 58'-2¾", z = 3'-0" | 4'-9" | 9'-9½" | +1536.7 mm | SKIP | ray leaves the room through opening D12 |
| room size | corridor | clear E-W (y) at x = 58'-2¾", z = 6'-0" | 4'-9" | 9'-9½" | +1536.7 mm | SKIP | ray leaves the room through opening D12 |
| room area | corridor | floor area (sq ft) | 71.65 sq ft | 71.65 sq ft | -0.000 | PASS |  |
| ceiling height | corridor | floor to ceiling at (54'-5½", 14'-5½") | 10'-0" | 10'-0" | +0.0 mm | PASS |  |
| room size | niche | clear N-S (x) at y = 18'-7⅞", z = 1'-0" | 9'-7" | 9'-7" | +0.0 mm | PASS |  |
| room size | niche | clear N-S (x) at y = 18'-7⅞", z = 3'-0" | 9'-7" | 9'-7" | +0.0 mm | PASS |  |
| room size | niche | clear N-S (x) at y = 18'-7⅞", z = 6'-0" | 9'-7" | 9'-7" | +0.0 mm | PASS |  |
| room size | niche | clear N-S (x) at y = 19'-8¾", z = 1'-0" | 9'-7" | 9'-7" | +0.0 mm | PASS |  |
| room size | niche | clear N-S (x) at y = 19'-8¾", z = 3'-0" | 9'-7" | 9'-7" | +0.0 mm | PASS |  |
| room size | niche | clear N-S (x) at y = 19'-8¾", z = 6'-0" | 9'-7" | 9'-7" | +0.0 mm | PASS |  |
| room size | niche | clear N-S (x) at y = 20'-9⅝", z = 1'-0" | 9'-7" | 9'-7" | +0.0 mm | PASS |  |
| room size | niche | clear N-S (x) at y = 20'-9⅝", z = 3'-0" | 9'-7" | 9'-7" | +0.0 mm | PASS |  |
| room size | niche | clear N-S (x) at y = 20'-9⅝", z = 6'-0" | 9'-7" | 9'-7" | +0.0 mm | PASS |  |
| room size | niche | clear E-W (y) at x = 54'-9¾", z = 1'-0" | 4'-3½" | 9'-9½" | +1676.4 mm | SKIP | ray leaves the room through opening D12 |
| room size | niche | clear E-W (y) at x = 54'-9¾", z = 3'-0" | 4'-3½" | 9'-9½" | +1676.4 mm | SKIP | ray leaves the room through opening D12 |
| room size | niche | clear E-W (y) at x = 54'-9¾", z = 6'-0" | 4'-3½" | 9'-9½" | +1676.4 mm | SKIP | ray leaves the room through opening D12 |
| room size | niche | clear E-W (y) at x = 57'-2½", z = 1'-0" | 4'-3½" | 9'-9½" | +1676.4 mm | SKIP | ray leaves the room through opening D12 |
| room size | niche | clear E-W (y) at x = 57'-2½", z = 3'-0" | 4'-3½" | 9'-9½" | +1676.4 mm | SKIP | ray leaves the room through opening D12 |
| room size | niche | clear E-W (y) at x = 57'-2½", z = 6'-0" | 4'-3½" | 9'-9½" | +1676.4 mm | SKIP | ray leaves the room through opening D12 |
| room size | niche | clear E-W (y) at x = 59'-7¼", z = 1'-0" | 4'-3½" | 9'-9½" | +1676.4 mm | SKIP | ray leaves the room through opening D12 |
| room size | niche | clear E-W (y) at x = 59'-7¼", z = 3'-0" | 4'-3½" | 9'-9½" | +1676.4 mm | SKIP | ray leaves the room through opening D12 |
| room size | niche | clear E-W (y) at x = 59'-7¼", z = 6'-0" | 4'-3½" | 9'-9½" | +1676.4 mm | SKIP | ray leaves the room through opening D12 |
| room area | niche | floor area (sq ft) | 41.13 sq ft | 41.13 sq ft | +0.000 | PASS |  |
| ceiling height | niche | floor to ceiling at (57'-2½", 19'-8¾") | 10'-0" | 10'-0" | -0.0 mm | PASS |  |
| room size | gtoilet | clear N-S (x) at y = 23'-5¾", z = 1'-0" | 9'-7" | 9'-7" | +0.0 mm | PASS |  |
| room size | gtoilet | clear N-S (x) at y = 23'-5¾", z = 3'-0" | 9'-7" | 9'-7" | +0.0 mm | PASS |  |
| room size | gtoilet | clear N-S (x) at y = 23'-5¾", z = 6'-0" | 9'-7" | 9'-7" | +0.0 mm | PASS |  |
| room size | gtoilet | clear N-S (x) at y = 24'-8½", z = 1'-0" | 9'-7" | 23'-0" | +4089.4 mm | SKIP | ray leaves the room through opening D10 |
| room size | gtoilet | clear N-S (x) at y = 24'-8½", z = 3'-0" | 9'-7" | 23'-0" | +4089.4 mm | SKIP | ray leaves the room through opening D10 |
| room size | gtoilet | clear N-S (x) at y = 24'-8½", z = 6'-0" | 9'-7" | 23'-0" | +4089.4 mm | SKIP | ray leaves the room through opening D10 |
| room size | gtoilet | clear N-S (x) at y = 25'-11¼", z = 1'-0" | 9'-7" | 23'-0" | +4089.4 mm | SKIP | ray leaves the room through opening D10 |
| room size | gtoilet | clear N-S (x) at y = 25'-11¼", z = 3'-0" | 9'-7" | 23'-0" | +4089.4 mm | SKIP | ray leaves the room through opening D10 |
| room size | gtoilet | clear N-S (x) at y = 25'-11¼", z = 6'-0" | 9'-7" | 23'-0" | +4089.4 mm | SKIP | ray leaves the room through opening D10 |
| room size | gtoilet | clear E-W (y) at x = 54'-9¾", z = 1'-0" | 4'-11" | 4'-11" | +0.0 mm | PASS |  |
| room size | gtoilet | clear E-W (y) at x = 54'-9¾", z = 3'-0" | 4'-11" | 4'-11" | +0.0 mm | PASS |  |
| room size | gtoilet | clear E-W (y) at x = 54'-9¾", z = 6'-0" | 4'-11" | 4'-11" | +0.0 mm | PASS |  |
| room size | gtoilet | clear E-W (y) at x = 57'-2½", z = 1'-0" | 4'-11" | 4'-11" | +0.0 mm | PASS |  |
| room size | gtoilet | clear E-W (y) at x = 57'-2½", z = 3'-0" | 4'-11" | 4'-11" | +0.0 mm | PASS |  |
| room size | gtoilet | clear E-W (y) at x = 57'-2½", z = 6'-0" | 4'-11" | 4'-11" | +0.0 mm | PASS |  |
| room size | gtoilet | clear E-W (y) at x = 59'-7¼", z = 1'-0" | 4'-11" | 4'-11" | +0.0 mm | PASS |  |
| room size | gtoilet | clear E-W (y) at x = 59'-7¼", z = 3'-0" | 4'-11" | 4'-11" | +0.0 mm | PASS |  |
| room size | gtoilet | clear E-W (y) at x = 59'-7¼", z = 6'-0" | 4'-11" | 4'-11" | +0.0 mm | PASS |  |
| room area | gtoilet | floor area (sq ft) | 47.12 sq ft | 47.12 sq ft | +0.000 | PASS |  |
| ceiling height | gtoilet | floor to ceiling at (57'-2½", 24'-8½") | 10'-0" | 10'-0" | +0.0 mm | PASS |  |
| room size | guest | clear N-S (x) at y = 15'-10¼", z = 1'-0" | 12'-8" | 62'-10½" | +15303.5 mm | SKIP | ray leaves the room through opening D9 |
| room size | guest | clear N-S (x) at y = 15'-10¼", z = 3'-0" | 12'-8" | 62'-10½" | +15303.5 mm | SKIP | ray leaves the room through opening D9 |
| room size | guest | clear N-S (x) at y = 15'-10¼", z = 6'-0" | 12'-8" | 0" | -3860.8 mm | SKIP | ray leaves the room through opening W1 and opening D9 |
| room size | guest | clear N-S (x) at y = 19'-7½", z = 1'-0" | 12'-8" | 12'-8" | +0.0 mm | PASS |  |
| room size | guest | clear N-S (x) at y = 19'-7½", z = 3'-0" | 12'-8" | 12'-8" | -0.0 mm | PASS |  |
| room size | guest | clear N-S (x) at y = 19'-7½", z = 6'-0" | 12'-8" | 0" | -3860.8 mm | SKIP | ray leaves the room through opening W1 |
| room size | guest | clear N-S (x) at y = 23'-4¾", z = 1'-0" | 12'-8" | 12'-8" | -0.0 mm | PASS |  |
| room size | guest | clear N-S (x) at y = 23'-4¾", z = 3'-0" | 12'-8" | 12'-8" | -0.0 mm | PASS |  |
| room size | guest | clear N-S (x) at y = 23'-4¾", z = 6'-0" | 12'-8" | 0" | -3860.8 mm | SKIP | ray leaves the room through opening W1 |
| room size | guest | clear E-W (y) at x = 65'-11", z = 1'-0" | 15'-1" | 15'-1" | -0.0 mm | PASS |  |
| room size | guest | clear E-W (y) at x = 65'-11", z = 3'-0" | 15'-1" | 15'-1" | +0.0 mm | PASS |  |
| room size | guest | clear E-W (y) at x = 65'-11", z = 6'-0" | 15'-1" | 15'-1" | +0.0 mm | PASS |  |
| room size | guest | clear E-W (y) at x = 69'-1", z = 1'-0" | 15'-1" | 15'-1" | +0.0 mm | PASS |  |
| room size | guest | clear E-W (y) at x = 69'-1", z = 3'-0" | 15'-1" | 15'-1" | +0.0 mm | PASS |  |
| room size | guest | clear E-W (y) at x = 69'-1", z = 6'-0" | 15'-1" | 15'-1" | +0.0 mm | PASS |  |
| room size | guest | clear E-W (y) at x = 72'-3", z = 1'-0" | 15'-1" | 15'-1" | +0.0 mm | PASS |  |
| room size | guest | clear E-W (y) at x = 72'-3", z = 3'-0" | 15'-1" | 15'-1" | +0.0 mm | PASS |  |
| room size | guest | clear E-W (y) at x = 72'-3", z = 6'-0" | 15'-1" | 15'-1" | +0.0 mm | PASS |  |
| room area | guest | floor area (sq ft) | 191.06 sq ft | 191.06 sq ft | -0.000 | PASS |  |
| ceiling height | guest | floor to ceiling at (69'-1", 19'-7½") | 10'-0" | 10'-0" | +0.0 mm | PASS |  |
| room size | gaming | clear N-S (x) at y = 3'-4¾", z = 1'-0" | 19'-1" | 0" | -5816.6 mm | SKIP | ray leaves the room through opening D11 |
| room size | gaming | clear N-S (x) at y = 3'-4¾", z = 3'-0" | 19'-1" | 0" | -5816.6 mm | SKIP | ray leaves the room through opening D11 |
| room size | gaming | clear N-S (x) at y = 3'-4¾", z = 6'-0" | 19'-1" | 0" | -5816.6 mm | SKIP | ray leaves the room through opening D11 |
| room size | gaming | clear N-S (x) at y = 6'-0½", z = 1'-0" | 19'-1" | 0" | -5816.6 mm | SKIP | ray leaves the room through opening D11 |
| room size | gaming | clear N-S (x) at y = 6'-0½", z = 3'-0" | 19'-1" | 0" | -5816.6 mm | SKIP | ray leaves the room through opening D11 |
| room size | gaming | clear N-S (x) at y = 6'-0½", z = 6'-0" | 19'-1" | 0" | -5816.6 mm | SKIP | ray leaves the room through opening D11 |
| room size | gaming | clear N-S (x) at y = 8'-8¼", z = 1'-0" | 19'-1" | 0" | -5816.6 mm | SKIP | ray leaves the room through opening D11 |
| room size | gaming | clear N-S (x) at y = 8'-8¼", z = 3'-0" | 19'-1" | 0" | -5816.6 mm | SKIP | ray leaves the room through opening D11 |
| room size | gaming | clear N-S (x) at y = 8'-8¼", z = 6'-0" | 19'-1" | 0" | -5816.6 mm | SKIP | ray leaves the room through opening D11 |
| room size | gaming | clear E-W (y) at x = 51'-8¼", z = 1'-0" | 10'-7" | 10'-7" | +0.0 mm | PASS |  |
| room size | gaming | clear E-W (y) at x = 51'-8¼", z = 3'-0" | 10'-7" | 10'-7" | -0.0 mm | PASS |  |
| room size | gaming | clear E-W (y) at x = 51'-8¼", z = 6'-0" | 10'-7" | 10'-7" | -0.0 mm | PASS |  |
| room size | gaming | clear E-W (y) at x = 56'-5½", z = 1'-0" | 10'-7" | 10'-7" | +0.0 mm | PASS |  |
| room size | gaming | clear E-W (y) at x = 56'-5½", z = 3'-0" | 10'-7" | 10'-7" | -0.0 mm | PASS |  |
| room size | gaming | clear E-W (y) at x = 56'-5½", z = 6'-0" | 10'-7" | 10'-7" | -0.0 mm | PASS |  |
| room size | gaming | clear E-W (y) at x = 61'-2¾", z = 1'-0" | 10'-7" | 10'-7" | +0.0 mm | PASS |  |
| room size | gaming | clear E-W (y) at x = 61'-2¾", z = 3'-0" | 10'-7" | 10'-7" | +0.0 mm | PASS |  |
| room size | gaming | clear E-W (y) at x = 61'-2¾", z = 6'-0" | 10'-7" | 10'-7" | +0.0 mm | PASS |  |
| room area | gaming | floor area (sq ft) | 201.97 sq ft | 201.97 sq ft | -0.000 | PASS |  |
| ceiling height | gaming | floor to ceiling at (56'-5½", 6'-0½") | 10'-0" | 10'-0" | +0.0 mm | PASS |  |
| room size | balcony | clear N-S (x) at y = 3'-7", z = 1'-0" | 11'-7" | 0" | -3530.6 mm | SKIP | ray leaves the room through open edge (no wall on the plan here) and opening D11 |
| room size | balcony | clear N-S (x) at y = 3'-7", z = 3'-0" | 11'-7" | 0" | -3530.6 mm | SKIP | ray leaves the room through open edge (no wall on the plan here) and opening D11 |
| room size | balcony | clear N-S (x) at y = 6'-5", z = 1'-0" | 11'-7" | 0" | -3530.6 mm | SKIP | ray leaves the room through open edge (no wall on the plan here) and opening D11 |
| room size | balcony | clear N-S (x) at y = 6'-5", z = 3'-0" | 11'-7" | 0" | -3530.6 mm | SKIP | ray leaves the room through open edge (no wall on the plan here) and opening D11 |
| room size | balcony | clear N-S (x) at y = 9'-3", z = 1'-0" | 11'-7" | 0" | -3530.6 mm | SKIP | ray leaves the room through open edge (no wall on the plan here) and opening D11 |
| room size | balcony | clear N-S (x) at y = 9'-3", z = 3'-0" | 11'-7" | 0" | -3530.6 mm | SKIP | ray leaves the room through open edge (no wall on the plan here) and opening D11 |
| room size | balcony | clear E-W (y) at x = 69'-7¾", z = 1'-0" | 10'-7" | 10'-7" | -0.0 mm | PASS |  |
| room size | balcony | clear E-W (y) at x = 69'-7¾", z = 3'-0" | 10'-7" | 10'-7" | -0.0 mm | PASS |  |
| room size | balcony | clear E-W (y) at x = 72'-6½", z = 1'-0" | 10'-7" | 10'-7" | -0.0 mm | PASS |  |
| room size | balcony | clear E-W (y) at x = 72'-6½", z = 3'-0" | 10'-7" | 10'-7" | +0.0 mm | PASS |  |
| room size | balcony | clear E-W (y) at x = 75'-5¼", z = 1'-0" | 10'-7" | 10'-7" | +0.0 mm | PASS |  |
| room size | balcony | clear E-W (y) at x = 75'-5¼", z = 3'-0" | 10'-7" | 10'-7" | +0.0 mm | PASS |  |
| room area | balcony | floor area (sq ft) | 124.22 sq ft | 124.22 sq ft | -0.000 | PASS |  |
| beam | B1 | underside above floor | 7'-11" | 7'-11" | +0.0 mm | PASS |  |
| beam | B2 | underside above floor | 7'-11" | 7'-11" | +0.0 mm | PASS |  |
| beam | B3 | underside above floor | 7'-11" | 7'-11" | -0.0 mm | PASS |  |
| opening | D1 | width (door, wall alcove_S) | 3'-6" | 3'-6" | -0.0 mm | PASS |  |
| opening | D1 | offset from the wall start | 1'-2" | 1'-2" | -0.0 mm | PASS |  |
| opening | D1 | head (top) above floor | 7'-0" | 7'-0" | -0.0 mm | PASS |  |
| opening | D1 | sill above floor | 0" | 0" | +0.0 mm | PASS |  |
| opening | D2 | width (door, wall master_E) | 3'-6" | 3'-6" | -0.0 mm | PASS |  |
| opening | D2 | offset from the wall start | 2½" | 2½" | +0.0 mm | PASS |  |
| opening | D2 | head (top) above floor | 7'-0" | 7'-0" | -0.0 mm | PASS |  |
| opening | D2 | sill above floor | 0" | 0" | +0.0 mm | PASS |  |
| opening | D4 | width (door, wall kids_S) | 3'-4" | 3'-4" | -0.0 mm | PASS |  |
| opening | D4 | offset from the wall start | 1'-4" | 1'-4" | +0.0 mm | PASS |  |
| opening | D4 | head (top) above floor | 7'-0" | 7'-0" | -0.0 mm | PASS |  |
| opening | D4 | sill above floor | 0" | 0" | +0.0 mm | PASS |  |
| opening | D5 | width (door, wall ctoilet_E) | 3'-0" | 3'-0" | +0.0 mm | PASS |  |
| opening | D5 | offset from the wall start | 6" | 6" | -0.0 mm | PASS |  |
| opening | D5 | head (top) above floor | 7'-0" | 7'-0" | -0.0 mm | PASS |  |
| opening | D5 | sill above floor | 0" | 0" | +0.0 mm | PASS |  |
| opening | D6 | width (door, wall kids_S) | 3'-0" | 3'-0" | +0.0 mm | PASS |  |
| opening | D6 | offset from the wall start | 10'-5" | 10'-5" | -0.0 mm | PASS |  |
| opening | D6 | head (top) above floor | 7'-0" | 7'-0" | -0.0 mm | PASS |  |
| opening | D6 | sill above floor | 0" | 0" | +0.0 mm | PASS |  |
| opening | D7 | width (door, wall entry_E) | 3'-0" | 3'-0" | +0.0 mm | PASS |  |
| opening | D7 | offset from the wall start | 0" | -0" | -0.0 mm | PASS |  |
| opening | D7 | head (top) above floor | 7'-0" | 7'-0" | -0.0 mm | PASS |  |
| opening | D7 | sill above floor | 0" | 0" | +0.0 mm | PASS |  |
| opening | D8 | width (door, wall guest_E) | 3'-4" | 3'-4" | -0.0 mm | PASS |  |
| opening | D8 | offset from the wall start | 0" | 0" | +0.0 mm | PASS |  |
| opening | D8 | head (top) above floor | 7'-0" | 7'-0" | -0.0 mm | PASS |  |
| opening | D8 | sill above floor | 0" | 0" | +0.0 mm | PASS |  |
| opening | D9 | width (door, wall guest_S) | 3'-4" | 3'-4" | -0.0 mm | PASS |  |
| opening | D9 | offset from the wall start | 1'-5" | 1'-5" | +0.0 mm | PASS |  |
| opening | D9 | head (top) above floor | 7'-0" | 7'-0" | -0.0 mm | PASS |  |
| opening | D9 | sill above floor | 0" | 0" | +0.0 mm | PASS |  |
| opening | D10 | width (door, wall guest_S) | 3'-0" | 3'-0" | +0.0 mm | PASS |  |
| opening | D10 | offset from the wall start | 12'-1" | 12'-1" | -0.0 mm | PASS |  |
| opening | D10 | head (top) above floor | 7'-0" | 7'-0" | -0.0 mm | PASS |  |
| opening | D10 | sill above floor | 0" | 0" | +0.0 mm | PASS |  |
| opening | D11 | width (slider, wall balcony_S) | 8'-4" | 8'-4" | -0.0 mm | PASS |  |
| opening | D11 | offset from the wall start | 1'-1½" | 1'-1½" | +0.0 mm | PASS |  |
| opening | D11 | head (top) above floor | 7'-0" | 7'-0" | -0.0 mm | PASS |  |
| opening | D11 | sill above floor | 0" | 0" | +0.0 mm | PASS |  |
| opening | D12 | width (shutter, wall niche_E) | 8'-0" | 8'-0" | +0.0 mm | PASS |  |
| opening | D12 | offset from the wall start | 7" | 7" | -0.0 mm | PASS |  |
| opening | D12 | head (top) above floor | 7'-0" | 7'-0" | +0.0 mm | PASS |  |
| opening | D12 | sill above floor | 0" | 0" | +0.0 mm | PASS |  |
| opening | O2 | width (opening, wall kitchen_S) | 3'-4" | 3'-4" | +0.0 mm | PASS |  |
| opening | O2 | offset from the wall start | 4'-2" | 4'-2" | +0.0 mm | PASS |  |
| opening | O2 | head (top) above floor | 7'-0" | 7'-0" | -0.0 mm | PASS |  |
| opening | O2 | sill above floor | 0" | 0" | +0.0 mm | PASS |  |
| opening | A1 | width (arch, wall kitchen_N) | 9'-8" | 9'-8" | -0.0 mm | PASS |  |
| opening | A1 | offset from the wall start | 7'-5" | 7'-5" | +0.0 mm | PASS |  |
| opening | A1 | arch crown above floor | 9'-3" | 9'-3" | +0.0 mm | PASS |  |
| opening | A1 | sill above floor | 0" | 0" | +0.0 mm | PASS |  |
| opening | A2 | width (arch, wall corridor_S) | 4'-9" | 4'-9" | -0.0 mm | PASS |  |
| opening | A2 | offset from the wall start | 0" | 0" | +0.0 mm | PASS |  |
| opening | A2 | arch crown above floor | 9'-3" | 9'-3" | +0.0 mm | PASS |  |
| opening | A2 | sill above floor | 0" | 0" | +0.0 mm | PASS |  |
| opening | W1 | width (window, wall guest_N) | 8'-0" | 8'-0" | +0.0 mm | PASS |  |
| opening | W1 | offset from the wall start | 3'-6½" | 3'-6½" | -0.0 mm | PASS |  |
| opening | W1 | head (top) above floor | 7'-0" | 7'-0" | -0.0 mm | PASS |  |
| opening | W1 | sill above floor | 3'-0" | 3'-0" | -0.0 mm | PASS |  |
| opening | W2 | width (window, wall W_master) | 5'-0" | 5'-0" | -0.0 mm | PASS |  |
| opening | W2 | offset from the wall start | 17'-9" | 17'-9" | -0.0 mm | PASS |  |
| opening | W2 | head (top) above floor | 7'-0" | 7'-0" | -0.0 mm | PASS |  |
| opening | W2 | sill above floor | 3'-0" | 3'-0" | -0.0 mm | PASS |  |
| opening | W3 | width (french, wall kids_W) | 6'-0" | 6'-0" | +0.0 mm | PASS |  |
| opening | W3 | offset from the wall start | 1'-0½" | 1'-0½" | -0.0 mm | PASS |  |
| opening | W3 | head (top) above floor | 7'-0" | 7'-0" | -0.0 mm | PASS |  |
| opening | W3 | sill above floor | 0" | 0" | +0.0 mm | PASS |  |
| opening | W4 | width (window, wall E) | 3'-4" | 3'-4" | -0.0 mm | PASS |  |
| opening | W4 | offset from the wall start | 2'-7" | 2'-7" | -0.0 mm | PASS |  |
| opening | W4 | head (top) above floor | 7'-0" | 7'-0" | -0.0 mm | PASS |  |
| opening | W4 | sill above floor | 3'-0" | 3'-0" | -0.0 mm | PASS |  |
| opening | W5 | width (window, wall E) | 4'-0" | 4'-0" | -0.0 mm | PASS |  |
| opening | W5 | offset from the wall start | 17'-6" | 17'-6" | -0.0 mm | PASS |  |
| opening | W5 | head (top) above floor | 7'-0" | 7'-0" | -0.0 mm | PASS |  |
| opening | W5 | sill above floor | 3'-6" | 3'-6" | -0.0 mm | PASS |  |
| opening | W6 | width (window, wall E) | 6'-0" | 6'-0" | +0.0 mm | PASS |  |
| opening | W6 | offset from the wall start | 33'-7½" | 33'-7½" | -0.0 mm | PASS |  |
| opening | W6 | head (top) above floor | 7'-0" | 7'-0" | -0.0 mm | PASS |  |
| opening | W6 | sill above floor | 3'-0" | 3'-0" | -0.0 mm | PASS |  |
| opening | V1 | width (vent, wall W_master) | 2'-0" | 2'-0" | -0.0 mm | PASS |  |
| opening | V1 | offset from the wall start | 1'-9" | 1'-9" | +0.0 mm | PASS |  |
| opening | V1 | head (top) above floor | 7'-6" | 7'-6" | +0.0 mm | PASS |  |
| opening | V1 | sill above floor | 6'-0" | 6'-0" | -0.0 mm | PASS |  |
| opening | V2 | width (vent, wall alcove_W) | 2'-0" | 2'-0" | +0.0 mm | PASS |  |
| opening | V2 | offset from the wall start | 1'-0" | 1'-0" | -0.0 mm | PASS |  |
| opening | V2 | head (top) above floor | 7'-6" | 7'-6" | +0.0 mm | PASS |  |
| opening | V2 | sill above floor | 6'-0" | 6'-0" | -0.0 mm | PASS |  |
| opening | V3 | width (vent, wall guest_W) | 2'-0" | 2'-0" | +0.0 mm | PASS |  |
| opening | V3 | offset from the wall start | 7" | 7" | -0.0 mm | PASS |  |
| opening | V3 | head (top) above floor | 7'-6" | 7'-6" | +0.0 mm | PASS |  |
| opening | V3 | sill above floor | 6'-0" | 6'-0" | -0.0 mm | PASS |  |
| door | D1 | hinge axis vertical (angle from Z, deg) | 0.000 | 0.000 | +0.000 | PASS |  |
| door | D1 | hinge axis from the end jamb (within lining + gap) | 0" | 1⅜" | +34.9 mm | PASS | allowed 1½" |
| door | D1 | swings into master | - | - | +0.000 | PASS | open leaf lands in master |
| door | D2 | hinge axis vertical (angle from Z, deg) | 0.000 | 0.000 | +0.000 | PASS |  |
| door | D2 | hinge axis from the start jamb (within lining + gap) | 0" | 1⅜" | +34.9 mm | PASS | allowed 1½" |
| door | D2 | swings into closet | - | - | +0.000 | PASS | open leaf lands in closet |
| door | D4 | hinge axis vertical (angle from Z, deg) | 0.000 | 0.000 | +0.000 | PASS |  |
| door | D4 | hinge axis from the start jamb (within lining + gap) | 0" | 1⅜" | +34.9 mm | PASS | allowed 1½" |
| door | D4 | swings into kids | - | - | +0.000 | PASS | open leaf lands in kids |
| door | D5 | hinge axis vertical (angle from Z, deg) | 0.000 | 0.000 | +0.000 | PASS |  |
| door | D5 | hinge axis from the end jamb (within lining + gap) | 0" | 1⅜" | +34.9 mm | PASS | allowed 1½" |
| door | D5 | swings into ctoilet | - | - | +0.000 | PASS | open leaf lands in ctoilet |
| door | D6 | hinge axis vertical (angle from Z, deg) | 0.000 | 0.000 | +0.000 | PASS |  |
| door | D6 | hinge axis from the end jamb (within lining + gap) | 0" | 1⅜" | +34.9 mm | PASS | allowed 1½" |
| door | D6 | swings into ctoilet | - | - | +0.000 | PASS | open leaf lands in ctoilet |
| door | D7 | hinge axis vertical (angle from Z, deg) | 0.000 | 0.000 | +0.000 | PASS |  |
| door | D7 | hinge axis from the start jamb (within lining + gap) | 0" | 1⅜" | +34.9 mm | PASS | allowed 1½" |
| door | D7 | swings into living | - | - | +0.000 | PASS | open leaf lands in living |
| door | D8 | hinge axis vertical (angle from Z, deg) | 0.000 | 0.000 | +0.000 | PASS |  |
| door | D8 | hinge axis from the start jamb (within lining + gap) | 0" | 1⅜" | +34.9 mm | PASS | allowed 1½" |
| door | D8 | swings into gaming | - | - | +0.000 | PASS | open leaf lands in gaming |
| door | D9 | hinge axis vertical (angle from Z, deg) | 0.000 | 0.000 | +0.000 | PASS |  |
| door | D9 | hinge axis from the start jamb (within lining + gap) | 0" | 1⅜" | +34.9 mm | PASS | allowed 1½" |
| door | D9 | swings into guest | - | - | +0.000 | PASS | open leaf lands in guest |
| door | D10 | hinge axis vertical (angle from Z, deg) | 0.000 | 0.000 | +0.000 | PASS |  |
| door | D10 | hinge axis from the end jamb (within lining + gap) | 0" | 1⅜" | +34.9 mm | PASS | allowed 1½" |
| door | D10 | swings into gtoilet | - | - | +0.000 | PASS | open leaf lands in gtoilet |
| wall | S | thickness (outer) | 9" | 9" | +0.0 mm | PASS |  |
| wall | W_master | thickness (outer) | 9" | 9" | -0.0 mm | PASS |  |
| wall | alcove_S | thickness (outer) | 9" | 9" | +0.0 mm | PASS |  |
| wall | alcove_W | thickness (outer) | 9" | 9" | +0.0 mm | PASS |  |
| wall | kids_S | thickness (inner) | 9" | 9" | +0.0 mm | PASS |  |
| wall | kids_W | thickness (outer) | 9" | 9" | -0.0 mm | PASS |  |
| wall | kids_N | thickness (inner) | 9" | 9" | -0.0 mm | PASS |  |
| wall | stair_W | thickness (partition) | 4½" | 4½" | -0.0 mm | PASS |  |
| wall | stair_N | thickness (inner) | 9" | 9" | -0.0 mm | PASS |  |
| wall | guest_W | thickness (outer) | 9" | 9" | -0.0 mm | PASS |  |
| wall | guest_N | thickness (outer) | 9" | 9" | -0.0 mm | PASS |  |
| wall | guest_E | thickness (inner) | 9" | 9" | +0.0 mm | PASS |  |
| wall | gaming_S | thickness (inner) | 9" | 9" | +0.0 mm | PASS |  |
| wall | balcony_S | thickness (inner) | 9" | 9" | -0.0 mm | PASS |  |
| wall | E | thickness (outer) | 9" | 9" | +0.0 mm | PASS |  |
| wall | mtoilet_N | thickness (partition) | 4½" | 4½" | -0.0 mm | PASS |  |
| wall | mtoilet_E | thickness (partition) | 4½" | 4½" | +0.0 mm | PASS |  |
| wall | master_E | thickness (special) | 11" | 11" | +0.0 mm | PASS |  |
| wall | closet_N | thickness (partition) | 4½" | 4½" | -0.0 mm | PASS |  |
| wall | closet_E | thickness (partition) | 4½" | 4½" | +0.0 mm | PASS |  |
| wall | kitchen_S | thickness (inner) | 9" | 9" | +0.0 mm | PASS |  |
| wall | kitchen_N | thickness (inner) | 9" | 9" | +0.0 mm | PASS |  |
| wall | ctoilet_E | thickness (partition) | 4½" | 4½" | -0.0 mm | PASS |  |
| wall | kids_E | thickness (inner) | 9" | 9" | +0.0 mm | PASS |  |
| wall | entry_E | thickness (inner) | 9" | 9" | +0.0 mm | PASS |  |
| wall | niche_E | thickness (inner) | 9" | 9" | +0.0 mm | PASS |  |
| wall | guest_S | thickness (inner) | 9" | 9" | -0.0 mm | PASS |  |
| wall | gtoilet_E | thickness (partition) | 4½" | 4½" | -0.0 mm | PASS |  |
| shell | entry | room closed (perimeter rays stop at the edge or leave by an opening) | 80 | 80 | +0.000 | PASS |  |
| shell | living | room closed (perimeter rays stop at the edge or leave by an opening) | 146 | 146 | +0.000 | PASS |  |
| shell | lobby | room closed (perimeter rays stop at the edge or leave by an opening) | 36 | 36 | +0.000 | PASS |  |
| shell | kitchen | room closed (perimeter rays stop at the edge or leave by an opening) | 114 | 114 | +0.000 | PASS |  |
| shell | utility | room closed (perimeter rays stop at the edge or leave by an opening) | 72 | 72 | +0.000 | PASS |  |
| shell | closet | room closed (perimeter rays stop at the edge or leave by an opening) | 78 | 78 | +0.000 | PASS |  |
| shell | mtoilet | room closed (perimeter rays stop at the edge or leave by an opening) | 66 | 66 | +0.000 | PASS |  |
| shell | master | room closed (perimeter rays stop at the edge or leave by an opening) | 116 | 116 | +0.000 | PASS |  |
| shell | ctoilet | room closed (perimeter rays stop at the edge or leave by an opening) | 48 | 48 | +0.000 | PASS |  |
| shell | kids | room closed (perimeter rays stop at the edge or leave by an opening) | 88 | 88 | +0.000 | PASS |  |
| shell | corridor | room closed (perimeter rays stop at the edge or leave by an opening) | 76 | 76 | +0.000 | PASS |  |
| shell | niche | room closed (perimeter rays stop at the edge or leave by an opening) | 52 | 52 | +0.000 | PASS |  |
| shell | gtoilet | room closed (perimeter rays stop at the edge or leave by an opening) | 52 | 52 | +0.000 | PASS |  |
| shell | guest | room closed (perimeter rays stop at the edge or leave by an opening) | 108 | 108 | +0.000 | PASS |  |
| shell | gaming | room closed (perimeter rays stop at the edge or leave by an opening) | 116 | 116 | +0.000 | PASS |  |
| shell | balcony | room closed (perimeter rays stop at the edge or leave by an opening) | 43 | 43 | +0.000 | PASS |  |
| shell | all walls | pairs of walls overlapping beyond corner joints | 0 | 0 | +0.000 | PASS |  |
| shell | WALL_S | closed mesh, normals outward (signed volume > 0) | 0 | 0 | +0.000 | PASS | non-manifold edges 0, signed volume 7.094 m3 |
| shell | WALL_W_master | closed mesh, normals outward (signed volume > 0) | 0 | 0 | +0.000 | PASS | non-manifold edges 0, signed volume 5.426 m3 |
| shell | WALL_alcove_S | closed mesh, normals outward (signed volume > 0) | 0 | 0 | +0.000 | PASS | non-manifold edges 0, signed volume 2.823 m3 |
| shell | WALL_alcove_W | closed mesh, normals outward (signed volume > 0) | 0 | 0 | +0.000 | PASS | non-manifold edges 0, signed volume 0.857 m3 |
| shell | WALL_kids_S | closed mesh, normals outward (signed volume > 0) | 0 | 0 | +0.000 | PASS | non-manifold edges 0, signed volume 2.645 m3 |
| shell | WALL_kids_W | closed mesh, normals outward (signed volume > 0) | 0 | 0 | +0.000 | PASS | non-manifold edges 0, signed volume 1.547 m3 |
| shell | WALL_kids_N | closed mesh, normals outward (signed volume > 0) | 0 | 0 | +0.000 | PASS | non-manifold edges 0, signed volume 3.259 m3 |
| shell | WALL_stair_W | closed mesh, normals outward (signed volume > 0) | 0 | 0 | +0.000 | PASS | non-manifold edges 0, signed volume 0.935 m3 |
| shell | WALL_stair_N | closed mesh, normals outward (signed volume > 0) | 0 | 0 | +0.000 | PASS | non-manifold edges 0, signed volume 3.221 m3 |
| shell | WALL_guest_W | closed mesh, normals outward (signed volume > 0) | 0 | 0 | +0.000 | PASS | non-manifold edges 0, signed volume 5.401 m3 |
| shell | WALL_guest_N | closed mesh, normals outward (signed volume > 0) | 0 | 0 | +0.000 | PASS | non-manifold edges 0, signed volume 2.791 m3 |
| shell | WALL_guest_E | closed mesh, normals outward (signed volume > 0) | 0 | 0 | +0.000 | PASS | non-manifold edges 0, signed volume 6.205 m3 |
| shell | WALL_gaming_S | closed mesh, normals outward (signed volume > 0) | 0 | 0 | +0.000 | PASS | non-manifold edges 0, signed volume 2.608 m3 |
| shell | WALL_balcony_S | closed mesh, normals outward (signed volume > 0) | 0 | 0 | +0.000 | PASS | non-manifold edges 0, signed volume 1.122 m3 |
| shell | WALL_E | closed mesh, normals outward (signed volume > 0) | 0 | 0 | +0.000 | PASS | non-manifold edges 0, signed volume 16.760 m3 |
| shell | WALL_mtoilet_N | closed mesh, normals outward (signed volume > 0) | 0 | 0 | +0.000 | PASS | non-manifold edges 0, signed volume 1.304 m3 |
| shell | WALL_mtoilet_E | closed mesh, normals outward (signed volume > 0) | 0 | 0 | +0.000 | PASS | non-manifold edges 0, signed volume 0.297 m3 |
| shell | WALL_C1 | closed mesh, normals outward (signed volume > 0) | 0 | 0 | +0.000 | PASS | non-manifold edges 0, signed volume 0.258 m3 |
| shell | WALL_master_E | closed mesh, normals outward (signed volume > 0) | 0 | 0 | +0.000 | PASS | non-manifold edges 0, signed volume 4.634 m3 |
| shell | WALL_closet_N | closed mesh, normals outward (signed volume > 0) | 0 | 0 | +0.000 | PASS | non-manifold edges 0, signed volume 1.059 m3 |
| shell | WALL_closet_E | closed mesh, normals outward (signed volume > 0) | 0 | 0 | +0.000 | PASS | non-manifold edges 0, signed volume 1.356 m3 |
| shell | WALL_kitchen_S | closed mesh, normals outward (signed volume > 0) | 0 | 0 | +0.000 | PASS | non-manifold edges 0, signed volume 1.201 m3 |
| shell | WALL_kitchen_N | closed mesh, normals outward (signed volume > 0) | 0 | 0 | +0.000 | PASS | non-manifold edges 0, signed volume 2.035 m3 |
| shell | WALL_ctoilet_E | closed mesh, normals outward (signed volume > 0) | 0 | 0 | +0.000 | PASS | non-manifold edges 0, signed volume 0.224 m3 |
| shell | WALL_kids_E | closed mesh, normals outward (signed volume > 0) | 0 | 0 | +0.000 | PASS | non-manifold edges 0, signed volume 2.492 m3 |
| shell | WALL_entry_E | closed mesh, normals outward (signed volume > 0) | 0 | 0 | +0.000 | PASS | non-manifold edges 0, signed volume 1.397 m3 |
| shell | WALL_niche_E | closed mesh, normals outward (signed volume > 0) | 0 | 0 | +0.000 | PASS | non-manifold edges 0, signed volume 0.945 m3 |
| shell | WALL_guest_S | closed mesh, normals outward (signed volume > 0) | 0 | 0 | +0.000 | PASS | non-manifold edges 0, signed volume 2.473 m3 |
| shell | WALL_gtoilet_E | closed mesh, normals outward (signed volume > 0) | 0 | 0 | +0.000 | PASS | non-manifold edges 0, signed volume 1.102 m3 |
| shell | WALL_corridor_S | closed mesh, normals outward (signed volume > 0) | 0 | 0 | +0.000 | PASS | non-manifold edges 0, signed volume 0.169 m3 |
| shell | BEAM_B1 | closed mesh, normals outward (signed volume > 0) | 0 | 0 | +0.000 | PASS | non-manifold edges 0, signed volume 0.180 m3 |
| shell | BEAM_B2 | closed mesh, normals outward (signed volume > 0) | 0 | 0 | +0.000 | PASS | non-manifold edges 0, signed volume 0.498 m3 |
| shell | BEAM_B3 | closed mesh, normals outward (signed volume > 0) | 0 | 0 | +0.000 | PASS | non-manifold edges 0, signed volume 0.406 m3 |
| shell | envelope | objects outside the building envelope (exterior collection excluded) | 0 | 0 | +0.000 | PASS |  |
