"""Side-by-sides: reference image | Cycles render, with a caption bar.

    .venv/bin/python blender/tools/pairs.py --room kitchen

Writes out/pairs/<room>/<ref stem>.png for each rendered view (rooms with no
reference image get the captioned render alone), and
out/pairs/<room>/_sheet.png with all pairs stacked for a one-look review.
Captions come from the render's .json sidecar and blender/views.toml
(`note`, and `differs`: what still differs from the reference and why).
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys
import textwrap
import tomllib

from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "blender" / "lib"))
import dims  # noqa: E402

GAP = 8
BG = (24, 22, 20)
FG = (236, 230, 220)
DIM = (170, 162, 150)


def font(size, bold=False):
    for path in (("/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Arial.ttf"),
                 "/System/Library/Fonts/Helvetica.ttc", "/Library/Fonts/Arial.ttf"):
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            continue
    return ImageFont.load_default()


def caption_lines(room, name, v, meta):
    pos = meta["position"]
    cam = (f"camera VIEW_{name}: x {pos[0]}, y {pos[1]}, eye {pos[2]}, heading {meta['heading_deg']:.0f}°, "
           f"lens {meta['lens_mm']:.1f} mm (36 mm sensor), shift x {meta['shift_x']:.3f} y {meta['shift_y']:.3f}, level camera")
    dev = meta.get("device", "METAL Apple GPU").split(" ", 1)
    dev_txt = {"OPTIX": "OptiX", "METAL": "Metal", "CUDA": "CUDA", "CPU": "CPU"}.get(dev[0], dev[0]) + (f" {dev[1]}" if len(dev) > 1 else "")
    rend = (f"Cycles ({dev_txt}): adaptive, noise {meta['noise_threshold']:.3g}, max {meta['max_samples']} samples, "
            f"OIDN; {meta['resolution'][0]}x{meta['resolution'][1]}; {meta['seconds']:.0f} s")
    out = [(f"{room.upper()}  ·  reference: {pathlib.Path(v['ref']).name}", True),
           (cam, False), (rend, False)]
    if v.get("note"):
        out.append(("note: " + v["note"], False))
    if v.get("differs"):
        out.append(("differs: " + v["differs"], False))
    return out


def make_single(render_path, lines, out_path):
    """Rooms with no reference image: the render alone, with the same caption bar."""
    ren = Image.open(render_path).convert("RGB")
    W, H = ren.size
    size = max(14, W // 110)
    f_b, f_r = font(size + 2, True), font(size)
    chars = max(40, int(W / (size * 0.52)))
    wrapped = [(ln, bold) for text, bold in lines for ln in textwrap.wrap(text, chars)]
    line_h = int(size * 1.45)
    img = Image.new("RGB", (W, size * 2 + H + size + line_h * len(wrapped) + size), BG)
    d = ImageDraw.Draw(img)
    d.text((size // 2, size // 3), "RENDER (this model): no reference image for this space", font=f_b, fill=DIM)
    img.paste(ren, (0, size * 2))
    y = size * 2 + H + size
    for ln, bold in wrapped:
        d.text((size, y), ln, font=f_b if bold else f_r, fill=FG)
        y += line_h
    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path, optimize=True)
    return img


def make_pair(ref_path, render_path, lines, out_path):
    ref = Image.open(ref_path).convert("RGB")
    ren = Image.open(render_path).convert("RGB")
    H = max(ref.height, ren.height)
    ref = ref.resize((round(ref.width * H / ref.height), H), Image.LANCZOS)
    ren = ren.resize((round(ren.width * H / ren.height), H), Image.LANCZOS)
    W = ref.width + GAP + ren.width
    size = max(14, W // 110)
    f_b, f_r = font(size + 2, True), font(size)
    chars = max(40, int(W / (size * 0.52)))
    wrapped = []
    for text, bold in lines:
        for i, ln in enumerate(textwrap.wrap(text, chars)):
            wrapped.append((ln, bold, i > 0))
    line_h = int(size * 1.45)
    cap_h = line_h * len(wrapped) + size * 2
    img = Image.new("RGB", (W, H + cap_h + size * 2), BG)
    d = ImageDraw.Draw(img)
    d.text((size // 2, size // 3), "REFERENCE", font=f_b, fill=DIM)
    d.text((ref.width + GAP + size // 2, size // 3), "RENDER (this model)", font=f_b, fill=DIM)
    top = size * 2
    img.paste(ref, (0, top))
    img.paste(ren, (ref.width + GAP, top))
    y = top + H + size
    for ln, bold, cont in wrapped:
        d.text((size, y), ln, font=f_b if bold else f_r, fill=FG if bold or not cont else FG)
        y += line_h
    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path, optimize=True)
    return img


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--room", required=True)
    ap.add_argument("--renders", default=None, help="render folder (default out/renders/<room>)")
    args = ap.parse_args()
    with open(ROOT / "blender" / "views.toml", "rb") as f:
        V = tomllib.load(f)["view"]
    rdir = pathlib.Path(args.renders) if args.renders else ROOT / "out" / "renders" / args.room
    odir = ROOT / "out" / "pairs" / args.room
    pairs = []
    for name, v in V.items():
        if v["room"] != args.room:
            continue
        stem = pathlib.Path(v["ref"]).stem
        ren = rdir / f"{stem}.png"
        meta_p = ren.with_suffix(".json")
        if not ren.exists() or not meta_p.exists():
            print(f"  missing render for {stem}")
            continue
        meta = json.loads(meta_p.read_text())
        lines = caption_lines(args.room, name, v, meta)
        if not (ROOT / v["ref"]).exists():          # rooms with no reference image: the captioned render only
            lines[0] = (f"{args.room.upper()}  ·  view {stem} (no reference image)", True)
            img = make_single(ren, lines, odir / f"{stem}.png")
        else:
            img = make_pair(ROOT / v["ref"], ren, lines, odir / f"{stem}.png")
        pairs.append(img)
        print(f"  wrote {(odir / f'{stem}.png').relative_to(ROOT)}  ({img.width}x{img.height})")
    if pairs:
        Wmax = 2400
        rows = [p.resize((Wmax, round(p.height * Wmax / p.width)), Image.LANCZOS) for p in pairs]
        sheet = Image.new("RGB", (Wmax, sum(r.height for r in rows) + GAP * (len(rows) - 1)), BG)
        y = 0
        for r in rows:
            sheet.paste(r, (0, y))
            y += r.height + GAP
        sheet.save(odir / "_sheet.png", optimize=True)
        print(f"  wrote {(odir / '_sheet.png').relative_to(ROOT)}  ({sheet.width}x{sheet.height}, {len(rows)} pairs)")
    _ = dims
    return 0


if __name__ == "__main__":
    sys.exit(main())
