"""dimensions.toml loader: the only place numbers come from.

Works in Blender's Python and in plain Python (no bpy import), so the checks in
blender/tools/ use exactly the same parsing as the build.

    import dims
    D = dims.load()
    D.levels.ceiling          # 3.048  (metres)
    D.wall["kitchen_N"].rect  # (x0, y0, x1, y1) in metres
    D.L("12'-2\\"")            # 3.7084

Lengths in the TOML are ft-in strings exactly as the plan writes them:
  "12'-2\\""  "12'"  "4½\\""  "1'-0½\\""  "-1'-8\\""  "1/16\\""  "0\\""
Any string of that form anywhere in the file is converted to metres; everything
else (ids, names, kinds) is left as it is.
"""
from __future__ import annotations

import math
import pathlib
import re
import tomllib
from dataclasses import dataclass, field
from types import SimpleNamespace

ROOT = pathlib.Path(__file__).resolve().parents[2]
TOML = ROOT / "dimensions.toml"

FT = 0.3048
INCH = FT / 12

_FRAC = {"½": 1 / 2, "¼": 1 / 4, "¾": 3 / 4, "⅛": 1 / 8, "⅜": 3 / 8, "⅝": 5 / 8, "⅞": 7 / 8}
_LEN = re.compile(
    r"""^\s*(?P<sign>-)?\s*
        (?:(?P<ft>\d+)')?                       # feet
        (?:\s*-?\s*
           (?P<inch>\d+(?:\.\d+)?)?             # whole inches
           \s*(?P<frac>[½¼¾⅛⅜⅝⅞]|\d+/\d+)?      # fraction
           ")?                                  # inch mark
        \s*$""",
    re.X,
)


def parse_len(s: str) -> float | None:
    """ft-in string -> metres, or None if `s` is not a length."""
    if not isinstance(s, str):
        return None
    t = s.strip()
    if t in ("0", "-0"):
        return 0.0
    m = _LEN.match(t)
    if not m or not (m["ft"] or m["inch"] or m["frac"]):
        return None
    if '"' not in t and m["ft"] is None:
        return None
    inches = 0.0
    if m["ft"]:
        inches += int(m["ft"]) * 12
    if m["inch"]:
        inches += float(m["inch"])
    if m["frac"]:
        f = m["frac"]
        if f in _FRAC:
            inches += _FRAC[f]
        else:
            a, b = f.split("/")
            inches += int(a) / int(b)
    v = inches * INCH
    return -v if m["sign"] else v


def L(s) -> float:
    """Like parse_len, but raises on anything that is not a length."""
    if isinstance(s, (int, float)):
        return float(s)
    v = parse_len(s)
    if v is None:
        raise ValueError(f"not a length: {s!r}")
    return v


def fmt(m: float, step: int = 8) -> str:
    """metres -> ft-in string, rounded to 1/step inch (default 1/8")."""
    sign = "-" if m < 0 else ""
    total = round(abs(m) / INCH * step) / step
    ft = int(total // 12)
    inch = total - ft * 12
    whole = int(inch)
    frac = inch - whole
    fr = {0.5: "½", 0.25: "¼", 0.75: "¾", 0.125: "⅛", 0.375: "⅜", 0.625: "⅝", 0.875: "⅞"}.get(round(frac, 3), "")
    if frac and not fr:
        fr = f"+{frac:.3f}"
    if ft and (whole or fr):
        return f"{sign}{ft}'-{whole}{fr}\""
    if ft:
        return f"{sign}{ft}'-0\""
    if whole:
        return f"{sign}{whole}{fr}\""
    return f"{sign}{fr}\"" if fr else "0\""


def _conv(v):
    """Recursively convert ft-in strings to metres; dicts -> SimpleNamespace."""
    if isinstance(v, dict):
        return SimpleNamespace(**{k: _conv(x) for k, x in v.items()})
    if isinstance(v, list):
        return [_conv(x) for x in v]
    if isinstance(v, str):
        p = parse_len(v)
        return p if p is not None else v
    return v


@dataclass
class Wall:
    id: str
    start: tuple[float, float]
    end: tuple[float, float]
    thickness: float
    cls: str
    rooms: list[str]
    openings: list["Opening"] = field(default_factory=list)

    @property
    def axis(self) -> str:
        """'x' if the wall runs along X, else 'y'."""
        return "x" if abs(self.end[0] - self.start[0]) >= abs(self.end[1] - self.start[1]) else "y"

    @property
    def length(self) -> float:
        return math.dist(self.start, self.end)

    @property
    def rect(self) -> tuple[float, float, float, float]:
        (x0, y0), (x1, y1), h = self.start, self.end, self.thickness / 2
        if self.axis == "x":
            return (min(x0, x1), y0 - h, max(x0, x1), y0 + h)
        return (x0 - h, min(y0, y1), x0 + h, max(y0, y1))

    def along(self, offset: float) -> float:
        """Absolute coordinate (x or y) of a point `offset` along the wall."""
        i = 0 if self.axis == "x" else 1
        return self.start[i] + offset


@dataclass
class Opening:
    id: str
    wall: Wall
    offset: float
    width: float
    sill: float
    head: float
    kind: str
    raw: SimpleNamespace

    @property
    def a0(self) -> float:
        return self.wall.along(self.offset)

    @property
    def a1(self) -> float:
        return self.wall.along(self.offset + self.width)

    def get(self, name, default=None):
        return getattr(self.raw, name, default)


@dataclass
class Room:
    id: str
    name: str
    polygon: list[tuple[float, float]]
    floor: str
    wall: str
    ceiling: float
    cove: SimpleNamespace | None
    outdoor: bool
    open_edges: list[str]

    def contains(self, x: float, y: float) -> bool:
        return point_in_poly(x, y, self.polygon)

    @property
    def bbox(self):
        xs = [p[0] for p in self.polygon]
        ys = [p[1] for p in self.polygon]
        return (min(xs), min(ys), max(xs), max(ys))

    @property
    def area(self) -> float:
        a = 0.0
        pts = self.polygon
        for i in range(len(pts)):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % len(pts)]
            a += x0 * y1 - x1 * y0
        return abs(a) / 2


@dataclass
class Beam:
    id: str
    start: tuple[float, float]
    end: tuple[float, float]
    width: float

    @property
    def rect(self):
        (x0, y0), (x1, y1), h = self.start, self.end, self.width / 2
        if abs(x1 - x0) >= abs(y1 - y0):
            return (min(x0, x1), y0 - h, max(x0, x1), y0 + h)
        return (x0 - h, min(y0, y1), x0 + h, max(y0, y1))


def point_in_poly(x: float, y: float, poly) -> bool:
    inside = False
    n = len(poly)
    for i in range(n):
        x0, y0 = poly[i]
        x1, y1 = poly[(i + 1) % n]
        if (y0 > y) != (y1 > y):
            xc = x0 + (y - y0) * (x1 - x0) / (y1 - y0)
            if x < xc:
                inside = not inside
    return inside


def in_rect(x: float, y: float, r, pad: float = 0.0) -> bool:
    return r[0] - pad <= x <= r[2] + pad and r[1] - pad <= y <= r[3] + pad


class Dims:
    def __init__(self, path: pathlib.Path = TOML):
        self.path = pathlib.Path(path)
        with open(self.path, "rb") as f:
            self.raw = tomllib.load(f)
        r = self.raw
        self.meta = _conv(r["meta"])
        self.levels = _conv(r["levels"])
        self.wall_classes = _conv(r["walls"])
        self.doors = _conv(r["doors"])
        self.windows = _conv(r["windows"])
        self.roof = _conv(r["roof"])
        self.sun = _conv(r["sun"])
        self.lighting = _conv(r["lighting"])
        self.exterior = _conv(r["exterior"])
        self.build = _conv(r["build"])
        self.finishes = {k: _conv(v) for k, v in r["finishes"].items()}
        self.chains = [_conv(c) for c in r.get("chain", [])]
        self.spans = [_conv(s) for s in r.get("span", [])]
        self.crosscheck = r.get("crosscheck", {})
        self.plan_labels = r["plan_labels"]["labels"]

        self.walls: list[Wall] = []
        for w in r["wall"]:
            self.walls.append(Wall(w["id"], tuple(map(L, w["start"])), tuple(map(L, w["end"])),
                                   L(w["thickness"]), w["class"], list(w["rooms"])))
        self.wall = {w.id: w for w in self.walls}

        self.openings: list[Opening] = []
        for o in r["opening"]:
            w = self.wall[o["wall"]]
            op = Opening(o["id"], w, L(o["offset"]), L(o["width"]), L(o["sill"]), L(o["head"]),
                         o["kind"], _conv(o))
            w.openings.append(op)
            self.openings.append(op)
        self.opening = {o.id: o for o in self.openings}

        self.rooms: list[Room] = []
        for rm in r["room"]:
            self.rooms.append(Room(rm["id"], rm["name"], [tuple(map(L, p)) for p in rm["polygon"]],
                                   rm["floor"], rm["wall"], L(rm["ceiling"]),
                                   _conv(rm["cove"]) if "cove" in rm else None,
                                   bool(rm.get("outdoor", False)), list(rm.get("open_edges", []))))
        self.room = {x.id: x for x in self.rooms}

        self.beams = [Beam(b["id"], tuple(map(L, b["start"])), tuple(map(L, b["end"])), L(b["width"]))
                      for b in r.get("beam", [])]
        self.beam = {b.id: b for b in self.beams}

    # convenience -------------------------------------------------------------
    L = staticmethod(L)
    fmt = staticmethod(fmt)

    def furniture(self, room: str) -> SimpleNamespace:
        return _conv(self.raw["furniture"][room])

    def room_at(self, x: float, y: float) -> Room | None:
        for rm in self.rooms:
            if rm.contains(x, y):
                return rm
        return None

    def wall_at(self, x: float, y: float) -> Wall | None:
        for w in self.walls:
            if in_rect(x, y, w.rect):
                return w
        return None

    def ref(self, s: str) -> float:
        """Resolve a span end: 'x=<len>', 'wall:<id>:x0', 'beam:<id>:y1', 'opening:<id>:a0'."""
        if s[:2] in ("x=", "y="):
            return L(s[2:])
        kind, ident, part = s.split(":")
        if kind == "opening":
            return getattr(self.opening[ident], part)
        obj = self.wall[ident] if kind == "wall" else self.beam[ident]
        return obj.rect[{"x0": 0, "y0": 1, "x1": 2, "y1": 3}[part]]


_CACHE: dict[str, Dims] = {}


def load(path: pathlib.Path | str = TOML) -> Dims:
    key = str(path)
    if key not in _CACHE:
        _CACHE[key] = Dims(pathlib.Path(path))
    return _CACHE[key]
