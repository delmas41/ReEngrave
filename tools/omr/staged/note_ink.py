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
#: A stem that ENDS in its head: the touch is asked over this much of the stroke's end, and this many rows must answer.
END_ZONE_SP = 0.5
END_ROWS_MIN = 3
#: A stem broken AT a head: the break is no longer than this (a head is about a space tall), and ink stands on the stem's line over at
#: least this share of it.
BREAK_MAX_SP = 1.3
BREAK_INK_SHARE = 0.3
#: Three heads on one side of a stem fill at least this much of it (a third, a third, and a head); two boxes on the same ink are one
#: head where they share this much of their area.
THREE_HEADS_MIN_SP = 2.9
SAME_HEAD_IOU = 0.5
#: A stem runs past its head by at least this much, or it is not a stem of that head.
PAST_HEAD_SP = 0.9
#: a stem stands free of every head it touches for at least this much of its length (the same measure, asked of the whole stroke)
FREE_OF_ITS_HEADS_SP = 0.9
#: beside an upright of a stem's size, an upright shorter than this or thinner than this share of the page's own stems is not a stem
LESSER_MIN_SP = 2.0
#: Round 5: a stem that runs on this far past its outermost beam does not end at a beam (`read_tip`): 1,700 beamed stems on nine pages of both
#: publishers end 0.72 of a space past theirs at the most, the one tie read as a beam (Litolff page 14) lies 1.37 and 1.95 short of the two ends.
PAST_THE_BEAM_SP = 1.0
LESSER_THICK_STEMS = 0.5
#: A stem's column is followed on into wider ink (the head it ends in, a stack of heads) no farther than this.
RUN_ON_MAX_SP = 4.0
#: The tip is read beside the stem at this distance from its edge, over this much of its free end.
PROBE_SP = 0.30
TIP_ZONE_SP = 2.7
#: A band is thicker than this many staff lines and this share of a space (a beam "has a unique thickness from a
#: staff line", Sean 12-10).
BAND_MIN_LINES = 1.6
BAND_MIN_SP = 0.40
#: A barline read holds a stroke where it stands within this many stem thicknesses of the stroke's own centre line (on its ink).
BARLINE_ON_STEM_THICKS = 1.0
#: A partial beam lies within this many of its full beam's thicknesses of it, and is about as thick as it.
PARTIAL_APART_BEAMS = 1.0
PARTIAL_THICK_LO = 0.6
PARTIAL_THICK_HI = 1.5
PARTIAL_RUN_MIN_SP = 0.7
#: The next stem of a beam stands at least this far off (a head is about 1.2 spaces wide).
BEAM_NEXT_STEM_MIN_SP = 1.3
#: A beam's thickness, column by column from its stem to the next, is FILED (`thick_spread`, `steady`); round 2 measured it and it does
#: not tell a beam from a letter (5% of his true beams vary by more than 0.37 of themselves), so nothing is decided on it.
STEADY_SHARE = 0.40
#: A band this many of the page's own beams thick is no single beam; the page size needs this many beams read.
SLAB_BEAMS = 1.5
PAGE_BEAMS_MIN = 12
#: A flag: rooted within this of its stem's end, nothing of it further past the end than this; the window it is read in.
HOOK_ROOT_SP = 1.0
HOOK_BEYOND_SP = 0.30
HOOK_BACK_MIN_SP = 1.2
HOOK_LEFT_SP = 0.25
HOOK_WINDOW_PAST_SP = 1.0
HOOK_WINDOW_BACK_SP = 4.2
HOOK_WINDOW_WIDE_SP = 2.4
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
    breaks: List[Tuple[int, int]] = dataclasses.field(default_factory=list)   # rows bridged AT a head (`through="head"`): no stem ink of its own there
    free_of_heads_sp: Optional[float] = None    # its length outside the rows of every head it touches, in staff spaces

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
    beam_thick: Optional[float] = None  # the page's own beam thickness, known once the tips are read (`assemble`)
    not_stems: Dict[int, Dict[str, Any]] = dataclasses.field(default_factory=dict)   # uprights at a head that are not its stem, and why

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
    pieces = _join_jogs(pieces, u8, stem_thick)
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


def _join_jogs(pieces: List[Stroke], u8: np.ndarray, stem_thick: float) -> List[Stroke]:
    """ONE STEM PRINTED WITH A JOG (round 2, Litolff p1 Viola bar 42): the plate shows the stem's upper and lower halves a stem's width apart,
    side by side over some rows, the ink between them too short a run to be an upright of its own -- so the page shows two uprights, each
    sticking out one way.  They are one stroke where, over the rows they share, their ink is ONE piece of ink (no paper between them on at
    least half of those rows) and together they are still no wider than a stem and a half.  Never two stems a head apart (a unison's two
    stems have paper, or a head, between them)."""
    pieces = sorted(pieces, key=lambda p: (p.y0, p.xc))
    used = [False] * len(pieces)
    out: List[Stroke] = []
    for i, p in enumerate(pieces):
        if used[i]:
            continue
        cur = p
        used[i] = True
        grew = True
        while grew:
            grew = False
            for j, q in enumerate(pieces):
                if used[j] or q.y0 <= cur.y0 or q.y0 > cur.y1 or q.y1 <= cur.y1:
                    continue                                    # staggered only: q starts inside cur and runs on past its end
                ya, yb = q.y0, cur.y1
                rows = one = 0
                wide = 0.0
                for y in range(ya, yb + 1):
                    a1, b1 = cur.cols(y)
                    a2, b2 = q.cols(y)
                    lo, hi = min(a1, a2), max(b1, b2)
                    rows += 1
                    wide = max(wide, hi - lo + 1)
                    if u8[y, lo:hi + 1].all():
                        one += 1
                if rows < 3 or one < 0.5 * rows or wide > 2.6 * max(stem_thick, 3.0):
                    continue
                n = q.y1 - cur.y0 + 1
                xa = np.full(n, -1, np.int32)
                xb = np.full(n, -1, np.int32)
                for y in range(cur.y0, q.y1 + 1):
                    k = y - cur.y0
                    cs = [c for c in ((cur.cols(y) if y <= cur.y1 else None), (q.cols(y) if y >= q.y0 else None)) if c is not None]
                    xa[k] = min(c[0] for c in cs)
                    xb[k] = max(c[1] for c in cs)
                cur = Stroke(id=-1, y0=cur.y0, y1=q.y1, xa=xa, xb=xb, thick=(cur.thick * cur.length + q.thick * q.length) / float(cur.length + q.length),
                             through=cur.through + q.through + ("jog",))
                used[j] = True
                grew = True
                break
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
        # A STEM BELONGS TO ITS NOTE'S OWN STAFF (page fact, Sean 2026-11-13; round 3).  An upright that runs through TWO whole staves, top line
        # to bottom line of each, is a barline or a bracket the page-wide pass did not claim (full-size Litolff page 1 Viola bar 18, page 2
        # Violin II bar 49, page 5 Violin bar 168: such a line met a head's rim beside the head's own stem and made it "two stems").  It is
        # held as no head's stem; nobody's claim is made for it here.  Never an upright that fills one staff only (a far chord's long stem).
        whole = [st_ for st_ in page.staves if s.y0 <= st_.top - 0.3 * st_.space and s.y1 >= st_.bottom + 0.3 * st_.space
                 and st_.x0 <= s.xc <= st_.x1]
        if len(whole) >= 2:
            s.held = "through_two_staves"
            continue
        st = page.staff_at(s.xc, (s.y0 + s.y1) / 2.0)
        if st is None:
            continue
        fills = s.y0 <= st.top + 0.3 * st.space and s.y1 >= st.bottom - 0.3 * st.space
        if not fills:
            continue
        for bx, by0, by1 in barline_xs:
            # THE BARLINE'S OWN COLUMN (round 2): the stroke is the barline's where the barline read stands ON the stroke's ink, never merely
            # near it -- the last note of a bar may carry a long stem a third of a space before its barline (Litolff p7 Viola bar 228: two
            # stems held as barlines at 0.3 sp, their heads left with no stem).
            if abs(bx - s.xc) <= BARLINE_ON_STEM_THICKS * max(s.thick, page.stem_thick) and by0 - st.space <= st.top and by1 + st.space >= st.bottom:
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
    if yb - ya + 1 < 3:
        return None
    cx = (hx0 + hx1) / 2.0
    a0, b0 = s.cols((ya + yb) // 2)
    mid = (a0 + b0) / 2.0
    if not (hx0 - 0.45 * hw <= mid <= hx1 + 0.45 * hw):
        return None
    if yb - ya + 1 < max(3.0, TOUCH_ROWS_HEAD_H * hh):
        # too few shared rows for a stem that passes beside its head: only a stem that ENDS in the head may still touch it (below)
        side = "left" if cx < mid else "right"
        end = _end_touch(page, s, (hx0, hy0, hx1, hy1), -1 if side == "left" else 1, max(4, int(round(TOUCH_REACH_LINES * page.line_thick))))
        return dict(end, side=side, overlap_rows=yb - ya + 1, inside=False, span=[int(ya), int(yb)]) if end else None
    inside = ya < s.y0 or yb > s.y1                  # some of the rows are the stem's column INSIDE wider ink
    side = "left" if cx < mid else "right"             # the side of the STROKE the head stands on
    step = -1 if side == "left" else 1
    for ba, bb in s.breaks:
        # THE STEM STOPS AT THIS HEAD AND GOES ON PAST IT (page-facts 2026-12-16, the worn hollow head): the two pieces were joined through
        # the head's own ink standing on the stem's line; the head is on the stem `by="break"` -- filed apart from a touch, it only narrows.
        if min(bb, hy1) - max(ba, hy0) + 1 >= 0.5 * (bb - ba + 1):
            return {"side": side, "rows": int(bb - ba + 1), "by": "break", "overlap_rows": yb - ya + 1, "inside": inside, "span": [int(max(ba, ya)), int(min(bb, yb))]}
    need = max(4, int(round(TOUCH_REACH_LINES * page.line_thick)))
    hair = max(1, int(round(HEAD_HAIR_SP * sp)))
    rows_touch = rows_hair = 0
    met: List[int] = []                                # the rows of the stroke the head's ink meets: the head's own length along it, by ink
    for y in range(ya, yb + 1):
        a, b = s.cols(y)
        edge = a if step < 0 else b
        row = page.solid[y]
        if _reach(row, edge, step, need) >= need:
            rows_touch += 1
            met.append(y)
            continue
        # a hair of paper, then the head's ink
        for g in range(1, hair + 1):
            x = edge + step * g
            if 0 <= x + step < row.shape[0] and not row[x] and _reach(row, x, step, need) >= need:
                rows_hair += 1
                met.append(y)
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
                met.append(y)
    span = [int(min(met)), int(max(met))] if met else [int(ya), int(yb)]
    if rows_touch >= want:
        return {"side": side, "rows": rows_touch, "by": "touch", "overlap_rows": yb - ya + 1, "inside": inside, "span": span}
    if rows_touch + rows_hair >= want:
        return {"side": side, "rows": rows_touch + rows_hair, "by": "hair", "overlap_rows": yb - ya + 1, "inside": inside, "span": span}
    if rows_rim >= max(4, int(round(RIM_ROWS_HEAD_H * hh))):
        return {"side": side, "rows": rows_rim, "by": "rim", "overlap_rows": yb - ya + 1, "inside": inside, "span": span}
    end = _end_touch(page, s, (hx0, hy0, hx1, hy1), step, need)
    if end:
        return dict(end, side=side, overlap_rows=yb - ya + 1, inside=inside, span=[int(ya), int(yb)])
    return None


def _end_touch(page: Page, s: Stroke, box: Tuple[float, float, float, float], step: int, need: int) -> Optional[Dict[str, Any]]:
    """A STEM THAT ENDS IN ITS HEAD (round 2).  A slanted hollow head hangs on its stem by its tip: the stem stops inside the head's own rows
    and the two inks meet over a few rows only (Litolff p2 Oboes bar 49: four rows), far fewer than a stem that passes beside a head shows.
    So where the stroke's END lies inside the head's rows, the touch is asked AT THAT END, on the page's whole ink, off the staff lines' own
    rows: along the last half space of the stroke, and on the rows just past its end, ink must run on from the stroke's edge into the head.
    `by="end"`.  Never across paper; never a stroke that passes on beyond the head (that stroke is asked the passing question above)."""
    hx0, hy0, hx1, hy1 = box
    sp = page.space_at((hx0 + hx1) / 2.0, (hy0 + hy1) / 2.0)
    st = page.staff_at((hx0 + hx1) / 2.0, (hy0 + hy1) / 2.0)
    half = page.line_thick / 2.0 + 1.5

    def on_a_line(y: int) -> bool:
        if st is None or st.space <= 0:
            return False
        k = round((y - st.lines[0]) / st.space)
        return abs(y - (st.lines[0] + k * st.space)) <= half

    H, W = page.ink.shape
    best = None
    for end, away in ((s.y0, 1), (s.y1, -1)):              # `away`: the way the stroke runs on from this end
        if not (hy0 - 1 <= end <= hy1 + 1):
            continue
        rows = 0
        for i in range(int(round(END_ZONE_SP * sp))):
            y = end + away * i
            if not (hy0 <= y <= hy1) or not (s.y0 <= y <= s.y1):
                break
            if on_a_line(y):
                continue
            a, b = s.cols(y)
            if _reach(page.ink[y], a if step < 0 else b, step, need) >= need:
                rows += 1
        cap = 0
        a, b = s.cols(end)
        edge = a if step < 0 else b
        for i in (1, 2, 3):                                # the head's ink standing on the stem's end, a pixel to the side allowed
            y = end - away * i
            if not (0 <= y < H) or not (hy0 - 1 <= y <= hy1 + 1) or on_a_line(y):
                continue
            row = page.ink[y]
            if _reach(row, edge, step, need) >= need or (0 <= edge + step < W and _reach(row, edge + step, step, need) >= need) \
                    or _reach(row, edge - step, step, need + 1) >= need + 1:
                cap += 1
        if rows >= 1 and rows + cap >= END_ROWS_MIN and (best is None or rows + cap > best[0]):
            best = (rows + cap, "top" if away > 0 else "bottom")
    if best is None:
        return None
    # THE WEAKEST TOUCH ANSWERS ONLY WHERE THE CONVENTION AGREES (page fact: stem up -> the head stands left of it, stem down -> right): a
    # stem that hangs DOWN from this head has the head on its right, one that rises from it has the head on its left.  The other way
    # round the few rows are the next note's rim brushing a stem's foot (98 such second "stems" on Litolff's beamed runs, round 2).
    if (best[1] == "top") != (step > 0):
        return None
    return {"rows": best[0], "by": "end", "stem_end": best[1]}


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


#: The turned head of a second stands this far (in its staff's spaces, centre to centre) from the head it is a second to: a half space,
#: read loosely on both sides -- it only keeps an upright that would otherwise be set aside.
SECOND_APART_SP = (0.25, 0.8)


def _staff_of(key: str) -> Optional[str]:
    """`glyph/<page>/<system>/<staff>/<cell>/<n>` -> "<system>/<staff>" (None for any other key: then every head counts as one staff's)."""
    p = str(key).split("/")
    return "/".join(p[2:4]) if len(p) >= 6 and p[0] == "glyph" else None


def _against_its_own_way(page: Page, s: Stroke, h: Dict[str, Any], sp: float) -> Optional[bool]:
    """Round 3. Whether the head `h` stands on the proper side of the upright `s` for the upright's OWN way, read from its other heads and its
    free end: True (stem up and the head left of it, or stem down and the head right of it), False (against it), None (cannot tell: no other
    head on the upright, no single free end, or the head is the turned head of a second beside one of the upright's heads)."""
    # the same head boxed again from another staff's crop is this head, not another; and a stem belongs to its note's own staff (page fact,
    # Sean 2026-11-13), so a head of ANOTHER staff the upright also meets (two staves' stems meeting end to end) does not give its way
    others = [o for o in s.heads if o["key"] != h["key"] and _iou(o["box"], h["box"]) < SAME_HEAD_IOU and _staff_of(o["key"]) == _staff_of(h["key"])]
    if not others:
        return None
    top = min(o["box"][1] for o in others)
    bot = max(o["box"][3] for o in others)
    up, down = top - s.y0 >= PAST_HEAD_SP * sp, s.y1 - bot >= PAST_HEAD_SP * sp
    if up == down:
        return None
    proper = "left" if up else "right"
    if h["side"] == proper:
        return True
    cy = (h["box"][1] + h["box"][3]) / 2.0
    lo, hi = SECOND_APART_SP
    if any(o["side"] == proper and lo * sp <= abs((o["box"][1] + o["box"][3]) / 2.0 - cy) <= hi * sp for o in others):
        return None
    return False


def assemble(page: Page, heads: Sequence[Dict[str, Any]], boxes: Sequence[Dict[str, Any]] = ()) -> Dict[str, Any]:
    """`heads`: [{"key", "box": [x0, y0, x1, y1]}] -- every box some reader kept as a notehead (the box says where to
    look; nothing else is taken from it).  `boxes`: [{"key", "cls", "box"}] -- every other box, asked whether its ink
    is wholly a note's own stroke.  Returns {"notes": [Note], "head": {key: [stroke ids]}, "loose": [head keys no
    stroke touches], "orphans": [stroke ids that touch no head and are no barline], "boxes": {key: {...}}}."""
    for s in page.strokes:
        s.heads = []
    _bridge_at_heads(page, heads)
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
    set_aside: Dict[str, Dict[str, Any]] = {}
    # A STEM STANDS FREE OF ITS HEADS FOR SOME OF ITS LENGTH (round 2, the page reads of 2026-12-26: full-size Litolff page 9 -- Oboe bar
    # 286, Flute bar 287, Bassoon bar 280, and the stacked half notes of Oboe bar 291, Horn bar 288, Viola bar 289).  Where two heads
    # touch, the column they meet on is a long run of ink, and so are the rims of two hollow heads one above the other: an upright by
    # its shape, lying wholly inside the heads it "touches".  That is HEAD ink.  Read on the ink: each head's own length along the
    # stroke is the rows its ink meets it (`span`); a stroke with less than `FREE_OF_ITS_HEADS_SP` of its length outside every head's
    # rows is no stem and joins nothing.  Never a stroke with a free length (the shortest real stem runs a space and more past its head).
    for s in page.strokes:
        if not s.heads:
            continue
        covered = np.zeros(int(s.y1 - s.y0 + 1), bool)
        for h_ in s.heads:
            a_, b_ = h_.get("span") or (h_["box"][1], h_["box"][3])
            a_, b_ = int(max(a_, s.y0)), int(min(b_, s.y1))
            if b_ >= a_:
                covered[a_ - int(s.y0):b_ - int(s.y0) + 1] = True
        sp_ = page.space_at((s.heads[0]["box"][0] + s.heads[0]["box"][2]) / 2.0, (s.heads[0]["box"][1] + s.heads[0]["box"][3]) / 2.0)
        s.free_of_heads_sp = round(float((~covered).sum()) / sp_, 2) if sp_ > 0 else None
        if s.free_of_heads_sp is not None and s.free_of_heads_sp < FREE_OF_ITS_HEADS_SP:
            page.not_stems[s.id] = {"head": s.heads[0]["key"], "why": "no_length_free_of_its_heads", "heads": [h_["key"] for h_ in s.heads],
                                    "free_sp": s.free_of_heads_sp}
            for h_ in s.heads:
                by_head[h_["key"]].remove(s.id)
                if not by_head[h_["key"]]:
                    del by_head[h_["key"]]
            s.heads = []
    _join_across_a_hair(page, heads, by_head)
    # OF TWO UPRIGHTS AT ONE HEAD, THE ONE THAT STANDS AGAINST THE CONVENTION AT THAT HEAD IS NOT ITS STEM (round 2; page fact: stem up ->
    # the head stands left of it, stem down -> right).  It is an accidental's own upright, the NEXT NOTE'S STEM brushing the head in a
    # tight bar (Litolff merges: Violin II bar 17 -- that stem keeps its own head and loses only this one), a bracket.  Only where another
    # upright at the head stands WITH the convention: the turned head of a second stands on the "wrong" side of its own stem by rule, and
    # it has no other upright, so it stays.  (Measured on his beats, 2026-12-26: where a head stands against one upright and with another,
    # the notes on the first upright sound on ANOTHER beat 19 times on Litolff and on the same beat 3 times and once on Brahms -- and in
    # those four the upright that keeps the convention carries a note of the same beat too.)  Never an upright that runs on past the
    # head both ways (a stem through the middle of a chord).
    for key, sids in list(by_head.items()):
        if len(sids) < 2:
            continue
        conv = {}
        for sid in sids:
            h_ = next(h_ for h_ in page.strokes[sid].heads if h_["key"] == key)
            sp_ = page.space_at((h_["box"][0] + h_["box"][2]) / 2.0, (h_["box"][1] + h_["box"][3]) / 2.0)
            up_, down_ = h_["past_up"] >= PAST_HEAD_SP * sp_, h_["past_down"] >= PAST_HEAD_SP * sp_
            if up_ and down_:
                # ROUND 3: AN UPRIGHT THAT RUNS ON PAST THE HEAD BOTH WAYS IS JUDGED BY ITS OWN WAY -- the free end over ALL its heads (the
                # stem's direction, read on its ink).  The next note's stem brushing this head in a tight bar (full-size Litolff page 1 Violin
                # I bar 18, page 3 Horn bar 111, page 8 Flute bars 247-248) and a flag's tail curling back up to the head (page 3 Clarinet
                # bars 110 and 112, page 7 Clarinet 246; Brahms page 1 Bassoon 9, page 4 Bassoon 71 and 76) run past the head both ways, and
                # the head stands on the wrong side of them for THEIR way.  Never the turned head of a second: a head a half space from
                # another head of that upright on its proper side keeps it (a second's upper note right of an up stem, lower note left of
                # a down stem); never an upright with no free end of its own (no way to read).
                conv[sid] = _against_its_own_way(page, page.strokes[sid], h_, sp_)
            else:
                conv[sid] = (h_["side"] == "left") if up_ else (h_["side"] == "right")
        if not any(v is True for v in conv.values()):
            continue
        for sid in list(sids):
            st_ = page.strokes[sid]
            if conv[sid] is not False:
                continue
            st_.heads = [h_ for h_ in st_.heads if h_["key"] != key]
            sids.remove(sid)
            was = page.not_stems.setdefault(sid, {"head": key, "why": "against_the_stem_convention_beside_a_stem_that_keeps_it", "heads": []})
            was["heads"].append(key)
    # OF TWO UPRIGHTS THAT LEAVE ONE HEAD THE SAME WAY, THE ONE WHOSE INK TOUCHES THE HEAD IS ITS STEM (round 2; Litolff page 9, Violin bar
    # 297: a natural's right leg met the head by its rim beside the head's own stem, was filed as a stem, and its claim cost the bar its
    # natural).  A head has one stem each way; an upright that meets it only by a weaker sign (a hair, a rim, an end, a break) beside one
    # that touches it and goes the same way is another mark's.  Never where the two go opposite ways (two voices on one head).
    for key, sids in list(by_head.items()):
        if len(sids) < 2:
            continue
        how = {}
        for sid in sids:
            h_ = next(h_ for h_ in page.strokes[sid].heads if h_["key"] == key)
            how[sid] = ("up" if h_["past_up"] > h_["past_down"] else "down", h_["by"])
        for sid in list(sids):
            way, by_ = how[sid]
            if by_ == "touch" or not any(o_ != sid and how[o_] == (way, "touch") for o_ in sids):
                continue
            st_ = page.strokes[sid]
            st_.heads = [h_ for h_ in st_.heads if h_["key"] != key]
            sids.remove(sid)
            was = page.not_stems.setdefault(sid, {"head": key, "why": "a_weaker_sign_beside_a_stem_that_touches_the_head", "heads": []})
            was["heads"].append(key)
    _uprights_out_of_the_middle_of_a_head(page, by_head)
    # A HAIRLINE OR A STUB BESIDE A STEM IS NOT A STEM (round 2; Litolff page 1: Horns bar 46, the rim of a hollow head beside its stem --
    # an upright three pixels thick where the page's stems are six -- and the stubs of 1.5 to 2 spaces at a slur's end or a letter's edge).
    # Sized from the page's own stems: an upright thinner than `LESSER_THICK_STEMS` of the page's stem thickness, or shorter than
    # `LESSER_MIN_SP`, is the lesser one; it is not this head's stem where an upright of a stem's size touches the head.  (On his pages
    # the shortest of 3,534 single stems that are right runs 2.4 spaces on Litolff, 2.5 on Brahms; the thinnest 1 in 100 is two thirds
    # of the page's stem.)  Never where no upright of a stem's size touches the head: then the lesser one is all the head has.
    def _stem_sized(st_: Stroke, sp_: float) -> bool:
        return (st_.y1 - st_.y0 + 1) >= LESSER_MIN_SP * sp_ and (page.stem_thick <= 0 or st_.thick >= LESSER_THICK_STEMS * page.stem_thick)
    for key, sids in list(by_head.items()):
        if len(sids) < 2:
            continue
        h0_ = next(h_ for h_ in page.strokes[sids[0]].heads if h_["key"] == key)
        sp_ = page.space_at((h0_["box"][0] + h0_["box"][2]) / 2.0, (h0_["box"][1] + h0_["box"][3]) / 2.0)
        sized = {sid: _stem_sized(page.strokes[sid], sp_) for sid in sids}
        touches = {sid: next(h_ for h_ in page.strokes[sid].heads if h_["key"] == key)["by"] == "touch" for sid in sids}
        if not any(sized[sid] and touches[sid] for sid in sids):
            continue
        for sid in list(sids):
            if sized[sid]:
                continue
            st_ = page.strokes[sid]
            st_.heads = [h_ for h_ in st_.heads if h_["key"] != key]
            sids.remove(sid)
            was = page.not_stems.setdefault(sid, {"head": key, "why": "a_hairline_or_a_stub_beside_a_stem", "heads": []})
            was["heads"].append(key)
    # TWO TOUCHING HEADS ARE TWO HEADS, NOT THREE (round 2, Probe DL: Litolff p9 Bassoon bars 278-279, p7 Horn bars 234 and 236).  Two heads
    # a third apart on one side of a stem are one blot of ink, and the detector may draw a third box across the place they meet.  Heads on
    # ONE side of a stem stand a third apart at the least, so three of them fill three spaces of the stem; where the ink the three boxes
    # stand on is shorter than that (`THREE_HEADS_MIN_SP`, read on the ink beside the stem, top of the upper head to foot of the lower),
    # the ink holds TWO heads and the three boxes stand on it: that is FILED on the middle box (`crowded`: the count by ink, the boxes).
    # WHICH box is the one too many is not said here -- on his pages the note is tied to the middle box as often as not (35 of 85 on
    # Litolff) -- it is the head counter's to say.  The same head boxed again from another staff's crop is one head.  Never where the
    # ink is long enough for three (a real triad stays three).
    for st_ in page.strokes:
        if len(st_.heads) < 3:
            continue
        for side_ in ("left", "right"):
            groups_: List[List[Dict[str, Any]]] = []
            for h_ in sorted((h_ for h_ in st_.heads if h_["side"] == side_), key=lambda h_: (h_["box"][1] + h_["box"][3]) / 2.0):
                for g_ in groups_:
                    if any(_iou(o_["box"], h_["box"]) >= SAME_HEAD_IOU for o_ in g_):
                        g_.append(h_)
                        break
                else:
                    groups_.append([h_])
            i_ = 0
            while i_ + 2 < len(groups_):
                a_, m_, b_ = groups_[i_], groups_[i_ + 1], groups_[i_ + 2]
                sp_ = page.space_at(st_.xc, (m_[0]["box"][1] + m_[0]["box"][3]) / 2.0)
                span = _ink_rows_beside(page, st_, side_, min(h_["box"][1] for h_ in a_), max(h_["box"][3] for h_ in b_),
                                        max(h_["box"][2] - h_["box"][0] for h_ in a_ + m_ + b_), sp_)
                if span is not None and span < THREE_HEADS_MIN_SP * sp_:
                    for h_ in m_:
                        set_aside[h_["key"]] = {"why": "three_boxes_on_the_ink_of_two_heads", "heads": [a_[0]["key"], b_[0]["key"]], "ink_rows_sp": round(span / sp_, 2), "stroke": st_.id,
                                                "side": side_, "by": h_["by"], "heads_by_ink": 2, "boxes": [h2["key"] for g2 in (a_, m_, b_) for h2 in g2]}
                    del groups_[i_ + 1]
                else:
                    i_ += 1
    # (a set-aside box stays on its stem -- its ink does touch it -- with the mark beside it: whether it is a head is the head counter's to say)
    notes: List[Note] = []
    spans: Dict[int, Tuple[float, float]] = {}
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
        spans[s.id] = (top, bot)
    # A FLAG'S OWN TAIL IS NOT A SECOND STEM (round 2, Brahms p4 Trumpet bar 78, p1 Viola bar 9): on a short stem the flag curls back and
    # touches its own head, and its tail is a thin upright that touches the head on the other side.  An upright whose ink lies inside the
    # hook of another stem, and whose every head is that stem's too, is that stem's flag: it is filed so (`held="flag_of:<stem>"`) and
    # carries no head.  Never an upright with a head of its own (the next note's stem, which a flag may touch).
    # ROUND 4: NEVER AN UPRIGHT THAT RUNS ON PAST ITS HEADS AWAY FROM THE FLAG AS FAR AS A STEM'S FREE END DOES (`PAST_HEAD_SP`).  A flag hangs
    # from its stem's free end and curls back toward the head: its tail lies between the head and that end.  An upright that leaves the head
    # the OTHER way is the second stem of one head -- two voices on one head (page fact, Sean 2026-10-10), each stem with its own flag.  Full-size
    # Litolff page 7, Oboe bar 242: the F5 eighth of both oboes, a stem up and a stem down, each flagged; the down stem's flag curls up to the
    # head, its hook met the up stem, and the up stem was filed as that flag's tail -- the F5 lost its upper voice and the tie from bar 241.
    by_stroke = {n_.stroke: n_ for n_ in notes}
    for n_ in list(notes):
        mine = {h_["key"] for h_ in n_.heads}
        for b_ in n_.tip.get("right", []):
            for o in (b_.get("hook") or {}).get("others", ()):
                m_ = by_stroke.get(o)
                if m_ is None or m_ is n_ or not {h_["key"] for h_ in m_.heads} <= mine:
                    continue
                so_ = page.strokes[o]
                sp_o = page.space_at(so_.xc, (so_.y0 + so_.y1) / 2.0)
                if n_.free == "bottom" and min(h_["box"][1] for h_ in m_.heads) - so_.y0 >= PAST_HEAD_SP * sp_o:
                    continue        # the flag hangs below; this upright stands up past the head: the other voice's stem
                if n_.free == "top" and so_.y1 - max(h_["box"][3] for h_ in m_.heads) >= PAST_HEAD_SP * sp_o:
                    continue        # the flag hangs above; this upright runs down past the head: the other voice's stem
                page.strokes[o].held = "flag_of:%d" % n_.stroke
                page.strokes[o].heads = []
                notes.remove(m_)
                del by_stroke[o]
                for k_ in mine:
                    if o in by_head.get(k_, ()):
                        by_head[k_].remove(o)
    on_a_beam = _boxes_on_the_beam_at_a_stems_end(page, notes, by_head, spans)
    on_a_blot = _boxes_on_a_blot_at_a_stems_end(page, notes, by_head, spans)
    on_a_flag = _boxes_on_the_flag_at_a_stems_end(page, notes, by_head, spans, heads)
    _free_end_past_a_box_on_a_head_and_its_flag(page, notes, spans, heads)
    no_head = _boxes_with_less_than_half_a_head(page, notes, by_head, spans, heads)
    # A BEAM IS TOLD BY ITS THICKNESS AGAINST THE PAGE'S OWN BEAMS (round 2): once every tip is read, the page's beam thickness is the middle one
    # of the beams found; a band half as thick again as that is no single beam (two beams with no paper between, a letter, a head) and
    # the tip is read again knowing it.  Fewer than `PAGE_BEAMS_MIN` beams on the page: no page size, the staff-space cut alone stands.
    seen = [b_["rows"][1] - b_["rows"][0] + 1 for n_ in notes for b_ in n_.tip.get("left", []) + n_.tip.get("right", []) if b_["kind"] == "beam"]
    page.beam_thick = float(np.median(seen)) if len(seen) >= PAGE_BEAMS_MIN else None
    if page.beam_thick is not None:
        for n_ in notes:
            if any(b_["kind"] != "slab" and b_["rows"][1] - b_["rows"][0] + 1 > SLAB_BEAMS * page.beam_thick for b_ in n_.tip.get("left", []) + n_.tip.get("right", [])):
                n_.tip = read_tip(page, page.strokes[n_.stroke], n_.free, spans[n_.stroke][0], spans[n_.stroke][1], page.beam_thick)
    _beams_run_together_read_at_the_next_stem(page, notes)
    loose = [h["key"] for h in heads if not by_head.get(h["key"])]
    orphans = [s.id for s in page.strokes if not s.heads and not s.held]
    return {"notes": notes, "head": {k_: v_ for k_, v_ in by_head.items() if v_}, "loose": loose, "orphans": orphans, "boxes": boxes_on_notes(page, notes, boxes),
            "crowded": set_aside, "not_stems": dict(page.not_stems), "on_a_beam": on_a_beam, "no_head": no_head, "on_a_flag": on_a_flag, "on_a_blot": on_a_blot}


def _join_across_a_hair(page: Page, heads: Sequence[Dict[str, Any]], by_head: Dict[str, List[int]]) -> None:
    """ROUND 5 -- A STEM CUT BY A HAIR OF PAPER JUST SHORT OF ITS LAST HEAD IS STILL THAT HEAD'S STEM.

    Breitkopf shatters a stem between the heads of a chord (Brahms page 5, Violin bar 94: Bb5 over D5 and D4 -- a stub of the stem under the Bb,
    two rows of white, the staff line, then the stem): the piece the page shows ends below the head and meets none of its rows, so the top note
    of the chord had no stem and lost its place in the bar.  Read on the ink: the stem's own line -- ink on the stem's own columns -- is followed past
    the stroke's end, a hair of paper in all allowed; where it runs into the head's rows, the head is on it.

    NEVER a head some stem already holds; never across more than a hair; never at the stem's free end (its other heads must stand at THIS end and
    leave the other free); never a head on the wrong side for the stem's way (stem up: left, stem down: right); never another staff's head."""
    for h in heads:
        if by_head.get(h["key"]):
            continue
        hx0, hy0, hx1, hy1 = (float(v) for v in h["box"])
        sp = page.space_at((hx0 + hx1) / 2.0, (hy0 + hy1) / 2.0)
        hair, pad = int(round(HAIR_SP * sp)), int(round(sp))
        ids = np.unique(page.labels[max(0, int(hy0) - pad):int(hy1) + pad + 1, max(0, int(hx0 - 0.3 * sp)):int(hx1 + 0.3 * sp) + 1])
        for sid in (int(v) - 1 for v in ids if v):
            s = page.strokes[sid]
            rest = [o for o in s.heads if _iou(o["box"], h["box"]) < SAME_HEAD_IOU]
            if s.held or not rest or any(_staff_of(o["key"]) != _staff_of(h["key"]) for o in rest):
                continue
            way = _free_end(page, s, rest)
            if way == "bottom" and s.y0 > hy1:
                end, side, reach = "top", "right", s.y0 - hy1
            elif way == "top" and s.y1 < hy0:
                end, side, reach = "bottom", "left", hy0 - s.y1
            else:
                continue
            a, b = s.cols(s.y0 if end == "top" else s.y1)
            if (side == "right") != ((hx0 + hx1) / 2.0 > (a + b) / 2.0) or not (hx0 - 0.3 * sp <= (a + b) / 2.0 <= hx1 + 0.3 * sp):
                continue
            # every row between the stroke's end and the head's rows, on the stem's own columns: at most a hair of them is paper, whatever thin ink (a
            # staff line's edge) stands between -- and the head's own first rows stand on that line too
            y0, step = (s.y0, -1) if end == "top" else (s.y1, 1)
            n_rows, need = int(np.ceil(reach)), max(1, int(np.ceil(0.5 * (b - a + 1))))
            on = [bool(int(page.ink[y0 + step * i, a:b + 1].sum()) >= need) for i in range(1, n_rows + 4) if 0 <= y0 + step * i < page.ink.shape[0]]
            if n_rows > pad or len(on) < n_rows + 3 or on[:n_rows].count(False) > hair or not all(on[n_rows:]):
                continue
            up, down = hy0 - s.y0, s.y1 - hy1
            s.heads.append({"key": h["key"], "box": [hx0, hy0, hx1, hy1], "side": side, "rows": int(reach), "by": "line", "overlap_rows": 0, "inside": False,
                            "span": [int(hy0), int(hy1)], "past_up": up, "past_down": down})
            by_head.setdefault(h["key"], []).append(s.id)
            break


def _free_end(page: Page, s: Stroke, heads: Sequence[Dict[str, Any]]) -> Optional[str]:
    """The end of the stroke no head stands at, read as `assemble` reads it: "top", "bottom", "both", or None."""
    sp = page.space_at(s.xc, (s.y0 + s.y1) / 2.0)
    top = min(h["box"][1] for h in heads)
    bot = max(h["box"][3] for h in heads)
    up, down = top - s.y0 >= PAST_HEAD_SP * sp, s.y1 - bot >= PAST_HEAD_SP * sp
    return "both" if (up and down) else "top" if up else "bottom" if down else None


def _boxes_on_the_beam_at_a_stems_end(page: Page, notes: List["Note"], by_head: Dict[str, List[int]],
                                      spans: Dict[int, Tuple[float, float]]) -> Dict[str, Dict[str, Any]]:
    """ROUND 5 -- A BOX ON THE BEAM AT A STEM'S END IS THE BEAM'S INK, NOT A HEAD.

    A musician reads a note from its head along its stem to the other end, where the beam or the flag hangs: a stem has its head at one
    end and is free at the other.  A detector box drawn on the beam where it leaves a stem (Brahms page 0, bar 9 of the second system's
    upper staff, his 2.78 tile 5 / 2.206b tile 5: the printed E, F, G sixteenths, a "head" box on the two beams at the F's stem foot)
    touches the stem's ink like a head, so the stem seemed to have heads at BOTH ends and no free end: its tip was never read, the F lost
    its two beams and was dropped.  Read on the ink: the box stands at the stem's END, on the side against the way the stem's own head
    gives it (a stem down holds its heads on its right, a stem up on its left), and every row of it lies inside the bands that the NEXT
    stem's tip reads running across to THIS stem -- the beam itself.  Such a box is taken off the stem (filed in `on_a_beam`, with the beam
    rows and the stem the beam comes from; the box keeps its name, [4.2]) and the stem's free end and tip are read again.

    NEVER: a box with a row of its own outside the beam's bands (a head beside a beam stands above or below it); a box on the stem's only
    head (the stem keeps what it has); a box on the side the stem's way gives its heads (a real head at the foot of a chord); a band read
    at no other stem's tip, or one that does not reach this stem (a flag, a slur, a slash)."""
    out: Dict[str, Dict[str, Any]] = {}
    for n_ in notes:
        if n_.free is not None or len(n_.heads) < 2:
            continue
        s = page.strokes[n_.stroke]
        slack = page.line_thick
        for end in ("bottom", "top"):
            h = max(n_.heads, key=lambda h_: h_["box"][3]) if end == "bottom" else min(n_.heads, key=lambda h_: h_["box"][1])
            rest = [o for o in n_.heads if o is not h and _iou(o["box"], h["box"]) < SAME_HEAD_IOU]
            if not rest or any(o["key"] == h["key"] for o in rest):
                continue
            way = _free_end(page, s, rest)
            if way != end:
                continue                               # without this box the stem is not free at this end: the box is no stray at its tip
            proper = "right" if end == "bottom" else "left"
            if h["side"] == proper:
                continue                               # a head on the side the stem's way gives its heads: a real head
            hy0, hy1 = int(np.ceil(h["box"][1] + slack)), int(np.floor(h["box"][3] - slack))
            if hy1 < hy0:
                continue
            hx = (h["box"][0] + h["box"][2]) / 2.0
            beams, rows, at_s = set(), [], None
            for m_ in notes:
                if m_ is n_ or m_.free not in ("top", "bottom"):
                    continue
                xm = page.strokes[m_.stroke].xc
                if not (min(xm, s.xc) <= hx <= max(xm, s.xc)):
                    continue                           # the box does not stand on the run between the two stems
                bands = sorted([int(b_["rows"][0]), int(b_["rows"][1])] for b_ in m_.tip.get("left", []) + m_.tip.get("right", [])
                               if s.id in (b_.get("met") or ()) and b_.get("kind") in ("beam", "slab"))
                if not bands:
                    continue
                # the beams of one group, top of the first to the foot of the last: the paper between two beams is no wider than a beam
                grp = [list(bands[0])]
                for a_, z_ in bands[1:]:
                    if a_ - grp[-1][1] - 1 <= max(z_ - a_ + 1, grp[-1][1] - grp[-1][0] + 1):
                        grp[-1][1] = max(grp[-1][1], z_)
                    else:
                        grp.append([a_, z_])
                if at_s is None:
                    at_s = [b_ for b_ in (lambda tp: tp.get("left", []) + tp.get("right", []))(read_tip(page, s, end, min(o["box"][1] for o in rest),
                                                                                              max(o["box"][3] for o in rest)))
                            if b_.get("kind") in ("beam", "slab")]
                # A BEAM SLOPES: where this stem's own tip (read without the box) shows the same beam, its rows over the BOX'S OWN columns are the
                # line between the two readings, never the rows at the other stem alone (Brahms page 1, Flute bar 12: a box drawn over the whole
                # sloping beam between two eighths)
                mine = [b_["rows"] for b_ in at_s if m_.stroke in (b_.get("met") or ())]
                if mine and len(grp) == 1 and xm != s.xc:
                    top_s, bot_s = min(r_[0] for r_ in mine), max(r_[1] for r_ in mine)
                    at = lambda e0, e1, x_: e0 + (e1 - e0) * min(1.0, max(0.0, (x_ - xm) / (s.xc - xm)))
                    xs_ = (h["box"][0], h["box"][2])
                    grp = [[min(at(grp[0][0], top_s, x_) for x_ in xs_), max(at(grp[0][1], bot_s, x_) for x_ in xs_)]]
                if any(a_ <= hy0 and hy1 <= z_ for a_, z_ in grp):
                    beams.add(m_.stroke)
                    rows.extend(bands)
            if not beams:
                continue
            n_.heads = [o for o in n_.heads if o is not h]
            if h["key"] in by_head and s.id in by_head[h["key"]]:
                by_head[h["key"]].remove(s.id)
                if not by_head[h["key"]]:
                    del by_head[h["key"]]
            out[h["key"]] = {"why": "a_box_on_the_beam_at_the_stems_end", "stroke": s.id, "beam_from": sorted(beams), "beam_rows": rows,
                             "side": h["side"], "end": end}
            top = min(o["box"][1] for o in n_.heads)
            bot = max(o["box"][3] for o in n_.heads)
            n_.free = _free_end(page, s, n_.heads)
            foot = max(n_.heads, key=lambda o: o["box"][3]) if n_.free == "top" else min(n_.heads, key=lambda o: o["box"][1])
            n_.convention_ok = (foot["side"] == "left") if n_.free == "top" else (foot["side"] == "right") if n_.free == "bottom" else None
            n_.tip = read_tip(page, s, n_.free, top, bot) if n_.free in ("top", "bottom") else n_.tip
            spans[s.id] = (top, bot)
            break
    return out


#: a box beside another head of its stem holds a head only if it holds at least half the ink of the page's usual filled head.  Nine pages, both
#: publishers: every real head 0.6 or more; the two below, 0.22 and 0.27, are no heads -- half is the boundary a musician would name.
HALF_A_HEAD = 0.5
USUAL_HEAD_MIN = 20
#: two boxes whose middles stand closer than this are one head boxed twice or cut in slices (`head_cut_piece` owns those), not two heads
TWO_HEADS_APART_SP = 0.7


def _own_ink(page: Page, s: Stroke, box: Sequence[float], sp: float) -> float:
    """The ink inside the box off the stem's own columns and off the rows a staff or ledger line fills, in square spaces."""
    x0, y0, x1, y1 = [int(round(v)) for v in box]
    n = 0
    for y in range(max(0, y0), min(page.ink.shape[0] - 1, y1) + 1):
        if page.ink[y, max(0, int(x0 - 1.5 * sp)):int(x1 + 1.5 * sp)].mean() > 0.9:
            continue
        a, b = s.cols(min(max(y, s.y0), s.y1))
        row = page.ink[y, max(0, x0):x1 + 1].copy()
        row[max(0, int(a) - x0):max(0, int(b) - x0 + 1)] = False
        n += int(row.sum())
    return n / (sp * sp)


#: a box this tall or taller (in spaces) with no solid square of `A_SOLID_HEAD_SP` in it, off the stem, holds no filled head
#: Round 7 (`_uprights_out_of_the_middle_of_a_head`): an upright comes out of the MIDDLE of its head where the head's own ink stands on both sides of it, each side at
#: least this share of the ink's width there.  The letter of Horn 82: 0.37.  Fourteen pages: at 0.15 two real stems (Litolff pages 1 and 7) would go, at 0.25 none.
MIDDLE_SHARE_MIN = 0.25
#: ... and that width is ONE head's, in spaces: more is the next note's head or a sign standing against the stem, less is a rim or a ledger stub.
ONE_HEAD_WIDE_SP = (0.9, 1.6)
#: Round 7 (`_boxes_on_a_blot_at_a_stems_end`), in spaces: ink too wide for a stem running on this far past the stem's end is deeper than one head (one head 1.0-1.2).
DEEPER_THAN_A_HEAD_SP = 1.6
#: Round 7 (`_beams_run_together_read_at_the_next_stem`), in beams: the slab is as thick as the beams the next stem shows, their paper filled, within this.
SAME_BEAMS_WITHIN = 0.5
A_HEAD_AND_A_HALF_SP = 1.5
A_SOLID_HEAD_SP = 0.5


def _largest_solid(page: Page, s: Stroke, box: Sequence[float], sp: float) -> float:
    """The side of the largest all-ink square inside the box, off the stem's own columns, in spaces."""
    x0, y0, x1, y1 = [max(0, int(round(v))) for v in box]
    p = page.ink[y0:y1 + 1, x0:x1 + 1].copy()
    for i in range(p.shape[0]):
        a, b = s.cols(min(max(y0 + i, s.y0), s.y1))
        p[i, max(0, int(a) - x0):max(0, int(b) - x0 + 1)] = False
    best, prev = 0, [0] * (p.shape[1] + 1)
    for row in p:
        cur = [0] * (p.shape[1] + 1)
        for j, on in enumerate(row):
            if on:
                cur[j + 1] = 1 + min(prev[j], prev[j + 1], cur[j])
        best, prev = max(best, max(cur)), cur
    return best / sp


def _uprights_out_of_the_middle_of_a_head(page: Page, by_head: Dict[str, List[int]]) -> None:
    """ROUND 7 -- TWO VOICES ON ONE HEAD HAVE TWO STEMS, EACH AT ITS OWN SIDE OF THE HEAD.  AN UPRIGHT THAT COMES OUT OF THE MIDDLE OF THE HEAD IS NOT A STEM.

    Brahms page 5, Horn bar 82: the c of "cresc." is printed against the underside of the C4, so head and letter make one straight run of ink down through
    the middle of the head.  It was filed as a second stem, the C4 became two voices on one head, and the bar got an eighth and a rest too many.  Read
    on the ink: over the rows where the head's ink meets the upright, the head stands on BOTH sides of it (`MIDDLE_SHARE_MIN`), and the two sides
    together are one head wide (`ONE_HEAD_WIDE_SP`).  Asked only where another upright leaves the same head the other way, touching it at its side: that one is the stem.

    NEVER the head's only upright; never two uprights that leave the head the same way; never an upright that runs on past the head both ways (Brahms page 19, Cello
    bar 362: the stem of a chord with a sharp against the head on its other side); never where only a thin stub stands on the far side (a flag's tail, a ledger
    line: Litolff page 7, a real down stem), nor where there is more ink about it than one head is wide (Litolff page 1); never where another head of the
    upright stands on that side (a second)."""
    def sides_of(s: Stroke, h: Dict[str, Any], sp: float) -> Optional[Tuple[float, float, float]]:
        """(near side, far side, whole width) of the solid ink at the upright over the rows the head's ink meets it, medians, in spaces"""
        lim, rows = int(round(ONE_HEAD_WIDE_SP[1] * sp)), []
        for y in range(max(int(h["span"][0]), s.y0), min(int(h["span"][1]), s.y1) + 1):
            a, b = s.cols(y)
            rows.append((_reach(page.solid[y], a, -1, lim), _reach(page.solid[y], b, 1, lim), b - a + 1))
        if not rows:
            return None
        left, right, own = (float(np.median([r[i] for r in rows])) / sp for i in range(3))
        near, far = (left, right) if h["side"] == "left" else (right, left)
        return near, far, left + right + own

    for key, sids in list(by_head.items()):
        if len(sids) < 2:
            continue
        got = {}
        for sid in sids:
            s = page.strokes[sid]
            h = next(h_ for h_ in s.heads if h_["key"] == key)
            sp = page.space_at((h["box"][0] + h["box"][2]) / 2.0, (h["box"][1] + h["box"][3]) / 2.0)
            up, down = h["past_up"] >= PAST_HEAD_SP * sp, h["past_down"] >= PAST_HEAD_SP * sp
            w = sides_of(s, h, sp) if h.get("span") else None
            if up == down or w is None:
                continue                                     # past the head both ways, or no way of its own: not asked
            near, far, whole = w
            middle = ONE_HEAD_WIDE_SP[0] <= whole <= ONE_HEAD_WIDE_SP[1] and min(near, far) >= MIDDLE_SHARE_MIN * whole \
                and not any(o["side"] != h["side"] for o in s.heads)
            got[sid] = ("up" if up else "down", middle, h["by"] == "touch" and far < MIDDLE_SHARE_MIN * whole <= near)
        for sid, (way, middle, _side) in got.items():
            if not middle or not any(o_way != way and at_side for o_way, _m, at_side in got.values()):
                continue
            s = page.strokes[sid]
            s.heads = [h_ for h_ in s.heads if h_["key"] != key]
            by_head[key].remove(sid)
            was = page.not_stems.setdefault(sid, {"head": key, "why": "out_of_the_middle_of_the_head", "heads": []})
            was["heads"].append(key)


def _stops_before_the_middle(s: Stroke, end: str, mid: float) -> bool:
    """the stem's own line ends before it reaches the middle of the box at that end"""
    return s.y1 < mid if end == "bottom" else s.y0 > mid


def _boxes_on_a_blot_at_a_stems_end(page: Page, notes: List["Note"], by_head: Dict[str, List[int]], spans: Dict[int, Tuple[float, float]]) -> Dict[str, Dict[str, Any]]:
    """ROUND 7 -- A STEM COMES OUT PAST ITS LAST HEAD.  A BOX WHERE THE STEM GOES INTO A MASS OF INK DEEPER THAN A HEAD AND NEVER COMES OUT IS NOT A HEAD OF THAT STEM.

    Full-size Litolff page 0, Bassoon bar 7: one half note with a stem up and a stem down, and the down stem ends in a blot two and a half spaces
    deep.  The blot was boxed as a black head: the down stem had "heads" at both ends and no free end, the box took the first voice as a quarter beside the
    half, and the two were held for disagreeing -- the printed half note was not written.  Read on the ink: every head of the stem stands on ONE side of it, and
    that side gives its way (page fact: stem up, the head left of it; stem down, right); the box is the last at the end that way leaves free; the stem's
    line stops before the box's middle, and ink too wide for a stem runs on from there deeper than one head (`DEEPER_THAN_A_HEAD_SP`).
    CONVENTION, CONFIRMED BY SEAN 2026-12-29: a stem always sticks out past its notes at one end.  Shown Litolff's first page, Bassoons bar 7 (the down stem
    running into the lump of ink) and asked if that is always so, on single notes and chords alike: "Yes it does" (page-facts, stems; DECISIONS 2026-12-29).

    NEVER the stem's only head; never a stem with heads on both sides (a second, two stems in one line); never where the stem shows past the box, however
    little (Litolff page 8, Oboe bar 249, a real octave); never where two boxes stand in the mass (two heads a third apart are that deep)."""
    out: Dict[str, Dict[str, Any]] = {}
    for n_ in notes:
        if n_.free is not None or len(n_.heads) < 2 or len({h["side"] for h in n_.heads}) != 1:
            continue
        s = page.strokes[n_.stroke]
        end = "bottom" if n_.heads[0]["side"] == "right" else "top"
        h = max(n_.heads, key=lambda h_: h_["box"][3]) if end == "bottom" else min(n_.heads, key=lambda h_: h_["box"][1])
        same = [o for o in n_.heads if o is h or _iou(o["box"], h["box"]) >= SAME_HEAD_IOU]
        rest = [o for o in n_.heads if not any(o is x for x in same)]
        if not rest or _free_end(page, s, rest) != end:
            continue
        sp, mid = page.space_at(s.xc, (h["box"][1] + h["box"][3]) / 2.0), (h["box"][1] + h["box"][3]) / 2.0
        deep = (s.ext1 if end == "bottom" else s.ext0) / sp
        if deep < DEEPER_THAN_A_HEAD_SP or not _stops_before_the_middle(s, end, mid):
            continue
        n_.heads = rest
        s.heads = rest
        for o in same:
            by_head[o["key"]] = [x for x in by_head.get(o["key"], ()) if x != s.id]
            if not by_head[o["key"]]:
                del by_head[o["key"]]
                out[o["key"]] = {"why": "a_box_on_a_blot_at_the_stems_end", "stroke": s.id, "deep_sp": round(deep, 2), "end": end}
        top, bot = min(o["box"][1] for o in rest), max(o["box"][3] for o in rest)
        n_.free, n_.convention_ok = end, True
        n_.tip = dict(kind="cannot_tell", why="a_blot_at_the_tip")                # what hangs there is under the blot: never "bare" ([2.8])
        spans[s.id] = (top, bot)
    return out


def _beams_run_together_read_at_the_next_stem(page: Page, notes: Sequence["Note"]) -> None:
    """ROUND 7 -- A BEAM IS THE SAME BEAM AT BOTH ITS STEMS.  WHERE TWO BEAMS HAVE RUN TOGETHER INTO ONE THICK BAR AT THIS STEM AND STAND APART AT THE NEXT, THEY ARE TWO HERE TOO.

    Brahms page 5, Oboe bar 84 (three sixteenths after a dotted eighth, two beams): at the C5's stem the paper between the beams has closed on the right, so the
    tip was "a slab: cannot tell" and the note fell between an eighth and a sixteenth and was not written -- while the next stem, one note on, shows the two beams
    apart, both running to this stem.  Read on the ink: the next stem the slab reaches shows two or more beams, each running to THIS stem; from the outer edge of
    the first to the inner edge of the last they are as thick as the slab (`SAME_BEAMS_WITHIN`).  This stem's count is then the larger of its two sides
    (a level is full where a beam runs on to a stem on either side).

    NEVER from a next stem that shows a slab itself or whose own tip was not read; never one beam (a single thick bar may be two worn into one: cannot
    tell); never where the thicknesses differ (a third beam, a letter or a head in the mass); never where anything but beams hangs on this stem's other side; never
    where the slab does not start at the outer beam of that side."""
    by = {n_.stroke: n_ for n_ in notes}
    read = {}
    for n_ in notes:
        if n_.tip.get("why") != "a_slab_at_the_tip":
            continue
        levels, how, edge = {}, [], {}
        s = page.strokes[n_.stroke]
        sp = page.space_at(s.xc, s.y0 if n_.free == "top" else s.y1)
        outer = (lambda bs: min(b["rows"][0] for b in bs)) if n_.free == "top" else (lambda bs: -max(b["rows"][1] for b in bs))
        for side, back in (("left", "right"), ("right", "left")):
            bands = n_.tip.get(side) or []
            if not any(b["kind"] == "slab" for b in bands):
                if all(b["kind"] == "beam" for b in bands):
                    levels[side] = len(bands)
                    if bands:
                        edge[side] = outer(bands)
                continue
            nxt = by.get(bands[0]["met"][0]) if len(bands) == 1 and bands[0].get("met") else None
            if nxt is None or nxt.free != n_.free or nxt.tip.get("kind") != "beam":
                continue
            theirs = [b for b in nxt.tip.get(back) or [] if n_.stroke in b["met"]]
            if len(theirs) < 2 or any(b["kind"] != "beam" for b in theirs) or any(b["kind"] == "slab" for b in nxt.tip.get(back)):
                continue
            one = float(np.median([b["rows"][1] - b["rows"][0] + 1 for b in theirs]))
            whole = max(b["rows"][1] for b in theirs) - min(b["rows"][0] for b in theirs) + 1
            if abs(whole - (bands[0]["rows"][1] - bands[0]["rows"][0] + 1)) > SAME_BEAMS_WITHIN * one:
                continue
            levels[side], edge[side] = len(theirs), outer(bands)
            how.append({"side": side, "next": nxt.stroke, "beams": len(theirs), "beam_px": round(one, 1), "whole_px": int(whole)})
        if len(levels) < 2 or not how or (len(edge) == 2 and abs(edge["left"] - edge["right"]) > SAME_BEAMS_WITHIN * how[0]["beam_px"]):
            continue
        out_edge = min(edge.values()) if n_.free == "top" else -min(edge.values())
        if (out_edge - s.y0 if n_.free == "top" else s.y1 - out_edge) >= PAST_THE_BEAM_SP * sp:
            continue                                         # the stem runs on past the mass: not the beams at its end
        read[n_.stroke] = (max(levels.values()), how)
    for sid, (count, how) in read.items():                   # filed after every stem is asked: a count read here is never the witness for the next stem
        t = {k: v for k, v in by[sid].tip.items() if k != "why"}
        by[sid].tip = dict(t, kind="beam", levels=count, full=count, run_together=how)


def _boxes_on_the_flag_at_a_stems_end(page: Page, notes: List["Note"], by_head: Dict[str, List[int]], spans: Dict[int, Tuple[float, float]],
                                      heads: Sequence[Dict[str, Any]]) -> Dict[str, Dict[str, Any]]:
    """ROUND 5 -- A BOX ON THE FLAG AT A STEM'S END IS THE FLAG'S INK, NOT A HEAD: `_boxes_on_the_beam_at_a_stems_end` for a flag.  Brahms page 5,
    Viola bar 88: the staff below boxed the flag of the G-D-B chord as a black head, so the stem had heads at both ends and no free end, no
    direction, and the wedge over the B lost its owner.  Read on the ink: the box stands at the end the other heads leave free, is taller than
    a head and a half, and nothing in it off the stem is as solid as a filled head (a flag is a thin curve with paper beside it).
    NEVER the stem's only head; never a stem with a hollow head; never a box holding any solid head, however tall; never a box at another place."""
    black = {h["key"] for h in heads if "Black" in str(h.get("cls"))}
    out: Dict[str, Dict[str, Any]] = {}
    for n_ in notes:
        if n_.free is not None or len(n_.heads) < 2 or any(h["key"] not in black for h in n_.heads):
            continue
        s = page.strokes[n_.stroke]
        for end in ("bottom", "top"):
            h = max(n_.heads, key=lambda h_: h_["box"][3]) if end == "bottom" else min(n_.heads, key=lambda h_: h_["box"][1])
            same = [o for o in n_.heads if o is h or _iou(o["box"], h["box"]) >= SAME_HEAD_IOU]
            rest = [o for o in n_.heads if not any(o is x for x in same)]
            if not rest or _free_end(page, s, rest) != end:
                continue
            sp = page.space_at(s.xc, (h["box"][1] + h["box"][3]) / 2.0)
            solid = max(_largest_solid(page, s, o["box"], sp) for o in same)
            if min(o["box"][3] - o["box"][1] for o in same) < A_HEAD_AND_A_HALF_SP * sp or solid >= A_SOLID_HEAD_SP:
                continue
            n_.heads = rest
            for o in same:
                by_head[o["key"]] = [x for x in by_head.get(o["key"], ()) if x != s.id]
                if not by_head[o["key"]]:
                    del by_head[o["key"]]
                    out[o["key"]] = {"why": "a_box_on_the_flag_at_the_stems_end", "stroke": s.id, "solid_sp": round(solid, 2), "end": end}
            top, bot = min(o["box"][1] for o in rest), max(o["box"][3] for o in rest)
            n_.free = end
            foot = max(rest, key=lambda o: o["box"][3]) if end == "top" else min(rest, key=lambda o: o["box"][1])
            n_.convention_ok = (foot["side"] == "left") if end == "top" else (foot["side"] == "right")
            n_.tip = read_tip(page, s, end, top, bot)
            spans[s.id] = (top, bot)
            break
    return out


def _free_end_past_a_box_on_a_head_and_its_flag(page: Page, notes: List["Note"], spans: Dict[int, Tuple[float, float]], heads: Sequence[Dict[str, Any]]) -> None:
    """ROUND 6 -- WHERE TWO BOXES HOLD ONE HEAD AND THE TALLER RUNS ON OVER THE FLAG, THE HEAD ENDS WHERE ITS OWN INK DOES.  Brahms page 25, Bassoon
    bar 472 (G4 over G3, one stem down with a flag): a third box on the G3 was three spaces tall, over the head and its flag, so the stem had no free
    end, no direction, and the wedge over the G4 lost its owner.  Read on the ink: the taller box is a head and a half or more, holds another
    of the stem's head boxes whole, and what it holds beyond that head, off the stem, has nothing as solid as a filled head.  The box stays on the
    stem (it does hold a head; how many heads is the counter's to say); only the stem's free end is measured without it.
    NEVER where the rest of the taller box holds a solid head (a second head boxed with the first); never a box with no other box on its head
    (cannot tell where the head ends); never a stem with a hollow head."""
    black = {h["key"] for h in heads if "Black" in str(h.get("cls"))}
    for n_ in notes:
        if n_.free is not None or len(n_.heads) < 2 or any(h["key"] not in black for h in n_.heads):
            continue
        s = page.strokes[n_.stroke]
        for end in ("bottom", "top"):
            tall = []
            for h in n_.heads:
                x0, y0, x1, y1 = h["box"]
                sp = page.space_at(s.xc, (y0 + y1) / 2.0)
                if y1 - y0 < A_HEAD_AND_A_HALF_SP * sp:
                    continue
                own = [o["box"] for o in n_.heads if o is not h and o["side"] == h["side"] and o["box"][3] - o["box"][1] < A_HEAD_AND_A_HALF_SP * sp
                       and o["box"][1] >= y0 - page.line_thick and o["box"][3] <= y1 + page.line_thick]
                if not own:
                    continue
                beyond = (x0, max(o[3] for o in own) + 1, x1, y1) if end == "bottom" else (x0, y0, x1, min(o[1] for o in own) - 1)
                if beyond[3] > beyond[1] and _largest_solid(page, s, beyond, sp) < A_SOLID_HEAD_SP:
                    tall.append(h)
            rest = [o for o in n_.heads if not any(o is t for t in tall)]
            if not tall or _free_end(page, s, rest) != end:
                continue
            top, bot = min(o["box"][1] for o in rest), max(o["box"][3] for o in rest)
            foot = max(rest, key=lambda o: o["box"][3]) if end == "top" else min(rest, key=lambda o: o["box"][1])
            n_.free, n_.convention_ok = end, (foot["side"] == "left") if end == "top" else (foot["side"] == "right")
            n_.tip = read_tip(page, s, end, top, bot)
            spans[s.id] = (top, bot)
            break


def _boxes_with_less_than_half_a_head(page: Page, notes: List["Note"], by_head: Dict[str, List[int]], spans: Dict[int, Tuple[float, float]],
                                      heads: Sequence[Dict[str, Any]]) -> Dict[str, Dict[str, Any]]:
    """ROUND 5 -- A BOX BESIDE ANOTHER HEAD OF THE STEM THAT HOLDS LESS THAN HALF A HEAD OF INK HOLDS NO HEAD.  Brahms page 5, Violin bar 94: a "head"
    box at the foot of the Bb4, on the stem, a staff line and a tie's start, was written an extra G4.  The page's own filled heads, alone on their
    stems, give the usual ink.  Such a box is taken off the stem (kept with its name and its measure, [4.2]).  NEVER the stem's only head; never a
    hollow head's box, and never a box on a stem that has a hollow head (Litolff page 9, the third half note of a chord, boxed as a
    filled one, holds half a filled head's ink: a printed note); never a slice of the head beside it (their middles
    closer than two heads' can be: `head_cut_piece` owns those); never a box standing apart from every other head (a small head alone is a cue or a grace note: cannot tell); never on a
    page with too few heads to know its usual one."""
    black = {h["key"] for h in heads if "Black" in str(h.get("cls"))}
    space = lambda n_, h_: page.space_at(page.strokes[n_.stroke].xc, (h_["box"][1] + h_["box"][3]) / 2.0)
    alone = [_own_ink(page, page.strokes[n_.stroke], n_.heads[0]["box"], space(n_, n_.heads[0])) for n_ in notes
             if len(n_.heads) == 1 and n_.heads[0]["key"] in black]
    out: Dict[str, Dict[str, Any]] = {}
    if len(alone) < USUAL_HEAD_MIN:
        return out
    usual = float(np.median(alone))
    for n_ in notes:
        if any(h["key"] not in black for h in n_.heads):
            continue                    # a hollow head on the stem: its mates are hollow too, whatever the box is called, and hold less ink
        s = page.strokes[n_.stroke]
        for h in list(n_.heads):
            if h["key"] not in black:
                continue
            slack, y0, y1 = page.line_thick, h["box"][1], h["box"][3]
            by = [o for o in n_.heads if o is not h and o["side"] == h["side"] and min(y1, o["box"][3]) - max(y0, o["box"][1]) >= -slack
                  and _iou(o["box"], h["box"]) < SAME_HEAD_IOU]
            if not by or min(abs(o["box"][1] + o["box"][3] - y0 - y1) / 2.0 for o in by) < TWO_HEADS_APART_SP * space(n_, h):
                continue
            share = _own_ink(page, s, h["box"], space(n_, h)) / usual if usual else 1.0
            if share >= HALF_A_HEAD:
                continue
            n_.heads = [o for o in n_.heads if o is not h]
            by_head[h["key"]] = [x for x in by_head.get(h["key"], ()) if x != s.id]
            if not by_head[h["key"]]:
                del by_head[h["key"]]
            out[h["key"]] = {"why": "less_than_half_a_heads_ink", "stroke": s.id, "heads_ink": round(share, 2), "beside": [o["key"] for o in by]}
            top, bot = min(o["box"][1] for o in n_.heads), max(o["box"][3] for o in n_.heads)
            free = _free_end(page, s, n_.heads)
            if free != n_.free:
                foot = max(n_.heads, key=lambda o: o["box"][3]) if free == "top" else min(n_.heads, key=lambda o: o["box"][1])
                n_.free = free
                n_.convention_ok = (foot["side"] == "left") if free == "top" else (foot["side"] == "right") if free == "bottom" else None
                n_.tip = read_tip(page, s, free, top, bot) if free in ("top", "bottom") else n_.tip
            spans[s.id] = (top, bot)
    return {k_: v_ for k_, v_ in out.items() if not by_head.get(k_)}


def _ink_rows_beside(page: Page, s: Stroke, side: str, y_top: float, y_bot: float, width: float, sp: float) -> Optional[int]:
    """The rows, first to last, on which head ink stands beside the stroke on `side` between two boxes' outer edges (a quarter space
    of slack): ink that fills at least a third of a head's width next to the stem, read on the page less its thin level ink."""
    H, W = page.solid.shape
    ya, yb = max(0, int(y_top - 0.25 * sp)), min(H - 1, int(y_bot + 0.25 * sp))
    need = max(3, int(round(width / 3.0)))
    rows = []
    for y in range(ya, yb + 1):
        a, b = s.cols(y)
        x0, x1 = (max(0, int(a - width)), a) if side == "left" else (b + 1, min(W, int(b + 1 + width)))
        if int(page.solid[y, x0:x1].sum()) >= need:
            rows.append(y)
    if not rows:
        return None
    return rows[-1] - rows[0] + 1


def _iou(a: Sequence[float], b: Sequence[float]) -> float:
    ix = max(0.0, min(a[2], b[2]) - max(a[0], b[0]))
    iy = max(0.0, min(a[3], b[3]) - max(a[1], b[1]))
    u = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - ix * iy
    return (ix * iy) / u if u > 0 else 0.0


def _bridge_at_heads(page: Page, heads: Sequence[Dict[str, Any]]) -> int:
    """SHATTERED INK IS BRIDGED OVER MORE THAN A HAIR ONLY AT A HEAD (module doc; round 2 builds it).  Two uprights in one line, one above
    the other, the break between them no longer than a head is tall and lying on a head box's own rows, and INK standing on the stem's line
    inside the break (the head's own: a worn hollow head whose stem stops at it and goes on below, Litolff p3 Horn bars 102-103) are ONE
    stem.  Never across a break that is all paper; never two strokes a stem's width apart; never past the head's rows."""
    n = 0
    tol = max(2.0, page.stem_thick)
    H, W = page.ink.shape
    for h in heads:
        hx0, hy0, hx1, hy1 = (float(v) for v in h["box"])
        sp = page.space_at((hx0 + hx1) / 2.0, (hy0 + hy1) / 2.0)
        pad_y, pad_x = int(round(0.6 * sp)), int(round(0.3 * (hx1 - hx0)))
        ids = [int(v) - 1 for v in np.unique(page.labels[max(0, int(hy0) - pad_y):int(hy1) + pad_y + 1, max(0, int(hx0) - pad_x):int(hx1) + pad_x + 1]) if v]
        cand = [page.strokes[i] for i in ids if not page.strokes[i].held]
        done = False
        for A in cand:
            if done:
                break
            for B in cand:
                gap = B.y0 - A.y1 - 1
                if A is B or gap <= HAIR_SP * sp or gap > BREAK_MAX_SP * sp:
                    continue
                if A.y1 < hy0 - 0.35 * sp or B.y0 > hy1 + 0.35 * sp:
                    continue                                    # the break is not at this head
                a1, b1 = A.cols(A.y1)
                a2, b2 = B.cols(B.y0)
                if abs((a1 + b1) / 2.0 - (a2 + b2) / 2.0) > tol:
                    continue
                x0, x1 = max(0, min(a1, a2)), min(W - 1, max(b1, b2))
                inked = int(page.ink[A.y1 + 1:B.y0, x0:x1 + 1].any(axis=1).sum())
                if inked < BREAK_INK_SHARE * gap:
                    continue
                ga = np.linspace(a1, a2, gap + 2)[1:-1].round().astype(np.int32)
                gb = np.linspace(b1, b2, gap + 2)[1:-1].round().astype(np.int32)
                A.breaks = A.breaks + [(A.y1 + 1, B.y0 - 1)] + B.breaks
                A.xa, A.xb = np.concatenate([A.xa, ga, B.xa]), np.concatenate([A.xb, gb, B.xb])
                A.thick = (A.thick * A.length + B.thick * B.length) / float(A.length + B.length)
                A.y1, A.ext1, A.through = B.y1, B.ext1, A.through + B.through + ("head",)
                page.labels[page.labels == B.id + 1] = A.id + 1
                B.held = "joined_to:%d" % A.id
                n += 1
                done = True
                break
    return n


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
    thicks: List[int] = []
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
        thicks.append(b - a + 1)
        lab = page.labels[max(0, ya - 2):yb + 3, x]
        for v in np.unique(lab):
            o = int(v) - 1
            if v and o != own and o not in seen:
                seen.add(o)
                met.append((o, n))
    # ONE THICKNESS from this stem to the first stem met (or over the whole run where none is met)
    upto = met[0][1] if met else n
    th = np.asarray(thicks[:max(1, upto)], float)
    steady = True
    if th.size >= 4:
        lo, hi = np.percentile(th, 10), np.percentile(th, 90)
        steady = bool(hi - lo <= max(3.0, STEADY_SHARE * float(np.median(th))))
    return {"run_px": n, "run_sp": round(n / sp, 2), "met": met, "tapers": thin_end, "end_rows": [int(ya), int(yb)], "steady": steady,
            "thick_spread": None if th.size < 4 else [round(float(np.percentile(th, 10)), 1), round(float(np.median(th)), 1), round(float(np.percentile(th, 90)), 1), int(th.size)]}


def read_tip(page: Page, s: Stroke, free: str, heads_top: float, heads_bottom: float, beam_thick: Optional[float] = None) -> Dict[str, Any]:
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
    # BREITKOPF SHATTERS A STEM JUST UNDER ITS FLAG (round 2, Brahms p1 Flute bar 9): a hair of white cuts the stem below the flag's root,
    # so the upright the page shows stops short and the flag hangs wholly past its end.  The stem's own line is followed on past the
    # stroke's end -- ink on the stem's own columns, across at most ONE hair of paper -- and the stem is read as ending where that ink ends.
    on = _line_runs_on(page, s, free, hair, out_past)
    y0e, y1e = (s.y0 - on, s.y1) if free == "top" else (s.y0, s.y1 + on)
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
            # PAPER BETWEEN THE STEM'S END AND THE BAND IS MEASURED ON THE STEM'S OWN LINE (round 2).  A stem broken by a hair of white a
            # little short of its beam leaves a stub of its own ink between the break and the beam (Litolff p1 Violin II bars 42, 44): the
            # distance in rows is more than a hair, the PAPER is not.  And a band past the stem's end is this stem's only where the band's
            # ink STANDS ON the stem's line (a beam lies across the top of its stem); a letter beside the end does not (p1 Cello bar 19).
            ea, eb = s.cols(end)
            beyond = (rb < y0e) if free == "top" else (ra > y1e)
            if beyond:
                between = range(rb + 1, y0e) if free == "top" else range(y1e + 1, ra)
                gap = sum(1 for y in between if not page.ink[y, ea:eb + 1].any())
                if gap > hair:
                    continue
                k = max(3, t // 3)
                near = range(rb - k + 1, rb + 1) if free == "top" else range(ra, ra + k)
                if sum(1 for y in near if page.ink[y, ea:eb + 1].any()) < 0.5 * k:
                    continue
            else:
                gap = 0
            # joined to the stem by ink on the page itself along the band's own rows; a hair of paper is allowed only to a band that runs
            # on to another stem (LITOLFF SHATTERS: a beam's end may stop a hair short of its first stem, p8 Flute bar 247)
            paper = None
            for y in range(ra, rb + 1):
                e = s.cols(y)[0 if step < 0 else 1]
                lo_x, hi_x = (x, e) if step < 0 else (e, x)
                white = int((~page.ink[y, lo_x:hi_x + 1]).sum())
                if paper is None or white < paper:
                    paper = white
                    if white == 0:
                        break
            if paper is None or paper > hair:
                continue
            tr = _trace(page, s.id, x, ra, rb, step, band_min, sp)
            run_sp = tr["run_sp"] + PROBE_SP
            # BEAMED NOTES STAND AT LEAST A HEAD APART (round 2): an upright met nearer than that is an accidental's own upright, a letter, the
            # other stem of a unison -- never the next note of a beam (Brahms p4 Contrabass bar 64: a sharp's crossbar from the stem to the sharp).
            stems_met = [m for m in tr["met"] if page.strokes[m[0]].heads and (m[1] / sp + PROBE_SP) >= BEAM_NEXT_STEM_MIN_SP]
            if paper > 0 and not stems_met:
                continue
            if t > 1.25 * sp or (beam_thick is not None and t > SLAB_BEAMS * beam_thick):
                kind = "slab"                               # thicker than a beam (the PAGE'S OWN beams, where enough were read): a head, two beams with no paper between, a letter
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
            on_stem = min(rb, y1e) - max(ra, y0e) + 1
            if on_stem < 0.5 * t and not stems_met:
                continue
            band = {"rows": [int(ra), int(rb)], "thick_sp": round(t / sp, 2), "run_sp": round(run_sp, 2), "met": [m[0] for m in stems_met], "met_other": len(tr["met"]) - len(stems_met),
                    "tapers": tr["tapers"], "kind": kind, "gap_px": max(0, int(gap)), "beyond": bool(beyond), "past_the_stroke": bool((rb < s.y0) if free == "top" else (ra > s.y1)), "paper_px": int(paper), "steady": tr["steady"], "thick_spread": tr["thick_spread"]}
            if kind == "hook":
                band["hook"] = _hook(page, s, free, x, ra, rb, sp, y0e, y1e, (heads_top - 0.25 * sp) if free == "top" else (heads_bottom + 0.25 * sp))
            sides[side].append(band)
    # A BAND WHOLLY PAST THE STEM'S END counts only where nothing hangs beside the stem's own rows: with a beam of its own on its rows, a
    # band a hair past the end is the next voice's facing beam (Litolff p3 Clarinet bar 111), not a level of this one.
    # A STEM ENDS AT ITS OUTERMOST BEAM: the stem's line is not followed on through a beam of its own and a hair of paper into the next band
    # (the two voices' beams face each other a hair apart there) -- "past the end" is then past the STROKE's own end.
    own = [b_ for b_ in sides["left"] + sides["right"] if b_["kind"] == "beam"]
    if any(not b_["past_the_stroke"] for b_ in own):
        for side in ("left", "right"):
            sides[side] = [b_ for b_ in sides[side] if not b_["past_the_stroke"]]
    elif any(not b_["beyond"] for b_ in own):
        for side in ("left", "right"):
            sides[side] = [b_ for b_ in sides[side] if not b_["beyond"]]
    L, R = sides["left"], sides["right"]
    # ROUND 5: A STEM'S RAGGED END IS NOT A LINE THAT RUNS ON.  "The stem's line goes on past its end" (a ledger line, a word: the flag there is not
    # sure) is said only where that ink is longer than the page's own staff line is thick; less than that is the edge of the stem's own ink
    # (`ragged_px`).  Brahms page 5: 199 flags whose stem runs 0 or 1 pixel past its end, 22 that run 8 or more, none between, the page's line 7 --
    # and every note of the 106 at one pixel lost its plainly printed flag (Horn and Viola bar 88: flagged eighths written quarters).
    ragged = 0 < on <= page.line_thick
    out: Dict[str, Any] = {"left": L, "right": R, "zone": [int(r0), int(r1)], "band_min_px": round(band_min, 1), "line_runs_on": 0 if ragged else int(on)}
    if ragged:
        out["ragged_px"] = int(on)
    # THE BEAMS OF ONE STEM ARE COUNTED ONCE, ACROSS BOTH ITS SIDES (round 2): a band left of the stem and a band right of it on the same rows
    # are one beam passing the stem.  A level is FULL where one of its bands runs on to another stem.  A level that is only short bands is
    # a PARTIAL beam, and counts only on the HEAD side of a full beam, next to it, about as thick, and at least most of a head long: the
    # first beam is the outermost, further beams are added toward the heads.  A short band beyond the full beam (a word under it,
    # Litolff p1 Oboes bar 18), far from it down by the head (an accidental, the next head: p3 Clarinet bar 153), or a speck beside it
    # (p5 Cello bar 156) is no level.  Sizes: this stem's own beam.
    groups: List[Dict[str, Any]] = []
    for b_ in sorted((b_ for b_ in L + R if b_["kind"] in ("beam", "stub", "hook")), key=lambda b_: b_["rows"][0]):
        for g in groups:
            if min(g["rows"][1], b_["rows"][1]) - max(g["rows"][0], b_["rows"][0]) + 1 >= 0.5 * min(g["rows"][1] - g["rows"][0], b_["rows"][1] - b_["rows"][0]):
                g["bands"].append(b_)
                g["rows"] = [min(g["rows"][0], b_["rows"][0]), max(g["rows"][1], b_["rows"][1])]
                break
        else:
            groups.append({"rows": list(b_["rows"]), "bands": [b_]})
    fulls = [g for g in groups if any(b_["kind"] == "beam" for b_ in g["bands"])]
    full = len(fulls)
    counted = list(fulls)
    if fulls:
        bt = float(np.median([b_["rows"][1] - b_["rows"][0] + 1 for g in fulls for b_ in g["bands"] if b_["kind"] == "beam"]))
        for g in sorted((g for g in groups if g not in fulls), key=lambda g: g["rows"][0], reverse=(free == "bottom")):
            inner = max(c["rows"][1] for c in counted) if free == "top" else min(c["rows"][0] for c in counted)
            head_side = g["rows"][0] > inner if free == "top" else g["rows"][1] < inner
            apart = (g["rows"][0] - inner - 1) if free == "top" else (inner - g["rows"][1] - 1)
            tb = float(np.median([b_["rows"][1] - b_["rows"][0] + 1 for b_ in g["bands"]]))
            run = max(b_["run_sp"] for b_ in g["bands"])
            if head_side and -0.25 * bt <= apart <= PARTIAL_APART_BEAMS * bt and PARTIAL_THICK_LO * bt <= tb <= PARTIAL_THICK_HI * bt and run >= PARTIAL_RUN_MIN_SP:
                counted.append(g)
                for b_ in g["bands"]:
                    b_["counted"] = True
    # ROUND 5: A SECOND BEAM WHOSE INK BREAKS BEFORE THE NEXT STEM IS STILL A BEAM AT THIS STEM, OR CANNOT BE TOLD -- NEVER "ONE BEAM" ([2.8]).  A long
    # level band that reaches no stem was left out of the count (it is no beam BY ITSELF: a slur's end, a line, a word); right beside a beam of this
    # stem, about as thick, no more than a beam of paper between, it runs with that beam.  On the head side it is the next level, as a short partial
    # beam there already is; on the outer side the page cannot tell which of the two is broken and gives no count.  Never a long band alone, never
    # a thin one or one farther off.  (Brahms page 5, Clarinet bar 85: three sixteenths under two beams a hair apart, two of them counted one.)
    broken_beside = False
    if fulls:
        for b_ in sorted((b_ for b_ in L + R if b_["kind"] == "long"), key=lambda b_: b_["rows"][0], reverse=(free == "bottom")):
            ra_, rb_ = b_["rows"]
            if any(min(c["rows"][1], rb_) - max(c["rows"][0], ra_) + 1 >= 0.5 * min(c["rows"][1] - c["rows"][0], rb_ - ra_) for c in counted):
                continue                                    # the same level, on the stem's other side
            if not PARTIAL_THICK_LO * bt <= rb_ - ra_ + 1 <= PARTIAL_THICK_HI * bt:
                continue
            top_, bot_ = min(c["rows"][0] for c in counted), max(c["rows"][1] for c in counted)
            in_, out_ = ((ra_ - bot_ - 1), (top_ - rb_ - 1)) if free == "top" else ((top_ - rb_ - 1), (ra_ - bot_ - 1))
            if -0.25 * bt <= in_ <= PARTIAL_APART_BEAMS * bt:
                counted.append({"rows": [int(ra_), int(rb_)], "bands": [b_]})
                b_["counted"] = True
            elif -0.25 * bt <= out_ <= PARTIAL_APART_BEAMS * bt:
                broken_beside = True
    levels = [len(counted)]
    slab = any(b_["kind"] == "slab" for b_ in L + R)
    longs = sum(1 for b_ in L + R if b_["kind"] == "long")
    hooks = [b_ for b_ in R if b_["kind"] == "hook"]
    stubs = [b_ for b_ in L if b_["kind"] == "stub"]
    if slab:
        out.update(kind="cannot_tell", why="a_slab_at_the_tip")
    elif full and (min(c["rows"][0] for c in fulls) - s.y0 if free == "top" else s.y1 - max(c["rows"][1] for c in fulls)) >= PAST_THE_BEAM_SP * sp:
        # ROUND 5: A STEM ENDS AT ITS OUTERMOST BEAM.  A band that runs from this stem to the next but lies a full space and more short of the stem's
        # end hangs in the middle of the stem: a tie or a slur whose ink a staff line has thickened (Litolff page 14, second system, bar 7: two
        # quarters under a tie, his tile 2.317 L07 "quarter", written eighths).  No beam -- and not "bare" either: the page gives no count ([2.8]).
        out.update(kind="cannot_tell", why="the_stem_runs_on_past_the_band")
    elif full and broken_beside:
        out.update(kind="cannot_tell", why="a_broken_band_beside_the_beam")
    elif full:
        out.update(kind="beam", levels=max(levels), full=full)
    elif longs:
        out.update(kind="cannot_tell", why="a_long_band_reaches_no_stem")
    elif hooks and L:
        out.update(kind="cannot_tell", why="ink_on_both_sides_reaches_no_stem")
    elif hooks:
        # A FLAG IS ROOTED AT ITS STEM'S END AND FALLS BACK TOWARD THE HEAD (round 2).  Ink that touches the stem lower down (a slur's
        # end, a tie, the next head), that goes on past the stem's end (a word under a down-stem: sf, p, arco), or that crosses to the
        # stem's left, is not a flag -- and is never "bare" either: the tip cannot be told ([2.8]).
        bad = [h_["hook"]["why"] for h_ in hooks if not h_["hook"]["ok"]]
        if bad:
            out.update(kind="cannot_tell", why="ink_on_the_right_is_no_flag:" + bad[0])
        elif len(hooks) > 1 and len({tuple(h_["hook"]["rows"]) for h_ in hooks}) < len(hooks):
            # two thick stretches of ONE piece of ink: one flag met twice (a slur's end run into it, Brahms p4 Contrabass bar 78) or two
            # flags grown together -- both fit
            out.update(kind="cannot_tell", why="two_bands_of_one_piece_of_ink_on_the_right")
        else:
            out.update(kind="flag", hooks=len(hooks))
    elif stubs:
        out.update(kind="cannot_tell", why="a_short_band_on_the_left_alone")
    else:
        out.update(kind="bare")
    return out


def _line_runs_on(page: Page, s: Stroke, free: str, hair: int, cap: int) -> int:
    """How many rows the stem's own line runs on past the stroke's free end: ink on the stroke's own end columns (most of their width),
    across at most one hair of paper.  0 where the first ink lies further off than a hair, or none."""
    H = page.ink.shape[0]
    end = s.y0 if free == "top" else s.y1
    step = -1 if free == "top" else 1
    a, b = s.cols(end)
    need = max(1, int(np.ceil(0.5 * (b - a + 1))))
    white = last = 0
    for i in range(1, cap + 1):
        y = end + step * i
        if not (0 <= y < H):
            break
        if int(page.ink[y, a:b + 1].sum()) >= need:
            last = i
        elif last:
            break                   # paper AFTER the line's ink: the line has ended (what lies past it is the next voice's, Litolff p3 Clarinet bar 111)
        else:
            white += 1              # the break that ended the stroke: one hair of paper, directly at its end
            if white > hair:
                break
    return last


def _hook(page: Page, s: Stroke, free: str, x: int, ra: int, rb: int, sp: float, y0e: Optional[int] = None, y1e: Optional[int] = None,
          head_edge: Optional[float] = None) -> Dict[str, Any]:
    """The ink a hook belongs to, right of the stem: where it is rooted on the stem, how far it goes past the stem's end, how wide and
    tall it is, and whether ink crosses to the stem's left at its root.  Read on the page less its thin level ink."""
    H, W = page.solid.shape
    sy0 = s.y0 if y0e is None else int(y0e)             # the stem's ends, its own line followed past a hair of paper (`_line_runs_on`)
    sy1 = s.y1 if y1e is None else int(y1e)
    end = sy0 if free == "top" else sy1
    ea, eb = s.cols(end)
    past = int(round(HOOK_WINDOW_PAST_SP * sp))
    back = int(round(HOOK_WINDOW_BACK_SP * sp))
    wide = int(round(HOOK_WINDOW_WIDE_SP * sp))
    y0, y1 = (end - past, end + back) if free == "top" else (end - back, end + past)
    # the window stops a quarter space short of the stem's own heads: on a short stem the flag's tail comes back to the head (Brahms), and
    # where the window is cut by the head the hook's far end cannot be asked whether it is open
    cut_by_head = False
    if head_edge is not None:
        if free == "top" and head_edge < y1:
            y1, cut_by_head = int(head_edge), True
        elif free == "bottom" and head_edge > y0:
            y0, cut_by_head = int(head_edge), True
    y0, y1 = max(0, y0), min(H - 1, y1)
    if y1 - y0 < 3:
        return {"ok": False, "why": "no_room_at_the_tip"}
    x0 = max(0, min(ea, eb) - 1)
    x1 = min(W - 1, eb + wide)
    win = page.solid[y0:y1 + 1, x0:x1 + 1].astype(np.uint8).copy()
    # the stem's own column, and everything left of it, is cut out: the hook's ink is what hangs right of the stem
    edge = np.zeros(y1 - y0 + 1, np.int32)
    for y in range(y0, y1 + 1):
        e = s.cols(y)[1] if sy0 <= y <= sy1 else eb
        edge[y - y0] = e - x0
        win[y - y0, :max(0, e - x0 + 1)] = 0
    n, lab = cv2.connectedComponents(win, connectivity=8)
    px = min(max(x - x0, 0), win.shape[1] - 1)
    ids = [int(v) for v in np.unique(lab[max(0, ra - y0):rb - y0 + 1, px]) if v]
    if not ids:
        return {"ok": False, "why": "no_ink_found"}
    cid = max(ids, key=lambda i: int((lab[max(0, ra - y0):rb - y0 + 1, px] == i).sum()))
    comp = lab == cid
    ys, xs = np.nonzero(comp)
    top, bot, right = int(ys.min()) + y0, int(ys.max()) + y0, int(xs.max()) + x0
    # the rows where it touches the stem's right edge (only along the stem's own rows)
    root = [y for y in range(max(y0, sy0), min(y1, sy1) + 1) if edge[y - y0] + 1 < win.shape[1] and comp[y - y0, edge[y - y0] + 1]]
    if free == "top":
        beyond = max(0, sy0 - top)
        root_from_end = (min(root) - sy0) if root else None
        runs_back = bot - sy0
        open_end = cut_by_head or bot < y1 - 1
    else:
        beyond = max(0, bot - sy1)
        root_from_end = (sy1 - max(root)) if root else None
        runs_back = sy1 - top
        open_end = cut_by_head or top > y0 + 1
    # ink crossing to the stem's LEFT beside the root rows (whole ink, off the staff lines' own rows)
    st = page.staff_at(s.xc, end)
    half = page.line_thick / 2.0 + 1.5
    need = max(4, int(round(TOUCH_REACH_LINES * page.line_thick)))
    left = 0
    for y in (root[:int(round(0.6 * sp))] if free == "top" else root[-int(round(0.6 * sp)):]):
        if st is not None and st.space > 0:
            k = round((y - st.lines[0]) / st.space)
            if abs(y - (st.lines[0] + k * st.space)) <= half:
                continue
        if _reach(page.ink[y], s.cols(y)[0], -1, need) >= need:
            left += 1
    others = sorted(int(v) - 1 for v in np.unique(page.labels[y0:y1 + 1, x0:x1 + 1][comp]) if v and int(v) - 1 != s.id)
    rec = {"rows": [top, bot], "others": others, "right_px": right - eb, "beyond_sp": round(beyond / sp, 2), "root_from_end_sp": None if root_from_end is None else round(root_from_end / sp, 2),
           "runs_back_sp": round(runs_back / sp, 2), "wide_sp": round((right - eb) / sp, 2), "open_end": bool(open_end), "left_rows": left}
    if root_from_end is None:
        why = "not_joined_to_the_stem"
    elif root_from_end > HOOK_ROOT_SP * sp:
        why = "rooted_below_the_stems_end"
    elif beyond > HOOK_BEYOND_SP * sp:
        why = "goes_on_past_the_stems_end"
    elif right >= x1 - 1:
        why = "runs_on_to_the_right"
    elif not open_end:
        why = "runs_on_along_the_stem"
    elif left >= HOOK_LEFT_SP * sp:
        why = "ink_crosses_to_the_left"
    elif runs_back < HOOK_BACK_MIN_SP * sp and not (cut_by_head and ((bot >= y1 - 1) if free == "top" else (top <= y0 + 1))):
        why = "too_short_to_be_a_flag"
    else:
        why = None
    return dict(rec, ok=why is None, why=why)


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
