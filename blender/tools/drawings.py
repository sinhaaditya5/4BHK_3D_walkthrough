"""Part C, step 2: the drawings as ONE PDF (A3 landscape), from out/drawings/model.json.

    .venv/bin/python blender/tools/drawings.py

model.json and the elevation line renders come from blender/tools/drawings_extract.py,
which measures the built model (out/blend/house.blend). Per room, 6 sheets:
floor plan (1:50), reflected ceiling plan (1:50), and the N, E, S, W elevations
seen from inside (1:25). Writes out/drawings/house_drawings.pdf (bookmarked per
room) and out/drawings/<room>.pdf.
"""
from __future__ import annotations

import datetime
import json
import math
import pathlib
import sys

from reportlab.lib.colors import Color
from reportlab.lib.pagesizes import A3, landscape
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "blender" / "lib"))
import dims  # noqa: E402

OUT = ROOT / "out" / "drawings"
PW, PH = landscape(A3)
INK = Color(0.12, 0.11, 0.10)
GREY = Color(0.55, 0.53, 0.50)
LIGHT = Color(0.75, 0.73, 0.70)
DIM = Color(0.10, 0.28, 0.55)
FILL = Color(0.97, 0.95, 0.91)
PROJECT = "4BHK flat, Patna: 3D walkthrough"
DATE = datetime.date.today().isoformat()
ORDER = ["living", "kitchen", "master", "closet", "mtoilet", "kids", "ctoilet", "guest", "gtoilet", "gaming", "balcony",
         "corridor", "niche", "lobby", "utility", "entry"]
SIDE_WORD = {"N": "north", "E": "east", "S": "south", "W": "west"}
AREA = (15 * mm, 55 * mm, 405 * mm, 282 * mm)          # drawing area on the sheet (x0, y0, x1, y1)


def fi(m):
    return dims.fmt(m, 8) if m is not None else "-"


# ----------------------------------------------------------------- sheet furniture
def frame(c, room_name, title, scale, n, N, sha, notes=()):
    c.setStrokeColor(INK)
    c.setLineWidth(0.8)
    c.rect(10 * mm, 10 * mm, PW - 20 * mm, PH - 20 * mm)
    x0, y0, w, h = 240 * mm, 10 * mm, 170 * mm, 40 * mm
    c.setLineWidth(0.5)
    c.rect(x0, y0, w, h)
    c.line(x0, y0 + 26 * mm, x0 + w, y0 + 26 * mm)
    c.line(x0, y0 + 13 * mm, x0 + w, y0 + 13 * mm)
    c.line(x0 + 110 * mm, y0, x0 + 110 * mm, y0 + 26 * mm)
    c.setFillColor(INK)
    c.setFont("Helvetica-Bold", 11)
    c.drawString(x0 + 3 * mm, y0 + 31 * mm, f"{room_name}: {title}")
    c.setFont("Helvetica", 7)
    c.drawString(x0 + 3 * mm, y0 + 28 * mm + 8.5 * mm, PROJECT)
    c.drawString(x0 + 3 * mm, y0 + 17 * mm, f"scale {scale} (A3)")
    c.drawString(x0 + 3 * mm, y0 + 4 * mm, f"measured from out/blend/house.blend (git {sha})")
    c.drawString(x0 + 113 * mm, y0 + 17 * mm, f"date {DATE}")
    c.drawString(x0 + 113 * mm, y0 + 4 * mm, f"sheet {n} of {N}")
    c.setFont("Helvetica", 6.5)
    c.setFillColor(GREY)
    y = 45 * mm
    for t in notes:
        c.drawString(14 * mm, y, t)
        y -= 3.6 * mm
    c.setFillColor(INK)


def north_arrow(c, x, y):
    c.setStrokeColor(INK)
    c.setFillColor(INK)
    c.setLineWidth(0.6)
    c.line(x - 8 * mm, y, x + 6 * mm, y)
    p = c.beginPath()
    p.moveTo(x + 9 * mm, y)
    p.lineTo(x + 4 * mm, y + 2.2 * mm)
    p.lineTo(x + 4 * mm, y - 2.2 * mm)
    p.close()
    c.drawPath(p, fill=1, stroke=0)
    c.setFont("Helvetica-Bold", 9)
    c.drawString(x + 10.5 * mm, y - 1.3 * mm, "N")


def scale_bar(c, x, y, mm_per_m):
    ft = 0.3048
    c.setLineWidth(0.4)
    c.setStrokeColor(INK)
    for i in range(4):
        c.setFillColor(INK if i % 2 == 0 else Color(1, 1, 1))
        c.rect(x + i * 2.5 * ft * mm_per_m * mm, y, 2.5 * ft * mm_per_m * mm, 1.6 * mm, fill=1, stroke=1)
    c.setFillColor(INK)
    c.setFont("Helvetica", 6)
    for i in range(5):
        c.drawCentredString(x + i * 2.5 * ft * mm_per_m * mm, y - 3 * mm, f"{i * 2.5:g}'".replace(".5'", "'-6\""))


def dim_line(c, p, q, text, off=0.0, size=6.5, color=DIM):
    """Dimension between sheet points p and q (points), text centred, offset perpendicular by `off` points."""
    (x1, y1), (x2, y2) = p, q
    L = math.hypot(x2 - x1, y2 - y1)
    if L < 1:
        return
    ux, uy = (x2 - x1) / L, (y2 - y1) / L
    nx, ny = -uy, ux
    x1o, y1o, x2o, y2o = x1 + nx * off, y1 + ny * off, x2 + nx * off, y2 + ny * off
    c.setStrokeColor(color)
    c.setFillColor(color)
    c.setLineWidth(0.25)
    c.line(x1o, y1o, x2o, y2o)
    if off:
        c.line(x1, y1, x1o + nx * 1.2 * mm * (1 if off > 0 else -1), y1o + ny * 1.2 * mm * (1 if off > 0 else -1))
        c.line(x2, y2, x2o + nx * 1.2 * mm * (1 if off > 0 else -1), y2o + ny * 1.2 * mm * (1 if off > 0 else -1))
    t = 1.1 * mm
    for (x, y) in ((x1o, y1o), (x2o, y2o)):
        c.line(x - (ux + nx) * t, y - (uy + ny) * t, x + (ux + nx) * t, y + (uy + ny) * t)
    ang = math.degrees(math.atan2(uy, ux))
    if ang > 90.5 or ang < -89.5:
        ang += 180
    c.saveState()
    c.translate((x1o + x2o) / 2, (y1o + y2o) / 2)
    c.rotate(ang)
    c.setFont("Helvetica", size)
    tw = c.stringWidth(text, "Helvetica", size)
    c.setFillColor(Color(1, 1, 1))
    c.rect(-tw / 2 - 0.6 * mm, 0.3 * mm, tw + 1.2 * mm, size * 0.9, fill=1, stroke=0)
    c.setFillColor(color)
    c.drawCentredString(0, 0.8 * mm, text)
    c.restoreState()


# ----------------------------------------------------------------- plan + ceiling plan
class PlanMap:
    def __init__(self, window, scale):
        wx0, wy0, wx1, wy1 = window
        self.k = 1000.0 / scale * mm               # points per metre
        ax0, ay0, ax1, ay1 = AREA
        w, h = (wx1 - wx0) * self.k, (wy1 - wy0) * self.k
        self.ox = ax0 + (ax1 - ax0 - w) / 2 - wx0 * self.k
        self.oy = ay0 + (ay1 - ay0 - h) / 2 - wy0 * self.k
        self.window = window

    def __call__(self, x, y):
        return self.ox + x * self.k, self.oy + y * self.k        # +X north = right, +Y west = up (as the plan)


def fit_scale(window, scales=(50, 75, 100)):
    ax0, ay0, ax1, ay1 = AREA
    for s in scales:
        k = 1000.0 / s * mm
        if (window[2] - window[0]) * k <= ax1 - ax0 and (window[3] - window[1]) * k <= ay1 - ay0:
            return s
    return scales[-1]


def clip_window(c, M):
    x0, y0 = M(M.window[0], M.window[1])
    x1, y1 = M(M.window[2], M.window[3])
    p = c.beginPath()
    p.rect(x0, y0, x1 - x0, y1 - y0)
    c.clipPath(p, stroke=0, fill=0)


def poly(c, M, pts, close=True, fill=False):
    p = c.beginPath()
    x, y = M(*pts[0])
    p.moveTo(x, y)
    for q in pts[1:]:
        p.lineTo(*M(*q))
    if close:
        p.close()
    c.drawPath(p, stroke=1, fill=1 if fill else 0)


def draw_walls(c, M, P, light=False):
    for key, w, col in (("wall", 0.7 if not light else 0.35, INK), ("opening", 0.3, INK), ("fixed", 0.35, GREY)):
        c.setStrokeColor(col if not light else GREY)
        c.setLineWidth(w)
        for s in P["segments"][key]:
            c.line(*M(s[0], s[1]), *M(s[2], s[3]))


def plan_sheet(c, R, rid, n, N, sha, cut):
    P = R["plan"]
    s = fit_scale(P["window"])
    M = PlanMap(P["window"], s)
    c.saveState()
    clip_window(c, M)
    c.setFillColor(FILL)
    c.setStrokeColor(FILL)
    poly(c, M, R["polygon"], fill=True)
    # furniture below the cut
    for f in P["furniture"]:
        c.setStrokeColor(LIGHT if f["soft"] else GREY)
        c.setLineWidth(0.18)
        c.setDash(1.2, 1.2) if f["soft"] else c.setDash()
        poly(c, M, f["hull"])
    c.setDash()
    draw_walls(c, M, P)
    # doors open at 90 degrees with the swing arc
    c.setStrokeColor(INK)
    for d in P["swings"]:
        hx, hy = d["hinge"]
        a0, a1 = math.radians(d["a_closed"]), math.radians(d["a_open"])
        ex, ey = hx + d["r"] * math.cos(a1), hy + d["r"] * math.sin(a1)
        c.setLineWidth(0.4)
        c.line(*M(hx, hy), *M(ex, ey))
        c.setLineWidth(0.18)
        c.setDash(1.5, 1)
        pts = [(hx + d["r"] * math.cos(a0 + (a1 - a0) * t / 24), hy + d["r"] * math.sin(a0 + (a1 - a0) * t / 24)) for t in range(25)]
        poly(c, M, pts, close=False)
        c.setDash()
    c.restoreState()
    # clear sizes through the middle
    cl = P["clear"]
    for ax in ("x", "y"):
        if ax not in cl:
            continue
        q = cl[ax]
        t = f"{fi(q['len'])} " + ("(outline: open side)" if q.get("open") else "clear")
        p1, p2 = ((q["from"], q["at"]), (q["to"], q["at"])) if ax == "x" else ((q["at"], q["from"]), (q["at"], q["to"]))
        dim_line(c, M(*p1), M(*p2), t, color=GREY if q.get("open") else DIM)
    # openings: width on the room side, and the distance from the nearest corner
    poly_xy = R["polygon"]
    cx = sum(p[0] for p in poly_xy) / len(poly_xy)
    cy = sum(p[1] for p in poly_xy) / len(poly_xy)
    for o in P["openings"]:
        if o["axis"] == "x":
            side = 1 if cy > o["line"] else -1
            yl = o["line"] + side * (o["thickness"] / 2 + 0.28)
            p, q = M(o["j0"], yl), M(o["j1"], yl)
        else:
            side = 1 if cx > o["line"] else -1
            xl = o["line"] + side * (o["thickness"] / 2 + 0.28)
            p, q = M(xl, o["j0"]), M(xl, o["j1"])
        dim_line(c, p, q, f"{o['id']} {fi(o['width'])}", size=6)
        if o["from_corner"] is not None and o["from_corner"] > 0.01:
            j = o["j0"] if abs(o["j0"] - o["corner"]) <= abs(o["j1"] - o["corner"]) else o["j1"]
            if o["axis"] == "x":
                yl2 = o["line"] + side * (o["thickness"] / 2 + 0.55)
                dim_line(c, M(o["corner"], yl2), M(j, yl2), fi(o["from_corner"]), size=5.5, color=GREY)
            else:
                xl2 = o["line"] + side * (o["thickness"] / 2 + 0.55)
                dim_line(c, M(xl2, o["corner"]), M(xl2, j), fi(o["from_corner"]), size=5.5, color=GREY)
    # wall thicknesses
    c.setFont("Helvetica", 5.5)
    c.setFillColor(INK)
    for w in P["walls"]:
        x, y = (w["at"], w["line"]) if w["axis"] == "x" else (w["line"], w["at"])
        X, Y = M(x, y)
        wx0, wy0, wx1, wy1 = M.window
        if not (wx0 <= x <= wx1 and wy0 <= y <= wy1):
            continue
        c.saveState()
        c.translate(X, Y)
        c.rotate(0 if w["axis"] == "x" else 90)
        c.setFillColor(Color(1, 1, 1))
        t = f"wall {fi(w['t'])}"
        tw = c.stringWidth(t, "Helvetica", 5.5)
        c.rect(-tw / 2 - 0.5 * mm, -1.2 * mm, tw + 1 * mm, 2.6 * mm, fill=1, stroke=0)
        c.setFillColor(INK)
        c.drawCentredString(0, -0.7 * mm, t)
        c.restoreState()
    # room label
    X, Y = M(cx, cy)
    c.setFillColor(INK)
    c.setFont("Helvetica-Bold", 10)
    c.drawCentredString(X, Y + 9 * mm, R["name"].upper())
    c.setFont("Helvetica", 7.5)
    c.drawCentredString(X, Y + 5.5 * mm, f"{R['area_sqft']:.1f} sq ft (floor mesh)")
    north_arrow(c, AREA[2] - 25 * mm, AREA[3] - 6 * mm)
    scale_bar(c, AREA[0] + 4 * mm, 60 * mm, 1000.0 / s)
    frame(c, R["name"], "floor plan", f"1:{s}", n, N, sha, notes=(
        f"Plan cut at {fi(cut)} above the finished floor (bmesh bisect of the model). Thick lines: cut walls; thin: cut frames,",
        "windows and tall pieces; grey: furniture below the cut (top-view outline); dashed: soft things (rugs, curtains, plants).",
        "Doors are drawn open at 90 degrees with their swing. Blue: clear sizes and openings measured by ray casts in the model;",
        "grey: opening distance from the nearest room corner. Area from the floor mesh. North (+X) is plan right.",
        "All sizes ft-in. Approved plan readings: docs/ASSUMPTIONS.md; model vs dimensions.toml: out/checks/numbers_check.md.",
    ))


def rcp_sheet(c, R, rid, n, N, sha):
    P, C = R["plan"], R["rcp"]
    s = fit_scale(P["window"])
    M = PlanMap(P["window"], s)
    c.saveState()
    clip_window(c, M)
    c.setFillColor(FILL)
    c.setStrokeColor(FILL)
    poly(c, M, R["polygon"], fill=True)
    draw_walls(c, M, P, light=True)
    labels = []
    for it in C["items"]:
        if "hull" in it:
            beam = it["name"].startswith("BEAM_")
            c.setStrokeColor(INK if beam else DIM)
            c.setLineWidth(0.5 if beam else 0.25)
            c.setDash(3, 1.5) if beam else c.setDash()
            poly(c, M, it["hull"])
            c.setDash()
            labels.append((it["centre"], f"{'beam ' + it['name'][5:] if beam else it['kind']} {fi(it['bottom'])}"))
        else:
            X, Y = M(*it["point"])
            c.setStrokeColor(DIM)
            c.setLineWidth(0.25)
            c.circle(X, Y, 1.2 * mm)
            c.line(X - 1.2 * mm, Y, X + 1.2 * mm, Y)
            c.line(X, Y - 1.2 * mm, X, Y + 1.2 * mm)
    c.restoreState()
    seen = set()
    c.setFont("Helvetica", 5.2)
    for (x, y), t in labels:
        key = (round(x, 1), round(y, 1), t.split()[0])
        if key in seen:
            continue
        seen.add(key)
        X, Y = M(x, y)
        c.setFillColor(Color(1, 1, 1))
        tw = c.stringWidth(t, "Helvetica", 5.2)
        c.rect(X - tw / 2 - 0.4 * mm, Y - 1 * mm, tw + 0.8 * mm, 2.4 * mm, fill=1, stroke=0)
        c.setFillColor(DIM)
        c.drawCentredString(X, Y - 0.5 * mm, t)
    # the numbers, measured
    cx = sum(p[0] for p in R["polygon"]) / len(R["polygon"])
    cy = sum(p[1] for p in R["polygon"]) / len(R["polygon"])
    X, Y = M(cx, cy)
    c.setFillColor(INK)
    c.setFont("Helvetica-Bold", 10)
    c.drawCentredString(X, Y + 12 * mm, R["name"].upper())
    c.setFont("Helvetica", 7.5)
    lines = [f"ceiling {fi(C['ceiling'])} above floor" if C["ceiling"] else "no flat ceiling (open above)"]
    if C.get("cove"):
        cv = C["cove"]
        lines.append(f"cove: drop {fi(cv['drop'])}, width {fi(cv['width'])}, underside {fi(cv['bottom'])}")
    beams = [it for it in C["items"] if it["name"].startswith("BEAM_")]
    for b in beams:
        lines.append(f"beam {b['name'][5:]}: underside {fi(b['bottom'])}")
    for i, t in enumerate(lines):
        c.drawCentredString(X, Y + (8 - 3.6 * i) * mm, t)
    north_arrow(c, AREA[2] - 25 * mm, AREA[3] - 6 * mm)
    scale_bar(c, AREA[0] + 4 * mm, 60 * mm, 1000.0 / s)
    frame(c, R["name"], "reflected ceiling plan", f"1:{s}", n, N, sha, notes=(
        "Reflected ceiling plan: the ceiling as seen from below, drawn in plan orientation (North right).",
        "Blue outlines: everything whose lowest point is above 7'-0\" (coves, lamps, fans, chandelier), labelled with that lowest",
        "point above the finished floor; circles: light sources. Dashed black: beams, with their measured underside.",
        "Ceiling height and cove drop/width are measured by ray casts in the model.",
    ))


def elev_sheet(c, R, rid, side, n, N, sha):
    E = R["elev"][side]
    W, H = E["width"], E["height"]
    s = 25
    k = 1000.0 / s * mm
    ax0, ay0, ax1, ay1 = AREA
    if W * k > (ax1 - ax0) - 30 * mm or H * k > (ay1 - ay0) - 30 * mm:
        s = 50
        k = 1000.0 / s * mm
    ox = ax0 + (ax1 - ax0 - W * k) / 2
    oy = ay0 + (ay1 - ay0 - H * k) / 2 + 4 * mm
    png = ROOT / E["png"]
    if png.exists():
        c.drawImage(str(png), ox, oy, W * k, H * k)
    else:
        c.setFillColor(GREY)
        c.setFont("Helvetica", 9)
        c.drawCentredString(ox + W * k / 2, oy + H * k / 2, "(line render missing: run drawings_extract.py on the render box)")
    c.setStrokeColor(INK)
    c.setLineWidth(0.9)
    c.line(ox - 3 * mm, oy, ox + W * k + 3 * mm, oy)                  # floor
    c.setLineWidth(0.4)
    c.line(ox - 3 * mm, oy + H * k, ox + W * k + 3 * mm, oy + H * k)   # ceiling
    dim_line(c, (ox, oy), (ox + W * k, oy), f"{fi(W)} wall (clear)", off=-9 * mm)
    dim_line(c, (ox, oy), (ox, oy + H * k), f"{fi(H)} ceiling", off=9 * mm)
    for o in E["openings"]:
        x0, x1 = ox + o["u0"] * k, ox + o["u1"] * k
        dim_line(c, (x0, oy), (x1, oy), f"{o['id']} {fi(o['u1'] - o['u0'])}", off=-4 * mm, size=6)
        xr = x1 + 2 * mm
        if o["sill"] > 0.01:
            dim_line(c, (xr, oy), (xr, oy + o["sill"] * k), f"sill {fi(o['sill'])}", size=5.5)
        dim_line(c, (xr + (5 * mm if o["sill"] > 0.01 else 0), oy), (xr + (5 * mm if o["sill"] > 0.01 else 0), oy + o["head"] * k),
                 f"head {fi(o['head'])}", size=5.5)
    c.setFont("Helvetica", 5.5)
    for it in E["items"]:
        xm = ox + (it["u0"] + it["u1"]) / 2 * k
        yt = oy + it["top"] * k
        c.setStrokeColor(DIM)
        c.setLineWidth(0.25)
        c.line(xm - 2 * mm, yt, xm + 2 * mm, yt)
        c.line(xm, yt, xm, yt + 2.5 * mm)
        nm = it["name"].split("__")[1] if "__" in it["name"] else it["name"]
        t = f"{nm.replace('_', ' ')} {fi(it['top'])}"
        tw = c.stringWidth(t, "Helvetica", 5.5)
        c.setFillColor(Color(1, 1, 1))
        c.rect(xm - tw / 2 - 0.4 * mm, yt + 2.6 * mm, tw + 0.8 * mm, 2.4 * mm, fill=1, stroke=0)
        c.setFillColor(DIM)
        c.drawCentredString(xm, yt + 3.1 * mm, t)
    c.setFillColor(INK)
    c.setFont("Helvetica-Bold", 9)
    c.drawString(ox, oy + H * k + 4 * mm, f"{SIDE_WORD[side].upper()} WALL, seen from inside the {R['name'].lower()}")
    frame(c, R["name"], f"{SIDE_WORD[side]} elevation", f"1:{s}", n, N, sha, notes=(
        "Elevation seen from inside the room, looking at this wall: orthographic Freestyle line render of the model",
        "(Cycles + Freestyle, hidden lines off, cut through the room: the half nearest this wall is drawn; dense plants and clothes left out). Blue: wall length, ceiling height,",
        "openings with sill and head, and the top of the furniture standing within 3'-0\" of this wall, all measured in the model.",
    ))


def build(rooms, data, path, sha):
    c = canvas.Canvas(str(path), pagesize=(PW, PH))
    c.setTitle("4BHK Patna: drawings measured from the model")
    c.setAuthor("4BHK_3D_walkthrough")
    N = len(rooms) * 6
    n = 0
    for rid in rooms:
        R = data["rooms"][rid]
        sheets = [("plan", "floor plan"), ("rcp", "reflected ceiling plan")] + [(s, f"{SIDE_WORD[s]} elevation") for s in "NESW"]
        for k, (kind, title) in enumerate(sheets):
            n += 1
            key = f"{rid}_{kind}"
            c.bookmarkPage(key)
            if k == 0:
                c.bookmarkPage(f"{rid}_room")
                c.addOutlineEntry(R["name"], f"{rid}_room", level=0)
            c.addOutlineEntry(title, key, level=1)
            if kind == "plan":
                plan_sheet(c, R, rid, n, N, sha, data["plan_cut"])
            elif kind == "rcp":
                rcp_sheet(c, R, rid, n, N, sha)
            else:
                elev_sheet(c, R, rid, kind, n, N, sha)
            c.showPage()
    c.save()
    return N


def main():
    data = json.loads((OUT / "model.json").read_text())
    sha = data["sha"]
    rooms = [r for r in ORDER if r in data["rooms"]] + [r for r in data["rooms"] if r not in ORDER]
    N = build(rooms, data, OUT / "house_drawings.pdf", sha)
    for rid in rooms:
        build([rid], data, OUT / f"{rid}.pdf", sha)
    print(f"WROTE out/drawings/house_drawings.pdf: {N} sheets ({len(rooms)} rooms x 6), + {len(rooms)} room PDFs")


if __name__ == "__main__":
    main()
