"""ROADMAP 2.603 (flag `OMR_HOLLOW_HEAD_LIKE_THE_PAGES_OWN`, ON by default since 2026-12-20, deny-list) -- a hollow head the detector never boxes, read from
its own ink by its likeness to THIS PAGE'S OWN half-note heads. STAGED GATHER; decides nothing.

Sean, 2026-12-19: *"Put an opus agent on exploring ways to read the slight curve of the broken hollow noteheads."* Shown the study's
twelve tiles (`benchmarks/hollow-heads-never-boxed-2603-2026-12/answers/`): *"1-11 hollow heads 12 is an 8th note and a slur"*.

CAUSE (Study Z, `benchmarks/loss-ledger-2601-2026-12/FINDINGS.md`): on the worn Litolff plate the detector draws no head box for some
hollow heads (40 on his seven truth pages), and no later reader files a note without a box. They are mostly NOT broken; what they share is
another head on the same stem.

THE RULE (OURS, on his tiles; CONVENTION ASSUMED): a half-note head is a mark on a line or in a space that looks like this page's own
half-note heads. The picture is learned from the heads the page reads plainly (the detector's own half-note boxes at its production floor,
each re-centred on its ink), one picture for a head on a line and one for a head in a space, sized from the page's own staff space.
NEVER: inside the clef's, the key signature's or the meter's mark, or a tremolo slash's box; a time signature's numeral -- no stem touches it
and the other numeral stands above or below it (round 3, `numeral_partner`, read on the ink);
a solid block on one line with the other half of its space empty -- a half rest sitting on a line, a whole rest hanging from one (round 2,
`rims`); a flat's bowl, whose upright rises on its left and stops at its foot, nothing on its right (round 2, `flat_upright`: read on the
ink, never by the accidental's box);
on a filled head (his tile 12: an eighth note with a slur across it) -- a mark whose thickest ink is nearer this page's own black heads than
its own half-note heads; a tremolo slash across a stem; where a head box already stands (it only ADDS); off a line or a space; beyond the
staff where the ledger lines are not printed. Ink another reader claims later in GATHER (arcs, words, the header column) is met at
ADJUDICATE: a found head is ink-only (`stem_end_heads.is_ink_only`), so any claim on its ink refuses it there, and the rest is written
GUESSED (blue) -- the cut-off `ACCEPT` is a measurement on these pages, not a convention, so the rule may not write plain until another
publisher confirms it.

WHAT WOULD FALSIFY IT: Sean judging a blue head it adds as not a head; a found head at the wrong step.
NOT CONFIRMED on another publisher (Breitkopf pp 1, 4 and Mozart 40 Baerenreiter: the study's reader invented nothing there).

The numbers beside the rule (staff spaces unless named): the picture's half size `PICTURE_HALF_*`; one find per half space `PEAK_SP`; a
mark on a line or in a space within `STEP_TOL` half-steps; the acceptance cut-off `ACCEPT` (Study Z: 0.65 on Litolff's seven pages; at
0.60 three tremolo slashes got in on Mozart); a page learns a picture only from `LEARN_MIN` or more plain heads of its kind.
"""
from __future__ import annotations

import os
from typing import Any, Dict, List, Optional, Sequence, Tuple

ENV = "OMR_HOLLOW_HEAD_LIKE_THE_PAGES_OWN"
SOURCE = "page_own_hollow_head"

#: the picture: a head and a little of what stands round it, half width / half height in staff spaces (Study Z)
PICTURE_HALF_W_SP = 0.95
PICTURE_HALF_H_SP = 0.75
#: each learning head is re-centred on its ink within this reach (staff spaces): the box only says where to look
ALIGN_SP = 0.35
#: how many times the picture is re-learned with the heads re-centred on it
LEARN_ROUNDS = 3
#: a page learns a picture of a kind (line / space) only from this many plain heads of that kind or more; fewer: it reads nothing
LEARN_MIN = 4
#: the acceptance cut-off on the likeness (normalised correlation): a MEASUREMENT (Study Z, Litolff seven pages), not a convention
ACCEPT = 0.65
#: refusals below the cut-off are recorded with how close they came down to this far under it (a record of near misses, decides nothing)
NEAR_MISS_BAND = 0.10
#: one find per this much (staff spaces) -- two finds closer are one mark
PEAK_SP = 0.5
#: on a line or in a space: the head's centre within this many half-steps of one
STEP_TOL = 0.3
#: the staff's five lines are re-measured at the mark's own x, shifted by up to this much (staff spaces)
LOCAL_SHIFT_SP = 0.4
#: how far beyond the staff (staff spaces past the outer line) a mark is still looked at (ledger positions, each ledger read)
REACH_SP = 5.0
#: a head box "stands there" when the find's centre lies inside it grown by this much (staff spaces)
HEAD_BOX_GROW_SP = 0.2
#: a found head is filed with a box this size (staff spaces) round its ink centre: the box identifies; every value is read from the ink
HEAD_W_SP = 1.3
HEAD_H_SP = 1.0
#: the window (half sizes, staff spaces) in which a mark's thickest ink is measured against the page's own heads
THICK_HALF_W_SP = 0.6
THICK_HALF_H_SP = 0.45
#: a ledger line runs across the head: ink on this share of the columns within LEDGER_HALF_SP of the head's centre
LEDGER_HALF_SP = 0.75
LEDGER_COVER = 0.8
#: the marks whose box at the production floor a find may not stand in: the clef, the key signature, the meter (Study Z: the clef's
#: lower loop fooled the picture three times until these claimed first) and a tremolo slash across a stem. Round 2: NOT an accidental's
#: box any more -- a flat's bowl is refused by what a flat IS, read on the ink (`flat_upright`, `WHY_FLAT`): round 1's box refusal cost a
#: real head inside a sharp's box (Litolff p4 Clarinet bar 88). Any other mark's ink (a dynamic, an arc, a word, an accidental's claimed
#: page ink) is met at ADJUDICATE by its claim on the ink, never by its box here: lost heads stand inside an `f`'s box (Litolff p4
#: Clarinet bar 94, p8 Bassoon bar 233)
OTHER_MARK_PREFIXES = ("clef", "keyFlat", "keySharp", "keyNatural", "timeSig", "tremolo")
OTHER_MARK_FLOOR = 0.25

#: ROUND 2, THE REST NEVER (Brahms p4 Timpani bar 72: a half rest sitting on the middle line was found as a head in the space above it,
#: likeness 0.656). As a musician says it: a head fills its place from rim to rim -- ink above its middle AND below it; a half rest sits on a
#: line, a whole rest hangs from one, as a solid block that leaves the other half of the space empty. Measured, off the staff lines' own
#: rows: the share of the head's columns (`RIM_HALF_W_SP` either side of its centre) holding ink in the band above its middle and in the
#: band below (`RIM_BAND_SP`, staff spaces from the middle); a find whose emptier band holds less than `RIM_MIN` is refused `WHY_ONE_RIM`.
#: Both sides measured: the half rest 0.00 / 0.56; the 31 heads round 1 found (Litolff pp 4, 6, 10) at least 0.47 in their emptier band;
#: every half-note box of the page's own likeness on Breitkopf pp 1, 4 and Litolff pp 2, 4, 6, 10 at least 0.42 (the boxes below 0.3 are
#: clef / bracket ink the detector boxed as a half note, likeness 0.2-0.44, which the picture never takes)
RIM_HALF_W_SP = 0.45
RIM_BAND_SP = (0.12, 0.55)
RIM_MIN = 0.25
#: ROUND 2, THE FLAT NEVER, BY INK (it replaces round 1's box). As a musician says it: a flat is a bowl whose upright rises well above it on
#: its LEFT and stops at its foot, with nothing standing on its right; a head's stem runs past it -- a down-stem on its left reaches below
#: it, an up-stem stands on its right, a second's shared stem reaches its mate. Measured: the longest vertical ink run through the mark's
#: middle (+- 0.35 sp) in the columns on its left (`FLAT_SIDE_SP` out), how far it rises above the centre and falls below it, and the same on
#: its right. A find whose left upright rises at least `FLAT_RISE_MIN_SP`, falls no more than `FLAT_FOOT_MAX_SP` and whose right holds no run
#: longer than `FLAT_RIGHT_MAX_SP` either way is refused `WHY_FLAT`. Both sides measured: the 23 flats the picture took on Breitkopf p1
#: rise 1.81-2.19, fall 0.11-0.81, right at most 0.63; of the 35 heads it finds on Litolff pp 4, 6, 10 (Study Z's page setup) none passes
#: all three -- the one whose left rises 2.17 and stops (p10 x1236, a second under its mate) has its stem on its right, 4.47 up; the head
#: inside a sharp's box (p4 Clarinet bar 88) falls 2.94 on its left (the sharp's upright) and is kept. NOT MEASURED: a natural or a sharp
#: found as a head (none on either publisher's truth pages); their claimed page ink is met at ADJUDICATE.
FLAT_SIDE_SP = 0.85
FLAT_BAND_SP = 0.35
FLAT_RISE_MIN_SP = 1.5
FLAT_FOOT_MAX_SP = 1.0
FLAT_RIGHT_MAX_SP = 1.5
#: ROUND 3, THE METER NEVER, BY INK. As a musician says it: a time signature is two numerals one above the other in the staff, and no stem
#: touches them; a half-note head has its stem. A mark no stem's ink touches (`stem_run`, the longest upright beside it, under
#: `METER_STEM_MIN_SP`) with the other numeral's ink at its place two spaces above or below it inside the staff (`numeral_partner`, at least
#: `METER_PARTNER_MIN` of its columns) is the meter's ink, never a head: refused `WHY_METER`. Where the meter reader CLAIMS the numerals
#: (`gather_meter_object`, owner `meter`, filed later in GATHER) ADJUDICATE refuses an ink-only head inside the claim as it does inside any
#: claim; this never is for the meter the reader cannot know yet -- the claim is filed after it, and is missing where the column has no detector
#: witness (Brahms p1: the 9/8 at the start of the systems, the `9`'s lower bowl found twice, likeness 0.67, kept out in round 2 only because
#: the key signature's claim read four slots for three flats and reached over it). Both sides measured on the pipeline's own ink: the two
#: numerals' bowls run 1.79 sp upright, their partner (the `8`) fills the band; the 31 heads found on Litolff pp 4, 6, 10 run 3.94 sp and more
#: but one -- Oboe bar 293's F, a second on a worn, broken stem (1.46 sp) -- whose partner band at the middle line is blank (0.0). A whole note
#: has no stem either, but it has no numeral above or below it. NOT MEASURED: a stemless chord of whole notes a fourth or more apart (the
#: partner band would hold its mate): none on either publisher's truth pages.
METER_STEM_MIN_SP = 2.5
METER_PARTNER_HALF_SP = 0.5
METER_PARTNER_MIN = 0.5

#: the counted reasons a find (or a page) is refused
WHY_TOO_FEW = "too_few_plain_heads_to_learn"
WHY_NO_FILLED = "too_few_filled_heads_to_measure"
WHY_BELOW = "below_the_cut"
WHY_NOT_ON_STAFF = "on_no_staff"
WHY_OFF_STEP = "not_on_a_line_or_in_a_space"
WHY_OTHER_MARK = "inside_another_marks_box"
WHY_FILLED = "thick_as_a_filled_head"
WHY_NO_LEDGER = "beyond_the_staff_without_its_ledger_lines"
WHY_ONE_RIM = "a_solid_block_on_one_line_like_a_rest"
WHY_FLAT = "a_flats_bowl_its_upright_on_the_left"
WHY_METER = "a_time_signatures_numeral_no_stem_its_partner_above_or_below"


def enabled() -> bool:
    """`OMR_HOLLOW_HEAD_LIKE_THE_PAGES_OWN` (ROADMAP 2.603), ON by default (landed 2026-12-20): off only when 0/empty/false/no/off."""
    return os.environ.get(ENV, "1").strip().lower() not in ("", "0", "false", "no", "off")


#: ROUND 5: the attribute a found head's detection carries in GATHER (`mark_found`), so a later per-box reader tells it from a read head
FOUND_ATTR = "page_own_hollow_found"


def mark_found(d: Any) -> None:
    """ROUND 5: mark a detection as a head this module found (a candidate the ink alone read, not a read mark)."""
    setattr(d, FOUND_ATTR, True)


def is_found(d: Any) -> bool:
    """ROUND 5 (Brahms p19 bar 118: a candidate at a flat's bowl took the bowl from the flat). A found head is a CANDIDATE: it never takes,
    hides or marks ink another reader owns -- only a mark already read keeps its ink. True only for a detection `mark_found` marked."""
    return bool(getattr(d, FOUND_ATTR, False))


def is_hollow_class(name: str) -> bool:
    n = str(name)
    return n.startswith("noteheadHalf") and not n.endswith("Small")


def is_black_class(name: str) -> bool:
    n = str(name)
    return n.startswith("noteheadBlack") and not n.endswith("Small")


def _crop(ink: Any, cx: float, cy: float, hw: int, hh: int) -> Any:
    import numpy as np
    H, W = ink.shape
    x0, y0 = int(round(cx)) - hw, int(round(cy)) - hh
    out = np.zeros((2 * hh + 1, 2 * hw + 1), np.float32)
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + out.shape[1]), min(H, y0 + out.shape[0])
    if xb > xa and yb > ya:
        out[ya - y0:yb - y0, xa - x0:xb - x0] = ink[ya:yb, xa:xb]
    return out


def picture_size(sp: float) -> Tuple[int, int]:
    return int(round(PICTURE_HALF_W_SP * sp)), int(round(PICTURE_HALF_H_SP * sp))


def learn(ink: Any, centres: Sequence[Tuple[float, float]], sp: float) -> Tuple[Any, List[Tuple[float, float]]]:
    """Pure: the mean picture of the marks at `centres` (page px), each re-centred on the picture `LEARN_ROUNDS` times (the box only said
    where to look). Returns `(picture, centres re-read on the ink)`."""
    import cv2
    import numpy as np
    hw, hh = picture_size(sp)
    r = max(1, int(round(ALIGN_SP * sp)))
    cents = [(float(x), float(y)) for x, y in centres]
    T = None
    for _ in range(LEARN_ROUNDS):
        crops, new = [], []
        for cx, cy in cents:
            if T is not None:
                win = _crop(ink, cx, cy, hw + r, hh + r)
                res = cv2.matchTemplate(win, T, cv2.TM_CCOEFF_NORMED)
                _, _, _, mx = cv2.minMaxLoc(res)
                cx, cy = cx + mx[0] - r, cy + mx[1] - r
            new.append((cx, cy))
            crops.append(_crop(ink, cx, cy, hw, hh))
        cents = new
        T = np.mean(crops, axis=0).astype(np.float32)
    return T, cents


def likeness(ink: Any, T: Any, c: Tuple[float, float], sp: float) -> float:
    """Pure: the picture's likeness to the mark at `c` (the best normalised correlation within `ALIGN_SP`)."""
    import cv2
    hw, hh = picture_size(sp)
    r = max(1, int(round(ALIGN_SP * sp)))
    win = _crop(ink, c[0], c[1], hw + r, hh + r)
    return float(cv2.minMaxLoc(cv2.matchTemplate(win, T, cv2.TM_CCOEFF_NORMED))[1])


def local_lines(ink: Any, ys: Sequence[float], x: float, sp: float) -> List[float]:
    """Pure: the staff's five lines re-measured at `x` (the shift within `LOCAL_SHIFT_SP` that puts most ink under all five over x +- 2 sp):
    a scanned staff tilts, and about a pixel decides a near-boundary pitch."""
    H, W = ink.shape
    xa, xb = max(0, int(x - 2 * sp)), min(W, int(x + 2 * sp))
    if xb <= xa:
        return list(ys)
    lim = max(1, int(round(LOCAL_SHIFT_SP * sp)))
    best, bd = -1.0, 0
    for dy in range(-lim, lim + 1):
        tot = 0.0
        for y in ys:
            yy = int(round(y)) + dy
            if 0 <= yy < H:
                tot += float(ink[yy, xa:xb].mean())
        if tot > best:
            best, bd = tot, dy
    return [float(y) + bd for y in ys]


def staff_at(staves: Sequence[Dict[str, Any]], x: float, y: float, sp: float) -> Optional[Dict[str, Any]]:
    """Pure: the staff (a bar's own five lines, `x0`/`x1`/`ys` page px) whose x span holds `x` and whose middle is nearest `y`, within
    `REACH_SP` past its outer lines; of two bars of one staff holding x, the one x stands deeper inside."""
    best = None
    for s in staves:
        if not (s["x0"] <= x <= s["x1"]):
            continue
        ys = s["ys"]
        if y < ys[0] - REACH_SP * sp or y > ys[-1] + REACH_SP * sp:
            continue
        key = (abs(y - (ys[0] + ys[-1]) / 2.0), -min(x - s["x0"], s["x1"] - x))
        if best is None or key < best[0]:
            best = (key, s)
    return best[1] if best else None


def thickest_ink(ink: Any, cx: float, cy: float, sp: float) -> float:
    """Pure: the thickest ink in a head's window round (cx, cy) -- the radius of the largest round blot of ink that fits there, in staff
    spaces. A filled head is ink right through; a half note's is a rim."""
    import cv2
    import numpy as np
    hw, hh = int(round(THICK_HALF_W_SP * sp)), int(round(THICK_HALF_H_SP * sp))
    pad = max(2, int(round(0.5 * sp)))
    sub = _crop(ink, cx, cy, hw + pad, hh + pad).astype(np.uint8)
    d = cv2.distanceTransform(sub, cv2.DIST_L2, 5)
    return float(d[pad:-pad, pad:-pad].max()) / float(sp)


def rims(ink: Any, cx: float, cy: float, lines: Sequence[float], step: int, sp: float, lt: float) -> Tuple[float, float]:
    """Pure: `(above, below)` -- the share of the head's columns (`RIM_HALF_W_SP` either side of `cx`) holding ink in the band above the
    middle of its place and in the band below (`RIM_BAND_SP` from the middle), the rows within three quarters of a line's thickness of any
    staff or ledger line's height set aside. A head has a rim on both sides of its hole; a half or whole rest is a block on one side only."""
    import numpy as np
    H, W = ink.shape
    half = (lines[-1] - lines[0]) / 8.0
    y0 = lines[0] + step * half
    line_ys = [lines[0] + k * 2.0 * half for k in range(-6, 11)]
    xa, xb = max(0, int(round(cx - RIM_HALF_W_SP * sp))), min(W, int(round(cx + RIM_HALF_W_SP * sp)) + 1)
    out = []
    for a, b in ((-RIM_BAND_SP[1], -RIM_BAND_SP[0]), (RIM_BAND_SP[0], RIM_BAND_SP[1])):
        rows = [y for y in range(int(round(y0 + a * sp)), int(round(y0 + b * sp)) + 1)
                if 0 <= y < H and min(abs(y - L) for L in line_ys) > 0.75 * lt]
        if not rows or xb <= xa:
            out.append(0.0)
            continue
        out.append(round(float(np.asarray(ink[rows][:, xa:xb]).any(axis=0).mean()), 3))
    return out[0], out[1]


def upright(ink: Any, cx: float, cy: float, sp: float, side: int) -> Tuple[float, float]:
    """Pure: the longest vertical ink run through the mark's middle (+- `FLAT_BAND_SP`) in the columns on one side (`side` -1 left, +1 right,
    out to `FLAT_SIDE_SP`): `(rise above cy, fall below cy)` in staff spaces, (0, 0) where none."""
    H, W = ink.shape
    best = (0.0, 0.0)
    if side < 0:
        xs = range(max(0, int(round(cx - FLAT_SIDE_SP * sp))), min(W, int(round(cx - 0.05 * sp))))
    else:
        xs = range(max(0, int(round(cx + 0.05 * sp))), min(W, int(round(cx + FLAT_SIDE_SP * sp))))
    ya, yb = max(0, int(round(cy - FLAT_BAND_SP * sp))), min(H - 1, int(round(cy + FLAT_BAND_SP * sp)))
    for x in xs:
        col = ink[:, x]
        for y in range(ya, yb + 1):
            if col[y]:
                a = b = y
                while a > 0 and col[a - 1]:
                    a -= 1
                while b < H - 1 and col[b + 1]:
                    b += 1
                up, dn = (cy - a) / sp, (b - cy) / sp
                if up + dn > best[0] + best[1]:
                    best = (up, dn)
                break
    return round(float(best[0]), 3), round(float(best[1]), 3)


def flat_upright(ink: Any, cx: float, cy: float, sp: float) -> Dict[str, Any]:
    """Pure: what a flat is, read on the ink round a find -- `left` / `right` (rise, fall) uprights and `is_flat`: the left upright rises at
    least `FLAT_RISE_MIN_SP` and falls no more than `FLAT_FOOT_MAX_SP`, and nothing on the right runs longer than `FLAT_RIGHT_MAX_SP`."""
    L = upright(ink, cx, cy, sp, -1)
    R = upright(ink, cx, cy, sp, +1)
    flat = L[0] >= FLAT_RISE_MIN_SP and L[1] <= FLAT_FOOT_MAX_SP and max(R) <= FLAT_RIGHT_MAX_SP
    return {"left": list(L), "right": list(R), "is_flat": bool(flat),
            "margin": round(min(L[0] - FLAT_RISE_MIN_SP, FLAT_FOOT_MAX_SP - L[1], FLAT_RIGHT_MAX_SP - max(R)), 3)}


def stem_run(uprights: Dict[str, Any]) -> float:
    """Pure: the longest upright ink beside a mark (`flat_upright`'s `left` / `right` runs, rise + fall), in staff spaces: a stem touching its
    ink runs a stem's length; a numeral's own curves do not."""
    L, R = uprights.get("left") or (0.0, 0.0), uprights.get("right") or (0.0, 0.0)
    return round(max(float(L[0]) + float(L[1]), float(R[0]) + float(R[1])), 3)


def numeral_partner(ink: Any, cx: float, lines: Sequence[float], step: int, sp: float, lt: float) -> float:
    """Pure: a time signature's numerals stand one above the other, each two spaces tall, the upper on the second line and the lower on the
    fourth. The share of the mark's columns (`RIM_HALF_W_SP` either side of `cx`) that hold ink at the OTHER numeral's place -- two spaces
    below a mark in the staff's upper half, two above one in its lower half -- over a band one space tall (`METER_PARTNER_HALF_SP` either side
    of that place), the rows of any staff line set aside (as `rims`). Outside the staff: 0."""
    import numpy as np
    if not (0 <= step <= 8):
        return 0.0
    H, W = ink.shape
    half = (lines[-1] - lines[0]) / 8.0
    other = step + 4 if step <= 4 else step - 4
    y0 = lines[0] + other * half
    line_ys = [lines[0] + k * 2.0 * half for k in range(0, 5)]
    xa, xb = max(0, int(round(cx - RIM_HALF_W_SP * sp))), min(W, int(round(cx + RIM_HALF_W_SP * sp)) + 1)
    rows = [y for y in range(int(round(y0 - METER_PARTNER_HALF_SP * sp)), int(round(y0 + METER_PARTNER_HALF_SP * sp)) + 1)
            if 0 <= y < H and min(abs(y - L) for L in line_ys) > 0.75 * lt]
    if not rows or xb <= xa:
        return 0.0
    return round(float(np.asarray(ink[rows][:, xa:xb]).any(axis=0).mean()), 3)


def ledgers_printed(ink: Any, cx: float, lines: Sequence[float], step: int, sp: float, lt: float) -> Tuple[bool, List[int]]:
    """Pure: for a head beyond the staff, every ledger line between the staff and the head (and through it, on a line) printed across its
    column: ink on `LEDGER_COVER` of the columns within `LEDGER_HALF_SP` of its centre, at the ledger's height (+- half a line). Returns
    `(all printed, the ledger steps missing)`. Inside the staff, or in the space just outside it, nothing is asked."""
    import numpy as np
    H, W = ink.shape
    half = sp / 2.0
    need: List[int] = []
    if step <= -2:
        need = list(range(-2, step - 1, -2))
    elif step >= 10:
        need = list(range(10, step + 1, 2))
    missing = []
    xa, xb = max(0, int(round(cx - LEDGER_HALF_SP * sp))), min(W, int(round(cx + LEDGER_HALF_SP * sp)) + 1)
    band = max(1, int(round(lt / 2.0)) + 1)
    for L in need:
        y = lines[0] + L * half
        ya, yb = max(0, int(round(y)) - band), min(H, int(round(y)) + band + 1)
        if yb <= ya or xb <= xa:
            missing.append(L)
            continue
        cover = float(np.asarray(ink[ya:yb, xa:xb]).any(axis=0).mean())
        if cover < LEDGER_COVER:
            missing.append(L)
    return (not missing), missing


def line_thickness(ink: Any, staves: Sequence[Dict[str, Any]], sp: float) -> float:
    """Pure: the page's staff-line thickness (median vertical ink run through the lines, sampled), in px."""
    import numpy as np
    H, W = ink.shape
    runs: List[int] = []
    for s in list(staves)[:40]:
        for x in range(int(s["x0"]), int(s["x1"]), max(3, int(sp / 3))):
            for y in s["ys"]:
                y = int(round(y))
                if not (0 < y < H - 1 and 0 <= x < W) or not ink[y, x]:
                    continue
                a = b = y
                while a > 0 and ink[a - 1, x] and y - a < sp / 2:
                    a -= 1
                while b < H - 1 and ink[b + 1, x] and b - y < sp / 2:
                    b += 1
                runs.append(b - a + 1)
    return float(np.median(runs)) if runs else max(1.0, sp / 8.0)


def _peaks(score: Any, thr: float, rad: int) -> List[Tuple[int, int, float]]:
    import cv2
    import numpy as np
    k = np.ones((2 * rad + 1, 2 * rad + 1), np.uint8)
    mx = cv2.dilate(score, k)
    ys, xs = np.where((score >= thr) & (score >= mx - 1e-7))
    return [(int(x), int(y), float(score[y, x])) for y, x in zip(ys, xs)]


def _inside(box: Sequence[float], x: float, y: float, g: float = 0.0) -> bool:
    return box[0] - g <= x <= box[2] + g and box[1] - g <= y <= box[3] + g


def learn_page(ink: Any, staves: Sequence[Dict[str, Any]], plain_hollow: Sequence[Sequence[float]], plain_black: Sequence[Sequence[float]],
               sp: float) -> Dict[str, Any]:
    """Pure: what the page teaches -- `pictures` {0: on a line, 1: in a space} (a kind with fewer than `LEARN_MIN` plain heads has none),
    the counts it learned from, and the thickness cut: halfway between the thickest ink of its own half-note heads (median) and of its
    own black heads (median). `why` names a page that teaches nothing."""
    import numpy as np
    out: Dict[str, Any] = {"pictures": {}, "learned_from": {0: 0, 1: 0}, "thick_cut": None, "why": None}
    cents = [((b[0] + b[2]) / 2.0, (b[1] + b[3]) / 2.0) for b in plain_hollow]
    if len(cents) < LEARN_MIN:
        out["why"] = WHY_TOO_FEW
        return out
    _T, aligned = learn(ink, cents, sp)
    groups: Dict[int, List[Tuple[float, float]]] = {0: [], 1: []}
    for cx, cy in aligned:
        s = staff_at(staves, cx, cy, sp)
        if s is None:
            continue
        ys = local_lines(ink, s["ys"], cx, sp)
        half = (ys[-1] - ys[0]) / 8.0
        st = (cy - ys[0]) / half
        if abs(st - round(st)) <= STEP_TOL:
            groups[int(round(st)) % 2].append((cx, cy))
    for par, cs in groups.items():
        out["boxes_of_kind"] = dict(out.get("boxes_of_kind") or {}, **{str(par): len(cs)})
        if len(cs) < LEARN_MIN:
            out["learned_from"][par] = len(cs)
            continue
        # a plain head is one that looks like the page's heads: a box on something else (a flat's bowl boxed as a half note) is
        # dropped by the same likeness the reader asks of a find, and the picture learned again from the heads that are left
        T, cs2 = learn(ink, cs, sp)
        plain = [c for c in cs2 if likeness(ink, T, c, sp) >= ACCEPT]
        out["learned_from"][par] = len(plain)
        if len(plain) >= LEARN_MIN:
            out["pictures"][par] = learn(ink, plain, sp)[0]
    if not out["pictures"]:
        out["why"] = WHY_TOO_FEW
        return out
    black = [((b[0] + b[2]) / 2.0, (b[1] + b[3]) / 2.0) for b in plain_black]
    if len(black) < LEARN_MIN:
        out["why"] = WHY_NO_FILLED
        return out
    th_h = float(np.median([thickest_ink(ink, x, y, sp) for x, y in aligned]))
    th_b = float(np.median([thickest_ink(ink, x, y, sp) for x, y in black]))
    out.update(thick_hollow=th_h, thick_black=th_b, thick_cut=(th_h + th_b) / 2.0)
    return out


def read_page(ink: Any, taught: Dict[str, Any], staves: Sequence[Dict[str, Any]], heads: Sequence[Sequence[float]],
              others: Sequence[Tuple[Sequence[float], str]], sp: float, lt: Optional[float] = None,
              accept: float = ACCEPT) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    """Pure: `(found, refused)` on one page (or a real slice of one). `ink` bool/0-1 (True = ink, staff lines in); `taught` from
    `learn_page`; `staves` the bars' own five lines; `heads` every head box already filed (any reader); `others` the other marks' boxes
    `(box, class)` at the production floor. Each find: `cx`, `cy`, `score`, `step` (half-steps below the top line, read on the ink at
    its x), `staff` (the staff dict), `box` (page px, `HEAD_*_SP` round the ink centre), `thick_sp`, `nearest_head_sp`. Each refusal:
    the same with `why`. Finds where a head box already stands are not refusals (it only adds): they are counted as `refound`."""
    import cv2
    import numpy as np
    found: List[Dict[str, Any]] = []
    refused: List[Dict[str, Any]] = []
    if not taught.get("pictures") or taught.get("thick_cut") is None:
        return found, refused
    inkf = np.asarray(ink).astype(np.float32)
    if lt is None:
        lt = line_thickness(np.asarray(ink).astype(bool), staves, sp)
    inkb = np.asarray(ink).astype(bool)
    hw, hh = picture_size(sp)
    floor = accept - NEAR_MISS_BAND
    hc = np.array([((b[0] + b[2]) / 2.0, (b[1] + b[3]) / 2.0) for b in heads], float).reshape(-1, 2)
    cands: List[Dict[str, Any]] = []
    for par, T in taught["pictures"].items():
        if inkf.shape[0] < T.shape[0] or inkf.shape[1] < T.shape[1]:
            continue
        sc = cv2.matchTemplate(inkf, T, cv2.TM_CCOEFF_NORMED)
        for x, y, s in _peaks(sc, floor, max(1, int(round(PEAK_SP * sp)))):
            cands.append({"cx": float(x + hw), "cy": float(y + hh), "score": round(s, 4), "picture": int(par)})
    cands.sort(key=lambda c: -c["score"])
    kept: List[Dict[str, Any]] = []
    off_step: List[Dict[str, Any]] = []
    for c in cands:
        cx, cy = c["cx"], c["cy"]
        if any(_inside(b, cx, cy, HEAD_BOX_GROW_SP * sp) for b in heads):
            continue                                       # a head box stands there: not this reader's (it only adds)
        if any(abs(cx - k["cx"]) <= 1.2 * PEAK_SP * sp and abs(cy - k["cy"]) <= 0.8 * PEAK_SP * sp for k in kept):
            continue                                       # the same mark found by the other picture
        c["nearest_head_sp"] = (round(float(np.hypot(hc[:, 0] - cx, hc[:, 1] - cy).min()) / sp, 3) if len(hc) else None)
        s = staff_at(staves, cx, cy, sp)
        if s is None:
            if c["score"] >= accept:
                refused.append(dict(c, why=WHY_NOT_ON_STAFF))
            continue
        ys = local_lines(inkb, s["ys"], cx, sp)
        half = (ys[-1] - ys[0]) / 8.0
        st = (cy - ys[0]) / half
        c.update(staff=s, step_float=round(st, 3), step=int(round(st)), lines=ys)
        if abs(st - round(st)) > STEP_TOL or int(round(st)) % 2 != c["picture"]:
            if c["score"] >= accept:
                off_step.append(dict(c, why=WHY_OFF_STEP))   # kept back: the other picture may find the same mark on its own kind
            continue
        kept.append(c)
        if c["score"] < accept:
            refused.append(dict(c, why=WHY_BELOW, margin=round(c["score"] - accept, 4)))
            continue
        hit = next((n for b, n in others if _inside(b, cx, cy)), None)
        if hit is not None:
            refused.append(dict(c, why=WHY_OTHER_MARK, other=str(hit)))
            continue
        th = thickest_ink(inkb, cx, cy, sp)
        c["thick_sp"] = round(th, 3)
        if th >= taught["thick_cut"]:
            refused.append(dict(c, why=WHY_FILLED, margin=round(taught["thick_cut"] - th, 4)))
            continue
        rim = rims(inkb, cx, cy, ys, int(round(st)), sp, lt)
        c["rims"] = list(rim)
        if min(rim) < RIM_MIN:
            refused.append(dict(c, why=WHY_ONE_RIM, margin=round(min(rim) - RIM_MIN, 4)))
            continue
        fl = flat_upright(inkb, cx, cy, sp)
        c["uprights"] = {"left": fl["left"], "right": fl["right"]}
        if fl["is_flat"]:
            refused.append(dict(c, why=WHY_FLAT, margin=fl["margin"]))
            continue
        c["stem_sp"] = stem_run(fl)
        if c["stem_sp"] < METER_STEM_MIN_SP:
            c["meter_partner"] = numeral_partner(inkb, cx, ys, int(round(st)), sp, lt)
            if c["meter_partner"] >= METER_PARTNER_MIN:
                refused.append(dict(c, why=WHY_METER, margin=round(c["meter_partner"] - METER_PARTNER_MIN, 4)))
                continue
        ok, missing = ledgers_printed(inkb, cx, ys, int(round(st)), sp, lt)
        if not ok:
            refused.append(dict(c, why=WHY_NO_LEDGER, missing=missing))
            continue
        c["box"] = (cx - HEAD_W_SP * sp / 2.0, cy - HEAD_H_SP * sp / 2.0, cx + HEAD_W_SP * sp / 2.0, cy + HEAD_H_SP * sp / 2.0)
        found.append(c)
    for c in off_step:
        if not any(abs(c["cx"] - k["cx"]) <= 1.2 * PEAK_SP * sp and abs(c["cy"] - k["cy"]) <= 0.8 * PEAK_SP * sp for k in kept):
            refused.append(c)
    return found, refused


#: ROUND 3, THE ARCS AT A SECOND (the manager's ruling on round 2's fault, OURS). As a musician says it: two heads a step apart on one stem
#: are one chord, the higher one on the other side of the stem. Where a FOUND head makes a second with a READ head on the stem whose ink both
#: heads touch, the found head is no end an arc may take: the arcs there bind exactly as they do without this reader, and the found head
#: carries no tie or slur of its own. NEVER: by box overlap or box centre (the stem is the stroke whose ink both heads touch); a found head
#: that is NOT in a second with a read stem mate (a third, an octave, a lone head) stays an arc end as before. The cause (Litolff p10, eight
#: right -> wrong): the binder sorts arc ends into columns by x; at a second the two heads stand on either side of the stem and become two
#: columns, and a shared stem tip let it skip its "two equally near columns" refusal. Counted per page under this reason.
WHY_SECOND_ARCS_AS_READ = "a_found_head_a_second_from_its_stem_mate_arcs_left_as_read"

#: ROUND 4, CANNOT TELL IS NOT "NOT A SECOND" (the manager's ruling on round 3's Clarinet 298, OURS). As a musician says it: where the found head
#: shares its stem with a read note whose place on the staff we could not read, we cannot tell whether the two make a second, so the found head
#: is no arc end either. NEVER: decided by box overlap or centre (the stem is the one whose ink both heads touch, as above); a read stem mate
#: whose place IS read and is not a step away (a third, an octave) leaves the found head an arc end as before. The cause (Litolff p10 Clarinet
#: bar 299): the stem mate is a far head below the staff whose step is unread; round 3 skipped it as "not a second", and the slur 298 -> 299
#: bound the found G, written blue where the switch off wrote none. Counted per page under this reason, apart from the second.
WHY_STEM_MATE_STEP_UNREAD = "a_found_head_on_the_stem_of_a_note_whose_place_is_unread_arcs_left_as_read"


def found_head_step(detail: Optional[Dict[str, Any]]) -> Optional[int]:
    """Pure: the place a FOUND head was read at by this reader on its own ink (its `page_own.step_read`, rounded to the step), or None for any
    other head. At a second the two heads' ink runs together, so a reader of the joined ink can put both at one place (Litolff p10 Horn bar
    294: the found D read 1.9, the ink-place reader gave it the read E's 1); the found head's own reading is the one that tells them apart."""
    d = detail or {}
    po = d.get("page_own") or {}
    if d.get("source") != SOURCE or po.get("step_read") is None:
        return None
    return int(round(float(po["step_read"])))


def second_on_one_stem(views: Sequence[Any], found_box: Sequence[float], mate_box: Sequence[float]) -> Optional[Any]:
    """Pure: the stem stroke whose INK both heads touch -- the found head at `found_box` and its read stem mate at `mate_box` (cell canonical
    `x, y, w, h`), on the cell's stroke map `views` (`beam_strokes.StrokeView`s) -- or None. The candidates are the stems the ink finder
    (`beam_strokes.stems_by_ink`) names for either head; one is shared only where `stem_ink_join.touches_head_ink` holds for BOTH heads (a
    stroke that only passes near a head, across paper, is not a touch). That the two stand a step apart is the caller's (their read steps)."""
    from . import beam_strokes as BS
    from . import stem_ink_join as SIJ
    cands: List[Any] = []
    for box in (found_box, mate_box):
        for st, _side in (BS.stems_by_ink(views, box, None).get("stems") or ()):
            if all(st is not c for c in cands):
                cands.append(st)
    for st in cands:
        # each head's OWN ink (never reached by way of the other head's)
        if SIJ.touches_head_ink(views, st, found_box, [mate_box]) and SIJ.touches_head_ink(views, st, mate_box, [found_box]):
            return st
    return None


def may_be_a_second(found_step: int, mate_step: Optional[int]) -> bool:
    """Pure (round 4): the two read places a step apart -- or the mate's place unread, where a second cannot be ruled out
    (`WHY_STEM_MATE_STEP_UNREAD`: "cannot tell" is not "not a second")."""
    return mate_step is None or abs(int(found_step) - int(mate_step)) == 1


def arcs_withheld_why(views: Sequence[Any], found_box: Sequence[float], found_step: int, mate_box: Sequence[float],
                      mate_step: Optional[int]) -> Tuple[Optional[str], Optional[Any]]:
    """Pure: `(reason, stem stroke)` where the found head at `found_box` is withheld from arc ends by its read stem mate at `mate_box` -- the two
    touch one stem by ink (`second_on_one_stem`) and either stand a step apart (`WHY_SECOND_ARCS_AS_READ`) or the mate's place is unread
    (`WHY_STEM_MATE_STEP_UNREAD`, round 4); `(None, None)` otherwise (a third, an octave, no shared stem)."""
    if not may_be_a_second(found_step, mate_step):
        return None, None
    st = second_on_one_stem(views, found_box, mate_box)
    if st is None:
        return None, None
    return (WHY_STEM_MATE_STEP_UNREAD if mate_step is None else WHY_SECOND_ARCS_AS_READ), st


def head_class(step: int) -> str:
    """The hollow head's class by its place read on the ink: on a line (even half-step) or in a space."""
    return "noteheadHalfOnLine" if step % 2 == 0 else "noteheadHalfInSpace"
