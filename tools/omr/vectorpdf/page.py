"""One page's drawn shapes: staves, systems, barlines, stems, beams, ledger lines, curves, words."""
from __future__ import annotations

from dataclasses import dataclass, field

from .glyphs import MUSIC_FONTS, Fonts, read_glyphs

FLAT = 0.06  # pt: a line this level is horizontal (or this upright, vertical)


@dataclass
class Staff:
    ys: list  # five line ys, top first
    x0: float
    x1: float

    @property
    def sp(self):
        return (self.ys[4] - self.ys[0]) / 4

    def step(self, y):
        """Steps above the middle line (a line and the next space are one step apart)."""
        return (self.ys[2] - y) / (self.sp / 2)


@dataclass
class Barline:
    x: float
    heavy: bool = False
    double: bool = False
    x_left: float = 0.0
    x_right: float = 0.0


@dataclass
class System:
    staves: list
    barlines: list = field(default_factory=list)
    x0: float = 0.0


@dataclass
class Beam:
    x0: float
    x1: float
    y0: float
    y1: float

    def y(self, x):
        t = 0 if self.x1 == self.x0 else (x - self.x0) / (self.x1 - self.x0)
        return self.y0 + t * (self.y1 - self.y0)


@dataclass
class Curve:
    x0: float
    y0: float
    x1: float
    y1: float
    ymid: float
    segments: str

    @property
    def over(self):
        return self.ymid < (self.y0 + self.y1) / 2


@dataclass
class Word:
    text: str
    x0: float
    y0: float
    x1: float
    y1: float
    size: float


@dataclass
class Page:
    number: int
    glyphs: list
    systems: list
    vertical: list  # (x, y0, y1, width)
    ledgers: list  # (x0, x1, y)
    beams: list
    curves: list
    wedge_lines: list
    words: list
    other: list


def _staves(h):
    """Five long, level, evenly spaced lines that start and stop together."""
    rows, found = [], []
    for x0, x1, y, _ in h:
        for r in rows:
            if abs(r[0] - x0) < 1 and abs(r[1] - x1) < 1:
                r[2].append(y)
                break
        else:
            rows.append((x0, x1, [y]))
    for x0, x1, all_ys in rows:
        ys, i = [], 0
        for y in sorted(all_ys):
            if not ys or y - ys[-1] > 0.05:
                ys.append(y)
        while i + 4 < len(ys):
            five = ys[i:i + 5]
            gaps = [b - a for a, b in zip(five, five[1:])]
            if max(gaps) - min(gaps) < 0.2 and 1.5 < gaps[0] < 12 and x1 - x0 > 20 * gaps[0]:
                found.append(Staff(five, x0, x1))
                i += 5
            else:
                i += 1
    return sorted(found, key=lambda s: s.ys[0])


def _systems(staves, vertical):
    """Staves joined by one line at their left edge are one system."""
    out, left = [], list(staves)
    while left:
        top = left[0]
        reach = max((y1 for x, y0, y1, _ in vertical
                     if abs(x - top.x0) < top.sp and y0 <= top.ys[0] + 0.5), default=top.ys[4])
        group = [s for s in left if s.ys[4] <= reach + 0.5] or [top]
        out.append(System(group, x0=top.x0))
        left = [s for s in left if s not in group]
    return out


def _barlines(system, vertical):
    """An upright line over the whole height of EVERY staff of the system, at one x."""
    sp = system.staves[0].sp
    xs = {}
    for k, s in enumerate(system.staves):
        for x, y0, y1, w in vertical:
            if y0 <= s.ys[0] + 0.3 and y1 >= s.ys[4] - 0.3 and s.x0 + sp < x <= s.x1 + 1:
                xs.setdefault(round(x, 1), {}).setdefault(k, w)
    full = []
    for x in sorted(xs):
        near = {}
        for x2 in xs:
            if abs(x2 - x) < 0.15 + 1e-6:
                near.update(xs[x2])
        if len(near) == len(system.staves) and (not full or x - full[-1][0] > 0.2):
            full.append((x, max(near.values())))
    thin = min((w for _, w in full), default=0.5)
    bars = []
    for x, w in full:
        heavy = w > 2 * thin
        if bars and x - bars[-1].x_right < 1.2 * sp:
            bars[-1].x_right, bars[-1].double = x, True
            bars[-1].heavy |= heavy
        else:
            bars.append(Barline(x, heavy, False, x, x))
    return bars


def read_page(doc, number: int, fonts: Fonts) -> Page:
    page = doc[number]
    horizontal, vertical, diagonal, beams, curves, other = [], [], [], [], [], []
    for g in page.get_drawings():
        kinds = "".join(i[0] for i in g["items"])
        if g["type"] == "s":
            for it in g["items"]:
                if it[0] != "l":
                    other.append((it[0], tuple(g["rect"])))
                    continue
                a, b = it[1], it[2]
                w = g["width"] or 0
                if abs(a.y - b.y) < FLAT:
                    horizontal.append((min(a.x, b.x), max(a.x, b.x), a.y, w))
                elif abs(a.x - b.x) < FLAT:
                    vertical.append((a.x, min(a.y, b.y), max(a.y, b.y), w))
                else:
                    diagonal.append((a.x, a.y, b.x, b.y) if a.x < b.x else (b.x, b.y, a.x, a.y))
            continue
        pts = _points(g["items"])
        if "c" in kinds:
            lo, hi = min(pts, key=lambda p: p[0]), max(pts, key=lambda p: p[0])
            ends = _tips(g["items"], lo[0], hi[0])
            mid = [p[1] for p in pts if lo[0] + 0.25 * (hi[0] - lo[0]) < p[0] < hi[0] - 0.25 * (hi[0] - lo[0])]
            curves.append(Curve(lo[0], ends[0], hi[0], ends[1], sum(mid) / len(mid) if mid else lo[1], kinds))
            continue
        quad = _quad(pts)
        if quad:
            beams.append(quad)
        else:
            other.append((kinds, tuple(g["rect"])))
    staves = _staves(horizontal)
    systems = _systems(staves, vertical)
    for s in systems:
        s.barlines = _barlines(s, vertical)
    line_ys = {(round(s.x0), round(y, 1)) for s in staves for y in s.ys}
    ledgers = [(a, b, y) for a, b, y, _ in horizontal if (round(a), round(y, 1)) not in line_ys]
    sp = staves[0].sp if staves else 4
    # brackets, braces and filled barlines are not music: they stand left of the staves
    edge = min((s.x0 for s in staves), default=0)
    curves = [c for c in curves if c.x0 > edge + 0.2 * sp or c.x1 > edge + 3 * sp]
    # a filled upright box as tall as a staff is a heavy barline drawn as a shape
    words = []
    for b in page.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            for s in l["spans"]:
                if s["text"].strip() and not any(m in s["font"].lower() for m in MUSIC_FONTS):
                    words.append(Word(s["text"].strip(), *s["bbox"], s["size"]))
    return Page(number, read_glyphs(page, fonts), systems, vertical, ledgers, beams, curves, diagonal, words, other)


def _points(items):
    pts = []
    for it in items:
        if it[0] == "re":
            r = it[1]
            pts += [(r.x0, r.y0), (r.x1, r.y0), (r.x1, r.y1), (r.x0, r.y1)]
        elif it[0] == "qu":
            pts += [(p.x, p.y) for p in (it[1].ul, it[1].ur, it[1].lr, it[1].ll)]
        else:
            pts += [(p.x, p.y) for p in it[1:]]
    return pts


def _tips(items, x0, x1):
    pts = [(p.x, p.y) for it in items for p in ((it[1], it[-1]) if it[0] in "cl" else ())]
    left = [p[1] for p in pts if p[0] - x0 < 0.08 * (x1 - x0) + 0.5]
    right = [p[1] for p in pts if x1 - p[0] < 0.08 * (x1 - x0) + 0.5]
    return sum(left) / len(left) if left else pts[0][1], sum(right) / len(right) if right else pts[-1][1]


def _quad(pts):
    """A beam: four corners, upright at both ends, longer than it is thick."""
    u = []
    for p in pts:
        if not any(abs(p[0] - q[0]) < 0.02 and abs(p[1] - q[1]) < 0.02 for q in u):
            u.append(p)
    if len(u) != 4:
        return None
    u.sort()
    (xa, ya), (xb, yb), (xc, yc), (xd, yd) = u
    if abs(xa - xb) > 0.3 or abs(xc - xd) > 0.3 or xc - xa < 1.2:
        return None
    if xc - xa < abs(ya - yb):
        return None
    return Beam(xa, xd, (ya + yb) / 2, (yc + yd) / 2)
