"""ROADMAP 2.604 -- a hollow head beyond the staff, found at a stem's end, is kept when its ledger lines are PRINTED: the lines counted
from the ink at the head's own place, not from detector boxes. STAGED; GATHER files the fact (`Q.STEM_END_HEAD_LEDGER_INK`), ADJUDICATE
reads it in `notehead_precision.adjudicate_notehead_is_not_a_notehead` (the `stem_end_ink_unladdered` refusal) only with the switch ON.

THE CAUSE (Probe AB, loss-ledger FINDINGS 2026-12-20): the stem-end reader (`stem_end_heads`, 2.438) finds hollow heads the detector did
not box; ADJUDICATE then refused the far ones as `stem_end_ink_unladdered` because `_unladdered` counts only the detector's `ledgerLine`
BOXES, and where a ledger line runs through or against a hollow head the detector boxes none. A box answer about ink.

THE RULE, his words: a head outside the staff touches the outer line, touches a ledger line, or has one through it (page-facts
2026-09-29); count the printed lines outward until you reach the head (DECISIONS 2026-11-17). Ours, in the same words: a head found at
a stem's end beyond the staff is a head when the short lines it has passed are PRINTED at its own place.
NEVER (ours): a stem end with no head (a beam piece, a flag or beam end -- the head is the stem-end reader's, this reads only the lines);
another note's ledger line (the rung must cover the head's own column); a long stroke (a beam, a slur, a hairpin, the next staff's line
-- a rung is short: blank paper a little way out on both sides); the count only ADDS -- it never refuses a head today's boxes keep, and it
NEVER MOVES A HEAD'S STEP (Study AC: on the Litolff scan, 17 px to a space, "on the last line or in the space beyond" cannot be read at
the head) -- the step stays today's readers', and ADJUDICATE compares this count with the rungs THAT step needs.

WHAT IS READ FROM WHERE: the head's place -- its own trimmed ink (`ink_rim_box` / `ink_trimmed`, the stem-end reader's), the box only
where no ink was trimmed (named `head_from: box`); the staff's outer line and the local staff space -- the five lines' own ink rows at the
head's x (the staff model's rows only say where to look); each rung -- an ink row at the head's column one local space further out than
the last line or rung found (so Litolff's outward drift is followed, never assumed); the line thickness -- the measured staff's own.

THE NUMBERS beside the rule (Probe AB's dry run, NOT CONFIRMED: measurements on Litolff and Brahms, they may only ADD a head, never
refuse one, and the head is written GUESSED): the rung covers `COVER_MIN` of the head's column (+-`COLUMN_HALF_SP`); it is short when
the paper `FAR_NEAR_SP`..`FAR_FAR_SP` out on both sides holds under `FAR_INK_MAX` ink on its row; it stands within `Y_TOL_SP` of one
local space beyond the last line found. Dry run: reads 11 of the 12 lost, changes 0 of the 18 right, invents 0 (15 non-head far boxes,
136 places beside real far heads).

PURE: no log, no record, no flag read here except `enabled()`; `gather.gather_stem_end_ledger_ink` is its GATHER stage.
"""
from __future__ import annotations

import math
import os
from typing import Any, Dict, List, Optional, Sequence

import numpy as np

ENV = "OMR_STEM_END_HEAD_KEPT_BY_ITS_LEDGER_INK"
#: the head rescues whose heads this reads (all filed under `READERS.RESCUE_STEM_HEAD`, all read at a stem from the page's ink): the stem-end
#: reader, the dyad rescue (a chord's other head on a CV stem) and the chord rings. NOT `page_own_hollow_head` (2.603, found by its likeness
#: to the page's heads, not at a stem) this round.
SOURCES = ("stem_end_head", "dyad_head_rescue", "chord_head_ring")
#: the reason word ADJUDICATE files on a head kept by this fact (it is then written GUESSED, `stem_end_ink_only`)
KEPT_DETAIL = "kept_by_its_ledger_ink"

#: the staff's own line at the head's x: rows within this share of a space of the model's row are looked at, over +-`STAFF_HALF_SP`
STAFF_SEARCH_SP = 0.4
STAFF_HALF_SP = 3.0
#: a staff line's row is inked over at least this share of the window
STAFF_ROW_MIN = 0.7
#: the four spaces of the lines read at the head agree with their median within this share (else the staff is not read there)
SPACE_AGREE = 0.25
#: a rung: an ink row within this share of a space of one local space beyond the last line found
Y_TOL_SP = 0.2
#: ... inked over this share of the head's column (+-COLUMN_HALF_SP about the head's ink centre)
COLUMN_HALF_SP = 0.8
COVER_MIN = 0.75
#: ... and SHORT: the paper FAR_NEAR_SP..FAR_FAR_SP out on both sides of the head holds, on average, under this share of ink on that row
FAR_NEAR_SP = 1.6
FAR_FAR_SP = 4.0
FAR_INK_MAX = 0.3
#: rungs are never counted past this many (a head six ledger lines out is not read here)
MAX_RUNGS = 6


def enabled() -> bool:
    """`OMR_STEM_END_HEAD_KEPT_BY_ITS_LEDGER_INK`, default OFF (allow-list: 1/true/yes/on)."""
    return os.environ.get(ENV, "").strip().lower() in ("1", "true", "yes", "on")


def _row_share(ink: np.ndarray, y: int, x0: float, x1: float) -> float:
    h, w = ink.shape
    a, b = max(0, int(round(x0))), min(w, int(round(x1)))
    if y < 0 or y >= h or b <= a:
        return 0.0
    return float(ink[y, a:b].mean())


def staff_lines_at(ink: np.ndarray, x: float, model_ys: Sequence[float], space: float) -> Optional[List[float]]:
    """The five lines' own ink rows at page x `x`: for each model row, the inked rows (over `STAFF_ROW_MIN` of +-`STAFF_HALF_SP`
    spaces) within `STAFF_SEARCH_SP` of it, their middle. None where any line is not printed there (never filled in from the model)."""
    out: List[float] = []
    x0, x1 = x - STAFF_HALF_SP * space, x + STAFF_HALF_SP * space
    r = max(2, int(math.ceil(STAFF_SEARCH_SP * space)))
    for ly in model_ys:
        rows = [(y, _row_share(ink, y, x0, x1)) for y in range(int(round(ly)) - r, int(round(ly)) + r + 1)]
        best = max((s for _y, s in rows), default=0.0)
        if best < STAFF_ROW_MIN:
            return None
        hit = [y for y, s in rows if s >= max(STAFF_ROW_MIN, 0.85 * best)]
        out.append(float(np.mean(hit)))
    return out


def _run_len(ink: np.ndarray, y: int, x: float) -> int:
    """The ink run along row `y` through column `x` (gaps of one pixel bridged), in pixels."""
    h, w = ink.shape
    xi = int(round(x))
    if not (0 <= y < h and 0 <= xi < w):
        return 0
    row = ink[y]
    left = xi
    while left - 1 >= 0 and (row[left - 1] or (left - 2 >= 0 and row[left - 2])):
        left -= 1
    right = xi
    while right + 1 < w and (row[right + 1] or (right + 2 < w and row[right + 2])):
        right += 1
    return right - left + 1 if row[xi] or right > left else 0


def read(ink: np.ndarray, head: Sequence[float], model_ys: Sequence[float], space: float,
         line_thickness: Optional[float] = None) -> Dict[str, Any]:
    """The printed rungs between a head beyond its staff and the staff, counted outward from the outer line at the head's own x.

    `ink`: page raster, True = ink. `head`: the head's page box [x0, y0, x1, y1] (its own trimmed ink where there is one). `model_ys`:
    the staff model's five rows (only where to look). Returns a dict: `read` (bool), `why` when not read; else `side` (-1 above / +1
    below), `dist_sp` (head centre past the outer line, local spaces), `needed` (rungs the ink distance says lie between, the head's own
    included: floor(dist + 0.25)), `printed` (rungs found outward, stopping at the first missing or long one, never more than `needed`),
    `stopped` (why the count stopped short), `rungs` (each: y, cover, far ink, run length in spaces, `at_head`), `weakest_len_sp`,
    `space_px` (local), `edge_y`."""
    cx = (float(head[0]) + float(head[2])) / 2.0
    cy = (float(head[1]) + float(head[3])) / 2.0
    lines = staff_lines_at(ink, cx, model_ys, space)
    if lines is None:
        return {"read": False, "why": "staff_not_read_at_head"}
    gaps = [b - a for a, b in zip(lines, lines[1:])]
    sp = float(np.median(gaps)) if gaps else 0.0
    # the five lines read here are one staff: every space within a quarter of their own median, the median within 0.3 of the model's
    if (sp <= 0 or not (0.7 * space <= sp <= 1.3 * space)
            or any(abs(g - sp) > SPACE_AGREE * sp for g in gaps)):
        return {"read": False, "why": "staff_space_not_read_at_head", "space_px": round(sp, 3)}
    if cy < lines[0]:
        side, edge = -1, lines[0]
    elif cy > lines[-1]:
        side, edge = 1, lines[-1]
    else:
        return {"read": False, "why": "inside_the_staff"}
    dist = abs(cy - edge) / sp
    needed = int(math.floor(dist + 0.25))
    out: Dict[str, Any] = {"read": True, "side": side, "dist_sp": round(dist, 3), "needed": needed, "space_px": round(sp, 3),
                           "edge_y": round(edge, 2), "line_thickness_px": line_thickness, "rungs": [], "stopped": None}
    tol = max(2, int(math.ceil(max(Y_TOL_SP * sp, float(line_thickness or 0.0)))))
    last = edge
    printed = 0
    h = ink.shape[0]
    for k in range(1, min(needed, MAX_RUNGS) + 1):
        want = last + side * sp
        best_y, best_c = None, -1.0
        for y in range(int(round(want)) - tol, int(round(want)) + tol + 1):
            if not (0 <= y < h):
                continue
            c = _row_share(ink, y, cx - COLUMN_HALF_SP * sp, cx + COLUMN_HALF_SP * sp)
            if c > best_c or (c == best_c and best_y is not None and abs(y - want) < abs(best_y - want)):
                best_y, best_c = y, c
        if best_y is None or best_c < COVER_MIN:
            out["stopped"] = "no_rung_at_the_head"
            out["rungs"].append({"y": best_y, "cover": round(max(best_c, 0.0), 3)})
            break
        far = (_row_share(ink, best_y, cx - FAR_FAR_SP * sp, cx - FAR_NEAR_SP * sp)
               + _row_share(ink, best_y, cx + FAR_NEAR_SP * sp, cx + FAR_FAR_SP * sp)) / 2.0
        run = _run_len(ink, best_y, cx) / sp
        at_head = float(head[1]) <= best_y <= float(head[3])
        out["rungs"].append({"y": best_y, "cover": round(best_c, 3), "far_ink": round(far, 3), "len_sp": round(run, 3),
                             "at_head": at_head})
        if far >= FAR_INK_MAX:
            out["stopped"] = "a_long_stroke"
            break
        printed += 1
        last = float(best_y)
    out["printed"] = printed
    lens = [r["len_sp"] for r in out["rungs"][:printed] if "len_sp" in r]
    out["weakest_len_sp"] = round(min(lens), 3) if lens else None
    return out


def keeps(fact_value: Any, fact_detail: Optional[Dict[str, Any]], expected: Optional[int]) -> bool:
    """ADJUDICATE's question, pure: are the rungs the head's step needs (`expected`, `_unladdered`'s own count from today's step)
    printed at its place? Only when the ink read and counted at least that many, at least one."""
    if expected is None or expected < 1:
        return False
    try:
        printed = int(fact_value)
    except (TypeError, ValueError):
        return False
    return printed >= expected
