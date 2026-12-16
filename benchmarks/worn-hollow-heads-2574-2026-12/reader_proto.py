"""STUDY PROTOTYPE, NOT WIRED INTO THE PIPELINE (moved out of tools/omr/staged: the silence test failed, see FINDINGS). A worn hollow head is read loosely: at the head end of a stem, a white SLIT leaning up to the right inside head-sized ink is a hollow
head, even where its ring does not close or does not reach the stem -- ROADMAP 2.574 (STAGED GATHER, a second reader; decides nothing).

Flag `OMR_WORN_HOLLOW_HEADS`, default OFF (allow-list: only "1"/"true"/"yes"/"on" turns it on).

Sean (2026-12-16, DECISIONS; page-facts): on these older plates "a lot of the ink on these white note heads either doesn't come all the way to
the stem or doesn't close on the side away from the stem with the slit ... There's really nothing else they could be."

CAUSE (the 2.574 pixel study, `benchmarks/worn-hollow-heads-2574-2026-12/`): at Litolff's 16 px a space a half note's inside is not a
ring's hole but a thin white SLIT leaning up to the right, and on most heads it leaks out to the paper at one end -- no white is ENCLOSED,
so every existing hollow reader (2.438 stem-end ring, 2.444 chord rings, 2.573 closed whites), which asks for an enclosed white, refuses
it. A black head has no white inside; the white beside a black head (the wedge between its curve and a staff line or its neighbour) is
open to the side.

THE RULE, as a musician says it: a hollow head shows a thin white slit leaning up to the right through its middle, with ink close
around it on every side (above, below, left and right), though it may leak out along its lean. Where such a slit stands beside a stem,
near the stem's head end, and no head box holds that ink, it is a hollow head -- written GUESSED (blue). Boundary (both sides measured
on his judged marks, Litolff pp 2-3 and Brahms p1; numbers beside the rule in the constants): the slit's white in a head-sized window.
NEVER: a filled black head (no slit); the wedge beside a black head (open to one side); a staff-line gap (lies flat, not leaning);
blank paper (no ink around it); a slit where no stem is; a slit in the middle of a stem's length (a stem runs on past its last head);
ink a head box already holds; ink another mark's confident box holds.

CONVENTION ASSUMED: a half note's head is a tilted oval (up to the right) and its inside, however worn, shows as a leaning slit. WHAT WOULD
FALSIFY IT: Sean judging the blue heads it writes as not heads, or a publisher whose heads lean the other way. NOT CONFIRMED: measured
on one worn plate (Litolff) and one clean one (Brahms); the cut-offs may only NARROW until another publisher confirms them.
"""
from __future__ import annotations

import os
from typing import Any, Dict, List, Optional, Sequence

import numpy as np

ENV = "OMR_WORN_HOLLOW_HEADS"
SOURCE = "worn_hollow_head"
GUESS_REASON = "worn_hollow_head_slit"

#: the slit is thin across its lean: its white run down-right is at most this long (staff spaces), ink at both ends
ACROSS_MAX_SP = 0.5
#: and clearly longer along its lean (up-right) than across it
ALONG_RATIO = 1.6
#: the white run along the lean is counted up to this far (staff spaces)
ALONG_CAP_SP = 1.5
#: ink close around the slit on every side: left, right, up and down within this (staff spaces). The wedge beside a black head opens
#: to the side and fails it. Measured on his judged heads (2.574 study2): at 0.6 the hollow heads keep their slit, black heads lose it.
SIDES_SP = 0.6
#: the head's middle is found by moving a window this tall (staff spaces) to the middle of the slit white inside it, this many times: a
#: staff line through a worn head cuts its slit in two, and the head stands between the pieces (Horns bar 50 D5: 1.5 sp of ink)
RECENTRE_H_SP = 1.4
RECENTRE_STEPS = 2
#: a head-sized window (staff spaces, width x height) around the slit's middle
WIN_W_SP = 1.3
WIN_H_SP = 1.0
#: the slit's white in that window, in square staff spaces: a hollow head at least this. Measured (study3, judged heads at their own
#: place): Litolff hollow 10th percentile 0.08, median 0.20; black max 0.12, 90th percentile 0.04; Brahms black max 0.10.
SLIT_MIN_SP2 = 0.12
#: the slit's middle beside the stem: this far from the stem's middle at most (staff spaces; study3: hollow heads 0.25-1.39, a second's
#: displaced head the far one) ...
STEM_DX_MAX_SP = 1.45
#: ... and at least this (a slit cut by the stem itself is the stem's own edge, never a head)
STEM_DX_MIN_SP = 0.2
#: the stem's side (page-facts "Stems", Sean): stem up -> head at the BOTTOM end, LEFT of the stem; stem down -> head at the TOP end,
#: RIGHT of the stem. A head on the other side is the displaced head of a SECOND only: a head on the convention's side a step away
#: (this many staff spaces apart, middle to middle). A flat's bowl (right of its upright, at the bottom) and a "p" (right of its
#: descender, at the top of it) stand on the wrong side with no partner.
SECOND_DY_SP = (0.3, 0.75)
#: a head stands at the stem's head end: the stem runs on past it toward its tip at least this far (staff spaces; study3: hollow 1.61,
#: black 1.53 minimum). A slit in the middle of a long stem with stem both sides is a slash or a beam's white, never a head.
FAR_END_MIN_SP = 1.5
#: and the slit is no further than this from the head end (staff spaces; study3: a chord's upper head up to 3.5 from the stem end)
NEAR_END_MAX_SP = 3.6
#: and stands no further than this past the stem's head end (staff spaces)
PAST_END_MAX_SP = 0.6
#: a stem: an upright run at least this long (staff spaces) and no wider than STEM_MAX_W_SP
STEM_MIN_SP = 2.5
STEM_MAX_W_SP = 0.4
#: a slit is a head already held when its middle is inside a head box padded by this (staff spaces)
HELD_PAD_SP = 0.2


def enabled() -> bool:
    return os.environ.get(ENV, "").strip().lower() in ("1", "true", "yes", "on")


def _dist(ink: np.ndarray, dx: int, dy: int, cap: int) -> np.ndarray:
    """per pixel: steps along (dx, dy) to the first ink pixel (1..cap); cap + 1 where none within cap (or off the picture)"""
    h, w = ink.shape
    out = np.full((h, w), cap + 1, dtype=np.int32)
    for k in range(cap, 0, -1):
        sh = np.zeros_like(ink)
        ys = slice(max(0, -dy * k), min(h, h - dy * k)) if dy else slice(0, h)
        xs = slice(max(0, -dx * k), min(w, w - dx * k)) if dx else slice(0, w)
        ys2 = slice(ys.start + dy * k, ys.stop + dy * k)
        xs2 = slice(xs.start + dx * k, xs.stop + dx * k)
        sh[ys, xs] = ink[ys2, xs2]
        out[sh] = k
    return out


def slit_map(ink: np.ndarray, space_px: float) -> np.ndarray:
    """boolean map of slit pixels in `ink` (True = ink): white, a short run across the lean closed by ink both ends, a longer run along
    it, and ink within SIDES_SP on all four sides."""
    sp = float(space_px)
    cap_a = int(round(ACROSS_MAX_SP * sp / 1.414)) + 1
    cap_l = int(round(ALONG_CAP_SP * sp))
    cap_s = int(round(SIDES_SP * sp))
    white = ~ink
    a1, a2 = _dist(ink, 1, 1, cap_a), _dist(ink, -1, -1, cap_a)
    closed = (a1 <= cap_a) & (a2 <= cap_a)
    across = a1 + a2 - 1
    l1, l2 = _dist(ink, 1, -1, cap_l), _dist(ink, -1, 1, cap_l)
    along = np.minimum(l1, cap_l + 1) + np.minimum(l2, cap_l + 1) - 1
    m = white & closed & (across <= cap_a) & (along >= ALONG_RATIO * across)
    for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        m &= _dist(ink, d[0], d[1], cap_s) <= cap_s
    return m


def stems(ink: np.ndarray, space_px: float) -> List[Dict[str, float]]:
    """upright runs of ink at least STEM_MIN_SP long and at most STEM_MAX_W_SP wide, adjacent columns joined (page px of `ink`)."""
    sp = float(space_px)
    ml = int(round(STEM_MIN_SP * sp))
    h, w = ink.shape
    cols = []
    pad = np.zeros((1, w), dtype=bool)
    a = np.vstack([pad, ink, pad]).astype(np.int8)
    d = np.diff(a, axis=0)
    for x in range(w):
        st = np.nonzero(d[:, x] == 1)[0]
        en = np.nonzero(d[:, x] == -1)[0]
        for s, e in zip(st, en):
            if e - s >= ml:
                cols.append((x, int(s), int(e) - 1))
    cols.sort()
    groups: List[Dict[str, Any]] = []
    open_: List[Dict[str, Any]] = []
    for (x, s, e) in cols:
        hit = None
        for g in open_:
            if g["x1"] == x - 1 and min(e, g["yb"]) - max(s, g["yt"]) >= 0.5 * min(e - s, g["yb"] - g["yt"]):
                hit = g
                break
        if hit is None:
            hit = dict(x0=x, x1=x, yt=s, yb=e, n=0)
            groups.append(hit)
        hit["x1"] = x
        hit["yt"] = min(hit["yt"], s)
        hit["yb"] = max(hit["yb"], e)
        hit["n"] += 1
        open_ = [g for g in groups if g["x1"] >= x - 1]
    return [dict(x=(g["x0"] + g["x1"]) / 2.0, x0=g["x0"], x1=g["x1"], yt=g["yt"], yb=g["yb"]) for g in groups
            if g["x1"] - g["x0"] + 1 <= STEM_MAX_W_SP * sp + 1]


def _inside(pt, box, pad):
    return box[0] - pad <= pt[0] <= box[2] + pad and box[1] - pad <= pt[1] <= box[3] + pad


def slits_at_stem(slits: np.ndarray, stem: Dict[str, float], space_px: float, origin=(0, 0), ink: Optional[np.ndarray] = None
                  ) -> List[Dict[str, Any]]:
    """Pure: the slit candidates beside one stem near either end. `slits` is a slit map whose pixel (0, 0) is page `origin`.
    Each candidate: its middle (page px), its window's slit white (sp^2), the end it is at, its distance from the stem, and a refusal
    `why` (None = a head by this rule)."""
    from scipy import ndimage as ndi
    sp = float(space_px)
    ox, oy = origin
    x0 = int(stem["x"] - STEM_DX_MAX_SP * sp - 0.7 * sp) - ox
    x1 = int(stem["x"] + STEM_DX_MAX_SP * sp + 0.7 * sp) - ox
    y0 = int(stem["yt"] - PAST_END_MAX_SP * sp - 0.6 * sp) - oy
    y1 = int(stem["yb"] + PAST_END_MAX_SP * sp + 0.6 * sp) - oy
    h, w = slits.shape
    x0, y0, x1, y1 = max(0, x0), max(0, y0), min(w, x1), min(h, y1)
    if x1 <= x0 or y1 <= y0:
        return []
    sub = slits[y0:y1, x0:x1]
    lab, n = ndi.label(sub, structure=np.ones((3, 3)))
    out = []
    hw = WIN_W_SP * sp / 2.0
    comps = []
    for i in range(1, n + 1):
        ys, xs = np.nonzero(lab == i)
        comps.append((xs.mean() + x0 + ox, ys.mean() + y0 + oy, len(xs), ys.min() + y0 + oy, ys.max() + y0 + oy))
    rh = RECENTRE_H_SP * sp / 2.0
    for (mx, my, npx0, _t, _b) in comps:
        for _ in range(RECENTRE_STEPS):   # the head's middle: all slit white in a head window (a line through a head cuts the slit)
            wx0, wy0 = max(0, int(round(mx - hw)) - ox), max(0, int(round(my - rh)) - oy)
            wx1, wy1 = int(round(mx + hw)) - ox, int(round(my + rh)) - oy
            win = slits[wy0:wy1 + 1, wx0:wx1 + 1]
            if not win.any():
                break
            wy, wxs = np.nonzero(win)
            mx, my = wxs.mean() + wx0 + ox, wy.mean() + wy0 + oy
        wx0, wy0 = max(0, int(round(mx - hw)) - ox), max(0, int(round(my - rh)) - oy)
        npx = int(slits[wy0:int(round(my + rh)) - oy + 1, wx0:int(round(mx + hw)) - ox + 1].sum())
        amount = npx / (sp * sp)
        dx = (mx - stem["x"]) / sp
        d_top, d_bot = (my - stem["yt"]) / sp, (stem["yb"] - my) / sp
        end = "bottom" if d_bot < d_top else "top"
        near, far = (d_bot, d_top) if end == "bottom" else (d_top, d_bot)
        why = None
        if amount < SLIT_MIN_SP2:
            why = "slit_too_small"
        elif not (STEM_DX_MIN_SP <= abs(dx) <= STEM_DX_MAX_SP):
            why = "not_beside_the_stem"
        elif near < -PAST_END_MAX_SP:
            why = "past_the_stem_end"
        elif near > NEAR_END_MAX_SP:
            why = "not_at_the_head_end"
        elif far < FAR_END_MIN_SP:
            why = "stem_does_not_run_on"
        own = (dx < 0) if end == "bottom" else (dx > 0)
        out.append(dict(mid=(round(mx, 1), round(my, 1)), slit_sp2=round(amount, 3), end=end, dx_sp=round(dx, 2), own_side=own,
                        near_sp=round(near, 2), far_sp=round(far, 2), why=why, px=int(npx)))
    return out


def prepare(ink: np.ndarray, space_px: float, region: Optional[Sequence[float]] = None) -> Dict[str, Any]:
    """the slit map and the stems of `ink` (or of `region` of it), once per page; stems in page px"""
    sp = float(space_px)
    if region is not None:
        rx0, ry0, rx1, ry1 = (int(round(v)) for v in region)
        rx0, ry0 = max(0, rx0), max(0, ry0)
        sub, origin = ink[ry0:ry1, rx0:rx1], (rx0, ry0)
    else:
        sub, origin = ink, (0, 0)
    st = [dict(s, x=s["x"] + origin[0], x0=s["x0"] + origin[0], x1=s["x1"] + origin[0], yt=s["yt"] + origin[1], yb=s["yb"] + origin[1])
          for s in stems(sub, sp)]
    return dict(slits=slit_map(sub, sp), origin=origin, stems=st, ink=sub)


#: a head has its stem on ONE side; ink standing upright this long (staff spaces) through the slit's rows on its OTHER side, within
#: FAR_UPRIGHT_REACH_SP of its middle, is a second upright: a natural's or sharp's white between its two uprights, never a head
FAR_UPRIGHT_SP = 2.4
FAR_UPRIGHT_REACH_SP = 0.9


def _far_upright(ink: np.ndarray, c: Dict[str, Any], st: Dict[str, float], sp: float, origin) -> float:
    """the longest upright ink run (staff spaces) crossing the slit's middle row on the side away from the stem, within reach"""
    ox, oy = origin
    y = int(round(c["mid"][1])) - oy
    if not (0 <= y < ink.shape[0]):
        return 0.0
    away = 1 if c["mid"][0] > st["x"] else -1
    best = 0
    for k in range(1, int(round(FAR_UPRIGHT_REACH_SP * sp)) + 1):
        x = int(round(c["mid"][0])) - ox + away * k
        if not (0 <= x < ink.shape[1]) or not ink[y, x]:
            continue
        a = y
        while a > 0 and ink[a - 1, x]:
            a -= 1
        b = y
        while b < ink.shape[0] - 1 and ink[b + 1, x]:
            b += 1
        best = max(best, b - a + 1)
    return round(best / sp, 2)


def _fill(ink: np.ndarray, mid, sp: float, origin) -> float:
    """share of a head-sized window (WIN_W_SP x WIN_H_SP) around `mid` that is ink"""
    x0 = max(0, int(round(mid[0] - WIN_W_SP * sp / 2.0)) - origin[0])
    y0 = max(0, int(round(mid[1] - WIN_H_SP * sp / 2.0)) - origin[1])
    x1 = int(round(mid[0] + WIN_W_SP * sp / 2.0)) - origin[0]
    y1 = int(round(mid[1] + WIN_H_SP * sp / 2.0)) - origin[1]
    a = ink[y0:y1 + 1, x0:x1 + 1]
    return round(float(a.mean()), 3) if a.size else 0.0


def _second_partner(c: Dict[str, Any], st: Dict[str, float], sp: float, held: Sequence[Sequence[float]],
                    own: Sequence[Dict[str, Any]]) -> bool:
    """a head on the convention's side of the same stem a step from `c` (a held head box's middle, or another slit read there)"""
    lo, hi = SECOND_DY_SP[0] * sp, SECOND_DY_SP[1] * sp
    want_left = c["end"] == "bottom"
    pts = [((b[0] + b[2]) / 2.0, (b[1] + b[3]) / 2.0) for b in held] + [h["mid"] for h in own]
    for (px, py) in pts:
        dx = (px - st["x"]) / sp
        if (dx < 0) == want_left and STEM_DX_MIN_SP <= abs(dx) <= STEM_DX_MAX_SP and lo <= abs(py - c["mid"][1]) <= hi:
            return True
    return False


def read_page(ink: np.ndarray, space_px: float, held: Sequence[Sequence[float]], claimed: Sequence[Sequence[float]] = (),
              region: Optional[Sequence[float]] = None, pre: Optional[Dict[str, Any]] = None) -> Dict[str, List[Dict[str, Any]]]:
    """Pure: every worn hollow head the rule reads in `ink` (page binary, True = ink; optionally only inside `region` page box).
    `held`: every head box on the page (any reader) -- their ink is never read again. `claimed`: other marks' confident boxes.
    Returns {"heads": [...], "refused": [...]}; one head per slit (the same slit beside two stems counts once)."""
    sp = float(space_px)
    if pre is None:
        pre = prepare(ink, sp, region)
    sm, origin, page_stems = pre["slits"], pre["origin"], pre["stems"]
    heads: List[Dict[str, Any]] = []
    refused: List[Dict[str, Any]] = []
    pad = HELD_PAD_SP * sp
    for st in page_stems:
        cs = slits_at_stem(sm, st, sp, origin, pre.get("ink"))
        cands_own = [c for c in cs if c["why"] is None and c["own_side"]]
        for c in cs:
            c["stem"] = [st["x0"], st["yt"], st["x1"], st["yb"]]
            c["fill"] = _fill(pre["ink"], c["mid"], sp, origin)
            c["far_upright_sp"] = _far_upright(pre["ink"], c, st, sp, origin)
            if c["why"] is None and c["far_upright_sp"] >= FAR_UPRIGHT_SP:
                c["why"] = "two_uprights_an_accidental"
            if c["why"] is None:
                if any(_inside(c["mid"], b, pad) for b in held):
                    c["why"] = "held_by_a_head_box"
                elif any(_inside(c["mid"], b, 0.0) for b in claimed):
                    c["why"] = "claimed_by_another_mark"
            if c["why"] is None and not c["own_side"] and not _second_partner(c, st, sp, held, cands_own):
                c["why"] = "wrong_side_no_second"
            if c["why"] is None:
                if any(abs(h["mid"][0] - c["mid"][0]) < 0.3 * sp and abs(h["mid"][1] - c["mid"][1]) < 0.3 * sp for h in heads):
                    continue
                c["box"] = [round(c["mid"][0] - 0.65 * sp, 1), round(c["mid"][1] - 0.5 * sp, 1),
                            round(c["mid"][0] + 0.65 * sp, 1), round(c["mid"][1] + 0.5 * sp, 1)]
                heads.append(c)
            else:
                refused.append(c)
    return dict(heads=heads, refused=refused)
