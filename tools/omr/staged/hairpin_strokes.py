"""ROADMAP 2.698 -- A HAIRPIN READ AS TWO STROKES MEETING AT A POINT, FROM ITS OWN INK (STAGED, GATHER page-wide pass; switch
`OMR_HAIRPIN_READ_BY_TWO_STROKES`, built OFF; ON it REPLACES the one-piece reader `hairpin_detection.detect_hairpins` in
`gather.gather_wedge_boxes`, round 2).

THE RULE, AS A MUSICIAN SAYS IT. A hairpin is two thin straight lines that meet at a point and open to one side, under its staff. It is
still a hairpin when a slur, a beam, a stem, a barline or the next hairpin touches it. Its kind is the side it opens to; its ends are the
point and the ends of its arms, read from the ink.
ROUND 2 (to stand alone): near the point the two arms run together as ONE stroke -- on a long thin hairpin for many spaces -- so the lines
meet in ink when the ink walked from the arms reaches where the lines are one arm's thickness apart, and each arm need be seen apart only
for half of where the arms stand apart (when nearer the point they are seen joined, a thin stroke); a stem or barline crossing that joined
stroke is set aside, not paper; a crescendo and a diminuendo printed mouth to mouth both stand, and both arms of each may be bent strokes
(each bend stands only when its other side is the other kind's arm); an arm's end hooking into a barline is cut off, not the arm; one line
is an arm of ONE hairpin -- of two reads sharing an arm, the more level one; an arm joined across a gap is a hypothesis, its two strokes are
offered beside it.
NEVER: a curve (each arm is straight from end to end, so a straight-looking stretch cut from a slur is not an arm); never two lines that
do not meet in ink at a point; never one stroke alone; never anything shorter than three spaces (the accent floor that exists, Sean
2026-12-26 Brahms p4 bar 68 "Accent"); never a line with a stem at both ends (a beam, `hairpin_detection.stem_joins`). Round 2's nevers:
never a point made of a notehead or a figure (the joined arms are thin); never a level line of more than two joined pieces offered as two
arms (a staff line); never one line the arm of two overlapping hairpins.

WHOSE RULING OWNS EACH VALUE. Kind and shape: Sean 2026-11-27, "a specific symbol with thinner ink that forms a v shape on its side"; 11-27
"Beams are thicker and are a single stroke". Length: 11-02 "Those short wedges are hairpins". Staff: 10-31 / 11-02, a hairpin is always
under its staff. Across a barline: 12-18, "That should just be 1 hairpin each". Read page-wide and claimed first: 10-30, 11-29 (CLAUDE.md
[3.4]). Ends from ink: CLAUDE.md [4.9].

WHY (the cause, the 2.661 dynamics study PART H). `hairpin_detection._search_bands` takes a hairpin only as ONE CONNECTED PIECE of ink. A
hairpin whose arm touches a beam, a slur, a stem, a word, the next hairpin or a barline is judged together with what it touches and is
dropped with no row. Every pass since 2.254 is another way of cutting the piece free; a slur along an arm, the next hairpin's mouth or a
barline near the mouth cannot be cut by any of them. Here the arms are followed as STROKES: every column's thin ink runs are chained into
strokes, each stroke is cut into its straight stretches, and two straight stretches whose lines meet at a point with ink there are a hairpin.

Every number is in staff spaces and is taken from code that exists, named beside it. They were set while looking at Brahms page 1 (the
2.661 study's prototype `hx_pairs.py`): under CLAUDE.md [4.7] a rule resting on them may only NARROW until another publisher confirms them.
"""
from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Dict, List, Optional, Sequence, Tuple

import numpy as np

ENV = "OMR_HAIRPIN_READ_BY_TWO_STROKES"
READER = "stroke_pairs"


def mode() -> str:
    """Built OFF: an ALLOW-list. "1"/"true"/"yes"/"on"/"replace" -> "replace": the strokes reader is the ONLY hairpin reader of
    `gather.gather_wedge_boxes` (round 2; Sean 2026-11-13 "no old reader beside the new one"). Anything else -> "" (OFF) -- the retired
    round-1 values "add" and "alone" included -- so a typo never switches a record onto an unpriced change."""
    v = os.environ.get(ENV, "").strip().lower()
    return "replace" if v in ("1", "true", "yes", "on", "replace") else ""


def enabled() -> bool:
    return bool(mode())


def row_detail(h: object) -> Dict[str, object]:
    """What a strokes read adds to its `Q.WEDGE_BOX` row: its two arms (page pixels, upper first), its point and its length -- all ink.
    Empty for a piece-of-ink read, so the OFF record is byte-identical."""
    if not isinstance(h, StrokeHairpin):
        return {}
    return {"read_by": READER, "arms_page": [[round(a, 6), round(b, 3)] for a, b in h.arms], "apex_x_page": round(h.apex_x, 2),
            "length_spaces": round(h.length_spaces, 3)}


#: an arm's ink is THIN: a column run thicker than this is other ink (lane 2.377 `ARMS_THIN_SP`)
THIN_SP = 0.45
#: an arm is STRAIGHT: rms of its ink off its line (lane 2.377 `ARMS_MAX_RMS_SP`)
STRAIGHT_RMS_SP = 0.04
#: ... and no column off its line by more than this
STRAIGHT_MAX_OFF_SP = 0.12
#: a piece shorter than this is not an arm (`hairpin_detection.REACH_LINE_SPACES`)
PIECE_MIN_SP = 1.5
#: the open end is at least this wide (`hairpin_detection.MIN_OPEN_SPACES`)
MOUTH_MIN_SP = 0.5
#: the accent floor: a hairpin is at least three spaces long (`hairpin_detection.STRAIGHT_ARMS_MIN_W_SP`; Sean 12-26 "Accent")
WHOLE_MIN_SP = 3.0
#: the hairpin's middle line is near level (lane 2.377 `ARMS_MAX_AXIS_DEG`)
AXIS_MAX_DEG = 8.0
#: the lines meet within this of the arms' narrow end, or within APEX_SHARE of the length
APEX_REACH_SP = 1.5
APEX_SHARE = 0.4
#: ... and an arm may reach back past where the lines meet by at most this (on a long hairpin the two arms run together into one stroke near
#: the point, so the line fitted to the joined upper arm meets the lower one a little inside the point)
APEX_BACK_SP = 0.5
APEX_BACK_SHARE = 0.15                  # round 1: Brahms p1 right re-read 49 -> 53, Novello p4/p5 looked at, 0 new reads that are not hairpins
#: the point is followed along the middle line's ink at most this far past where the lines meet (further, the ink is another mark's);
#: on a long thin hairpin the two arms run together for longer before the point
TIP_FOLLOW_SP = 2.0
TIP_FOLLOW_SHARE = 0.4                  # round 1: Flute bar 8 point 1128 -> 1004 (printed 1004), Cello bar 70 (p4) +5.3 -> 0 sp
#: a stroke that is two straight lines meeting at a corner (a `<` running into a `>`) may lend each line as an arm, only to a pair of
#: hairpins of opposite kinds that share it (round 1: on -- the `<>` of Brahms bar 11; without the pair rule it invents two, a slur over an accent and a slur under "arco")
MOUTH_TO_MOUTH = True
#: a stroke cut into pieces that all lie on one line is one arm (round 1: on -- the 30-space crescendos of Brahms bar 8)
COLLINEAR_PIECES_ARE_ONE = True
#: the point found by walking the ink out from the arms' narrow end (round 1: OFF -- it read a tie's end and an arm as a crescendo, Brahms p4)
POINT_BY_INK_WALK = False
#: the point may lie as far past the arms' narrow end as the arms run together (round 1: on -- Brahms p1 right re-read 54 -> 57)
APEX_REACH_FROM_MERGE = True
#: ... and the point's ink is walked across a gap of at most this (a barline or stem set aside; `hairpin_detection.REACH_REJOIN_SPACES`)
POINT_GAP_SP = 0.5
#: the lines may meet any distance past the arms when the ink runs on unbroken to within this of where they meet (round 2: on -- Novello p4
#: piece reads re-read 19 -> 21 of 20 places, Brahms p1 right 57 -> 58, Litolff 0 inventions)
POINT_INK_MEETS_SP = 1.0
#: ROUND 2 (the replacement path). The two lines meet IN INK when the ink walked from the arms' narrow end reaches a column where the two
#: lines are no further apart than one arm's thickness -- however far past the arms that is: on a long thin hairpin the arms run together
#: for many spaces before the point (Brahms p1 Bassoon 8, Horn 8). Scale-free: the test is the arms' own thickness, not a count of spaces.
POINT_MEETS_BY_THICKNESS = True
#: ... and when the arms' narrow end is itself already where the lines are one thickness apart, the arms' own ink is the point's ink
#: (Brahms p1 Cello 12: an upper arm running on to the point)
POINT_IN_ARM_INK = True
#: each arm is seen apart for at least half of the stretch where the two arms stand apart (from where they are one thickness apart to the
#: mouth), not half the whole length: where they run together they are one stroke, seen as the point's ink
ARMS_HALF_OF_APART = True
#: a crescendo and a diminuendo printed mouth to mouth (or point to point) share the column where they meet: two hairpins, both kept, when
#: they share at most this much of the shorter one's width (Brahms p1 Flute 11, Viola 16)
SHARED_END_MAX_SHARE = 0.25
#: both arms of a hairpin may be corner lines (a `<>` printed as two bent strokes, Brahms p1 Bassoon 11): each corner line stands only
#: when its stroke's other side is an arm of the other kind's hairpin (the pair rule, for every corner line)
CORNER_BOTH_ARMS = True
#: ... or the share of inked columns counts a column where a stem or barline was set aside (a vertical stroke crossing the joined arms) as
#: ink, never as paper (Brahms p1 Cello 17)
POINT_VERTICAL_SET_ASIDE = True
#: a stroke whose worst column is at its very end (an arm's end hooking into a barline, a stem or a blot) loses that end, not its middle:
#: the straight stretch is kept whole (Brahms p1 Bassoon 15)
TRIM_END_HOOKS = True
HOOK_SP = 0.3
#: one straight line is an arm of ONE hairpin: of two reads that share an arm and overlap, the one whose arms end together at its mouth,
#: else the one lying more level along the staff (its middle line nearer level), is the hairpin; the other paired that arm with a slur's
#: end or another mark's line (Brahms p1 Bassoon 11, Violin 11; Novello p4 a long rising line)
SHARED_ARM_MORE_LEVEL = True
#: ... first the one whose two arms END TOGETHER at its mouth, when the two reads differ in that by more than this
MOUTH_TIE_SP = 0.5
#: an arm going on behind other ink is a HYPOTHESIS: the two strokes a join was made from are offered too, beside the joined arm (a joined
#: point stroke is not an upper arm: Novello p5) -- only for a join of at most this many strokes (0 = not offered; a long level line of
#: many pieces is a staff line or a beam, never two arms' worth of hairpin)
KEEP_JOIN_PARTS_MAX = 2
#: a stroke goes on across a gap of at most this (the prototype's GAP)
GAP_SP = 0.3
#: the pixels this far either side of a stem or barline set aside are set aside with it (its ragged edge), 0 = only the vertical itself
VERTICAL_EDGE_PX = 1
#: the two arms lie over one another for at least this
OVERLAP_SP = 1.2
#: the robust line fit leaves out this share of a long stroke's worst columns
TRIM = 0.15
#: a stroke whose one straight stretch covers this share of it is WHOLE (an arm, not a piece of a curve)
WHOLE_STROKE_SHARE = 0.85
#: a stroke shorter than this is not cut
JOINABLE_SP = 1.0
#: an arm goes on behind other ink: two whole strokes on one line, no further apart than this, within JOIN_DEG and JOIN_OFF_SP
JOIN_GAP_SP = 4.0
JOIN_DEG = 1.0
JOIN_OFF_SP = 0.12
#: the ink at the point covers this share of the columns between the narrow end and where the lines meet
POINT_INK_SHARE = 0.8


@dataclass(frozen=True)
class StrokeHairpin:
    """One hairpin read by its two strokes, in PAGE pixels. The box is the arms' own extent (ink), not a piece of ink's bounding box.
    `arms` are the two lines (slope, intercept) in page pixels, upper first; `apex_x` the point; `length_spaces` point to mouth."""

    staff_index: int
    kind: str
    x: int
    y: int
    width: int
    height: int
    open_spaces: float
    outline_rms_spaces: float
    arms: Tuple[Tuple[float, float], Tuple[float, float]]
    apex_x: float
    length_spaces: float


def _col_runs(band: np.ndarray) -> List[List[Tuple[int, int]]]:
    """per column: the half-open ink runs (y0, y1)."""
    h, w = band.shape
    b = (band > 0).astype(np.int8)
    d = np.diff(np.vstack([np.zeros((1, w), np.int8), b, np.zeros((1, w), np.int8)]), axis=0)
    sc, sr = np.nonzero((d == 1).T)
    ec, er = np.nonzero((d == -1).T)
    out: List[List[Tuple[int, int]]] = [[] for _ in range(w)]
    for c, s, e in zip(sc.tolist(), sr.tolist(), er.tolist()):
        out[c].append((s, e))
    return out


def strokes(band: np.ndarray, sp: float) -> List[Dict[str, list]]:
    """Every column's THIN ink runs chained into strokes. A stroke goes on while its ink goes on (a gap of at most GAP_SP); where it
    thickens into other ink the run is not thin and the stroke pauses there."""
    thin = max(2, int(round(THIN_SP * sp)))
    gap = max(1, int(round(GAP_SP * sp)))
    active: List[Dict[str, list]] = []
    done: List[Dict[str, list]] = []
    for x, rs in enumerate(_col_runs(band)):
        if not rs:
            continue
        used = set()
        for (s, e) in rs:
            if e - s > thin:
                continue
            yc = (s + e - 1) / 2.0
            best = None
            for i, t in enumerate(active):
                if i in used:
                    continue
                dx = x - t["x"][-1]
                if dx < 1 or dx > gap + 1:
                    continue
                dy = abs(yc - t["y"][-1])
                if dy <= 1.6 + 0.35 * (dx - 1) and (best is None or dy < best[0]):
                    best = (dy, i)
            if best is None:
                active.append({"x": [x], "y": [yc], "t": [e - s]})
                used.add(len(active) - 1)
            else:
                t = active[best[1]]
                t["x"].append(x)
                t["y"].append(yc)
                t["t"].append(e - s)
                used.add(best[1])
        keep = []
        for t in active:
            (keep if x - t["x"][-1] <= gap + 1 else done).append(t)
        active = keep
    return done + active


def _fit(xs: np.ndarray, ys: np.ndarray) -> Tuple[float, float, float, np.ndarray]:
    a, b = np.polyfit(xs, ys, 1)
    res = np.abs(ys - (a * xs + b))
    if len(xs) >= 12:
        k = res <= np.quantile(res, 1.0 - TRIM)
        if k.sum() >= 6:
            a, b = np.polyfit(xs[k], ys[k], 1)
            r2 = np.abs(ys[k] - (a * xs[k] + b))
            return float(a), float(b), float(np.sqrt((r2 ** 2).mean())), res
    return float(a), float(b), float(np.sqrt((res ** 2).mean())), res


def straight_pieces(t: Dict[str, list], sp: float) -> List[Dict[str, float]]:
    """A stroke cut into its STRAIGHT stretches: a slur breaks into short pieces of changing tilt; an arm stays one piece (WHOLE)."""
    xs = np.asarray(t["x"], float)
    ys = np.asarray(t["y"], float)
    th = np.asarray(t["t"], float)
    out: List[Dict[str, float]] = []
    span = xs[-1] - xs[0] + 1

    def rec(i: int, j: int) -> None:
        if xs[j - 1] - xs[i] + 1 < JOINABLE_SP * sp or j - i < 6:
            return
        a, b, rms, res = _fit(xs[i:j], ys[i:j])
        if rms <= STRAIGHT_RMS_SP * sp and res.max() <= STRAIGHT_MAX_OFF_SP * sp:
            out.append({"x0": xs[i], "x1": xs[j - 1], "a": a, "b": b, "rms": rms / sp, "th": float(np.median(th[i:j]))})
            return
        k = i + int(np.argmax(res))
        if TRIM_END_HOOKS and (k <= i + 2 or k >= j - 3) and (i, j) == (0, len(xs)):
            # the stroke's worst column is at one end: without at most HOOK_SP of that end, is the rest straight?
            n_hook = max(1, int(round(HOOK_SP * sp)))
            for cut in range(1, n_hook + 1):
                ii, jj = (i + cut, j) if k <= i + 2 else (i, j - cut)
                if jj - ii < 6:
                    break
                a2, b2, rms2, res2 = _fit(xs[ii:jj], ys[ii:jj])
                if rms2 <= STRAIGHT_RMS_SP * sp and res2.max() <= STRAIGHT_MAX_OFF_SP * sp:
                    out.append({"x0": xs[ii], "x1": xs[jj - 1], "a": a2, "b": b2, "rms": rms2 / sp, "th": float(np.median(th[ii:jj]))})
                    return
        if k <= i + 2 or k >= j - 3:
            k = (i + j) // 2
        rec(i, k)
        rec(k, j)

    rec(0, len(xs))
    if COLLINEAR_PIECES_ARE_ONE and len(out) > 1:
        # a long arm on a scanned page bows a little and is cut into pieces that all lie on ONE line (each next piece within JOIN_DEG of the
        # last and starting on its line within JOIN_OFF_SP): it is one arm, not the pieces of a curve
        ps = sorted(out, key=lambda p: p["x0"])
        one = all(abs(np.degrees(np.arctan(p["a"])) - np.degrees(np.arctan(q["a"]))) <= JOIN_DEG and
                  abs((p["a"] * q["x0"] + p["b"]) - (q["a"] * q["x0"] + q["b"])) <= JOIN_OFF_SP * sp for p, q in zip(ps, ps[1:]))
        if one:
            k = (xs >= ps[0]["x0"]) & (xs <= ps[-1]["x1"])
            a, b, rms, _res = _fit(xs[k], ys[k])
            out = [{"x0": ps[0]["x0"], "x1": ps[-1]["x1"], "a": a, "b": b, "rms": max(p["rms"] for p in ps), "th": float(np.median(th[k]))}]
    for p in out:
        p["whole"] = (len(out) == 1) and (p["x1"] - p["x0"] + 1) >= WHOLE_STROKE_SHARE * span
    return out


def join_arms(segs: Sequence[Dict[str, float]], sp: float) -> List[Dict[str, float]]:
    """An arm goes on behind other ink: two WHOLE straight strokes on ONE line (same tilt within JOIN_DEG, the second starting on the
    first's line within JOIN_OFF_SP, no further apart than JOIN_GAP_SP) are one arm."""
    segs = sorted([dict(p) for p in segs if p["whole"]], key=lambda p: p["x0"])
    changed = True
    while changed:
        changed = False
        for i, p in enumerate(segs):
            for j, q in enumerate(segs):
                if i == j or q["x0"] <= p["x1"] or q["x0"] - p["x1"] > JOIN_GAP_SP * sp:
                    continue
                if abs(np.degrees(np.arctan(p["a"])) - np.degrees(np.arctan(q["a"]))) > JOIN_DEG:
                    continue
                xm = (p["x1"] + q["x0"]) / 2.0
                if abs((p["a"] * xm + p["b"]) - (q["a"] * xm + q["b"])) > JOIN_OFF_SP * sp:
                    continue
                xs = np.array([p["x0"], p["x1"], q["x0"], q["x1"]], float)
                ys = np.array([p["a"] * p["x0"] + p["b"], p["a"] * p["x1"] + p["b"], q["a"] * q["x0"] + q["b"], q["a"] * q["x1"] + q["b"]])
                a, b = np.polyfit(xs, ys, 1)
                if np.abs(ys - (a * xs + b)).max() > JOIN_OFF_SP * sp:
                    continue
                segs = [s for k, s in enumerate(segs) if k not in (i, j)] + [
                    {"x0": p["x0"], "x1": q["x1"], "a": float(a), "b": float(b), "rms": max(p["rms"], q["rms"]), "th": (p["th"] + q["th"]) / 2,
                     "whole": True, "joined": True, "parts": p.get("parts", [p]) + q.get("parts", [q])}]
                changed = True
                break
            if changed:
                break
    if KEEP_JOIN_PARTS_MAX:
        extra = []
        for p in segs:
            if 2 <= len(p.get("parts", ())) <= KEEP_JOIN_PARTS_MAX:
                extra += [dict(q, kept_part=True) for q in p["parts"]]
        segs = segs + extra
    for p in segs:
        p.pop("parts", None)
    return segs


def _joined_share(band: np.ndarray, a: float, b: float, x_from: float, x_to: float, arm: float) -> float:
    """the share of the columns from x_from to x_to where the ink on the line (a, b) is ONE thin stroke: ink within an arm's thickness of
    the line, and no more than two arms' thickness of ink within two arms of it (the two arms joined, never a notehead or a figure)."""
    h, w = band.shape
    x0, x1 = sorted((int(round(x_from)), int(round(x_to))))
    x0, x1 = max(0, x0), min(w - 1, x1)
    if x1 - x0 < 2:
        return 1.0
    r, r2 = int(arm) + 1, int(2 * arm) + 2
    on = 0
    for x in range(x0, x1 + 1):
        y = int(round(a * x + b))
        if 0 <= y < h and band[max(0, y - r):min(h, y + r + 1), x].any():
            on += int((band[max(0, y - r2):min(h, y + r2 + 1), x] > 0).sum()) <= 2 * arm + 2
    return on / float(x1 - x0 + 1)


def read_band(band: np.ndarray, sp: float, vertical: Optional[np.ndarray] = None) -> List[Dict[str, float]]:
    """The hairpins of ONE staff's band (band pixels). Two straight arms, one over the other, whose lines meet at a point just past their
    narrow end, opening to both sides of a near-level middle line, with ink at the point, are a hairpin; its kind is the side it opens to;
    its point is followed along the ink; its mouth is the arms' wide end. One hairpin per place: the longest of the finds that share
    columns and rows."""
    segs: List[Dict[str, float]] = []
    corners: List[Dict[str, float]] = []
    for n, t in enumerate(strokes(band, sp)):
        if t["x"][-1] - t["x"][0] + 1 >= JOINABLE_SP * sp:
            ps = straight_pieces(t, sp)
            segs += ps
            if MOUTH_TO_MOUTH and len(ps) == 2:
                a, b = sorted(ps, key=lambda p: p["x0"])
                if min(a["x1"] - a["x0"], b["x1"] - b["x0"]) + 1 >= PIECE_MIN_SP * sp and np.sign(a["a"]) != np.sign(b["a"]):
                    corners += [dict(a, corner=n, side=0), dict(b, corner=n, side=1)]
    segs = [p for p in join_arms(segs, sp) if p["x1"] - p["x0"] + 1 >= PIECE_MIN_SP * sp] + corners
    h, w = band.shape
    finds: List[Dict[str, float]] = []
    for i, A in enumerate(segs):
        for j, B in enumerate(segs):
            if i == j or ("corner" in A and "corner" in B and (not CORNER_BOTH_ARMS or A["corner"] == B["corner"])):
                continue
            lo, hi = max(A["x0"], B["x0"]), min(A["x1"], B["x1"])
            if hi - lo < OVERLAP_SP * sp:
                continue
            mid = (lo + hi) / 2.0
            if not (A["a"] * mid + A["b"] < B["a"] * mid + B["b"]):          # A is the upper arm
                continue
            opening = B["a"] - A["a"]
            if abs(opening) < 1e-4:
                continue
            st, sb = A["a"], B["a"]
            axis = (st + sb) / 2.0
            if abs(np.degrees(np.arctan(axis))) > AXIS_MAX_DEG:
                continue
            if not (np.sign(sb) != np.sign(st) or min(abs(sb), abs(st)) < 0.25 * abs(opening)):
                continue
            x_apex = (A["b"] - B["b"]) / opening
            cres = opening > 0
            u0, u1 = min(A["x0"], B["x0"]), max(A["x1"], B["x1"])
            narrow, wide = (u0, u1) if cres else (u1, u0)
            beyond = (narrow - x_apex) if cres else (x_apex - narrow)
            length = abs(wide - x_apex)
            if beyond < -max(APEX_BACK_SP * sp, APEX_BACK_SHARE * length):      # an arm reaching back past the point: only along the point's own ink
                continue
            if length < WHOLE_MIN_SP * sp:
                continue
            arm = (A["th"] + B["th"]) / 2.0
            reach = max(APEX_REACH_SP * sp, APEX_SHARE * length)
            if APEX_REACH_FROM_MERGE:
                # near the point the two arms are closer than one arm's thickness and run together as ONE stroke: they are seen apart only
                # from where they are a thickness apart, so the lines may meet that far (and half a space) beyond the arms' narrow end
                reach = max(reach, arm / abs(opening) + 0.5 * sp)
            if beyond > reach and POINT_INK_MEETS_SP > 0:
                # ... or further, when the ink between the arms runs on unbroken from their narrow end to within POINT_INK_MEETS_SP of where
                # the lines meet (a long thin hairpin whose arms run together for several spaces: Novello)
                _r, _mb, _st = int((A["th"] + B["th"]) / 2.0) + 1, (A["b"] + B["b"]) / 2.0, (-1 if cres else 1)
                _gap, _miss, _x, _end = max(2, int(round(POINT_GAP_SP * sp))), 0, int(round(narrow)), int(round(narrow))
                while 0 <= _x + _st < w and _miss <= _gap:
                    _x += _st
                    _yc = int(round(axis * _x + _mb))
                    if 0 <= _yc < h and band[max(0, _yc - _r):min(h, _yc + _r + 1), _x].any():
                        _miss, _end = 0, _x
                    else:
                        _miss += 1
                if abs(_end - x_apex) <= POINT_INK_MEETS_SP * sp:
                    reach = beyond
                elif POINT_MEETS_BY_THICKNESS and (_end - (x_apex + (arm / abs(opening)) * (1 if cres else -1))) * _st >= 0:
                    reach = beyond          # the ink runs on from the arms to where the two lines are one arm's thickness apart
            if beyond > reach:
                continue
            apart = length
            if ARMS_HALF_OF_APART:
                # ... only where, nearer the point than that, the two arms ARE seen joined: a thin stroke on the middle line over the half of
                # that stretch nearest the arms (a notehead or a figure there is not the joined arms)
                _xm = x_apex + (arm / abs(opening)) * (1 if cres else -1)
                if _joined_share(band, (A["a"] + B["a"]) / 2.0, (A["b"] + B["b"]) / 2.0, _xm, (_xm + x_apex) / 2.0, arm) >= POINT_INK_SHARE:
                    apart = min(length, max(0.0, abs(wide - x_apex) - arm / abs(opening)))
            if min(A["x1"] - A["x0"], B["x1"] - B["x0"]) < 0.5 * apart:
                continue
            mouth = abs((sb * wide + B["b"]) - (st * wide + A["b"])) + arm
            if mouth < MOUTH_MIN_SP * sp:
                continue
            r = int(arm) + 1
            mid_b = (A["b"] + B["b"]) / 2.0
            if POINT_BY_INK_WALK:
                # the point is where its ink ends: from the arms' narrow end, walk outward along the middle line while the ink goes on; the
                # two lines must meet IN INK -- the walk reaches the column where the arms come within one arm's thickness of each other
                step = -1 if cres else 1
                x_meet = x_apex - step * (arm / abs(opening))          # where the two lines are one arm's thickness apart
                tip, miss, x = int(round(narrow)), 0, int(round(narrow))
                while 0 <= x + step < w and miss <= 2:
                    x += step
                    yc = int(round(axis * x + mid_b))
                    if 0 <= yc < h and band[max(0, yc - r):min(h, yc + r + 1), x].any():
                        miss, tip = 0, x
                    else:
                        miss += 1
                if (tip - x_meet) * step < -1:                         # the ink stops before the lines meet: two lines not joined at a point
                    continue
                if (tip - x_apex) * step > max(TIP_FOLLOW_SP * sp, TIP_FOLLOW_SHARE * length):
                    tip = int(round(x_apex))                           # ink that goes on far past the point is another mark's
            else:
                # ink at the point: from the narrow end to where the lines meet, the joined arms lie on the middle line
                x_from = x_apex
                if APEX_REACH_FROM_MERGE:
                    # ... from the narrow end to where the lines are one arm's thickness apart (nearer the point than that they are one stroke,
                    # and a line fitted to a scanned arm that bows a little meets the other a little beyond the real point)
                    x_meet = x_apex + (arm / abs(opening)) * (1 if cres else -1)
                    if (narrow - x_meet) * (1 if cres else -1) > 0:
                        x_from = x_meet
                    elif POINT_IN_ARM_INK:
                        x_from = narrow             # the arms' own ink already reaches where the lines are one thickness apart
                a_x, b_x = sorted((int(round(x_from)), int(round(narrow))))
                a_x, b_x = max(0, a_x), min(w - 1, b_x)
                if b_x - a_x >= 2:
                    on = 0
                    for x in range(a_x, b_x + 1):
                        yc = int(round(axis * x + mid_b))
                        _here = bool(0 <= yc < h and band[max(0, yc - r):min(h, yc + r + 1), x].any())
                        on += bool(_here or (0 <= yc < h and POINT_VERTICAL_SET_ASIDE and vertical is not None and
                                             vertical[max(0, yc - r):min(h, yc + r + 1), x].any()))
                    if on / float(b_x - a_x + 1) < POINT_INK_SHARE:
                        continue
                # the point followed along the ink, never far past where the lines meet (ink that goes on is another mark's)
                x_start = narrow if APEX_REACH_FROM_MERGE else x_apex     # the point is the end of the ink walked from the arms, never paper
                tip, step, miss, x = int(round(x_start)), (-1 if cres else 1), 0, int(round(x_start))
                gap_ok = max(2, int(round(POINT_GAP_SP * sp))) if APEX_REACH_FROM_MERGE else 2    # a stem or barline set aside leaves a gap
                while 0 <= x + step < w and miss <= gap_ok:
                    x += step
                    yc = int(round(axis * x + mid_b))
                    if 0 <= yc < h and band[max(0, yc - r):min(h, yc + r + 1), x].any():
                        miss, tip = 0, x
                    else:
                        miss += 1
                if abs(tip - x_apex) > max(TIP_FOLLOW_SP * sp, TIP_FOLLOW_SHARE * length):
                    tip = int(round(x_apex))
            xa, xb = ((max(0, min(tip, int(narrow))), int(wide)) if cres else (int(wide), min(w - 1, max(tip, int(narrow)))))
            xx = np.array([xa, xb], float)
            y0 = float(np.min(st * xx + A["b"])) - arm / 2
            y1 = float(np.max(sb * xx + B["b"])) + arm / 2
            finds.append({"kind": "crescendo" if cres else "diminuendo", "x0": xa, "x1": xb, "y0": int(y0), "y1": int(np.ceil(y1)),
                          "open": mouth / sp, "len": length / sp, "rms": max(A["rms"], B["rms"]),
                          "arms": ((A["a"], A["b"]), (B["a"], B["b"])), "apex": float(x_apex),
                          "corner": next(((P["corner"], P["side"]) for P in (A, B) if "corner" in P), None),
                          "corners": [(P["corner"], P["side"]) for P in (A, B) if "corner" in P],
                          "mouth_ends": abs((A["x1"] - B["x1"]) if cres else (A["x0"] - B["x0"]))})
    if corners:
        # a corner arm stands only when the stroke's OTHER side is the arm of a hairpin of the other kind: a crescendo and a diminuendo
        # printed mouth to mouth (or point to point) share that stroke; a slur's bend never makes two hairpins of opposite kinds
        have = {(c, f["kind"]) for f in finds for c in f["corners"]}
        finds = [f for f in finds if all(((c[0], 1 - c[1]), "diminuendo" if f["kind"] == "crescendo" else "crescendo") in have
                                         for c in f["corners"])]
    if SHARED_ARM_MORE_LEVEL:
        def _better(f, g):
            # the read whose two arms end together at its mouth (an arm of the other ran on past it: another mark's line); where both
            # end within MOUTH_TIE_SP of together, the one lying more level along the staff
            if abs(f["mouth_ends"] - g["mouth_ends"]) > MOUTH_TIE_SP * sp:
                return f["mouth_ends"] < g["mouth_ends"]
            return abs(f["arms"][0][0] + f["arms"][1][0]) <= abs(g["arms"][0][0] + g["arms"][1][0])
        drop = set()
        for i, f in enumerate(finds):
            for j, g in enumerate(finds):
                if j <= i or not (set(f["arms"]) & set(g["arms"])):
                    continue
                ov = min(f["x1"], g["x1"]) - max(f["x0"], g["x0"])
                if ov <= SHARED_END_MAX_SHARE * min(f["x1"] - f["x0"], g["x1"] - g["x0"]):
                    continue
                drop.add(j if _better(f, g) else i)
        finds = [f for k, f in enumerate(finds) if k not in drop]
    finds.sort(key=lambda f: -(f["x1"] - f["x0"]))
    out: List[Dict[str, float]] = []
    for f in finds:
        if not any(min(o["x1"], f["x1"]) > max(o["x0"], f["x0"]) and min(o["y1"], f["y1"]) > max(o["y0"], f["y0"]) - 0.3 * sp and
                   not (o["kind"] != f["kind"] and min(o["x1"], f["x1"]) - max(o["x0"], f["x0"]) <=
                        SHARED_END_MAX_SHARE * min(o["x1"] - o["x0"], f["x1"] - f["x0"])) for o in out):
            out.append(f)
    return out


def read_page(page_ink: np.ndarray, blanked: np.ndarray, staves: Sequence[Dict[str, float]],
              refused: Optional[list] = None) -> List[StrokeHairpin]:
    """Every staff's band (`hairpin_detection._band_bounds`, the reader's own), on the blanked ink with vertical strokes of
    `REACH_VERTICAL_SPACES` or more set aside (stems and barlines cross an arm; they are not part of it). `page_ink` is ink-non-zero.
    A find with a stem at both ends is a beam (`stem_joins`), never a hairpin: it is put in `refused` as `(read, left stem, right stem)` (the
    old reader's not-a-beam refusal, which gather files), never dropped silently (CLAUDE.md [4.2])."""
    import cv2
    from .. import hairpin_detection as HD
    if not staves:
        return []
    sps = sorted(float(s["spacing"]) for s in staves)
    spm = sps[len(sps) // 2]
    vk = cv2.getStructuringElement(cv2.MORPH_RECT, (1, max(3, int(round(HD.REACH_VERTICAL_SPACES * spm)))))
    vert = cv2.morphologyEx(page_ink, cv2.MORPH_OPEN, vk)
    if VERTICAL_EDGE_PX > 0:
        # a stem's or barline's ragged edge (a pixel or two beside the vertical, too short to be opened away) is the vertical's, never the
        # end of an arm that stops short of it (Brahms p1 Viola 15: an arm ending 4 px before a barline was chained to its edge)
        hk = cv2.getStructuringElement(cv2.MORPH_RECT, (2 * VERTICAL_EDGE_PX + 1, 1))
        ink = cv2.subtract(blanked, cv2.dilate(vert, hk))
    else:
        ink = cv2.subtract(blanked, vert)
    ordered = sorted(staves, key=lambda s: s["bottom"])
    out: List[StrokeHairpin] = []
    for i, s in enumerate(ordered):
        top, bot = HD._band_bounds(ordered, i)
        sp = float(s["spacing"])
        if bot - top < 4:
            continue
        for f in read_band(ink[top:bot, :], sp, vert[top:bot, :]):
            jl, jr = HD.stem_joins(page_ink, f["x0"], top + f["y0"], f["x1"] - f["x0"] + 1, f["y1"] - f["y0"] + 1, sp)
            (ua, ub), (la, lb) = f["arms"]
            h = (StrokeHairpin(staff_index=int(s["index"]), kind=str(f["kind"]), x=int(f["x0"]), y=int(top + f["y0"]),
                                     width=int(f["x1"] - f["x0"] + 1), height=int(f["y1"] - f["y0"] + 1), open_spaces=float(f["open"]),
                                     outline_rms_spaces=float(f["rms"]), arms=((float(ua), float(ub + top)), (float(la), float(lb + top))),
                                     apex_x=float(f["apex"]), length_spaces=float(f["len"])))
            if jl >= HD.STEM_JOIN_MIN_SPACES and jr >= HD.STEM_JOIN_MIN_SPACES:
                if refused is not None:
                    refused.append((h, jl, jr))
                continue
            out.append(h)
    return out


def overlaps(a: Sequence[float], b: Sequence[float]) -> bool:
    """two page boxes (x0, y0, x1, y1) share area."""
    return min(a[2], b[2]) > max(a[0], b[0]) and min(a[3], b[3]) > max(a[1], b[1])


# ── ROUND 4: the hairpin's claim never takes another mark's ink ───────────────────────────────────────────────────────────────────────────
# CAUSE (round 3's real GATHER read, Brahms p1 Flute bar 8, measured on the ON record's claim rows and the re-cut cell stroke maps): the strokes
# reader reads the printed crescendo under the Flute staff (a gain: Sean, hairpin-cresc), but its upper arm runs along the underside of the
# beam of the third eighth group and its lower arm touches a long slur below, so the cell's stroke map holds the arms, the beam and the slur as
# ONE stroke (`cell/1/0/0/0` stroke 40, 27.6 x 3.2 spaces). The claim (`gather.gather_hairpin_claim` -> `arc_claim.claim_pixels_on`) takes
# a stroke WHOLE once half its ink lies along the arms; 56% did, so the hairpin took the beam and the slur too. ADJUDICATE's beam rule (2.365)
# releases a beam's ink from every claim except a hairpin trace's (the stroke map cannot tell a beam from two arms run together near the
# point), so the beam count found its beam held, refused "no beam" honestly (rule 8), and six beamed eighths were written as quarters.
# The ink the readout counted as "beam taken" elsewhere on p1 (8,702 px) is a different thing: hairpin arms the detector had boxed as beams,
# which the hairpin now rightly claims back (`benchmarks/loss-ledger-2601-2026-12/FINDINGS.md`, round 4).
# THE RULE, as a musician says it: a hairpin's arm is a thin line opening from its point. The hairpin owns a stroke only when that stroke's ink
# lies along its arms; ink off the arms longer than half a staff space is another mark the arm touches -- a beam (a thick straight stroke
# joining stems), a slur, a word's letters -- and the hairpin MARKS that stroke as shared (a crossing, its own on-arm pixels counted) and never
# takes it: the stroke is left to the beam, slur and word readers. Read from the stroke's own ink, never from a box.
# NEVER: the arm's own soft edge or rounded end (within `hairpin_reach.WORD_ARM_BAND_SPACES` of the arm's line, the word cut's band for the
# same edge; measured: the longest such piece on the four round-3 pages is a quarter space, Litolff p8's arm ends); never a stroke because
# a box or a detector's class says it is a beam.
# MEASURED (round-3 ON records, every claimed stroke of Brahms p1, p4, Litolff p8, Novello p8: 210 + 40 + 2 + 25, all re-cut box for box):
# four strokes hold a piece off the arms of 0.75 spaces or more (Flute 8: the slur 21.6 sp and the beam 6.2 sp, thick 0.69 sp; Viola 15:
# a slur 2.9 sp; Clarinet 73 (p4): a slur 7.2 and 3.8 sp, and a 0.75 sp blob); every other stroke's longest is 0.25 sp or none.
#: a stroke pixel farther than this from both arms' lines is OFF the arms (`hairpin_reach.WORD_ARM_BAND_SPACES`: the arms' soft edge and the
#: scan's wander are the arm's)
OFF_ARMS_BAND_SP = 0.35
#: a connected piece of off-arm ink at least this long (its longer side) is ANOTHER MARK's ink: about a letter's height and the shortest gap a
#: beam joins; the arm's own ragged end measured a quarter space at most (above)
OTHER_MARK_MIN_SP = 0.5
#: ROUND 4 knob (the switch's own rule; ON with the switch)
CLAIM_NOT_OTHER_MARKS = True


def other_mark_piece(mask: np.ndarray, x0: int, y0: int, scale: float, cell_box: Sequence[float], up: float, segs: Sequence[Sequence[float]],
                     spacing: float) -> Optional[Dict[str, float]]:
    """The longest piece of one stroke's ink lying OFF a hairpin's arms, when it is another mark's (`OTHER_MARK_MIN_SP` long or more), else None.
    `mask, x0, y0` is a `stroke_map` / `page_strokes` mask in its REDUCED frame (the `hairpin_reach.on_arms_share` frame: page px =
    `cell_box[0] + ((x0 + x + 0.5) / scale) / up`); `segs` the arms (`hairpin_reach.arms`); `spacing` the staff space in page px. Returns
    `{"long_sp", "thick_sp", "px"}`: the piece's longer side, its thickest single column run (a beam is thick, a slur or a letter thin), its
    reduced-frame pixels. Pure."""
    import cv2
    from .hairpin_reach import dist_to_segments
    if mask is None or getattr(mask, "size", 0) == 0 or scale <= 0 or up <= 0 or spacing <= 0 or not segs:
        return None
    ys, xs = np.nonzero(mask)
    if ys.size == 0:
        return None
    px = float(cell_box[0]) + ((x0 + xs + 0.5) / scale) / up
    py = float(cell_box[1]) + ((y0 + ys + 0.5) / scale) / up
    off = dist_to_segments(px, py, segs) > OFF_ARMS_BAND_SP * spacing
    if not off.any():
        return None
    rest = np.zeros(mask.shape, np.uint8)
    rest[ys[off], xs[off]] = 1
    n, lab, st, _c = cv2.connectedComponentsWithStats(rest, 8)
    page_per_red = 1.0 / (scale * up)
    best: Optional[Dict[str, float]] = None
    for k in range(1, n):
        long_sp = max(int(st[k][2]), int(st[k][3])) * page_per_red / spacing
        if long_sp < OTHER_MARK_MIN_SP or (best is not None and long_sp <= best["long_sp"]):
            continue
        piece = lab[st[k][1]:st[k][1] + st[k][3], st[k][0]:st[k][0] + st[k][2]] == k
        runs = 0
        for col in piece.T:
            d = np.diff(np.concatenate(([0], col.astype(np.int8), [0])))
            starts, ends = np.nonzero(d == 1)[0], np.nonzero(d == -1)[0]
            if starts.size:
                runs = max(runs, int((ends - starts).max()))
        best = {"long_sp": round(long_sp, 3), "thick_sp": round(runs * page_per_red / spacing, 3), "px": int(st[k][4])}
    return best


def claim_refuses_other_marks() -> bool:
    """ROUND 4: the hairpin claim leaves a stroke shared with another mark to that mark's readers -- with the switch ON only (OFF: the claim is
    exactly today's, so the unset record is byte-identical)."""
    return enabled() and CLAIM_NOT_OTHER_MARKS
