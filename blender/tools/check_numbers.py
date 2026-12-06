"""Numbers check: measure the BUILT model (out/blend/house.blend) and compare it with dimensions.toml.

    ./blender/run.sh blender/tools/check_numbers.py

Every number in the report is measured from the model by ray casts against the
shell (walls, beams, ceilings), never read back from the TOML:
  - room clear sizes: wall face to wall face along X and Y, at 1'-0", 3'-0" and
    6'-0", at 3 stations across the room; floor area from the floor mesh; ceiling
    height by a ray up from the room;
  - openings: width, sill, head, offset from the wall start; door leaves: hinge
    axis vertical and on the jamb, swing into the room the plan says;
  - shell: wall thickness, every room closed (perimeter rays), wall overlaps
    beyond corner joints, closed meshes with outward normals, nothing outside
    the building envelope.
Tolerance ±1/8" (3 mm). Writes out/checks/numbers_check.md and .csv and exits
non-zero if a difference is left that is not explained below (EXPLAINED).
"""
from __future__ import annotations

import csv
import math
import pathlib
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "lib"))

import bmesh  # noqa: E402
import bpy  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

import common  # noqa: E402
import dims  # noqa: E402

TOL = dims.L("⅛\"") + 1e-6
HEIGHTS = ("1'-0\"", "3'-0\"", "6'-0\"")
STATIONS = (0.25, 0.5, 0.75)
OUT = common.ROOT / "out" / "checks"

# Differences that are on purpose. Key: (check, item). Filled only after a difference was looked at.
EXPLAINED: dict[tuple[str, str], str] = {
    ("ceiling height", "entry"): "on purpose: the entry is the stair hall, open up the flight to the closed door above D7 "
                                 "(docs/ASSUMPTIONS.md: the stair ends at a closed door), so it has no flat ceiling to measure.",
}


def fi(m: float | None) -> str:
    if m is None:
        return "-"
    s = "-" if m < 0 else ""
    return s + dims.fmt(abs(m), 16)


def mm(m: float) -> str:
    return f"{m * 1000:+.1f} mm"


class Report:
    def __init__(self):
        self.rows = []

    def add(self, section, item, what, expected, measured, status=None, note="", unit="len"):
        if status is None:
            status = "PASS" if abs(measured - expected) <= TOL else "FAIL"
        diff = None if measured is None or expected is None else measured - expected
        if status == "FAIL" and (section, item) in EXPLAINED:
            status, note = "EXPLAINED", EXPLAINED[(section, item)]
        self.rows.append(dict(section=section, item=item, what=what, unit=unit, expected=expected,
                              measured=measured, diff=diff, status=status, note=note))


def bvh_of(objs):
    verts, polys = [], []
    dg = bpy.context.evaluated_depsgraph_get()
    for o in objs:
        if o.type != "MESH":
            continue
        ev = o.evaluated_get(dg)
        me = ev.to_mesh()
        mw = o.matrix_world
        base = len(verts)
        verts += [mw @ v.co for v in me.vertices]
        polys += [[base + i for i in p.vertices] for p in me.polygons]
        ev.to_mesh_clear()
    return BVHTree.FromPolygons(verts, polys, epsilon=0.0) if polys else None


def cast(bvh, o, d, far=50.0):
    loc, _n, _i, dist = bvh.ray_cast(Vector(o), Vector(d).normalized(), far)
    return dist


def intervals(poly, axis, c):
    """Intersections of the line {other axis = c} with the polygon, as sorted (a, b) intervals along `axis`."""
    i, j = (0, 1) if axis == "x" else (1, 0)
    xs = []
    n = len(poly)
    for k in range(n):
        p, q = poly[k], poly[(k + 1) % n]
        if (p[j] > c) != (q[j] > c):
            xs.append(p[i] + (c - p[j]) * (q[i] - p[i]) / (q[j] - p[j]))
    xs.sort()
    return [(xs[k], xs[k + 1]) for k in range(0, len(xs) - 1, 2)]


def P(axis, a, c, z):
    return (a, c, z) if axis == "x" else (c, a, z)


def opening_at(D, x, y, z, pad=0.02):
    """The TOML opening whose void contains (x, y, z) (pad m around the wall), if any."""
    for o in D.openings:
        w = o.wall
        r = w.rect
        if not dims.in_rect(x, y, r, pad):
            continue
        a = x if w.axis == "x" else y
        lo, hi = sorted((o.a0, o.a1))
        if lo - pad <= a <= hi + pad and o.sill - pad <= z <= o.head + pad:
            return o
    return None


def mtoilet_gap(D, x, y, pad=0.05):
    """The master-toilet entrance is a gap between two walls, not a TOML opening (see the [[opening]] notes)."""
    return D.wall_at(x, y) is None


def boundary_reason(D, x, y, z, out_dir):
    """Why a ray from inside may not stop at the room's polygon edge at (x, y, z)."""
    ox, oy = x + out_dir[0] * 0.05, y + out_dir[1] * 0.05
    o = opening_at(D, ox, oy, z)
    if o:
        return f"opening {o.id}"
    if D.wall_at(ox, oy) is None:
        return "open edge (no wall on the plan here)"
    return ""


# ----------------------------------------------------------------- checks
def rooms(D, R, walls_bvh, ceil_bvh):
    for rm in D.rooms:
        x0, y0, x1, y1 = rm.bbox
        for axis, (c0, c1) in (("x", (y0, y1)), ("y", (x0, x1))):
            for f in STATIONS:
                c = c0 + (c1 - c0) * f
                ivs = intervals(rm.polygon, axis, c)
                if not ivs:
                    continue
                a, b = max(ivs, key=lambda t: t[1] - t[0])
                for hs in HEIGHTS:
                    z = dims.L(hs)
                    if rm.outdoor and z > D.levels.balcony_railing_height:
                        continue
                    m = (a + b) / 2
                    dp = cast(walls_bvh, P(axis, m, c, z), P(axis, 1, 0, 0))
                    dn = cast(walls_bvh, P(axis, m, c, z), P(axis, -1, 0, 0))
                    exp = b - a
                    what = f"clear {'N-S (x)' if axis == 'x' else 'E-W (y)'} at {'y' if axis == 'x' else 'x'} = {fi(c)}, z = {hs}"
                    meas = (dp or 0) + (dn or 0) if dp and dn else None
                    if meas is not None and abs(meas - exp) <= TOL:
                        R.add("room size", rm.id, what, exp, meas)
                        continue
                    why = []
                    for d, end, sgn in ((dp, b, 1), (dn, a, -1)):
                        if d is None or abs(d - abs(end - m)) > TOL:
                            px, py, _ = P(axis, end, c, z)
                            why.append(boundary_reason(D, px, py, z, P(axis, sgn, 0, 0)[:2]))
                    if why and all(why):
                        R.add("room size", rm.id, what, exp, meas if meas is not None else 0.0, "SKIP",
                              "ray leaves the room through " + " and ".join(why))
                    else:
                        R.add("room size", rm.id, what, exp, meas if meas is not None else 0.0)
        # floor area from the floor mesh (upward faces at the floor top)
        fl = bpy.data.objects.get(f"FLOOR_{rm.id}")
        if fl:
            me = fl.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
            mw = fl.matrix_world
            ztop = max((mw @ v.co).z for v in me.vertices)
            area = 0.0
            for p in me.polygons:
                n = (mw.to_3x3() @ p.normal).normalized()
                if n.z > 0.99 and abs((mw @ p.center).z - ztop) < 1e-4:
                    area += p.area * abs(mw.determinant()) ** (2 / 3)
            fl.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh_clear()
            sqft = 0.3048 ** 2
            R.add("room area", rm.id, "floor area (sq ft)", rm.area / sqft, area / sqft,
                  "PASS" if abs(area - rm.area) <= TOL * (sum(map(abs, (x1 - x0, y1 - y0)))) else "FAIL", unit="sqft")
        # ceiling height at the room's most open point
        if not rm.outdoor:
            ivs = intervals(rm.polygon, "x", (y0 + y1) / 2)
            a, b = max(ivs, key=lambda t: t[1] - t[0])
            px, py = (a + b) / 2, (y0 + y1) / 2
            beam_over = any(dims.in_rect(px, py, bm.rect, 0.05) for bm in D.beams)
            if beam_over:
                ivs = intervals(rm.polygon, "y", px)
                a, b = max(ivs, key=lambda t: t[1] - t[0])
                py = a + (b - a) * 0.2
            h = cast(ceil_bvh, (px, py, 1.0), (0, 0, 1))
            R.add("ceiling height", rm.id, f"floor to ceiling at ({fi(px)}, {fi(py)})", rm.ceiling,
                  (h or -1.0) + 1.0)


def beams(D, R, ceil_bvh):
    for bm in D.beams:
        x0, y0, x1, y1 = bm.rect
        h = cast(ceil_bvh, ((x0 + x1) / 2, (y0 + y1) / 2, 1.0), (0, 0, 1))
        R.add("beam", bm.id, "underside above floor", D.levels.beam_underside, (h or -1.0) + 1.0)


def openings(D, R, walls_bvh):
    for o in D.openings:
        w = o.wall
        ax = w.axis
        c = w.start[1] if ax == "x" else w.start[0]
        lo, hi = sorted((o.a0, o.a1))
        mid = (lo + hi) / 2
        zm = (o.sill + o.head) / 2 if o.kind != "arch" else D.levels.door_head / 2
        org = P(ax, mid, c, zm)
        # two rays a quarter-thickness either side of the centre line: a jamb can be a thinner wall's end face
        # (O2's north jamb is the 4½" closet partition, flush with the 9" wall's centre line)
        def along(sgn):
            ds = [cast(walls_bvh, P(ax, mid, c + k * w.thickness / 4, zm), P(ax, sgn, 0, 0), o.width) for k in (-1, 1)]
            ds = [d for d in ds if d is not None]
            return min(ds) if ds else None
        dp, dn = along(1), along(-1)
        if dp is None or dn is None:
            R.add("opening", o.id, "width", o.width, 0.0, "FAIL", "jamb not found by a ray along the wall")
            continue
        R.add("opening", o.id, f"width ({o.kind}, wall {w.id})", o.width, dp + dn)
        start = w.start[0] if ax == "x" else w.start[1]
        sgn = 1 if (w.end[0] - w.start[0] if ax == "x" else w.end[1] - w.start[1]) >= 0 else -1
        near = mid - dn if sgn > 0 else mid + dp
        R.add("opening", o.id, "offset from the wall start", o.offset, (near - start) * sgn)
        up = cast(walls_bvh, org, (0, 0, 1), 5.0)
        R.add("opening", o.id, "head (top) above floor" if o.kind != "arch" else "arch crown above floor",
              o.head, zm + up if up is not None else 0.0)
        dn_ = cast(walls_bvh, org, (0, 0, -1), 5.0)
        sill = zm - dn_ if dn_ is not None else 0.0
        R.add("opening", o.id, "sill above floor", o.sill, max(sill, 0.0) if o.sill == 0 else sill)


def doors(D, R):
    jt, gap = D.doors.jamb_thickness, D.doors.leaf_gap
    for o in D.openings:
        leaf = bpy.data.objects.get(f"DOOR_{o.id}")
        if not leaf or "hinge_axis" not in leaf.keys():
            continue
        mw = leaf.matrix_world
        ax_w = (mw.to_3x3() @ Vector(leaf["hinge_axis"])).normalized()
        R.add("door", o.id, "hinge axis vertical (angle from Z, deg)", 0.0, math.degrees(ax_w.angle(Vector((0, 0, 1)))),
              "PASS" if ax_w.angle(Vector((0, 0, 1))) < math.radians(0.1) else "FAIL", unit="deg")
        w = o.wall
        a = mw.translation.x if w.axis == "x" else mw.translation.y
        jamb = o.a0 if getattr(o.raw, "hinge", "start") == "start" else o.a1
        lo, hi = sorted((o.a0, o.a1))
        inside = lo - TOL <= a <= hi + TOL
        d = abs(a - jamb)
        R.add("door", o.id, f"hinge axis from the {o.raw.hinge} jamb (within lining + gap)", 0.0, d,
              "PASS" if inside and d <= jt + 2 * gap + TOL else "FAIL", f"allowed {fi(jt + 2 * gap)}")
        # swing: rotate the leaf's centre by +swing_sign * 90 deg about the hinge, see which room it lands in
        me = leaf.data
        cen = sum((v.co for v in me.vertices), Vector()) / len(me.vertices)
        sgn = leaf.get("swing_sign", 1)
        rot = Matrix.Rotation(math.radians(90) * sgn, 4, "Z")
        p = mw @ (rot @ cen)
        rm = D.room_at(p.x, p.y)
        want = getattr(o.raw, "swings_into", None)
        R.add("door", o.id, f"swings into {want}", 0.0, 0.0, "PASS" if rm and rm.id == want else "FAIL",
              f"open leaf lands in {rm.id if rm else 'no room'}", unit="-")


def wall_thickness(D, R, walls_bvh):
    for w in D.walls:
        ax = w.axis
        c = w.start[1] if ax == "x" else w.start[0]
        lo, hi = sorted((w.start[0], w.end[0]) if ax == "x" else (w.start[1], w.end[1]))
        cuts = sorted((min(o.a0, o.a1), max(o.a0, o.a1)) for o in w.openings)
        free, cur = [], lo + w.thickness
        for a, b in cuts:
            if a > cur:
                free.append((cur, a))
            cur = max(cur, b)
        if hi - w.thickness > cur:
            free.append((cur, hi - w.thickness))
        if not free:
            continue
        a, b = max(free, key=lambda t: t[1] - t[0])
        m = (a + b) / 2
        best = None
        for z in (dims.L("3'-0\""), dims.L("1'-0\""), dims.L("6'-0\"")):
            off = w.thickness / 2 + 0.3
            d1 = cast(walls_bvh, P(ax, m, c - off, z), P(ax, 0, 1, 0)[:3] if ax == "x" else (1, 0, 0), 1.0)
            d2 = cast(walls_bvh, P(ax, m, c + off, z), (0, -1, 0) if ax == "x" else (-1, 0, 0), 1.0)
            if d1 is not None and d2 is not None:
                best = 2 * off - d1 - d2
                break
        if best is None:
            R.add("wall", w.id, "thickness", w.thickness, 0.0, "FAIL", "faces not found")
        else:
            R.add("wall", w.id, f"thickness ({w.cls})", w.thickness, best)


def closure(D, R, walls_bvh):
    """Rays from 6" inside each room edge outward: each must stop at the edge, or leave through an opening/open edge."""
    step, inset = dims.L("1'-0\""), dims.L("6\"")
    for rm in D.rooms:
        poly = rm.polygon
        n = len(poly)
        gaps, total, ok = [], 0, 0
        area2 = sum(poly[k][0] * poly[(k + 1) % n][1] - poly[(k + 1) % n][0] * poly[k][1] for k in range(n))
        ccw = area2 > 0
        for k in range(n):
            (ax_, ay_), (bx, by) = poly[k], poly[(k + 1) % n]
            L = math.dist((ax_, ay_), (bx, by))
            if L < 2 * inset:
                continue
            tx, ty = (bx - ax_) / L, (by - ay_) / L
            nx, ny = (ty, -tx) if ccw else (-ty, tx)            # outward normal
            m = int((L - 2 * inset) // step) + 1
            for s in range(m):
                t = inset + (L - 2 * inset) * (s / max(m - 1, 1))
                ex, ey = ax_ + tx * t, ay_ + ty * t
                for z in (dims.L("3'-0\""), dims.L("8'-6\"")):
                    if rm.outdoor and z > D.levels.balcony_railing_height:
                        continue
                    total += 1
                    d = cast(walls_bvh, (ex - nx * inset, ey - ny * inset, z), (nx, ny, 0), inset * 3)
                    if d is not None and abs(d - inset) <= TOL:
                        ok += 1
                        continue
                    why = boundary_reason(D, ex, ey, z, (nx, ny))
                    if why:
                        ok += 1
                        continue
                    gaps.append(f"({fi(ex)}, {fi(ey)}, z {fi(z)}): " + ("no wall" if d is None else f"wall at {fi(d - inset)} from the edge"))
        R.add("shell", rm.id, "room closed (perimeter rays stop at the edge or leave by an opening)", float(total),
              float(ok), "PASS" if not gaps else "FAIL", "; ".join(gaps[:4]) + (f" (+{len(gaps) - 4} more)" if len(gaps) > 4 else ""),
              unit="count")


def overlaps(D, R):
    for i, a in enumerate(D.walls):
        for b in D.walls[i + 1:]:
            ra, rb = a.rect, b.rect
            w = min(ra[2], rb[2]) - max(ra[0], rb[0])
            h = min(ra[3], rb[3]) - max(ra[1], rb[1])
            if w <= TOL or h <= TOL:
                continue
            joint = max(a.thickness, b.thickness) + TOL
            bad = (w > joint and h > joint) or (a.axis == b.axis)
            if bad:
                R.add("shell", f"{a.id}/{b.id}", "wall overlap beyond a corner joint", 0.0, w * h, "FAIL",
                      f"overlap {fi(w)} x {fi(h)}", unit="m2")
    R.add("shell", "all walls", "pairs of walls overlapping beyond corner joints", 0.0,
          float(sum(1 for r in R.rows if r["what"].startswith("wall overlap"))), unit="count")


def meshes(D, R):
    shell = bpy.data.collections["SHELL"].all_objects
    for o in shell:
        if o.type != "MESH":
            continue
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bm.transform(o.matrix_world)
        nm = sum(1 for e in bm.edges if not e.is_manifold)
        vol = bm.calc_volume(signed=True)
        bm.free()
        R.add("shell", o.name, "closed mesh, normals outward (signed volume > 0)", 0.0, float(nm),
              "PASS" if nm == 0 and vol > 0 else "FAIL", f"non-manifold edges {nm}, signed volume {vol:.3f} m3", unit="count")


def envelope(D, R):
    outer = [w for w in D.walls if w.cls == "outer"]
    xs = [v for w in outer for v in (w.rect[0], w.rect[2])] + [p[0] for rm in D.rooms for p in rm.polygon]
    ys = [v for w in outer for v in (w.rect[1], w.rect[3])] + [p[1] for rm in D.rooms for p in rm.polygon]
    pad = dims.L("1'-0\"")                      # sunshades, sills and the Juliet railing stand proud of the walls
    box = (min(xs) - pad, min(ys) - pad, max(xs) + pad, max(ys) + pad)
    skip = set(bpy.data.collections["EXTERIOR"].all_objects)
    out = []
    for o in bpy.data.objects:
        if o.type != "MESH" or o in skip:
            continue
        cs = [o.matrix_world @ Vector(c) for c in o.bound_box]
        if (min(c.x for c in cs) < box[0] or max(c.x for c in cs) > box[2] or min(c.y for c in cs) < box[1]
                or max(c.y for c in cs) > box[3]):
            out.append(o.name)
    R.add("shell", "envelope", "objects outside the building envelope (exterior collection excluded)", 0.0, float(len(out)),
          "PASS" if not out else "FAIL", ", ".join(out[:8]), unit="count")


# ----------------------------------------------------------------- report
def write(D, R, sha):
    OUT.mkdir(parents=True, exist_ok=True)
    rows = R.rows
    with open(OUT / "numbers_check.csv", "w", newline="") as f:
        cw = csv.writer(f)
        cw.writerow(["section", "item", "check", "expected", "measured", "diff", "status", "note"])
        for r in rows:
            val = (lambda v: "" if v is None else (fi(v) if r["unit"] == "len" else f"{v:.3f}"))
            cw.writerow([r["section"], r["item"], r["what"], val(r["expected"]), val(r["measured"]),
                         "" if r["diff"] is None else (mm(r["diff"]) if r["unit"] == "len" else f"{r['diff']:+.3f}"),
                         r["status"], r["note"]])
    fails = [r for r in rows if r["status"] == "FAIL"]
    expl = [r for r in rows if r["status"] == "EXPLAINED"]
    counts = {s: sum(1 for r in rows if r["status"] == s) for s in ("PASS", "FAIL", "EXPLAINED", "SKIP")}
    L_ = [f"# Numbers check: model vs dimensions.toml", "",
          f"Measured from `out/blend/house.blend` (git {sha}) by `blender/tools/check_numbers.py`. Tolerance ±1/8\" (3 mm).", "",
          f"**{len(rows)} checks: {counts['PASS']} pass, {counts['FAIL']} fail, {counts['EXPLAINED']} explained, "
          f"{counts['SKIP']} skipped** (a ray that leaves the room through a door, arch or open edge measures nothing).", ""]
    L_ += ["## Differences", ""]
    if not fails and not expl:
        L_ += ["None. Every measured number matches dimensions.toml within 3 mm.", ""]
    for r in fails + expl:
        d = "" if r["diff"] is None else (mm(r["diff"]) if r["unit"] == "len" else f"{r['diff']:+.3f}")
        L_.append(f"- **{r['status']}** {r['section']} `{r['item']}`: {r['what']}: expected {fmtv(r, 'expected')}, "
                  f"measured {fmtv(r, 'measured')} ({d}). {r['note']}")
    L_ += ["", "## Plan labels that differ from the built size on purpose", "",
           "These are approved readings of the drawing (docs/ASSUMPTIONS.md); the model follows the approval, not the label.", ""]
    for lb in D.plan_labels:
        st = lb.get("status", "")
        if st.startswith(("overridden", "built")):
            L_.append(f"- `{lb['text']}` ({lb['measures']}): {st}")
    L_ += ["", "## Every check", "", "| section | item | check | expected | measured | diff | status | note |",
           "|---|---|---|---|---|---|---|---|"]
    for r in rows:
        d = "" if r["diff"] is None else (mm(r["diff"]) if r["unit"] == "len" else f"{r['diff']:+.3f}")
        L_.append(f"| {r['section']} | {r['item']} | {r['what']} | {fmtv(r, 'expected')} | {fmtv(r, 'measured')} | {d} | "
                  f"{r['status']} | {r['note'].replace('|', '/')} |")
    (OUT / "numbers_check.md").write_text("\n".join(L_) + "\n")
    print(f"CHECKS {len(rows)}: {counts}")
    for r in fails:
        print("FAIL", r["section"], r["item"], r["what"], fmtv(r, "expected"), fmtv(r, "measured"), r["note"])
    return len(fails)


def fmtv(r, k):
    v = r[k]
    if v is None:
        return "-"
    if r["unit"] == "len":
        return fi(v)
    if r["unit"] == "sqft":
        return f"{v:.2f} sq ft"
    if r["unit"] in ("count", "-"):
        return f"{v:.0f}" if r["unit"] == "count" else "-"
    return f"{v:.3f}"


def main():
    blend = common.ROOT / "out" / "blend" / "house.blend"
    bpy.ops.wm.open_mainfile(filepath=str(blend))
    D = dims.load()
    sha = subprocess.run(["git", "-C", str(common.ROOT), "rev-parse", "--short", "HEAD"], capture_output=True,
                         text=True).stdout.strip() or "unknown"
    walls = [o for o in bpy.data.collections["SHELL"].all_objects if o.name.startswith("WALL_")]
    ceil = [o for o in bpy.data.objects if o.name.startswith(("CEIL_", "BEAM_"))]
    walls_bvh, ceil_bvh = bvh_of(walls), bvh_of(ceil)
    R = Report()
    rooms(D, R, walls_bvh, ceil_bvh)
    beams(D, R, ceil_bvh)
    openings(D, R, walls_bvh)
    doors(D, R)
    wall_thickness(D, R, walls_bvh)
    closure(D, R, walls_bvh)
    overlaps(D, R)
    meshes(D, R)
    envelope(D, R)
    n = write(D, R, sha)
    sys.exit(1 if n else 0)


if __name__ == "__main__":
    main()
