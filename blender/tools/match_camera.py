"""Least-squares camera match: reference pixels <-> model points, pitch/roll fixed.

    .venv/bin/python blender/tools/match_camera.py                 # solve and report every view with points
    .venv/bin/python blender/tools/match_camera.py --write VIEW    # also write the result into views.toml

Unknowns: position x, y, z, heading, focal length and shift_y (shift_x stays 0:
it trades off against the heading). A view may list `solve = [...]` to free only
some of them, keeping the rest from views.toml (heading from the vanishing point,
height and shift from the horizon: steps 1-3 of the method). The camera is level (pitch 90°, roll 0), as
in blender/lib/camera.py. If the solution stands outside the view's room (the
reference rooms are bigger than this one), the camera is moved to the nearest
spot inside, 6" off the walls, and lens, heading, height and shift are solved
again with the position fixed. That is reported, and goes in the pair caption.
"""
from __future__ import annotations

import argparse
import math
import pathlib
import re
import sys
import tomllib

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "lib"))
import dims  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[2]
VIEWS = ROOT / "blender" / "views.toml"
SENSOR = 36.0
MARGIN = dims.L("6\"")


def project(p, P, W, H):
    """p = [x, y, z, heading_rad, f_mm, shift_y]; P = (n, 3) points -> (n, 2) pixels."""
    x, y, z, h, f, sy = p
    d = np.array([math.cos(h), -math.sin(h), 0.0])          # forward
    r = np.array([d[1], -d[0], 0.0])                        # right = forward x up
    u = np.array([0.0, 0.0, 1.0])
    v = P - np.array([x, y, z])
    xc, yc, zc = v @ r, v @ u, v @ d
    fp = f / SENSOR * W
    px = W / 2 + fp * xc / zc
    py = H / 2 - fp * yc / zc + sy * W
    return np.stack([px, py], axis=1)


def solve(p0, free, P, uv, W, H, iters=200):
    p = np.array(p0, float)
    lam = 1e-3
    for _ in range(iters):
        res = (project(p, P, W, H) - uv).ravel()
        J = np.zeros((res.size, len(free)))
        for k, i in enumerate(free):
            dp = p.copy()
            eps = 1e-6 * max(1.0, abs(p[i]))
            dp[i] += eps
            J[:, k] = ((project(dp, P, W, H) - uv).ravel() - res) / eps
        A = J.T @ J + lam * np.eye(len(free))
        step = np.linalg.solve(A, -J.T @ res)
        q = p.copy()
        q[free] += step
        if np.sum((project(q, P, W, H) - uv) ** 2) < np.sum(res ** 2):
            p, lam = q, lam * 0.3
        else:
            lam *= 10
        if np.linalg.norm(step) < 1e-9:
            break
    rms = math.sqrt(np.mean(np.sum((project(p, P, W, H) - uv) ** 2, axis=1)))
    return p, rms


def nearest_inside(room, x, y):
    if room.contains(x, y) and all(abs(x - a) > MARGIN and abs(y - b) > MARGIN for a, b in room.polygon):
        return x, y
    best, bd = None, 1e9
    xs = np.linspace(room.bbox[0] + MARGIN, room.bbox[2] - MARGIN, 120)
    ys = np.linspace(room.bbox[1] + MARGIN, room.bbox[3] - MARGIN, 120)
    for a in xs:
        for b in ys:
            if room.contains(a, b) and room.contains(a + MARGIN, b) and room.contains(a - MARGIN, b) \
                    and room.contains(a, b + MARGIN) and room.contains(a, b - MARGIN):
                d = (a - x) ** 2 + (b - y) ** 2
                if d < bd:
                    best, bd = (a, b), d
    return best


def write(name, x, y, z, heading, lens, shift_y):
    text = VIEWS.read_text()
    start = text.index(f"[view.{name}]")
    end = text.find("\n[view.", start + 1)
    end = len(text) if end < 0 else end
    block = text[start:end]
    block = re.sub(r"^position = .*$", 'position = [' + ", ".join(f'"{dims.fmt(v).replace(chr(34), chr(92) + chr(34))}"' for v in (x, y, z)) + "]",
                   block, count=1, flags=re.M)
    block = re.sub(r"^heading_deg = .*$", f"heading_deg = {heading:.1f}", block, count=1, flags=re.M)
    block = re.sub(r"^lens_mm = .*$", f"lens_mm = {lens:.1f}", block, count=1, flags=re.M)
    block = re.sub(r"^shift_y = .*$", f"shift_y = {shift_y:.4f}", block, count=1, flags=re.M)
    VIEWS.write_text(text[:start] + block + text[end:])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", nargs="*", default=None, help="view names to write back")
    args = ap.parse_args()
    D = dims.load()
    with open(VIEWS, "rb") as f:
        V = tomllib.load(f)["view"]
    for name, v in V.items():
        pts = v.get("points")
        if not pts:
            continue
        W, H = v["resolution"]
        uv = np.array([[a[0], a[1]] for a in pts], float)
        P = np.array([[dims.L(a[2]), dims.L(a[3]), dims.L(a[4])] for a in pts])
        x, y, z = (dims.L(c) for c in v["position"])
        p0 = [x, y, z, math.radians(v["heading_deg"]), v["lens_mm"], v.get("shift_y", 0.0)]
        names = ["x", "y", "z", "heading_deg", "lens_mm", "shift_y"]
        free = [names.index(k) for k in v.get("solve", names)]
        p, rms = solve(p0, free, P, uv, W, H)
        room = D.room[v["room"]] if v["room"] in D.room else None
        print(f"\n{name}: {len(pts)} points, free: {', '.join(names[i] for i in free)}")
        print(f"  free solve: x {dims.fmt(p[0])}, y {dims.fmt(p[1])}, z {dims.fmt(p[2])}, heading {math.degrees(p[3]):.1f}°, "
              f"lens {p[4]:.1f} mm, shift_y {p[5]:.4f}; rms {rms:.1f} px")
        note = ""
        cam_room = D.room_at(p[0], p[1])
        if cam_room is None or cam_room.id != v["room"]:
            near = nearest_inside(room, p[0], p[1])
            moved = math.dist(near, (p[0], p[1]))
            q0 = [near[0], near[1], p[2], p[3], p[4], p[5]]
            p, rms = solve(q0, [i for i in free if i > 1] or [4], P, uv, W, H)
            note = f"camera moved {dims.fmt(moved)} into the room (the reference room is bigger); lens re-solved"
            print(f"  outside the {v['room']} ({cam_room.id if cam_room else 'outside the flat'}): {note}")
            print(f"  fixed-position solve: x {dims.fmt(p[0])}, y {dims.fmt(p[1])}, z {dims.fmt(p[2])}, "
                  f"heading {math.degrees(p[3]):.1f}°, lens {p[4]:.1f} mm, shift_y {p[5]:.4f}; rms {rms:.1f} px")
        for (a, b), (c, d) in zip(uv, project(p, P, W, H)):
            print(f"    ref ({a:6.0f}, {b:5.0f})  model ({c:6.0f}, {d:5.0f})  off {math.hypot(a - c, b - d):5.1f} px")
        if args.write is not None and (not args.write or name in args.write):
            write(name, p[0], p[1], p[2], math.degrees(p[3]) % 360, p[4], p[5])
            print(f"  wrote {name} to views.toml")


if __name__ == "__main__":
    main()
