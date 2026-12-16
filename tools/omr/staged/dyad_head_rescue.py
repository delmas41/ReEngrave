"""ROADMAP 2.268 (flag `OMR_DYAD_HEAD_RESCUE`, default ON, deny-list; Sean 12/12 tiles, landed 2026-11-04) -- the other head of a chord, from the detector's OWN sub-cut candidate.
STAGED GATHER; decides nothing.

CAUSE (2.267, `benchmarks/detector-unboxed-heads-2026-11/FINDINGS.md`): a dyad's other head was never boxed because the detector scores it
BELOW the 0.25 cut (14 of 14 cached cases had a candidate; none was "unseen", none was removed by NMS), and no rescue witness exists for a
head that is not at a stem's end (the stem-end rescue looks only at orphan stems; the boxed partner already makes the stem a non-orphan).

THE RULE (a convention, not a cut-off): a chord's heads share ONE stem, so a head-class candidate the detector drew below the cut that
(1) sits on a CV stem a BOXED head (any reader) also touches, a step or more along it from that head, (2) stands on ink that is ONE head
(the stem-end reader's own `head_ink.read_head_ink` tests: head-sized, oval, fill read) with the stem at its edge, and (3) is covered
neither by a head box (>= 0.5 of the ink) nor by another mark's confident box, is a note we did not see. Written GUESSED (blue) -- it can
never be READ. Nothing here moves another head: the box is APPENDED to the cell's detections (every glyph index unchanged).

A merged TALL candidate (2.267 cause 2t) is used only through 2.252's own split (`box_kind.split_tall_heads`, by holes): a head the
holes give where no one-head box stands; otherwise it is skipped.

The step: dy >= `ALONG_SPACES` (a third or wider: a third is a full space), or dy >= `STEP_SPACES` with dx >= `ACROSS_SPACES` (a second:
one step along, the head displaced to the other side of the stem, about a head's width). A head's width is the convention (1.3 sp,
`stem_end_heads.HEAD_WIDTH_SPACES`); a step is half a space by definition. No tuned cut.

CONVENTION ASSUMED: notes of one chord share one stem, one head per step, a second displaced across the stem (page-facts "Stems"). WHAT
WOULD FALSIFY IT: Sean's blind tiles on the rescued boxes showing a letter, a flag, a slur end or a beam piece read as a head. NOT
CONFIRMED beyond Litolff and Brahms; the 0.05 floor is the stem-end rescue's own.
"""
from __future__ import annotations

import os
from typing import Any, Dict, List, Optional, Sequence, Tuple

ENV = "OMR_DYAD_HEAD_RESCUE"
#: the detector is read at the stem-end rescue's own floor (one shared run, `_rescue_detect`'s floor_memo)
FLOOR = 0.05
#: the production cut: a candidate at or above it is a production box, not this rescue's
CUT = 0.25
#: a step along the stem is half a space; a third is a full space (see the module docstring)
STEP_SPACES = 0.4
ALONG_SPACES = 0.9
#: a displaced second stands about a head's width (1.3 sp) across; 0.9 leaves room for the box's own error
ACROSS_SPACES = 0.9
#: a boxed head touches a stem when its centre is within this of the stem's x (the stem-end rescue's own window)
TOUCH_ACROSS_SPACES = 0.9
#: ... and its centre is within the stem's span, this far past either end (the stem-end rescue's own window)
TOUCH_ALONG_SPACES = 1.0
#: the candidate's box covers the stem's x to within this (a stem drawn through a head's edge)
STEM_AT_EDGE_SPACES = 0.25
#: the candidate's ink is covered by a head box when this share of it lies inside the box
COVERED_SHARE = 0.5


def enabled() -> bool:
    """`OMR_DYAD_HEAD_RESCUE` (ROADMAP 2.268), default ON (deny-list): "0"/"false"/"no"/"off" turns it off."""
    return os.environ.get(ENV, "").strip().lower() not in ("0", "false", "no", "off")


def _share_inside(box: Sequence[float], other: Sequence[float]) -> float:
    w, h = float(box[2]) - float(box[0]), float(box[3]) - float(box[1])
    if w <= 0 or h <= 0:
        return 0.0
    iw = min(float(box[2]), float(other[2])) - max(float(box[0]), float(other[0]))
    ih = min(float(box[3]), float(other[3])) - max(float(box[1]), float(other[1]))
    return max(0.0, iw) * max(0.0, ih) / (w * h)


def stem_touches_head(stem: Any, head_box: Sequence[float], space: float) -> bool:
    """A boxed head's centre is beside the stem and within its span (a stem is drawn past its head's centre)."""
    from . import stem_end_heads as SEH
    x, yt, yb = SEH.stem_ends(stem)
    cx, cy = SEH._centre(head_box)
    return abs(cx - x) <= TOUCH_ACROSS_SPACES * space and yt - TOUCH_ALONG_SPACES * space <= cy <= yb + TOUCH_ALONG_SPACES * space


def box_on_stem(stem: Any, box: Sequence[float], space: float) -> bool:
    """The candidate box takes the stem at an edge or inside, and its centre stands along the stem's span."""
    from . import stem_end_heads as SEH
    x, yt, yb = SEH.stem_ends(stem)
    cy = SEH._centre(box)[1]
    pad = STEM_AT_EDGE_SPACES * space
    return box[0] - pad <= x <= box[2] + pad and yt - 0.5 * space <= cy <= yb + 0.5 * space


def a_step_from(box: Sequence[float], head_box: Sequence[float], space: float) -> bool:
    """The candidate is a step or more along the stem from the boxed head (a third+ straight along; a second displaced across)."""
    from . import stem_end_heads as SEH
    cx, cy = SEH._centre(box)
    hx, hy = SEH._centre(head_box)
    dx, dy = abs(cx - hx) / space, abs(cy - hy) / space
    return dy >= ALONG_SPACES or (dy >= STEP_SPACES and dx >= ACROSS_SPACES)


def candidates_for_cell(stems: Sequence[Any], existing: Sequence[Any], pool: Sequence[Any], grid: Tuple[float, float]
                        ) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    """Pure: `(kept, refused)`. `existing` = the cell's detections so far (any reader), `pool` = head-class detections below the cut
    (head-sized; a tall one already split by holes into head-sized ones). Each kept dict: `det`, `stem_index`, `partner` (index in
    `existing`), `score`. One candidate per ink (highest score)."""
    from . import stem_end_heads as SEH
    _top, half = grid
    space = 2.0 * half
    heads = [(i, SEH._box(d)) for i, d in enumerate(existing) if SEH.is_head(d.smufl_name)]
    if not heads or not stems:
        return [], []
    others = [(SEH._box(d), float(d.confidence)) for d in existing
              if str(d.smufl_name).startswith(SEH._OTHER_FAMILY_PREFIXES) and not str(d.smufl_name).startswith(SEH.BLOCK_RESTS)
              and float(d.confidence) >= SEH.CLAIM_FLOOR]
    kept: List[Dict[str, Any]] = []
    refused: List[Dict[str, Any]] = []
    for d in sorted(pool, key=lambda x: -float(x.confidence)):
        b = SEH._box(d)
        conf = float(d.confidence)
        why = None
        if any(SEH.same_ink(b, hb) or _share_inside(b, hb) >= COVERED_SHARE for _i, hb in heads):
            why = "a_head_covers_it"
        elif any(SEH.same_ink(b, ob) for ob, _c in others):
            why = "another_mark_holds_it"
        elif any(SEH.same_ink(b, SEH._box(k["det"])) for k in kept):
            why = "same_ink_as_a_kept_candidate"
        if why is not None:
            if why != "a_head_covers_it":
                refused.append({"det": d, "why": why, "score": conf})
            continue
        found = None
        near_miss = "no_stem_through_a_boxed_head"
        for si, s in enumerate(stems):
            if not box_on_stem(s, b, space):
                continue
            partner = next((i for i, hb in heads if stem_touches_head(s, hb, space)), None)
            if partner is None:
                continue
            near_miss = "not_a_step_from_the_boxed_head"
            hb_all = [hb for _i, hb in heads if stem_touches_head(s, hb, space)]
            # a step from EVERY boxed head the stem touches: nearer than a step to any of them is that head's own ink, boxed again
            if all(a_step_from(b, hb, space) for hb in hb_all):
                found = (si, partner)
                break
        if found is None:
            refused.append({"det": d, "why": near_miss, "score": conf})
            continue
        kept.append({"det": d, "stem_index": found[0], "partner": found[1], "score": conf})
    return kept, refused


def is_dyad(detail: Optional[Dict[str, Any]]) -> bool:
    """A `Q.GLYPH_BOX` detail of a head this rescue filed."""
    return bool(detail) and detail.get("source") == "dyad_head_rescue"


# ---------------------------------------------------------------------------------------------------------------------------------------
# ROADMAP 2.461 (flag `OMR_CHORD_HEAD_AT_ITS_STEP`, default ON, deny-list) -- A CHORD'S HALF-SEEN SECOND NOTE IS READ AT ITS STEP, ON THE
# STEM OF A NOTE ALREADY READ. STAGED GATHER; decides nothing.
#
# CAUSE (Sean 2026-12-12 on the 2.454 never-boxed sheets: "I don't see any reason why the reader would see other notes that are harder to
# read ... and then randomly misses some"): of 19 Litolff p2/p3 chord notes the detector never boxed, 17 ARE scored as heads (0.08-0.24,
# under the 0.25 cut), and this module's rescue above reaches the right ones and then measures each head's ink INSIDE THE DETECTOR'S OWN
# BOX -- a box that, for a half-seen chord member, is drawn over the head AND its touching mate (a third), across two stems (an octave of
# beamed eighths), or half a space off. Its ink test then reads the mate too (`too_tall` / `too_wide` / `a_seen_head`), a sliver of the
# head (`too_small`), the stem through the merged ink (`stem_not_at_the_ink_edge`), or the tall box is dropped before any test (no hole
# split for a black head; a stem the cell's stem finder missed). The 2.55 low-confidence rescue (0.10) never looks: it runs only in a bar
# with no head box at all, and a chord member's mate is boxed.
#
# THE RULE: a chord's other head stands at a staff step on its mate's stem, beside that stem. So the head is looked for WHERE IT MUST BE --
# at each staff step the candidate's box covers, a step or more from the read head, beside the stem the two share BY INK (one vertical
# stroke through the read head's row and the step's row, `stem_end_heads.stem_through`), on the candidate's side of it -- and its ink is
# measured there (`head_ink.read_head_ink` on that head-sized place, the stem's far side set aside), never in the detector's box. It is
# a head where that ink is ONE head about a head wide, filled or hollow by its own slit, and centred on that step. The detector's
# candidate is the second witness: nothing is read where the detector scored no head (CLAUDE s7), and the cut is never lowered page-wide.
# Written GUESSED (blue): its score is below the cut.
# NEVER: over a read head's ink (a head already boxed at that step), over another mark's confident box (accidental, flag, clef, rest
# other than a block rest, dynamic ...), over blank paper (a filled read whose middle holds no ink), a narrow stroke (a clef's bar, a
# flat's bowl, a slash: narrower than a head), or a far head without its ledger lines (page-facts: the ledger lines name a far head).
# Never where a thin upright runs through the place from above to below it (an accidental's other stroke; a head has one stem).
# Never a hollow read whose white is the read head's own (one half note's hole running from its box into the step).
# A hollow read's enclosed white leans as a half note's does (2.444's test): never a sharp's, natural's or clef's upright white.
# Never nearer its mate than a third on the mate's side (the mate's own ink, boxed by half). Never on a barline taken for a stem, across the stem from its mate (a second there stands exactly where an accidental's upright does:
# this rule reads same-side chord notes only), or before the clef/key/meter in a system's first bar.
# Every later claim (arcs, words, clef/key, barlines) still refuses it at ADJUDICATE, as for this module's own rescue (`is_dyad`).
#
# CONVENTION ASSUMED: notes of one chord share one stem and stand at staff steps beside it (page-facts "Stems"); a head is about a space
# and a third wide (`stem_end_heads.HEAD_WIDTH_SPACES`). WHAT WOULD FALSIFY IT: a read here that the print shows is a slash, a beam, an
# accidental's box or a head written a step off. NOT CONFIRMED beyond Litolff and Brahms; the width and fill numbers below are ours,
# measured on the 2.461 census (the print, our look; Sean's 2.454 sheets for the 19 never-boxed notes).

STEP_ENV = "OMR_CHORD_HEAD_AT_ITS_STEP"
STEP_SOURCE_READ = "chord_head_at_its_step"
#: a read head shares the candidate's stem within this many spaces across (its centre to the candidate's) and along
STEP_COLUMN_SPACES = 1.6
STEP_REACH_SPACES = 4.5
#: a step closer than this to the read head's centre is the read head's own ink
STEP_NEAR_SPACES = 0.4
#: the head's place is mostly inside the detector's candidate (the candidate says where to look; it may cover two places)
STEP_IN_CANDIDATE_SHARE = 0.5
#: the place is a read head's when this share of it lies inside one (2.444's `CHORD_SEEN_SHARE`)
STEP_READ_HEAD_SHARE = 0.35
#: the head's own ink, the stem's far side set aside: at least this wide (the narrowest head read 0.99 sp; a clef's bar or a flat's
#: bowl 0.76-0.83 sp: ours, 2.461 census) and no wider than `head_ink.MAX_WIDTH_SPACES`
STEP_MIN_WIDTH_SPACES = 0.95
#: a FILLED read: its middle (a quarter space each way of the step, the inner 60% across) holds ink at this share at least -- never blank
#: paper (heads 0.78-1.0, a place beside a beam or between heads 0.0-0.22: ours) -- and it is at least a space wide (a tremolo slash 0.97)
STEP_FILLED_CORE_MIN = 0.5
STEP_FILLED_MIN_WIDTH_SPACES = 1.0
#: ROADMAP 2.469 -- the head's step from ITS OWN ink (round 1 took an ink-weighted mean with the mate's BOX rows cut out: for touching
#: heads that box holds half the new head, so the mean slid a step away from the mate -- Litolff p2 Cl 47, p3 Va 49 -- or, under a
#: mate boxed a step off, toward it -- p3 Cl 50). A head's free edge is a row of ink across this share of its columns ...
STEP_EDGE_INK_SHARE = 0.2
#: ... looked for no further than this from the step (ink running on is another head or mark touching it: unseen)
STEP_EDGE_REACH_SPACES = 1.6
#: half a head, edge to middle (ours: Litolff p2/p3 chord members Sean's bar truth places, free edge to their step 0.51-0.87 sp; 0.62
#: puts all 16 within a quarter space of their step)
STEP_HALF_HEAD_SPACES = 0.62
#: a hollow head's white: at least this area (square spaces), its middle within this of the free-edge middle (never the mate's white)
STEP_WHITE_MIN_AREA_SP2 = 0.08
STEP_WHITE_NEAR_SPACES = 0.45
#: a head's whole white is at least this area (square spaces); smaller is half of one a line cuts (ours, Litolff p2/p3: whole whites
#: 0.32-0.42, halves 0.08-0.14)
STEP_WHOLE_WHITE_MIN_AREA_SP2 = 0.22
#: ... and a half white's middle lies nearer its line than this (spaces; a space's middle is half a space from either line. Ours:
#: halves 0.25-0.31, a black eighth's slit in its space 0.44)
STEP_HALF_WHITE_FROM_LINE_SPACES = 0.35
#: the middle must lie this much nearer its step than the half-way to the next (spaces): closer to half-way, the ink does not decide
#: the step and the head is refused, never guessed (ours: Litolff p2 Cl 47 by its edge alone 0.02 sp from half-way)
STEP_MARGIN_SPACES = 0.07
#: ROADMAP 2.469: a thin upright from just inside the head's free edge, through it and its mate, out past the mate's own free edge is
#: an accidental's stroke and its "mate" the accidental's other half (Brahms p6: a sharp's left upright, its lower half boxed as a
#: head); a head's rim never runs through its mate and out beyond it
STEP_UPRIGHT_INSIDE_EDGE_SPACES = 0.25
#: the shared stem reaches this far into the head from its middle, on its mate's side (a quarter of the head's height and more)
STEP_STEM_REACH_SPACES = 0.35
#: a stroke this close (spaces) to the bar's own barline is the barline itself, never a stem (ours: a Litolff bar's first stem stands
#: 0.6 sp or more from its barline)
STEP_BARLINE_SPACES = 0.35
#: on the mate's side of the stem the other head stands a third (a space) or more from the mate's centre (ours: real thirds 0.94-1.52 sp
#: on Litolff p2/p3; one head boxed half and read again below its box 0.75 sp)
STEP_SAME_SIDE_MIN_SPACES = 0.85
#: the half of a read head away from its mate is ink (mean over its rows): under this it is paper
STEP_FAR_HALF_MIN = 0.3
# ROADMAP 2.469 r3: ink counts as a HEAD's only in a run across the row as wide as half a head (a stem, a slur's end or a line is thinner)
STEP_THIN_STROKE_SPACES = 0.45
#: an accidental's upright through a place: no wider than this (spaces), reaching this far (spaces) past the head's height each way
#: (ours: Brahms p6/p11 sharps; a stack of chord heads is a head wide)
STEP_UPRIGHT_MAX_SPACES = 0.35
STEP_UPRIGHT_BEYOND_SPACES = 0.4
#: the classes of a system's opening header: no note stands left of them in the first bar ("only a clef stands before the key")
HEADER_PREFIXES = ("clef", "keyflat", "keysharp", "keynatural", "timesig")


def step_enabled() -> bool:
    """`OMR_CHORD_HEAD_AT_ITS_STEP` (ROADMAP 2.461, 2.469), default ON (deny-list): only "0"/"false"/"no"/"off"/empty turns it off."""
    return os.environ.get(STEP_ENV, "1").strip().lower() not in ("0", "false", "no", "off", "")


def is_step_read(detail: Optional[Dict[str, Any]]) -> bool:
    """A `Q.GLYPH_BOX` detail of a head 2.461 read at its step."""
    return is_dyad(detail) and (detail or {}).get("read_as") == STEP_SOURCE_READ


def _ledger_run_sp(b: Any, y: float, x0: float, x1: float, sp: float, half_width: float = 0.25) -> float:
    """The longest row of ink (staff spaces) within `half_width` spaces of `y` that runs through the head's columns `x0..x1`."""
    import numpy as np
    H, W = b.shape[:2]
    best = 0.0
    lo, hi = max(0, int(x0 - 1.0 * sp)), min(W, int(x1 + 1.0 * sp))
    for yy in range(int(round(y - half_width * sp)), int(round(y + half_width * sp)) + 1):
        if not (0 <= yy < H):
            continue
        row = np.asarray(b[yy, lo:hi]) == 0
        i, n = 0, len(row)
        while i < n:
            if not row[i]:
                i += 1
                continue
            j = i
            while j < n and row[j]:
                j += 1
            if lo + i <= x0 + 0.3 * sp and lo + j >= x1 - 0.3 * sp:
                best = max(best, (j - i) / sp)
            i = j
    return best


def _wide_share(row: Any, sp: float) -> float:
    """ROADMAP 2.469 r3: the share of a row of ink (`row` True where black) that lies in runs at least `STEP_THIN_STROKE_SPACES` wide: a head's
    rim or body is that wide across a row; a stem beside it, a slur's end touching it or a staff line is a thin stroke and never the head's
    (Litolff p2 Hn 24: a slur's end and the unison pair's up stem were read as a half note's upper edge, a head a third above it)."""
    import numpy as np
    r = np.asarray(row).astype(bool)
    n = len(r)
    if n == 0:
        return 0.0
    need = max(2, int(round(STEP_THIN_STROKE_SPACES * sp)))
    tot, i = 0, 0
    while i < n:
        if not r[i]:
            i += 1
            continue
        j = i
        while j < n and r[j]:
            j += 1
        if j - i >= need:
            tot += j - i
        i = j
    return tot / float(n)


def _own_far_edge(b: Any, x0: int, x1: int, ys: float, d: int, sp: float, rungs: Sequence[float]) -> Optional[float]:
    """ROADMAP 2.469: the head's FREE edge -- the edge AWAY from its mate (`d` = +1 the head stands below its mate, -1 above), the
    one edge of a touching chord member no other head shares. Rows are walked from the step `ys` outward across the head's columns
    `x0..x1` (the stem out); a row with ink across `STEP_EDGE_INK_SHARE` of them is the head's, a staff or ledger line row (a sixth
    of a space each side of a rung) is neither; the first paper row ends the head: the edge is the last ink row, or the line the
    head ran into (a head in a space touches its line). None where ink runs on past `STEP_EDGE_REACH_SPACES` (another head or mark
    touches it: the head's own edge cannot be seen)."""
    import numpy as np
    H = b.shape[0]
    x0, x1 = max(0, int(x0)), max(0, int(x1))
    if x1 - x0 < 2:
        return None
    last_ink: Optional[float] = None
    on_line: Optional[float] = None
    y = float(ys)
    end = float(ys) + d * STEP_EDGE_REACH_SPACES * sp
    while (y - end) * d <= 0:
        yy = int(round(y))
        if not (0 <= yy < H):
            return None
        near = [r for r in rungs if abs(yy - r) <= sp / 6.0]
        row_ink = np.asarray(b[yy, x0:x1]) == 0
        # the head BEGINS in a row of ink as wide as half a head; once begun its narrowing rim (the apex) still counts
        share = float(row_ink.mean()) if last_ink is not None else _wide_share(row_ink, sp)
        if near:
            if last_ink is not None and on_line is None:
                on_line = float(near[0])
        elif share >= STEP_EDGE_INK_SHARE:
            last_ink, on_line = float(yy), None
        elif last_ink is not None or (y - ys) * d > 0.3 * sp:
            if on_line is not None:
                return on_line
            return last_ink if last_ink is not None else None
        y += d
    return None


def _own_whites(b: Any, x0: float, x1: float, ya: float, yb: float, sp: float) -> List[Tuple[float, float, float]]:
    """`(middle y, area in square spaces, height px)` of each white the ink ENCLOSES in columns `x0..x1`, rows `ya..yb`: a hollow head's inside
    (a line through the head splits it in two small ones, one each side of the line). A white touching the window's edge is open
    paper."""
    import numpy as np
    from scipy import ndimage
    x0, x1, ya, yb = max(0, int(x0)), int(x1), max(0, int(ya)), int(yb)
    sub = np.asarray(b)[ya:yb, x0:x1] != 0
    if sub.size == 0:
        return []
    lab, _n = ndimage.label(sub)
    out: List[float] = []
    for i, sl in enumerate(ndimage.find_objects(lab), start=1):
        if sl is None or sl[0].start == 0 or sl[1].start == 0 or sl[0].stop >= sub.shape[0] or sl[1].stop >= sub.shape[1]:
            continue
        ys_, _xs = np.nonzero(lab[sl] == i)
        if len(ys_) < STEP_WHITE_MIN_AREA_SP2 * sp * sp:
            continue
        out.append((float(ya + sl[0].start + ys_.mean()), float(len(ys_)) / (sp * sp), float(sl[0].stop - sl[0].start)))
    return out


def own_centre(b: Any, x0: int, x1: int, ys: float, d: int, sp: float, rungs: Sequence[float]) -> Tuple[Optional[float], str]:
    """ROADMAP 2.469: the middle of a chord member's OWN ink, never off its mate's box: from its free edge (`_own_far_edge`) half a
    head in (`STEP_HALF_HEAD_SPACES`); where the head encloses white (a hollow head) near there, the white's middle, or the line
    between two whites a line splits. `(y, how)`, `(None, why)` where the free edge cannot be seen."""
    e = _own_far_edge(b, x0, x1, ys, d, sp, rungs)
    if e is None:
        return None, "its_free_edge_unseen"
    c_edge = e - d * STEP_HALF_HEAD_SPACES * sp
    whites = _own_whites(b, x0 - 0.2 * sp, x1 + 0.2 * sp, c_edge - sp, c_edge + sp, sp)
    for wy, area, wh in sorted((w for w in whites if abs(w[0] - c_edge) <= STEP_WHITE_NEAR_SPACES * sp),
                               key=lambda w: abs(w[0] - c_edge)):
        if area >= STEP_WHOLE_WHITE_MIN_AREA_SP2:
            return wy, "its_white"
        # a HALF white against a staff or ledger line: the line cuts the head's inside in two and the head stands ON it (Litolff p2
        # Hn 23/24: one half note on a line, its upper half read as a second head a step above in round 2's first read). A small
        # white in the middle of a space is a small head's own (a black head's slit): read by its free edge
        r = min(rungs, key=lambda r: abs(r - wy)) if rungs else None
        if r is not None and abs(r - wy) <= STEP_HALF_WHITE_FROM_LINE_SPACES * sp:
            return r, "its_white_split_by_a_line"
    return c_edge, "its_free_edge"


def step_ladder(b: Any, line_ys: Sequence[float], x0: float, x1: float, sp: float) -> Dict[int, float]:
    """The staff's steps at the columns `x0..x1` (page px): `{step: y}`, step 0 = the top line, one per half space. Inside the staff
    the five lines measured at this bar; OUTSIDE it only the ledger lines printed there (page-facts: the ledger lines name a far head):
    each ledger the next row of ink longer than any head (`head_ink.LEDGER_MIN_SPACES`) crossing these columns, three quarters of a
    space to a space and a half past the last; a space between two rungs at their middle, the space past the last rung half its gap
    beyond. A step past the last space has no y: a far head is never placed without its ledger lines."""
    from . import head_ink
    ys = [float(v) for v in line_ys]
    out: Dict[int, float] = {}
    for i, y in enumerate(ys):
        out[2 * i] = y
    for i in range(len(ys) - 1):
        out[2 * i + 1] = (ys[i] + ys[i + 1]) / 2.0
    gap = (ys[-1] - ys[0]) / max(1, len(ys) - 1)
    for sign, edge_k, edge_y in ((-1, 0, ys[0]), (1, 2 * (len(ys) - 1), ys[-1])):
        prev_y, k, last_gap = edge_y, edge_k, gap
        while True:
            found = None
            d = 0.75 * sp
            while d <= 1.5 * sp:
                y = prev_y + sign * d
                if _ledger_run_sp(b, y, x0, x1, sp, half_width=0.1) >= head_ink.LEDGER_MIN_SPACES:
                    found = y
                    break
                d += 1.0
            if found is None:
                break
            # the ledger's own middle row
            rows = [yy for yy in range(int(round(found - 0.2 * sp)), int(round(found + 0.2 * sp)) + 1)
                    if _ledger_run_sp(b, yy, x0, x1, sp, half_width=0.0) >= head_ink.LEDGER_MIN_SPACES]
            found = (min(rows) + max(rows)) / 2.0 if rows else found
            last_gap = abs(found - prev_y)
            out[k + sign] = (prev_y + found) / 2.0
            k += 2 * sign
            out[k] = found
            prev_y = found
        out[k + sign] = prev_y + sign * last_gap / 2.0
    return out


def _far_half_is_paper(b: Any, x0: float, x1: float, ys: float, mate_y: float, sp: float, rungs: Sequence[float]) -> bool:
    """The rows a sixth to a third of a space from the place's middle, on the side AWAY from the mate (line rows set aside), across the
    head's middle (0.15 sp in from each side): a head is ink there, its mate's edge never reaches. Mean ink under
    STEP_FAR_HALF_MIN = paper. Every row on a line: cannot tell, not refused (ours: real reads 0.44-1.0, wrong 0.0-0.09)."""
    import numpy as np
    d = 1.0 if ys > mate_y else -1.0
    a, z = int(round(x0 + 0.15 * sp)), int(round(x1 - 0.15 * sp))
    if z <= a:
        return False
    vals = []
    for f in (0.15, 0.2, 0.25, 0.3, 0.35):
        y = int(round(ys + d * f * sp))
        if y < 0 or y >= b.shape[0] or any(abs(y - r) <= sp / 5.0 for r in rungs):
            continue
        vals.append(float((np.asarray(b)[y, a:z] == 0).mean()))
    return bool(vals) and sum(vals) / len(vals) < STEP_FAR_HALF_MIN


def _mate_centre_y(b: Any, mate: Sequence[float], sp: float) -> float:
    """The read head's own middle row: a half note's by its leaning white inside (the hole a box may sit off by half a head), else the
    middle of its box."""
    from . import stem_end_heads as SEH
    my = (float(mate[1]) + float(mate[3])) / 2.0
    holes = [w for w in SEH.leaning_whites(b, mate, sp)]
    if not holes:
        return my
    return float(min(holes, key=lambda w: abs(float(w["cy"]) - my))["cy"])


def _mates_white_reaches(b: Any, mate: Sequence[float], pl: Sequence[float], ys: float, sp: float) -> bool:
    """A half note's leaning white (`stem_end_heads.leaning_whites`) that lies in the read head's box rows AND crosses the step's middle
    rows (a quarter space each side of `ys`): the mate's own hole, so the step's ink is the mate's -- one head boxed by part. Two heads
    a third apart have two whites a space apart; neither reaches the other's middle."""
    from . import stem_end_heads as SEH
    pad = 0.2 * sp
    box = [min(mate[0], pl[0]) - pad, min(mate[1], pl[1]) - pad, max(mate[2], pl[2]) + pad, max(mate[3], pl[3]) + pad]
    for w in SEH.leaning_whites(b, box, sp):
        wy0, wy1 = float(w["box"][1]), float(w["box"][3])
        in_mate = min(wy1, float(mate[3])) - max(wy0, float(mate[1])) >= 0.1 * sp
        at_step = wy0 <= ys + 0.25 * sp and wy1 >= ys - 0.25 * sp
        if in_mate and at_step:
            return True
    return False


def _upright_white_only(b: Any, box: Sequence[float], sp: float) -> bool:
    """The head's ink encloses white, and none of it leans as a half note's does (`stem_end_heads.inside_leans`): an accidental's or
    a clef's upright white. False where no white is enclosed (a rim the scan broke open: the slit alone read it hollow)."""
    from . import stem_end_heads as SEH
    whites = [w for w in SEH.enclosed_whites(b, box, sp) if w["width_sp"] >= SEH.HOLE_MIN_WIDTH_SP]
    return bool(whites) and not SEH.inside_leans(b, box, sp)


def _upright_through(b: Any, x0: int, x1: int, ys: float, hh: float, sp: float,
                     span: Optional[Tuple[float, float]] = None) -> bool:
    """A thin vertical stroke (`STEP_UPRIGHT_MAX_SPACES` wide or less) through the place's columns `x0..x1` (the stem out), running
    from `STEP_UPRIGHT_BEYOND_SPACES` above the head's height to as far below it (or over `span` = (top, bottom) page rows where
    given). A stack of heads is wide, never thin."""
    import numpy as np
    from . import stem_end_heads as SEH
    H, W = b.shape[:2]
    lo, hi = ys - hh / 2.0 - STEP_UPRIGHT_BEYOND_SPACES * sp, ys + hh / 2.0 + STEP_UPRIGHT_BEYOND_SPACES * sp
    if span is not None:
        lo, hi = float(span[0]), float(span[1])
    cols = []
    for x in range(max(0, x0), min(W, x1)):
        hit = False
        for dy in range(0, int(round(0.25 * sp)) + 1):
            for yy in (int(round(ys)) + dy, int(round(ys)) - dy):
                if 0 <= yy < H and b[yy, x] == 0:
                    n, a, z = SEH.vertical_run(b, x, yy)
                    hit = a <= lo and z >= hi
                    break
            else:
                continue
            break
        cols.append(hit)
    i = 0
    while i < len(cols):
        if not cols[i]:
            i += 1
            continue
        j = i
        while j < len(cols) and cols[j]:
            j += 1
        if (j - i) <= STEP_UPRIGHT_MAX_SPACES * sp:
            return True
        i = j
    return False


def _mate_too_near(b: Any, x0: int, x1: int, h: Sequence[float], hy: float, ys: float, d: int, k: int, ladder: Dict[int, float],
                   rungs: Sequence[float], sp: float) -> bool:
    """On the mate's own side a chord's other head stands a third or more off: nearer is the read head's own ink, boxed by the
    detector over half of it (Litolff p1, a half note Sean judged). ROADMAP 2.469: the mate's step from ITS own ink (its free edge
    the other way, its white); where that cannot be seen, its white or box middle as round 1 read it."""
    m_centre, _how = own_centre(b, x0, x1, hy, -d, sp, rungs)
    if m_centre is not None:
        return abs(min(ladder, key=lambda kk: abs(ladder[kk] - m_centre)) - k) < 2
    return abs(_mate_centre_y(b, h, sp) - ys) < STEP_SAME_SIDE_MIN_SPACES * sp


def _a_read_heads_step(b: Any, pl: Sequence[float], ys: float, k: int, ladder: Dict[int, float], seen: Sequence[Sequence[float]],
                       sp: float) -> bool:
    """ROADMAP 2.469: the place is a read head's own -- a read head's box holds `STEP_READ_HEAD_SHARE` of it AND that head stands
    at this step or the next by its OWN ink (its free edge away from this place, `own_centre`; its box middle within half a space
    where that cannot be seen). A box that only overhangs the place (a neighbour a third off, boxed tall: Litolff p3 Va 49) leaves it
    free; joining and separating go by ink, never by box overlap."""
    for s in seen:
        if _share(pl, s) < STEP_READ_HEAD_SHARE:
            continue
        sy = (float(s[1]) + float(s[3])) / 2.0
        if abs(sy - ys) < 0.5 * sp:
            return True
        c, _how = own_centre(b, int(round(pl[0])), int(round(pl[2])), sy, 1 if sy > ys else -1, sp,
                             [ladder[kk] for kk in ladder if kk % 2 == 0])
        if c is None or abs(min(ladder, key=lambda kk: abs(ladder[kk] - c)) - k) < 2:
            return True
    return False


def _share(a: Sequence[float], c: Sequence[float]) -> float:
    """Share of box `a` inside box `c`."""
    return _share_inside(a, c)


def chord_heads_at_step(page_binary: Any, cand: Sequence[float], heads: Sequence[Sequence[float]], seen: Sequence[Sequence[float]],
                        foreign: Sequence[Sequence[float]], space_px: float, line_ys: Sequence[float],
                        slit_fn: Any, window_fn: Any = None, bar_span: Optional[Sequence[float]] = None,
                        header_right: Optional[float] = None) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    """Pure (ROADMAP 2.461): the chord heads a sub-cut head candidate `cand` (page px) stands for -- `(reads, refusals)`.

    `heads` = the cell's head boxes (page px, any reader: the read heads whose stems are tried), `seen` = every head box on the page
    (a place one of them holds is that head's), `foreign` = other marks' confident boxes, `line_ys` = the staff's five lines AT this bar
    (page px, measured locally). Each read: `step` (half spaces below the top line), `place`, `box` (the head's ink across, its step's
    head height along), `value` ('filled' / 'hollow'), `extent_sp`, `stem`, `partner` (index in `heads`), `slit`. Each refusal: `step`,
    `why`. One read per place. `bar_span` = the bar's barline x's (page px): a stroke there is the barline, never a stem;
    `header_right` = in a system's first bar, the right edge of its clef / key / meter: no note stands before it."""
    import numpy as np
    from . import head_ink
    from . import stem_end_heads as SEH
    b = np.asarray(page_binary)
    sp = float(space_px)
    half = sp / 2.0
    top, bot = float(line_ys[0]), float(line_ys[-1])
    cx = (float(cand[0]) + float(cand[2])) / 2.0
    ladder = step_ladder(b, line_ys, cx - 0.5 * sp, cx + 0.5 * sp, sp)
    steps = sorted(k for k, y in ladder.items() if float(cand[1]) + 0.2 * sp <= y <= float(cand[3]) - 0.2 * sp)
    reads: List[Dict[str, Any]] = []
    refused: List[Dict[str, Any]] = []
    for k in steps:
        ys = ladder[k]
        for pi, h in enumerate(heads):
            hx, hy = (float(h[0]) + float(h[2])) / 2.0, (float(h[1]) + float(h[3])) / 2.0
            if abs(hx - cx) > STEP_COLUMN_SPACES * sp or abs(hy - ys) > STEP_REACH_SPACES * sp or abs(hy - ys) < STEP_NEAR_SPACES * sp:
                continue
            # ROADMAP 2.469: the stem reaches the head's ink on its mate's side (a chord's end head takes its stem at its near half,
            # Litolff p3 Cl 50 / Va 49), never only its middle row
            st = SEH.stem_through(b, h, hy, ys - (1 if ys > hy else -1) * STEP_STEM_REACH_SPACES * sp, sp)
            if st is None:
                refused.append({"step": k, "why": "no_stem_joins_it"})
                continue
            sx = float(st["x"])
            left = cx < sx
            partner_left = hx < sx
            if left != partner_left:
                # across the stem from its mate a head stands only a second off (page-facts: higher note right of the stem, a
                # second) -- exactly where an accidental's upright stands beside a head read as its stem (Brahms p6/p11, ours): this
                # rule reads the same-side chord notes only; a second across the stem stays the detector's and 2.444's
                refused.append({"step": k, "why": "across_the_stem"})
                continue
            if bar_span is not None and min(abs(sx - float(bar_span[0])), abs(sx - float(bar_span[1]))) < STEP_BARLINE_SPACES * sp:
                refused.append({"step": k, "why": "a_barline_not_a_stem"})
                continue
            hw, hh = SEH.HEAD_WIDTH_SPACES * sp, SEH.HEAD_HEIGHT_SPACES * sp
            pl = [sx - hw, ys - hh / 2.0, sx + 0.1 * sp, ys + hh / 2.0] if left else [sx - 0.1 * sp, ys - hh / 2.0, sx + hw, ys + hh / 2.0]
            why = None
            if header_right is not None and (pl[0] + pl[2]) / 2.0 < float(header_right):
                why = "before_the_header_ends"
            elif _share(pl, cand) < STEP_IN_CANDIDATE_SHARE:
                why = "not_the_candidates_place"
            elif _a_read_heads_step(b, pl, ys, k, ladder, seen, sp):
                why = "a_read_head"
            elif any(f[0] <= (pl[0] + pl[2]) / 2.0 <= f[2] and f[1] <= ys <= f[3] for f in foreign):
                why = "another_mark"
            if why is not None:
                refused.append({"step": k, "why": why})
                continue
            # where the head's ink is centred: the place's columns (the stem out), the read head's own step set aside
            x0, x1 = int(round(pl[0])), int(round(pl[2]))
            if left:
                x1 = int(round(sx - 0.2 * sp))
            else:
                x0 = int(round(sx + 0.2 * sp))
            rungs = [ladder[kk] for kk in ladder if kk % 2 == 0]
            # ROADMAP 2.469: the step from the head's OWN ink -- its free edge (away from its mate) and its own white -- against the
            # staff and ledger lines measured here; never off the mate's box
            d = 1 if ys > hy else -1
            centre, how = own_centre(b, x0, x1, ys, d, sp, rungs)
            if centre is None:
                refused.append({"step": k, "why": how})
                continue
            by_dist = sorted(ladder, key=lambda kk: abs(ladder[kk] - centre))
            k_own = by_dist[0]
            if k_own != k:
                refused.append({"step": k, "why": "ink_centred_on_another_step", "own_step": k_own, "how": how})
                continue
            if (abs(ladder[by_dist[1]] - centre) - abs(ladder[k_own] - centre)) / 2.0 < STEP_MARGIN_SPACES * sp:
                refused.append({"step": k, "why": "ink_between_two_steps", "how": how})
                continue
            # on the mate's own side a chord's other head stands a third or more off: nearer is the read head's own ink, boxed by the
            # detector over half of it (Litolff p1, a half note Sean judged). The mate's step from ITS own ink (free edge the other
            # way, its white); where that cannot be seen, its white or box middle as round 1 read it
            if _mate_too_near(b, x0, x1, h, hy, ys, d, k, ladder, rungs, sp):
                refused.append({"step": k, "why": "the_read_heads_own_ink"})
                continue
            centre_off = abs(centre - ys)
            # the head's own middle: a quarter space in from its far edge (a neighbour's stem or a barline may stand there)
            ux0, ux1 = (x0 + int(round(0.25 * sp)), x1) if left else (x0, x1 - int(round(0.25 * sp)))
            edge = _own_far_edge(b, x0, x1, ys, d, sp, rungs)
            m_edge = _own_far_edge(b, x0, x1, hy, -d, sp, rungs)
            if m_edge is None:      # the mate's own edge unseen: half a head past its middle
                m_edge = hy - d * STEP_HALF_HEAD_SPACES * sp
            free_span = None if edge is None else tuple(sorted(
                (edge - d * STEP_UPRIGHT_INSIDE_EDGE_SPACES * sp, m_edge + d * STEP_UPRIGHT_INSIDE_EDGE_SPACES * sp)))
            if _upright_through(b, ux0, ux1, ys, hh, sp) or (free_span is not None and _upright_through(b, ux0, ux1, ys, hh, sp,
                                                                                                          span=free_span)):
                # a thin upright runs through the place from above it to below it: an accidental's (a sharp's, a natural's) other
                # stroke -- a head has one stem, at its edge, and no stroke through its middle
                refused.append({"step": k, "why": "an_upright_through_it"})
                continue
            got = head_ink.read_head_ink(b, pl, sp, [], slit_fn, window_fn)
            if got is None or got.get("trimmed") is None:
                refused.append({"step": k, "why": "no_head_ink"})
                continue
            if got.get("not_one_head") not in (None, "too_wide"):
                refused.append({"step": k, "why": "not_one_head:" + str(got["not_one_head"])})
                continue
            tx0, ty0, tx1, ty1 = got["trimmed"]
            cx0, cx1 = (tx0, min(tx1, sx + 0.1 * sp)) if left else (max(tx0, sx - 0.1 * sp), tx1)
            w_sp, h_sp = (cx1 - cx0) / sp, (ty1 - ty0) / sp
            value = head_ink.fill_from_slit(got.get("slit"))[0]
            cy0, cy1 = int(round(ys - 0.25 * sp)), int(round(ys + 0.25 * sp))
            cw = x1 - x0
            core = b[cy0:cy1, x0 + int(0.2 * cw):x1 - int(0.2 * cw)] == 0
            core_share = float(core.mean()) if core.size else 0.0
            if w_sp < STEP_MIN_WIDTH_SPACES or w_sp > head_ink.MAX_WIDTH_SPACES or h_sp < head_ink.MIN_SPACES:
                why = "not_a_head_wide"
            elif value not in ("filled", "hollow"):
                why = "fill_unread"
            elif value == "filled" and (core_share < STEP_FILLED_CORE_MIN or w_sp < STEP_FILLED_MIN_WIDTH_SPACES):
                why = "filled_not_a_head"
            elif _far_half_is_paper(b, cx0, cx1, ys, hy, sp, rungs):
                # the half of the place away from the mate is paper: the read head's own edge (and a line) boxed as a second head,
                # or a box sitting a step off its head (Litolff p2 Oboes/Clarinets, Sean's bar truth: no such note / a step off)
                why = "its_far_half_is_paper"
            elif value == "hollow" and _mates_white_reaches(b, h, pl, ys, sp):
                # the half note's one white inside runs from the read head's box into this step: one head, boxed by part
                why = "the_read_heads_own_white"
            elif value == "hollow" and _upright_white_only(b, [cx0, ty0, cx1, ty1], sp):
                # a half note's white inside leans (2.444); a sharp's, a natural's or a clef's stands upright
                why = "hollow_white_does_not_lean"
            if why is not None:
                refused.append({"step": k, "why": why, "extent_sp": [round(w_sp, 3), round(h_sp, 3)], "core": round(core_share, 3)})
                continue
            reads.append({"step": k, "place": pl, "box": [float(cx0), ys - hh / 2.0, float(cx1), ys + hh / 2.0], "value": value,
                          "extent_sp": [round(w_sp, 3), round(h_sp, 3)], "core": round(core_share, 3), "slit": got.get("slit"),
                          "stem": st, "partner": pi, "off_centre_sp": round(centre_off / sp, 3), "centre_from": how})
            break
    return one_head_per_place(reads, refused)


def one_head_per_place(reads: Sequence[Dict[str, Any]], refused: List[Dict[str, Any]]) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    """Pure: one head, one place -- of reads (one candidate's, or every candidate's in a bar) whose places overlap, the one whose ink is
    centred nearest its step stands; the rest are refused `one_head_read_nearer_its_step`."""
    kept: List[Dict[str, Any]] = []
    for r in sorted(reads, key=lambda r: r["off_centre_sp"]):
        if any(_share(r["place"], q["place"]) >= STEP_READ_HEAD_SHARE for q in kept):
            refused.append({"step": r["step"], "why": "one_head_read_nearer_its_step"})
            continue
        kept.append(r)
    return kept, refused


# ---------------------------------------------------------------------------------------------------------------------------------------
# ROADMAP 2.573 (flag `OMR_CHORDS_OTHER_HOLLOW_HEAD`, default OFF, allow-list) -- THE CHORD'S OTHER HOLLOW HEAD. STAGED GATHER; decides
# nothing.
#
# CAUSE (2.571, `benchmarks/never-boxed-2571-2026-12/FINDINGS.md`): on Sean's three pages 9 of the 20 notes no reader boxed are one thing,
# a HOLLOW head that is one of two or more notes on one stem. The detector scores each under its line (0.09-0.23); the chord rescue above
# has the candidate and refuses it, because the two hollow rings TOUCH and their joined ink fails its one-head tests (ink centred on the
# other step, an upright through it, across the stem, the stem not at the ink edge): every test above measures the joined OUTLINE.
#
# THE RULE, as a musician says it: where a hollow head is read on a stem, a second hollow ring touching it one or two steps away --
# above, below, or across the stem for a second -- is the chord's other note. A reader counts the rings by the WHITE INSIDE each: two
# separate insides one or two steps apart in one joined piece of ink are two heads, whatever the outline's width or centre. So the measure
# here is the hole, never the outline: the white a half note's ring encloses (it leans as a half note's inside does, 2.444's
# `leaning_whites`), or the two halves a staff line cuts it into (one head ON that line).
# NEVER: where the ink holds one white (one ring is never split; the read head's own white is never a second head); over blank paper (no
# white enclosed); a white another head box already holds (any reader: the box whose own white it is -- the white nearest the box's middle,
# by ink, never by box overlap); on a black head's stem (the read head must enclose its own white); the gap a head leaves against a staff
# line (a white closed by the line alone, 2.444's `closed_by_a_line_alone`); where no one stroke of ink joins the two rings as a stem
# (`stem_end_heads.stem_through`); over another mark's confident box; a far head past its ledger lines (the ledger lines name it).
# The detector's own sub-cut candidate is the second witness and says where to look (nothing is read where it scored no head).
# Written GUESSED (blue): `source` `dyad_head_rescue`, `read_as` `chord_other_hollow_head`, so ADJUDICATE treats it as the rescue's own.
#
# CONVENTION ASSUMED: a chord's heads share one stem and stand at staff steps; seconds stand on both sides of the stem (Sean 2026-10-26);
# a half note's inside leans. WHAT WOULD FALSIFY IT: a head this reads that the print shows is a flat's bowl, a slur end or the white
# between a stem, a line and a head. NOT CONFIRMED: the hole sizes and step distances below are ours, measured on Litolff pp 2-3 and Brahms
# p1 (2.573's micro test); they may only NARROW until another publisher confirms them. A worn head whose ring is an OPEN stroke (page-facts
# 2026-12-14, Litolff's worn stacked hollow heads) encloses no white: this rule leaves it to 2.516.

OTHER_ENV = "OMR_CHORDS_OTHER_HOLLOW_HEAD"
OTHER_SOURCE_READ = "chord_other_hollow_head"
#: a half note's white inside: no wider / taller than this (staff spaces; 2.444's `CHORD_WHITE_MAX_*`) and no smaller than this area
OTHER_WHITE_MAX_W_SP = 0.95
OTHER_WHITE_MAX_H_SP = 0.75
OTHER_WHITE_MIN_AREA_SP2 = 0.02
#: two halves a staff line cuts one white into: each middle within this of the line (staff spaces)
OTHER_HALF_FROM_LINE_SP = 0.5
#: ... the two together no taller than a head's inside with the line through it (staff spaces), the upper half never left of the lower
OTHER_HALF_UNION_MAX_W_SP = 1.15
OTHER_HALF_UNION_MAX_H_SP = 1.2
#: ... and between them no more ink than the line itself (staff spaces): two heads a third apart have two rims and the line between
OTHER_HALF_LINE_INK_MAX_SP = 0.35
#: ... and no further apart across than this (staff spaces): a leaning inside cut by a line leaves its upper half to the right of its lower
OTHER_HALF_GAP_SP = 0.4
#: the two whites one or two steps apart, middle to middle along the stem (staff spaces: a step is half a space, two a space)
OTHER_STEP_MIN_SP = 0.3
OTHER_STEP_MAX_SP = 1.3
#: same column: middles this close across (staff spaces); a second across the stem: this far across, and only one step along
OTHER_COLUMN_SP = 0.6
OTHER_ACROSS_MIN_SP = 0.7
OTHER_ACROSS_MAX_SP = 1.8
OTHER_ACROSS_MAX_ALONG_SP = 0.8
#: the white's middle is nearer its step than this (staff spaces); farther is a step the ladder does not hold (a far head past its ledgers)
OTHER_STEP_TOL_SP = 0.35
#: a ring's rim is no thicker than this (staff spaces), measured outward from its white
OTHER_RIM_MAX_SP = 0.45
#: ... and the ring no wider / taller than a head about its white (staff spaces; a staff line or the mate's rim running on is not its ink)
OTHER_RING_MAX_W_SP = 1.5
OTHER_RING_MAX_H_SP = 1.15
#: a head box holds a white whose middle is inside it or this close outside it (staff spaces: a box drawn a quarter space off its head)
OTHER_HELD_PAD_SP = 0.25


def other_enabled() -> bool:
    """`OMR_CHORDS_OTHER_HOLLOW_HEAD` (ROADMAP 2.573), default OFF (allow-list): only "1"/"true"/"yes"/"on" turns it on."""
    return os.environ.get(OTHER_ENV, "").strip().lower() in ("1", "true", "yes", "on")


def is_other_hollow(detail: Optional[Dict[str, Any]]) -> bool:
    """A `Q.GLYPH_BOX` detail of a head 2.573 read by its white inside."""
    return is_dyad(detail) and (detail or {}).get("read_as") == OTHER_SOURCE_READ


def _moments(xs: Any, ys: Any) -> Tuple[float, float]:
    import math
    mx, my = xs.mean(), ys.mean()
    mu20, mu02, mu11 = ((xs - mx) ** 2).mean(), ((ys - my) ** 2).mean(), ((xs - mx) * (ys - my)).mean()
    ang = -0.5 * math.degrees(math.atan2(2 * mu11, mu20 - mu02))
    d = math.sqrt(4 * mu11 ** 2 + (mu20 - mu02) ** 2)
    l1, l2 = (mu20 + mu02) / 2 + d / 2, max((mu20 + mu02) / 2 - d / 2, 1e-6)
    return ang, math.sqrt(l1 / l2)


def head_whites(page_binary: Any, win: Sequence[float], sp: float, rungs: Sequence[float]) -> List[Dict[str, Any]]:
    """Pure: the whites a hollow head can enclose inside `win` (page px), each `cx`, `cy` (page px), `box`, `w_sp`, `h_sp`, `angle_deg`,
    `elongation`, `leans`, `on_line` (the rung y where two halves a staff line cuts were joined, else None), `pix` (page (ys, xs)). A
    white touching the window's edge is open paper; one larger than a head's inside is the paper between marks."""
    import numpy as np
    from scipy import ndimage
    from . import stem_end_heads as SEH
    b = np.asarray(page_binary)
    H, W = b.shape[:2]
    x0, y0 = max(0, int(round(float(win[0])))), max(0, int(round(float(win[1]))))
    x1, y1 = min(W, int(round(float(win[2])))), min(H, int(round(float(win[3]))))
    sub = b[y0:y1, x0:x1] != 0
    if sub.size == 0:
        return []
    lab, _n = ndimage.label(sub)
    raw: List[Dict[str, Any]] = []
    for i, sl in enumerate(ndimage.find_objects(lab), start=1):
        if sl is None or sl[0].start == 0 or sl[1].start == 0 or sl[0].stop >= sub.shape[0] or sl[1].stop >= sub.shape[1]:
            continue
        ys, xs = np.nonzero(lab[sl] == i)
        if len(ys) < max(3, OTHER_WHITE_MIN_AREA_SP2 * sp * sp):
            continue
        w_sp, h_sp = (sl[1].stop - sl[1].start) / sp, (sl[0].stop - sl[0].start) / sp
        if w_sp > OTHER_WHITE_MAX_W_SP or h_sp > OTHER_WHITE_MAX_H_SP:
            continue
        ys = ys + y0 + sl[0].start
        xs = xs + x0 + sl[1].start
        raw.append(dict(ys=ys, xs=xs))
    # two halves a line cuts one head's white into: middles either side of one rung, near it, overlapping across
    used = set()
    out: List[Dict[str, Any]] = []
    for i, a in enumerate(raw):
        if i in used:
            continue
        ay = float(a["ys"].mean())
        mate = None
        for j, c in enumerate(raw):
            if j <= i or j in used:
                continue
            cy = float(c["ys"].mean())
            for r in rungs:
                up, lo_ = (a, c) if ay < cy else (c, a)
                ux0, ux1 = min(a["xs"].min(), c["xs"].min()), max(a["xs"].max(), c["xs"].max()) + 1
                uy0, uy1 = min(a["ys"].min(), c["ys"].min()), max(a["ys"].max(), c["ys"].max()) + 1
                if (ay - r) * (cy - r) < 0 and abs(ay - r) <= OTHER_HALF_FROM_LINE_SP * sp and abs(cy - r) <= OTHER_HALF_FROM_LINE_SP * sp \
                        and min(a["xs"].max(), c["xs"].max()) >= max(a["xs"].min(), c["xs"].min()) - OTHER_HALF_GAP_SP * sp \
                        and (ux1 - ux0) <= OTHER_HALF_UNION_MAX_W_SP * sp and (uy1 - uy0) <= OTHER_HALF_UNION_MAX_H_SP * sp \
                        and float(up["xs"].mean()) >= float(lo_["xs"].mean()) - 0.1 * sp \
                        and int(lo_["ys"].min()) - int(up["ys"].max()) - 1 <= OTHER_HALF_LINE_INK_MAX_SP * sp:
                    mate = (j, float(r))
                    break
            if mate is not None:
                break
        if mate is not None:
            used.add(mate[0])
            c = raw[mate[0]]
            ys, xs = np.concatenate([a["ys"], c["ys"]]), np.concatenate([a["xs"], c["xs"]])
            on_line = mate[1]
        else:
            ys, xs = a["ys"], a["xs"]
            on_line = None
        ang, el = _moments(xs.astype(float), ys.astype(float))
        bx = [float(xs.min()), float(ys.min()), float(xs.max()) + 1.0, float(ys.max()) + 1.0]
        w_sp, h_sp = (bx[2] - bx[0]) / sp, (bx[3] - bx[1]) / sp
        lo, hi = SEH.HOLE_LEAN_DEG
        leans = bool(lo <= ang <= hi and el >= SEH.HOLE_ELONGATION and w_sp >= SEH.HOLE_MIN_WIDTH_SP)
        out.append(dict(cx=float(xs.mean()), cy=(on_line if on_line is not None else float(ys.mean())), box=bx, w_sp=round(w_sp, 3),
                        h_sp=round(h_sp, 3), angle_deg=round(ang, 1), elongation=round(el, 2), leans=leans, on_line=on_line,
                        pix=(ys, xs)))
    return out


def local_lines(page_binary: Any, line_ys: Sequence[float], x: float, sp: float) -> List[float]:
    """The staff's lines measured HERE (page px): for each given line, the middle of the rows within a third of a space of it that are
    ink across most of the four spaces around `x` (CLAUDE s5: a scanned staff tilts, and a quarter space decides whether a white is a
    head's whole inside or half of one a line cuts). A line not found keeps its given y."""
    import numpy as np
    b = np.asarray(page_binary)
    H, W = b.shape[:2]
    x0, x1 = max(0, int(x - 2.0 * sp)), min(W, int(x + 2.0 * sp))
    out: List[float] = []
    for y in line_ys:
        rows = []
        for yy in range(int(round(float(y) - sp / 3.0)), int(round(float(y) + sp / 3.0)) + 1):
            if 0 <= yy < H and x1 > x0 and float((b[yy, x0:x1] == 0).mean()) >= 0.6:
                rows.append(yy)
        out.append((min(rows) + max(rows)) / 2.0 if rows and max(rows) - min(rows) <= sp / 3.0 else float(y))
    return out


def _white_holders(whites: Sequence[Dict[str, Any]], boxes: Sequence[Sequence[float]], pad: float = 0.0) -> Dict[int, int]:
    """`{box index: white index}` -- the white each head box holds, ONE white per head and one head per white: boxes over the same ink
    (IoU 0.5 or more, chained) are one head, standing where their boxes together stand; then, nearest first (that head's middle to a
    white's middle), each head takes the nearest white inside its boxes (padded by `pad`) that no head has taken. A box drawn half a
    step off its head still holds its own white where the neighbour's box holds the other (by ink: the box only says where to look)."""
    from . import stem_end_heads as SEH
    n = len(boxes)
    group = list(range(n))

    def root(i: int) -> int:
        while group[i] != i:
            group[i] = group[group[i]]
            i = group[i]
        return i
    for i in range(n):
        for j in range(i):
            if SEH._iou(boxes[i], boxes[j]) >= 0.5:
                group[root(i)] = root(j)
    members: Dict[int, List[int]] = {}
    for i in range(n):
        members.setdefault(root(i), []).append(i)
    pairs = []
    for g, idx in members.items():
        u = [min(float(boxes[i][0]) for i in idx), min(float(boxes[i][1]) for i in idx),
             max(float(boxes[i][2]) for i in idx), max(float(boxes[i][3]) for i in idx)]
        bx, by = (u[0] + u[2]) / 2.0, (u[1] + u[3]) / 2.0
        for wi, w in enumerate(whites):
            if u[0] - pad <= w["cx"] <= u[2] + pad and u[1] - pad <= w["cy"] <= u[3] + pad:
                pairs.append((abs(w["cx"] - bx) + abs(w["cy"] - by), wi, g))
    group_white: Dict[int, int] = {}
    taken = set()
    for _d, wi, g in sorted(pairs):
        if wi in taken or g in group_white:
            continue
        group_white[g] = wi
        taken.add(wi)
    return {i: group_white[root(i)] for i in range(n) if root(i) in group_white}


def _one_piece(page_binary: Any, a: Dict[str, Any], c: Dict[str, Any], win: Sequence[float]) -> bool:
    """The ink around white `a` and the ink around white `c` are one joined piece inside `win` (8-connected): the two rings touch."""
    import numpy as np
    from scipy import ndimage
    b = np.asarray(page_binary)
    H, W = b.shape[:2]
    x0, y0 = max(0, int(win[0])), max(0, int(win[1]))
    x1, y1 = min(W, int(win[2]) + 1), min(H, int(win[3]) + 1)
    ink = b[y0:y1, x0:x1] == 0
    lab, _n = ndimage.label(ink, structure=np.ones((3, 3), dtype=int))

    def labels_round(w: Dict[str, Any]) -> set:
        ys, xs = w["pix"]
        got = set()
        for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1), (-2, 0), (2, 0), (0, -2), (0, 2)):
            yy, xx = ys - y0 + dy, xs - x0 + dx
            ok = (yy >= 0) & (yy < lab.shape[0]) & (xx >= 0) & (xx < lab.shape[1])
            got.update(int(v) for v in np.unique(lab[yy[ok], xx[ok]]) if v)
        return got
    return bool(labels_round(a) & labels_round(c))


def _ring_box(page_binary: Any, w: Dict[str, Any], sp: float) -> List[float]:
    """The ring's own ink round its white: from the white's edges outward across ink, each way, to the first paper (no thicker than
    `OTHER_RIM_MAX_SP`), no larger than a head about its white (`OTHER_RING_MAX_*`: a staff line or the mate's rim running on is not
    its ink)."""
    import numpy as np
    b = np.asarray(page_binary)
    H, W = b.shape[:2]
    x0, y0, x1, y1 = (int(round(v)) for v in w["box"])
    cx, cy = int(round(w["cx"])), int(round(w["cy"]))
    cap = max(1, int(round(OTHER_RIM_MAX_SP * sp)))

    def run(x: int, y: int, dx: int, dy: int) -> int:
        n = 0
        while n < cap and 0 <= x < W and 0 <= y < H and b[y, x] == 0:
            n += 1
            x += dx
            y += dy
        return n
    left = run(x0 - 1, cy, -1, 0)
    right = run(x1, cy, 1, 0)
    top = run(cx, y0 - 1, 0, -1)
    bottom = run(cx, y1, 0, 1)
    hw, hh = OTHER_RING_MAX_W_SP * sp / 2.0, OTHER_RING_MAX_H_SP * sp / 2.0
    return [max(float(x0 - left), w["cx"] - hw), max(float(y0 - top), w["cy"] - hh),
            min(float(x1 + right), w["cx"] + hw), min(float(y1 + bottom), w["cy"] + hh)]


def other_hollow_heads(page_binary: Any, cand: Sequence[float], heads: Sequence[Sequence[float]], seen: Sequence[Sequence[float]],
                       foreign: Sequence[Sequence[float]], space_px: float, line_ys: Sequence[float],
                       bar_span: Optional[Sequence[float]] = None) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    """Pure (ROADMAP 2.573): the chord's other hollow heads a sub-cut head candidate `cand` (page px) stands for -- `(reads, refusals)`.

    `heads` = the cell's head boxes (page px, any reader: the read heads), `seen` = every head box on the page (any reader), `foreign` =
    other marks' confident boxes, `line_ys` = the staff's five lines at this bar (page px). Each read: `step`, `box` (the ring's own ink),
    `white` (its middle and size), `partner` (index in `heads`), `stem`, `how` ('same_column' / 'across_the_stem'), `off_centre_sp`.
    Each refusal: `why`, the measured values, and the signed margin of the boundary it failed where it has one."""
    from . import stem_end_heads as SEH
    b = page_binary
    sp = float(space_px)
    reads: List[Dict[str, Any]] = []
    refused: List[Dict[str, Any]] = []
    cx = (float(cand[0]) + float(cand[2])) / 2.0
    ladder = step_ladder(b, local_lines(b, line_ys, cx, sp), cx - 0.5 * sp, cx + 0.5 * sp, sp)
    rungs = [ladder[k] for k in ladder if k % 2 == 0]
    pad = 2.0 * sp
    win = [float(cand[0]) - pad, float(cand[1]) - pad, float(cand[2]) + pad, float(cand[3]) + pad]
    whites = head_whites(b, win, sp, rungs)
    if not whites:
        return [], [{"why": "no_white_inside"}]
    # each read head's own white (by ink: the white nearest its box's middle); a head that holds none is black (or unreadable)
    seen_all = [list(map(float, h)) for h in seen] + [list(map(float, h)) for h in heads]
    box_white = _white_holders(whites, seen_all, OTHER_HELD_PAD_SP * sp)
    held = set(box_white.values())
    anchors = []
    for pi in range(len(heads)):
        wi = box_white.get(len(seen) + pi)
        if wi is not None:
            anchors.append((pi, wi))
    pc = 0.15 * sp
    targets = [i for i, w in enumerate(whites)
               if float(cand[0]) - pc <= w["cx"] <= float(cand[2]) + pc and float(cand[1]) - pc <= w["cy"] <= float(cand[3]) + pc]
    if not targets:
        return [], [{"why": "no_white_in_the_candidate", "whites": len(whites)}]
    for ti in targets:
        w = whites[ti]
        base = {"white": [round(w["cx"], 1), round(w["cy"], 1)], "w_sp": w["w_sp"], "h_sp": w["h_sp"], "angle": w["angle_deg"],
                "elong": w["elongation"]}
        if ti in held:
            refused.append(dict(base, why="a_read_head_holds_it"))
            continue
        if not w["leans"]:
            refused.append(dict(base, why="the_white_does_not_lean"))
            continue
        if w["on_line"] is None and SEH.closed_by_a_line_alone(b, dict(w, box=[int(v) for v in w["box"]]), sp) is not None:
            refused.append(dict(base, why="closed_by_a_line_alone"))
            continue
        if any(f[0] <= w["cx"] <= f[2] and f[1] <= w["cy"] <= f[3] for f in foreign):
            refused.append(dict(base, why="another_mark"))
            continue
        if bar_span is not None and not (float(bar_span[0]) <= w["cx"] <= float(bar_span[1])):
            refused.append(dict(base, why="outside_its_bar"))
            continue
        best = None
        near_miss: Dict[str, Any] = {"why": "no_hollow_head_read_beside_it"}
        for pi, ai in anchors:
            if ai == ti:
                continue
            a = whites[ai]
            dx, dy = abs(w["cx"] - a["cx"]) / sp, abs(w["cy"] - a["cy"]) / sp
            if not a["leans"]:
                near_miss = {"why": "the_read_head_is_not_hollow"}
                continue
            if dy < OTHER_STEP_MIN_SP or dy > OTHER_STEP_MAX_SP:
                m = (dy - OTHER_STEP_MIN_SP) if dy < OTHER_STEP_MIN_SP else (OTHER_STEP_MAX_SP - dy)
                near_miss = {"why": "not_one_or_two_steps_from_it", "dy_sp": round(dy, 3), "margin_sp": round(m, 3)}
                continue
            if dx <= OTHER_COLUMN_SP:
                how = "same_column"
            elif OTHER_ACROSS_MIN_SP <= dx <= OTHER_ACROSS_MAX_SP and dy <= OTHER_ACROSS_MAX_ALONG_SP:
                how = "across_the_stem"
            else:
                near_miss = {"why": "not_beside_it_on_the_stem", "dx_sp": round(dx, 3), "dy_sp": round(dy, 3)}
                continue
            if not _one_piece(b, w, a, win):
                near_miss = {"why": "the_rings_do_not_touch", "dx_sp": round(dx, 3), "dy_sp": round(dy, 3)}
                continue
            ring = (w["cx"] - 0.5 * SEH.HEAD_WIDTH_SPACES * sp, w["cy"] - 0.5 * SEH.HEAD_HEIGHT_SPACES * sp,
                    w["cx"] + 0.5 * SEH.HEAD_WIDTH_SPACES * sp, w["cy"] + 0.5 * SEH.HEAD_HEIGHT_SPACES * sp)
            st = SEH.stem_through(b, ring, w["cy"], a["cy"], sp)
            if st is None:
                near_miss = {"why": "no_stem_joins_them", "dx_sp": round(dx, 3), "dy_sp": round(dy, 3)}
                continue
            if bar_span is not None and min(abs(float(st["x"]) - float(bar_span[0])), abs(float(st["x"]) - float(bar_span[1]))) \
                    < STEP_BARLINE_SPACES * sp:
                near_miss = {"why": "a_barline_not_a_stem"}
                continue
            best = (pi, ai, how, st, dx, dy)
            break
        if best is None:
            refused.append(dict(base, **near_miss))
            continue
        pi, ai, how, st, dx, dy = best
        k = min(ladder, key=lambda kk: abs(ladder[kk] - w["cy"]))
        off = abs(ladder[k] - w["cy"]) / sp
        if off > OTHER_STEP_TOL_SP:
            refused.append(dict(base, why="no_step_holds_it", off_sp=round(off, 3), margin_sp=round(OTHER_STEP_TOL_SP - off, 3)))
            continue
        ka = min(ladder, key=lambda kk: abs(ladder[kk] - whites[ai]["cy"]))
        if ka == k:
            refused.append(dict(base, why="the_read_heads_own_step"))
            continue
        reads.append(dict(base, step=k, box=_ring_box(b, w, sp), partner=pi, stem=st, how=how, dx_sp=round(dx, 3), dy_sp=round(dy, 3),
                          off_centre_sp=round(off, 3), place=list(w["box"]), partner_step=ka))
    return reads, refused

