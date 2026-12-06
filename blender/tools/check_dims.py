"""Closure checks for dimensions.toml, and a cross-check against web/plan.js.

    .venv/bin/python blender/tools/check_dims.py          # exits 1 on any failure

What it checks (and prints the numbers for):
  1. every [[chain]] adds up to its plan label AND matches the walls and rooms
     it crosses, run for run (each run within 1/8")
  2. every [[span]] (labels between beams/openings/walls) is exact
  3. rooms never overlap each other or a wall; walls never overlap each other
  4. no empty gap inside the building above 1/8"; every room is enclosed by
     walls (outdoor rooms only open on the edges they declare)
  5. openings sit inside their wall and do not overlap each other
  6. web/plan.js: every wall, opening, beam, room and door hinge, converted to
     this frame; differences above 1/2" must be listed in [crosscheck]
"""
from __future__ import annotations

import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "lib"))
import dims  # noqa: E402

D = dims.load()
fmt = dims.fmt
TOL = D.build.gap_tolerance
XTOL = D.build.crosscheck_tolerance
FAIL: list[str] = []
WARN: list[str] = []


def fail(msg):
    FAIL.append(msg)
    print("  FAIL", msg)


def ok(msg):
    print("  ok  ", msg)


# ---------------------------------------------------------------------------
# grid of cells from every coordinate that appears
# ---------------------------------------------------------------------------
xs, ys = set(), set()
for w in D.walls:
    x0, y0, x1, y1 = w.rect
    xs |= {x0, x1}
    ys |= {y0, y1}
for r in D.rooms:
    for x, y in r.polygon:
        xs.add(x)
        ys.add(y)
pad = 3.0
X = sorted({round(v, 6) for v in xs} | {min(xs) - pad, max(xs) + pad})
Y = sorted({round(v, 6) for v in ys} | {min(ys) - pad, max(ys) + pad})
NX, NY = len(X) - 1, len(Y) - 1


def classify(cx, cy):
    rooms = [r.id for r in D.rooms if r.contains(cx, cy)]
    walls = [w.id for w in D.walls if dims.in_rect(cx, cy, w.rect)]
    return rooms, walls


cells = {}
for i in range(NX):
    for j in range(NY):
        cx, cy = (X[i] + X[i + 1]) / 2, (Y[j] + Y[j + 1]) / 2
        cells[i, j] = classify(cx, cy)

# ---------------------------------------------------------------------------
print("\n[3] overlaps")
n_over = 0
for (i, j), (rooms, walls) in cells.items():
    area = (X[i + 1] - X[i]) * (Y[j + 1] - Y[j])
    where = f"at x {fmt(X[i])}..{fmt(X[i+1])}, y {fmt(Y[j])}..{fmt(Y[j+1])} ({area*10.7639:.2f} sq ft)"
    if len(rooms) > 1:
        fail(f"rooms overlap {rooms} {where}"); n_over += 1
    if rooms and walls:
        fail(f"room {rooms} overlaps wall {walls} {where}"); n_over += 1
    if len(walls) > 1:
        fail(f"walls overlap {walls} {where}"); n_over += 1
if not n_over:
    ok(f"{len(D.rooms)} rooms and {len(D.walls)} walls: no overlaps ({NX}x{NY} grid cells)")

# ---------------------------------------------------------------------------
print("\n[4] gaps and enclosure")
outside = set()
stack = [(0, 0)]
while stack:
    c = stack.pop()
    if c in outside or not (0 <= c[0] < NX and 0 <= c[1] < NY):
        continue
    rooms, walls = cells[c]
    if rooms or walls:
        continue
    outside.add(c)
    i, j = c
    stack += [(i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)]
n_gap = 0
for c, (rooms, walls) in cells.items():
    if not rooms and not walls and c not in outside:
        i, j = c
        w, h = X[i + 1] - X[i], Y[j + 1] - Y[j]
        msg = f"empty gap {fmt(w)} x {fmt(h)} at x {fmt(X[i])}, y {fmt(Y[j])}"
        if min(w, h) > TOL:
            fail(msg); n_gap += 1
        else:
            WARN.append(msg)
DIRS = {(1, 0): "N", (-1, 0): "S", (0, 1): "W", (0, -1): "E"}
open_len = {}
for (i, j), (rooms, walls) in cells.items():
    if not rooms:
        continue
    rm = D.room[rooms[0]]
    for (di, dj), d in DIRS.items():
        nb = (i + di, j + dj)
        if nb in outside:
            seg = (Y[j + 1] - Y[j]) if di else (X[i + 1] - X[i])
            if rm.outdoor and d in rm.open_edges:
                open_len[rm.id, d] = open_len.get((rm.id, d), 0) + seg
            else:
                fail(f"room {rm.id} is open to the outside on its {d} side for {fmt(seg)} at x {fmt(X[i])}, y {fmt(Y[j])}")
                n_gap += 1
if not n_gap:
    ok("no gaps above " + fmt(TOL) + "; every room enclosed by walls")
for (rid, d), v in sorted(open_len.items()):
    ok(f"{rid} open on its {d} edge for {fmt(v)} (declared open_edges: railing)")

# ---------------------------------------------------------------------------
print("\n[1] chains")


def runs_along(axis, at, a, b):
    """Runs of (name, length) met along the line between a and b."""
    out = []
    if axis == "x":
        j = next(k for k in range(NY) if Y[k] <= at < Y[k + 1])
        edges = X
        get = lambda i: cells[i, j]  # noqa: E731
    else:
        i0 = next(k for k in range(NX) if X[k] <= at < X[k + 1])
        edges = Y
        get = lambda j: cells[i0, j]  # noqa: E731
    for k in range(len(edges) - 1):
        lo, hi = max(edges[k], a), min(edges[k + 1], b)
        if hi - lo <= 1e-9:
            continue
        rooms, walls = get(k)
        name = rooms[0] if rooms else ("wall" if walls else "outside")
        if out and out[-1][0] == name:
            out[-1][1] += hi - lo
        else:
            out.append([name, hi - lo])
    return out


for ch in D.chains:
    parts = [(n, v) for n, v in ch.parts]
    s = sum(v for _, v in parts)
    chain_txt = " + ".join(fmt(v) for _, v in parts)
    if abs(s - ch.total) > TOL:
        fail(f"{ch.id}: parts add to {fmt(s)}, label says {fmt(ch.total)}  ({chain_txt})")
        continue
    runs = runs_along(ch.axis, ch.at, getattr(ch, "from"), getattr(ch, "from") + ch.total)
    bad = len(runs) != len(parts) or any(
        rn != pn or abs(rv - pv) > TOL for (rn, rv), (pn, pv) in zip(runs, parts))
    if bad:
        fail(f"{ch.id}: model runs differ from the chain\n"
             f"         chain: {[(n, fmt(v)) for n, v in parts]}\n"
             f"         model: {[(n, fmt(v)) for n, v in runs]}")
    else:
        ok(f"{ch.id}: {chain_txt} = {fmt(s)} (label {fmt(ch.total)}), {len(runs)} runs match the model")

# ---------------------------------------------------------------------------
print("\n[2] spans")
for sp in D.spans:
    v = abs(D.ref(sp.b) - D.ref(sp.a))
    if abs(v - sp.label) > TOL:
        fail(f"{sp.what}: model {fmt(v)}, label {fmt(sp.label)}")
    else:
        ok(f"{sp.what}: {fmt(v)} = label {fmt(sp.label)}")

# ---------------------------------------------------------------------------
print("\n[5] openings")
n_bad = 0
for w in D.walls:
    ops = sorted(w.openings, key=lambda o: o.offset)
    for o in ops:
        if o.offset < -1e-9 or o.offset + o.width > w.length + 1e-6:
            fail(f"{o.id} runs past wall {w.id} (offset {fmt(o.offset)} + {fmt(o.width)} > {fmt(w.length)})"); n_bad += 1
        if o.sill >= o.head:
            fail(f"{o.id}: sill {fmt(o.sill)} >= head {fmt(o.head)}"); n_bad += 1
        if o.kind == "arch" and not (o.sill < o.get("spring") < o.head):
            fail(f"{o.id}: spring not between sill and head"); n_bad += 1
        if o.head > D.levels.ceiling:
            fail(f"{o.id}: head above the ceiling"); n_bad += 1
        sw = o.get("swings_into")
        if sw and sw not in w.rooms:
            fail(f"{o.id} swings into {sw}, which is not beside wall {w.id}"); n_bad += 1
    for a, b in zip(ops, ops[1:]):
        if a.offset + a.width > b.offset + 1e-6:
            fail(f"{a.id} and {b.id} overlap on wall {w.id}"); n_bad += 1
if not n_bad:
    ok(f"{len(D.openings)} openings inside their walls, no overlaps")

# ---------------------------------------------------------------------------
print("\n[6] cross-check with web/plan.js (differences above " + fmt(XTOL) + ")")
src = (dims.ROOT / "web" / "plan.js").read_text()
TOP = dims.L("30'-10\"")       # plan.js z=0 is the outer west face; our y = TOP - z
FT = dims.FT
explained = {e["item"]: e["why"] for e in D.crosscheck.get("explained", [])}
diffs: dict[str, list[str]] = {}


def note(item, msg):
    diffs.setdefault(item, []).append(msg)


def pj_rect(x0, x1, z0, z1):
    return (x0 * FT, TOP - z1 * FT, x1 * FT, TOP - z0 * FT)


num = r"-?\d+(?:\.\d+)?"
# walls and openings
wall_block = src[src.index("export const WALLS"):src.index("export const BEAM_BOTTOM")]
pj_walls = []
for line in wall_block.splitlines():
    m = re.match(rf"\s*\[({num}),\s*({num}),\s*({num}),\s*({num}),\s*\[(.*)\]\],", line)
    if not m:
        continue
    rect = pj_rect(*map(float, m.groups()[:4]))
    ops = re.findall(rf"\[({num}),\s*({num}),\s*({num}),\s*({num}),\s*'(\w+)',\s*'(\w+)'(?:,\s*({num}))?\]", m[5])
    pj_walls.append((rect, ops))


def overlap(a, b):
    w = min(a[2], b[2]) - max(a[0], b[0])
    h = min(a[3], b[3]) - max(a[1], b[1])
    return w * h if w > 0 and h > 0 else 0.0


for rect, ops in pj_walls:
    best = max(D.walls, key=lambda w: overlap(w.rect, rect))
    if overlap(best.rect, rect) <= 0:
        note("wall?", f"plan.js wall {[fmt(v) for v in rect]} has no match")
        continue
    for k, name in enumerate(("x0", "y0", "x1", "y1")):
        d = best.rect[k] - rect[k]
        if abs(d) > XTOL:
            note(best.id, f"{name} {fmt(best.rect[k])} vs plan.js {fmt(rect[k])} ({fmt(d)})")
    along_y = (rect[2] - rect[0]) < (rect[3] - rect[1])
    for a0, a1, sill, head, kind, oid, *_ in ops:
        a0, a1 = float(a0) * FT, float(a1) * FT
        if along_y:
            a0, a1 = TOP - a1, TOP - a0
        o = D.opening.get(oid)
        if o is None:
            if oid != "D3":
                note(oid, "in plan.js, not in TOML")
            continue
        for name, mine, theirs in (("start", o.a0, a0), ("end", o.a1, a1),
                                   ("sill", o.sill, float(sill) * FT), ("head", o.head, float(head) * FT)):
            if abs(mine - theirs) > XTOL:
                note(oid, f"{name} {fmt(mine)} vs plan.js {fmt(theirs)} ({fmt(mine - theirs)})")
# beams
bm = re.search(r"export const BEAMS = \[(.*?)\];", src, re.S)[1]
for b, m in zip(D.beams, re.finditer(rf"\[({num}),\s*({num}),\s*({num}),\s*({num})\]", bm)):
    rect = pj_rect(*map(float, m.groups()))
    for k, name in enumerate(("x0", "y0", "x1", "y1")):
        d = b.rect[k] - rect[k]
        if abs(d) > XTOL:
            note(b.id, f"{name} {fmt(b.rect[k])} vs plan.js {fmt(rect[k])} ({fmt(d)})")
# rooms
for m in re.finditer(r"\{ id: '(\w+)'.*?rects: \[(.*?)\]\],", src):
    rid = m[1]
    rects = [pj_rect(*map(float, r)) for r in re.findall(rf"\[({num}),\s*({num}),\s*({num}),\s*({num})", m[2])]
    area = sum((r[2] - r[0]) * (r[3] - r[1]) for r in rects)
    bb = (min(r[0] for r in rects), min(r[1] for r in rects), max(r[2] for r in rects), max(r[3] for r in rects))
    rm = D.room[rid]
    for k, name in enumerate(("x0", "y0", "x1", "y1")):
        d = rm.bbox[k] - bb[k]
        if abs(d) > XTOL:
            note("room:" + rid, f"bbox {name} {fmt(rm.bbox[k])} vs plan.js {fmt(bb[k])} ({fmt(d)})")
    if abs(rm.area - area) > XTOL * 1.0:   # > ~0.14 m2 differs
        note("room:" + rid, f"area {rm.area*10.7639:.1f} vs plan.js {area*10.7639:.1f} sq ft")
# door hinges
for m in re.finditer(rf"id: '(D\d+)'.*?hinge: \[({num}), ({num})\]", src):
    o = D.opening[m[1]]
    w = o.wall
    hx, hy = float(m[2]) * FT, TOP - float(m[3]) * FT
    a = o.a0 if o.get("hinge") == "start" else o.a1
    x0, y0, x1, y1 = w.rect
    mid = (o.a0 + o.a1) / 2
    off = w.thickness / 2 + D.build.sample_offset
    if w.axis == "x":
        cy = (y0 + y1) / 2
        side = y0 if D.room[o.get("swings_into")].contains(mid, cy - off) else y1
        mine = (a, side)
    else:
        cx = (x0 + x1) / 2
        side = x0 if D.room[o.get("swings_into")].contains(cx - off, mid) else x1
        mine = (side, a)
    d = max(abs(mine[0] - hx), abs(mine[1] - hy))
    if d > XTOL:
        note(o.id, f"hinge ({fmt(mine[0])}, {fmt(mine[1])}) vs plan.js ({fmt(hx)}, {fmt(hy)})")

for item, msgs in sorted(diffs.items()):
    if item in explained:
        print(f"  ok   {item}: " + "; ".join(msgs))
        print(f"         why: {explained[item]}")
    else:
        fail(f"{item}: " + "; ".join(msgs) + "  (not explained in [crosscheck])")
stale = sorted(set(explained) - set(diffs))
for s in stale:
    WARN.append(f"[crosscheck] explains {s}, but there is no difference any more")
if not diffs:
    ok("no differences")

# ---------------------------------------------------------------------------
print()
for w in WARN:
    print("  warn", w)
print(f"\n{'FAILED' if FAIL else 'PASSED'}: {len(FAIL)} failure(s), {len(WARN)} warning(s)")
sys.exit(1 if FAIL else 0)
