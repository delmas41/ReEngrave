"""ROADMAP 2.687 (STAGED, GATHER page-wide step, after the heads are read; rounds 1-2: a module NOTHING IMPORTS) --
A NOTE IS PUT TOGETHER BY ITS INK BEFORE ANYTHING IS DECIDED.

Sean, 2026-12-26: *"Put a fable agent on the ink joining now."*  His standing words that own this file: *"Notehead
first, stem second, beam or flag third"* (2026-10-16); *"boxes are only for identifying and the read must come from the
ink itself"* (12-16); *"when joining things or separating things, we use the ink to distinguish or connect, not the
boxes"* (11-18); *"All stems should be connected to a notehead"* (10-11); *"if there are stems then there are notes"*
(10-01); a flag hangs RIGHT of its own stem; a beam is told from a staff line by its thickness, its length and its
stems (12-10); a hollow head stands on ONE side of its stem, a tremolo slash on BOTH (12-23).

THE RULE, as a musician reads it (OURS, his words above; put back to him only where a tile needs it).
A note on the page is: its HEAD (or the heads of its chord); the STEM whose ink touches the head's ink at the head's
side and runs on past it; whatever hangs at the stem's FREE END -- a BEAM (a thick straight band that runs on to another
stem) or a FLAG (a hook on the right of the stem that reaches no other stem); then the other heads the same stem
touches (a second stands on the other side); then a slash across the stem; then its dot.  Those strokes are ONE mark.
A box drawn on ink that is wholly one of those strokes is not a mark of its own, whatever the detector called it.

NEVER.  A stem is never joined to a head it does not touch (not by a box edge, a box centre or an overlap).  Never a
staff line, a ledger line, a barline, a slur or a tie: thin level ink is set aside before any touch is asked, and a
stroke that fills a staff from top line to bottom line on a barline's column is the barline's.  Never a beam told by
anything but its thickness against the page's own staff line, its run, and the stems at its ends.  Never a hook on the
left of a stem.  Never a value: this file says what is joined and what hangs there; it decides no length.  Never a
box renamed or dropped: a box whose ink is a note's own stroke is FILED as that stroke with the box's own name kept
beside it ([4.2]).

Round 1 added, each from a look at real misses: A BEAM RUNS FROM STEM TO STEM -- a band that reaches no upright with a
head on it is never a beam, however long (a slur's end, a line, a word).  A FLAG OR BEAM HANGS BESIDE THE STEM'S OWN
ROWS -- ink past the stem's end (a word under a down-stem, the next voice) is the stem's only as a beam that reaches
another stem, and then only across a hair of paper.  "No stem found" is never the answer "a whole note" ([2.8]).

WHERE TWO READINGS BOTH FIT (named, never chosen here).  (1) A head whose ink stops a hair short of a stroke (a worn
hollow head, page-facts 2026-12-16): `by="hair"`, filed apart from `by="touch"`; a hollow head met at its thin rim,
read on the whole ink off the lines: `by="rim"`.  (2) A stroke that touches heads at
both of its ends: two voices or a chord; both heads are filed on it, `ends="both"`.  (3) A short thick band on the LEFT
of a tip that reaches no stem: a partial beam or a slash; `tip="cannot_tell"`.

SIZES ARE THE PAGE'S OWN (2.616): the staff space of the staff the head stands on, the page's own staff-line
thickness (`line_thickness`), the page's own stem thickness (`Page.stem_thick`, measured from the thin uprights
found).  Nothing here is a pixel number tuned to a plate; every cut is a fraction of one of those.

LITOLFF MERGES, BREITKOPF SHATTERS.  Merged ink is CUT by what a stroke is, not by connected components: an upright is
the ink in long vertical runs that is thin across; where a stem runs through a stack of touching heads its two ends
are joined THROUGH the ink between them (`_bridge`, `through="ink"`).  Shattered ink is BRIDGED only over a hair of
paper (`HAIR_SP`), and over more than a hair only AT a head (Probe DF round 15: bridging anywhere lost 118 stems to
neighbouring marks) -- `through="hair"` / `through="head"`.

PURE: numpy and cv2, nothing from the pipeline.  `assemble(page, heads, boxes)` is the whole reading.
"""
from __future__ import annotations

import dataclasses
from typing import Any, Dict, List, Optional, Sequence, Tuple

import cv2
import numpy as np

DERIVED_CHECK = False

#: An upright is ink in a vertical run at least this long (staff spaces).  Longer than the page's tallest black head
#: (Litolff full size p95 1.39 sp, Brahms less) and shorter than the shortest real stem judged (2.22 sp, 2.306 r25).
UPRIGHT_MIN_SP = 1.6
#: ... and thinner across than this (a stem is about a staff line and a half; a head, a clef body, a thick final
#: barline are not).
UPRIGHT_MAX_THICK_SP = 0.45
#: Thin level ink (staff line, ledger line, the thin of a slur) is ink in a vertical run no longer than this many
#: staff-line thicknesses.  It is set aside before a touch or a band is asked.  MEASURED (round 1): the staff line's
#: own run is 6-9 px on full-size Litolff (median 8, a space is 30.75) and 4-7 on Brahms (median 6, space 27.5); the
#: page's level strokes 2-12 spaces long fall in two groups with a valley between, 0.3-0.4 sp (lines, slur middles)
#: and 0.5-0.7 sp (beams): the beam is about twice its page's staff line on both plates.
LEVEL_MAX_LINES = 1.45
#: A head is touched where, beside the stroke and inside the head's own rows, ink runs on into the head for at least
#: this far, over at least this share of the head's height.
#: (the reach is in staff-LINE thicknesses: a hollow head's rim beside its stem is about one line thick, so a reach
#: asked in head widths would refuse every half note)
TOUCH_REACH_LINES = 0.9
TOUCH_ROWS_HEAD_H = 0.18
RIM_ROWS_HEAD_H = 0.25          # a hollow head's rim, read on the whole ink off the lines: more rows must answer
#: A hair of paper (beam_strokes' own bridge, 0.35 sp, is for a stem's two pieces; a worn head's gap is smaller).
HAIR_SP = 0.35
HEAD_HAIR_SP = 0.14
#: A stem runs past its head by at least this much, or it is not a stem of that head.
PAST_HEAD_SP = 0.9
#: A stem's column is followed on into wider ink (the head it ends in, a stack of heads) no farther than this.
RUN_ON_MAX_SP = 4.0
#: The tip is read beside the stem at this distance from its edge, over this much of its free end.
PROBE_SP = 0.30
TIP_ZONE_SP = 2.7
#: A band is thicker than this many staff lines and this share of a space (a beam "has a unique thickness from a
#: staff line", Sean 12-10).
BAND_MIN_LINES = 1.6
BAND_MIN_SP = 0.40
#: A band that runs this far, or meets another upright, is a beam; shorter and alone on the right it is a hook.
BEAM_RUN_SP = 1.6
TRACE_MAX_SP = 14.0


@dataclasses.dataclass
class Staff:
    lines: Tuple[float, ...]            # five line ys (page px), top first
    space: float
    x0: float = 0.0
    x1: float = 1e9

    @property
    def top(self) -> float:
        return min(self.lines)

    @property
    def bottom(self) -> float:
        return max(self.lines)


@dataclasses.dataclass
class Stroke:
    """One upright of the page: where it runs, row by row (`xa`, `xb` inclusive columns; -1 where bridged over paper)."""
    id: int
    y0: int
    y1: int
    xa: np.ndarray
    xb: np.ndarray
    thick: float
    through: Tuple[str, ...] = ()       # how its pieces were joined: "ink", "hair", "head"
    held: Optional[str] = None          # "barline" where it fills a staff on a barline's column
    ext0: int = 0                       # rows the stroke's column runs ON in unbroken ink above its top / below its
    ext1: int = 0                       # bottom, inside ink too wide to be an upright (a head, a stack of heads)
    heads: List[Dict[str, Any]] = dataclasses.field(default_factory=list)

    def cols(self, y: int) -> Tuple[int, int]:
        i = int(min(max(y, self.y0), self.y1)) - self.y0
        return int(self.xa[i]), int(self.xb[i])

    @property
    def xc(self) -> float:
        return float(np.median((self.xa + self.xb) / 2.0))

    @property
    def length(self) -> int:
        return self.y1 - self.y0 + 1


@dataclasses.dataclass
class Page:
    ink: np.ndarray                     # bool, True = dark
    solid: np.ndarray                   # ink less thin level ink (uint8 0/1)
    staves: List[Staff]
    line_thick: float
    space: float                        # the page's median staff space (kernels only; cuts use the head's own staff)
    strokes: List[Stroke]
    labels: np.ndarray                  # int32, stroke id + 1 on its ink, 0 elsewhere
    stem_thick: float

    def staff_at(self, x: float, y: float) -> Optional[Staff]:
        best, bd = None, 1e18
        for s in self.staves:
            d = 0.0 if s.top <= y <= s.bottom else min(abs(y - s.top), abs(y - s.bottom))
            if d < bd:
                best, bd = s, d
        return best

    def space_at(self, x: float, y: float) -> float:
        s = self.staff_at(x, y)
        return float(s.space) if s is not None else float(self.space)


def line_thickness(ink: np.ndarray, staves: Sequence[Staff], samples: int = 400) -> float:
    """The page's own staff-line thickness: the median vertical run of ink through a line's own y, over columns where
    the run is short (a column a head or a stem stands on is not the line)."""
    h, w = ink.shape
    runs: List[int] = []
    rng = np.random.RandomState(7)
    for s in staves:
        xs = rng.randint(int(max(0, s.x0)) + 5, int(min(w - 1, s.x1)) - 5, size=max(8, samples // max(1, len(staves))))
        for y in s.lines:
            yi = int(round(y))
            for x in xs:
                col = ink[max(0, yi - int(s.space // 2)): yi + int(s.space // 2) + 1, x]
                if not col.any():
                    continue
                mid = len(col) // 2
                # the run nearest the line's y
                idx = np.flatnonzero(col)
                c = idx[np.argmin(np.abs(idx - mid))]
                a = c
                while a > 0 and col[a - 1]:
                    a -= 1
                b = c
                while b < len(col) - 1 and col[b + 1]:
                    b += 1
                if a > 0 and b < len(col) - 1:      # a run that ends inside the window: the line alone
                    runs.append(b - a + 1)
    return float(np.median(runs)) if runs else 3.0


def _open(img: np.ndarray, kh: int, kw: int) -> np.ndarray:
    return cv2.morphologyEx(img, cv2.MORPH_OPEN, np.ones((max(1, kh), max(1, kw)), np.uint8))


def prepare(ink: np.ndarray, staves: Sequence[Staff], barline_xs: Sequence[Tuple[float, float, float]] = ()) -> Page:
    """Read the page's uprights once.  `barline_xs` = (x, y_top, y_bottom) of each barline the page-wide pass read."""
    ink = np.asarray(ink, bool)
    u8 = ink.astype(np.uint8)
    staves = list(staves)
    space = float(np.median([s.space for s in staves])) if staves else 30.0
    lt = line_thickness(ink, staves)
    solid = _open(u8, int(np.ceil(LEVEL_MAX_LINES * lt)) + 1, 1)
    tall = _open(u8, int(round(UPRIGHT_MIN_SP * space)), 1)
    fat = _open(tall, 1, int(round(UPRIGHT_MAX_THICK_SP * space)) + 1)
    thin = (tall & (1 - fat)).astype(np.uint8)
    n, lab, stats, _ = cv2.connectedComponentsWithStats(thin, connectivity=8)
    pieces: List[Stroke] = []
    for i in range(1, n):
        x, y, w, h, area = (int(v) for v in stats[i])
        if h < int(round(UPRIGHT_MIN_SP * space * 0.8)):
            continue
        sub = lab[y:y + h, x:x + w] == i
        rows_any = sub.any(axis=1)
        xa = np.where(rows_any, sub.argmax(axis=1) + x, -1)
        xb = np.where(rows_any, w - 1 - sub[:, ::-1].argmax(axis=1) + x, -1)
        if not rows_any.all():
            xa, xb = _fill_rows(xa, xb)
        pieces.append(Stroke(id=-1, y0=y, y1=y + h - 1, xa=xa.astype(np.int32), xb=xb.astype(np.int32), thick=float(area) / float(h)))
    stem_thick = float(np.median([p.thick for p in pieces])) if pieces else 0.2 * space
    strokes = _bridge(pieces, u8, space, stem_thick)
    labels = np.zeros(ink.shape, np.int32)
    cap = int(round(RUN_ON_MAX_SP * space))
    for k, s in enumerate(strokes):
        s.id = k
        s.ext0 = _run_on(solid, s, -1, cap)
        s.ext1 = _run_on(solid, s, 1, cap)
        for i in range(s.length):
            a, b = int(s.xa[i]), int(s.xb[i])
            if a >= 0:
                labels[s.y0 + i, a:b + 1] = k + 1
    page = Page(ink=ink, solid=solid, staves=staves, line_thick=lt, space=space, strokes=strokes, labels=labels, stem_thick=stem_thick)
    _hold_barlines(page, barline_xs)
    return page


def _run_on(solid: np.ndarray, s: Stroke, step: int, cap: int) -> int:
    """LITOLFF MERGES: beside a black head the stem is not a thin upright any more -- its column lies inside the
    head's own blot -- so the upright the page shows STOPS at the head.  How far the stroke's own column runs on in
    unbroken ink past that end is the stem inside the head (and inside the next head of a stack)."""
    y = s.y0 if step < 0 else s.y1
    a, b = s.cols(y)
    n = 0
    h = solid.shape[0]
    while n < cap and 0 <= y + step < h and solid[y + step, a:b + 1].any():
        y += step
        n += 1
    return n


def _fill_rows(xa: np.ndarray, xb: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    ok = xa >= 0
    idx = np.arange(len(xa))
    return (np.interp(idx, idx[ok], xa[ok]).round().astype(np.int32), np.interp(idx, idx[ok], xb[ok]).round().astype(np.int32))


def _bridge(pieces: List[Stroke], u8: np.ndarray, space: float, stem_thick: float) -> List[Stroke]:
    """Join two pieces of ONE upright: in line (their columns within a stem's thickness), one above the other, and
    between them either unbroken ink on that column (the stem inside a stack of heads: `through="ink"`) or no more
    than a hair of paper (`through="hair"`).  A longer gap is bridged only at a head, by `assemble` (it knows heads)."""
    pieces = sorted(pieces, key=lambda p: (p.y0, p.xc))
    used = [False] * len(pieces)
    out: List[Stroke] = []
    tol = max(2.0, stem_thick)
    hair = HAIR_SP * space
    for i, p in enumerate(pieces):
        if used[i]:
            continue
        cur = p
        used[i] = True
        grew = True
        while grew:
            grew = False
            best = None
            for j, q in enumerate(pieces):
                if used[j] or q.y0 <= cur.y1:
                    continue
                gap = q.y0 - cur.y1 - 1
                if gap > 3.2 * space:
                    break
                ca = (cur.xa[-1] + cur.xb[-1]) / 2.0
                cb = (q.xa[0] + q.xb[0]) / 2.0
                if abs(ca - cb) > tol:
                    continue
                x = int(round((ca + cb) / 2.0))
                col = u8[cur.y1 + 1:q.y0, max(0, x - 1):x + 2].max(axis=1) if gap > 0 else np.ones(0, np.uint8)
                if gap <= 0 or col.all():
                    how = "ink"
                elif gap <= hair or (len(col) - int(col.sum())) <= hair and _longest_zero(col) <= hair:
                    how = "hair"
                else:
                    continue
                if best is None or gap < best[1]:
                    best = (j, gap, how)
            if best is not None:
                j, gap, how = best
                q = pieces[j]
                used[j] = True
                n_gap = q.y0 - cur.y1 - 1
                ga = np.linspace(cur.xa[-1], q.xa[0], n_gap + 2)[1:-1].round().astype(np.int32)
                gb = np.linspace(cur.xb[-1], q.xb[0], n_gap + 2)[1:-1].round().astype(np.int32)
                cur = Stroke(id=-1, y0=cur.y0, y1=q.y1, xa=np.concatenate([cur.xa, ga, q.xa]), xb=np.concatenate([cur.xb, gb, q.xb]),
                             thick=(cur.thick * cur.length + q.thick * q.length) / float(cur.length + q.length), through=cur.through + (how,))
                grew = True
        out.append(cur)
    return out


def _longest_zero(col: np.ndarray) -> int:
    best = run = 0
    for v in col:
        run = 0 if v else run + 1
        best = max(best, run)
    return best


def _hold_barlines(page: Page, barline_xs: Sequence[Tuple[float, float, float]]) -> None:
    for s in page.strokes:
        st = page.staff_at(s.xc, (s.y0 + s.y1) / 2.0)
        if st is None:
            continue
        fills = s.y0 <= st.top + 0.3 * st.space and s.y1 >= st.bottom - 0.3 * st.space
        if not fills:
            continue
        for bx, by0, by1 in barline_xs:
            if abs(bx - s.xc) <= max(4.0, 0.3 * st.space) and by0 - st.space <= st.top and by1 + st.space >= st.bottom:
                s.held = "barline"
                break


# ---------------------------------------------------------------------------------------------------------------------
# the join: a stem and the head whose ink it touches
# ---------------------------------------------------------------------------------------------------------------------

def _reach(row: np.ndarray, x: int, step: int, limit: int) -> int:
    """How far ink runs on from column `x` (exclusive) in direction `step`, up to `limit` pixels."""
    n = 0
    w = row.shape[0]
    x += step
    while 0 <= x < w and n < limit and row[x]:
        n += 1
        x += step
    return n


def touch(page: Page, s: Stroke, box: Sequence[float]) -> Optional[Dict[str, Any]]:
    """Does the stroke's ink touch the ink of the head this box points at?  Asked on the page less its thin level ink,
    inside the box's own rows only: beside the stroke, on the side the head's middle stands, ink must run on into the
    head.  Returns the side, the rows that touch, and `by` = "touch" or "hair" (ink within a hair of the stroke)."""
    hx0, hy0, hx1, hy1 = (float(v) for v in box)
    hw, hh = hx1 - hx0, hy1 - hy0
    if hw <= 0 or hh <= 0:
        return None
    sp = page.space_at((hx0 + hx1) / 2.0, (hy0 + hy1) / 2.0)
    ya, yb = int(np.floor(max(hy0, s.y0 - s.ext0))), int(np.ceil(min(hy1, s.y1 + s.ext1)))
    if yb - ya + 1 < max(3.0, TOUCH_ROWS_HEAD_H * hh):
        return None
    cx = (hx0 + hx1) / 2.0
    a0, b0 = s.cols((ya + yb) // 2)
    mid = (a0 + b0) / 2.0
    if not (hx0 - 0.45 * hw <= mid <= hx1 + 0.45 * hw):
        return None
    inside = ya < s.y0 or yb > s.y1                  # some of the rows are the stem's column INSIDE wider ink
    side = "left" if cx < mid else "right"             # the side of the STROKE the head stands on
    step = -1 if side == "left" else 1
    need = max(4, int(round(TOUCH_REACH_LINES * page.line_thick)))
    hair = max(1, int(round(HEAD_HAIR_SP * sp)))
    rows_touch = rows_hair = 0
    for y in range(ya, yb + 1):
        a, b = s.cols(y)
        edge = a if step < 0 else b
        row = page.solid[y]
        if _reach(row, edge, step, need) >= need:
            rows_touch += 1
            continue
        # a hair of paper, then the head's ink
        for g in range(1, hair + 1):
            x = edge + step * g
            if 0 <= x + step < row.shape[0] and not row[x] and _reach(row, x, step, need) >= need:
                rows_hair += 1
                break
    want = max(3, int(round(TOUCH_ROWS_HEAD_H * hh)))
    # A HOLLOW HEAD MEETS ITS STEM AT ITS RIM, and the rim is thin level ink the `solid` page has not got.  So the
    # same question is asked once more on the page's whole ink, on the rows that are no staff or ledger line's own
    # (a line runs on past every stem and joins nothing), and more rows must answer.
    rows_rim = 0
    if rows_touch + rows_hair < want:
        st = page.staff_at(cx, (hy0 + hy1) / 2.0)
        half = page.line_thick / 2.0 + 1.5
        for y in range(ya, yb + 1):
            if st is not None and st.space > 0:
                k = round((y - st.lines[0]) / st.space)
                if abs(y - (st.lines[0] + k * st.space)) <= half:
                    continue
            a, b = s.cols(y)
            edge = a if step < 0 else b
            if _reach(page.ink[y], edge, step, need) >= need:
                rows_rim += 1
    if rows_touch >= want:
        return {"side": side, "rows": rows_touch, "by": "touch", "overlap_rows": yb - ya + 1, "inside": inside}
    if rows_touch + rows_hair >= want:
        return {"side": side, "rows": rows_touch + rows_hair, "by": "hair", "overlap_rows": yb - ya + 1, "inside": inside}
    if rows_rim >= max(4, int(round(RIM_ROWS_HEAD_H * hh))):
        return {"side": side, "rows": rows_rim, "by": "rim", "overlap_rows": yb - ya + 1, "inside": inside}
    return None


@dataclasses.dataclass
class Note:
    """One stem and everything joined to it by ink.  `heads` = the boxes whose head it touches (each with its side
    and how); `free` = the end no head stands at ("top" stem up, "bottom" stem down, "both" where heads stand at both
    ends, None where the stroke does not run past its heads); `tip` = what hangs at the free end."""
    stroke: int
    heads: List[Dict[str, Any]]
    free: Optional[str]
    tip: Dict[str, Any]
    convention_ok: Optional[bool]


def assemble(page: Page, heads: Sequence[Dict[str, Any]], boxes: Sequence[Dict[str, Any]] = ()) -> Dict[str, Any]:
    """`heads`: [{"key", "box": [x0, y0, x1, y1]}] -- every box some reader kept as a notehead (the box says where to
    look; nothing else is taken from it).  `boxes`: [{"key", "cls", "box"}] -- every other box, asked whether its ink
    is wholly a note's own stroke.  Returns {"notes": [Note], "head": {key: [stroke ids]}, "loose": [head keys no
    stroke touches], "orphans": [stroke ids that touch no head and are no barline], "boxes": {key: {...}}}."""
    for s in page.strokes:
        s.heads = []
    by_head: Dict[str, List[int]] = {}
    for h in heads:
        hx0, hy0, hx1, hy1 = (float(v) for v in h["box"])
        reach_y = int(round(RUN_ON_MAX_SP * page.space))      # a stroke that ENDS above or below and runs on into this head
        ids = np.unique(page.labels[max(0, int(hy0) - reach_y):int(hy1) + reach_y + 1, max(0, int(hx0 - 0.5 * (hx1 - hx0))):int(hx1 + 0.5 * (hx1 - hx0)) + 1])
        for sid in ids:
            if sid == 0:
                continue
            s = page.strokes[int(sid) - 1]
            if s.held:
                continue
            t = touch(page, s, h["box"])
            if t is None:
                continue
            sp = page.space_at((hx0 + hx1) / 2.0, (hy0 + hy1) / 2.0)
            up, down = hy0 - s.y0, s.y1 - hy1                  # how far the stroke runs past the head, each way
            if max(up, down) < PAST_HEAD_SP * sp:
                continue
            s.heads.append(dict(t, key=h["key"], box=[hx0, hy0, hx1, hy1], past_up=up, past_down=down))
            by_head.setdefault(h["key"], []).append(s.id)
    notes: List[Note] = []
    for s in page.strokes:
        if not s.heads:
            continue
        sp = page.space_at(s.xc, (s.y0 + s.y1) / 2.0)
        top = min(h["box"][1] for h in s.heads)
        bot = max(h["box"][3] for h in s.heads)
        up, down = top - s.y0, s.y1 - bot
        if up >= PAST_HEAD_SP * sp and down >= PAST_HEAD_SP * sp:
            free = "both"
        elif up >= PAST_HEAD_SP * sp:
            free = "top"
        elif down >= PAST_HEAD_SP * sp:
            free = "bottom"
        else:
            free = None
        conv = None
        if free == "top":           # stem up: the head at the foot of the stem stands LEFT of it
            foot = max(s.heads, key=lambda h: h["box"][3])
            conv = foot["side"] == "left"
        elif free == "bottom":      # stem down: the head at the top of the stem stands RIGHT of it
            foot = min(s.heads, key=lambda h: h["box"][1])
            conv = foot["side"] == "right"
        tip = read_tip(page, s, free, top, bot) if free in ("top", "bottom") else {"kind": "not_read", "why": "no_free_end" if free is None else "heads_at_both_ends"}
        notes.append(Note(stroke=s.id, heads=s.heads, free=free, tip=tip, convention_ok=conv))
    loose = [h["key"] for h in heads if h["key"] not in by_head]
    orphans = [s.id for s in page.strokes if not s.heads and not s.held]
    return {"notes": notes, "head": by_head, "loose": loose, "orphans": orphans, "boxes": boxes_on_notes(page, notes, boxes)}


# ---------------------------------------------------------------------------------------------------------------------
# third: what hangs at the stem's free end
# ---------------------------------------------------------------------------------------------------------------------

def _runs(col: np.ndarray) -> List[Tuple[int, int]]:
    out: List[Tuple[int, int]] = []
    idx = np.flatnonzero(col)
    if idx.size == 0:
        return out
    a = p = int(idx[0])
    for v in idx[1:]:
        v = int(v)
        if v != p + 1:
            out.append((a, p))
            a = v
        p = v
    out.append((a, p))
    return out


def _trace(page: Page, own: int, x: int, ya: int, yb: int, step: int, band_min: float, sp: float) -> Dict[str, Any]:
    """Follow a band away from the stem, column by column, keeping to the run that continues it.  Stops where the band
    ends or thins under a band's thickness.  Reports how far it ran and the first OTHER upright it met."""
    h, w = page.solid.shape
    met: List[Tuple[int, int]] = []
    seen: set = set()
    n = 0
    lim = int(TRACE_MAX_SP * sp)
    thick0 = yb - ya + 1
    thin_end = False
    while 0 <= x + step < w and n < lim:
        x += step
        lo, hi = max(0, ya - 3), min(h - 1, yb + 3)
        col = page.solid[lo:hi + 1, x]
        best = None
        for a, b in _runs(col):
            a, b = a + lo, b + lo
            ov = min(b, yb) - max(a, ya) + 1
            if ov > 0 and (best is None or ov > best[2]):
                best = (a, b, ov)
        if best is None:
            break
        a, b, _ = best
        # a run that opens out far beyond the band (a head, a stem's own column) is not the band growing
        if b - a + 1 > 2.2 * thick0 + 2:
            lab = page.labels[max(0, ya - 2):yb + 3, x]
            other = [int(v) - 1 for v in np.unique(lab) if v and int(v) - 1 != own]
            if other:                                # an upright's own column: carry on past it on the band's own rows
                for o in other:
                    if o not in seen:
                        seen.add(o)
                        met.append((o, n + 1))
                n += 1
                continue
            break
        if b - a + 1 < 0.6 * band_min:
            thin_end = True
            break
        ya, yb = a, b
        n += 1
        lab = page.labels[max(0, ya - 2):yb + 3, x]
        for v in np.unique(lab):
            o = int(v) - 1
            if v and o != own and o not in seen:
                seen.add(o)
                met.append((o, n))
    return {"run_px": n, "run_sp": round(n / sp, 2), "met": met, "tapers": thin_end, "end_rows": [int(ya), int(yb)]}


def read_tip(page: Page, s: Stroke, free: str, heads_top: float, heads_bottom: float) -> Dict[str, Any]:
    """What hangs at the free end of a joined stem, each side read on its own: thick bands beside the stem (never the
    page's thin level ink), each followed away from the stem.  A band that runs on to another upright is a BEAM; a
    band on the RIGHT that reaches none and stops short is a HOOK (a flag); a short band on the left alone, or bands
    on both sides that reach nothing (a slash crosses the stem), cannot be told here."""
    sp = page.space_at(s.xc, s.y0 if free == "top" else s.y1)
    band_min = max(BAND_MIN_LINES * page.line_thick, BAND_MIN_SP * sp)
    zone = int(round(TIP_ZONE_SP * sp))
    hair = int(round(HAIR_SP * sp))
    # LITOLFF SHATTERS TOO: an inner stem of a beamed group may stop a hair of paper short of its beam.  The tip is
    # read on past the stroke's end by a hair and a beam's own thickness; a band out there counts only where its
    # near edge lies within that hair of the end (`gap`), never across more paper.
    out_past = hair + int(round(1.3 * sp))
    end = s.y0 if free == "top" else s.y1
    if free == "top":
        r0 = max(0, s.y0 - out_past)
        r1 = int(min(s.y0 + zone, heads_top - 0.25 * sp))
    else:
        r0 = int(max(s.y1 - zone, heads_bottom + 0.25 * sp))
        r1 = min(page.solid.shape[0] - 1, s.y1 + out_past)
    if (r1 - end if free == "top" else end - r0) < 0.5 * sp:
        return {"kind": "not_read", "why": "no_room_at_the_tip"}
    d = max(2, int(round(PROBE_SP * sp)))
    sides: Dict[str, List[Dict[str, Any]]] = {"left": [], "right": []}
    for side, step in (("left", -1), ("right", 1)):
        # The band is looked for one probe's width off the stem's edge, as a thick stretch of that column: a flag
        # leaves its stem at a slant and is thin where it meets it; a beam lying on a staff line may meet its first
        # stem through the LINE's ink alone (LITOLFF MERGES).  Either way the band must be joined to the stem by ink
        # on the page itself, somewhere along its own rows -- never across paper.
        e_tip = s.cols(end)[0 if step < 0 else 1]
        x = e_tip + step * d
        if not (0 <= x < page.solid.shape[1]):
            continue
        far = False
        found = [(ra, rb) for ra, rb in _runs(page.solid[r0:r1 + 1, x]) if rb - ra + 1 >= band_min]
        if not found:                                   # the notch beside a first stem: look once more, a hair further off
            x2 = x + step * hair
            if 0 <= x2 < page.solid.shape[1]:
                found = [(ra, rb) for ra, rb in _runs(page.solid[r0:r1 + 1, x2]) if rb - ra + 1 >= band_min]
                if found:
                    x = x2
                    far = True
        for ra, rb in found:
            ra, rb = ra + r0, rb + r0
            t = rb - ra + 1
            if t < band_min:
                continue
            gap = (s.y0 - rb - 1) if free == "top" else (ra - s.y1 - 1)     # paper between the stroke's end and the band
            if gap > hair:
                continue
            joined = False
            for y in range(ra, rb + 1):
                e = s.cols(y)[0 if step < 0 else 1]
                lo_x, hi_x = (x, e) if step < 0 else (e, x)
                if page.ink[y, lo_x:hi_x + 1].all():
                    joined = True
                    break
            if not joined:
                continue
            tr = _trace(page, s.id, x, ra, rb, step, band_min, sp)
            run_sp = tr["run_sp"] + PROBE_SP
            stems_met = [m for m in tr["met"] if page.strokes[m[0]].heads]
            if t > 1.25 * sp:
                kind = "slab"                               # thicker than a beam: a head, two beams with no paper between, a clef
            elif stems_met:
                kind = "beam"                               # A BEAM RUNS FROM STEM TO STEM: it reaches an upright with a head on it
            elif run_sp >= BEAM_RUN_SP and not tr["tapers"]:
                kind = "long"                               # long, level and reaching no stem: a slur's end, a line, a word -- never a beam
            elif side == "right":
                kind = "hook"
            else:
                kind = "stub"
            if far and not stems_met:                   # that far off the stem, only ink that runs on to another stem is this stem's
                continue
            # A FLAG OR BEAM HANGS ON THE STEM: its ink lies beside the stem's own rows.  Ink past the stem's end (a
            # word under a down-stem, the next voice) is the stem's only as a beam that reaches another stem.
            on_stem = min(rb, s.y1) - max(ra, s.y0) + 1
            if on_stem < 0.5 * t and not stems_met:
                continue
            sides[side].append({"rows": [int(ra), int(rb)], "thick_sp": round(t / sp, 2), "run_sp": round(run_sp, 2), "met": [m[0] for m in stems_met], "met_other": len(tr["met"]) - len(stems_met),
                                "tapers": tr["tapers"], "kind": kind, "gap_px": max(0, int(gap))})
    L, R = sides["left"], sides["right"]
    n_beam = max(sum(1 for b in L if b["kind"] == "beam"), sum(1 for b in R if b["kind"] == "beam"))
    stubs = max(sum(1 for b in L if b["kind"] == "stub"), 0)
    hooks = sum(1 for b in R if b["kind"] == "hook")
    slab = any(b["kind"] == "slab" for b in L + R)
    longs = sum(1 for b in L + R if b["kind"] == "long")
    out: Dict[str, Any] = {"left": L, "right": R, "zone": [int(r0), int(r1)], "band_min_px": round(band_min, 1)}
    if slab:
        out.update(kind="cannot_tell", why="a_slab_at_the_tip")
    elif n_beam:
        # a short band beside a counted beam is a partial beam of the same stem (the dotted figure's sixteenth)
        per_side = [sum(1 for b in side if b["kind"] in ("beam", "stub", "hook")) for side in (L, R)]
        out.update(kind="beam", levels=max(per_side), full=n_beam)
    elif longs:
        out.update(kind="cannot_tell", why="a_long_band_reaches_no_stem")
    elif hooks and not L:
        out.update(kind="flag", hooks=hooks)
    elif hooks and L:
        out.update(kind="cannot_tell", why="ink_on_both_sides_reaches_no_stem")
    elif stubs:
        out.update(kind="cannot_tell", why="a_short_band_on_the_left_alone")
    else:
        out.update(kind="bare")
    return out


# ---------------------------------------------------------------------------------------------------------------------
# a box whose ink is wholly a note's own stroke
# ---------------------------------------------------------------------------------------------------------------------

def boxes_on_notes(page: Page, notes: Sequence[Note], boxes: Sequence[Dict[str, Any]]) -> Dict[str, Dict[str, Any]]:
    """For every other box: of its own ink (the page less thin level ink, inside the box), the share that is a JOINED
    stem's ink, and which stem.  Nothing is renamed: the share and the stroke are filed; the caller asks its rule."""
    joined = np.zeros(len(page.strokes) + 1, bool)
    for n in notes:
        joined[n.stroke + 1] = True
    out: Dict[str, Dict[str, Any]] = {}
    H, W = page.solid.shape
    for b in boxes:
        x0, y0, x1, y1 = (int(round(float(v))) for v in b["box"])
        x0, y0, x1, y1 = max(0, x0), max(0, y0), min(W - 1, x1), min(H - 1, y1)
        if x1 <= x0 or y1 <= y0:
            continue
        sol = page.solid[y0:y1 + 1, x0:x1 + 1].astype(bool)
        lab = page.labels[y0:y1 + 1, x0:x1 + 1]
        n_ink = int(sol.sum())
        if n_ink == 0:
            out[b["key"]] = {"ink_px": 0, "stem_share": None, "stroke": None}
            continue
        on = lab[sol]
        on = on[joined[on]]
        on = on[on > 0]
        share = float(on.size) / float(n_ink)
        stroke = int(np.bincount(on).argmax()) - 1 if on.size else None
        rec: Dict[str, Any] = {"ink_px": n_ink, "stem_share": round(share, 3), "stroke": stroke}
        if stroke is not None:
            s = page.strokes[stroke]
            # how much of the box's HEIGHT the stem fills, and the ink left over once the stem's column is taken out
            cols = np.zeros(sol.shape, bool)
            for y in range(max(y0, s.y0), min(y1, s.y1) + 1):
                a, c = s.cols(y)
                cols[y - y0, max(0, a - 1 - x0):max(0, c + 2 - x0)] = True
            rest = sol & ~cols
            rec["left_over_px"] = int(rest.sum())
            rec["left_over_share"] = round(float(rest.sum()) / float(n_ink), 3)
            rec["stem_rows_share"] = round(float(min(y1, s.y1) - max(y0, s.y0) + 1) / float(y1 - y0 + 1), 3)
        out[b["key"]] = rec
    return out
