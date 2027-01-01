"""Shapes to music: which notes share a stem, what each is worth, its pitch, and when it sounds.

Every value is taken from the shape itself (head, flags, beams, dots). The bar sum and the other
staves of the system only CHECK a bar or place its notes in time; they never change a value.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from fractions import Fraction as F
from itertools import product

LETTERS = "CDEFGAB"
SHARPS, FLATS = "FCGDAEB", "BEADGCF"
CLEFS = {"clef_g": ("G", 4, 4), "clef_f": ("F", 3, 3), "clef_f8": ("F", 2, 3), "clef_c": ("C", 4, 0)}
REST = {"rest_whole": F(4), "rest_half": F(2), "rest_quarter": F(1), "rest_8": F(1, 2), "rest_16": F(1, 4),
        "rest_32": F(1, 8)}
HEAD = {"head_black": F(1), "head_half": F(2), "head_whole": F(4)}
ACC = {"flat": -1, "natural": 0, "sharp": 1, "double_sharp": 2}
DYNAMICS = {"dyn_f": "f", "dyn_p": "p", "dyn_sf": "sf", "dyn_fp": "fp", "dyn_ff": "ff", "dyn_mfp": "mfp",
            "dyn_pp": "pp", "dyn_s": "s"}


@dataclass
class Head:
    g: object
    step: int  # steps above the middle line
    letter: str = ""
    octave: int = 0
    alter: int = 0
    sign: object = None  # the accidental printed before it
    tie_start: bool = False
    tie_stop: bool = False


@dataclass
class Event:
    x: float
    heads: list  # empty for a rest
    base: F  # written value before dots
    dots: int = 0
    stem: str = ""  # "up", "down" or ""
    stem_x: float = 0.0
    beams: list = field(default_factory=list)
    flags: int = 0
    grace: bool = False
    bar_rest: bool = False
    tremolo: int = 0
    marks: list = field(default_factory=list)  # staccato, tenuto, trill, fermata
    y: float = 0.0
    onset: F = None
    voice: int = 1
    voice_hint: int = 0
    ratio: F = F(1)
    alternate_end: str = ""
    tuplet: str = ""  # "start" or "stop"
    alternate: int = 0  # beams of a tremolo between two notes
    slurs: list = field(default_factory=list)  # (number, "start"/"stop", "above"/"below")

    @property
    def dur(self):
        return self.base * (2 - F(1, 2 ** self.dots)) * self.ratio


@dataclass
class StaffBar:
    events: list
    clefs: list  # (x, Clef)
    key: int
    status: str = "read"  # read | placed | red
    why: str = ""
    length: F = None
    directions: list = field(default_factory=list)  # (onset or None, kind, text)


@dataclass
class Bar:
    x0: float
    x1: float
    page: int
    system: int
    staves: list
    meter: tuple = None  # printed here
    length: F = None
    meter_length: F = None
    repeat_start: bool = False
    repeat_end: bool = False
    final: bool = False
    double: bool = False
    words: list = field(default_factory=list)
    rehearsal: str = ""
    time_symbol: str = ""
    signature: tuple = None  # the meter in force, and how it is drawn


def pitch(step, clef):
    """Letter and octave of a place on the staff; `clef` = (letter, octave, step of its line)."""
    n = LETTERS.index(clef[0]) + 7 * clef[1] + step - clef[2]
    return LETTERS[n % 7], n // 7


def clef_of(g, staff):
    letter, octave, _ = CLEFS[g.name]
    return letter, octave, round(staff.step(g.y)), g.name


def key_run(signs, staff, clef, heads, old):
    """The signs that are a key signature: the fixed order, standing clear of any note."""
    kept, kind = [], None
    for g in signs:
        if kept and kept[-1].name == g.name and g.x - kept[-1].x > 2 * staff.sp:
            break  # the signs of a key stand 1.0-1.3 spaces apart; the next note's own sign stood 3.5 or more away
        letter = pitch(round(staff.step(g.y)), clef)[0]
        near = [h for h in heads if abs(h.y - g.y) < 0.3 * staff.sp and 0 < h.left - g.right < 1.1 * staff.sp]
        if near:
            break
        if g.name == "natural" and kind is None:
            order = FLATS if old < 0 else SHARPS
            if old and letter in order[:abs(old)]:
                kept.append(g)
                continue
            break
        order = {"flat": FLATS, "sharp": SHARPS}.get(g.name)
        n = sum(k.name == g.name for k in kept)
        if order is None or (kind and kind != g.name) or n > 6 or order[n] != letter:
            break
        kind = g.name
        kept.append(g)
    n = sum(k.name == kind for k in kept) if kind else 0
    return kept, (-n if kind == "flat" else n)


class SystemReader:
    """Reads one system into bars. `used` collects every mark that was given a meaning."""

    def __init__(self, page, system, index, carry):
        self.page, self.system, self.index, self.carry = page, system, index, carry
        self.used, self.notes = set(), []
        lo = [s.ys[0] for s in system.staves]
        tops = [s for other in page.systems for s in other.staves]
        above = max((s.ys[4] for s in tops if s.ys[4] < lo[0]), default=0)
        below = min((s.ys[0] for s in tops if s.ys[0] > system.staves[-1].ys[4]), default=10 ** 6)
        self.y0 = (above + lo[0]) / 2 if above else 0
        self.y1 = (below + system.staves[-1].ys[4]) / 2 if below < 10 ** 6 else 10 ** 6
        self.glyphs = [g for g in page.glyphs if self.y0 <= g.y < self.y1]

    # -- which staff -------------------------------------------------------
    def nearest(self, y):
        return min(range(len(self.system.staves)),
                   key=lambda k: max(self.system.staves[k].ys[0] - y, y - self.system.staves[k].ys[4], 0))

    def head_staff(self, g):
        """The ledger lines name the owner: every line between the staff and the head is drawn."""
        fits = []
        for k, s in enumerate(self.system.staves):
            step = s.step(g.y)
            if abs(step - round(step)) > 0.25 or abs(step) > 20:
                continue
            need = range(6, int(abs(round(step))) + 1, 2)
            sign = 1 if step > 0 else -1
            cx = (g.left + g.right) / 2
            if all(any(a - 0.1 * s.sp <= cx <= b + 0.1 * s.sp and abs(y - (s.ys[2] - sign * n * s.sp / 2)) < 0.15 * s.sp
                       for a, b, y in self.page.ledgers) for n in need):
                fits.append((abs(step), k))
        if fits:
            return min(fits)[1], True
        return self.nearest(g.y), False

    # -- events --------------------------------------------------------------
    def read(self):
        sp = self.system.staves[0].sp
        heads = [[] for _ in self.system.staves]
        for g in self.glyphs:
            if g.name in HEAD:
                k, sure = self.head_staff(g)
                heads[k].append(g)
                if not sure:
                    self.notes.append((g, "head with no staff whose ledger lines reach it"))
        bars_x = [(b.x_left, b.x_right) for b in self.system.barlines]
        if not bars_x:
            return []
        for g in self.glyphs:  # a key or meter after the last barline only warns of the next line's
            if g.left > bars_x[-1][1] and g.name in ACC:
                self.used.add(id(g))
        edges = [self.system.x0] + [b[1] for b in bars_x]
        ends = [b[0] for b in bars_x]
        bar_lines = {round(x, 1) for b in self.system.barlines for x in (b.x_left, b.x_right)}
        self.stems = [v for v in self.page.vertical if self.y0 <= v[1] < self.y1
                      and round(v[0], 1) not in bar_lines and v[0] > self.system.x0 + 0.5 * sp]
        bars = [Bar(a, b, self.page.number, self.index, []) for a, b in zip(edges, ends)]
        self.repeats(bars)
        keys = self.keys(heads, bars)
        per_staff = [self.read_staff(k, heads[k], bars, keys[k]) for k in range(len(self.system.staves))]
        for i, bar in enumerate(bars):
            bar.staves = [p[i] for p in per_staff]
        self.meters(bars)
        if len(bars) > 1 and not any(e for s in bars[0].staves for e in s.events):
            # a repeat or double bar printed right after the clefs opens the line; it is not a bar
            bars[1].repeat_start |= bars[0].repeat_start
            bars[1].meter = bars[1].meter or bars[0].meter
            bars[1].time_symbol = bars[1].time_symbol or bars[0].time_symbol
            bars = bars[1:]
        return bars

    def staff_clefs(self, k):
        staff = self.system.staves[k]
        mine = [g for g in self.glyphs if g.name not in HEAD and self.nearest(g.y) == k]
        clefs = sorted((g for g in mine if g.name in CLEFS), key=lambda g: g.x)
        self.used.update(map(id, clefs))
        clef_at = [(g.x, clef_of(g, staff)) for g in clefs]
        if not clef_at:
            self.notes.append((None, f"staff {k}: no clef"))
            clef_at = [(0, self.carry["clef"].get(k, ("G", 4, -2, "clef_g")))]
        return mine, clef_at

    def keys(self, heads, bars):
        """Per staff, the key of each bar and the signs that print it: after the clef that opens the line, or
        after a barline. A change inside a line is printed on every staff at one bar; on one staff alone the
        signs are the next note's own."""
        staves = self.system.staves
        keys, signs_of = [[] for _ in staves], [set() for _ in staves]
        clefs = [self.staff_clefs(k) for k in range(len(staves))]
        for i, bar in enumerate(bars):
            found = []
            for k, staff in enumerate(staves):
                mine, clef_at = clefs[k]
                first = min([g.left for g in heads[k] if bar.x0 < g.x < bar.x1]
                            + [g.left for g in mine if g.name in REST and bar.x0 < g.x < bar.x1] + [bar.x1])
                zone = sorted((g for g in self.glyphs if g.name in ACC and abs(staff.step(g.y)) <= 6
                               and g.size > 3.2 * staff.sp and bar.x0 - 0.1 < g.x < first), key=lambda g: g.x)
                clef = ([c for x, c in clef_at if x <= first + 0.1][-1:] or [clef_at[0][1]])[0]
                found.append(key_run(zone, staff, clef, heads[k], keys[k][-1] if i else 0))
            # key signatures line up down the page; a lone sign further along is the next note's own
            left = min((kept[0].x for kept, _ in found if kept), default=0)
            found = [(kept, n) if kept and kept[0].x < left + 2 * staves[0].sp else ([], 0) for kept, n in found]
            shown = [bool(kept) for kept, _ in found]
            signed = [k for k in range(len(staves)) if i and keys[k][-1]]
            change = i == 0 or (all(shown[k] for k in signed) if signed else 2 * sum(shown) > len(shown))
            for k, (kept, n) in enumerate(found):
                if change and (kept or i == 0):
                    keys[k].append(n)
                    signs_of[k].update(map(id, kept))
                else:
                    keys[k].append(keys[k][-1])
        return [(clefs[k], keys[k], signs_of[k]) for k in range(len(staves))]

    def read_staff(self, k, head_glyphs, bars, known):
        staff = self.system.staves[k]
        (mine, clef_at), keys, key_signs = known

        def clef(x):
            return [c for cx, c in clef_at if cx <= x + 0.1][-1:] or [clef_at[0][1]]

        self.used |= key_signs

        events = self.stemmed(staff, head_glyphs) + self.rests(staff, mine)
        self.dots(staff, mine, events)
        self.tuplets(staff, k, events)
        self.signs([g for g in self.glyphs if g.name in ACC and id(g) not in key_signs], staff, events)
        self.marks(staff, mine, events)
        out = []
        for i, bar in enumerate(bars):
            inside = sorted((e for e in events if bar.x0 < e.x < bar.x1), key=lambda e: e.x)
            self.pitches(inside, clef, keys[i])
            out.append(StaffBar(inside, [(x, c) for x, c in clef_at if bar.x0 - 0.1 < x < bar.x1], keys[i]))
        lost = [e for e in events if not any(b.x0 < e.x < b.x1 for b in bars)]
        for e in lost:
            self.notes.append((e.heads[0].g if e.heads else None, "a note or rest outside every bar"))
        self.carry["clef"][k] = clef_at[-1][1]
        return out

    def own_stems(self, glyphs, sp):
        """The stems each head stands on. A stem rises from a head's right side and falls from its left; where notes
        are packed tight a head also touches the next note's stem, and the wrong side gives that away."""
        tol, touch, free = 0.22 * sp, {}, {}
        for g in glyphs:
            touch[id(g)] = [] if g.name == "head_whole" else [
                s for s in self.stems if s[1] - 0.45 * sp <= g.y <= s[2] + 0.45 * sp
                and min(abs(s[0] - g.left), abs(s[0] - g.right)) < tol]
            for s in touch[id(g)]:
                free.setdefault(s, []).append(g.y)
        rises = {s: min(ys) - s[1] > s[2] - max(ys) for s, ys in free.items()}
        for key, g in ((id(g), g) for g in glyphs):
            right = [s for s in touch[key] if rises[s] == (abs(s[0] - g.right) < abs(s[0] - g.left))]
            if right and len(right) < len(touch[key]):
                touch[key] = right
        return touch

    def stemmed(self, staff, glyphs):
        sp, events, by_stem, loose = staff.sp, [], {}, []
        on = self.own_stems(glyphs, sp)
        for g in glyphs:
            self.used.add(id(g))
            touch = on[id(g)]
            if not touch:
                loose.append(g)
            for s in touch:
                key = next((x for x in by_stem if abs(x - s[0]) < 0.06 * sp), s[0])
                by_stem.setdefault(key, []).append((g, s))
        for x, pairs in by_stem.items():
            # one x may hold an upper and a lower voice's stem: split into touching pieces
            for group in _joined(pairs, sp):
                hs = {}
                for g, _ in group:
                    hs.setdefault((round(staff.step(g.y)), g.name), Head(g, round(staff.step(g.y))))
                hs = list(hs.values())
                y0, y1 = min(s[1] for _, s in group), max(s[2] for _, s in group)
                top, bottom = min(h.g.y for h in hs), max(h.g.y for h in hs)
                direction = "up" if top - y0 > y1 - bottom else "down"
                tip = y0 if direction == "up" else y1
                # an inner stem of a group stops at the beam nearest its head; the others stack beyond it
                here = sorted(b.y(x) for b in self.page.beams if b.x0 - 0.25 * sp <= x <= b.x1 + 0.25 * sp)
                lo, hi = (y0 - 0.4 * sp, top) if direction == "up" else (bottom, y1 + 0.4 * sp)
                for y in (reversed(here) if direction == "up" else here):
                    if direction == "up" and lo - 0.95 * sp <= y < lo and any(lo <= v <= top for v in here):
                        lo = y - 0.01
                    if direction == "down" and hi < y <= hi + 0.95 * sp and any(bottom <= v <= hi for v in here):
                        hi = y + 0.01
                beams = []
                for b in self.page.beams:
                    if b.x0 - 0.25 * sp <= x <= b.x1 + 0.25 * sp and lo <= b.y(x) <= hi:
                        if not any(abs(b.y(x) - c.y(x)) < 0.2 * sp for c in beams):
                            beams.append(b)
                        self.used.add(id(b))
                flags = 0
                for g in self.glyphs:
                    if g.name.startswith("flag") and abs(g.x - x) < 0.35 * sp and y0 - 1.5 * sp <= g.y <= y1 + 1.5 * sp:
                        flags += {"flag8": 1, "flag1": 2, "flag_": 1}[g.name[:5]]
                        self.used.add(id(g))
                white = [h for h in hs if h.g.name == "head_half"]
                over = white and len(white) < len(hs) and max(h.step for h in white) > min(h.step for h in hs)
                if white and len(white) < len(hs):  # two written values, two voices, one stem
                    w = Event(white[0].g.x, sorted(white, key=lambda h: h.step), F(2), stem=direction, stem_x=x,
                              y=tip, voice_hint=1 if over else 2)
                    events.append(w)
                    hs = [h for h in hs if h.g.name != "head_half"]
                base = min(HEAD[h.g.name] for h in hs)
                if base == 1:
                    base = F(1, 2 ** max(len(beams), flags))
                elif flags:
                    self.notes.append((hs[0].g, "a white note with flags"))
                side = [h.g for h in hs if (abs(h.g.right - x) if direction == "up" else abs(h.g.left - x)) < 0.22 * sp]
                head = (side or [hs[0].g])[0]
                e = Event(head.x, sorted(hs, key=lambda h: h.step), base, stem=direction, stem_x=x, beams=beams,
                          flags=flags, grace=head.size < 3.2 * sp, y=tip)
                if base == 2 and beams:  # two notes that alternate: together they last one of them
                    e.ratio, e.alternate = F(1, 2), len(beams)
                if white and hs[0].g.name != "head_half":
                    e.voice_hint = 2 if over else 1
                for g in self.glyphs:
                    if g.name in ("tremolo1", "tremolo2") and g.left - 0.2 * sp <= x <= g.right + 0.2 * sp \
                            and y0 - sp <= g.cy <= y1 + sp:
                        e.tremolo = int(g.name[-1])
                        self.used.add(id(g))
                events.append(e)
        loose.sort(key=lambda g: g.x)
        for g in loose:
            h = Head(g, round(staff.step(g.y)))
            if events and not events[-1].stem and events[-1].heads and abs(events[-1].heads[0].g.x - g.x) < 1.6 * sp \
                    and events[-1].heads[0].g.name == g.name:
                events[-1].heads.append(h)
                events[-1].heads.sort(key=lambda h: h.step)
                continue
            e = Event(g.x, [h], HEAD[g.name], grace=g.size < 3.2 * sp, y=g.y)
            if g.name != "head_whole":
                self.notes.append((g, "a note with no stem"))
            for t in self.glyphs:
                if t.name in ("tremolo1", "tremolo2") and abs(t.cy - g.y) < 3 * sp and abs(t.x - g.x) < 1.5 * sp:
                    e.tremolo = int(t.name[-1])
                    self.used.add(id(t))
            events.append(e)
        return events

    def rests(self, staff, mine):
        out = []
        for g in mine:
            if g.name in REST:
                self.used.add(id(g))
                out.append(Event(g.x, [], REST[g.name], bar_rest=g.name == "rest_whole", y=g.y,
                                 grace=g.size < 3.2 * staff.sp))
        return out

    def dots(self, staff, mine, events):
        sp = staff.sp
        dots = sorted((g for g in self.glyphs if g.name == "dot" and staff.ys[0] - 12 * sp < g.y < staff.ys[4] + 12 * sp
                       and id(g) not in self.used), key=lambda g: g.x)
        cols = {}
        for d in dots:
            best = None
            for e in events:
                edge = max((h.g.right for o in events if abs(o.x - e.x) < 1.35 * sp for h in o.heads), default=0)
                if any(abs(d.right - v) < 0.1 * sp for v in cols.get(id(e), [])) \
                        and any(abs(d.y - h.g.y) < 0.7 * sp for h in e.heads):
                    best = ((0, 0), e)  # the dot of another head of the chord
                    break
                for h in e.heads or [None]:
                    right = edge if h else e.x + 1.05 * sp
                    y = h.g.y if h else e.y
                    reach = right + (cols[id(e)][-1] - right + 0.2 * sp if cols.get(id(e)) else 0)
                    gap = d.left - reach
                    if -0.3 * sp < gap < (0.65 if h else 1.05) * sp and abs(d.y - y) < (0.7 if h else 1.2) * sp:
                        score = (gap, abs(d.y - y))
                        if best is None or score < best[0]:
                            best = (score, e)
            if best:
                e = best[1]
                c = cols.setdefault(id(e), [])
                if not any(abs(d.right - v) < 0.1 * sp for v in c):
                    c.append(d.right)
                e.dots = len(c)
                self.used.add(id(d))
                # a head shared by two stems lends its dot to the other stem of the same value
                for o in events:
                    if o is not e and o.heads and e.heads and o.base == e.base and {id(h.g) for h in o.heads} & {id(h.g) for h in e.heads}:
                        o.dots = e.dots

    def tuplets(self, staff, k, events):
        """A small printed 3 by a beam: the three notes (or rests) of that beam it stands over."""
        sp = staff.sp
        for w in self.page.words:
            if w.text not in ("3", "6") or w.size > 2.2 * sp or not self.y0 <= w.y0 < self.y1:
                continue
            cx, cy = (w.x0 + w.x1) / 2, (w.y0 + w.y1) / 2
            if self.nearest(cy) != k or any(o[1][0] - 1 < cx < o[1][2] + 1 and o[1][1] - 1 < cy < o[1][3] + 1
                                            for o in self.page.other if o[0] == "re"):
                continue
            n = int(w.text)
            row = sorted((e for e in events if not e.grace), key=lambda e: e.x)
            runs = [row[i:i + n] for i in range(len(row) - n + 1)]
            runs = [r for r in runs if len({e.base for e in r}) == 1 and r[0].beams
                    and all(any(b is c for c in r[0].beams) for b in r[-1].beams[:1])]
            if runs:
                best = min(runs, key=lambda r: abs((r[0].x + r[-1].x) / 2 + 0.6 * sp - cx))
                if abs((best[0].x + best[-1].x) / 2 + 0.6 * sp - cx) < 2 * sp:
                    for e in best:
                        e.ratio = F(2, 3)
                    best[0].tuplet, best[-1].tuplet = "start", "stop"
                    self.used.add(id(w))

    def signs(self, signs, staff, events):
        sp = staff.sp
        for a in signs:
            best = None
            for e in events:
                for h in e.heads:
                    gap = h.g.left - a.right
                    if abs(h.g.y - a.y) < 0.2 * sp and -0.2 * sp < gap < 4 * sp and (best is None or gap < best[0]):
                        best = (gap, h)
            if best:
                for e in events:
                    for h in e.heads:
                        if h.g is best[1].g:
                            h.sign = a
                self.used.add(id(a))

    def marks(self, staff, mine, events):
        sp = staff.sp
        notes = [e for e in events if e.heads]
        for g in self.glyphs:
            if id(g) in self.used or g.name not in ("dot", "tenuto", "trill", "fermata"):
                continue
            if g.name in ("trill", "fermata") and self.nearest(g.y) != self.system.staves.index(staff):
                continue
            cx = (g.left + g.right) / 2
            best = None
            for e in (notes if g.name != "fermata" else events):
                hx = (e.heads[0].g.left + e.heads[0].g.right) / 2 if e.heads else e.x + 0.6 * sp
                ys = [h.g.y for h in e.heads] or [staff.ys[2]]
                near = min(abs(g.y - y) for y in ys)
                wide = {"dot": 0.75, "tenuto": 0.9, "trill": 2.0, "fermata": 1.8}[g.name]
                dx = min(abs(cx - hx), abs(cx - e.stem_x) if e.stem else 99)
                reach = 3.6 if g.name in ("dot", "tenuto") else 14
                if near < 0.5 * sp:
                    continue
                if g.name in ("dot", "tenuto") and e.stem:
                    near = min(near, abs(g.y - e.y))  # over the tip of the stem
                if dx < wide * sp and near < reach * sp and (best is None or (near, dx) < best[0]):
                    best = ((near, dx), e)
            if best:
                name = {"dot": "staccato"}.get(g.name, g.name)
                if name not in best[1].marks:
                    best[1].marks.append(name)
                self.used.add(id(g))

    def pitches(self, events, clef, key):
        order = SHARPS if key > 0 else FLATS
        base = {l: (1 if key > 0 else -1) for l in order[:abs(key)]}
        now = {}
        for e in events:
            for h in e.heads:
                h.letter, h.octave = pitch(h.step, clef(e.x)[0])
                if h.sign is not None:
                    now[(h.letter, h.octave)] = ACC[h.sign.name]
            for h in e.heads:
                h.alter = now.get((h.letter, h.octave), base.get(h.letter, 0))

    # -- barlines and meter ----------------------------------------------------
    def repeats(self, bars):
        sp = self.system.staves[0].sp
        lines = self.system.barlines
        for i, line in enumerate(lines):
            near = [g for g in self.glyphs if g.name == "dot" and id(g) not in self.used
                    and line.x_left - 1.6 * sp < g.x < line.x_right + 1.6 * sp
                    and any(abs(abs(s.step(g.y)) - 1) < 0.3 for s in self.system.staves)]
            left = [g for g in near if g.right < line.x_left + 0.1]
            right = [g for g in near if g.left > line.x_right - 0.1]
            n = len(self.system.staves)
            if len(left) >= n:
                bars[i].repeat_end = True
                self.used.update(map(id, left))
            if len(right) >= n and i + 1 < len(bars):
                bars[i + 1].repeat_start = True
                self.used.update(map(id, right))
            bars[i].final = line.heavy and not bars[i].repeat_end
            bars[i].double = line.double

    def meters(self, bars):
        digits = {"digit2": 2, "digit3": 3, "digit4": 4, "digit6": 6, "digit8": 8}
        found = {}
        for k, s in enumerate(self.system.staves):
            marks = [g for g in self.glyphs if (g.name in digits or g.name.startswith("time_")) and self.nearest(g.y) == k
                     and abs(s.step(g.y)) < 4.5]
            for g in marks:
                self.used.add(id(g))
                if g.name.startswith("time_"):
                    found.setdefault(round(g.x), []).append(((4, 4) if g.name == "time_common" else (2, 2), g.name[5:]))
                elif s.step(g.y) > 0:
                    low = [d for d in marks if d.name in digits and s.step(d.y) < 0
                           and abs((d.left + d.right) - (g.left + g.right)) < 1.5 * s.sp]
                    if low:
                        found.setdefault(round(g.x), []).append(((digits[g.name], digits[low[0].name]), ""))
        for x, all_ in found.items():
            values = {v for v, _ in all_}
            if len(values) > 1:
                self.notes.append((None, f"staves print different meters {values}"))
            for b in bars:
                if b.x0 <= x + 1 < b.x1:
                    b.meter, b.time_symbol = all_[0]
                    break
            else:
                self.carry["courtesy"] = all_[0]


def _joined(pairs, sp):
    """Heads at one x belong to one stem when their stem pieces meet or share a head."""
    groups = []
    for g, s in sorted(pairs, key=lambda p: p[1][1]):
        hit = [grp for grp in groups if any(s is t or g is h or (s[1] <= t[2] + 0.1 and s[2] >= t[1] - 0.1)
                                            for h, t in grp)]
        merged = [(g, s)] + [p for grp in hit for p in grp]
        groups = [grp for grp in groups if grp not in hit] + [merged]
    out = []
    for grp in groups:  # a second in two voices: one stem up, one stem down, on the same line
        ys = [g.y for g, _ in grp]
        pieces = {id(s): s for _, s in grp}
        if len(pieces) > 1 and min(ys) - min(s[1] for s in pieces.values()) > 1.6 * sp \
                and max(s[2] for s in pieces.values()) - max(ys) > 1.6 * sp:
            x = grp[0][1][0]
            up = [(g, s) for g, s in grp if abs(g.right - x) < 0.22 * sp]
            down = [(g, s) for g, s in grp if abs(g.left - x) < 0.22 * sp]
            if up and down:
                top = min((s for s in pieces.values()), key=lambda s: s[1])
                low = max((s for s in pieces.values()), key=lambda s: s[2])
                if top is not low:
                    out += [[(g, top) for g, _ in up], [(g, low) for g, _ in down]]
                    continue
        out.append(grp)
    return out


# -- time --------------------------------------------------------------------
def line_up(events, length):
    """Events one after another; None if two share a place or they do not fill the bar."""
    t = F(0)
    for a, b in zip(events, events[1:]):
        if b.x - a.x < 0.5:
            return None
    only = len(events) == 1 and events[0].bar_rest
    times = []
    for e in events:
        times.append(t)
        t += length if (only and length) else e.dur
    return times, t


def solve(events, length):
    """Onsets for a staff's bar from its own written values: one voice, or two by their stems."""
    notes = [e for e in events if not e.grace]
    if not notes:
        return False
    one = line_up(notes, length)
    if one and one[1] == length:
        for e, t in zip(notes, one[0]):
            e.onset, e.voice = t, 1
        return True
    fixed = {id(e): e.voice_hint or (1 if e.stem == "up" else 2) for e in notes if e.stem}
    free = [e for e in notes if not e.stem]
    if len(free) > 8 or not {1, 2} & set(fixed.values()):
        return False
    best = None
    for combo in product((1, 2), repeat=len(free)):
        voice = dict(fixed)
        voice.update({id(e): v for e, v in zip(free, combo)})
        ok, plan = True, []
        for v in (1, 2):
            part = [e for e in notes if voice[id(e)] == v]
            r = line_up(part, length) if part else None
            if not r or r[1] != length:
                ok = False
                break
            plan += list(zip(part, r[0], [v] * len(part)))
        if not ok:
            continue
        at = {}
        for e, t, _ in plan:  # notes printed above one another sound together
            if not e.bar_rest:
                at.setdefault(round(e.x), set()).add(t)
        clash = sum(len(s) > 1 for s in at.values())
        ordered = sorted(plan, key=lambda p: p[0].x)
        ordered = [p for p in ordered if not p[0].bar_rest]
        clash += sum(1 for a, b in zip(ordered, ordered[1:]) if b[1] < a[1])
        ys = [e.y if voice[id(e)] == 1 else -e.y for e in free]
        score = (clash, sum(ys))
        if best is None or score < best[0]:
            best = (score, plan)
    if best and best[0][0] == 0:
        for e, t, v in best[1]:
            e.onset, e.voice = t, v
        return True
    return False


def time_bar(bar, meter_length, loose_ok):
    """Give every event its onset. The written values decide; the other staves check and place."""
    bar.meter_length = length = meter_length
    sums = []
    for s in bar.staves:
        notes = [e for e in s.events if not e.grace]
        if notes and not (len(notes) == 1 and notes[0].bar_rest):
            r = line_up(notes, None)
            if r:
                sums.append(r[1])
    if sums and length not in sums and loose_ok and len(set(sums)) == 1 and sums[0] < length:
        length = sums[0]  # a pickup, or a bar cut by a repeat
    bar.length = length
    for s in bar.staves:
        s.length = length
        s.status = "read" if solve(s.events, length) else "open"
    votes = {}
    for s in bar.staves:
        if s.status == "read":
            for e in s.events:
                if not e.grace and not e.bar_rest:
                    votes.setdefault(round(e.x * 2), {}).setdefault(e.onset, []).append(s)
    columns = [(x / 2, max(v, key=lambda t: len(v[t]))) for x, v in sorted(votes.items())]
    for s in bar.staves:
        real = [e for e in s.events if not e.grace]
        if s.status == "read":
            for e in real:
                near = [t for x, t in columns if abs(x - e.x) < 0.8]
                if near and not e.bar_rest and e.onset not in near:
                    s.status, s.why = "check", "fills the bar, but is not printed in line with the other staves"
        elif s.status == "open":
            if not real:
                s.status, s.why = "red", "nothing printed in this bar"
                continue
            s.status, s.why = place(real, columns, length)
    return bar


def place(events, columns, length):
    """A bar whose values do not fill one or two voices: put each note where the other staves do."""
    for e in events:
        near = sorted((abs(x - e.x), t) for x, t in columns if abs(x - e.x) < 0.8)
        if e.bar_rest:
            e.onset = F(0)
        elif near:
            e.onset = near[0][1]
        else:
            e.onset = None
    for e in events:
        if e.onset is None:  # follows the note before it, if that note's value says where
            before = [p for p in events if p.x < e.x and p.onset is not None]
            if before:
                e.onset = max(before, key=lambda p: p.x).onset + max(before, key=lambda p: p.x).dur
            else:
                return "red", "a note whose time could not be found"
    ends = {1: F(0), 2: F(0)}
    for e in sorted(events, key=lambda e: (e.onset, e.voice_hint or (1 if e.stem == "up" else 2), e.y)):
        if e.bar_rest:
            continue
        others = [o for o in events if o is not e and not o.bar_rest and o.onset < e.onset + e.dur and e.onset < o.onset + o.dur]
        want = e.voice_hint or ((1 if e.stem == "up" else 2) if others and e.stem else 1)
        for v in (want, 3 - want):
            if ends[v] <= e.onset and e.onset + e.dur <= length:
                e.voice, ends[v] = v, e.onset + e.dur
                break
        else:
            return "red", "the written values do not fill the bar"
    for e in events:
        if e.bar_rest:
            e.voice = 2 if ends[1] else 1
            if ends[e.voice]:
                return "red", "the written values do not fill the bar"
    if not any(sum(e.dur for e in events if e.voice == v and not e.bar_rest) == length for v in (1, 2)):
        return "check", "no voice fills the bar; placed by the other staves"
    return "placed", "the second voice's rests are not printed; placed by the other staves"
