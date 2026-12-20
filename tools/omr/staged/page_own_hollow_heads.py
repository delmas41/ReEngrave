"""ROADMAP 2.603 (flag `OMR_HOLLOW_HEAD_LIKE_THE_PAGES_OWN`, default OFF, allow-list) -- a hollow head the detector never boxes, read from
its own ink by its likeness to THIS PAGE'S OWN half-note heads. STAGED GATHER; decides nothing.

Sean, 2026-12-19: *"Put an opus agent on exploring ways to read the slight curve of the broken hollow noteheads."* Shown the study's
twelve tiles (`benchmarks/hollow-heads-never-boxed-2603-2026-12/answers/`): *"1-11 hollow heads 12 is an 8th note and a slur"*.

CAUSE (Study Z, `benchmarks/loss-ledger-2601-2026-12/FINDINGS.md`): on the worn Litolff plate the detector draws no head box for some
hollow heads (40 on his seven truth pages), and no later reader files a note without a box. They are mostly NOT broken; what they share is
another head on the same stem.

THE RULE (OURS, on his tiles; CONVENTION ASSUMED): a half-note head is a mark on a line or in a space that looks like this page's own
half-note heads. The picture is learned from the heads the page reads plainly (the detector's own half-note boxes at its production floor,
each re-centred on its ink), one picture for a head on a line and one for a head in a space, sized from the page's own staff space.
NEVER: inside the clef's, the key signature's or the meter's mark (or any other mark's box: rest, accidental, dynamic, flag, tremolo ...);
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
#: lower loop fooled the picture three times until these claimed first), a tremolo slash across a stem, and an accidental (a flat's
#: bowl is a half note's shape: on Breitkopf p1 the picture took 22 flats, every one inside its `accidentalFlat` box; the cost, one
#: Litolff head inside a sharp's box, p4 Clarinet bar 88). Any other mark's ink (a dynamic, an arc, a word) is met at ADJUDICATE by
#: its claim on the ink, never by its box here: lost heads stand inside an `f`'s box (Litolff p4 Clarinet bar 94, p8 Bassoon bar 233)
OTHER_MARK_PREFIXES = ("clef", "keyFlat", "keySharp", "keyNatural", "timeSig", "tremolo", "accidental")
OTHER_MARK_FLOOR = 0.25

#: the counted reasons a find (or a page) is refused
WHY_TOO_FEW = "too_few_plain_heads_to_learn"
WHY_NO_FILLED = "too_few_filled_heads_to_measure"
WHY_BELOW = "below_the_cut"
WHY_NOT_ON_STAFF = "on_no_staff"
WHY_OFF_STEP = "not_on_a_line_or_in_a_space"
WHY_OTHER_MARK = "inside_another_marks_box"
WHY_FILLED = "thick_as_a_filled_head"
WHY_NO_LEDGER = "beyond_the_staff_without_its_ledger_lines"


def enabled() -> bool:
    """`OMR_HOLLOW_HEAD_LIKE_THE_PAGES_OWN` (ROADMAP 2.603), default OFF (allow-list): 1/true/yes/on turns it on."""
    return os.environ.get(ENV, "").strip().lower() in ("1", "true", "yes", "on")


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


def head_class(step: int) -> str:
    """The hollow head's class by its place read on the ink: on a line (even half-step) or in a space."""
    return "noteheadHalfOnLine" if step % 2 == 0 else "noteheadHalfInSpace"
