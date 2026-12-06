"""Part B post: paper, room names with sizes, north arrow and scale bar on the top views.

    .venv/bin/python blender/tools/topview_labels.py [--test]

Reads out/topview_ortho_raw.png + out/topview_ortho.json (world -> pixel map
written by topview.py) and out/topview_persp_raw.png, writes
out/topview_ortho.png and out/topview_persp.png. Sizes are the clear sizes
of each room (wall face to wall face), from dimensions.toml, which the numbers
check (out/checks/numbers_check.md) confirms against the model.
"""
from __future__ import annotations

import json
import pathlib
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "blender" / "lib"))
import dims  # noqa: E402

PAPER = (246, 243, 236)
INK = (40, 36, 32)
SOFT = (110, 102, 92)


def font(size, bold=False):
    for p in (("/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Arial.ttf"),
              "/System/Library/Fonts/Helvetica.ttc", "/Library/Fonts/Arial.ttf"):
        try:
            return ImageFont.truetype(p, size)
        except OSError:
            continue
    return ImageFont.load_default()


def label_point(rm):
    """Middle of the widest horizontal run through the room's middle (works for L-shaped rooms)."""
    x0, y0, x1, y1 = rm.bbox
    best = None
    for f in (0.5, 0.35, 0.65):
        y = y0 + (y1 - y0) * f
        xs = []
        n = len(rm.polygon)
        for k in range(n):
            p, q = rm.polygon[k], rm.polygon[(k + 1) % n]
            if (p[1] > y) != (q[1] > y):
                xs.append(p[0] + (y - p[1]) * (q[0] - p[0]) / (q[1] - p[1]))
        xs.sort()
        for a, b in zip(xs[::2], xs[1::2]):
            if best is None or b - a > best[0]:
                best = (b - a, (a + b) / 2, y)
    return best[1], best[2]


def ortho(test):
    sfx = "_test" if test else ""
    raw = Image.open(ROOT / "out" / f"topview_ortho_raw{sfx}.png").convert("RGBA")
    meta = json.loads((ROOT / "out" / f"topview_ortho{sfx}.json").read_text())
    k = meta["px_per_m"]
    W, H = raw.size
    pad_top, pad_bot = int(H * 0.06), int(H * 0.16)
    img = Image.new("RGBA", (W, H + pad_top + pad_bot), PAPER + (255,))
    img.alpha_composite(raw, (0, pad_top))
    d = ImageDraw.Draw(img)
    D = dims.load()

    def px(x, y):
        return (x - meta["x0"]) * k, (meta["y1"] - y) * k + pad_top

    s = W / 4000
    f_name, f_size = font(int(44 * s), True), font(int(34 * s))
    for rm in D.rooms:
        x, y = label_point(rm)
        u, v = px(x, y)
        x0, y0, x1, y1 = rm.bbox
        name = rm.name
        size = f"{dims.fmt(x1 - x0)} x {dims.fmt(y1 - y0)}"
        for txt, f, dy in ((name, f_name, -int(26 * s)), (size, f_size, int(24 * s))):
            tw = d.textlength(txt, font=f)
            box = (u - tw / 2 - 8 * s, v + dy - 24 * s, u + tw / 2 + 8 * s, v + dy + 22 * s)
            d.rounded_rectangle(box, radius=8 * s, fill=(255, 255, 255, 205))
            d.text((u, v + dy), txt, font=f, fill=INK, anchor="mm")
    # title
    d.text((40 * s, pad_top / 2), "4BHK, Patna: whole floor from above, roof off (walls cut at "
           f"{meta['cut']})", font=font(int(56 * s), True), fill=INK, anchor="lm")
    # north arrow (North = +X = image right)
    ay = H + pad_top + pad_bot * 0.45
    ax = W - 520 * s
    d.line((ax - 150 * s, ay, ax + 150 * s, ay), fill=INK, width=int(10 * s))
    d.polygon([(ax + 190 * s, ay), (ax + 120 * s, ay - 45 * s), (ax + 120 * s, ay + 45 * s)], fill=INK)
    d.text((ax + 230 * s, ay), "N", font=font(int(70 * s), True), fill=INK, anchor="lm")
    d.text((ax, ay + 80 * s), "North = plan right", font=font(int(30 * s)), fill=SOFT, anchor="mm")
    # scale bar: 20 ft in 5 ft steps
    ft = 0.3048
    bx, by = 60 * s, ay
    step = 5 * ft * k
    for i in range(4):
        d.rectangle((bx + i * step, by - 14 * s, bx + (i + 1) * step, by + 14 * s), fill=INK if i % 2 == 0 else PAPER,
                    outline=INK, width=int(3 * s))
        d.text((bx + i * step, by + 50 * s), f"{i * 5}'", font=font(int(32 * s)), fill=INK, anchor="mm")
    d.text((bx + 4 * step, by + 50 * s), "20'", font=font(int(32 * s)), fill=INK, anchor="mm")
    d.text((bx + 4 * step + 60 * s, by), f"scale bar: 1 ft = {ft * k:.1f} px", font=font(int(30 * s)), fill=SOFT,
           anchor="lm")
    out = ROOT / "out" / f"topview_ortho{sfx}.png"
    img.convert("RGB").save(out)
    print("WROTE", out.relative_to(ROOT), img.size)


def persp(test):
    sfx = "_test" if test else ""
    p = ROOT / "out" / f"topview_persp_raw{sfx}.png"
    if not p.exists():
        return
    raw = Image.open(p).convert("RGBA")
    W, H = raw.size
    bg = Image.new("RGBA", (W, H), PAPER + (255,))
    # soft vertical gradient behind the dollhouse
    g = ImageDraw.Draw(bg)
    for yy in range(H):
        t = yy / H
        c = tuple(int(PAPER[i] * (1 - 0.12 * t)) for i in range(3))
        g.line((0, yy, W, yy), fill=c + (255,))
    bg.alpha_composite(raw)
    d = ImageDraw.Draw(bg)
    s = W / 3200
    d.text((40 * s, 50 * s), "4BHK, Patna: bird's-eye view, roof off", font=font(int(54 * s), True), fill=INK, anchor="lm")
    out = ROOT / "out" / f"topview_persp{sfx}.png"
    bg.convert("RGB").save(out)
    print("WROTE", out.relative_to(ROOT), bg.size)


if __name__ == "__main__":
    t = "--test" in sys.argv
    ortho(t)
    persp(t)
