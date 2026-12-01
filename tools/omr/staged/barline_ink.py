"""ROADMAP 2.376 -- A CLEF THAT TOUCHES A BARLINE IS STILL A CLEF: the barline claims its ink first, the clef is read from what is left.

PATH: STAGED GATHER, page raster only (flag `OMR_BARLINE_INK_FIRST`, default OFF). Sean 2026-11-30: *"make sure to check what order we
claim ink. Barlines should be very easy to claim leaving a clef more recognizable after."*

THE CAUSE (step 0, Brahms p10 s1 staff 3): the page-wide clef reader (2.324) read the RAW page; the barline claim (2.221 m2, an area +-0.45
space round one rule) never reached it. A bass clef printed just before an end-repeat bar (clef, repeat dots, thin-thick double bar) was
boxed by the detector together with the repeat dots; the reader looks for an F clef's dots from the box's right edge, so it looked at the
repeat dots and the barline's columns and refused the clef. A box is where to look; the mark is its ink (CLAUDE §4).

WHAT A BARLINE IS ON THE PAGE, as a musician reads it: a straight upright line through the whole staff, top line to bottom line, thin or
thick, at the system's barline (`pws.barlines`, read once page-wide by the shared extractor). A DOUBLE bar is two such lines side by side
that run the same height (thin-thin, or thin-thick for a final or a repeat bar). A REPEAT bar carries two dots, one in each space either
side of the middle line, on its thin line's side (`repeat_dots.find_pair`, the 2.85 reader). This module measures, per staff, that ink:
  * the RULE: the run of columns nearest the system's x (within `NEAR_SPACES`) whose ink fills the staff's height (`RULE_FILL_MIN`, the
    2.260a column fact's own share), no wider than `RULE_MAX_WIDTH_SPACES`;
  * the SECOND RULE of a double bar: a run of such columns within `DOUBLE_GAP_SPACES` of the first, of the same height (top and bottom
    within `SAME_HEIGHT_SPACES`), seen at the same side of the column on at least half the system's staves that show the first rule (a
    double bar is printed across the system at one x; a clef stands on one staff);
  * the REPEAT DOTS beside the outer rule, as their own ink components.
NEVERS: never a C clef's bars (a second rule with a C clef's bowls beside it, `clef_pagewide.c_bars` passing, is the clef's); never a
staff line (the rows where the line runs through, ink on both sides of the rule, stay on the page); never a left-edge mark the bracket
reader read (`gather._left_edge_marks`: claimed once as `bracket`); never a column with no rule (the system's x alone takes nothing).

CONVENTION ASSUMED: a double bar is printed on every staff of its system (or its group) at one x; repeat dots stand beside the thin rule.
WHAT WOULD FALSIFY IT: a double bar printed on one staff only (its second rule would stay unclaimed: the clef reader sees it as before).
NOT CONFIRMED by Sean beyond "Barlines should be very easy to claim".

It decides nothing about any mark: it hands the clef reader a page mask (`ink_mask`) and, per staff, the pieces it measured. It files no
row of its own (the clef reader says in its rows how much barline ink it set aside); the barline's ink is not yet a claim other readers
consult (the claimed-ink gate, ROADMAP 2.373, owns that).
"""
from __future__ import annotations

import os
from typing import Any, Dict, List, Optional, Sequence, Tuple

import numpy as np

DERIVED_CHECK = False
ENV = "OMR_BARLINE_INK_FIRST"
#: the refusal of a clef-sized box whose ink, once the barline took its own, is nothing (`clef_pagewide.NOT_A_CLEF`: never a candidate)
BOX_ON_BARLINE_INK = "box_on_barline_ink"

#: a column is the rule's when its ink fills this share of the staff's height (top line to bottom line, measured at the rule); staff lines
#: alone fill ~0.1-0.15, a printed rule ~1.0, a scan's broken one ~0.8 (`barline_columns.RULE_FILL_MIN`, the same measurement)
RULE_FILL_MIN = 0.8
#: the first rule's centre stands this close to the system's x (staff spaces; the column fact's largest drift ~0.5 per staff)
NEAR_SPACES = 0.6
#: a rule is at most this wide (staff spaces; Brahms' thick rule ~0.4, a thin ~0.2)
RULE_MAX_WIDTH_SPACES = 0.8
#: a double bar's second rule starts within this of the first (edge to edge, staff spaces; Brahms p10's repeat bar 0.3)
DOUBLE_GAP_SPACES = 1.0
#: ... and runs the same height: its unbroken ink's top and bottom within this of the first rule's (staff spaces)
SAME_HEIGHT_SPACES = 0.25
#: the unbroken vertical run of a rule is measured this far past the staff each side (staff spaces): far enough to see a rule run on
#: to the next staff, not so far it meets the next system
RUN_WINDOW_SPACES = 3.0
#: a C clef's whole glyph (thick bar to the bowls' right edge) is under this wide (staff spaces; Brahms tenor 2.6 with its bowls)
C_CLEF_REACH_SPACES = 3.0
#: a repeat sign's dots stand this close to the double bar's outer rule (staff spaces, the dots' near edge; Brahms p10 0.15, p3 0.3)
REPEAT_DOT_GAP_SPACES = 0.6
#: when a box is measured on its own ink (`trim_box`), a staff line's edge rows this far from the line (staff spaces) are set aside
#: where they run across the box
LINE_EDGE_SPACES = 0.2


def enabled() -> bool:
    """`OMR_BARLINE_INK_FIRST` (ROADMAP 2.376), default OFF; 1/true/yes/on turns it on."""
    return os.environ.get(ENV, "").strip().lower() in ("1", "true", "yes", "on")


def _longest_run(col: np.ndarray) -> Tuple[int, int]:
    if not col.any():
        return 0, 0
    d = np.diff(np.concatenate(([0], col.astype(np.int8), [0])))
    starts, ends = np.flatnonzero(d == 1), np.flatnonzero(d == -1)
    i = int(np.argmax(ends - starts))
    return int(ends[i] - starts[i]), int(starts[i])


def rule_runs(ink: np.ndarray, lines: Sequence[float], sp: float, xa: float, xb: float) -> List[Dict[str, Any]]:
    """Every run of columns in [xa, xb) whose ink fills the staff's height (`RULE_FILL_MIN`), each with its unbroken vertical ink's top
    and bottom (the longest run in the column through the staff, the run's median column). Measures; decides nothing."""
    H, W = ink.shape
    top, bot = int(round(float(lines[0]))), int(round(float(lines[-1])))
    if bot - top < 3:
        return []
    a, b = max(0, int(xa)), min(W, int(np.ceil(xb)))
    if b <= a:
        return []
    fill = ink[top:bot + 1, a:b].mean(axis=0)
    is_rule = fill >= RULE_FILL_MIN
    out: List[Dict[str, Any]] = []
    x = 0
    ya, yb = max(0, int(top - RUN_WINDOW_SPACES * sp)), min(H, int(bot + RUN_WINDOW_SPACES * sp) + 1)
    while x < is_rule.size:
        if not is_rule[x]:
            x += 1
            continue
        s = x
        while x < is_rule.size and is_rule[x]:
            x += 1
        c0, c1 = a + s, a + x                          # [c0, c1)
        tops, bots = [], []
        for cx in range(c0, c1):
            n, st = _longest_run(ink[ya:yb, cx])
            tops.append(ya + st)
            bots.append(ya + st + n)
        out.append({"x0": c0, "x1": c1, "width_spaces": round((c1 - c0) / sp, 3), "top": float(np.median(tops)),
                    "bottom": float(np.median(bots)), "fill": round(float(fill[s:x].mean()), 3)})
    return out


def first_rule(runs: Sequence[Dict[str, Any]], x: float, sp: float) -> Optional[Dict[str, Any]]:
    """The rule standing at the system's x on this staff: the run nearest it whose centre is within `NEAR_SPACES`, no wider than a rule."""
    near = [r for r in runs if r["width_spaces"] <= RULE_MAX_WIDTH_SPACES and abs((r["x0"] + r["x1"]) / 2.0 - x) <= NEAR_SPACES * sp]
    return min(near, key=lambda r: abs((r["x0"] + r["x1"]) / 2.0 - x)) if near else None


def second_rule(runs: Sequence[Dict[str, Any]], first: Dict[str, Any], sp: float) -> Dict[str, Optional[Dict[str, Any]]]:
    """The run beside the first rule on each side that could be a double bar's other line: within `DOUBLE_GAP_SPACES`, no wider than a
    rule, the same height (`SAME_HEIGHT_SPACES`). {'left': run or None, 'right': run or None}. Not yet a claim: the system's other
    staves and the C clef never decide that (`staff_pieces`)."""
    got: Dict[str, Optional[Dict[str, Any]]] = {"left": None, "right": None}
    for r in runs:
        if r is first or r["width_spaces"] > RULE_MAX_WIDTH_SPACES:
            continue
        if abs(r["top"] - first["top"]) > SAME_HEIGHT_SPACES * sp or abs(r["bottom"] - first["bottom"]) > SAME_HEIGHT_SPACES * sp:
            continue
        if r["x1"] <= first["x0"] and first["x0"] - r["x1"] <= DOUBLE_GAP_SPACES * sp:
            if got["left"] is None or r["x1"] > got["left"]["x1"]:
                got["left"] = r
        elif r["x0"] >= first["x1"] and r["x0"] - first["x1"] <= DOUBLE_GAP_SPACES * sp:
            if got["right"] is None or r["x0"] < got["right"]["x0"]:
                got["right"] = r
    return got


def _is_c_clef_bar(ink: np.ndarray, lines: Sequence[float], sp: float, run: Dict[str, Any]) -> bool:
    """The never: a run standing inside a C clef -- between the left edge of its thick bar and the right edge of its bowls, a clef
    `clef_pagewide.c_bars` reads by its bar AND its bowls -- is the clef's ink (its thick bar, its thin bar, a bowl's upright edge)."""
    from . import clef_pagewide as CP
    mid = (float(run["x0"]) + float(run["x1"])) / 2.0
    for c in CP.c_bars(ink, lines, sp, float(run["x0"]) - C_CLEF_REACH_SPACES * sp, float(run["x1"]) + 0.5 * sp):
        if c.get("passed") and float(c["x0"]) - 0.15 * sp <= mid <= float(c.get("x_right", c["x1"])):
            return True
    return False


def _dot_pieces(ink: np.ndarray, lines: Sequence[float], x: float, side: str) -> List[List[int]]:
    """The repeat sign's two dots on `side` of the page column `x` (`repeat_dots.find_pair`), as their own ink components' boxes
    [x0, y0, x1, y1) in page px, or [] where no single pair is read."""
    import cv2
    from .. import repeat_dots as RD
    pair = RD.find_pair(ink.astype(np.uint8), lines, float(x), side)
    if pair is None:
        return []
    out = []
    H, W = ink.shape
    for cx, cy in pair:
        r = int(round(RD.DOT_MAX_SPACES * (float(lines[-1]) - float(lines[0])) / 4.0))
        xa, ya = max(0, int(cx) - r), max(0, int(cy) - r)
        xb, yb = min(W, int(cx) + r + 1), min(H, int(cy) + r + 1)
        win = np.ascontiguousarray(ink[ya:yb, xa:xb], dtype=np.uint8)
        n, lab, st, _c = cv2.connectedComponentsWithStats(win, connectivity=8)
        k = int(lab[int(cy) - ya, int(cx) - xa]) if 0 <= int(cy) - ya < lab.shape[0] and 0 <= int(cx) - xa < lab.shape[1] else 0
        if k == 0:
            continue
        out.append([xa + int(st[k, 0]), ya + int(st[k, 1]), xa + int(st[k, 0] + st[k, 2]), ya + int(st[k, 1] + st[k, 3])])
    return out if len(out) == 2 else []


def system_pieces(ink: np.ndarray, staves: Sequence[Tuple[int, Sequence[float], float]], x: float,
                  skip: Sequence[int] = ()) -> Dict[int, Dict[str, Any]]:
    """One system column: per staff (`staves`: (staff index, its five lines measured at the column, staff space)), the barline's ink --
    {rules: [[x0, x1, top, bottom]...], dots: [[x0, y0, x1, y1]...], refused: [why...]}. A staff in `skip` (a left-edge mark's ink, the
    bracket's) gets nothing. The double bar's second line is taken only on the side where at least half the staves that show the first
    rule show it (the system is the second witness), and never where a C clef's bowls stand beside it."""
    firsts: Dict[int, Dict[str, Any]] = {}
    seconds: Dict[int, Dict[str, Optional[Dict[str, Any]]]] = {}
    runs_of: Dict[int, List[Dict[str, Any]]] = {}
    for si, lines, sp in staves:
        if si in skip:
            continue
        runs = rule_runs(ink, lines, sp, x - (NEAR_SPACES + DOUBLE_GAP_SPACES + 2 * RULE_MAX_WIDTH_SPACES) * sp,
                         x + (NEAR_SPACES + DOUBLE_GAP_SPACES + 2 * RULE_MAX_WIDTH_SPACES) * sp)
        runs_of[si] = runs
        f = first_rule(runs, x, sp)
        if f is not None:
            firsts[si] = f
            seconds[si] = second_rule(runs, f, sp)
    n = len(firsts)
    side_ok = {s: n > 0 and 2 * sum(1 for v in seconds.values() if v[s] is not None) >= n for s in ("left", "right")}
    out: Dict[int, Dict[str, Any]] = {}
    for si, lines, sp in staves:
        if si in skip or si not in firsts:
            continue
        f = firsts[si]
        rules = [f]
        refused: List[str] = []
        for s in ("left", "right"):
            r2 = seconds[si][s]
            if r2 is None:
                continue
            if not side_ok[s]:
                refused.append(f"second_rule_{s}_not_on_the_system")
                continue
            if _is_c_clef_bar(ink, lines, sp, r2):
                refused.append(f"second_rule_{s}_is_a_c_clef_bar")
                continue
            rules.append(r2)
        lo = min(r["x0"] for r in rules)
        hi = max(r["x1"] for r in rules)
        dots: List[List[int]] = []
        if len(rules) >= 2:
            # a repeat sign's dots stand against a DOUBLE bar, close to it; dots a space or more from a single rule are a chord's
            # augmentation dots (Brahms p3 s1 staff 1, x 3526 beside the barline at 3584: a dotted half chord) -- never the barline's
            lft = _dot_pieces(ink, lines, lo, "left")
            if lft and lo - max(d[2] for d in lft) <= REPEAT_DOT_GAP_SPACES * sp:
                dots = lft
            else:
                rgt = _dot_pieces(ink, lines, hi, "right")
                if rgt and min(d[0] for d in rgt) - hi <= REPEAT_DOT_GAP_SPACES * sp:
                    dots = rgt
        out[si] = {"rules": [[int(r["x0"]), int(r["x1"]), float(r["top"]), float(r["bottom"])] for r in sorted(rules, key=lambda r: r["x0"])],
                   "dots": dots, "refused": refused, "x": float(x)}
    return out


def ink_mask(ink: np.ndarray, pieces: Sequence[Dict[str, Any]]) -> np.ndarray:
    """The page mask of the barline ink in `pieces` (`system_pieces` values): each rule's columns over its unbroken run, EXCEPT the
    rows where a staff line runs through it (ink just left AND just right of the rule: the line stays on the page), and each dot's own
    component ink."""
    H, W = ink.shape
    m = np.zeros_like(ink, dtype=bool)
    for pc in pieces:
        for x0, x1, top, bot in pc.get("rules", ()):
            y0, y1 = max(0, int(top)), min(H, int(np.ceil(bot)))
            if y1 <= y0:
                continue
            blk = ink[y0:y1, x0:x1].copy()
            lft = ink[y0:y1, max(0, x0 - 2)] if x0 - 2 >= 0 else np.zeros(y1 - y0, dtype=bool)
            rgt = ink[y0:y1, min(W - 1, x1 + 1)] if x1 + 1 < W else np.zeros(y1 - y0, dtype=bool)
            blk[lft & rgt, :] = False                 # a staff line crossing the rule stays the line's
            m[y0:y1, x0:x1] |= blk
        for x0, y0, x1, y1 in pc.get("dots", ()):
            m[y0:y1, x0:x1] |= ink[y0:y1, x0:x1]
    return m


def page_pieces(pws: Any, local: Dict[int, Tuple[int, int]], left_marks: Optional[Dict[int, List[Dict[str, Any]]]] = None
                ) -> Dict[int, List[Dict[str, Any]]]:
    """Every interior system column of the page (`pws.barlines`), per staff: {page staff index: [pieces...]}. Lines are measured at the
    column (`clef_pagewide.local_lines`, CLAUDE §5). A column standing on a left-edge mark the bracket reader read (`left_marks`, by
    system) is the bracket's ink, never the barline's (the same test as `gather.gather_barline_claim`)."""
    from . import clef_pagewide as CP
    binary = getattr(getattr(pws, "page", None), "binary", None)
    ink = CP._ink(binary)
    if ink is None:
        return {}
    by_sys: Dict[int, List[Any]] = {}
    for st in pws.staves:
        key = local.get(st.staff_index)
        if key is not None and len(getattr(st, "line_ys", ()) or ()) == 5 and float(getattr(st, "line_spacing_px", 0) or 0) > 0:
            by_sys.setdefault(key[0], []).append(st)
    out: Dict[int, List[Dict[str, Any]]] = {}
    for bl in getattr(pws, "barlines", ()) or ():
        sts = by_sys.get(bl.system_index, [])
        if not sts:
            continue
        skip = []
        for st in sts:
            for mk in (left_marks or {}).get(bl.system_index, ()):
                b = mk.get("box")
                if b and b[0] - 6 <= bl.x <= b[2] + 6 and b[1] < float(st.bottom_y) and b[3] > float(st.top_y):
                    skip.append(st.staff_index)
        staves = [(st.staff_index, CP.local_lines(ink, [float(v) for v in st.line_ys], float(st.line_spacing_px), float(bl.x)),
                   float(st.line_spacing_px)) for st in sts]
        for si, pc in system_pieces(ink, staves, float(bl.x), skip=skip).items():
            out.setdefault(si, []).append(pc)
    return out


def attach(pws: Any, local: Dict[int, Tuple[int, int]], left_marks: Optional[Dict[int, List[Dict[str, Any]]]] = None) -> None:
    """Measure the page's barline ink once, at the barline step of the page-wide pass (before every clef, key or meter reader), and keep
    it on the page: `pws.barline_ink` ({staff index: pieces}) and `pws.barline_ink_mask` (page mask). Nothing when the flag is off."""
    if not enabled():
        return
    from . import clef_pagewide as CP
    ink = CP._ink(getattr(getattr(pws, "page", None), "binary", None))
    if ink is None:
        return
    pieces = page_pieces(pws, local, left_marks)
    pws.barline_ink = pieces
    pws.barline_ink_mask = ink_mask(ink, [pc for v in pieces.values() for pc in v])


def unclaimed(ink: np.ndarray, pws: Any) -> Tuple[np.ndarray, Optional[np.ndarray]]:
    """The ink the barline has NOT claimed (`ink` with `pws.barline_ink_mask` cleared) and the mask, or (`ink`, None) where none was
    measured (the flag off)."""
    m = getattr(pws, "barline_ink_mask", None)
    if m is None or getattr(m, "shape", None) != getattr(ink, "shape", None):
        return ink, None
    return ink & ~m, m


def trim_box(box: Sequence[float], ink_left: np.ndarray, mask: Optional[np.ndarray], lines: Sequence[float], sp: float
             ) -> Tuple[List[float], int]:
    """A detector box measured on the mark's own ink: where the barline's ink stands inside the box, the box shrinks to the ink left
    in it (staff-line rows set aside), never grows. Returns (box, barline px that stood in it). An untouched box comes back as it was.
    A box that held only barline ink comes back empty-width ([x, y, x, y] with x1 <= x0)."""
    b = [float(v) for v in box]
    if mask is None:
        return b, 0
    H, W = ink_left.shape
    x0, y0, x1, y1 = max(0, int(b[0])), max(0, int(b[1])), min(W, int(np.ceil(b[2]))), min(H, int(np.ceil(b[3])))
    if x1 <= x0 or y1 <= y0:
        return b, 0
    took = int(mask[y0:y1, x0:x1].sum())
    if took == 0:
        return b, 0
    from . import clef_pagewide as CP
    half = max(1, int(round(CP.BOWL_LINE_HALF_SPACES * sp)))
    rows_at = [int(round(float(l))) - y0 for l in lines]
    sub = CP._without_lines(ink_left[y0:y1, x0:x1], rows_at, half)
    # a scanned line is thicker than the cut: its blurred edge rows go too, where they run across the box (a glyph's row does not)
    sub = CP._without_lines(sub, rows_at, max(half + 1, int(round(LINE_EDGE_SPACES * sp))), full_rows_only=True)
    cols = np.flatnonzero(sub.any(axis=0))
    rows = np.flatnonzero(sub.any(axis=1))
    if cols.size == 0 or rows.size == 0:
        return [b[0], b[1], b[0], b[1]], took
    return [float(x0 + cols[0]), float(y0 + rows[0]), float(x0 + cols[-1] + 1), float(y0 + rows[-1] + 1)], took
