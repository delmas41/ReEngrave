"""Two heads stacked on one stem share the ink between them: the UPPER head is measured as a whole head -- ROADMAP 2.516 (STAGED GATHER).

Flag `OMR_STACKED_UPPER_SHARES_INK` (default OFF; allow-list: "1"/"true"/"yes"/"on" turns it on).

CAUSE (2.502, reproduced by 2.516 on the 2-page read of Litolff p2 + p3, current main): a head's staff position is its detector box's centre
(`gather.gather_notehead_positions`). Where two hollow half-note heads are stacked a third apart on one stem and printed touching, the box
for the UPPER head stops where the lower head's ink begins -- the lower box takes the ink the two heads share -- so the upper box centre
stands about a third of a step high on every stack (written right -0.17 steps, n 75; a step too high -0.66, n 9; the lower head +0.02;
black stacks +0.02, n 36: they are not boxed this way). Sean (2026-12-14): "Is it possible that the ink in between the two heads needs to be
shared? And because one is claiming it, the other one looks strange?"

THE RULE, as a musician would say it: two heads stacked on one stem, a third apart, are printed touching: the ink between them belongs to BOTH.
The upper head is measured as a whole head -- from its top down over unbroken ink to where it meets the head below -- and its place is the
middle of that whole head. NEVER across white paper (a bare staff line with paper on both sides of it is paper, not ink); never for a head that
is not stacked above a boxed head on the same stem; never where the two boxes already touch (there is no ink between them to carry the head down
over: the box's own centre stands); the lower head is not moved; a far head is not touched (the caller refuses a position outside the staff).

What this module does: only the ink question -- is there one run of head ink from the upper box down to the lower box, and where is the middle of
the upper head then. The position, the hole and the blue guess are `gather_notehead_positions`' and `consequences.restate_pitch`'s.

CONVENTION ASSUMED: a hollow head's printed height is the distance from its top to the top of the head below where the two meet; its place is
the middle of that. WHAT WOULD FALSIFY IT: Sean's bars where a moved head was right at its box centre (measured on Litolff p2 + p3: none of 75).
NOT CONFIRMED: measured on one plate; a fourth or a fifth whose heads are separated by paper is refused by the white-paper test, not by an interval.
"""
import os
from typing import Any, Dict, Sequence

ENV = "OMR_STACKED_UPPER_SHARES_INK"
#: the two boxes share at least this much of the narrower one's width: one column of heads (a second, printed side by side, shares none)
MIN_X_OVERLAP_SHARE = 0.6
#: both boxes are the size of a head (staff spaces): a box over a beam, a tie or a whole bar's width is no head to stack on
HEAD_BOX_SPACES = (0.6, 2.2)
#: every row between the two boxes holds one run of ink at least this share of the narrower head's width, a bare staff line left out: ink the
#: width of a HEAD joins them; a stem or a beam (about an eighth of a head wide) running between two heads does not. Measured on Litolff p2 + p3: the
#: 9 stacks a step high or cut by the box 0.37-0.63, right ones 0.5-1.0; a stem 0.1-0.2.
ROW_RUN_SHARE = 0.33
#: the stack is HOLLOW heads: the white in the middle of the head below (its box is whole, so its middle is the head's) is at least this share
#: of that middle window. Measured on Litolff p2 + p3: 58 half-note lower heads 0.00-0.72 (98% above 0.1), 55 quarter / eighth lower heads 0.00 exactly.
#: A black stack is boxed true (upper +0.02 steps, n 36) and a stem or beam between black heads is not head ink; the rule is never for it.
LOWER_CORE_WHITE_MIN = 0.1
#: the window of the lower box that "the middle of the head" means: this share of its width and height, centred
CORE_WIDTH_SHARE = 0.5
CORE_HEIGHT_SHARE = 0.4
#: the CANDIDATE sources a guess carries
SOURCES = ("whole_head_middle", "box_centre")
#: the pitch verdict's reason where the move is a guess (blue)
GUESS_PITCH_REASON = "position_and_clef_stacked_upper"
GUESS_REASON = "stacked_upper_whole_head"


def enabled() -> bool:
    return os.environ.get(ENV, "").strip().lower() in ("1", "true", "yes", "on")


def whole_head_middle(page_binary: Any, upper_box: Sequence[float], lower_box: Sequence[float], space_px: float) -> Dict[str, Any]:
    """`{"middle": y or None, "why": None or the refusal, "gap_px": ...}`. Boxes are (x0, y0, x1, y1) in PAGE px; `page_binary` 0 = ink (staff
    lines in); `space_px` the staff space in page px. `middle` is the page y of the middle of the upper head taken from its box's top down to the
    top of the lower head's box. Refusals: 'no_raster', 'not_stacked' (the boxes do not share a column of heads), 'not_below', 'not_head_sized', 'lower_not_hollow' (the head below is black), 'boxes_touch' (no ink
    between them to carry the head down over), 'white_between' (a row between them with no head ink: paper, a bare staff line, or only a stem)."""
    import numpy as np
    from . import head_oval as HO
    out: Dict[str, Any] = {"middle": None, "why": None}
    if page_binary is None or getattr(page_binary, "ndim", 0) != 2 or not space_px or space_px <= 0:
        out["why"] = "no_raster"
        return out
    ub = [float(v) for v in upper_box]
    lb = [float(v) for v in lower_box]
    overlap = min(ub[2], lb[2]) - max(ub[0], lb[0])
    if overlap < MIN_X_OVERLAP_SHARE * min(ub[2] - ub[0], lb[2] - lb[0]) or overlap <= 0:
        out["why"] = "not_stacked"
        return out
    if (lb[1] + lb[3]) <= (ub[1] + ub[3]):
        out["why"] = "not_below"
        return out
    lo, hi = HEAD_BOX_SPACES
    for b in (ub, lb):
        if not (lo * space_px <= b[2] - b[0] <= hi * space_px and lo * space_px <= b[3] - b[1] <= hi * space_px):
            out["why"] = "not_head_sized"
            return out
    H, W = page_binary.shape
    cw, ch = (lb[2] - lb[0]) * CORE_WIDTH_SHARE, (lb[3] - lb[1]) * CORE_HEIGHT_SHARE
    ccx, ccy = (lb[0] + lb[2]) / 2.0, (lb[1] + lb[3]) / 2.0
    core = np.asarray(page_binary[max(0, int(ccy - ch / 2)):min(H, int(ccy + ch / 2) + 1), max(0, int(ccx - cw / 2)):min(W, int(ccx + cw / 2) + 1)])
    out["lower_core_white"] = round(float((core != 0).mean()), 3) if core.size else None
    if core.size == 0 or float((core != 0).mean()) < LOWER_CORE_WHITE_MIN:
        out["why"] = "lower_not_hollow"
        return out
    gap = lb[1] - ub[3]
    out["gap_px"] = round(gap, 1)
    if gap <= 0:
        out["why"] = "boxes_touch"
        return out
    sp = float(space_px)
    # the staff and ledger lines: rows where ink covers most of a window either side of the pair (`head_oval._line_rows`); a run of ink lying
    # WHOLLY on such rows is a bare line, the paper above and below it is still paper; a line thickened by a head's rim is kept whole
    lx0 = max(0, int(round(min(ub[0], lb[0]) - HO.LINE_WINDOW_SPACES * sp)))
    lx1 = min(W, int(round(max(ub[2], lb[2]) + HO.LINE_WINDOW_SPACES * sp)))
    y0, y1 = max(0, int(ub[1])), min(H, int(lb[3]) + 1)
    if y1 - y0 < 4 or lx1 - lx0 < 4:
        out["why"] = "no_raster"
        return out
    line = HO._line_rows(np.asarray(page_binary[y0:y1, lx0:lx1]) == 0)
    cx0 = int(max(ub[0], lb[0]))
    cx1 = max(cx0 + 1, int(min(ub[2], lb[2])) + 1)
    band = np.asarray(page_binary[y0:y1, cx0:cx1]) == 0
    kept = np.zeros_like(band)
    for c in range(band.shape[1]):
        ys = HO._kept_rows(band[:, c], line)
        if len(ys):
            kept[ys, c] = True
    ra, rb = int(ub[3]) - y0, int(lb[1]) - y0
    if rb < ra or ra < 0 or rb >= kept.shape[0]:
        out["why"] = "no_raster"
        return out
    narrow = min(ub[2] - ub[0], lb[2] - lb[0])
    worst = None
    for r in range(ra, rb + 1):
        run = best = 0
        for v in kept[r]:
            run = run + 1 if v else 0
            best = max(best, run)
        worst = best if worst is None else min(worst, best)
    out["min_run_share"] = round(float(worst) / narrow, 3)
    if float(worst) < ROW_RUN_SHARE * narrow:
        out["why"] = "white_between"
        return out
    out["middle"] = (ub[1] + lb[1]) / 2.0
    return out
