"""ROADMAP 2.698 -- A HAIRPIN READ AS TWO STROKES MEETING AT A POINT, FROM ITS OWN INK (STAGED, GATHER page-wide pass; switch
`OMR_HAIRPIN_READ_BY_TWO_STROKES`, built OFF; ON it REPLACES the one-piece reader `hairpin_detection.detect_hairpins` in
`gather.gather_wedge_boxes`, round 2).

THE RULE, AS A MUSICIAN SAYS IT. A hairpin is two thin straight lines that meet at a point and open to one side, under its staff. It is
still a hairpin when a slur, a beam, a stem, a barline or the next hairpin touches it. Its kind is the side it opens to; its ends are the
point and the ends of its arms, read from the ink.
ROUND 5 (each cause once, `benchmarks/loss-ledger-2601-2026-12/FINDINGS.md` "LANE 2.698, ROUND 5"). The hairpin is SEEN from its mouth to its
point: at three quarters of its columns each arm's line has its own thin ink, or -- where the lines run together -- one stroke no thicker than
both; the ink reaches the point. What lies over the lines (a stem, a barline, a blot, a note's or letter's box taken away before this reader
looks) is neither ink nor paper, and an arm's own ink taken away with such a box is given back to it. A hairpin may tilt with the music: its two
arms are judged by each other. Two hairpins printed mouth to mouth or point to point both stand, their arms bent strokes or not. Of two readings
that want the same ink, the one more of whose length is seen stands, so the kind comes from the hairpin's own two arms.
NEVER: one stroke of ink is never both arms; never a curve (an arm that bends more than a third of its own thickness and a hundredth of its
length, measured on the whole line it goes on into, is a slur or a tie), so two facing slurs or straight cuts of them are never a hairpin; never
two lines that both go on past the mouth bending and still parting (crossing slurs); never two lines drawn with different pens, with no paper
between them at the mouth, or where one runs on past the point (a staff line); never two lines whose ink does not reach the point; never a line
with a stem at both ends (a beam, `hairpin_detection.stem_joins`: refused and filed); never anything whose lines run under three spaces (the
accent floor, Sean 2026-12-26 Brahms p4 bar 68 "Accent") -- such a wedge no accent box holds is handed on as seen and stays a red mark
(`short`), never written as a hairpin or an accent and never dropped.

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
2.661 study's prototype `hx_pairs.py`), round 5's on the 43 pages of the night (Brahms 1, Litolff's Beethoven 5), and held on Novello p4/p5.
CONVENTION (Sean's words above; page-facts "Accent or hairpin by length"): a hairpin's arms are straight and thin and meet at a point, a slur
bends. NOT CONFIRMED: that the shares and tolerances below hold for another publisher (CLAUDE.md [4.7]). WHAT WOULD FALSIFY IT: a printed
hairpin whose scanned arms bend past BOW_SHARE_OF_PEN and BOW_SHARE_OF_LENGTH, or two slurs that pass every never.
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
#: the accent floor: a hairpin is at least three spaces long, point to mouth, in its ink (`hairpin_detection.STRAIGHT_ARMS_MIN_W_SP`; Sean
#: 12-26 "Accent"); a shorter wedge is looked at against the page's accents (`short_wedges`)
WHOLE_MIN_SP = 3.0
#: a stroke that is two straight lines meeting at a corner (a `<` running into a `>`) may lend each line as an arm, only to a pair of
#: hairpins of opposite kinds that share it (round 1: on -- the `<>` of Brahms bar 11; without the pair rule it invents two, a slur over an accent and a slur under "arco")
MOUTH_TO_MOUTH = True
#: a stroke cut into pieces that all lie on one line is one arm (round 1: on -- the 30-space crescendos of Brahms bar 8)
COLLINEAR_PIECES_ARE_ONE = True
#: a crescendo and a diminuendo printed mouth to mouth (or point to point) share the column where they meet: two hairpins, both kept, when
#: they share at most this much of the shorter one's width (Brahms p1 Flute 11, Viola 16)
SHARED_END_MAX_SHARE = 0.25
#: both arms of a hairpin may be corner lines (a `<>` printed as two bent strokes, Brahms p1 Bassoon 11): each corner line stands only
#: when its stroke's other side is an arm of the other kind's hairpin (the pair rule, for every corner line)
CORNER_BOTH_ARMS = True
#: ... and the two hairpins that share a corner stroke stand side by side (round 5)
CORNERS_SIDE_BY_SIDE = True
#: a stroke whose worst column is at its very end (an arm's end hooking into a barline, a stem or a blot) loses that end, not its middle:
#: the straight stretch is kept whole (Brahms p1 Bassoon 15)
TRIM_END_HOOKS = True
HOOK_SP = 0.3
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
#: ... two short pieces of one arm point a little differently from the scan's wander alone: their tilts may differ by this much rise over the
#: shorter one's length (round 5, Brahms p5 Bassoon 82; JOIN_DEG alone asks a two-space piece to be truer than a pixel)
JOIN_SHORT_OFF_SP = 0.06

# ── ROUND 5 (the causes and the figures: `benchmarks/loss-ledger-2601-2026-12/FINDINGS.md`, "LANE 2.698, ROUND 5") ───────────────────────────
#: A stroke is ONE arm, never both: two lines read from the same stroke of ink are never the two arms of one hairpin.
ONE_STROKE_ONE_ARM = True
#: Both arms are drawn with ONE pen: the thinner is never under half the thicker (a staff line's one-pixel remnant is not an arm).
SAME_PEN_SHARE = 0.5
#: At the mouth there is paper between the arms, at least one pen stroke wide (a row of ledger lines and a level line have none).
MOUTH_PAPER = True
#: A hairpin is SEEN from its mouth to its point: at this share of its columns each arm's line has its own thin ink, or the two run together as
#: one stroke no thicker than both. (`seen_whole`)
WHOLE_SHARE = 0.75
#: ... an arm's ink is on its line within this
WHOLE_OFF_SP = 0.12
#: ... a stem or barline set aside, ink taken away before this reader looks (a note's or an accidental's box) and a blot covering the lines are
#: neither ink nor paper: they are not counted either way
SEE_THROUGH_ERASED = True
#: ... and an arm's own ink taken away with a letter's or a note's box is given back to it (Litolff p2 Horns 62: the boxes of `f` and `p` had cut
#: a three-space diminuendo to two)
GIVE_BACK = True
#: ... a stub this long is left standing long enough to carry it
STUB_SP = 0.5
PIECE_GIVEN_BACK_MIN_SP = 1.2
COVERED_IS_HIDDEN = True
#: ... and the ink reaches the point: the last column seen is where the two lines are one pen stroke apart, or nearer the point, give or take this
TIP_MEET_SP = 0.5
#: ... across a gap of at most this
POINT_GAP_SP = 0.5
#: the point is followed along the arms' ink at most this far past where the lines cross (further, the ink is another mark's)
TIP_FOLLOW_SP = 2.0
TIP_FOLLOW_SHARE = 0.4
#: The two arms are judged by each other, never by level ground: a hairpin may tilt with the music. Only the page's own limit stays: steeper than
#: this the pair is not a line under a staff (the steepest printed one on the 43 pages lies at 10 degrees).
AXIS_MAX_DEG = 20.0
#: An arm is STRAIGHT, a slur or tie BENDS: ink that bends more than a third of its own thickness and a hundredth of its length is a curve,
#: measured on the arm with every stroke its own line goes on into (`_bends`, `goes_on`).
BOW_SHARE_OF_PEN = 0.35
BOW_SHARE_OF_LENGTH = 0.01
#: an arm goes on into the next stroke when that starts on its line within ON_OFF_SP, turns by at most ON_DEG and begins within ON_GAP_SP
ON_DEG = 3.0
ON_OFF_SP = 0.1
ON_GAP_SP = 1.0
#: The two arms END TOGETHER at the mouth: where one goes straight on past it and the other does not, by more than this, they are two marks' lines.
ON_MISMATCH_SP = 1.5
#: Past a hairpin's mouth there is nothing of its own: where BOTH lines go on past it, bending and still parting, they are two slurs crossing.
CURVES_ON = True
CURVE_DEG = 12.0
CURVE_OFF_SP = 0.25
#: Of two readings that want the same ink, the one MORE of whose length is seen stands (by WHOLE_SHARE: every unseen space costs three seen ones);
#: so the kind comes from the hairpin's own two arms, never from one arm and a slur beside it (Brahms p21 staff 1).
SEEN_WINS = True
#: An arm ENDS at the point: a line that runs on past it by more than this is another mark's (a staff line; a scanned arm bows, so its fitted line
#: may cross the other's a little inside the point).
ARM_PAST_POINT_SP = 0.5
ARM_PAST_POINT_SHARE = 0.4
#: The length asked of a hairpin is where its lines run, mouth to their crossing, not where the ink walked on to: an accent whose point touches a
#: slur is still two spaces long (Brahms p5).
FLOOR_BY_LINES = True
#: A SHORT WEDGE (`short_wedges`): two arms meeting at a point under the three-space floor, from this length up. It is an accent no reader boxed
#: (a boxed accent's ink is taken away before this reader looks) or a hairpin shorter than any we can tell from one; it is never read, it is
#: handed on to stay a red mark. Never taller than an accent (the accents of the 43 pages open 1.0 to 1.3 spaces), and never one whose ink
#: another mark already holds (the rim of a half note's box beside its ledger line: 12% of its ink or more taken, the printed wedges none).
SHORT_MIN_SP = 1.5
SHORT_ARM_MIN_SP = 1.0
SHORT_OPEN_MAX_SP = 1.5
SHORT_TAKEN_MAX_SHARE = 0.1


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


def straight_pieces(t: Dict[str, list], sp: float, shortest: float = 0.0) -> List[Dict[str, float]]:
    """A stroke cut into its STRAIGHT stretches: a slur breaks into short pieces of changing tilt; an arm stays one piece (WHOLE)."""
    xs = np.asarray(t["x"], float)
    ys = np.asarray(t["y"], float)
    th = np.asarray(t["t"], float)
    out: List[Dict[str, float]] = []
    span = xs[-1] - xs[0] + 1

    def rec(i: int, j: int) -> None:
        if xs[j - 1] - xs[i] + 1 < (shortest or JOINABLE_SP) * sp or j - i < 6:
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
                if abs(np.degrees(np.arctan(p["a"])) - np.degrees(np.arctan(q["a"]))) > max(
                        JOIN_DEG, float(np.degrees(np.arctan(JOIN_SHORT_OFF_SP * sp / max(1.0, min(p["x1"] - p["x0"], q["x1"] - q["x0"])))))):
                    continue
                xm = (p["x1"] + q["x0"]) / 2.0
                if abs((p["a"] * xm + p["b"]) - (q["a"] * xm + q["b"])) > JOIN_OFF_SP * sp:
                    continue
                xs = np.array([p["x0"], p["x1"], q["x0"], q["x1"]], float)
                ys = np.array([p["a"] * p["x0"] + p["b"], p["a"] * p["x1"] + p["b"], q["a"] * q["x0"] + q["b"], q["a"] * q["x1"] + q["b"]])
                px, py = np.concatenate([p["pts"][0], q["pts"][0]]), np.concatenate([p["pts"][1], q["pts"][1]])
                a, b = np.polyfit(px, py, 1)          # the arm's line through all its ink, never through its pieces' four ends
                if np.abs(ys - (a * xs + b)).max() > JOIN_OFF_SP * sp:
                    continue
                segs = [s for k, s in enumerate(segs) if k not in (i, j)] + [
                    {"x0": p["x0"], "x1": q["x1"], "a": float(a), "b": float(b), "rms": max(p["rms"], q["rms"]), "th": (p["th"] + q["th"]) / 2,
                     "whole": True, "joined": True, "ink": p["ink"] + q["ink"],
                     "pts": (px, py), "parts": p.get("parts", [p]) + q.get("parts", [q])}]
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


def bow(xs: np.ndarray, ys: np.ndarray) -> float:
    """How far a stroke bends off straight, in pixels with its sense: the height of the parabola fitted to its ink over its own length."""
    if len(xs) < 5:
        return 0.0
    m, half = (xs[0] + xs[-1]) / 2.0, (xs[-1] - xs[0]) / 2.0
    return float(np.polyfit(xs - m, ys, 2)[0] * half * half)


def _bends(xs, ys, pen: float) -> bool:
    """A slur's or tie's ink, never a hairpin's arm: it bends by more than about a third of its own thickness AND a hundredth of its length."""
    h = abs(bow(xs, ys))
    return h > BOW_SHARE_OF_PEN * pen and h > BOW_SHARE_OF_LENGTH * (xs[-1] - xs[0])


def _hidden_columns(hidden, a, b, x0, x1):
    """How many columns of a line's gap lie on a stem or barline set aside, or on ink taken away before this reader sees the page."""
    h, w = hidden.shape
    n = 0
    for x in range(max(0, x0), min(w, x1 + 1)):
        y = int(round(a * x + b))
        n += bool(0 <= y < h and hidden[max(0, y - 2):y + 3, x].any())
    return n


def goes_on(ink_strokes, arm, right: bool, sp: float, hidden=None, deg=None, off=None):
    """The strokes an arm's own line goes on into past one of its ends: (how far it goes on, its ink with theirs)."""
    d = 1 if right else -1
    deg, off = deg or ON_DEG, off or ON_OFF_SP
    used, px, py = set(arm["ink"]), arm["pts"][0], arm["pts"][1]
    end0 = end = arm["x1"] if right else arm["x0"]
    a, b = arm["a"], arm["b"]
    while True:
        best = None
        for n, t in enumerate(ink_strokes):
            if n in used:
                continue
            x_near, y_near = (t["x"][0], t["y"][0]) if right else (t["x"][-1], t["y"][-1])
            gap = (x_near - end) * d
            if hidden is not None and 1 < gap < 6 * sp:
                gap -= _hidden_columns(hidden, a, b, int(min(end, x_near)), int(max(end, x_near)))
            if gap < -0.3 * sp or gap > ON_GAP_SP * sp or abs(y_near - (a * x_near + b)) > off * sp or len(t["x"]) < 0.5 * sp:
                continue
            k = max(4, min(len(t["x"]), int(3 * sp)))
            qx, qy = (t["x"][:k], t["y"][:k]) if right else (t["x"][-k:], t["y"][-k:])
            a2 = np.polyfit(np.asarray(qx, float), np.asarray(qy, float), 1)[0]
            if abs(np.degrees(np.arctan(a2) - np.arctan(a))) > max(deg, np.degrees(np.arctan(0.06 * sp / k))):
                continue
            if best is None or gap < best[0]:
                best = (gap, n)
        if best is None:
            return abs(end - end0), px, py
        t = ink_strokes[best[1]]
        used.add(best[1])
        X, Y = np.asarray(t["x"], float), np.asarray(t["y"], float)
        px, py = (np.concatenate([px, X]), np.concatenate([py, Y])) if right else (np.concatenate([X, px]), np.concatenate([Y, py]))
        end = float(X[-1] if right else X[0])
        a, b = np.polyfit(X, Y, 1)


def seen_whole(runs, hidden, A, B, cres: bool, narrow: float, wide: float, x_apex: float, arm: float, sp: float, taken=None):
    """ROUND 5. Walks the two lines column by column from the mouth to the point and past it, on the band's own ink, and says at which columns
    BOTH arms are seen: a thin run on each line, or -- where the lines are that close -- one run holding both and no more."""
    w = len(runs)
    tol = max(1.5, WHOLE_OFF_SP * sp)
    step = -1 if cres else 1
    gap_ok = max(2, int(round(POINT_GAP_SP * sp)))
    length = abs(wide - x_apex)
    last = x_apex + step * max(TIP_FOLLOW_SP * sp, TIP_FOLLOW_SHARE * length)
    x, tip, miss, seen = int(round(wide)), None, 0, []
    x = min(max(x, 0), w - 1)
    while 0 <= x < w and (x - last) * step <= 0:
        past = (x - narrow) * step > 0
        ya, yb = A["a"] * x + A["b"], B["a"] * x + B["b"]
        if yb < ya:
            ya = yb = (ya + yb) / 2.0
        a = b = False
        # ... and, as far as where the lines cross, the ink that was taken away there with a neighbour's box (past it, that is the neighbour's)
        for (s, e) in runs[x] + (taken[x] if taken is not None and (x - x_apex) * step <= 0 else []):
            c, t = (s + e - 1) / 2.0, e - s
            if t <= 1.8 * arm + 1:
                a = a or abs(c - ya) <= tol
                b = b or abs(c - yb) <= tol
            if s <= ya + tol and e - 1 >= yb - tol and s >= ya - arm / 2 - tol - 1 and e - 1 <= yb + arm / 2 + tol + 1:
                a = b = True
        cover = COVERED_IS_HIDDEN and not (a and b) and all(
            on or any(s <= y - arm / 2 + 1 and e - 1 >= y + arm / 2 - 1 and e - s > 1.8 * arm + 1 for (s, e) in runs[x]) for on, y in ((a, ya), (b, yb)))
        aside = cover or hidden is not None and not (a and b) and bool(
            hidden[max(0, int(ya - arm)):max(1, int(yb + arm) + 1), max(0, x - 1):x + 2].any())
        if aside:
            seen.append((x, None))
        else:
            seen.append((x, a and b))
            if a and b:
                tip, miss = x, 0
            elif past:
                miss += 1
                if miss > gap_ok:
                    break
        x += step
    if tip is None:
        return None
    cols = [(q, v) for q, v in seen if (q - tip) * step <= 0 and v is not None]
    if not cols:
        return None
    return {"tip": tip, "share": sum(v for _q, v in cols) / len(cols)}


def _give_back(p: Dict[str, float], taken, sp: float) -> Dict[str, float]:
    """An arm's own ink that was TAKEN AWAY with a neighbour's box (a letter's, a note's) before this reader looked is the arm's: from each end the
    arm goes on through taken ink while a thin run lies on its line. `taken` is `_col_runs` of the page's ink where, and only where, some was
    taken. Its line is then fitted to all its ink. A letter's or a head's own ink is not thin on that line, so the arm stops there."""
    tol, gap_ok = max(1.5, WHOLE_OFF_SP * sp), 2
    xs, ys = list(p["pts"][0]), list(p["pts"][1])
    n0 = len(xs)
    for step in (-1, 1):
        x, miss, add = int(p["x0"] if step < 0 else p["x1"]), 0, []
        while miss <= gap_ok:
            x += step
            if not 0 <= x < len(taken):
                break
            y = p["a"] * x + p["b"]
            hit = [(s + e - 1) / 2.0 for (s, e) in taken[x] if e - s <= 1.8 * p["th"] + 1 and abs((s + e - 1) / 2.0 - y) <= tol]
            if hit:
                miss = 0
                add.append((float(x), min(hit, key=lambda c: abs(c - y))))
            else:
                miss += 1
        if step < 0:
            xs, ys = [a[0] for a in add[::-1]] + xs, [a[1] for a in add[::-1]] + ys
        else:
            xs, ys = xs + [a[0] for a in add], ys + [a[1] for a in add]
    if len(xs) == n0:
        return p
    a, b = np.polyfit(xs, ys, 1)
    return dict(p, given=True, a=float(a), b=float(b), x0=xs[0], x1=xs[-1], pts=(np.asarray(xs), np.asarray(ys)))


def _overlap(f, g) -> float:
    """the columns two finds share, as a share of the shorter one's."""
    return (min(f["x1"], g["x1"]) - max(f["x0"], g["x0"])) / max(1.0, float(min(f["x1"] - f["x0"], g["x1"] - g["x0"])))


def _mouth_goes_on_as_curves(ink_strokes, A, B, cres: bool, wide: float, sp: float, hidden) -> bool:
    """Both lines go on past the mouth, one of them bending, and are still parting there: two slurs that cross, never a hairpin. (The arms of a
    `<>` go on past the crescendo's mouth too, but there they close again.)"""
    turn = [goes_on(ink_strokes, P, cres, sp, hidden, CURVE_DEG, CURVE_OFF_SP) for P in (A, B)]
    if min(t[0] for t in turn) <= 0.5 * sp or not any(_bends(t[1], t[2], P["th"]) for t, P in zip(turn, (A, B))):
        return False
    far = min(t[0] for t in turn)
    away = [_line_past(t, wide, 1 if cres else -1, min(far, 2 * sp)) for t in turn]
    return bool((away[1] - away[0]) * (1 if cres else -1) > 0)


def _line_past(t, wide: float, step: int, far: float) -> float:
    """the slope of a line's own ink just past the mouth, over the length both lines go on."""
    d = (t[1] - wide) * step
    k = (d > 0) & (d <= far + 1)
    return float(np.polyfit(t[1][k], t[2][k], 1)[0]) if k.sum() >= 4 else 0.0


def _arms(ink_strokes, sp: float, taken=None, arm_min: float = 0.0) -> Tuple[List[Dict[str, float]], bool]:
    """Every straight line that may be an arm, with the strokes it is made of (`ink`) and their pixels' middles (`pts`)."""
    segs: List[Dict[str, float]] = []
    corners: List[Dict[str, float]] = []
    for n, t in enumerate(ink_strokes):
        long_enough = t["x"][-1] - t["x"][0] + 1 >= JOINABLE_SP * sp
        if not long_enough and (taken is None or t["x"][-1] - t["x"][0] + 1 < STUB_SP * sp):
            continue
        ps = straight_pieces(t, sp, 0.0 if long_enough else STUB_SP)
        x, y = np.asarray(t["x"], float), np.asarray(t["y"], float)
        for p in ps:
            k = (x >= p["x0"]) & (x <= p["x1"])
            p["ink"], p["pts"] = (n,), (x[k], y[k])
        if not long_enough:           # a stub is an arm only by the ink given back to it
            segs += [q for q in (_give_back(p, taken, sp) for p in ps if p["whole"]) if q["x1"] - q["x0"] + 1 >= JOINABLE_SP * sp]
            continue
        segs += ps
        if MOUTH_TO_MOUTH and len(ps) == 2:
            a, b = sorted(ps, key=lambda p: p["x0"])
            if min(a["x1"] - a["x0"], b["x1"] - b["x0"]) + 1 >= PIECE_MIN_SP * sp and np.sign(a["a"]) != np.sign(b["a"]):
                corners += [dict(a, corner=n, side=0), dict(b, corner=n, side=1)]
    segs = join_arms(segs, sp)
    if taken is not None:
        segs = [_give_back(p, taken, sp) for p in segs]
    return [p for p in segs if p["x1"] - p["x0"] + 1 >= (arm_min or (PIECE_GIVEN_BACK_MIN_SP if p.get("given") else PIECE_MIN_SP)) * sp] + corners, bool(corners)


def read_band(band: np.ndarray, sp: float, vertical: Optional[np.ndarray] = None, full: Optional[np.ndarray] = None,
              all_finds: Optional[list] = None, short: bool = False) -> List[Dict[str, float]]:
    """The hairpins of ONE staff's band (band pixels). Two straight arms, one over the other, that open from a point: both are seen in the ink
    the whole way from the mouth to the point. The kind is the side they open to; the ends are the point and the mouth, from the ink. One
    hairpin per place: of the finds that want the same ink, the one more of whose length is seen. `vertical` is the stems and barlines set
    aside, `full` the page's ink before anything was taken away (the boxes of notes, accidentals and letters), verticals set aside;
    `all_finds` receives every find before that contest. `short`: the same reading at an accent's size, only the wedges under the floor."""
    overlap_min, whole_min = (SHORT_ARM_MIN_SP, SHORT_MIN_SP) if short else (OVERLAP_SP, WHOLE_MIN_SP)
    hidden, taken = vertical, None
    if full is not None and SEE_THROUGH_ERASED:
        gone = np.where((full > 0) & (band == 0), 255, 0).astype(np.uint8)
        hidden = gone if vertical is None else np.maximum(vertical, gone)
        cols = (gone > 0).any(axis=0)
        taken = [r if c else [] for r, c in zip(_col_runs(full), cols)]
    ink_strokes = strokes(band, sp)
    segs, any_corner = _arms(ink_strokes, sp, taken if GIVE_BACK else None, SHORT_ARM_MIN_SP if short else 0.0)
    w = band.shape[1]
    runs = _col_runs(band)
    finds: List[Dict[str, float]] = []
    pairs = [(A, B) for i, A in enumerate(segs) for j, B in enumerate(segs) if i != j]
    for A, B in pairs:                  # grows while it is walked: a pair whose arms both go straight on is offered again, longer
        if "corner" in A and "corner" in B and (not CORNER_BOTH_ARMS or A["corner"] == B["corner"]):
            continue
        if ONE_STROKE_ONE_ARM and set(A["ink"]) & set(B["ink"]):
            continue
        if min(A["th"], B["th"]) < SAME_PEN_SHARE * max(A["th"], B["th"]):
            continue
        lo, hi = max(A["x0"], B["x0"]), min(A["x1"], B["x1"])
        if hi - lo < overlap_min * sp:
            continue
        mid = (lo + hi) / 2.0
        if not (A["a"] * mid + A["b"] < B["a"] * mid + B["b"]):          # A is the upper arm
            continue
        opening = B["a"] - A["a"]
        if abs(opening) < 1e-4 or abs(np.degrees(np.arctan((A["a"] + B["a"]) / 2.0))) > AXIS_MAX_DEG:
            continue
        cres = opening > 0
        toward = -1 if cres else 1                                       # the way from the mouth to the point
        x_apex = (A["b"] - B["b"]) / opening
        u0, u1 = min(A["x0"], B["x0"]), max(A["x1"], B["x1"])
        narrow, wide = (u0, u1) if cres else (u1, u0)
        if (x_apex - wide) * toward <= 0:                                # the lines cross outside the mouth: they do not open this way
            continue
        if (narrow - x_apex) * toward > max(ARM_PAST_POINT_SP * sp, ARM_PAST_POINT_SHARE * abs(wide - x_apex)):
            continue                                                     # one line runs on past the point: not an arm
        arm = (A["th"] + B["th"]) / 2.0
        mouth = abs((B["a"] * wide + B["b"]) - (A["a"] * wide + A["b"])) + arm
        if mouth < max(MOUTH_MIN_SP * sp, 2 * arm if MOUTH_PAPER else 0.0):
            continue
        seen = seen_whole(runs, hidden, A, B, cres, narrow, wide, x_apex, arm, sp, taken if GIVE_BACK else None)
        if seen is None or seen["share"] < WHOLE_SHARE:
            continue
        tip = seen["tip"]
        if (tip - (x_apex - toward * arm / abs(opening))) * toward < -TIP_MEET_SP * sp:      # the ink stops before the lines meet
            continue
        on, back = ([goes_on(ink_strokes, P, right, sp, hidden) for P in (A, B)] for right in (cres, not cres))
        if any(_bends(P["pts"][0], P["pts"][1], P["th"]) for P in (A, B)) or \
                any(_bends(o[1], o[2], P["th"]) for o, P in zip(on + back, (A, B, A, B))):
            continue
        if CURVES_ON and _mouth_goes_on_as_curves(ink_strokes, A, B, cres, wide, sp, hidden):
            continue
        longest, shortest = max(on[0][0], on[1][0]), min(on[0][0], on[1][0])
        if longest > 0.5 * sp and not (A.get("ext") or B.get("ext")):
            ends = [(P["x1"] if cres else -P["x0"]) + o[0] for P, o in zip((A, B), on)]
            if shortest <= 0.5 * sp and abs(ends[0] - ends[1]) > ON_MISMATCH_SP * sp:
                continue
            longer = []
            for P, o in zip((A, B), on):
                a2, b2 = np.polyfit(o[1], o[2], 1)
                longer.append(dict(P, a=float(a2), b=float(b2), pts=(o[1], o[2]), x0=float(o[1].min()), x1=float(o[1].max()), ext=True))
            pairs.append((longer[0], longer[1]))
        xa, xb = (max(0, min(tip, int(narrow))), int(wide)) if cres else (int(wide), min(w - 1, max(tip, int(narrow))))
        if min(float(xb - xa), abs(wide - x_apex) if FLOOR_BY_LINES else 9e9) < whole_min * sp:
            continue
        xx = np.array([xa, xb], float)
        finds.append({"kind": "crescendo" if cres else "diminuendo", "x0": xa, "x1": xb,
                      "y0": int(float(np.min(A["a"] * xx + A["b"])) - arm / 2), "y1": int(np.ceil(float(np.max(B["a"] * xx + B["b"])) + arm / 2)),
                      "open": mouth / sp, "len": abs(wide - x_apex) / sp, "rms": max(A["rms"], B["rms"]),
                      "arms": ((A["a"], A["b"]), (B["a"], B["b"])), "apex": float(x_apex), "seen": seen, "lines": (A, B),
                      "corners": [(P["corner"], P["side"]) for P in (A, B) if "corner" in P]})
    if any_corner:
        # a corner arm stands only when the stroke's OTHER side is the arm of a hairpin of the other kind STANDING BESIDE this one: a crescendo
        # and a diminuendo printed mouth to mouth (or point to point) share that stroke; a slur's bend never makes two hairpins of opposite
        # kinds, and two readings over the same columns are not two hairpins (Brahms p19 staff 1: a slur's top)
        def beside(f, c):
            return any(g["kind"] != f["kind"] and (c[0], 1 - c[1]) in g["corners"] and (not CORNERS_SIDE_BY_SIDE or _overlap(f, g) <= SHARED_END_MAX_SHARE)
                       for g in finds)
        finds = [f for f in finds if all(beside(f, c) for c in f["corners"])]
    if all_finds is not None:
        all_finds.extend(finds)
    finds.sort(key=lambda f: -(f["x1"] - f["x0"]) * ((f["seen"]["share"] - WHOLE_SHARE) if SEEN_WINS else 1.0))
    out: List[Dict[str, float]] = []
    for f in finds:
        if not any(min(o["x1"], f["x1"]) > max(o["x0"], f["x0"]) and min(o["y1"], f["y1"]) > max(o["y0"], f["y0"]) - 0.3 * sp and
                   not (o["kind"] != f["kind"] and _overlap(o, f) <= SHARED_END_MAX_SHARE) for o in out):
            out.append(f)
    if short:
        out = [f for f in out if f["len"] < WHOLE_MIN_SP and f["open"] <= SHORT_OPEN_MAX_SP and _taken_share(band, full, f, sp) < SHORT_TAKEN_MAX_SHARE]
    return out


def _taken_share(band: np.ndarray, full: Optional[np.ndarray], f: Dict[str, float], sp: float) -> float:
    """How much of the ink of a wedge's own length was taken away with another mark's box before this reader looked."""
    if full is None:
        return 0.0
    n = int(f["len"] * sp)
    a, b = (max(f["x0"], f["x1"] - n), f["x1"] + 1) if f["kind"] == "crescendo" else (f["x0"], min(f["x1"], f["x0"] + n) + 1)
    y0, y1 = max(0, f["y0"]), f["y1"] + 1
    whole = full[y0:y1, a:b] > 0
    return float((whole & (band[y0:y1, a:b] == 0)).sum()) / max(1, int(whole.sum()))


def read_page(page_ink: np.ndarray, blanked: np.ndarray, staves: Sequence[Dict[str, float]],
              refused: Optional[list] = None, short: Optional[list] = None) -> List[StrokeHairpin]:
    """Every staff's band (`hairpin_detection._band_bounds`, the reader's own), on the blanked ink with vertical strokes of
    `REACH_VERTICAL_SPACES` or more set aside (stems and barlines cross an arm; they are not part of it). `page_ink` is ink-non-zero.
    A find with a stem at both ends is a beam (`stem_joins`), never a hairpin: it is put in `refused` as `(read, left stem, right stem)` (the
    old reader's not-a-beam refusal, which gather files), never dropped silently (CLAUDE.md [4.2]). `short` receives the wedges under the length
    floor (SHORT_MIN_SP): an accent or a hairpin, never read as either, handed on so each stays a red mark."""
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
    full = cv2.subtract(page_ink, cv2.dilate(vert, hk) if VERTICAL_EDGE_PX > 0 else vert)
    ordered = sorted(staves, key=lambda s: s["bottom"])
    out: List[StrokeHairpin] = []
    for i, s in enumerate(ordered):
        top, bot = HD._band_bounds(ordered, i)
        sp = float(s["spacing"])
        if bot - top < 4:
            continue

        def page_read(f, top=top, s=s):
            (ua, ub), (la, lb) = f["arms"]
            return StrokeHairpin(staff_index=int(s["index"]), kind=str(f["kind"]), x=int(f["x0"]), y=int(top + f["y0"]),
                                 width=int(f["x1"] - f["x0"] + 1), height=int(f["y1"] - f["y0"] + 1), open_spaces=float(f["open"]),
                                 outline_rms_spaces=float(f["rms"]), arms=((float(ua), float(ub + top)), (float(la), float(lb + top))),
                                 apex_x=float(f["apex"]), length_spaces=float(f["len"]))
        band = (ink[top:bot, :], sp, vert[top:bot, :], full[top:bot, :])
        found = read_band(*band)
        if short is not None:
            short += [page_read(f) for f in read_band(*band, short=True) if not any(
                overlaps((f["x0"], f["y0"], f["x1"], f["y1"]), (g["x0"], g["y0"], g["x1"], g["y1"])) for g in found)]
        for f in found:
            jl, jr = HD.stem_joins(page_ink, f["x0"], top + f["y0"], f["x1"] - f["x0"] + 1, f["y1"] - f["y0"] + 1, sp)
            h = page_read(f)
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
