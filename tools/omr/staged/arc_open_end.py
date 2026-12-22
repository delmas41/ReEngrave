"""ROADMAP 2.608 -- A SLUR OR TIE END THE BINDER LEAVES OPEN IS READ FROM THE ARC'S OWN LINE. PATH: STAGED. PURE helpers (numpy only, no pipeline import).

Switch `OMR_ARC_OPEN_END_FROM_ITS_LINE`, default ON (deny-list; landed 2026-12-22). Callers: GATHER `page_arcs.read_runs` / `gather_page_arcs` (the tip and the ink at it,
filed beside the run's old ends in `Q.PAGE_ARC`), ADJUDICATE `ownership.adjudicate_page_arc_binding` (whose note that ink is: `notes_of_page`, `witness_of_run`)
and `page_arc_bind.closest_binder` (the rule, `decide_open_end`, asked ONLY of an end the binder left open), EXPORT (an end bound only by the carried curve is
written GUESSED, `export._arc_follows_guess_index`).

THE CAUSE (Probe AK, `benchmarks/loss-ledger-2601-2026-12/FINDINGS.md`): most slur and tie ends the binder leaves open never stopped short of their note -- the
tip already touches it or stands straight over or under it. Two faults of ours hid that: GATHER's stroke runs on past the arc's own end (along a head's rim,
into a stem or accidental, into the next tie: `_extend_through_claims` carries every accepted run on through the claims for up to 4 spaces, and the run's own
`core_ends` stop where the tracker's columns stop, not where the slur's line ends); and the binder's "this end has reached its note" looks at HEADS only,
never at the note's stem or the beam where its stem meets it.

THE RULE, as a musician says it (the numbers stand beside it, never in it; each is sized from THIS arc's own stroke and the local staff space):
  * THE TIP (ours): the slur ends where its own line ends -- blank paper along it, ink more than about twice the slur's own middle thickness, or a line that
    turns sharply away and keeps turning, is not the slur. Never cut near the arc's middle.
  * THE SLUR'S OWN INK (round 2, ours): every stroke its line lies on and every other piece of the same connected ink that is no note's -- the little
    upturn at a slur's end that the tracker did not follow is still the slur (Litolff p4 Violin 100, Viola 107: the tip stood under its note, and the
    upturn hid the note from the look straight up).
  * ON ITS NOTE (ours): note ink at the tip itself -- its head, its stem, or the beam where that stem meets it: that note is the end (READ). Heads on one
    stem (a chord, two heads a second apart) are one note.
  * JUST PAST ITS NOTE (Sean 2026-12-20, confirmed "Yes that's right": *a slur ends on the last note its ink stands over, even if the tip runs a little
    past that note*): where no note's ink is at the tip, the note of the staff the tip has just passed is the end if the tip has gone only a little past
    that note's OWN ink -- GUESSED (blue), the next note its other candidate. The number beside the rule, `PASSED_SP` (half a staff space), with the
    nearest of his judged ends each side: Litolff ends on the note up to 0.25 (p2 Violin I 38, p3 Flutes 74; p4 Violin 106 at 0.19), goes on from 0.57
    (p4 Violin 100's left end) and 0.63 (p4 Cello 88-89); Breitkopf ends on the note up to 0.48 (p1 Violin 8), goes on from 0.64 (p1 Cello 8). Fitted
    on our two plates: it narrows, never decides. NEVER where two notes stand at that place (two voices), and never where the note has no ink of its own
    (Litolff merges a head into its neighbour: how far the tip has passed it cannot be read, and the box is never used to read it). Round 2's look
    "straight over or under the tip, up to 2.0 spaces" is gone: right and wrong ends interleaved on it, and it re-bound two TIES' runs to the wrong head.
  * A TIE IS NOT THIS READER'S (round 4, `ownership._open_ends_after_all`): a run witnessed by a box that is a tie, or that re-binds to one pitch on two
    neighbouring notes, is left exactly as the binder left it; the passed-note number does not separate tie ends (Breitkopf Clarinet 10, 0.17).
  * THE CARRIED CURVE (Sean 2026-12-19: *"create an imaginary extension of the slur, continuing the angle that it's at, and it will run into the correct
    note"*; 2026-12-20, asked whether the continued curve would ever point at the wrong note: *"No, trust it"*): only where nothing stands over or under
    the tip, the CURVE (never a straight line off the tip) is carried on a short way; the FIRST ink it meets, if one note's, is the end (GUESSED).
  * NEVER: where the tip, the column or the curve meets two notes -- or one piece of ink two heads share (Litolff merges: Violin 104's G and F) -- the end
    stays open, the candidates recorded; never carried through ink that is no note's (a head nobody read, an accidental, a dot: Litolff p4 Violin 94,
    whose curve met an unread head before the stem of the note above it); never carried over another arc's own ink; never a note of another staff;
    NEVER TO CHANGE AN END THE BINDER ALREADY BINDS (Probe AK: overriding changes 3 of 566 right ends and writes 7 wrong); never a tie between two
    different pitches -- the KIND is the binder's existing rule, untouched here.
  * An end bound by the carried curve is GUESSED (blue, its candidates carried, "slur end: its curve carried on"); just past its note, GUESSED ("slur
    end: its tip just past this note"); on its note, READ.
  * ROUND 5 (three nevers the rule already had, now built; each from a real end that went wrong): THE CARRIED CURVE NAMES A NOTE, NEVER WHICH HEAD OF A
    CHORD THE BINDER FOUND EQUALLY NEAR -- the head is the arc's kind (one pitch: a tie; two: a slur), and a guess never chooses it (full-size Litolff p3 Clarinet 84: the upper tie of
    a two-head chord, the detector's boxes called slurs, its curve carried into the LOWER head, written as a slur that replaced his tie); THE CARRIED
    CURVE NEVER ANSWERS THE BINDER'S "A HEAD NOBODY READ STANDS AT THIS END" (rule 8; pocket Litolff p6 Horn 168: the curve dived past the unread upper C
    to the lower one); THE READER FINISHES AN ARC THE BINDER BEGAN -- a run neither of whose ends the binder bound (nor the system's edge) is not asked
    (Breitkopf p1 Violin 16: a beam's ink). Not mended: a tip that stands UNDER its note's own ink but short of its box's middle is not "just past" it
    (full-size p8 Oboe 268, blue): finding that note by its ink's inner edge instead breaks three judged ends (Breitkopf p1 Violin 8, Flute 12's tie,
    pocket Violin 104) -- the box's middle there is the known cost, left to the loss ledger.

INK OR BOX, per value: the tip -- ink (the run's own points walked on the page raster); the slur's own ink -- ink (the map's strokes under its points, and
their connected pieces); what is at the tip / straight over or under it / met by the curve -- ink (the page stroke map's own pixels,
`page_strokes.PageMap.masks`, every stroke of each pixel column filed); whose note that ink is -- ink (a head's CLAIMED strokes; a piece no head claims is
a head's where its middle lies in that head's place -- the box says where to look -- and is the ink of EVERY head whose place lies inside it, so names no
one note; a stem is a vertical stroke whose ink touches the head's ink, `tremolo_note.stem_ink`; a beam is a thick stroke a stem's ink touches, that stem
standing at the tip by its own ink's column); which head of the note -- ink (the head whose own ink was met; a chord met at its stem leaves the end open;
round 1's ink-centre-else-box-centre choice is gone); the note the tip has just passed -- BOX to find it (the middle of its heads' boxes says where the
note is along the line), INK to measure it (how far past is read from the outer edge of the note's own unshared ink, `note_places`; no such ink, open).

The numbers are Probe AK's, fixed on its four tune pages before its held-out count (`probe-AK/ak_frozen.py`); they are measurements, not conventions. Round 2\nremoved the one that chose between notes (TOUCH_SP as a decider, TWO_NOTES_SP); what remains -- how far straight over (OVER_SP), how wide the column\n(COLUMN_SP), how far and how near the curve is carried (CARRY_SP, BAND_SP, FIT_SP) -- each says where to look, never which of two notes.
"""
from __future__ import annotations

import math
import os
from typing import Any, Dict, Iterable, List, Optional, Sequence, Set, Tuple

import numpy as np

ENV = "OMR_ARC_OPEN_END_FROM_ITS_LINE"

#: THE TIP (Probe AK's frozen numbers)
GAP_SP = 0.15              # blank paper along the stroke longer than this ends the slur
THICK_RATIO = 2.0          # ink thicker than this many times the slur's own middle ...
THICK_ADD_SP = 0.20        # ... and at least this much thicker (the larger of the two) ...
THICK_RUN_SP = 0.5         # ... for longer than this is not the slur
TURN_DEG = 40.0            # the line turning away this sharply ...
TURN_WIN_SP = 0.5          # ... over this stretch, and again over the next, is not the slur
MIN_KEEP_SP = 0.5          # never cut within this of the stroke's middle
#: REACHED
TOUCH_SP = 0.7             # GATHER files the ink within this of the tip (a window to look in; round 2: it decides nothing -- only ink within BAND_SP is AT the tip)
OVER_SP = 2.0              # GATHER still files the ink straight over or under the tip within this (round 4: ADJUDICATE no longer reads it -- `ORDER`)
COLUMN_SP = 0.1            # half the width of the tip's column
#: THE CARRIED CURVE (Probe AI's)
CARRY_SP = 4.0             # how far the curve is carried
BAND_SP = 0.25             # how near the carried curve a note's ink must be
FIT_SP = 1.5               # the curve is fitted to at least this much of the stroke's end (or a third of the stroke)
#: round 4 -- THE TIP JUST PAST ITS NOTE (Sean 2026-12-20, confirmed "Yes that's right": a slur ends on the last note its ink stands over, even if the tip
#: runs a little past it). The number stands beside the rule, never in it: how far the tip has gone past that note's OWN ink, in the arc's staff
#: spaces, measured (round 3, `benchmarks/arc-open-end-2608-2026-12/r3/`) on his answered slur ends of nine pages, both publishers, nearest judged case
#: each side --
#:   Litolff (pocket):   ends ON the note up to 0.25 (p4 Violin 104, the tip just past the second eighth);  goes ON from 0.57 (p4 Violin 90-93);
#:   Breitkopf:          ends ON the note up to 0.48;                                                          goes ON from 0.64.
#: Fitted on our two plates, so it NARROWS and never decides (CLAUDE.md section 4): an end it binds is always GUESSED (blue) and carries the next note
#: as its other candidate.
PASSED_SP = 0.5
#: notes whose places stand within this of each other across the line are one column (two voices at one beat): two notes there leave the end open
COLUMN_X_SP = 0.5

#: whose note: a beam
BEAM_THICK_SP = 0.4        # a stroke at least this thick, touched by a stem, is a beam
BEAM_DX_SP = 1.0           # the stem the beam belongs to, at the tip, stands within this of the tip

#: round 2's three guards, each a rule (named so a control can take it out and fail): the order the end is looked for in (on its note, straight over or
#: under it, the carried curve); ink two heads share names neither; the carried curve stops at the first ink it meets, a note's or not
ORDER = ("at", "passed", "carry")          # round 4: "over" (the look straight over or under the tip, up to OVER_SP) is gone
SHARED_INK_NAMES_NEITHER = True
CURVE_STOPS_AT_ANY_INK = True
#: round 5's three guards (each a rule, named so a control can take it out and fail) --
#:   the carried curve names a NOTE, never which head of a chord the binder found equally near (full-size Litolff p3 Clarinet 84: the upper tie of a two-head chord, its curve carried
#:   on into the LOWER head, written as a slur that displaced his tie);
#:   the carried curve never answers the binder's "a head nobody read stands at this end" (rule 8: a guess never turns "cannot tell" into an answer;
#:   pocket Litolff p6 Horn 168, the unread upper C of bar 169);
#:   the reader finishes an arc the binder began: a run NEITHER of whose ends the binder bound is not this reader's (Breitkopf p1 Violin 16, a beam's ink)
CARRY_NAMES_NO_CHORD_HEAD = True
CARRY_NEVER_PAST_UNREAD_HEAD = True
NEEDS_ONE_BOUND_END = True

#: the reason word of an end bound by the tip touching its note, standing over it, and by the carried curve
BY_TOUCH = "tip_touches_its_note"
BY_OVER = "tip_over_its_note"              # round 2's; no longer bound (round 4)
BY_PASSED = "tip_just_past_its_note"       # round 4: GUESSED
BY_CARRY = "carried_curve_meets_its_note"
#: refusals (the end stays open; each records candidates and margin)
TWO_NOTES = "two_notes_in_reach"
OTHER_STAFF = "note_in_reach_on_another_staff"
NO_NOTE = "no_note_reached"
OVER_ANOTHER_ARC = "curve_meets_another_arc"
OTHER_INK = "curve_meets_ink_of_no_note"
TWO_PASSED = "two_notes_just_passed"
PASSED_NO_INK = "note_just_passed_has_no_ink_of_its_own"
#: round 5 refusals
CHORD_HEAD_UNREAD = "carried_curve_names_no_head_of_a_chord"
UNREAD_HEAD_AT_END = "carried_curve_never_answers_a_head_nobody_read"
NO_END_BOUND = "neither_end_bound_by_the_binder"
#: the blue words of a guessed end (written once, at the arc's first note) and the guess's rule name
GUESS_RULE = "arc_end_by_its_carried_curve"
GUESS_WORD = "slur end: its curve carried on"
PASSED_WORD = "slur end: its tip just past this note"


def enabled() -> bool:
    """`OMR_ARC_OPEN_END_FROM_ITS_LINE` (ROADMAP 2.608), default ON since 2026-12-22 (Sean: "Land it"); deny-list: unset = ON,
    0/false/no/off and the empty string turn it off."""
    return os.environ.get(ENV, "1").strip().lower() not in ("0", "", "false", "no", "off")


# ───────────────────────────── GATHER: the tip, walked on the raster ─────────────────────────────

def _resample(pts: np.ndarray) -> np.ndarray:
    out = [pts[0]]
    for p, q in zip(pts[:-1], pts[1:]):
        d = math.hypot(q[0] - p[0], q[1] - p[1])
        n = max(1, int(d))
        for k in range(1, n + 1):
            out.append((p[0] + (q[0] - p[0]) * k / n, p[1] + (q[1] - p[1]) * k / n))
    return np.array(out, float)


def _thick_at(ink: np.ndarray, x: float, y: float, nx: float, ny: float, cap: int) -> int:
    """Ink across the line at (x, y) along its normal (px); 0 where the point is not on ink."""
    H, W = ink.shape

    def on(t: int) -> bool:
        xx, yy = int(round(x + nx * t)), int(round(y + ny * t))
        return 0 <= xx < W and 0 <= yy < H and bool(ink[yy, xx])
    s0 = None
    for t in (0, 1, -1, 2, -2):
        if on(t):
            s0 = t
            break
    if s0 is None:
        return 0
    a = b = s0
    while on(a - 1) and s0 - a < cap:
        a -= 1
    while on(b + 1) and b - s0 < cap:
        b += 1
    return b - a + 1


def _on_ink(raw: np.ndarray, x: float, y: float) -> bool:
    H, W = raw.shape
    xi, yi = int(round(x)), int(round(y))
    return bool(raw[max(0, yi - 1):min(H, yi + 2), max(0, xi - 1):min(W, xi + 2)].any())


def _angle(u: np.ndarray, v: np.ndarray) -> float:
    nu, nv = float(np.linalg.norm(u)), float(np.linalg.norm(v))
    if nu <= 0 or nv <= 0:
        return 0.0
    return math.degrees(math.acos(max(-1.0, min(1.0, float(np.dot(u, v)) / (nu * nv)))))


def tip_of(pts: Sequence[Sequence[float]], core: Optional[Sequence[Sequence[float]]], ink: np.ndarray, raw: np.ndarray, sp: float
           ) -> Optional[Dict[str, Any]]:
    """THE TIP: the run's own points between its `core` ends (the reader's extension set aside), walked from the MIDDLE out on the staff-free page ink
    (`ink`, True = ink) until the slur's own line ends: blank paper on the page raster (`raw`, True = ink: a staff line is not a gap) longer than `GAP_SP`,
    ink thicker than the slur's middle (the larger of `THICK_RATIO` x and + `THICK_ADD_SP`) for longer than `THICK_RUN_SP`, or a turn of `TURN_DEG` over
    `TURN_WIN_SP` and again over the next. Never within `MIN_KEEP_SP` of the middle. Returns `{left, right, why: [left, right], thick_px, own}` (page px;
    `own` = the kept line, about one point per px) or None for a run too short to walk."""
    if sp <= 0 or not pts or len(pts) < 2:
        return None
    p = np.array([[float(a[0]), float(a[1])] for a in pts], float)
    if core and len(core) == 2:
        p = p[(p[:, 0] >= float(core[0][0]) - 0.5) & (p[:, 0] <= float(core[1][0]) + 0.5)]
    if len(p) < 2:
        return None
    q = _resample(p)
    n = len(q)
    w = max(2, int(0.25 * sp))
    tang = np.array([q[min(n - 1, i + w)] - q[max(0, i - w)] for i in range(n)], float)
    tang /= np.maximum(1e-6, np.linalg.norm(tang, axis=1))[:, None]
    cap = int(2 * sp)
    th = np.array([_thick_at(ink, q[i, 0], q[i, 1], -tang[i, 1], tang[i, 0], cap) for i in range(n)])
    on = np.array([_on_ink(raw, q[i, 0], q[i, 1]) for i in range(n)])
    mid = th[n // 4: 3 * n // 4]
    mid = mid[mid > 0]
    T = float(np.median(mid)) if len(mid) else (float(np.median(th[th > 0])) if (th > 0).any() else 3.0)
    lim = max(THICK_RATIO * T, T + THICK_ADD_SP * sp)
    m = n // 2
    keep = int(MIN_KEEP_SP * sp)
    ends, whys = [], []
    for sg in (-1, 1):
        last, gap, fat, why = m, 0, 0, "end_of_stroke"
        i = m
        while 0 <= i + sg < n:
            i += sg
            far = abs(i - m) > keep
            if not on[i]:
                gap += 1
                if far and gap > GAP_SP * sp:
                    why = "blank_paper"
                    break
                continue
            gap = 0
            if th[i] > lim:
                fat += 1
                if far and fat > THICK_RUN_SP * sp:
                    why = "thicker_than_the_slur"
                    break
                continue
            fat = 0
            j = i + sg * int(TURN_WIN_SP * sp)
            k0 = i - sg * int(1.0 * sp)
            if far and 0 <= j < n and 0 <= k0 < n:
                d1, d2 = q[i] - q[k0], q[j] - q[i]
                j2 = j + sg * int(TURN_WIN_SP * sp)
                d3 = q[j2] - q[j] if 0 <= j2 < n else d2
                if _angle(d1, d2) > TURN_DEG and _angle(d1, d3) > TURN_DEG:
                    last, why = i, "turns_away"
                    break
            last = i
        ends.append(last)
        whys.append(why)
    a, b = sorted(ends)
    own = q[a:b + 1]
    if len(own) < 2:
        return None
    return {"left": [round(float(own[0, 0]), 1), round(float(own[0, 1]), 1)], "right": [round(float(own[-1, 0]), 1), round(float(own[-1, 1]), 1)],
            "why": list(whys) if ends[0] <= ends[1] else list(reversed(whys)), "thick_px": round(T, 2), "own": own}


# ───────────────────────────── GATHER: the ink at the tip, in the page stroke map's own pixels ─────────────────────────────

def label_image(masks: Sequence[Tuple[np.ndarray, int, int]], shape: Tuple[int, int]) -> np.ndarray:
    """The page stroke map's ordinals per pixel, in its own reduced frame (`PageMap.masks`: `(mask, x0, y0)`); -1 = no stroke."""
    lab = np.full(shape, -1, np.int32)
    H, W = shape
    for i, (m, x0, y0) in enumerate(masks):
        if m is None or m.size == 0:
            continue
        h, w = m.shape
        y1, x1 = min(H, y0 + h), min(W, x0 + w)
        if y1 <= y0 or x1 <= x0:
            continue
        sub = lab[y0:y1, x0:x1]
        sub[m[:y1 - y0, :x1 - x0].astype(bool)] = i
    return lab


def _own_dist(own: np.ndarray, X0: int, Y0: int, w: int, h: int) -> np.ndarray:
    yy, xx = np.mgrid[Y0:Y0 + h, X0:X0 + w]
    d = np.full((h, w), 1e9)
    for px, py in own[::2]:
        d = np.minimum(d, (xx - px) ** 2 + (yy - py) ** 2)
    return np.sqrt(d)


def _fit(own: np.ndarray, side: str, sp: float) -> Tuple[np.ndarray, Optional[np.ndarray]]:
    span = own[-1, 0] - own[0, 0]
    if side == "left":
        tip = own[0]
        seg = own[own[:, 0] <= tip[0] + max(FIT_SP * sp, span / 3.0)]
    else:
        tip = own[-1]
        seg = own[own[:, 0] >= tip[0] - max(FIT_SP * sp, span / 3.0)]
    if len(seg) < 3 or np.ptp(seg[:, 0]) < 2:
        return tip, None
    return tip, np.polyfit(seg[:, 0] - tip[0], seg[:, 1], 2 if len(seg) >= 4 else 1)


def ink_at_tip(tip: Dict[str, Any], lab: np.ndarray, scale: float, sp_page: float, others: Sequence[np.ndarray] = ()) -> Dict[str, Any]:
    """What ink stands at each of the two tips (`tip_of`), named by its page stroke ordinal -- never what note it is (ADJUDICATE says that). Per side:
      `touch`: `[[ordinal, gap_spaces]]`, every stroke whose ink lies within `TOUCH_SP` of the tip, the slur's own ink set aside (nearest first);
      `over`: `[[ordinal, gap_spaces, "up"|"down"]]`, in each pixel column of the tip's column (`COLUMN_SP` each side) the FIRST ink straight above and
      straight below it within `OVER_SP`, the slur's own set aside;
      `carry`: `[[ordinal, spaces_along]]`, the strokes whose ink lies within `BAND_SP` of the CURVE carried on past the tip (a parabola fitted to the
      stroke's end, `FIT_SP` or a third of it), in the order the curve meets them, up to `CARRY_SP`; `carry_stop` = the distance at which the carried
      curve meets another arc's own line (`others`: the page's other runs' points, page px), where the carry ends.
    The test is on the map's own pixels (`lab`, reduced frame, `scale` = reduced px per page px)."""
    own = tip["own"] * scale
    sp = sp_page * scale
    T = float(tip.get("thick_px") or 3.0) * scale
    mine_r = T / 2.0 + 1.5
    H, W = lab.shape
    oth = [o * scale for o in others if o is not None and len(o)]
    out: Dict[str, Any] = {}
    for side in ("left", "right"):
        t = own[0] if side == "left" else own[-1]
        tx, ty = float(t[0]), float(t[1])
        near = own[np.abs(own[:, 0] - tx) < 3 * sp]
        # touch
        R = TOUCH_SP * sp
        rr = int(R) + 1
        X0, Y0 = max(0, int(round(tx)) - rr), max(0, int(round(ty)) - rr)
        X1, Y1 = min(W, int(round(tx)) + rr + 1), min(H, int(round(ty)) + rr + 1)
        touch: Dict[int, float] = {}
        if X1 > X0 and Y1 > Y0:
            win = lab[Y0:Y1, X0:X1]
            dd = _own_dist(near if len(near) else own, X0, Y0, X1 - X0, Y1 - Y0)
            yy, xx = np.mgrid[Y0:Y1, X0:X1]
            dt = np.hypot(xx - tx, yy - ty)
            sel = (win >= 0) & (dd > mine_r) & (dt <= R)
            for o, g in zip(win[sel].tolist(), dt[sel].tolist()):
                if o not in touch or g < touch[o]:
                    touch[o] = g
        # over / under: round 2 -- EVERY stroke in each pixel column of the tip's column (its first gap there), not only the first: the slur's own
        # ink (a little upturn the tracker did not follow, Litolff p4 Viola 107) is set aside at ADJUDICATE, where note ink is known, and the
        # column read on past it; `dx` = the column, so the first ink of each column is still known
        over: List[List[Any]] = []
        cw = max(1, int(round(COLUMN_SP * sp)))
        for sg, word in ((-1, "up"), (1, "down")):
            for x in range(int(round(tx)) - cw, int(round(tx)) + cw + 1):
                if not (0 <= x < W):
                    continue
                seen_c: Set[int] = set()
                for k in range(0, int(OVER_SP * sp) + 1):
                    y = int(round(ty)) + sg * k
                    if not (0 <= y < H):
                        break
                    o = int(lab[y, x])
                    if o < 0 or o in seen_c:
                        continue
                    if len(near) and float(np.min(np.hypot(near[:, 0] - x, near[:, 1] - y))) <= mine_r:
                        continue
                    seen_c.add(o)
                    over.append([o, round(k / sp, 3), word, x - int(round(tx))])
        # the carried curve
        carry: List[List[Any]] = []
        stop = None
        tip_pt, c = _fit(own, side, sp)
        if c is not None:
            sg = -1 if side == "left" else 1
            seen: Set[int] = set()
            band = BAND_SP * sp
            for k in range(1, int(CARRY_SP * sp)):
                x = int(round(tip_pt[0] + sg * k))
                if not (0 <= x < W):
                    break
                y = float(np.polyval(c, x - tip_pt[0]))
                if not (0 <= y < H):
                    break
                if oth and stop is None:
                    for o_ in oth:
                        close = o_[np.abs(o_[:, 0] - x) <= 1.0]
                        if len(close) and float(np.min(np.abs(close[:, 1] - y))) <= mine_r:
                            stop = round(k / sp, 3)
                            break
                if stop is not None:
                    break
                ya, yb = max(0, int(math.floor(y - band))), min(H, int(math.ceil(y + band)) + 1)
                for o in lab[ya:yb, x].tolist():
                    if o >= 0 and o not in seen:
                        seen.add(o)
                        carry.append([int(o), round(k / sp, 3)])
        out[side] = {"touch": [[int(o), round(g / sp, 3)] for o, g in sorted(touch.items(), key=lambda kv: kv[1])][:8],
                     "over": over[:48], "carry": carry[:12], "carry_stop": stop}
    # round 2: the strokes the slur's own line lies on (the map's pixel under each of its points); with their components they are the slur's own
    # ink at ADJUDICATE, its little upturn past the tracker's tip included
    mine: Set[int] = set()
    for px, py in own:
        xi, yi = int(round(px)), int(round(py))
        if 0 <= xi < W and 0 <= yi < H and lab[yi, xi] >= 0:
            mine.add(int(lab[yi, xi]))
    out["own"] = sorted(mine)
    return out


# ───────────────────────────── ADJUDICATE: whose note that ink is ─────────────────────────────

def notes_of_page(strokes: Dict[int, Dict[str, Any]], heads: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
    """The page's note ink, from the page stroke map (`Q.PAGE_STROKE`: `{ordinal: {kind, box, touches, thickness}}`) and its heads (`[{members, rep, box,
    strokes}]`, the head claims and the notehead boxes no claim holds -- `adjudicators/tremolo_binding`'s construction). A head's ink is
    `page_stems.head_ink`'s; a stem is a vertical stroke (with the strokes on its line, `tremolo_note.stem_ink`) whose ink touches a head's ink; a NOTE is
    the heads on one stem (a chord, two heads a second apart), or a head on no stem. Returns `{"owner": {ordinal: head index}, "stem_of": {ordinal: stem
    id}, "stem_heads": {stem id: [head index]}, "note_of_head": {head index: note id}, "keys": {note id: [glyph keys]}, "touch": ..., "strokes": ...,
    "heads": ...}`."""
    from .page_stems import head_ink
    from .tremolo_note import stem_ink
    touch: Dict[int, Set[int]] = {}
    for o, s in strokes.items():
        for j, *_r in (s.get("touches") or ()):
            touch.setdefault(int(o), set()).add(int(j))
            touch.setdefault(int(j), set()).add(int(o))
    hs = [{"id": i, "box": h["box"], "strokes": [int(o) for o in (h.get("strokes") or ())]} for i, h in enumerate(heads) if h.get("box")]
    ink = head_ink(hs, strokes, {})
    owner: Dict[int, Set[int]] = {}
    for i, mine in ink.items():
        for o in mine:
            owner.setdefault(int(o), set()).add(int(i))
    # round 2 -- INK SHARED BY TWO HEADS NAMES NEITHER (Litolff merges: one piece of ink holds a G and the F beside it, Litolff p4 Violin 104; three heads
    # of bar 102, Violin 101-102): a piece no head CLAIMS (the claims are ink, 2.290) that a head took only because its middle lies in that head's place
    # is also the ink of every other head whose place lies inside the piece -- `note_of_ink` then names no note. A second box at the same place (one head
    # read on two staves) is the same head, not a second one.
    claimed = {int(o) for h in hs for o in h["strokes"]}
    by_id = {h["id"]: h for h in hs}
    for o, who in list(owner.items()) if SHARED_INK_NAMES_NEITHER else ():
        if o in claimed or len(who) != 1 or o not in strokes:
            continue
        b = strokes[o]["box"]
        hb = by_id[next(iter(who))]["box"]
        for h in hs:
            cx, cy = (h["box"][0] + h["box"][2]) / 2.0, (h["box"][1] + h["box"][3]) / 2.0
            if h["id"] in who or not (b[0] <= cx <= b[2] and b[1] <= cy <= b[3]):
                continue
            if hb[0] <= cx <= hb[2] and hb[1] <= cy <= hb[3]:
                continue                                    # the same place: one head read twice
            owner[o].add(int(h["id"]))
    stem_of: Dict[int, int] = {}
    stem_heads: Dict[int, List[int]] = {}
    for o, s in strokes.items():
        if s.get("kind") != "vertical" or o in stem_of or o in owner:
            continue
        grp = stem_ink(o, strokes, touch)
        sid = min(grp)
        on: Set[int] = set()
        for g in grp:
            for j in touch.get(g, set()) | {g}:
                on |= owner.get(j, set())
        for g in grp:
            stem_of[int(g)] = sid
        stem_heads[sid] = sorted(on)
    note_of_head: Dict[int, str] = {}
    keys: Dict[str, List[str]] = {}
    for sid, hl in stem_heads.items():
        if not hl:
            continue
        nid = "stem:%d" % sid
        # a head on two stems (a unison of two voices) stays its own note: never two voices joined into one
        for i in hl:
            if i in note_of_head and note_of_head[i] != nid:
                note_of_head[i] = "head:%d" % i
            else:
                note_of_head.setdefault(i, nid)
    for i, h in enumerate(heads):
        note_of_head.setdefault(i, "head:%d" % i)
    for i, nid in note_of_head.items():
        keys.setdefault(nid, [])
        for k in heads[i].get("members") or ():
            if k not in keys[nid]:
                keys[nid].append(str(k))
    return {"owner": owner, "stem_of": stem_of, "stem_heads": stem_heads, "note_of_head": note_of_head, "keys": keys, "touch": touch,
            "strokes": strokes, "heads": heads}


def note_of_ink(notes: Dict[str, Any], ordinal: int, tip_x: float, sp: float) -> Optional[Tuple[str, str]]:
    """`(note id, how)` for one stroke of ink: `head` (a head's own ink), `stem` (a stem's ink whose stem touches a head), `beam` (a thick stroke that
    the stem of a note standing within `BEAM_DX_SP` of the tip touches); None for any other ink (an accidental, a dot, a letter, another arc)."""
    o = int(ordinal)
    own = notes["owner"].get(o)
    if own:
        ns = {notes["note_of_head"][i] for i in own}
        return (next(iter(ns)), "head") if len(ns) == 1 else None
    sid = notes["stem_of"].get(o)
    if sid is not None:
        hl = notes["stem_heads"].get(sid) or []
        ns = {notes["note_of_head"][i] for i in hl}
        return (next(iter(ns)), "stem") if len(ns) == 1 else None
    s = notes["strokes"].get(o)
    if s is None or s.get("kind") == "vertical":
        return None
    if float(s.get("thickness") or 0.0) < BEAM_THICK_SP:
        return None
    best = None
    for j in notes["touch"].get(o, ()):
        sid = notes["stem_of"].get(j)
        if sid is None:
            continue
        b = notes["strokes"][j]["box"]
        dx = abs((b[0] + b[2]) / 2.0 - tip_x)
        if dx <= BEAM_DX_SP * sp and (best is None or dx < best[0]):
            best = (dx, sid)
    if best is None:
        return None
    hl = notes["stem_heads"].get(best[1]) or []
    ns = {notes["note_of_head"][i] for i in hl}
    return (next(iter(ns)), "beam") if len(ns) == 1 else None


def _member_keys(notes: Dict[str, Any], ordinal: int, nid: str, how: str) -> List[str]:
    """The glyph keys a stroke of note ink names: for a HEAD'S OWN ink, that head's own keys (the head the ink is, never chosen by nearness); for a
    stem or a beam, every head of the note (a chord at the stem: which of its heads is the end is left to `member_of`)."""
    if how == "head":
        out: List[str] = []
        for i in sorted(notes["owner"].get(int(ordinal)) or ()):
            for k in notes["heads"][i].get("members") or ():
                if str(k) not in out:
                    out.append(str(k))
        return out
    return list(notes["keys"].get(nid) or ())


def _shared_notes(notes: Dict[str, Any], ordinal: int) -> Set[str]:
    """The notes a stroke is the ink of when it is the ink of MORE than one (`note_of_ink` names none): a head piece two heads share, or a stem whose
    ink touches heads of two notes. Empty or one for any other ink."""
    o = int(ordinal)
    hl = set(notes["owner"].get(o) or ())
    sid = notes["stem_of"].get(o)
    if sid is not None:
        hl |= set(notes["stem_heads"].get(sid) or ())
    return {notes["note_of_head"][i] for i in hl if i in notes["note_of_head"]}


def note_places(notes: Dict[str, Any]) -> Dict[str, Dict[str, Any]]:
    """Round 4: each note's place along the line and its OWN ink's extent across it, for "the tip has passed this note". Per note id: `{"cx"}` -- where to
    look, the middle of its heads' boxes (a box says where the note is, never how far the tip has gone); `{"ink": [x0, x1] | None}` -- the extent of the
    heads' OWN ink: the strokes that are one head's alone (`notes["owner"]`, ink two heads share already set aside) and whose box holds no other note's
    head (a claimed piece that runs on over the next head -- Litolff merges -- is not this head's alone). None where no head of the note has such ink:
    then how far the tip has passed it cannot be read, and an end that would rest on it stays open (never the box). Memoised in `notes`."""
    if "_places" in notes:
        return notes["_places"]
    heads, strokes, nh = notes["heads"], notes["strokes"], notes["note_of_head"]
    ctr = {}
    for i, h in enumerate(heads):
        b = h.get("box")
        if b:
            ctr[i] = ((b[0] + b[2]) / 2.0, (b[1] + b[3]) / 2.0)
    own: Dict[int, List[int]] = {}
    for o, who in notes["owner"].items():
        if len(who) != 1 or o not in strokes:
            continue
        i = next(iter(who))
        b = strokes[o]["box"]
        if any(nh.get(j) != nh.get(i) and b[0] <= c[0] <= b[2] and b[1] <= c[1] <= b[3] for j, c in ctr.items() if j != i):
            continue
        own.setdefault(i, []).append(o)
    out: Dict[str, Dict[str, Any]] = {}
    for i, nid in nh.items():
        if i not in ctr:
            continue
        p = out.setdefault(nid, {"xs": [], "ink": None})
        p["xs"].append(ctr[i][0])
        for o in own.get(i, ()):
            b = strokes[o]["box"]
            p["ink"] = [b[0], b[2]] if p["ink"] is None else [min(p["ink"][0], b[0]), max(p["ink"][1], b[2])]
    for p in out.values():
        xs = p.pop("xs")
        p["cx"] = sum(xs) / len(xs)
    notes["_places"] = out
    return out


def witness_of_run(ink: Dict[str, Any], notes: Dict[str, Any], tips: Dict[str, Any], sp: float) -> Dict[str, Any]:
    """Each side's ink at the tip (`ink_at_tip`) turned into what it is, the slur's OWN ink set aside. Round 2: the slur's own ink is every stroke its
    line lies on (`ink["own"]`; a gather from before round 2: the strokes its carried curve meets at its first step that are no note's ink) and every
    other piece of the same connected ink that is no note's ink -- the little upturn at a slur's end the tracker did not follow is the slur, not a
    reason to stop looking. Per side: `{"tip", "at": [[gap, note|None, how, ordinal, keys]] (ink at the tip itself: touching within `BAND_SP`, or met
    by the carried curve's first step), "carry": [[along, note|None, how, ordinal, keys]] (every stroke at the curve's FIRST meeting with ink),
    "carry_stop", "beside": [[note, cx, ink_x0|None, ink_x1|None, keys]] (round 4: the notes near the tip along the line, `note_places`)}` -- `note`
    None = ink that is no note's (an accidental, a dot, a head nobody read, another arc). Round 4: the look straight over or under the tip is gone
    (GATHER's `over` is no longer read)."""
    strokes = notes.get("strokes") or {}

    def comp(o: int) -> Any:
        c = (strokes.get(int(o)) or {}).get("component")
        return None if c is None or int(c) < 0 else int(c)
    out: Dict[str, Any] = {"keys": {}}
    first_step = 1.5 / max(sp, 1e-6) + 1e-6
    places = note_places(notes)
    for side in ("left", "right"):
        w = (ink or {}).get(side) or {}
        tip = (tips or {}).get(side)
        if not tip:
            continue
        tx = float(tip[0])
        named: Dict[int, Optional[Tuple[str, str]]] = {}

        def name(o: int) -> Optional[Tuple[str, str]]:
            if o not in named:
                named[o] = note_of_ink(notes, o, tx, sp)
            return named[o]
        own = {int(o) for o in ((ink or {}).get("own") or ())}
        if not own:
            own = {int(c[0]) for c in (w.get("carry") or ()) if float(c[1]) <= first_step and name(int(c[0])) is None}
        own_c = {comp(o) for o in own} - {None}

        def is_own(o: int) -> bool:
            return o in own or (comp(o) in own_c and name(o) is None)

        def item(g: float, o: int) -> List[Any]:
            got = name(o)
            if got is None:
                sh = _shared_notes(notes, o)
                return [round(float(g), 3), None, "shared" if len(sh) > 1 else None, int(o), sorted(sh)]
            ks = _member_keys(notes, o, got[0], got[1])
            out["keys"][got[0]] = list(notes["keys"].get(got[0]) or ())
            return [round(float(g), 3), got[0], got[1], int(o), ks]
        res: Dict[str, Any] = {"tip": tip, "carry_stop": w.get("carry_stop"), "sp": sp}
        at: Dict[int, float] = {}
        for o, g in (w.get("touch") or ()):
            if float(g) <= BAND_SP and not is_own(int(o)):
                at[int(o)] = min(float(g), at.get(int(o), 9e9))
        for o, a in (w.get("carry") or ()):
            if float(a) <= first_step and not is_own(int(o)):
                at[int(o)] = min(float(a), at.get(int(o), 9e9))
        res["at"] = sorted((item(g, o) for o, g in at.items()), key=lambda it: (it[0], it[3]))
        carry = [(float(a), int(o)) for o, a in (w.get("carry") or ()) if not is_own(int(o)) and (CURVE_STOPS_AT_ANY_INK or name(int(o)))]
        if carry:
            a0 = min(a for a, _o in carry)
            res["carry"] = [item(a, o) for a, o in sorted(carry) if a <= a0 + first_step]
        else:
            res["carry"] = []
        beside = []
        for nid, p in places.items():
            if abs(p["cx"] - tx) <= CARRY_SP * sp:
                ks = list(notes["keys"].get(nid) or ())
                out["keys"][nid] = ks
                beside.append([nid, round(p["cx"], 1)] + ([round(p["ink"][0], 1), round(p["ink"][1], 1)] if p["ink"] else [None, None]) + [ks])
        res["beside"] = sorted(beside, key=lambda b: b[1])
        out[side] = res
    return out


def passed_note(w: Dict[str, Any], side: str, keys: Dict[str, List[str]], home_keys: Set[str]) -> Dict[str, Any]:
    """Round 4: the note of the arc's own staff the tip has just passed along the line (the last whose place stands behind the tip), how far the tip has
    gone past that note's OWN ink (staff spaces; negative = the tip still stands over the ink), and the next note outward (the other candidate) with the
    paper between the two notes' ink (his witness "the notes close together": recorded, chooses nothing). `{"note", "past_spaces", "next", "gap_spaces"}`;
    `{"refused": TWO_PASSED | PASSED_NO_INK}`; `{}` where no note of the staff stands behind the tip."""
    tip = w.get("tip")
    sp = float(w.get("sp") or 0.0)
    if not tip or sp <= 0:
        return {}
    tx = float(tip[0])
    dr = 1 if side == "right" else -1
    mine = [b for b in (w.get("beside") or ()) if set(keys.get(b[0]) or b[4] or ()) & home_keys]
    behind = [b for b in mine if (b[1] - tx) * dr <= 0]
    if not behind:
        return {}
    p = max(behind, key=lambda b: b[1] * dr)
    col = [b for b in mine if abs(b[1] - p[1]) < COLUMN_X_SP * sp]
    if len({b[0] for b in col}) > 1:
        return {"refused": TWO_PASSED, "candidates": sorted({b[0] for b in col})}
    ahead = sorted((b for b in mine if (b[1] - tx) * dr > 0), key=lambda b: b[1] * dr)
    nxt = ahead[0] if ahead else None
    if p[2] is None:
        return {"refused": PASSED_NO_INK, "candidates": [p[0]] + ([nxt[0]] if nxt else [])}
    outer = p[3] if dr == 1 else p[2]
    out = {"note": p[0], "past_spaces": round((tx - outer) * dr / sp, 3), "next": nxt[0] if nxt else None}
    if nxt and nxt[2] is not None:
        out["gap_spaces"] = round(((nxt[2] if dr == 1 else nxt[3]) - outer) * dr / sp, 3)
    return out


# ───────────────────────────── the rule, at the binder, for an end it left open ─────────────────────────────

def _one(items: Sequence[Sequence[Any]]) -> Tuple[Optional[Sequence[Any]], Set[str]]:
    """The notes a set of ink names: `(the item of the one note, {notes})`; None where the ink names no note or two (ink two heads share counts as
    both)."""
    ns = {it[1] for it in items if it[1]} | {n for it in items if it[2] == "shared" for n in it[4]}
    if len(ns) != 1:
        return None, ns
    return next(it for it in items if it[1]), ns


def decide_open_end(w: Dict[str, Any], keys: Dict[str, List[str]], home_keys: Set[str], side: Optional[str] = None) -> Dict[str, Any]:
    """THE RULE (module doc) on one open end's witness (`witness_of_run`'s side), round 4's order:
      1. ON ITS NOTE: note ink at the tip itself -- one note: that note (READ); two: open.
      2. JUST PAST ITS NOTE (Sean 2026-12-20: a slur ends on the last note its ink stands over, even if the tip runs a little past it): the note of the
         staff the tip has just passed (`passed_note`), its own ink passed by no more than `PASSED_SP` -- that note, GUESSED, the next note its other
         candidate. Two notes in that column, or a note with no ink of its own: open. Passed by more: on to 3.
      3. THE CARRIED CURVE (the tip out in the gap, short of the next note, or between two notes): the first ink the curve meets -- one note's: that
         note (GUESSED); ink that is no note's, two notes, another arc first, or nothing within `CARRY_SP`: open.
    Round 4: the look straight over or under the tip (round 2's step 2, reaching `OVER_SP`) is gone -- it had no boundary and bound two ties' runs to the
    wrong head (Breitkopf p1 Viola 17, Flute 12). Returns `{"note", "by", "gap_spaces", "how", "member_keys"}` (+ `past_spaces`, `other`, `gap_to_next_spaces`
    for step 2) or `{"refused", "candidates", "margin_spaces"}`. A note none of whose heads is of the arc's own staff (`home_keys`) is another staff's: open,
    never bound there."""
    def bind(it: Sequence[Any], by: str) -> Dict[str, Any]:
        if not set(keys.get(it[1]) or ()) & home_keys:
            return {"refused": OTHER_STAFF, "candidates": [it[1]], "margin_spaces": None}
        return {"note": it[1], "by": by, "gap_spaces": it[0], "how": it[2], "member_keys": list(it[4] or ())}
    at = (w.get("at") or []) if "at" in ORDER else []
    if any(it[1] or it[2] == "shared" for it in at):
        it, ns = _one(at)
        if it is None:
            return {"refused": TWO_NOTES, "candidates": sorted(ns), "margin_spaces": None, "part": "at"}
        return bind(it, BY_TOUCH)
    if "passed" in ORDER and side in ("left", "right"):
        pn = passed_note(w, side, keys, home_keys)
        if pn.get("refused"):
            return {"refused": pn["refused"], "candidates": pn.get("candidates") or [], "margin_spaces": None, "part": "passed"}
        if pn.get("note") is not None and float(pn["past_spaces"]) <= PASSED_SP:
            return {"note": pn["note"], "by": BY_PASSED, "gap_spaces": pn["past_spaces"], "how": "head", "member_keys": list(keys.get(pn["note"]) or ()),
                    "past_spaces": pn["past_spaces"], "other": pn.get("next"), "gap_to_next_spaces": pn.get("gap_spaces"),
                    "margin_spaces": round(PASSED_SP - float(pn["past_spaces"]), 3)}
    cs = w.get("carry") or []
    if not cs:
        return {"refused": NO_NOTE, "candidates": [], "margin_spaces": None}
    stop = w.get("carry_stop")
    if stop is not None and float(cs[0][0]) >= float(stop):
        return {"refused": OVER_ANOTHER_ARC, "candidates": [c[1] for c in cs if c[1]], "margin_spaces": round(float(stop) - float(cs[0][0]), 3)}
    it, ns = _one(cs)
    if it is None:
        return {"refused": TWO_NOTES if ns else OTHER_INK, "candidates": sorted(ns), "margin_spaces": None, "part": "carry"}
    return bind(it, BY_CARRY)


def member_of(member_keys: Sequence[str], heads: Sequence[Dict[str, Any]], usable: Any) -> Optional[Dict[str, Any]]:
    """The binder's head the end is, BY INK (round 2; round 1 chose by the ink centre else the BOX centre nearest the tip): the head of the arc's own
    staff, usable, among the keys the met ink names (`witness_of_run`: a head's own ink names that head; a stem or a beam names every head of its
    note). One head -- it; several boxes of ONE head (one `head_id`) -- the same head, the first key; two heads (a chord met at its stem) -- None:
    the end stays open, never chosen by nearness."""
    ks = set(member_keys)
    cand = [h for h in heads if not h.get("tip") and h["key"] in ks and (usable is None or usable(h["key"]))]
    if not cand:
        return None
    ids = {h.get("head_id") or h["key"] for h in cand}
    if len(ids) > 1:
        return None
    return sorted(cand, key=lambda h: h["key"])[0]


ASKED_NOT = ("edge",)
#: the binder's refusal "head-shaped ink nobody read stands at this end" (`arc_claim.UNREAD_INK_AT_END`; kept as a string: this module imports no pipeline)
UNREAD_INK_AT_END = "unread_ink_at_end"
#: the binder's refusal "two heads of one chord equally near this end" (`arc_claim`'s `chord_end_equidistant`)
CHORD_END_EQUIDISTANT = "chord_end_equidistant"


def fill_open_ends(b: Dict[str, Any], d: Dict[str, Any], heads: Sequence[Dict[str, Any]], usable: Any) -> Dict[str, Any]:
    """`page_arc_bind.closest_binder`'s result `b`, each end it left OPEN (`unbound`, not the system's edge) asked by the rule; an end it bound is never
    touched. `d["open_ends"]` is `witness_of_run`'s witness for the run's own two ends (an end that is a cut piece's inner end has none). An end the rule
    binds is `{"head", "by_rule", "open_end": BY_*, "open_end_gap_spaces", "was": <the refusal>, "candidates_was": ...}`; one it refuses keeps its refusal
    and gains `open_end_refused`. Never both ends on one note."""
    wit = d.get("open_ends") or {}
    keys = wit.get("keys") or {}
    home_keys = {h["key"] for h in heads if not h.get("tip")}
    if NEEDS_ONE_BOUND_END and not any((b.get(s_) or {}).get("head") is not None or (b.get(s_) or {}).get("edge") for s_ in ("left", "right")):
        # round 5: the reader finishes an arc the binder began -- a run neither of whose ends the binder bound (nor the system's edge) is no arc the
        # binder read on these notes; whether a run is a slur at all is not this reader's question (Breitkopf p1 Violin 16: a beam's ink, both ends
        # bound by this reader alone, written as a slur he never printed)
        for s_ in ("left", "right"):
            e = b.get(s_) or {}
            if e.get("unbound"):
                b[s_] = dict(e, open_end_refused=NO_END_BOUND)
        return b
    for s_ in ("left", "right"):
        e = b.get(s_) or {}
        if e.get("head") is not None or not e.get("unbound") or any(e.get(k) for k in ASKED_NOT):
            continue
        w = wit.get(s_)
        if not w:
            continue
        r = decide_open_end(w, keys, home_keys, s_)
        if CARRY_NEVER_PAST_UNREAD_HEAD and r.get("by") == BY_CARRY and e.get("unbound") == UNREAD_INK_AT_END:
            # round 5: the binder found head-shaped ink nobody read standing at this end ("cannot tell", `arc_claim.UNREAD_INK_AT_END`); the carried
            # curve is a guess and never turns that into an answer (rule 8). Ink AT the tip, or the note just passed, still reads it.
            r = {"refused": UNREAD_HEAD_AT_END, "candidates": [r["note"]] + [str(c) for c in (e.get("candidates") or ())], "margin_spaces": None}
        elif CARRY_NAMES_NO_CHORD_HEAD and r.get("by") == BY_CARRY and e.get("unbound") == CHORD_END_EQUIDISTANT:
            # round 5: the binder found the end at a CHORD, two of its heads equally near ("which head" -- and the head is the arc's kind: one pitch a
            # tie, two a slur). The carried curve names the note, never which of its heads (full-size Litolff p3 Clarinet 84: the upper tie, its
            # curve carried on, met the LOWER head first and was written as a slur that replaced his tie). Open. A curve that meets a chord where
            # the binder's question was not "which head" still binds it (full-size p2 Clarinet 12-13, his slur).
            r = {"refused": CHORD_HEAD_UNREAD, "candidates": [r["note"]] + [str(c) for c in (e.get("candidates") or ())], "margin_spaces": None}
        if r.get("note") is None:
            b[s_] = dict(e, open_end_refused=r.get("refused"), open_end_candidates=r.get("candidates"), open_end_margin_spaces=r.get("margin_spaces"))
            continue
        hd = member_of(r.get("member_keys") or keys.get(r["note"]) or (), heads, usable)
        if hd is None:
            b[s_] = dict(e, open_end_refused="note_not_usable_or_which_head_unread", open_end_candidates=[r["note"]])
            continue
        o_ = b.get("right" if s_ == "left" else "left") or {}
        if o_.get("head") is not None and (o_["head"] == hd["key"] or (hd.get("head_id") and hd.get("head_id") == next(
                (h.get("head_id") for h in heads if h["key"] == o_["head"]), None))):
            b[s_] = dict(e, open_end_refused="other_end_on_this_note", open_end_candidates=[hd["key"]])
            continue
        b[s_] = {"head": hd["key"], "by_rule": True, "open_end": r["by"], "open_end_how": r.get("how"), "open_end_gap_spaces": r.get("gap_spaces"),
                 "was": e.get("unbound"), "candidates_was": e.get("candidates"), "tip": w.get("tip")}
        if r["by"] == BY_PASSED:
            # round 4: the guess's other candidate (the next note outward) and his witness, the paper between the two notes -- recorded, choosing nothing
            b[s_].update(open_end_past_spaces=r.get("past_spaces"), open_end_other=r.get("other"), open_end_gap_to_next_spaces=r.get("gap_to_next_spaces"),
                         open_end_margin_spaces=r.get("margin_spaces"))
    return b


GUESSED_BY = (BY_CARRY, BY_PASSED)


def guessed_sides(entry: Dict[str, Any]) -> List[str]:
    """The ends of a written run bound by the carried curve or by the tip just past its note (GUESSED, blue)."""
    filled = entry.get("open_end") or {}
    return [s_ for s_ in ("left", "right") if filled.get(s_) in GUESSED_BY]


def guess_word(entry: Dict[str, Any]) -> str:
    """The blue words of a guessed run: the carried curve's where any end was carried, else the tip just past its note's."""
    filled = entry.get("open_end") or {}
    return GUESS_WORD if any(filled.get(s_) == BY_CARRY for s_ in ("left", "right")) else PASSED_WORD
