"""ROADMAP 2.737 (switches below default ON 2026-12-31 (Sean), except the lone-note second look, OFF) -- A BOX KEEPS ONLY THE INK OF ITS OWN MARK. STAGED GATHER; decides nothing.

Sean 2026-12-29: *"what if we don't allow a box to overwrite or claim an ink reading"*; standing: head first, stem second; boxes identify, the ink is
read; a stem joins the head whose ink it touches.

CAUSE (probe ED, 2.735). The second looks (`stem_end_heads`, `dyad_head_rescue`) refuse a weak head, or never look at its stem, where another mark's
BOX lies over it -- and a box is wider than its mark: an eighth's flag is boxed from the head it curls up to down to the stem's end, a false rest's box
lies over a stem and its flag. The head's own ink was never asked.

THE RULE, as a musician says it: a solid notehead standing against a stem is a note, whatever box lies over it; the flag keeps its flag, the letter its
letter, the rest its rest. NEVER without a stem (a whole rest has the same shape), never where a beam runs into it, never inside a clef, a meter, a brace or a
bracket (those are read first and no note stands in them; a G clef's body beside its upright passes the ink test: Brahms p4). It only takes away the BOX's
refusal: the head then goes through every later test any head goes through, and nothing of the other mark is removed.

READ FROM INK (`solid_head_on_its_stem`): the stem (a thin upright stroke at the head's side, running on past the head at one end), the solid rows beside
it, their height and width. READ FROM A BOX: only where to look (`place`), and the lines' spacing handed in, measured on the head's own staff.

CONVENTION ASSUMED: a solid mark about a space tall and a head wide, against an upright stroke that runs on past it, is a notehead (page-facts: a stem
always sticks out past its notes at one end). WHAT WOULD FALSIFY IT: a tile of a mark passed here that Sean calls a flag's thick end, a hook, a piece of a
rest or a letter. NOT CONFIRMED beyond the two plates; the numbers are ours.
NEVER, however a look came to offer a candidate there: a flag's thick root, the bar of a filled-in natural or sharp, a beam's end. A head is a full space
tall and those are thinner (`HEIGHT_SPACES`); and a stem always sticks out past its notes at one end (page-facts), so a solid at the stem's very end is no
head where the other end already carries one (`_other_end_has_its_head`: what stops two beams run together).
"""
from __future__ import annotations

import os
from typing import Any, Dict, List, Optional, Sequence, Tuple

OWN_INK_ENV = "OMR_BOX_KEEPS_ONLY_ITS_OWN_INK"

#: the stem runs on past the head by at least this at one end (spaces). Ours, on the twelve truth pages: 291 written notes under another mark's box 1.74
#: and more, whole rests 0.0-0.6
STEM_PAST_HEAD_SPACES = 1.4
#: a stroke wider than this beyond the head is not a stem (spaces)
STEM_MAX_WIDTH_SPACES = 0.45
#: an upright longer than this is a barline or a system's rule, never a stem (the twelve pages' longest written note's stem: 8.9)
STEM_MAX_LENGTH_SPACES = 10.0
#: a row belongs to the solid when ink fills this share of it, from just past the stem to three quarters of a head out
ROW_SOLID_SHARE = 0.85
ROW_FROM_SPACES, ROW_TO_SPACES = 0.25, 0.95
#: the solid is a head tall (rows, the lines it stands on or between included) and a head wide (spaces)
#: NEVER a flag's root, the bar of a filled-in natural or sharp, or a beam's end: each is thinner than a space, a head fills one. Ours, twelve truth
#: pages: the eight lost heads 1.03-1.24, the written ones 0.93 and more but for one in a hundred; every place that fooled the test 0.77-0.92
HEIGHT_SPACES = (0.95, 1.5)
WIDTH_SPACES = (0.95, 1.6)          # a beam's end runs on past a head's width: seven of the twelve pages' beam ends stop at 1.63-1.9


#: marks no note ever stands inside: their boxes still refuse
NO_NOTE_INSIDE = ("clef", "timeSig", "brace", "bracket")


def own_ink_enabled() -> bool:
    """`OMR_BOX_KEEPS_ONLY_ITS_OWN_INK` (ROADMAP 2.737 rule 1), default ON 2026-12-31 (Sean): 0/false/no/off turns it off."""
    return os.environ.get(OWN_INK_ENV, "").strip().lower() not in ("0", "false", "no", "off")


#: ROADMAP 2.737 rule 2
LONE_NOTE_ENV = "OMR_LONE_NOTE_SECOND_LOOK"


def lone_note_enabled() -> bool:
    """`OMR_LONE_NOTE_SECOND_LOOK` (ROADMAP 2.737 rule 2), default OFF: only 1/true/yes/on turns it on."""
    return os.environ.get(LONE_NOTE_ENV, "").strip().lower() in ("1", "true", "yes", "on")


#: ROADMAP 2.737 rule 3
HAIR_BREAK_ENV = "OMR_STEM_BROKEN_BY_A_HAIR_IS_ONE_STEM"
SOLID_IS_FILLED_ENV = "OMR_SOLID_HEAD_ON_ITS_STEM_IS_FILLED"


def hair_break_enabled() -> bool:
    """`OMR_STEM_BROKEN_BY_A_HAIR_IS_ONE_STEM` (ROADMAP 2.737 rule 3a; the chord look's stem join), default ON 2026-12-31 (Sean): 0/false/no/off turns it off."""
    return os.environ.get(HAIR_BREAK_ENV, "").strip().lower() not in ("0", "false", "no", "off")


def solid_is_filled_enabled() -> bool:
    """`OMR_SOLID_HEAD_ON_ITS_STEM_IS_FILLED` (ROADMAP 2.737 rule 3c), default ON 2026-12-31 (Sean): 0/false/no/off turns it off."""
    return os.environ.get(SOLID_IS_FILLED_ENV, "").strip().lower() not in ("0", "false", "no", "off")


#: the page's own head height: the middle one of its clean black heads (boxed at half confidence or better, solid on a stem by ink); a head is at least this
#: share of it. The SIZE is the page's; the share is OURS, a measured cut (CLAUDE.md 4.7: it may only narrow): on the twelve truth pages every flag's root,
#: filled natural and beam end stands at 0.86 or less of its page's heads, every lost head at 0.94 or more
OWN_HEIGHT_SHARE = 0.9
OWN_HEIGHT_MIN_HEADS = 30


def page_head_floor(page_binary: Any, heads: Sequence[Tuple[Sequence[float], float]]) -> Optional[float]:
    """Pure. How tall (spaces) a head must be on THIS page, from its own black heads `[(box page px, space px)]`; None = too few to tell."""
    import numpy as np
    hs = [g["height_sp"] for g in (solid_head_on_its_stem(page_binary, b, sp, floor=0.5) for b, sp in heads) if g["head"]]
    return round(OWN_HEIGHT_SHARE * float(np.median(hs)), 3) if len(hs) >= OWN_HEIGHT_MIN_HEADS else None


def hair_px(c: Any) -> int:
    """How tall a break (page px) a stem of cell `c` may have and be one stem: as tall as the staff's own lines are thick here; 0 = the switch off, or no reading."""
    thick, up = getattr(c, "staff_line_thickness_canonical", None), getattr(c, "upscale_factor", None)
    return int(round(float(thick) / float(up))) if hair_break_enabled() and thick and up else 0


def run_over_a_hair(b: Any, x: int, y: int, hair: int) -> Tuple[int, int, int]:
    """`vertical_run` through (x, y); with `hair` > 0 it goes on across a break of at most `hair` rows of paper, onto a piece at least as long as the break is
    allowed to be (a speck is no stem)."""
    from .stem_end_heads import vertical_run
    n, a, z = vertical_run(b, x, y)
    if not n or hair <= 0:
        return n, a, z
    H = b.shape[0]
    for up in (True, False):
        while True:
            k = next((d for d in range(2, hair + 2) if (a - d >= 0 and b[a - d, x] == 0 if up else z + d < H and b[z + d, x] == 0)), None)
            if k is None:
                break
            m, a2, z2 = vertical_run(b, x, a - k if up else z + k)
            if m < hair:
                break
            a, z = (a2, z) if up else (a, z2)
    return z - a + 1, a, z


def _upright(b: Any, x0: int, x1: int, rows: Sequence[int], sp: float) -> List[Tuple[int, int, int]]:
    """`(x, top, bottom)`: per column of `x0..x1`, the longest vertical ink run through one of `rows`."""
    from .stem_end_heads import vertical_run
    out = []
    for x in range(x0, x1 + 1):
        n, a, z = max((vertical_run(b, x, y) for y in rows), key=lambda t: t[0])
        if n >= 1.5 * sp:
            out.append((x, a, z))
    return out


def solid_head_on_its_stem(page_binary: Any, place: Sequence[float], space_px: float, floor: Optional[float] = None) -> Dict[str, Any]:
    """Pure. Is there a solid notehead against a stem at `place` (page px, only where to look)? `{"head": bool, "why", "stem" (x, top, bottom), "side" (the
    side of the stem the head stands on), "box" (the head's own ink), "width_sp", "height_sp", "past_sp"}`; every value but `place` from the ink. `floor` = how tall a head
    must be, in spaces (`page_head_floor`, this page's own; None = the fixed fallback)."""
    import numpy as np
    b = np.asarray(page_binary)
    H, W = b.shape[:2]
    sp = float(space_px)
    cy = (float(place[1]) + float(place[3])) / 2.0
    rows = [int(round(cy + d * sp)) for d in (-0.25, 0.0, 0.25)]
    if min(rows) < 0 or max(rows) >= H:
        return {"head": False, "why": "off_the_page"}
    near = None
    for side, edge in (("right", float(place[0])), ("left", float(place[2]))):          # the head's side of its stem; the stem at the place's other edge
        cols = _upright(b, max(0, int(edge - 0.45 * sp)), min(W - 1, int(edge + 0.45 * sp)), rows, sp)
        for x, a, z in sorted(cols, key=lambda c: c[1] - c[2]):
            got = _solid_beside(b, x, a, z, side, cy, sp, floor)
            if got["head"] and _other_end_has_its_head(b, got, sp, floor):
                got = dict(got, head=False, why="the_stems_other_end_has_its_head")
            if got["head"]:
                return got
            if near is None or got.get("rank", 0) > near.get("rank", 0):
                near = got
    return near or {"head": False, "why": "no_stem"}


def _other_end_has_its_head(b: Any, got: Dict[str, Any], sp: float, floor: Optional[float] = None) -> bool:
    """The solid `got` stands at the very end of its stem and a solid head stands at the other end, on the side the convention puts it (bottom end: left
    of the stem; top end: right): the stem would stick out past its notes at neither end, so `got` is what hangs at the stem's tip."""
    x, a, z = got["stem"]
    top, bot = got["box"][1], got["box"][3]
    if top - a < 0.6 * sp:
        side, cy = "left", z - 0.5 * sp
    elif z + 1 - bot < 0.6 * sp:
        side, cy = "right", a + 0.5 * sp
    else:
        return False
    return any(_solid_beside(b, x, a, z, side, cy + e * sp, sp, floor)["head"] for e in (0.0, -0.3, 0.3))


def _solid_beside(b: Any, x: int, a: int, z: int, side: str, cy: float, sp: float, floor: Optional[float] = None) -> Dict[str, Any]:
    import numpy as np
    H, W = b.shape[:2]
    d = 1 if side == "right" else -1
    out: Dict[str, Any] = {"head": False, "why": None, "stem": [x, a, z], "side": side, "rank": 0}
    u, v = x + d * ROW_FROM_SPACES * sp, x + d * ROW_TO_SPACES * sp
    c0, c1 = int(round(min(u, v))), int(round(max(u, v)))
    y0, y1 = max(0, int(cy - 1.6 * sp)), min(H, int(cy + 1.6 * sp) + 1)
    if c0 < 0 or c1 >= W:
        return dict(out, why="off_the_page")
    solid = (b[y0:y1, c0:c1 + 1] == 0).mean(axis=1) >= ROW_SOLID_SHARE
    m = int(round(cy)) - y0
    hits = [r for r in range(max(0, m - int(0.3 * sp)), min(len(solid), m + int(0.3 * sp) + 1)) if solid[r]]
    if not hits:
        return dict(out, why="not_solid")
    r0 = r1 = min(hits, key=lambda r: abs(r - m))
    while r0 > 0 and solid[r0 - 1]:
        r0 -= 1
    while r1 < len(solid) - 1 and solid[r1 + 1]:
        r1 += 1
    top, bot = y0 + r0, y0 + r1 + 1
    h = (bot - top) / sp
    out.update(rank=1, height_sp=round(h, 2))
    if not (HEIGHT_SPACES[0] if floor is None else floor) <= h <= HEIGHT_SPACES[1]:
        return dict(out, why="not_a_head_tall")
    past = max(top - a, z + 1 - bot) / sp
    out.update(rank=2, past_sp=round(past, 2))
    if past < STEM_PAST_HEAD_SPACES:
        return dict(out, why="no_stem_past_it")
    if z + 1 - a > STEM_MAX_LENGTH_SPACES * sp:
        return dict(out, why="a_barline_not_a_stem")
    # the stem beyond the head is one thin stroke
    ys = range(a, top) if top - a >= z + 1 - bot else range(bot, z + 1)
    wide = []
    for y in list(ys)[int(0.3 * sp):]:
        l = r = x
        while l > 0 and b[y, l - 1] == 0 and x - l <= sp:
            l -= 1
        while r < W - 1 and b[y, r + 1] == 0 and r - x <= sp:
            r += 1
        wide.append(r - l + 1)
    out["stem_width_sp"] = round(float(np.median(wide)) / sp, 2) if wide else None
    if not wide or out["stem_width_sp"] > STEM_MAX_WIDTH_SPACES:
        return dict(out, why="not_a_thin_stem")
    # the head's width, row by row from the stem out: a staff line runs on through one or two rows; a beam runs on through nearly all of them
    runs = []
    for y in range(top, bot):
        q = int(round(x + d * ROW_FROM_SPACES * sp))
        while 0 < q < W - 1 and b[y, q + d] == 0 and abs(q - x) <= 3 * sp:
            q += d
        runs.append(abs(q - x) + 1)
    w = float(np.median(runs)) / sp
    out.update(rank=3, width_sp=round(w, 2))
    if w > WIDTH_SPACES[1]:
        return dict(out, why="a_beam_runs_into_it")
    if w < WIDTH_SPACES[0]:
        return dict(out, why="not_a_head_wide")
    e = x + d * int(round(w * sp))
    return dict(out, head=True, box=[min(x, e), top, max(x, e) + 1, bot])


def stem_ends_in_a_solid_head(page_binary: Any, stem_page: Sequence[float], space_px: float, floor: Optional[float] = None) -> Optional[Dict[str, Any]]:
    """Pure. The solid notehead at an end of the stroke `stem_page` = (x, top, bottom) in page px, where the convention puts it (bottom end: left of the
    stem; top end: right), or None. Read on the ink; the stroke found must be this one (its x within a quarter space)."""
    from .stem_end_heads import seed_box
    x, yt, yb = (float(v) for v in stem_page)
    sp = float(space_px)
    for end in ("bottom", "top"):
        # the head's middle stands within half a space of the stroke's end, on its inner side
        for inward in (0.5, 0.25, 0.0):
            tip = (yb - inward * sp) if end == "bottom" else (yt + inward * sp)
            got = solid_head_on_its_stem(page_binary, seed_box(x, tip, end, sp), sp, floor)
            if got["head"] and got["side"] == ("left" if end == "bottom" else "right") and abs(got["stem"][0] - x) <= 0.25 * sp:
                return dict(got, end=end)
    return None


#: ADJUDICATE's reading of the same rule from filed rows: the middle's ink with line rows out, and the head's own page stroke (its extent, lines out)
FILED_MIDDLE_SOLID = 0.9
FILED_HEIGHT_SPACES = (0.75, 1.5)   # the page stroke's box, its line rows out
FILED_WIDTH_SPACES = (0.95, 1.9)    # the page stroke's box, its stem side included


def filed_solid_head_on_a_stem(stem_at: Dict[str, Any], head_ink: Dict[str, Any], page_ink: Sequence[Sequence[Any]]) -> bool:
    """Pure. The rule on GATHER's filed facts: `stem_at` = a `Q.NOTE_STEM_AT` detail, `head_ink` = a `Q.NOTEHEAD_INK` detail, `page_ink` = the box's
    `Q.GLYPH_STROKES` strokes `[id, px, line, x0, y0, x1, y1]`."""
    if stem_at.get("role") != "head":
        return False
    joins = [j for j in stem_at.get("joins") or () if j.get("by") == "touch" and j.get("space_px")
             and max(j.get("past_up") or 0.0, j.get("past_down") or 0.0) >= STEM_PAST_HEAD_SPACES * float(j["space_px"])]
    middle = ((head_ink.get("ink_off_line") or {}).get("windows") or {}).get("center")
    own = [e for e in page_ink or () if len(e) >= 7 and not e[2]]
    if not joins or middle is None or float(middle) < FILED_MIDDLE_SOLID or not own:
        return False
    sp, e = float(joins[0]["space_px"]), max(own, key=lambda e: e[1])
    w, h = (e[5] - e[3]) / sp, (e[6] - e[4]) / sp
    return FILED_WIDTH_SPACES[0] <= w <= FILED_WIDTH_SPACES[1] and FILED_HEIGHT_SPACES[0] <= h <= FILED_HEIGHT_SPACES[1]


#: a boxed letter is no letter where at least this share of its own ink is one written head and the stem that head touches. Ours, 2,055 boxed letters of the
#: twelve pages: the false f 0.63, every other 0.35 and less
LETTER_IS_A_NOTE_SHARE = 0.5


def letter_ink_is_a_notes(letter_ink: Sequence[Sequence[Any]], head_ink: Sequence[Sequence[Any]], stem_strokes: Sequence[Any]) -> Optional[Dict[str, Any]]:
    """Pure. The head and the letter cannot both own one ink: where most of a boxed letter's own ink (`Q.GLYPH_STROKES` strokes) is a head's own stroke and
    its stem's strokes, the box is that note, not a letter. A letter that only touches a note keeps its letter."""
    ink = {e[0]: e[1] for e in letter_ink or () if len(e) >= 7}
    own = [e for e in head_ink or () if len(e) >= 7 and not e[2]]
    total = sum(ink.values())
    if not own or not total:
        return None
    head = max(own, key=lambda e: e[1])[0]
    if head not in ink:
        return None
    share = (ink[head] + sum(ink[s] for s in set(stem_strokes or ()) if s in ink and s != head)) / float(total)
    return {"share": round(share, 3), "head_stroke": head} if share >= LETTER_IS_A_NOTE_SHARE else None


def refusal_place(page_binary: Any, box_page: Optional[Sequence[float]], space_px: float, floor: Optional[float] = None) -> Dict[str, Any]:
    """What a refused second look says about its spot, for a later stage that adds up the ink (4.2: nothing seen is dropped without a word): the place in
    page px, and whether a solid notehead stands against a stem there (`solid_head_on_a_stem`, with its own ink box, or why not)."""
    if box_page is None:
        return {}
    got = solid_head_on_its_stem(page_binary, box_page, space_px, floor)
    out: Dict[str, Any] = {"bbox_page_px": [round(float(v), 1) for v in box_page], "solid_head_on_a_stem": bool(got["head"])}
    if got["head"]:
        out.update(solid_head_ink_page_px=[int(v) for v in got["box"]], solid_head_stem_page=[int(v) for v in got["stem"]])
    else:
        out["solid_head_why"] = got["why"]
    return out


class CellInk:
    """The page's ink asked about one cell's boxes and strokes (canonical frame in, page px read): what the second looks hand to their pure rules."""

    def __init__(self, page_binary: Any, bbox_page: Sequence[float], upscale: float, space_canonical: float, existing: Sequence[Any] = (),
                 floor: Optional[float] = None):
        from .stem_end_heads import CLAIM_FLOOR, _box, is_head
        self.b, self.o, self.up = page_binary, (float(bbox_page[0]), float(bbox_page[1])), float(upscale)
        self.sp = float(space_canonical) / self.up
        self.floor = floor
        self.heads = [self.to_page(_box(d)) for d in existing if is_head(d.smufl_name)]
        self.closed = [self.to_page(_box(d)) for d in existing if str(d.smufl_name).startswith(NO_NOTE_INSIDE) and float(d.confidence) >= CLAIM_FLOOR]

    def to_page(self, box: Sequence[float]) -> List[float]:
        return [self.o[i % 2] + float(v) / self.up for i, v in enumerate(box)]

    def _in_a_closed_mark(self, box: Sequence[float]) -> bool:
        x, y = (box[0] + box[2]) / 2.0, (box[1] + box[3]) / 2.0
        return any(k[0] <= x <= k[2] and k[1] <= y <= k[3] for k in self.closed)

    def head_page(self, place: Sequence[float]) -> bool:
        if self._in_a_closed_mark(place):
            return False
        return bool(solid_head_on_its_stem(self.b, place, self.sp, self.floor)["head"])

    def _has_a_boxed_head(self, got: Dict[str, Any]) -> bool:
        """A head already boxed on the stroke `got["stem"]`, by the stroke's whole ink: the stem has its note, and the chord looks serve it (Brahms p4
        `4/1/5/8`: the upper of two heads, read by the chord look today)."""
        sx, a, z = got["stem"]
        return any(h[0] - 0.3 * self.sp <= sx <= h[2] + 0.3 * self.sp and a - 0.5 * self.sp <= (h[1] + h[3]) / 2.0 <= z + 0.5 * self.sp for h in self.heads)

    def lone_head_page(self, place: Sequence[float]) -> bool:
        """`head_page`, for the look at a stem with no boxed head: False where the stroke has one."""
        if self._in_a_closed_mark(place):
            return False
        got = solid_head_on_its_stem(self.b, place, self.sp, self.floor)
        return bool(got["head"]) and not self._has_a_boxed_head(got)

    def lone_note(self, box: Sequence[float]) -> Dict[str, Any]:
        """RULE 2: a note standing alone on its stem gets the second look a chord's second note gets. The detector's weak candidate says where to look; the
        stem, the head and its place are the ink's (`solid_head_on_its_stem`): the cell's stem finder is not asked (it threw the real stem out as a
        sharp's twin at Viola bar 367). `{"head", "why", ...}`; `why` says what was really tested. NEVER in a clef or a meter, never on a stem or on ink
        that already carries a boxed head of any cell of the page."""
        pl = self.to_page(box)
        if self._in_a_closed_mark(pl):
            return {"head": False, "why": "inside_a_clef_or_meter"}
        got = solid_head_on_its_stem(self.b, pl, self.sp, self.floor)
        if not got["head"]:
            return got
        x0, y0, x1, y1 = got["box"]
        if any(min(x1, h[2]) - max(x0, h[0]) > 0.25 * (x1 - x0) and min(y1, h[3]) - max(y0, h[1]) > 0.25 * (y1 - y0) for h in self.heads):
            return dict(got, head=False, why="a_head_already_boxed_there")
        if self._has_a_boxed_head(got):
            return dict(got, head=False, why="its_stem_has_a_boxed_head")
        return got

    def head(self, box: Sequence[float]) -> bool:
        return self.head_page(self.to_page(box))

    def stem(self, s: Any) -> Optional[Dict[str, Any]]:
        from .stem_end_heads import stem_ends
        x, yt, yb = stem_ends(s)
        got = stem_ends_in_a_solid_head(self.b, (self.o[0] + x / self.up, self.o[1] + yt / self.up, self.o[1] + yb / self.up), self.sp, self.floor)
        if got is None or self._in_a_closed_mark(got["box"]):
            return None
        return None if self._has_a_boxed_head(got) else got

    def freed(self, s: Any, d: Any, existing: Sequence[Any]) -> bool:
        """The look reads head `d` on stem `s` only because rule 1 set another mark's box aside: ADJUDICATE writes it GUESSED (a measured cut may narrow,
        never decide)."""
        from . import stem_end_heads as SEH
        others = [o for o in existing if float(o.confidence) >= SEH.CLAIM_FLOOR]
        return SEH.owned_by_a_mark(s, [SEH._box(o) for o in others if str(o.smufl_name).startswith(SEH._OWNER_PREFIXES)], self.sp * self.up) or any(
            SEH.same_ink(SEH._box(d), SEH._box(o)) for o in others
            if str(o.smufl_name).startswith(SEH._OTHER_FAMILY_PREFIXES) and not str(o.smufl_name).startswith(SEH.BLOCK_RESTS))

    def skipped(self, s: Any, owner: str) -> Dict[str, Any]:
        """The words for a stem no look asks about because another mark's box owns it: where it is, whose box, and what the ink shows at its two ends."""
        from .stem_end_heads import stem_ends
        x, yt, yb = stem_ends(s)
        px, pt, pb = self.o[0] + x / self.up, self.o[1] + yt / self.up, self.o[1] + yb / self.up
        got = stem_ends_in_a_solid_head(self.b, (px, pt, pb), self.sp, self.floor)
        return {"stem_page": [round(px, 1), round(pt, 1), round(pb, 1)], "owned_by": owner, "solid_head_on_a_stem": bool(got),
                "its_head_is_boxed": bool(got) and self._has_a_boxed_head(got),
                "bbox_page_px": [round(px - self.sp, 1), round(pt, 1), round(px + self.sp, 1), round(pb, 1)]}

    def refused(self, det: Any) -> Dict[str, Any]:
        """`refusal_place` of a refused detection."""
        b = (det.x_canonical, det.y_canonical, det.x_canonical + det.width_canonical, det.y_canonical + det.height_canonical)
        return refusal_place(self.b, self.to_page(b), self.sp, self.floor)


def cell_ink(pws: Any, c: Any, grid: Sequence[float], existing: Sequence[Any] = (), on: Optional[bool] = None,
             floor: Optional[float] = None) -> Optional[CellInk]:
    """`CellInk` for cell `c` with rule 1's switch on (or `on`) and the raster in hand; None = today's looks, unchanged."""
    page_binary = getattr(getattr(pws, "page", None), "binary", None)
    bbox, up = getattr(c, "bbox_page_px", None), getattr(c, "upscale_factor", None)
    if not (own_ink_enabled() if on is None else on) or page_binary is None or not bbox or not up:
        return None
    return CellInk(page_binary, bbox, up, 2.0 * float(grid[1]), existing, floor)
