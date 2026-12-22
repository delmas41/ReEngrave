"""ROADMAP 2.593 round 15 -- THE SECOND LOOK at a head that carries two steps (rides `OMR_HEAD_PLACE_FROM_INK`; `SECOND_LOOK` turns it off
for the control arm). Sean 2026-12-19: "There has to be a way to mimic what the human eye and brain does to identify these notes in the
right place ... Multiple passes on blue notes?"

THE RULE (ours, in a musician's words). A head the first look left with two steps is looked at again by two witnesses of different
sources; where both name the SAME one of its steps, that step is written first. The note stays GUESSED (blue) and carries both steps:
the second look only chooses which of its own two steps is written first. Never a step that is not one of its candidates; never a head
the first look read with one step that agrees with its box; never beyond the first space outside the five lines (there the ledger
lines decide, page-facts "The ledger lines name the owner"); never from a box's centre, edge or size (a box only says which ink is the
head's).

THE TWO WITNESSES (both measured on the page's own ink, sized from the page's own staff space and its own heads, staff lines taken at the
head's own x):
 - WHERE THE LINE ENTERS THE HEAD (source: the head's own outline). Just above and just below a line, how wide is the head's own ink?
   A head on that line is wide on both sides; a head in the space above it is wide only above, in the space below only below. Never
   where the line is not printed beside the head.
 - THE PAGE'S OWN HEADS (source: the other heads on this page). The head's ink, stems set aside, is laid over the average of this
   page's heads that the first look placed plainly (the same kind -- hollow or filled by their own ink -- and the same line-or-space),
   once at each candidate step; the step whose picture matches clearly better (by `PAGE_MARGIN`) is the witness's step.

THE NUMBERS (measured both ways on his seven sample truth pages, Litolff pp 2,4,6,8,9,10 and Brahms p4; round 15 FINDINGS):
 two-step heads with his step among the candidates: Litolff 142, Brahms 7; together the two witnesses name a step on 58 (Litolff) and 1
 (Brahms), his on 56 and 1 (the two others: one box over two printed heads a second apart, glyph/2/1/1/14/3 -- both its rows; Violin
 106, whose answer is with Sean). On EVERY head written plain that he says is right (Litolff 1810, Brahms 498) the two never both name
 another step (0). Third publisher (Mozart 40, Baerenreiter pp 0, 6, 7, 1180 plainly read heads): both against the plain read on 5, four
 of them far heads on ledger lines (now silent by the never) and one a stacked pair below the staff.

PLAIN is NOT earned (bar b): where the first look and two further witnesses of different sources agree (W0 + page heads + the
neighbour ruler) 30 Litolff two-step heads qualify, 29 his; the one against is Violin 106 (UNSETTLED), and one plain head today
(glyph/10/1/5/8/9) has all three against his answer. It would return 4 of the 32 right-by-ink notes to plain. Not built.

NEAR STEPS (`NEAR_STEPS_BLUE`): a head none of whose ink readings fits is written as today at the box's step (r12's never) and its PITCH
was written PLAIN although its ink's near steps (`head_place_ink_steps`) name two or more steps -- uncertain by our own evidence. With
this ON it is written GUESSED carrying them, the box's step first unless the second look names another of them.
"""
from typing import Any, Dict, List, Optional, Sequence, Set, Tuple

import numpy as np

SECOND_LOOK = True
NEAR_STEPS_BLUE = True
FACTS_KEY = "head_place_second_look"     # the facts, as carried on the pitch verdict's detail (the gathered row: `Q.HEAD_PLACE_SECOND_LOOK`)
PITCH_REASON = "position_and_clef_head_place_second_look"
REASON = "head_place_second_look: line entry and the page's own heads agree"
NEAR_PITCH_REASON = "position_and_clef_head_place_near_steps"
NEAR_REASON = "head_place_near_steps: no reading of the head's ink fits; its near steps carried"
SOURCE = "head_ink_second_look"

#: never beyond the first space outside the five lines (0 = top line, 8 = bottom line; steps grow downward)
STAFF_STEPS = (-1, 9)
#: line entry: the rows looked at sit this share of a space beyond the line's own half-thickness
ENTRY_OFFSET = 0.22
#: ... the head is WIDE there at this share of its own width, NARROW at or under this
ENTRY_WIDE, ENTRY_NARROW = 0.45, 0.20
#: the line is printed beside the head where a row of its band is inked over this share, 0.1-0.6 spaces out from the head
LINE_PRINTED = 0.6
#: page heads: a picture 2 spaces wide and 3 tall on a 21 x 31 grid, stems set aside; the better step wins by this correlation margin
GRID = (21, 31)
PAGE_MARGIN = 0.05
#: the head's own outline: a stem is a vertical run leaving the head by this many spaces (a head stack never does)
STEM_LEAVES = 1.5
MIN_AREA = 0.3      # an outline smaller than this (sq. spaces) is a speck, not a head


def enabled() -> bool:
    from . import head_place_ink as _hpi
    return SECOND_LOOK and _hpi.enabled()


def yof(lines: Sequence[float], p: float) -> float:
    """the y of step `p` against the five lines AT the head (beyond them, on the lines' own spacing)"""
    L = list(lines); g = (L[4] - L[0]) / 4.0
    if p <= 0:
        return L[0] + p * g / 2
    if p >= 8:
        return L[4] + (p - 8) * g / 2
    i = min(3, int(p // 2))
    return L[i] + (p - 2 * i) / 2 * (L[i + 1] - L[i])


# ---------------------------------------------------------------- GATHER side: what the ink shows (decides nothing)
def own_outline(ink: np.ndarray, box: Sequence[float], lines: Sequence[float], th: int, with_ink: bool = False) -> Optional[Dict[str, Any]]:
    """The head's own outline: the ink inside where the box says to look, the staff lines bridged only where ink stands above and below
    them (a head across a line), stems set aside, holes filled; the piece nearest where the box points. Its centre, width, height, fill
    and the stems beside it -- all from the ink. None where nothing is there. `with_ink` (2.610) also returns the piece's own inked
    pixels (`ink_yx`, page rows and columns: the printed ink of the piece, holes not filled) -- which ink is this head's."""
    from scipy import ndimage as ndi
    sp = (lines[4] - lines[0]) / 4.0
    x0, y0, x1, y1 = box
    wx0, wx1 = max(0, int(x0 - 1.5 * sp)), min(ink.shape[1], int(x1 + 1.5 * sp))
    wy0, wy1 = max(0, int(y0 - 5 * sp)), min(ink.shape[0], int(y1 + 5 * sp))
    sub = ink[wy0:wy1, wx0:wx1].copy()
    half = int(np.ceil(th / 2)) + 1
    for k in range(-9, 14):
        ly = lines[0] + k * sp
        a, b = int(round(ly - half - 1)) - wy0, int(round(ly + half + 1)) - wy0
        if a < 0 or b >= sub.shape[0]:
            continue
        sub[a + 1:b, :] = (sub[a, :] & sub[b, :])[None, :]
    uy0, uy1, ux0, ux1 = int(y0 - wy0), int(y1 - wy0), x0 - wx0, x1 - wx0
    stems_x = []
    for x in range(max(0, int(ux0 - 0.6 * sp)), min(sub.shape[1], int(ux1 + 0.6 * sp))):
        col = sub[:, x]
        if not col[max(0, uy0):uy1].any():
            continue
        edges = np.where(np.diff(np.r_[0, col.astype(np.int8), 0]) != 0)[0]
        if any(b > uy0 and a < uy1 and max(uy0 - a, b - uy1, 0) >= STEM_LEAVES * sp for a, b in zip(edges[0::2], edges[1::2])):
            stems_x.append(x)
    ns = sub.copy()
    for x in stems_x:
        ns[:, x] = False
    stems = [float(np.mean(g)) + wx0 for g in np.split(np.array(stems_x), np.where(np.diff(stems_x) > 1)[0] + 1)] if stems_x else []
    rx0, rx1 = max(0, int(ux0 - 0.3 * sp)), min(ns.shape[1], int(ux1 + 0.3 * sp))
    ry0, ry1 = max(0, int(uy0 - 0.2 * sp)), min(ns.shape[0], int(uy1 + 0.2 * sp))
    reg = np.zeros_like(ns); reg[ry0:ry1, rx0:rx1] = ns[ry0:ry1, rx0:rx1]
    lab, n = ndi.label(ndi.binary_fill_holes(reg), structure=np.ones((3, 3)))
    cx0, cy0 = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    best = None
    for i in range(1, n + 1):
        ys, xs = np.where(lab == i)
        area = len(ys) / sp ** 2
        if area < MIN_AREA:
            continue
        c = dict(cx=float(xs.mean() + wx0), cy=float((ys.max() + ys.min()) / 2 + wy0), w=(xs.max() - xs.min() + 1) / sp,
                 h=(ys.max() - ys.min() + 1) / sp, fill=float(reg[lab == i].sum() / sp ** 2 / area), stems=stems, sp=float(sp))
        d = (c["cx"] - cx0) ** 2 + (c["cy"] - cy0) ** 2
        if best is None or d < best[0]:
            if with_ink:
                iy, ix = np.where((lab == i) & reg)
                c["ink_yx"] = (iy + wy0, ix + wx0)
            best = (d, c)
    return None if best is None else best[1]


def _width_at(ink, y, x0, x1, stems, th) -> float:
    r = int(round(y))
    if not (0 <= r < ink.shape[0]):
        return 0.0
    row = ink[r, max(0, int(x0)):int(x1) + 1].copy()
    for sx in stems:
        a, b = int(sx - th - x0), int(sx + th - x0) + 1
        row[max(0, a):max(0, b)] = False
    idx = np.flatnonzero(row)
    return 0.0 if len(idx) == 0 else (idx[-1] - idx[0] + 1) / max(1.0, x1 - x0)


def line_entry(ink, head, lines, th, e: int) -> Optional[str]:
    """Where line `e` (an even step) enters the head: 'on' (the head's ink wide just above AND just below the line), 'above' / 'below'
    (wide on that side only), None (not clear, or the line not printed beside the head)."""
    sp = head["sp"]; yl = yof(lines, e); hw = head["w"] * sp
    x0, x1 = head["cx"] - hw / 2, head["cx"] + hw / 2

    def printed(side):
        xs = range(int(x0 - 0.6 * sp), int(x0 - 0.1 * sp)) if side < 0 else range(int(x1 + 0.1 * sp), int(x1 + 0.6 * sp))
        xs = [x for x in xs if 0 <= x < ink.shape[1]]
        return bool(xs) and any(ink[int(round(yl)) + dy, xs].mean() > LINE_PRINTED
                                for dy in range(-th // 2 - 1, th // 2 + 2) if 0 <= int(round(yl)) + dy < ink.shape[0])
    if not (printed(-1) or printed(1)):
        return None
    off = th / 2 + ENTRY_OFFSET * sp
    a = _width_at(ink, yl - off, x0, x1, head["stems"], th)
    b = _width_at(ink, yl + off, x0, x1, head["stems"], th)
    if a >= ENTRY_WIDE and b >= ENTRY_WIDE:
        return "on"
    if a >= ENTRY_WIDE and b <= ENTRY_NARROW:
        return "above"
    if b >= ENTRY_WIDE and a <= ENTRY_NARROW:
        return "below"
    return None


def line_entry_step(ink, head, lines, th, cands: Sequence[int]) -> Optional[int]:
    """two candidates a step apart (one a line e, one a space): the one the line's entry names, or None"""
    cs = sorted(set(int(c) for c in cands))
    ev = [c for c in cs if c % 2 == 0]
    if len(cs) != 2 or cs[1] - cs[0] != 1 or len(ev) != 1:
        return None
    e = ev[0]; o = cs[0] if cs[1] == e else cs[1]
    v = line_entry(ink, head, lines, th, e)
    if v is None:
        return None
    if v == "on":
        return e
    return o if (v == "above") == (o < e) else None


def picture(ink, head, lines, th, step: int) -> np.ndarray:
    """the head's ink on a fixed grid (2 spaces wide, 3 tall) centred on its own centre across and on `step` down; stems set aside"""
    sp = head["sp"]; yc = yof(lines, step)
    xs = head["cx"] + (np.arange(GRID[0]) - GRID[0] // 2) * (2.0 * sp / GRID[0])
    ys = yc + (np.arange(GRID[1]) - GRID[1] // 2) * (3.0 * sp / GRID[1])
    xi = np.clip(np.round(xs).astype(int), 0, ink.shape[1] - 1); yi = np.clip(np.round(ys).astype(int), 0, ink.shape[0] - 1)
    P = ink[np.ix_(yi, xi)].astype(float)
    for sx in head["stems"]:
        P[:, np.abs(xs - sx) <= th] = 0.0
    return P


def _kind(head) -> bool:
    return head["fill"] < 0.8


def page_pictures(ink, plain: Sequence[Tuple[Dict[str, Any], Sequence[float], int]], th) -> Dict[Tuple[bool, int], Tuple[np.ndarray, int]]:
    """the page's own heads the first look placed plainly, (head outline, lines at it, its one step): summed pictures by kind and
    line-or-space"""
    T: Dict[Tuple[bool, int], List[np.ndarray]] = {}
    for h, L, st in plain:
        T.setdefault((_kind(h), st % 2), []).append(picture(ink, h, L, th, st))
    return {k: (np.sum(v, axis=0), len(v)) for k, v in T.items()}


def _corr(a, b) -> float:
    a = a - a.mean(); b = b - b.mean(); n = np.sqrt((a * a).sum() * (b * b).sum())
    return 0.0 if n == 0 else float((a * b).sum() / n)


def page_heads_step(ink, head, lines, th, cands: Sequence[int], pics, own_step: Optional[int] = None) -> Optional[int]:
    """the candidate whose picture matches the page's own heads clearly better; a head among the page's pictures is taken out of its own"""
    sc = {}
    for c in sorted(set(int(c) for c in cands)):
        k = (_kind(head), c % 2)
        if k not in pics:
            return None
        tsum, n = pics[k]
        if own_step is not None and own_step % 2 == c % 2:
            tsum = tsum - picture(ink, head, lines, th, own_step); n -= 1
        if n <= 0:
            return None
        sc[c] = _corr(picture(ink, head, lines, th, c), tsum / n)
    if len(sc) < 2:
        return None
    o = sorted(sc.items(), key=lambda z: -z[1])
    return o[0][0] if o[0][1] - o[1][1] >= PAGE_MARGIN else None


def second_look(ink, head, lines, th, cands: Sequence[int], pics) -> Dict[str, Any]:
    """the facts filed on a two-step head's ink row (GATHER): each witness's step or None, and the candidates looked at"""
    cs = sorted(set(int(c) for c in cands))
    if not cs or cs[0] < STAFF_STEPS[0] or cs[-1] > STAFF_STEPS[1]:
        return {"candidates": cs, "line_entry": None, "page_heads": None, "silent": "beyond the staff: the ledger lines decide"}
    return {"candidates": cs, "line_entry": line_entry_step(ink, head, lines, th, cs),
            "page_heads": page_heads_step(ink, head, lines, th, cs, pics)}


# ---------------------------------------------------------------- ROADMAP 2.610: THE PAGE'S OWN HALF NOTES, a third witness
# Switch `OMR_BOXED_HOLLOW_HEAD_LIKE_THE_PAGES_OWN` (default ON since 2026-12-22; deny-list: unset = ON, 0/false/no/off and the empty string turn it off). OFF files nothing and
# chooses nothing: the record and the file are as without it.
#
# THE RULE (OURS; the ground is Sean, DECISIONS 2026-12-19, on the hollow-head reader: "There has to be a way to mimic what the human eye
# and brain does to identify these notes in the right place."):
#   "A half note sits where it looks like this page's own half notes: on the line where it looks like the page's half notes on a line,
#    in the space where it looks like those in a space. The box only says where to look."
# NEVER: a step that is not one of the head's own candidates; where the pictures fit at more than one of its candidates (it stays as
# today, blue with them); where another head's ink lies over this head (it stays as today); beyond the staff (the ledger lines decide --
# page-facts "The ledger lines name the owner"); a black head; plain -- the note is written GUESSED (blue) and carries its candidates,
# because `page_own_hollow_heads.ACCEPT` is a measurement on these pages. Two stacked half-boxes over one head are ONE head: one find
# answers both.
#
# WHY A THIRD WITNESS (the cause, lane 2.610 round 1): the second look chooses only where BOTH of its witnesses name one step. On the 34
# step-off heads of the full-size Litolff pages that carry candidates, they never both did: the line's entry is silent by construction on
# 22 (it speaks only on exactly two candidates a step apart, and a refused head carries three -- the box's step and both neighbours), and
# the page's-own-heads witness learns its pictures only from heads the first look placed plainly -- few half notes on a line on this plate
# -- and named another step on 8. The page's own half-note pictures (2.603) are learned from every half-note box re-centred on its ink
# and sorted line / space by the ink, not by the first look, so they can speak where the first look failed. Where they speak, they alone
# choose among the head's own candidates; the note stays blue.
#
# WHICH INK IS THIS HEAD'S (Sean 2026-11-18: "when joining things or separating things, we use the ink to distinguish or connect, not
# the boxes"): a find answers this head only where it holds this head's own printed ink (`own_outline(..., with_ink=True)`, the piece the
# box points at); another head's ink in the find -- a FILLED head (its ink as thick as the page's black heads) whose own ink the find
# covers -- silences it. A hollow head whose own ink the find covers is the same head boxed twice: one find answers both.
#
# The numbers beside the rule (staff spaces unless named; all sized from the page's own staff space and its own heads): the picture and
# the cut-off are 2.603's (`page_own_hollow_heads`); a find looked for within `PICTURE_REACH_SP` across of the head's own ink centre and
# within `page_own_hollow_heads.STEP_TOL` half-steps of the candidate's line or space; a find holds a head's ink where `OWN_INK_SHARE` of
# that head's own ink lies inside the find (`page_own_hollow_heads.HEAD_W_SP` x `HEAD_H_SP` round it).
PAGES_OWN_ENV = "OMR_BOXED_HOLLOW_HEAD_LIKE_THE_PAGES_OWN"
PAGES_OWN_RULE = "a half note sits where it looks like this page's own half notes"
PICTURES_PITCH_REASON = "position_and_clef_half_note_sits_where_it_looks_like_the_pages_own"
PICTURES_REASON = "head_place_second_look: " + PAGES_OWN_RULE
PICTURE_REACH_SP = 0.5
OWN_INK_SHARE = 0.5
WHY_PICTURES_BEYOND = "beyond the staff: the ledger lines decide"
WHY_PICTURES_NONE = "the page's own pictures fit at none of its candidates"
WHY_PICTURES_SEVERAL = "the pictures fit at more than one of its candidates"
WHY_PICTURES_OTHER_HEAD = "another head's ink lies over this head"
WHY_PICTURES_BLACK = "a black head"
WHY_PICTURES_NOT_LEARNED = "the page's own pictures were not learned"
WHY_PICTURES_NO_INK = "no ink of its own"
WHY_PICTURES_NOT_ITS_INK = "the find does not hold this head's own ink"


def pages_own_enabled() -> bool:
    """`OMR_BOXED_HOLLOW_HEAD_LIKE_THE_PAGES_OWN` (ROADMAP 2.610), default ON since 2026-12-22; deny-list: unset = ON, 0/false/no/off and the
    empty string turn it off."""
    import os
    return os.environ.get(PAGES_OWN_ENV, "1").strip().lower() not in ("0", "", "false", "no", "off")


def _share_inside(yx: Tuple[np.ndarray, np.ndarray], fx: float, fy: float, sp: float) -> float:
    """the share of a head's own ink pixels that lie inside a find at (fx, fy) (2.603's head size round it)"""
    from . import page_own_hollow_heads as POH
    ys, xs = yx
    if len(ys) == 0:
        return 0.0
    inside = (np.abs(xs - fx) <= POH.HEAD_W_SP * sp / 2.0) & (np.abs(ys - fy) <= POH.HEAD_H_SP * sp / 2.0)
    return float(inside.mean())


def picture_finds(ink: np.ndarray, taught: Dict[str, Any], head: Dict[str, Any], lines: Sequence[float], cands: Sequence[int],
                  sp: float) -> Dict[int, Tuple[float, float, float]]:
    """GATHER, pure: for each candidate step, the page's own picture of its kind (0 line, 1 space) slid over the ink within
    `PICTURE_REACH_SP` across of the head's own ink centre and `STEP_TOL` half-steps of the step's own line or space (lines at the head's
    own x): {step: (likeness, find x, find y)}. A step whose picture the page did not learn is left out."""
    import cv2
    from . import page_own_hollow_heads as POH
    hw, hh = POH.picture_size(sp)
    half = (lines[4] - lines[0]) / 8.0
    out: Dict[int, Tuple[float, float, float]] = {}
    for c in sorted(set(int(v) for v in cands)):
        T = (taught.get("pictures") or {}).get(c % 2)
        if T is None:
            continue
        yc = yof(lines, c)
        xa, xb = head["cx"] - PICTURE_REACH_SP * sp, head["cx"] + PICTURE_REACH_SP * sp
        ya, yb = yc - POH.STEP_TOL * half, yc + POH.STEP_TOL * half
        # the window of page ink whose match positions are the find centres in [xa, xb] x [ya, yb] (TM_CCOEFF_NORMED is local: the
        # same values as the whole page's map)
        x0, y0 = int(np.floor(xa)) - hw, int(np.floor(ya)) - hh
        x1, y1 = int(np.ceil(xb)) + hw + 1, int(np.ceil(yb)) + hh + 1
        if x0 < 0 or y0 < 0 or x1 > ink.shape[1] or y1 > ink.shape[0]:
            continue
        win = ink[y0:y1, x0:x1].astype(np.float32)
        if win.shape[0] < T.shape[0] or win.shape[1] < T.shape[1]:
            continue
        sc = cv2.matchTemplate(win, T, cv2.TM_CCOEFF_NORMED)
        yy, xx = np.unravel_index(int(np.argmax(sc)), sc.shape)
        out[c] = (round(float(sc[yy, xx]), 4), float(x0 + xx + hw), float(y0 + yy + hh))
    return out


def pictures_witness(ink: np.ndarray, taught: Optional[Dict[str, Any]], head: Dict[str, Any], lines: Sequence[float],
                     cands: Sequence[int], others: Sequence[Dict[str, Any]], sp: float) -> Dict[str, Any]:
    """GATHER, pure (decides nothing): the third witness's facts for one head carrying two or more steps. `head` its own outline with
    `ink_yx`; `others` the outlines (with `ink_yx`) of the page's other heads near it. Returns `pictures` (the one candidate where the
    page's own pictures fit and the find holds this head's own ink, else None), `pictures_why` (why it is silent), `pictures_fit` and
    `pictures_likeness` (every candidate's best likeness)."""
    from . import page_own_hollow_heads as POH
    cs = sorted(set(int(c) for c in cands))
    out: Dict[str, Any] = {"pictures": None, "pictures_why": None, "pictures_fit": [], "pictures_likeness": {}}
    if not cs or cs[0] < STAFF_STEPS[0] or cs[-1] > STAFF_STEPS[1]:
        out["pictures_why"] = WHY_PICTURES_BEYOND
        return out
    if not taught or not taught.get("pictures") or taught.get("thick_cut") is None:
        out["pictures_why"] = WHY_PICTURES_NOT_LEARNED
        return out
    own = head.get("ink_yx")
    if own is None or len(own[0]) == 0:
        out["pictures_why"] = WHY_PICTURES_NO_INK
        return out
    finds = picture_finds(ink, taught, head, lines, cs, sp)
    out["pictures_likeness"] = {str(c): v[0] for c, v in finds.items()}
    fit = sorted(c for c, (s, _fx, _fy) in finds.items() if s >= POH.ACCEPT)
    out["pictures_fit"] = fit
    if not fit:
        out["pictures_why"] = WHY_PICTURES_NONE
        return out
    if len(fit) > 1:
        out["pictures_why"] = WHY_PICTURES_SEVERAL
        return out
    c = fit[0]
    _s, fx, fy = finds[c]
    # the find answers THIS head only where it holds this head's own ink
    if _share_inside(own, fx, fy, sp) < OWN_INK_SHARE:
        out["pictures_why"] = WHY_PICTURES_NOT_ITS_INK
        return out
    inkb = np.asarray(ink).astype(bool)
    if POH.thickest_ink(inkb, fx, fy, sp) >= float(taught["thick_cut"]):
        out["pictures_why"] = WHY_PICTURES_BLACK
        return out
    for o in others:
        oy = o.get("ink_yx")
        if oy is None or len(oy[0]) == 0 or _share_inside(oy, fx, fy, sp) < OWN_INK_SHARE:
            continue
        # another head's ink inside this find: a filled head is another head; a hollow head whose own ink the find covers is this
        # head boxed twice (one find answers both)
        if POH.thickest_ink(inkb, o["cx"], o["cy"], sp) >= float(taught["thick_cut"]):
            out["pictures_why"] = WHY_PICTURES_OTHER_HEAD
            return out
    out["pictures"] = c
    return out


# ---------------------------------------------------------------- ADJUDICATE side: which carried step is written first
def chosen_by(facts: Optional[Dict[str, Any]], cands: Sequence[int]) -> Tuple[Optional[int], Optional[str]]:
    """the candidate written first and who named it: (step, "two_witnesses") where the line's entry and the page's own heads both name
    it; with `OMR_BOXED_HOLLOW_HEAD_LIKE_THE_PAGES_OWN` on, (step, "pictures") where they do not and the page's own half-note pictures
    name one of its candidates (2.610); (None, None) otherwise"""
    if not facts:
        return None, None
    cs = [int(c) for c in cands]
    if not cs or min(cs) < STAFF_STEPS[0] or max(cs) > STAFF_STEPS[1]:
        return None, None
    a, b = facts.get("line_entry"), facts.get("page_heads")
    if a is not None and b is not None and a == b and int(a) in cs:
        return int(a), "two_witnesses"
    if pages_own_enabled():
        p = facts.get("pictures")
        if p is not None and int(p) in cs:
            return int(p), "pictures"
    return None, None


def chosen(facts: Optional[Dict[str, Any]], cands: Sequence[int]) -> Optional[int]:
    """the candidate written first (`chosen_by`), or None (disagree, silent, or not a candidate)"""
    return chosen_by(facts, cands)[0]


def order(cands: Sequence[int], facts: Optional[Dict[str, Any]]) -> Tuple[List[int], Optional[int]]:
    """the carried steps with the one both witnesses name first (the rest in their order); (cands, None) where they do not agree"""
    cs = [int(c) for c in cands]
    c = chosen(facts, cs)
    if c is None:
        return cs, None
    return [c] + [x for x in cs if x != c], c


def near_steps(detail: Dict[str, Any], rounded: int) -> Optional[List[int]]:
    """`NEAR_STEPS_BLUE`: a head written as today (no reading of its ink fits) whose ink's near steps name two or more steps -- the box's
    step (today's) first, then the others; None otherwise"""
    if not NEAR_STEPS_BLUE or not detail.get("head_place_refused") or detail.get("head_place_candidates"):
        return None
    st = [int(v) for v in (detail.get("head_place_ink_steps") or ())]
    if len(set(st)) < 2 or int(rounded) not in st:
        return None
    out = [int(rounded)]
    for v in st:
        if v not in out:
            out.append(v)
    return out


# ---------------------------------------------------------------- GATHER side: the page's facts, filed where the page is read (round 16)
# Round 15's replay script (r15b/facts.py) computed these on the saved records; round 16 moved that code here so the page read and the
# replay run ONE implementation. `gather.gather_head_place_second_look` is its stage: on the page-wide pass after every head of the page
# has its ink place (both passes of `gather_notehead_positions`), it files one `Q.HEAD_PLACE_SECOND_LOOK` row per two-step head.

def page_lines_at(ink: np.ndarray, cx: float, cy: float, sp: float, min_match: int = 4) -> Optional[np.ndarray]:
    """The five staff lines at x, from the page's own ink: rows inked across a third of a 16-space strip, grouped into thin lines; the
    staff nearest the head that has at least `min_match` of its five lines found on one regular grid (a missing line is put on the grid).
    (Probe S `ovals.local_lines`, the code round 15's facts were measured with.)"""
    W = int(8 * sp); x0 = max(0, int(cx - W)); x1 = min(ink.shape[1], int(cx + W))
    ya = max(0, int(cy - 14 * sp)); yb = min(ink.shape[0], int(cy + 14 * sp))
    rs = ink[ya:yb, x0:x1].sum(1); rows = np.where(rs >= 0.6 * (x1 - x0))[0]
    if not len(rows):
        return None
    groups = np.split(rows, np.where(np.diff(rows) > 1)[0] + 1)
    ctr = np.array([float(np.average(g + ya, weights=rs[g])) for g in groups if len(g) <= 0.6 * sp])
    best = None
    for i in range(len(ctr)):
        for j in range(i + 1, len(ctr)):
            d = ctr[j] - ctr[i]
            for m in (1, 2, 3, 4):
                spl = d / m
                if not (0.88 * sp <= spl <= 1.12 * sp):
                    continue
                for a in range(0, 5 - m):
                    y0 = ctr[i] - a * spl; grid = y0 + spl * np.arange(5)
                    got = [(np.abs(ctr - g).min() < 0.2 * spl) for g in grid]
                    if sum(got) < min_match:
                        continue
                    mean = grid.mean(); score = abs(mean - cy) + 2.0 * spl * (5 - sum(got))
                    if best is None or score < best[0]:
                        best = (score, grid, got)
    if best is None:
        return None
    _, grid, got = best
    mt = [ctr[np.abs(ctr - g).argmin()] for g in grid]
    return np.array([mt[k] if got[k] else grid[k] for k in range(5)])


def candidates_of(d: Dict[str, Any]) -> Optional[List[int]]:
    """the steps a head's ink row carries (two readings fit, or written as today with two or more near steps); None for a one-step head"""
    hc = d.get("head_place_candidates")
    if hc and len(set(hc)) >= 2:
        return sorted(set(int(v) for v in hc))
    if d.get("head_place_refused") and not hc and len(set(d.get("head_place_ink_steps") or ())) >= 2:
        return sorted(set(int(v) for v in d["head_place_ink_steps"]))
    return None


def plain_step_of(d: Dict[str, Any]) -> Optional[int]:
    """the one step the first look read from the head's ink, agreeing with its box (a plainly placed head); None otherwise"""
    if "head_place_from_ink" not in d or "head_place_box_disagrees" in d or d.get("head_place_candidates"):
        return None
    return int(d["head_place_from_ink"])


def page_facts(ink: np.ndarray, heads: Sequence[Tuple[str, Sequence[float], Optional[float], Dict[str, Any]]], th: int,
               sp: float, pages_own: Optional[Dict[str, Any]] = None) -> Dict[str, Dict[str, Any]]:
    """The second look's facts for every two-step head of ONE page. `heads`: (subject key, page box, the mean y of its staff's lines or
    None, its ink-place row's detail) for every head with an ink place; `th` the page's line thickness and `sp` its staff space (both the
    page's own). The plainly placed heads make the page's pictures; each two-step head is looked at by both witnesses. Decides nothing.
    `pages_own` (2.610, only with `OMR_BOXED_HOLLOW_HEAD_LIKE_THE_PAGES_OWN` on): {"taught": 2.603's `learn_page` result for this page,
    "sp": the staff space it was learned at} -- each two-step head is also looked at by the page's own half-note pictures
    (`pictures_witness`); None files exactly what it filed before."""
    outl: Dict[str, Optional[Dict[str, Any]]] = {}
    with_ink = pages_own is not None

    def outline(key, bb, sy):
        if key in outl:
            return outl[key]
        cx, cy = (bb[0] + bb[2]) / 2, (bb[1] + bb[3]) / 2
        L = page_lines_at(ink, cx, sy if sy is not None else cy, sp)
        h = None
        if L is not None:
            h = own_outline(ink, bb, [float(v) for v in L], th, with_ink=with_ink)
            if h is not None:
                h["L"] = [float(v) for v in L]
        outl[key] = h
        return h
    plain = []
    for key, bb, sy, d in heads:
        st = plain_step_of(d)
        if st is None:
            continue
        h = outline(key, bb, sy)
        if h is not None:
            plain.append((h, h["L"], st))
    pics = page_pictures(ink, plain, th)
    out: Dict[str, Dict[str, Any]] = {}
    for key, bb, sy, d in heads:
        cs = candidates_of(d)
        if not cs:
            continue
        h = outline(key, bb, sy)
        if h is None:
            out[key] = {"candidates": cs, "line_entry": None, "page_heads": None, "silent": "no outline"}
            if with_ink:
                out[key].update(pictures=None, pictures_why=WHY_PICTURES_NO_INK, pictures_fit=[], pictures_likeness={})
            continue
        out[key] = second_look(ink, h, h["L"], th, cs, pics)
        if with_ink:
            # the page's other heads near this one (the box only says where to look; which ink is whose is read in `pictures_witness`)
            near = []
            for k2, b2, s2, _d2 in heads:
                if k2 == key or abs((b2[0] + b2[2]) / 2 - h["cx"]) > 2 * sp or abs((b2[1] + b2[3]) / 2 - h["cy"]) > 2 * sp:
                    continue
                o = outline(k2, b2, s2)
                if o is not None:
                    near.append(o)
            psp = float(pages_own.get("sp") or sp)
            out[key].update(pictures_witness(ink, pages_own.get("taught"), h, h["L"], cs, near, psp))
    return out


# ---------------------------------------------------------------- 2.610 r2: one head boxed twice is written once
# THE RULE (ours, from Sean's 2.204 tiles, page-facts 2026-10-26: "a second puts heads on BOTH sides of it"): two hollow heads a step
# apart never stand stacked on one side of a stem, so two boxes this page's own half-note pictures place on ONE and the same head -- the
# same picture at the same step, found on the same ink -- are one head and one note; and a box whose every fit is a head another box
# already holds as its own (a box drawn between the two heads of a third) holds no head of its own. NEVER a second (its heads stand on
# both sides of the stem: two finds a head apart across); never a third (two finds two steps apart, each box holding its own ring);
# never where a box's own ink is not mostly inside the shared find; never a black head (no find is kept where the ink is as thick as the
# page's black heads); never where the pictures are silent or the head that stays is not written at the find's step (nothing changes).
# The step and the "same head" are read from the INK (the picture's fit on the page's own ink, at the lines at the head's x); the boxes
# only say where to look (the steps tried are the box's own step and its neighbours) and which box carries the one note.
# CAUSE (round 1 + this round's look at the record): every older "one head" decision reads the boxes -- 2.30 (box overlap + centres),
# 2.42 (`Q.STACKED_HEAD_FIT`, a box-template ink fit that counted THREE heads in E4/F4/G4 boxes over a third), 2.232/2.441 (box
# centres 0.75 sp or more apart are two heads -- a half note boxed as two halves puts its centres 0.7-1.05 sp apart), and 2.73's line
# cut, which needs both half-holes; the page claim (`page_heads.file_one_claims`) files one claim per box.
SAME_FIND_SP = 0.15
ONE_HEAD_PICTURES_REASON = "one_head_by_the_pages_own_pictures"
#: NEVER two voices on one head (Sean: page-facts 2026-11-29 "One head with two stems is one written value", DECISIONS 2026-11-19: the
#: Litolff heads written as an up event and a down event all have both stems; his Litolff tile "a unison with stems going in both
#: directions"): a head whose own ink is met by a stem going UP at its right and a stem going DOWN at its left carries two notes, and
#: its boxes are never joined. Read from the ink: a column at the head's side that is ink without a break from the head's middle for
#: at least `STEM_MIN_SP` (a stem touches its head); never from a box edge.
STEM_MIN_SP = 1.8
STEM_SIDE_IN_SP, STEM_SIDE_OUT_SP = 0.35, 0.25


def _stem_from(inkb: np.ndarray, x0: float, x1: float, fy: float, sp: float, up: bool) -> bool:
    """is there a column in [x0, x1] that is ink without a break from the head's middle (`fy`, within half a space) for STEM_MIN_SP,
    upward (`up`) or downward?"""
    H, W = inkb.shape
    need = int(round(STEM_MIN_SP * sp))
    for x in range(max(0, int(np.floor(x0))), min(W, int(np.ceil(x1)) + 1)):
        col = inkb[:, x]
        for y_start in range(int(round(fy - 0.5 * sp)), int(round(fy + 0.5 * sp)) + 1):
            ys = range(y_start, y_start - need - 1, -1) if up else range(y_start, y_start + need + 1)
            if all(0 <= y < H and col[y] for y in ys):
                return True
    return False


def stems_both_ways(ink: np.ndarray, fx: float, fy: float, sp: float) -> bool:
    """GATHER, pure: is the head found at (fx, fy) met by stem ink going up at its right AND down at its left (two voices)?"""
    from . import page_own_hollow_heads as POH
    inkb = np.asarray(ink).astype(bool)
    hw = POH.HEAD_W_SP * sp / 2.0
    up_right = _stem_from(inkb, fx + hw - STEM_SIDE_IN_SP * sp, fx + hw + STEM_SIDE_OUT_SP * sp, fy, sp, up=True)
    down_left = _stem_from(inkb, fx - hw - STEM_SIDE_OUT_SP * sp, fx - hw + STEM_SIDE_IN_SP * sp, fy, sp, up=False)
    return bool(up_right and down_left)


def picture_heads(ink: np.ndarray, taught: Optional[Dict[str, Any]], head: Dict[str, Any], lines: Sequence[float],
                  steps: Sequence[int], sp: float) -> List[List[float]]:
    """GATHER, pure: where the page's own hollow-head picture fits at one of `steps` on THIS head's ink -- [[step, find x, find y,
    likeness, share of this head's own ink inside the find, its own ink pixels inside, 1 where stems meet it both ways], ...]; a find on ink as thick as the page's black
    heads is left out (never a black head). Decides nothing."""
    from . import page_own_hollow_heads as POH
    if not taught or not taught.get("pictures") or taught.get("thick_cut") is None:
        return []
    own = head.get("ink_yx")
    if own is None or len(own[0]) == 0:
        return []
    cs = sorted({int(s) for s in steps if STAFF_STEPS[0] <= int(s) <= STAFF_STEPS[1]})
    inkb = np.asarray(ink).astype(bool)
    out: List[List[float]] = []
    for c, (s, fx, fy) in sorted(picture_finds(ink, taught, head, lines, cs, sp).items()):
        if s < POH.ACCEPT or POH.thickest_ink(inkb, fx, fy, sp) >= float(taught["thick_cut"]):
            continue
        share = _share_inside(own, fx, fy, sp)
        out.append([int(c), round(fx, 2), round(fy, 2), round(float(s), 4), round(share, 3), int(round(share * len(own[0]))),
                    int(stems_both_ways(inkb, fx, fy, sp))])
    return out


def page_picture_heads(ink: np.ndarray, heads: Sequence[Tuple[str, Sequence[float], Optional[float], Dict[str, Any]]], th: int,
                       sp: float, pages_own: Dict[str, Any], facts: Dict[str, Dict[str, Any]]) -> Dict[str, Dict[str, Any]]:
    """GATHER, pure: for every head of ONE page, the page's own hollow-head picture finds at its box's step and both neighbours (and
    at its carried steps), and `writes` -- the step the head will be written at where that is already known (the first look's plain
    step, or the step the pictures name at a two-step head), else None. {key: {"finds": [...], "writes": step|None}}; heads with no
    find are left out."""
    taught = pages_own.get("taught")
    psp = float(pages_own.get("sp") or sp)
    out: Dict[str, Dict[str, Any]] = {}
    if not taught:
        return out
    for key, bb, sy, d in heads:
        cx, cy = (bb[0] + bb[2]) / 2, (bb[1] + bb[3]) / 2
        L = page_lines_at(ink, cx, sy if sy is not None else cy, sp)
        if L is None:
            continue
        L = [float(v) for v in L]
        h = own_outline(ink, bb, L, th, with_ink=True)
        if h is None:
            continue
        half = (L[4] - L[0]) / 8.0
        s0 = int(round((cy - L[0]) / half))            # the box only says where to look
        steps = {s0 - 1, s0, s0 + 1} | set(candidates_of(d) or ())
        finds = picture_heads(ink, taught, h, L, sorted(steps), psp)
        if not finds:
            continue
        writes = plain_step_of(d)
        if writes is None and facts.get(key):
            f = facts[key]
            writes = chosen_by(f, f.get("candidates") or [])[0]      # the step the second look writes first, where it chooses
        out[key] = {"finds": finds, "writes": None if writes is None else int(writes)}
    return out


def _same_find(f: Sequence[float], g: Sequence[float], sp: float) -> bool:
    return int(f[0]) == int(g[0]) and abs(f[1] - g[1]) <= SAME_FIND_SP * sp and abs(f[2] - g[2]) <= SAME_FIND_SP * sp


def one_head(me: str, rows: Dict[str, Dict[str, Any]], sp: float, on_its_stem: Optional[Set[str]] = None) -> Optional[Dict[str, Any]]:
    """Pure: `rows` {subject key: {"finds", "writes"}} for the standing heads of one cell (this one's included); `on_its_stem` the boxes ADJUDICATE
    joined to a stem by the head's own ink (`Q.HEAD_STEM` decided), or None where not known. Returns
    {"refuse": True, "kind": "same_head"|"between_heads", "with": [keys]} where this box is not the head's one note,
    {"refuse": False, "kind": "same_head", "with": [keys]} where this box is the one note of a head boxed more than once, None otherwise.
    The note that stays is the box written at the pictures' step, and of those the one its stem was joined to: the chord, the ties and
    slurs bound to the head stay on it. NEVER where the stem was joined only to a box written at another step (moving the note off its
    stem would part a chord)."""
    mine = (rows.get(me) or {}).get("finds") or []
    if not mine or not sp:
        return None
    others = {k: v for k, v in rows.items() if k != me and (v.get("finds") or [])}
    if len(mine) == 1:
        f = mine[0]
        if f[4] < OWN_INK_SHARE:
            return None
        twins = [k for k, v in others.items() if len(v["finds"]) == 1 and v["finds"][0][4] >= OWN_INK_SHARE
                 and _same_find(f, v["finds"][0], sp)]
        if not twins:
            return None
        if any(len(rows[k]["finds"][0]) > 6 and rows[k]["finds"][0][6] for k in [me] + twins):
            return None             # never: a head met by a stem up at its right and a stem down at its left is two voices' notes
        group = sorted([me] + twins)
        at = int(f[0])
        writing = [k for k in group if rows[k].get("writes") == at]
        if not writing:
            return None             # the head that would stay is not written at the find's step: nothing changes
        stem = set(on_its_stem or ())
        if stem and any(k in stem for k in group) and not any(k in stem for k in writing):
            return None             # never: the stem stands on a box written at another step; dropping it parts the chord
        keeper = sorted(writing, key=lambda k: (k not in stem, -int(rows[k]["finds"][0][5]), k))[0]
        return {"refuse": me != keeper, "kind": "same_head", "with": [k for k in group if k != me], "keeper": keeper, "step": at}
    # a box between heads: every fit is a head another box holds as its own, and its own ink lies in them
    held = []
    for f in mine:
        # the head is held by a box written at the find's step (the never above: else the head the box stands on may be lost)
        hit = [k for k, v in others.items() if len(v["finds"]) == 1 and v["finds"][0][4] >= OWN_INK_SHARE
               and _same_find(f, v["finds"][0], sp) and v.get("writes") == int(f[0])]
        if not hit:
            return None
        held.append(hit[0])
    if len(set(held)) != len(mine) or sum(f[4] for f in mine) < OWN_INK_SHARE:
        return None
    return {"refuse": True, "kind": "between_heads", "with": sorted(set(held))}


def facts_of(rows: Sequence[Any]) -> Optional[Dict[str, Any]]:
    """ADJUDICATE: the second look's facts from the head's `Q.HEAD_PLACE_SECOND_LOOK` row (value = the candidates looked at)"""
    if not rows:
        return None
    r = rows[-1]
    return dict(r.detail or {}, candidates=[int(v) for v in (r.value or ())])
