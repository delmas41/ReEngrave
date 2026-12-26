"""ROADMAP 2.276 -- TREMOLO SLASHES READ ONCE ON THE PAGE, THEIR INK CLAIMED ONCE (STAGED GATHER; flag `OMR_PAGE_TREMOLO`, default ON (Sean 2026-11-09 "Land"; "0" turns it off)).

    Sean 2026-11-08: "I don't think we have tackled trem slashes yet. I think that should be a CV treatment on the page read."
    benchmarks/tremolo-claim-2026-11/FINDINGS.md; CLAUDE section 3 (claim order: a later reader may mark claimed ink but never take it).

CAUSE. A tremolo slash had no page claim: the detector has `tremolo1`-`5` classes and has never fired one (0 of 34,115 detections), so the slash's ink was
only ever a detector NOTEHEAD box (or a flag / beam / rest box) per cell, and a per-head rule (2.49 / 2.71 / 2.137 / 2.270) refused each box afterwards,
one by one, reading a per-cell per-stem row (`Q.STEM_SLASH`) that twin cells read twice. LESSON: a mark the detector cannot box must be read by the page
pass; leaving it to the per-box refusals means every later reader meets the ink first.

WHAT. The slash finder GATHER already owned (`gather.stem_slashes`, 2.71) run ONCE per page on the page raster (`page_strokes` canvas, staff lines erased), over the
page map's vertical strokes (a stem is one stroke on the page, so a stem two padded cells both saw is read once). A slash is the ink out of BOTH sides of a stem
on one thick line at an angle. Nothing in it tests the ENDS (page-facts: a slash is square-cut, a head round): 2.214 showed the stroke is not the mark, so
the ends cannot be read off a stroke the stem cut trimmed; this reader is the crossing reader of 2.71, claimed.

ORDER (benchmarks/tremolo-claim-2026-11/RULES.md, pre-registered; FINDINGS holds the result). The reader is handed the detector's notehead boxes ("after the noteheads":
`stem_slashes`' own `at_a_head` veto), because read blind to them it took 15 real heads on six pages (Litolff 6/13/16, Brahms 12/15/16) that read with them it did not. The CLAIM is
still filed BEFORE the head claim and the layer "tremolo" stands before "head" in `claim_order.LAYERS`: a head box standing on a slash's ink is a LATER box than the claim, so
the one generic rule (ROADMAP 2.277: a later box whose ink an earlier claim holds is refused BY that claim) consumes it with no special code. No reader here refuses a head box.

ROUND 3 (Sean 2026-11-09 tiles 5, 6, 10: a beam piece and two dynamic p's claimed or nearly claimed as slashes). CAUSE: the finder was handed the detector's NOTEHEAD boxes only, but
Sean's reading order (2026-10-16: notehead, stem, beam or flag, shared stem, then "trem slash or anything else" that never overturns an earlier answer) and the claim order (dynamics
first) put a beam, a flag and a dynamic BEFORE a slash. Both marks WERE read (the detector's `beam` box and `dynamicP` letter box cover 0.89 / 0.96 of the candidate) and nobody CLAIMED
them first: a letter inside a staff's line band is "milestone 4" for the word claim (counted, not claimed), and no page-wide beam claim stands before this one (`page_beams` is OFF and
runs after). LESSON: the order micro test handed the reader one earlier family (heads) because heads were the question; the residue it listed ("a p, two small marks") was the other
families. FIX AT THE SOURCE: `held_boxes` hands the finder every earlier read of those families and a candidate with `HELD_SHARE_MIN` (the register's cut, 0.5) of its box inside one is refused
(`held_by_earlier_read`): it never takes ink an earlier mark's read holds. No angle or thickness cut is touched. Measured on the 12 r2 tiles: the 9 real slashes are covered 0.00 by any such box.

WHAT IT FILES (a claim, nothing else). One `Q.CLAIMED_AREA` row per slash, on the page's subject: value = the page stroke ordinals the slash's ink owns (`[]` where the
slash is fused with ink the map did not cut), `detail`: `owner` "tremolo", `unit` "page_ink", `standing` "READ", `source` "page_tremolo", `page_strokes`, `area`
(the slash's page box), `centreline`, `stem` (the stem stroke's ordinal), `angle_deg`, `thickness_px`, `thickness_ratio`. The census (stems read, slashes, each refusal reason) is printed
with `--progress`, not filed (nothing reads it; the wiring check would list it). `claim_order.LAYERS` carries the owner as the layer "tremolo". It decides no meaning: a slash is never a note, a value or a
rest, and is not bound to the stem's note (a later step).

CONVENTION ASSUMED (2.71, Sean 2026-10-09/15): a slash is a thick angled line crossing both sides of one stem. WHAT WOULD FALSIFY IT: a real notehead pair either side of a stem
(a second) read as a slash. NOT CONFIRMED beyond the two plates.
"""
from __future__ import annotations

import os
import time
from typing import Any, Dict, List, Optional, Sequence, Tuple

DERIVED_CHECK = False
ENV = "OMR_PAGE_TREMOLO"
OWNER = "tremolo"
UNIT = "page_ink"
SOURCE = "page_tremolo"
#: a vertical page stroke is a stem for this reader from this length (`page_heads.STEM_MIN_LEN_SP`: 1.5)
STEM_MIN_LEN_SP = 1.5
#: a stroke the slash's box holds this much of (its own box's area inside the slash's box) is the slash's (the register's cover cut, `claims.INSIDE_SHARE_MIN`)
OWN_SHARE_MIN = 0.5
#: other stems near this one (spaces either side) that the finder's `joins_another_stem` test looks at
NEIGHBOUR_SPACES = 6.0
HEAD_PREFIX = "notehead"
#: ROADMAP 2.276 r3 (Sean 2026-10-16, the reading order: notehead, stem, beam or flag, shared stem, THEN "trem slash or anything else -- a later step reads the earlier
#: steps' answers and never overturns them"; CLAUDE section 3, dynamics claim first): the detector's reads of marks that stand EARLIER in that order than a slash and
#: that the finder was never handed in r2 -- a dynamic LETTER (`gather._DYNAMIC_LETTER_CLASSES`), a `beam`, a flag (`flag*`). A candidate with at least `HELD_SHARE_MIN`
#: of its own box inside one of their boxes is that mark's ink, not a slash. The cut is the register's own (`claims.INSIDE_SHARE_MIN`, 0.5), not a number tuned here.
BEAM_CLASS = "beam"
FLAG_PREFIX = "flag"
HELD_SHARE_MIN = 0.5
#: ROADMAP 2.276 r2 (Sean 2026-11-09: "could never be a trem slash because it is on the opposite side of the end of the stem"): the stem END test, from ink alone.
#: A head end is a heavy blob beside the stem within `END_ZONE_SP` of the stem's end: on one side at least `END_MIN_ROWS_SP` of rows wide (a row holding
#: `END_ROW_SP` of ink), `END_MIN_AREA_SP2` of ink, reaching less than `END_MAX_REACH_SP` (a beam or a neighbour runs on to the window's edge).
END_ZONE_SP = 1.4
END_WINDOW_SP = 1.7
END_ROW_SP = 0.6
END_MIN_ROWS_SP = 0.9
END_MIN_AREA_SP2 = 1.0
END_MAX_REACH_SP = 1.69


def enabled() -> bool:
    return os.environ.get(ENV, "1").strip().lower() not in ("0", "false", "no", "off")


#: ROADMAP 2.306 batch 2 (tremolo claim): THE STEM A SLASH CROSSES IS READ ON ITS OWN ROWS (flag `OMR_SLASH_STEM_CORE`, default ON since 2026-11-23, Sean "Yes";
#: 0/false/no/off switches it off). RULE (as a musician says it): a tremolo slash is a short thick
#: diagonal across a stem; the stem is the thin upright through it, and where the stem runs is read where the stem shows plainly, above and
#: below the slash -- never on the slash's own rows. Never a stem where the upright shows plainly for less than a fifth of its middle
#: (`gather.STEM_OWN_ROWS_MIN_SHARE`: a letter's spine). CAUSE (Litolff p16 `cell/16/0/1/6`, the slash under the G5 half written as a C5 half
#: by the page stem reader): the finder placed the stem at the median of its middle rows; on a short stem the slash covers most of them
#: (21 of 39 rows), so the "stem" was the slash's own width and centre, the contact bands fell inside the slash, the stroke read `one_sided`,
#: no claim was filed, and a detector head box on the slash's ink stood unrefused.
STEM_CORE_ENV = "OMR_SLASH_STEM_CORE"


def stem_core_enabled() -> bool:
    """`OMR_SLASH_STEM_CORE` (ROADMAP 2.306 batch 2), default ON (Sean 2026-11-23); 0/false/no/off disables."""
    return os.environ.get(STEM_CORE_ENV, "").strip().lower() not in ("0", "false", "no", "off")


#: ROADMAP 2.335 (under `OMR_SLASH_STEM_CORE`): A LEDGER LINE A SLASH TOUCHES IS A LINE, NOT PART OF THE SLASH. The page canvas has the staff
#: lines erased but not the ledger lines; where a slash below (or above) the staff touches a ledger line the finder followed the line out to the
#: next stem and refused the slash (`not_at_an_angle` / `joins_another_stem`), so no claim was filed and a detector head box on the slash's ink
#: was written as a note (Litolff p6 `cell/6/1/8/11`, its right-hand piece written a C4 half; 2.336's trace). The finder reads the slash with
#: the page's thin level lines set aside, as it already reads it without the staff lines (page-facts 2026-11-10: a line crossing a mark is the
#: mark's crossing, never part of the mark's shape). A line is ink no taller than `LINE_THIN_FACTOR` staff-line thicknesses that runs level for
#: at least `LINE_MIN_LEN_SP`; NEVER ink taller than that (a slash is 0.7-0.8 sp thick, three times a line), so no slash, stem or head is
#: thinned by it. Only the finder sees this copy; the head-end test and the claim read the page as it is.
LINE_THIN_FACTOR = 2.0
LINE_MIN_LEN_SP = 0.8


def _run_lengths(a: Any) -> Any:
    """Per True pixel, the length of the vertical run of True it stands in (axis 0). Pure."""
    import numpy as np
    H = a.shape[0]
    up = np.zeros(a.shape, np.int32)
    dn = np.zeros(a.shape, np.int32)
    prev = np.zeros(a.shape[1:], np.int32)
    for y in range(H):
        prev = (prev + 1) * a[y]
        up[y] = prev
    prev = np.zeros(a.shape[1:], np.int32)
    for y in range(H - 1, -1, -1):
        prev = (prev + 1) * a[y]
        dn[y] = prev
    return np.where(a, up + dn - 1, 0)


def lines_aside(ink: Any, line_px: float, sp: float) -> Any:
    """`ink` without its thin level lines (module constants above: the ledger lines). Pure; returns a new array."""
    thin = ink & (_run_lengths(ink) <= max(2, int(round(LINE_THIN_FACTOR * float(line_px or 0)))))
    line = thin & (_run_lengths(thin.T).T >= LINE_MIN_LEN_SP * sp)
    return ink & ~line


def stems_of(strokes: Sequence[Any]) -> List[Tuple[int, Tuple[float, float, float, float]]]:
    """`(ordinal, (x, y, w, h))` of every vertical page stroke at least `STEM_MIN_LEN_SP` long, page px."""
    out = []
    for i, s in enumerate(strokes):
        if s.kind == "vertical" and s.length_sp >= STEM_MIN_LEN_SP:
            x, y, w, h = s.box
            out.append((i, (float(x), float(y), float(w), float(h))))
    return out


def _end_blob(ink: Any, stem: Tuple[float, float, float, float], sp: float, end: str) -> bool:
    """True where `end` ("top" / "bottom") of the stem carries a heavy blob to one side (module doc, END_*): the ink of a head, measured on the page raster.
    Pure; a window the page edge cuts reads what is there."""
    import numpy as np
    x, y, w, h = stem
    H, W = ink.shape
    x0, x1 = int(round(x)), int(round(x + w))
    pad, zone, slack = int(round(END_WINDOW_SP * sp)), int(round(END_ZONE_SP * sp)), int(round(0.3 * sp))
    e = int(round(y)) if end == "top" else int(round(y + h))
    ya, yb = (e - slack, e + zone) if end == "top" else (e - zone, e + slack)
    ya, yb = max(0, ya), min(H, yb)
    for side in ("L", "R"):
        a = ink[ya:yb, max(0, x0 - pad):max(0, x0)] if side == "L" else ink[ya:yb, min(W, x1 + 1):min(W, x1 + 1 + pad)]
        if a.size == 0:
            continue
        cols = np.nonzero(a.any(axis=0))[0]
        if not len(cols):
            continue
        rows = int((a.sum(axis=1) >= END_ROW_SP * sp).sum())
        reach = ((a.shape[1] - cols.min()) if side == "L" else (cols.max() + 1)) / sp
        if rows >= END_MIN_ROWS_SP * sp and float(a.sum()) / (sp * sp) >= END_MIN_AREA_SP2 and reach <= END_MAX_REACH_SP:
            return True
    return False


def head_end_verdict(ink: Any, stem: Tuple[float, float, float, float], slash_y: float, sp: float, *, heads: Any = None) -> str:
    """The stem end test (module doc): "refuse" where the slash's centre `slash_y` lies within `END_ZONE_SP` of the stem's HEAD end or past it, "ok" where the head end
    was told and the slash lies on the shaft away from it, "abstain" where the ink cannot tell the head end (a blob at both ends: a chord or a fused neighbour; at neither).
    It never refuses on a guess.
    ROADMAP 2.623 round 6, step 4 (`heads`, given only under `OMR_SLASH_READ_IN_ORDER_BY_INK`, at the slash's turn after the head claim): the head end is the end where a
    CLAIMED head's INK stands against the stem (`head_end_by_claimed_heads`); where a claimed head stands at both ends or neither, the ink-blob test below decides as today.
    `heads` None = exactly as before."""
    if heads is not None:
        told = head_end_by_claimed_heads(stem, slash_y, sp, heads)
        if told is not None:
            return told
    x, y, w, h = stem
    top, bot = _end_blob(ink, stem, sp, "top"), _end_blob(ink, stem, sp, "bottom")
    if top == bot:
        return "abstain"
    if top:
        return "refuse" if slash_y <= y + END_ZONE_SP * sp else "ok"
    return "refuse" if slash_y >= y + h - END_ZONE_SP * sp else "ok"


#: ROADMAP 2.389 (b) (flag `OMR_SLASH_NO_PAPER`, default ON since 2026-12-06). CAUSE (Sean 2026-12-02, the Litolff p4 horn staff tile: "that is a half note but the box is
#: way too big"): the finder asks only for ink out of BOTH sides of a stem on one thick line at an angle. A hollow head hung on a stem with a tie leaving
#: from the stem's other side gives exactly that: the head's rim on the left, the tie's first inch on the right -- one "thick angled line" (angle 30, ratio
#: 1.7) at mid-stem, away from either end, so the stem-end test abstains. Nothing in the finder asks whether the ink ENCLOSES PAPER. RULE (as a musician
#: says it): a tremolo slash is a short thick solid stroke across a stem; it is never the rim of a hollow notehead, and never a tie's end arriving at one.
#: So the paper a head's hole holds, standing right beside the candidate, says the candidate is that head's ink: a slash with a piece of enclosed
#: paper (not the staff's, not the page's) within `PAPER_PAD_SP` of its box is refused. The cut `PAPER_MIN_SP2` is measured on Sean's real slashes (hole
#: 0.00-0.03 sp2: a pinhole between a slash and a ledger line) against the p4 head (0.15-0.29 sp2); NOT CONFIRMED on a Brahms slash close under a
#: hollow head (the stem-end test refuses those first).
#: ROUND 3 CAUSE (the page read of round 2 changed nothing on Litolff p4): the finder reads the page canvas with the STAFF LINES ERASED
#: (`staff_line_removal`: a vertical run no taller than twice a line, through a line's row, is erased). Sean's half note sits ON two staff lines, so
#: its rim's top and bottom are exactly such runs and are erased: the hole is open to the page and encloses nothing (0.0 sp2 on the erased page, 0.29
#: on the page as printed, the round-2 control's ink). So the paper is measured on the page AS PRINTED (`printed`), never on the erased canvas.
NO_PAPER_ENV = "OMR_SLASH_NO_PAPER"
PAPER_PAD_SP = 0.5
PAPER_MIN_SP2 = 0.1


def no_paper_enabled() -> bool:
    """`OMR_SLASH_NO_PAPER` (ROADMAP 2.389 b), default ON since 2026-12-06 (Sean: "Land with both on"); 0/false/no/off disables."""
    return os.environ.get(NO_PAPER_ENV, "1").strip().lower() not in ("0", "", "false", "no", "off")


def encloses_paper(ink: Any, box: Sequence[float], sp: float) -> float:
    """The area (spaces squared) of the largest paper hole wholly enclosed by ink within `PAPER_PAD_SP` of `box` `(x0, y0, x1, y1)`: 0.0 where none.
    A paper region that touches the padded window's edge is open paper, not a hole. Pure."""
    import numpy as np
    import cv2
    x0, y0, x1, y1 = (float(v) for v in box)
    H, W = ink.shape
    p = int(round(PAPER_PAD_SP * sp))
    a, b, c, d = max(0, int(x0) - p), max(0, int(y0) - p), min(W, int(x1) + p), min(H, int(y1) + p)
    sub = (~ink[b:d, a:c]).astype(np.uint8)
    if sub.size == 0:
        return 0.0
    n, _lab, st, _c = cv2.connectedComponentsWithStats(sub, 4)
    best = 0.0
    for i in range(1, n):
        x, y, w, h, area = (int(v) for v in st[i])
        if x > 0 and y > 0 and x + w < sub.shape[1] and y + h < sub.shape[0]:
            best = max(best, area / float(sp * sp))
    return best


def held_share(box: Sequence[float], held: Sequence[Tuple[float, float, float, float]]) -> float:
    """The largest share of `box` `(x0, y0, x1, y1)` that lies inside one box of `held` (`(x, y, w, h)` page px). Pure."""
    area = max(1e-9, (box[2] - box[0]) * (box[3] - box[1]))
    best = 0.0
    for hx, hy, hw, hh in held:
        ix = min(box[2], hx + hw) - max(box[0], hx)
        iy = min(box[3], hy + hh) - max(box[1], hy)
        if ix > 0 and iy > 0:
            best = max(best, ix * iy / area)
    return best


# ROADMAP 2.404 r2 kind C (flag `OMR_NOT_A_NOTE_CLAIMS_FIRST`, default ON; `not_a_note_first.enabled`). CAUSE (Brahms census bars 221, 310, 311; the slash finder's own
# refusals on p12 / p16): Breitkopf's ink fills the paper between two slashes on one side of the stem, and the page stroke map cuts that filled side as a SHORT
# UPRIGHT standing just beside the stem (a "wedge"). The finder then calls it another stem (`joins_another_stem`) or stops its track at it (`one_sided`), no slash
# is claimed, and the detector's head boxes on the slashes are written as notes. THE RULE, as a musician says it: where two slashes run into each other on one
# side of the stem, the filled-in ink there is the slashes', never a second stem; each slash still shows itself plainly across the stem. NEVER: an upright as long
# as the stem or longer, one standing outside the stem's own rows, or farther from it than `WEDGE_GAP_MAX_SP`; a slash the other tests refuse (angle, thickness,
# straightness, runs on, the stem's head end, enclosed paper, an earlier read). The numbers are OURS (the p12 / p16 wedges stand 0.07-0.47 sp from their stem and
# are 0.5-0.7 of its length); NOT CONFIRMED beyond Brahms; they only widen what the finder already reads as a slash.
WEDGE_GAP_MAX_SP = 0.5
WEDGE_LEN_MAX_FRAC = 0.8
WEDGE_SPAN_SLACK_SP = 0.3


def wedge_enabled() -> bool:
    """ROADMAP 2.404 r2 kind C: read under the lane's one flag, `OMR_NOT_A_NOTE_CLAIMS_FIRST` (default ON)."""
    from . import not_a_note_first as _NN
    return _NN.enabled()


def wedges_of(stems: Sequence[Tuple[int, Tuple[float, float, float, float]]], sp: float) -> Dict[int, List[Tuple[int, Tuple[float, float, float, float], str]]]:
    """`{stem ordinal: [(wedge ordinal, wedge box, "left"|"right"), ...]}`: the short uprights standing just beside a stem, inside its rows (rule above). Pure."""
    out: Dict[int, List[Tuple[int, Tuple[float, float, float, float], str]]] = {}
    for o, b in stems:
        for o2, w in stems:
            if o2 == o or w[3] > WEDGE_LEN_MAX_FRAC * b[3]:
                continue
            if w[1] < b[1] - WEDGE_SPAN_SLACK_SP * sp or w[1] + w[3] > b[1] + b[3] + WEDGE_SPAN_SLACK_SP * sp:
                continue
            if w[0] + w[2] <= b[0]:
                side, gap = "left", b[0] - (w[0] + w[2])
            elif w[0] >= b[0] + b[2]:
                side, gap = "right", w[0] - (b[0] + b[2])
            else:
                continue
            if gap <= WEDGE_GAP_MAX_SP * sp:
                out.setdefault(o, []).append((o2, w, side))
    return out


def slash_past_wedge(s: Dict[str, Any], stem: Tuple[float, float, float, float], wedges: Sequence[Tuple[int, Tuple[float, float, float, float], str]],
                     sp: float) -> Optional[Dict[str, Any]]:
    """A candidate the finder refused `one_sided` only because its short side's track stopped at a wedge (rule above): the reach on that side is measured to the
    wedge's far edge, and every other test the finder made must pass. Returns the candidate with `reason` None and the wedge named, else None. Pure."""
    from . import gather as G
    if s.get("reason") != "one_sided" or s.get("angle_deg") is None:
        return None
    lr, rr = float(s.get("left_reach") or 0.0), float(s.get("right_reach") or 0.0)
    side = "left" if lr < rr else "right"
    cy = float(s.get("y", 0.0))
    for o2, w, wside in wedges:
        if wside != side or not (w[1] - 0.2 * sp <= cy <= w[1] + w[3] + 0.2 * sp):
            continue
        far = (stem[0] - w[0]) if side == "left" else (w[0] + w[2] - (stem[0] + stem[2]))
        short = max(lr if side == "left" else rr, far / sp)
        other = rr if side == "left" else lr
        ratio = s.get("thickness_ratio")
        if min(short, other) < G.STEM_SLASH_MIN_REACH_SPACES or float(s["angle_deg"]) < G.STEM_SLASH_MIN_ANGLE_DEG \
                or float(s.get("residual_spaces") or 0.0) > G.STEM_SLASH_MAX_RESIDUAL_SPACES or (ratio is not None and float(ratio) < G.STEM_SLASH_MIN_THICKNESS_RATIO) \
                or max(lr, rr) >= G.STEM_SLASH_MAX_REACH_SPACES - 2.0 / sp:
            return None
        return dict(s, reason=None, wedge=o2, wedge_side=side, wedge_reach=round(short, 3))
    return None


def read_page(ink: Any, stems: Sequence[Tuple[int, Tuple[float, float, float, float]]], heads: Sequence[Tuple[float, float, float, float]], sp: float, line_px: float,
              held: Sequence[Tuple[float, float, float, float]] = (), printed: Any = None) -> Tuple[List[Dict[str, Any]], Dict[str, int]]:
    """The finder over every stem of the page. `ink` is the page raster as a bool array (True = ink); `heads` are `(x, y, w, h)` page px boxes of the detector's noteheads
    (empty = order A: the finder knows no head). `printed` (ROADMAP 2.389 r3, `OMR_SLASH_NO_PAPER` only): the page as printed, staff lines still on it, same shape as `ink`; None = `ink`. Returns the passing slashes (each with its stem's ordinal) and the refusal-reason counts. Pure."""
    from .gather import stem_slashes
    own_rows = stem_core_enabled()
    read_ink = lines_aside(ink, line_px, sp) if own_rows and getattr(ink, "ndim", 0) == 2 else ink
    paper_ink = printed if (printed is not None and getattr(printed, "shape", None) == getattr(ink, "shape", 0)) else read_ink
    slashes: List[Dict[str, Any]] = []
    reasons: Dict[str, int] = {}
    reach = NEIGHBOUR_SPACES * sp
    wedged = wedges_of(stems, sp) if wedge_enabled() else {}           # ROADMAP 2.404 r2 kind C (flag OFF: empty, the finder exactly as before)
    for k, (ordn, box) in enumerate(stems):
        mine = {o2 for o2, _w, _s in wedged.get(ordn, ())}
        near = [b for j, (_o, b) in enumerate(stems)
                if j != k and _o not in mine and abs((b[0] + b[2] / 2.0) - (box[0] + box[2] / 2.0)) <= reach and b[1] <= box[1] + box[3] + sp and b[1] + b[3] >= box[1] - sp]
        got = stem_slashes(read_ink, box, sp, line_px, near, heads, own_rows=own_rows)
        if mine:
            got = [slash_past_wedge(s, box, wedged[ordn], sp) or s for s in got]
            reasons["wedge_read"] = reasons.get("wedge_read", 0) + sum(1 for s in got if s.get("wedge") is not None)
        for s in got:
            r = s.get("reason")
            reasons[str(r)] = reasons.get(str(r), 0) + 1
            if r is None and held_share(s["box"], held) >= HELD_SHARE_MIN:
                reasons["held_by_earlier_read"] = reasons.get("held_by_earlier_read", 0) + 1
                continue
            if r is None:
                verdict = head_end_verdict(ink, box, float(s.get("y", 0.0)), sp)
                reasons["end:" + verdict] = reasons.get("end:" + verdict, 0) + 1
                if verdict == "refuse":
                    reasons["at_head_end"] = reasons.get("at_head_end", 0) + 1
                    continue
                if no_paper_enabled() and encloses_paper(paper_ink, s["box"], sp) >= PAPER_MIN_SP2:
                    reasons["encloses_paper"] = reasons.get("encloses_paper", 0) + 1            # ROADMAP 2.389 (b): a head's own rim, never a slash
                    continue
                d = {kk: v for kk, v in s.items() if not kk.startswith("_")}
                d["stem"] = ordn
                d["stem_box"] = list(box)
                slashes.append(d)
    return slashes, reasons


def own_strokes(slash: Dict[str, Any], boxes: Sequence[Sequence[float]], kinds: Sequence[str], stem: int) -> List[int]:
    """The page strokes the slash's ink owns: a stroke that is not the stem, not a vertical or a rule, and whose own box lies at least `OWN_SHARE_MIN` inside the slash's box."""
    sx0, sy0, sx1, sy1 = slash["box"]
    out = []
    for i, b in enumerate(boxes):
        if i == stem or kinds[i] in ("vertical", "barline"):
            continue
        x0, y0, x1, y1 = b
        ix, iy = min(x1, sx1) - max(x0, sx0), min(y1, sy1) - max(y0, sy0)
        a = max(1e-9, (x1 - x0) * (y1 - y0))
        if ix > 0 and iy > 0 and ix * iy / a >= OWN_SHARE_MIN:
            out.append(i)
    return out


ENV_BY_INK = "OMR_SLASH_OWNS_ITS_INK"
#: ROADMAP 2.373: a page stroke is the slash's ink where more than this share of its own ink lies ON the slash's line (its centreline, half its thickness either side)
ON_LINE_MIN = 0.5


def owns_by_ink() -> bool:
    """`OMR_SLASH_OWNS_ITS_INK` (ROADMAP 2.373), default ON since 2026-12-02 (an explicit 0/false/no/off/empty disables)."""
    return os.environ.get(ENV_BY_INK, "1").strip().lower() not in ("", "0", "false", "no", "off")


def own_strokes_by_ink(slash: Dict[str, Any], pm: Any, stem: int) -> List[int]:
    """ROADMAP 2.373 (flag `OMR_SLASH_OWNS_ITS_INK`): the page strokes the slash's ink owns, BY INK -- a stroke that is not the stem, not a vertical or a rule,
    that encloses no paper (a slash is a solid line: a hollow head's rim around its hole is never slash ink -- Sean's slash sheet tile 4, a half note whose
    rim `own_strokes` gave the slash because its BOX lay half inside the slash's box), and more than `ON_LINE_MIN` of whose own ink lies on the slash's
    line (the slash's tip the box test never named is its ink too -- tile 1). Never by box overlap."""
    import numpy as np
    cl, th = slash.get("centreline"), float(slash.get("thickness_px") or 0.0)
    if not (isinstance(cl, (list, tuple)) and len(cl) == 4) or th <= 0:
        return []
    x0c, y0c, x1c, y1c = (float(v) for v in cl)
    L = float(np.hypot(x1c - x0c, y1c - y0c))
    if L <= 0:
        return []
    s = float(pm.scale)
    half = th / 2.0 + 1.0 / s                         # half the slash's thickness, one map pixel of edge
    sx0, sy0, sx1, sy1 = (float(v) for v in slash["box"])
    pad = th
    out = []
    for i, st in enumerate(pm.strokes):
        if i == stem or st.kind in ("vertical", "barline"):
            continue
        bx, by, bw, bh = (float(v) for v in st.box)
        if bx > sx1 + pad or bx + bw < sx0 - pad or by > sy1 + pad or by + bh < sy0 - pad:
            continue
        if st.hole_share is not None and float(st.hole_share) > 0.0:
            continue
        m, mx, my = pm.masks[i]
        ys, xs = np.nonzero(m)
        if xs.size == 0:
            continue
        px, py = (mx + xs + 0.5) / s, (my + ys + 0.5) / s
        t = ((px - x0c) * (x1c - x0c) + (py - y0c) * (y1c - y0c)) / (L * L)
        dist = np.abs((px - x0c) * (y1c - y0c) - (py - y0c) * (x1c - x0c)) / L
        on = (dist <= half) & (t >= -half / L) & (t <= 1.0 + half / L)
        if float(on.mean()) > ON_LINE_MIN:
            out.append(i)
    return out


def claim_area(box: Sequence[float], won: Sequence[Sequence[float]]) -> List[float]:
    """ROADMAP 2.335 (under `OMR_SLASH_STEM_CORE`): the claim's rectangle `(x0, y0, x1, y1)` reaches every page stroke the slash owns. The cell settle
    gives a cell stroke to a layer claim only where the stroke lies wholly inside the rectangle, and the tracked box can stop a pixel short of the
    slash's own stroke (Litolff p6 6/1/8/11: the slash's cell stroke ends at 2476.6, the box at 2475, so the slash stayed unowned in its cell and
    a detector head box on it was written a C4 half). Never wider than the slash's own box and its own strokes. Pure."""
    a = [float(v) for v in box]
    for b in won:
        a = [min(a[0], float(b[0])), min(a[1], float(b[1])), max(a[2], float(b[2])), max(a[3], float(b[3]))]
    return a


def _detector_boxes(cells: Sequence[Any], local: Dict[int, Tuple[int, int]], detections: Dict[str, List[Any]], keep: Any) -> List[Tuple[float, float, float, float]]:
    """Every detector box of the page whose class `keep(smufl_name)` accepts, `(x, y, w, h)` page px (twins from two cells stay twins: the finder asks only where a box lies)."""
    from .record import Subject
    from .gather import _page_box
    cell_by_key = {}
    for c in cells:
        key = local.get(c.staff_index)
        if key is not None:
            cell_by_key[(c.page_index, key[0], key[1], c.measure_index)] = c
    out = []
    for ck, dets in detections.items():
        sub = Subject.from_key(ck)
        c = cell_by_key.get((sub.page, sub.system, sub.staff, sub.cell))
        if c is None:
            continue
        for d in dets:
            if not keep(str(d.smufl_name)):
                continue
            pb = _page_box(c, d)
            if pb is not None:
                out.append((float(pb[0]), float(pb[1]), float(pb[2] - pb[0]), float(pb[3] - pb[1])))
    return out


def head_boxes(pws: Any, cells: Sequence[Any], local: Dict[int, Tuple[int, int]], detections: Dict[str, List[Any]]) -> List[Tuple[float, float, float, float]]:
    """Every detector notehead box of the page, `(x, y, w, h)` page px."""
    return _detector_boxes(cells, local, detections, lambda n: n.startswith(HEAD_PREFIX))


def held_boxes(pws: Any, cells: Sequence[Any], local: Dict[int, Tuple[int, int]], detections: Dict[str, List[Any]]) -> List[Tuple[float, float, float, float]]:
    """The detector's reads of marks that stand before a slash in the reading order (module doc, `HELD_SHARE_MIN`): dynamic letters, beams, flags."""
    from .gather import _DYNAMIC_LETTER_CLASSES
    return _detector_boxes(cells, local, detections, lambda n: n in _DYNAMIC_LETTER_CLASSES or n == BEAM_CLASS or n.startswith(FLAG_PREFIX))


def gather_page_tremolo(log: Any, pws: Any, cells: Sequence[Any], local: Dict[int, Tuple[int, int]], detections: Dict[str, List[Any]], pm: Any, *,
                        file: bool = True, progress: bool = False) -> Optional[Dict[str, Any]]:
    """ROADMAP 2.276 (flag `OMR_PAGE_TREMOLO`, default ON (Sean 2026-11-09 "Land"; "0" turns it off)), STAGED GATHER. Reads the page's slashes once and files their claims (module doc). `file=False` reads only.
    Returns `(slashes, reasons)`, or None where the flag is off or there is no page map."""
    if not enabled() or pm is None or not getattr(pm, "strokes", None):
        return None
    if in_order_enabled():
        # ROADMAP 2.623 round 6 (switch `OMR_SLASH_READ_IN_ORDER_BY_INK`, LANDED ON 2026-12-23, default ON): read in his order -- this call stands AFTER the head claim, the accidental
        # ink and the beam ink (`claim_order.TREMOLO_ORDER_WITH`) -- by the claimed INK of earlier READ claims; no detector box is consulted
        from . import slash_in_order as _SIO
        return _SIO.gather_in_order(log, pws, pm, file=file, progress=progress)
    import numpy as np
    from . import record as R
    from .record import Q, READERS
    from .gather import FRAME_PAGE
    t0 = time.time()
    p = int(getattr(pws.page, "page_index", 0))
    sub = R.page(p)
    ink = pm.assembly.canvas == 0
    sp = float(pm.sp)
    thick = [float(getattr(s, "median_line_thickness_px", 0) or 0) for s in pws.staves]
    line_px = float(np.median([t for t in thick if t > 0])) if any(t > 0 for t in thick) else 0.0
    stems = stems_of(pm.strokes)
    heads = head_boxes(pws, cells, local, detections)
    held = held_boxes(pws, cells, local, detections)
    _binary = getattr(pws.page, "binary", None) if no_paper_enabled() else None   # a page with no printed raster (a test stub) gets no paper test
    printed = (_binary == 0) if _binary is not None else None          # ROADMAP 2.389 r3: the page with its staff lines, for the paper test only
    res = read_page(ink, stems, heads, sp, line_px, held, printed)
    boxes = [(float(s.box[0]), float(s.box[1]), float(s.box[0] + s.box[2]), float(s.box[1] + s.box[3])) for s in pm.strokes]
    kinds = [s.kind for s in pm.strokes]
    seconds = round(time.time() - t0, 2)
    if not file:
        return res
    slashes, reasons = res
    for s in slashes:
        won = own_strokes_by_ink(s, pm, s["stem"]) if owns_by_ink() else own_strokes(s, boxes, kinds, s["stem"])   # ROADMAP 2.373
        area = claim_area(s["box"], [boxes[i] for i in won]) if stem_core_enabled() else [float(v) for v in s["box"]]
        log.observe(sub, Q.CLAIMED_AREA, won, reader=READERS.CV_PAGE_TREMOLO, frame=FRAME_PAGE, owner=OWNER, unit=UNIT, standing="READ", source=SOURCE,
                    how="stem_slash", page_strokes=won, contested=[], area=[round(float(v), 1) for v in area], centreline=s.get("centreline"), stem=s["stem"],
                    stem_box=s["stem_box"], angle_deg=s.get("angle_deg"), thickness_px=s.get("thickness_px"), thickness_ratio=s.get("thickness_ratio"))
    if progress:
        ends = {"told": 0, "both": 0, "neither": 0}
        for _o, b in stems:
            t, bt = _end_blob(ink, b, sp, "top"), _end_blob(ink, b, sp, "bottom")
            ends["told" if t != bt else "both" if t else "neither"] += 1
        print("  gather page tremolo p%s: %d slashes of %d stems, %d heads known, %d earlier reads held, refusals %s, head end told/both/neither %s, %s s"
              % (p, len(slashes), len(stems), len(heads), len(held), reasons, ends, seconds))
    return res


# ═══════════════════════ ROADMAP 2.623 round 6: THE SLASH READ IN SEAN'S ORDER, FROM INK (switch `OMR_SLASH_READ_IN_ORDER_BY_INK`, LANDED ON 2026-12-23, default ON) ═══════════════════════
# The reader lives in `slash_in_order.py` (its module doc: Sean's words, the cause, the rule, ink or box for every value). Here: the switch, and step 4's head
# end told by the claimed heads (`head_end_verdict(..., heads=...)`). Switch off (0, empty, false, no, off): nothing of it runs.
IN_ORDER_ENV = "OMR_SLASH_READ_IN_ORDER_BY_INK"
def in_order_enabled() -> bool:
    """`OMR_SLASH_READ_IN_ORDER_BY_INK` (ROADMAP 2.623, landed 2026-12-23), ON: a deny-list -- unset = ON; 0, empty, false, no or off disables it."""
    return os.environ.get(IN_ORDER_ENV, "1").strip().lower() not in ("0", "", "false", "no", "off")


def head_end_by_claimed_heads(box: Sequence[float], slash_y: float, sp: float, heads: Any) -> Optional[str]:
    """ROUND 5 (step 4): the stem's head end is the end where a CLAIMED head's INK stands against the stem: "refuse" where the slash lies within
    `END_ZONE_SP` of that end or past it, "ok" where it lies on the shaft away from it; None where a claimed head stands at both ends or at neither (the
    ink-blob test then decides). The stem's ends are its stroke's box ends (box, as today). Pure."""
    x, yy, w, h = box
    H, W = heads.shape
    pad, zone, slack = int(round(END_WINDOW_SP * sp)), int(round(END_ZONE_SP * sp)), int(round(0.3 * sp))
    xa, xb = max(0, int(x) - pad), min(W, int(x + w) + pad)
    top = bool(heads[max(0, int(yy) - slack):min(H, int(yy) + zone), xa:xb].any())
    bot = bool(heads[max(0, int(yy + h) - zone):min(H, int(yy + h) + slack), xa:xb].any())
    if top == bot:
        return None
    if top:
        return "refuse" if slash_y <= yy + END_ZONE_SP * sp else "ok"
    return "refuse" if slash_y >= yy + h - END_ZONE_SP * sp else "ok"


