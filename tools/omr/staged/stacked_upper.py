"""Two heads stacked on one stem share the ink between them: the UPPER head is measured as a whole head -- ROADMAP 2.516 (STAGED GATHER).

Flag `OMR_STACKED_UPPER_SHARES_INK` (default OFF; allow-list: "1"/"true"/"yes"/"on" turns it on).

CAUSE (2.502, reproduced by 2.516 on the 2-page read of Litolff p2 + p3, current main): a head's staff position is its detector box's centre
(`gather.gather_notehead_positions`). Where two hollow half-note heads are stacked a third apart on one stem and printed touching, the box
for the UPPER head stops where the lower head's ink begins -- the lower box takes the ink the two heads share -- so the upper box centre
stands about a third of a step high on every stack (written right -0.17 steps, n 75; a step too high -0.66, n 9; the lower head +0.02;
black stacks +0.02, n 36: they are not boxed this way). Sean (2026-12-14): "Is it possible that the ink in between the two heads needs to be
shared? And because one is claiming it, the other one looks strange?"

THE RULE (round 2, as kept), as a musician would say it: two hollow heads stacked on one stem are printed touching and are ONE printed shape. The
upper head's box is cut short and sits HIGH; the head's own ink says where it is, and it can only say LOWER, by one step. Two measures of the
ink: where the head's TOP is (a head is `HEAD_HALF_HEIGHT` half-spaces from top to centre) and, where the boxes do not touch, the middle of the
whole head down to the head below (round 1). Both put the head on that step: written plain; one does: blue, both steps. NEVER across white paper
(two heads that are not one piece of ink are not read: a fifth with a bare staff line across the gap); never higher than the box; never more than
one step; never as low as the head below; never for a black head below; never over a row the line cut, the hole reader or the ink extent placed;
never outside the staff; the lower head is not moved.

ROUND 4 (Sean 2026-12-14, his seven chords): the line-rim reading is back (a line a head rests against from below is not its top; a rim standing
out over it is), under three nevers. (1) Never a head at the stem's tip: the stem's clot is not a head (`stem_tip`, `TIP_SPACES`). (2) On one side of
the stem two heads are never a second: where the new step would be a second with the head below, the chord is a step high AS A WHOLE and both heads
move down one step together (written blue, both steps carried) only if the lower head's own ink also says a step lower (`lower_ink_step`); else
nothing moves and the row says so. Never the lower alone. (3) Never a box the record has decided is not a notehead (a clef's bulb, a digit):
GATHER names the move on the row (`stacked_move_step`) and `consequences._stacked_move_undone` pitches the box at its own step where that verdict
exists. STILL WITHDRAWN: reading the upper head alone where the two are not one piece of ink (separate heads).

What this module does: only the ink question. The position, the hole and the blue guess are `gather_notehead_positions`' and
`consequences.restate_pitch`'s.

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
#: ROUND 2 (the pair read as one printed shape): a hollow head's ink is this many half-staff-spaces tall from its centre to its top (a head is
#: about 1.5 staff spaces tall). Ours, measured on Litolff p2 + p3 (stacks Sean's bars answer): 1.4-1.6 leaves every one of 39 right stacks where
#: it is and carries 7 of 9 step-high ones; 1.68 breaks 3 right ones.
HEAD_HALF_HEIGHT = 1.5
#: the vertical run (staff spaces) that is a stem, not a head: those columns are left out of the pair's ink
STEM_RUN_SPACES = 3.2
RIM_MAX_SPACES = 1.2  # ours: ...and no wider than a head (a line's edge row, beside the stem columns, is wider)
RIM_SPACES = 0.4  # ours: a head's rim standing out over a line is at least this wide (a stem's flare, beside the stem columns, is narrower)
#: ROUND 4, NEVER 1 (Sean 2026-12-14: a head at the stem's tip is the stem's clot, not a head): the upper box's centre is at most this far (staff
#: spaces) from the end of its stem that is farther from the head below. Ours, measured on Sean's 48 stacks and the whole-movement movers: real
#: movers stand 2.8 or more from the tip, stem-top clots 1.34 or less, the nearest right stack 1.4.
TIP_SPACES = 1.5
#: the stem is one run of ink with gaps of at most this many staff spaces (a worn stem is broken)
STEM_GAP_SPACES = 0.7
#: ROUND 4: a hollow head's ink reaches this many half-spaces from its centre to its bottom edge (the top's 1.5 plus the edge row; ours: measured
#: on Sean's 48 stacks, mean 0.00, sd 0.39 against his steps)
LOWER_HALF_HEIGHT = 1.75
#: the lower head's ink says "a step lower" from this many half-spaces below its box
LOWER_STEP_SHARE = 0.5
#: only this many half-spaces: the ink never moves a head by more than one step
#: the stack is HOLLOW heads: the white in the middle of the head below (its box is whole, so its middle is the head's) is at least this share
#: of that middle window. Measured on Litolff p2 + p3: 58 half-note lower heads 0.00-0.72 (98% above 0.1), 55 quarter / eighth lower heads 0.00 exactly.
#: A black stack is boxed true (upper +0.02 steps, n 36) and a stem or beam between black heads is not head ink; the rule is never for it.
LOWER_CORE_WHITE_MIN = 0.1
#: the window of the lower box that "the middle of the head" means: this share of its width and height, centred
CORE_WIDTH_SHARE = 0.5
CORE_HEIGHT_SHARE = 0.4
#: the CANDIDATE sources a guess carries
SOURCES = ("pair_ink", "box_centre")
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


def _top_of(mask: Any, rows: Any, line: Any, sub: Any, stem_cols: Any, sp: float) -> float:
    """The row (in the window) of the top of a head's ink. Where the topmost ink meets a staff or ledger line, the line has taken the head's rim and the
    head's top is either at the line's TOP (the rim stands out over the line: ink above it that is not the stem) or at its LOWER edge (the head rests
    against the line from below, nothing of it above). The ink above the line says which; the stem's flare is not a rim and a line's own edge row is
    not a rim (it is as wide as the line). ROUND 4: put back, under the three nevers."""
    import numpy as np
    top_row = int(rows.min())
    for r in range(top_row, min(top_row + 5, len(line))):
        if line[r]:
            band_top = r
            band_end = r
            while band_end + 1 < len(line) and line[band_end + 1]:
                band_end += 1
            a0 = max(0, band_top - 4)
            above = sub[a0:band_top + 1].copy()
            above[:, stem_cols] = False
            wide = above.sum(axis=1)
            rim = np.where((wide >= RIM_SPACES * sp) & (wide <= RIM_MAX_SPACES * sp))[0]
            if len(rim):
                return a0 + int(rim.min())
            return band_end + 1
    return top_row


def pair_ink_top(page_binary: Any, upper_box: Sequence[float], lower_box: Sequence[float], space_px: float) -> Dict[str, Any]:
    """ROUND 2. The pair's ink: the connected ink under the two boxes, staff and ledger lines left out (bare line runs, `head_oval._kept_rows`), the
    stem left out (a column with a run of ink longer than `STEM_RUN_SPACES`, measured well past the pair), grown to its own edges; INK decides, not the
    boxes. `{"top": page y of the pair's ink top, "bottom": ..., "joined": both heads in ONE piece of ink}`. A pair whose two heads are not one
    piece of ink (paper between them) is not a stack to read: `joined` False. Boxes are (x0, y0, x1, y1) in PAGE px; `page_binary` 0 = ink."""
    import numpy as np
    from scipy import ndimage
    from . import head_oval as HO
    out: Dict[str, Any] = {"top": None, "bottom": None, "joined": False}
    ub = [float(v) for v in upper_box]
    lb = [float(v) for v in lower_box]
    sp = float(space_px)
    H, W = page_binary.shape
    x0 = max(0, int(min(ub[0], lb[0]) - 0.4 * sp)); x1 = min(W, int(max(ub[2], lb[2]) + 0.4 * sp))
    y0 = max(0, int(min(ub[1], lb[1]) - 4 * sp)); y1 = min(H, int(max(ub[3], lb[3]) + 4 * sp))
    if x1 - x0 < 4 or y1 - y0 < 4:
        return out
    lx0 = max(0, int(x0 - 3 * sp)); lx1 = min(W, int(x1 + 3 * sp))
    line = HO._line_rows(np.asarray(page_binary[y0:y1, lx0:lx1]) == 0)
    sub = np.asarray(page_binary[y0:y1, x0:x1]) == 0
    kept = np.zeros_like(sub)
    for c in range(sub.shape[1]):
        ys = HO._kept_rows(sub[:, c], line)
        if len(ys):
            kept[ys, c] = True
    stem_cols: list = []
    for c in range(kept.shape[1]):
        run = best = 0
        for v in kept[:, c]:
            run = run + 1 if v else 0
            best = max(best, run)
        if best > STEM_RUN_SPACES * sp:
            kept[:, c] = False
            stem_cols.append(c)
    ya = max(0, int(min(ub[1], lb[1]) - 0.8 * sp) - y0)
    yb = max(0, int(max(ub[3], lb[3]) + 0.8 * sp) - y0)
    kept[:ya] = False
    kept[yb:] = False
    lab, _n = ndimage.label(kept, structure=np.ones((3, 3)))
    seeds = []
    for b in (ub, lb):
        cx = int((b[0] + b[2]) / 2) - x0
        cy = int((b[1] + b[3]) / 2) - y0
        r = max(1, int(0.5 * sp))
        win = lab[max(0, cy - r):cy + r + 1, max(0, cx - r):cx + r + 1]
        seeds.append(set(int(v) for v in np.unique(win)) - {0})
    both = seeds[0] & seeds[1]
    if not both:
        return out
    # the pair's ink: every piece the two heads' centres sit in (taking the stem out can split a head's own rim from the rest of it), joined only
    # where ONE piece touches both heads
    mask = np.isin(lab, list(seeds[0] | seeds[1]))
    rows = np.where(mask.any(axis=1))[0]
    top_row = _top_of(mask, rows, line, sub, stem_cols, sp)
    out.update(top=float(top_row + y0), bottom=float(rows.max() + y0 + 1), joined=True)
    return out


def downward_step(box_pos: float, box_centre_y: float, half_step_px: float, lower_step: int, middle_y: Any, ink_top_y: Any) -> Dict[str, Any]:
    """ROUND 2: the head's step from the pair, as a musician would say it: the box of the upper head of two stacked hollow heads is cut short at
    the top and sits HIGH; the pair's ink says where the head really is, and it can only say LOWER. Two measures of the ONE ink -- the pair's ink top
    (a head is `HEAD_HALF_HEIGHT` half-spaces from its top to its centre) and the middle of the whole head (round 1) -- and where either puts the
    head ONE step lower than the box did, the head is written there: PLAIN where both say it, BLUE (both steps carried) where one says it and
    the other does not. NEVER higher than the box, never more than one step, never as low as the head below. `{"step": new, "plain": bool,
    "ink_top_step": .., "middle_step": ..}` or `{"step": None}`."""
    a = int(round(box_pos))
    cs = None if ink_top_y is None else int(round(box_pos + (ink_top_y + HEAD_HALF_HEIGHT * half_step_px - box_centre_y) / half_step_px))
    ms = None if middle_y is None else int(round(box_pos + (middle_y - box_centre_y) / half_step_px))
    out: Dict[str, Any] = {"step": None, "ink_top_step": cs, "middle_step": ms}
    if a + 1 not in (cs, ms) or a + 1 >= int(lower_step):
        return out
    out.update(step=a + 1, plain=(cs == a + 1 and ms == a + 1))
    return out


#: refusals that end the read before any ink is measured (not a stack of two heads, the head below is black, a box that is no head)
_NO_STACK = ("no_raster", "not_stacked", "not_below", "not_head_sized", "lower_not_hollow")


def read_pair(page_binary: Any, upper_box: Sequence[float], lower_box: Sequence[float], space_px: float) -> Dict[str, Any]:
    """ROUND 2: both measures of the pair's one ink, or why not. `{"why": None|refusal, "middle": y|None (round 1), "top": y|None (the pair's ink
    top)}`. Refused: not a column of heads, the head below is not hollow, a box that is no head, and a pair that is not ONE piece of ink ('not_joined':
    paper between the heads -- a fifth, Bassoons p3 69). Boxes that touch are NOT refused here: the ink top reads them."""
    r1 = whole_head_middle(page_binary, upper_box, lower_box, space_px)
    if r1["why"] in _NO_STACK:
        return {"why": r1["why"], "middle": None, "top": None}
    pi = pair_ink_top(page_binary, upper_box, lower_box, space_px)
    if not pi["joined"]:
        return {"why": "not_joined", "middle": None, "top": None}
    return {"why": None, "middle": r1["middle"], "top": pi["top"], "middle_why": r1["why"]}


def stem_tip(page_binary: Any, upper_box: Sequence[float], lower_box: Sequence[float], space_px: float) -> Any:
    """ROUND 4, NEVER 1 (a head at the stem's tip is the stem's clot): the stem of the pair, measured on INK -- the longest vertical run of ink, gaps of
    at most `STEM_GAP_SPACES` allowed (a worn stem), through the lower head's row beside the two boxes -- and how far the UPPER box's centre stands from
    the end of it that is farther from the head below. `{"d_tip": staff spaces, "tip_y": .., "len": stem length in spaces}` or None where no stem is
    found (then nothing is refused by this never: a missing stem is not a tip)."""
    import numpy as np
    sp = float(space_px)
    ub = [float(v) for v in upper_box]
    lb = [float(v) for v in lower_box]
    B = None
    H, W = page_binary.shape
    x0 = max(0, int(min(ub[0], lb[0]) - 0.45 * sp)); x1 = min(W - 1, int(max(ub[2], lb[2]) + 0.45 * sp))
    ly = (lb[1] + lb[3]) / 2.0
    uy = (ub[1] + ub[3]) / 2.0
    ya = max(0, int(min(ub[1], lb[1]) - 6 * sp)); yb = min(H, int(max(ub[3], lb[3]) + 6 * sp))
    if x1 - x0 < 2 or yb - ya < 4:
        return None
    sub = np.asarray(page_binary[ya:yb, x0:x1 + 1]) == 0
    gap_max = int(STEM_GAP_SPACES * sp)
    best = None
    r0 = int(ly - ya)
    for c in range(sub.shape[1]):
        col = sub[:, c]
        cand = [r for r in range(max(0, r0 - int(0.6 * sp)), min(len(col), r0 + int(0.6 * sp) + 1)) if col[r]]
        if not cand:
            continue
        r = cand[len(cand) // 2]

        def walk(r, dr):
            e = r; gap = 0; k = r
            while 0 <= k + dr < len(col):
                k += dr
                if col[k]:
                    e = k; gap = 0
                else:
                    gap += 1
                    if gap > gap_max:
                        break
            return e
        a = walk(r, -1); b = walk(r, 1)
        L = (b - a + 1) / sp
        if 2.2 <= L <= 9 and (best is None or L > best[0]):
            best = (L, a, b)
    if best is None:
        return None
    L, a, b = best
    top = ya + a; bot = ya + b
    tip = top if abs(top - ly) > abs(bot - ly) else bot
    return {"d_tip": abs(tip - uy) / sp, "tip_y": float(tip), "len": float(L)}


def lower_ink_step(page_binary: Any, upper_box: Sequence[float], lower_box: Sequence[float], space_px: float, top_y: float, half_step_px: float) -> Any:
    """ROUND 4 (the pair rule): where the LOWER head's own ink says it stands, in steps (float): the bottom edge of the pair's ink is
    `LOWER_HALF_HEIGHT` half-spaces under the lower head's centre. None where the pair is not one piece of ink."""
    pi = pair_ink_top(page_binary, upper_box, lower_box, space_px)
    if not pi.get("joined"):
        return None
    return (float(pi["bottom"]) - float(top_y)) / float(half_step_px) - LOWER_HALF_HEIGHT


def lower_says_lower(lower_c: Any, lower_step: int) -> bool:
    """The lower head's own ink puts it at least `LOWER_STEP_SHARE` of a step under the step it is recorded at (and not a whole step and more past
    that: one step only)."""
    return lower_c is not None and (float(lower_c) - int(lower_step)) >= LOWER_STEP_SHARE


def decide(page_binary: Any, upper_box: Sequence[float], lower_box: Sequence[float], hs_page: float, box_pos: float, lower_step: int,
           lo: int = -1, hi: int = 9) -> Dict[str, Any]:
    """The whole reading of one stack, pure (boxes in PAGE px, `hs_page` the half step in page px, `box_pos` the upper box's own step, `lower_step` the
    step the head below is recorded at), as `gather._stacked_upper_position` uses it and the controls test it. `{"kind": ...}`:
    `none` (nothing to read, or the reading leaves the head where it is: `why` says which), `upper` (the upper head one step lower, alone: `step`, `plain`,
    `ink_top_step`, `middle_step`), `pair` (the new step would be a second with the head below: `step`, `lower_c`, `says` -- the pair moves together only
    where the lower head's own ink says a step lower, `box_step`), `refused` (`why`: at_stem_tip)."""
    r = read_pair(page_binary, upper_box, lower_box, 2.0 * hs_page)
    if r["why"] is not None:
        return {"kind": "none", "why": r["why"]}
    cy = (float(upper_box[1]) + float(upper_box[3])) / 2.0
    dn = downward_step(box_pos, cy, hs_page, int(lower_step), r["middle"], r["top"])
    new_step, box_step = dn["step"], int(round(box_pos))
    if new_step is None or not (lo <= new_step <= hi):
        return {"kind": "none", "why": "ink_does_not_say_lower"}
    tip = stem_tip(page_binary, upper_box, lower_box, 2.0 * hs_page)
    if tip is not None and tip["d_tip"] <= TIP_SPACES:
        return {"kind": "refused", "why": "at_stem_tip", "step": new_step, "tip_spaces": tip["d_tip"]}
    out = {"step": new_step, "box_step": box_step, "plain": dn["plain"], "ink_top_step": dn["ink_top_step"], "middle_step": dn["middle_step"]}
    if new_step == int(lower_step) - 1:
        top_page = cy - float(box_pos) * hs_page
        lc = lower_ink_step(page_binary, upper_box, lower_box, 2.0 * hs_page, top_page, hs_page)
        return dict(out, kind="pair", lower_c=lc, says=lower_says_lower(lc, lower_step), lower_step=int(lower_step))
    return dict(out, kind="upper")
