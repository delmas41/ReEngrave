"""ROADMAP 2.685 -- TWO NOTES ON ONE STEM BEYOND THE STAFF: THE STEM IS WALKED FROM THE STAFF'S EDGE LINE (switch `OMR_FAR_CHORD_STEM_WALK`,
ON since landing run 11, 2026-12-27; Sean 2026-12-26 "Yes build it"). STAGED.

THE RULE, as a musician would say it (Probe DF rounds 13-15, loss-ledger FINDINGS; ours, on his rulings):
    Where two written heads on one stem stand beyond the staff, follow the stem from the staff's edge line -- the stroke that keeps
    running, where a ledger line stops -- even where it leans, or breaks for no more than a head's height right at the heads. Count the
    lines the stem crosses on the way to each head, and read on the stem's outer side whether a line leaves each head at its middle (the
    head is ON that line) or at its edge (the head is in the space beside it). If that puts the two heads a third apart and agrees with
    the place the readers gave ONE head and not the other, the other head takes the walk's place, written blue (GUESSED) with both places.
    NEVER past the heads' ends when carrying the stem over a gap; never in place of a straight stem already found (the leaning or broken
    follower is a fallback only); never to add a head that was not written; never for a head inside the staff; never any interval but a
    third; never when the walk agrees with neither head or is silent on either. No single-far-head rule (the ledger reader wins 8 to 1
    where the two disagree on single heads, Probe DF round 15).

OWNERS. The place of a far head: page-facts section 3 -- the ledger lines name a far head's place (2026-10-27, "ledger lines only": the
walk counts ledger lines, crossing the bare stem, so it stays inside that line); two touching heads on one stem are a third (2026-12-23,
"I think so. I can't imagine. 4th touching"); the worn hollow head whose stem stops at it (2026-12-16) is why the follower bridges a
break of up to a head's height at the heads.

STAGES (CLAUDE.md [3.2]-[3.4], [6.6]).
    GATHER (`gather_far_chord_stem_walk`, ONE call on the page-wide pass after the heads, their claims and the page sizes are filed)
        files `Q.FAR_CHORD_STEM_WALK` on each notehead box of a column of boxes with a box beyond the staff: what the walk SAW -- the
        stem (found straight or followed, its column and width), the staff's edge line on the walk, every head along the stem (its middle,
        the lines crossed before it, on a line / in a space / silent, its place), which head this box lies on, whether the two heads are
        one blot of ink (touching) -- or, where it cannot walk, why. GATHER decides nothing.
    ADJUDICATE (`adjudicators.position.adjudicate_notehead_position`) hears the row as a second witness beside `ledger_farhead`. The two
        come off the same raster and count once ([4.7]): where they agree nothing changes; where `rule` fires the head is no longer
        plainly read -- the verdict is NARROWED, the walk's place first and the readers' place beside it.
    EVALUATE (`consequences.restate_pitch`) writes the walk's place where it FOLLOWS: the two heads are one blot of touching ink, so they
        are a third (his 2026-12-23 ruling) and the agreed head fixes the other -- GUESSED (blue), both pitches carried, because the agreed
        head is itself a reading off the same raster.
    INFER (`inferences.far_chord_third_by_stem_walk`) chooses the walk's place where it is merely BEST (the heads do not touch): among
        EVALUATE's own two candidates, labelled.

EVERY VALUE FROM INK. The page's ink is Otsu's split of the page's own grey raster (`first_ledger_ink.binarise`, the 2.631 / 2.635 finder's
reading, `pws.page.rgb`); the staff lines measured at the chord's own x (`head_place_ink.local_lines`) and the edge line re-read on the walk
itself; the stem, the strokes that cross it, each head's rows and middle -- all ink; the line thickness read from the staff's own ink beside
the chord; the head height is this page's own clean heads of the chord's kind (ROADMAP 2.616, `Q.PAGE_SIZE`: the filed row, or the
abstention's own values where it holds at least `HEAD_SIZE_MIN_MARKS`), never a size from a box. BOXES ONLY SAY WHERE TO LOOK: which column of
the page holds the chord, which side of the staff, which side of the stem the heads are on, and which head a box is.

CONVENTION ASSUMED (ours): the rule above. WHAT WOULD FALSIFY IT: two heads on one stem beyond the staff whose stem shows a line crossing that
is not a ledger line (a slur's or a beam's ink across the bare stem) where the readers have the right place; a third whose heads Sean reads
otherwise. NOT CONFIRMED: the rule's wording as a whole has not been put back to Sean; the numbers below are the probe's, set on Litolff and
Breitkopf -- [4.7], they narrow only until a third publisher confirms (Novello: controls only, no truth).
"""
from __future__ import annotations

import collections
import os
from typing import Any, Dict, List, Optional, Sequence, Tuple

import numpy as np

ENV = "OMR_FAR_CHORD_STEM_WALK"


def enabled() -> bool:
    """`OMR_FAR_CHORD_STEM_WALK`, default ON, landed 2026-12-27 (landing run 11): ON unless set to 0, false, no or off; set OFF, the row is
    never filed and nothing reads it."""
    return os.environ.get(ENV, "").strip().lower() not in ("0", "false", "no", "off")


# ---------------------------------------------------------------- the numbers beside the rule (all in the local staff space or page sizes)

#: a stem reaches at least this many spaces past its heads (a head's own ink, or a beam's, never does)
STEM_REACH_SP = 1.5
#: and is thin: a vertical run wider than this is a beam end or a head
STEM_MAX_W_SP = 0.45
#: a crossing on the bare stem is thin: no taller than this many line thicknesses (or a line thickness and three rows)
STROKE_MAX_LT = 2.2
#: the staff's edge line on the walk is a crossing that runs on at least this many spaces along its row (a ledger line stops)
EDGE_RUNS_ON_SP = 6.0
#: ... found within this many spaces of where the staff model puts the outer line
EDGE_NEAR_SP = 1.2
#: a crossing nearer the edge line than this is the edge line itself
EDGE_OWN_SP = 0.4
#: a head's middle is ON a line where a crossing leaves it within this share of a space of its middle; in the space beside a line where a
#: crossing leaves it within `HEAD_EDGE_SP` of its middle but not at it
ON_LINE_SP = 0.25
HEAD_EDGE_SP = 0.85
#: a head side row: the ink beside the stem reaches at least this far across (a head is there, not a line or a stem)
HEAD_REACH_SP = 0.6
#: a head run shorter than this is not a head
HEAD_RUN_MIN_SP = 0.4
#: a run of head rows holds two touching heads where it is this many of the page's own heads tall (one head up to `ONE_HEAD_MAX`)
TWO_HEADS_MIN, TWO_HEADS_MAX, ONE_HEAD_MAX = 1.55, 2.7, 1.5
#: a head counts as beyond the staff when its middle stands at least this far out from the edge line toward the far side
BEYOND_EDGE_SP = 0.25
#: the page's own head height needs at least this many of the page's clean heads of the kind (2.616's row, or its abstention's own values)
HEAD_SIZE_MIN_MARKS = 3
#: two boxes look at one column where their widths overlap by at least this share of the narrower (where to look only)
COLUMN_OVERLAP = 0.5
#: ... and stand one under the other with no more than this many spaces between one box's foot and the next box's top
CHAIN_GAP_SP = 1.0

#: why the walk is silent on a column (detail `why`)
WHY_NO_STEM = "no_stem_found"
WHY_TWO_STEMS = "two_stems"
WHY_BOTH_SIDES = "heads_both_sides_of_the_stem"
WHY_AWAY = "stem_runs_away_from_the_staff"
WHY_NO_SIZE = "page_has_no_head_size_of_this_kind"
WHY_NO_HEAD = "marks_and_heads_differ_in_number"
WHY_OFF_PAGE = "column_runs_off_the_page"

#: the row's value where the box has no place from the walk
NO_PLACE = -1000

#: ADJUDICATE's reason where the walk contests the readers' place of this head (`adjudicate_notehead_position`, NARROWED)
WALK_CONTESTS_REASON = "far_chord_stem_walk_contests"
#: EVALUATE's reasons: the touching third written at the walk's place (DECIDED pitch carrying both candidates, painted blue by EXPORT), and the
#: narrowing filed for INFER where the heads do not touch
THIRD_PITCH_REASON = "position_and_clef_far_chord_third_by_stem_walk"
THIRD_GUESS_REASON = "far_chord_third_by_stem_walk"
NARROWED_PITCH_REASON = "far_chord_stem_walk_narrowed"
SOURCES = ("stem_walk", "ledger_or_box")


# ---------------------------------------------------------------- ink helpers (ported from Probe DF rounds 14-15)


def binarise(rgb: Any) -> np.ndarray:
    """The page's ink: Otsu's split of the page's own grey raster (True = ink), the 2.631 / 2.635 finder's reading."""
    import cv2
    from ..annotate import first_ledger_ink as FL
    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY) if getattr(rgb, "ndim", 2) == 3 else rgb
    return FL.binarise(gray)


def _runs(mask: Sequence[bool]) -> List[Tuple[int, int]]:
    out: List[Tuple[int, int]] = []
    a = None
    for i, v in enumerate(mask):
        if v and a is None:
            a = i
        if not v and a is not None:
            out.append((a, i - 1))
            a = None
    if a is not None:
        out.append((a, len(mask) - 1))
    return out


def _vrun(col: np.ndarray, y: float) -> Optional[Tuple[int, int]]:
    """the ink run of a column holding row y (or the nearest within a row)"""
    n = len(col)
    y = int(round(y))
    if not (0 <= y < n):
        return None
    if not col[y]:
        for d in (1, -1):
            if 0 <= y + d < n and col[y + d]:
                y = y + d
                break
        else:
            return None
    a = y
    while a > 0 and col[a - 1]:
        a -= 1
    b = y
    while b < n - 1 and col[b + 1]:
        b += 1
    return a, b


def _contig(row: np.ndarray, x: int, step: int, lim: int) -> int:
    n = 0
    xx = x
    while 0 <= xx < len(row) and n < lim and row[xx]:
        n += 1
        xx += step
    return n


def line_thickness(ink: np.ndarray, ll: Sequence[float], x: float, sp: float) -> float:
    """the staff's own line thickness, read from its ink 1.5 to 3 spaces before the chord"""
    v = []
    W = ink.shape[1]
    for xx in range(max(0, int(x - 3 * sp)), max(0, min(W, int(x - 1.5 * sp)))):
        for y in ll:
            r = _vrun(ink[:, xx], y)
            if r and r[1] - r[0] + 1 <= 0.4 * sp:
                v.append(r[1] - r[0] + 1)
    return float(np.median(v)) if v else max(2.0, 0.1 * sp)


def _segs_far(row: np.ndarray, x0: int, step: int, n: int, gap: int) -> int:
    """the farthest ink reached from x0 going `step`, over white gaps no wider than `gap`; -1 where nothing"""
    last = None
    white = 0
    x = x0
    for i in range(n):
        if not (0 <= x < len(row)):
            break
        if row[x]:
            last = i
            white = 0
        else:
            white += 1
            if white > gap:
                break
        x += step
    return -1 if last is None else last


def stems_straight(ink: np.ndarray, xa: float, xb: float, ytop: float, ybot: float, sp: float) -> List[Dict[str, Any]]:
    """columns by the chord with a straight vertical run of ink through its heads that reaches `STEM_REACH_SP` past one end"""
    out = []
    H, W = ink.shape
    for x in range(max(0, int(xa - 0.3 * sp)), min(W - 1, int(xb + 0.3 * sp)) + 1):
        col = ink[:, x]
        for yy in np.arange(ytop, ybot + 1, max(1, sp / 4)):
            r = _vrun(col, yy)
            if r is None:
                continue
            a, b = r
            up = ytop - a
            dn = b - ybot
            if (up >= STEM_REACH_SP * sp or dn >= STEM_REACH_SP * sp) and a <= ytop + 0.3 * sp and b >= ybot - 0.3 * sp and b - a <= 8 * sp:
                out.append((x, a, b, "up" if up >= dn else "down"))
                break
    groups: List[List[Tuple[int, int, int, str]]] = []
    for s in out:
        if groups and s[0] - groups[-1][-1][0] <= 1 and s[3] == groups[-1][-1][3]:
            groups[-1].append(s)
        else:
            groups.append([s])
    res = []
    for g in groups:
        w = len(g)
        if w > STEM_MAX_W_SP * sp:
            continue
        res.append(dict(x=float(np.mean([s[0] for s in g])), w=w, dir=g[0][3], a=min(s[1] for s in g), b=max(s[2] for s in g),
                        how="straight"))
    return res


def _hrun(row: np.ndarray, x: int) -> Optional[Tuple[int, int]]:
    if not row[x]:
        return None
    a = x
    while a > 0 and row[a - 1]:
        a -= 1
    b = x
    while b < len(row) - 1 and row[b + 1]:
        b += 1
    return a, b


def _trace(ink: np.ndarray, x0: int, y0: int, step: int, maxgap: int, thin: float, lo: float, hi: float):
    """follow a stem's ink row by row from (x0, y0): its column may drift a pixel a row (a leaning stem); white is crossed only where no
    longer than `maxgap` and only between `lo` and `hi` (at the heads, never past them)"""
    H, W = ink.shape
    cx = float(x0)
    y = y0
    last = y0
    gap = 0
    xs: List[Tuple[int, float, int]] = []
    gaps: List[int] = []
    drift = 0.0
    while 0 <= y < H:
        ix = int(round(cx))
        hit = None
        for d in (0, -1, 1):
            if 0 <= ix + d < W and ink[y, ix + d]:
                hit = ix + d
                break
        if hit is None:
            gap += 1
            if gap > maxgap or not (lo <= y <= hi):
                break
        else:
            if gap:
                gaps.append(gap)
            gap = 0
            last = y
            a, b = _hrun(ink[y], hit)
            if b - a + 1 <= thin:
                nc = (a + b) / 2.0
                if abs(nc - cx) > 1:
                    nc = cx + np.sign(nc - cx)
                drift += abs(nc - cx)
                cx = nc
            xs.append((y, cx, b - a + 1))
        y += step
    return last, xs, gaps, drift


def stems_followed(ink: np.ndarray, xa: float, xb: float, ytop: float, ybot: float, sp: float, hh: float) -> List[Dict[str, Any]]:
    """ROUND 15's fallback: a stem followed through a lean, and across a worn break of up to one head (the page's own head height) at the
    heads only (Sean 2026-12-16: the worn hollow head whose stem stops at it). Seeds: thin ink rows near the chord."""
    thin = STEM_MAX_W_SP * sp
    lo = ytop - 0.55 * sp
    hi = ybot + 0.55 * sp
    maxgap = int(round(hh))
    H, W = ink.shape
    seeds = set()
    ys = list(np.arange(ytop - 3 * sp, ytop, sp / 4)) + list(np.arange(ytop, ybot, sp / 4)) + list(np.arange(ybot, ybot + 3 * sp, sp / 4))
    for x in range(max(0, int(xa - 0.3 * sp)), min(W - 1, int(xb + 0.3 * sp)) + 1):
        for yy in ys:
            y = int(yy)
            if not (0 <= y < H) or not ink[y, x]:
                continue
            a, b = _hrun(ink[y], x)
            if b - a + 1 > thin:
                continue
            seeds.add((int(round((a + b) / 2)), y))
    done: Dict[Tuple[int, int, int], Dict[str, Any]] = {}
    for c, y in sorted(seeds):
        up, xu, gu, du = _trace(ink, c, y, -1, maxgap, thin, lo, hi)
        dn, xd, gd, dd = _trace(ink, c, y, 1, maxgap, thin, lo, hi)
        a, b = up, dn
        if not (a <= ytop + 0.5 * sp and b >= ybot - 0.5 * sp and b - a <= (ybot - ytop) + 5 * sp):
            continue
        u = ytop - a
        d = b - ybot
        if not (u >= STEM_REACH_SP * sp or d >= STEM_REACH_SP * sp):
            continue
        pts = sorted(xu + xd)
        ym = (ytop + ybot) / 2
        xm = min(pts, key=lambda p: abs(p[0] - ym))[1]
        ws = [p[2] for p in pts if p[2] <= thin]
        if not ws:
            continue
        done[(round(xm), a, b)] = dict(x=xm, w=float(np.median(ws)), dir="up" if u >= d else "down", a=a, b=b,
                                       maxgap=max(gu + gd) if gu + gd else 0, drift=du + dd, how="followed")
    res: List[Dict[str, Any]] = []
    for _k, v in sorted(done.items(), key=lambda kv: kv[1]["x"]):
        if res and abs(v["x"] - res[-1]["x"]) <= max(2, 0.15 * sp) and v["dir"] == res[-1]["dir"]:
            if (v["b"] - v["a"]) > (res[-1]["b"] - res[-1]["a"]):
                res[-1] = v
            continue
        res.append(v)
    return res


# ---------------------------------------------------------------- the walk (one column of heads)


def walk(ink: np.ndarray, ll: Sequence[float], sp: float, boxes: Sequence[Sequence[float]], far_side: str, hh: float) -> Dict[str, Any]:
    """Walk one column's stem. `boxes` only say where to look (the column, which side of the stem the heads are). Returns what the ink
    showed: the stem, the crossings on the bare stem (`stem_lines`) with each one's run along its row (`stem_len`), the crossings past the
    heads on their far side (`far_lines`), the head rows (`heads_runs`), or `err` (why it cannot walk)."""
    H, W = ink.shape
    xa = min(b[0] for b in boxes)
    xb = max(b[2] for b in boxes)
    ytop = min(b[1] for b in boxes)
    ybot = max(b[3] for b in boxes)
    lt = line_thickness(ink, ll, xa, sp)
    res: Dict[str, Any] = dict(lt=lt)
    edge = ll[0] if far_side == "above" else ll[-1]
    far_y = ytop if far_side == "above" else ybot
    r0 = int(min(edge, far_y) - 1.6 * sp)
    r1 = int(max(edge, far_y) + 1.6 * sp)
    if r0 < 0 or r1 >= H or xa - 3 * sp < 0 or xb + 3 * sp >= W:
        res["err"] = WHY_OFF_PAGE
        return res
    st = stems_straight(ink, xa, xb, ytop + 0.25 * sp, ybot - 0.25 * sp, sp)
    if not st:
        # never in place of a straight stem already found: the follower only where the straight finder finds nothing
        st = stems_followed(ink, xa, xb, ytop + 0.25 * sp, ybot - 0.25 * sp, sp, hh)
    if not st:
        res["err"] = WHY_NO_STEM
        return res
    if len(set(s["dir"] for s in st)) > 1:
        res["err"] = WHY_TWO_STEMS
        return res
    cx = (xa + xb) / 2
    s = min(st, key=lambda s: abs(s["x"] - cx))
    sx = int(round(s["x"]))
    cens = [((b[0] + b[2]) / 2) for b in boxes]
    side = 1 if np.mean(cens) > sx else -1
    both = any(c > sx + 0.3 * sp for c in cens) and any(c < sx - 0.3 * sp for c in cens)
    near_y = ybot if far_side == "above" else ytop
    toward = (s["b"] >= near_y + 1.0 * sp) if far_side == "above" else (s["a"] <= near_y - 1.0 * sp)
    rows = list(range(r0, r1 + 1))
    gap = max(2, int(0.7 * sp))
    n2 = int(2.2 * sp)
    L, Rr, E = [], [], []
    for y in rows:
        row = ink[y]
        c = sx
        if not row[c]:
            for d in (1, -1, 2, -2):
                if row[c + d]:
                    c += d
                    break
        L.append(_contig(row, c, -1, 99) if row[c] else 0)
        Rr.append(_contig(row, c, 1, 99) if row[c] else 0)
        E.append(_segs_far(row, sx + side * 1, side, n2, gap))   # from the stem across the head side, white gaps up to a hole
    La, Ra, Ea = np.array(L), np.array(Rr), np.array(E)
    out = La if side > 0 else Ra
    o0 = float(np.median(out[out > 0])) if (out > 0).any() else 2.0
    hm = Ea >= HEAD_REACH_SP * sp
    heads = []
    for a, b in _runs(hm):
        if b - a + 1 >= HEAD_RUN_MIN_SP * sp:
            heads.append(dict(a=rows[a], b=rows[b], core=float(np.median(Ea[a:b + 1]))))
    m = max(2.0, 0.5 * lt)
    farx = np.zeros(len(rows), bool)
    for h in heads:
        ia = h["a"] - rows[0]
        ib = h["b"] - rows[0]
        lo = max(0, ia - int(0.3 * sp))
        hi = min(len(rows) - 1, ib + int(0.3 * sp))
        farx[lo:hi + 1] |= Ea[lo:hi + 1] >= h["core"] + m
    stemx = out >= o0 + m

    def thin_runs(mask):
        return [rows[0] + (a + b) / 2.0 for a, b in _runs(mask) if b - a + 1 <= max(STROKE_MAX_LT * lt, lt + 3)]
    stem_lines = thin_runs(stemx)
    lens = []
    for y in stem_lines:
        yy = int(round(y))
        best = 0
        for d in (-1, 0, 1):
            row = ink[yy + d]
            if row[sx]:
                best = max(best, _contig(row, sx, -1, int(12 * sp)) + _contig(row, sx, 1, int(12 * sp)))
        lens.append(best)
    res.update(sx=sx, sw=float(s["w"]), stem_how=s["how"], stem_dir=s["dir"], stem_a=int(s["a"]), stem_b=int(s["b"]), side=side,
               both=bool(both), toward=bool(toward), heads_runs=[(h["a"], h["b"]) for h in heads], far_lines=thin_runs(farx),
               stem_lines=stem_lines, stem_len=lens)
    return res


def edge_line(w: Dict[str, Any], ll: Sequence[float], sp: float, far_side: str) -> Tuple[float, bool]:
    """the staff's edge line read on the walk: the outermost crossing near the model's outer line that runs on like a staff line (a ledger
    line stops) -- (its row, True); the model's outer line where the walk shows none (False)"""
    sgn = -1 if far_side == "above" else 1
    e0 = ll[0] if sgn < 0 else ll[-1]
    c = [y for y, l in zip(w["stem_lines"], w.get("stem_len", [])) if l >= EDGE_RUNS_ON_SP * sp and -EDGE_NEAR_SP * sp <= sgn * (y - e0) <= EDGE_NEAR_SP * sp]
    if not c:
        return float(e0), False
    return float(min(c) if sgn < 0 else max(c)), True


def head_places(w: Dict[str, Any], ll: Sequence[float], sp: float, far_side: str, hh: float) -> Tuple[List[Dict[str, Any]], List[str], float, bool]:
    """Every head along the walked stem: its middle (ink), the lines the bare stem crosses between the edge line and it (`n`), whether a
    crossing leaves it at its middle (`on` True: on a line), at its edge (False: in the space beside it) or neither (None: silent), and
    its place (half-steps from the top line; 'in' for a head inside the staff, None where silent). A run of head rows as tall as two of the
    page's own heads holds two touching heads (`run` names the run each head came from). Returns (heads, how each run was read, edge row,
    edge seen on the walk)."""
    sgn = -1 if far_side == "above" else 1
    edge, seen = edge_line(w, ll, sp, far_side)
    runs_ = [(a, b) for a, b in w["heads_runs"] if sgn * ((a + b) / 2 - edge) > -0.6 * sp]
    cs: List[Tuple[float, int]] = []
    how: List[str] = []
    for i, (a, b) in enumerate(runs_):
        h = b - a + 1
        if TWO_HEADS_MIN * hh <= h <= TWO_HEADS_MAX * hh:
            cs += [(a + hh / 2, i), (b - hh / 2, i)]
            how.append("split")
        elif h <= ONE_HEAD_MAX * hh:
            cs.append(((a + b) / 2, i))
            how.append("one")
        else:
            how.append("tall")
    out = []
    for yc, i in cs:
        n = sum(1 for y in w["stem_lines"] if EDGE_OWN_SP * sp < sgn * (y - edge) and sgn * (y - yc) < -ON_LINE_SP * sp)
        mid = [y for y in w["stem_lines"] if abs(y - yc) <= ON_LINE_SP * sp]
        ed = [y for y in w["stem_lines"] if ON_LINE_SP * sp < abs(y - yc) <= HEAD_EDGE_SP * sp]
        on = True if mid else (False if ed else None)
        p: Any = None if on is None else ((-(2 * n + (2 if on else 1))) if sgn < 0 else 8 + 2 * n + (2 if on else 1))
        if sgn * (yc - edge) < BEYOND_EDGE_SP * sp:
            p = "in"
        out.append(dict(yc=float(yc), n=int(n), on=on, place=p, run=i))
    return out, how, edge, seen


# ---------------------------------------------------------------- the page


def is_head_class(cls: Any) -> bool:
    """a black, half or whole notehead box -- a box only says where to look: a box named whole may stand on a stemmed chord (Litolff p9
    Flute 288, folded with a half-note box on one head); a whole note has no stem, and there the walk finds none and is silent"""
    c = str(cls)
    return (c.startswith("noteheadBlack") or c.startswith("noteheadHalf") or c.startswith("noteheadWhole")) and not c.endswith("Small")


def head_kind(classes: Sequence[Any]) -> str:
    """the chord's kind for the page's own head size: half where any of its boxes names a half-note head, else black (the box identifies
    the kind; the size is the page's own ink)"""
    return "half" if any(str(c).startswith(("noteheadHalf", "noteheadWhole")) for c in classes) else "black"


def head_height_sp(size_rows: Sequence[Dict[str, Any]], kind: str) -> Tuple[Optional[float], str]:
    """this page's own head height of `kind`, in staff spaces: the 2.616 row's median where it was filed; else the median of the values
    its abstention carries where they are at least `HEAD_SIZE_MIN_MARKS`; else None ("cannot tell" -- never a size carried from another
    kind). `size_rows`: the page's `Q.PAGE_SIZE` rows and refusals as dicts (value / detail / refused)."""
    for r in size_rows:
        d = r.get("detail") or {}
        if not r.get("refused") and r.get("value") == kind and d.get("kind") == kind:
            med = (d.get("height_sp") or {}).get("median")
            if med:
                return float(med), "page_size"
    for r in size_rows:
        d = r.get("detail") or {}
        if r.get("refused") and d.get("kind") == kind:
            vals = [float(v[1]) for v in d.get("values") or () if v and len(v) > 1]
            if len(vals) >= HEAD_SIZE_MIN_MARKS:
                return float(np.median(vals)), "page_size_values"
    return None, "cannot_tell"


def _columns(heads: Dict[str, Dict[str, Any]]) -> List[List[str]]:
    """head boxes of one cell that look at one column of the page (their widths overlap): where to look only -- the walk then reads the
    stem and the heads from the ink"""
    by_cell: Dict[str, List[str]] = collections.defaultdict(list)
    for k in heads:
        by_cell[k.rsplit("/", 1)[0]].append(k)
    out = []
    for _cell, ks in sorted(by_cell.items()):
        ks = sorted(ks, key=lambda k: heads[k]["bbox"][0])
        parent = {k: k for k in ks}

        def find(a):
            while parent[a] != a:
                parent[a] = parent[parent[a]]
                a = parent[a]
            return a
        for i, a in enumerate(ks):
            ba = heads[a]["bbox"]
            for b in ks[i + 1:]:
                bb = heads[b]["bbox"]
                ov = min(ba[2], bb[2]) - max(ba[0], bb[0])
                if ov >= COLUMN_OVERLAP * min(ba[2] - ba[0], bb[2] - bb[0]):
                    parent[find(a)] = find(b)
        comps: Dict[str, List[str]] = collections.defaultdict(list)
        for k in ks:
            comps[find(k)].append(k)
        out += [sorted(c) for c in comps.values()]
    return out


def read_column(ink: np.ndarray, line_ys: Sequence[float], boxes: Sequence[Sequence[float]], kind: str, size_rows: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
    """One column of head boxes on one staff: the walk and every head along the stem, or why it is silent. Pure (ink and rows in)."""
    from . import head_place_ink as HPI
    sp0 = (line_ys[-1] - line_ys[0]) / 4.0
    cxm = float(np.mean([(b[0] + b[2]) / 2 for b in boxes]))
    ll = HPI.local_lines(ink, [float(v) for v in line_ys], sp0, cxm)
    sp = (ll[-1] - ll[0]) / 4.0
    cy = float(np.mean([(b[1] + b[3]) / 2 for b in boxes]))
    far_side = "above" if cy < ll[2] else "below"
    hsp, hsrc = head_height_sp(size_rows, kind)
    base = dict(far_side=far_side, lines=[round(float(v), 1) for v in ll], sp=round(sp, 3), kind=kind, head_h_sp=hsp, head_h_from=hsrc)
    if hsp is None:
        return dict(base, why=WHY_NO_SIZE)
    hh = hsp * sp
    w = walk(ink, ll, sp, boxes, far_side, hh)
    base.update(lt=w.get("lt"), head_h_px=round(hh, 2))
    if w.get("err"):
        return dict(base, why=w["err"])
    base.update(stem=dict(x=w["sx"], w=w["sw"], how=w["stem_how"], dir=w["stem_dir"], a=w["stem_a"], b=w["stem_b"]),
                crossings=[round(y, 1) for y in w["stem_lines"]], crossing_runs=[int(v) for v in w["stem_len"]])
    if w["both"]:
        return dict(base, why=WHY_BOTH_SIDES)
    if not w["toward"]:
        return dict(base, why=WHY_AWAY)
    hp, how, edge, seen = head_places(w, ll, sp, far_side, hh)
    base.update(edge=round(edge, 1), edge_seen_on_walk=seen, runs=how,
                heads=[dict(yc=round(h["yc"], 1), n=h["n"], on=h["on"], place=h["place"], run=h["run"]) for h in hp])
    return base


def heads_of_marks(col: Sequence[str], heads: Dict[str, Dict[str, Any]], r: Dict[str, Any]) -> Dict[str, Optional[int]]:
    """which head along the stem each box of the column is: the boxes grouped into MARKS first (`Q.MARK_GROUP`: two boxes the page-wide pass
    found on one piece of ink are one head -- Probe DH round 3, one ink mark boxed twice), then -- where the column holds exactly as many marks
    as the walk read heads -- the marks matched to the heads in their order down the page. A box only says WHICH head it is; its place is the
    walk's ink. Where the counts differ, every box is None (the rule is silent: never a head added or dropped)."""
    hp = r.get("heads") or []
    none = {k: None for k in col}
    if r.get("why") or not hp:
        return none
    marks: Dict[str, List[str]] = collections.defaultdict(list)
    for k in col:
        marks[str(heads[k].get("mark") or k)].append(k)
    if len(marks) != len(hp):
        return none
    def mid(ks):
        return float(np.mean([(heads[k]["bbox"][1] + heads[k]["bbox"][3]) / 2 for k in ks]))
    order = sorted(marks.values(), key=mid)
    hord = sorted(range(len(hp)), key=lambda i: hp[i]["yc"])
    out = dict(none)
    for ks, i in zip(order, hord):
        for k in ks:
            out[k] = i
    return out


def read_page(ink: np.ndarray, staves: Dict[Tuple[int, int], Sequence[float]], heads: Dict[str, Dict[str, Any]],
              size_rows: Sequence[Dict[str, Any]]) -> Tuple[Dict[str, Dict[str, Any]], Dict[str, int]]:
    """Every column of head boxes with a box beyond its staff: box key -> its row detail. `staves`: (system, staff in system) -> the five
    line rows; `heads`: box key ('glyph/p/sys/staff/cell/i') -> {cls, bbox (page px)}. Returns (rows by box key, a page summary)."""
    rows: Dict[str, Dict[str, Any]] = {}
    summary: Dict[str, int] = collections.Counter()
    for col0 in _columns(heads):
        parts = col0[0].split("/")
        line_ys = staves.get((int(parts[2]), int(parts[3])))
        if not line_ys or len(line_ys) != 5:
            continue
        sp0 = (line_ys[-1] - line_ys[0]) / 4.0
        for col in _chains(col0, heads, sp0):
            _read_one(ink, line_ys, sp0, col, heads, size_rows, rows, summary)
    return rows, dict(summary)


def _chains(col: Sequence[str], heads: Dict[str, Dict[str, Any]], sp0: float) -> List[List[str]]:
    """the boxes of one column split where a gap of more than `CHAIN_GAP_SP` spaces stands between one box and the next down the page:
    heads on one stem stand close (touching, or a line or two apart); a box far below is another note (where to look only)"""
    ks = sorted(col, key=lambda k: heads[k]["bbox"][1])
    out: List[List[str]] = []
    bottom = None
    for k in ks:
        b = heads[k]["bbox"]
        if out and bottom is not None and b[1] <= bottom + CHAIN_GAP_SP * sp0:
            out[-1].append(k)
            bottom = max(bottom, b[3])
        else:
            out.append([k])
            bottom = b[3]
    return [sorted(c) for c in out]


def _read_one(ink: np.ndarray, line_ys: Sequence[float], sp0: float, col: List[str], heads: Dict[str, Dict[str, Any]],
              size_rows: Sequence[Dict[str, Any]], rows: Dict[str, Dict[str, Any]], summary: Dict[str, int]) -> None:
    """one chain of boxes: walk it if a box stands beyond the staff; a row detail per box into `rows`"""
    boxes = [heads[k]["bbox"] for k in col]
    # where to look: a column with a box whose middle stands beyond the staff's outer line
    if not any((b[1] + b[3]) / 2 < line_ys[0] - 0.5 * sp0 or (b[1] + b[3]) / 2 > line_ys[-1] + 0.5 * sp0 for b in boxes):
        return
    r = read_column(ink, line_ys, boxes, head_kind([heads[k]["cls"] for k in col]), size_rows)
    summary["columns"] += 1
    summary[r.get("why") or "walked"] += 1
    heads_of = heads_of_marks(col, heads, r)
    marks = {k: str(heads[k].get("mark") or k) for k in col}
    reps = {m: (heads[k].get("rep") if heads[k].get("rep") in col else k) for k, m in sorted(marks.items(), reverse=True)}
    mids = {k: round((heads[k]["bbox"][1] + heads[k]["bbox"][3]) / 2, 1) for k in col}
    for k in col:
        j = heads_of[k]
        d = dict(r, unit=list(col), head=j, heads_of=dict(heads_of), marks=dict(marks), reps=dict(reps), mids=dict(mids))
        if not r.get("why") and j is None:
            d["box_why"] = WHY_NO_HEAD
        rows[k] = d


def value_of(d: Dict[str, Any]) -> int:
    """the row's value: the place of the head this box lies on (half-steps from the top line), or `NO_PLACE`"""
    j = d.get("head")
    if j is None:
        return NO_PLACE
    p = (d.get("heads") or [])[j].get("place")
    return int(p) if isinstance(p, int) and not isinstance(p, bool) else NO_PLACE


def heads_from_log(log: Any, page: int) -> Dict[str, Dict[str, Any]]:
    """the page's notehead boxes from the log's `Q.GLYPH_BOX` rows (class, page-px box): where to look"""
    from . import record as R
    from .record import Observation, Q
    out: Dict[str, Dict[str, Any]] = {}
    for o in log.all_rows():
        if not isinstance(o, Observation) or o.quantity != Q.GLYPH_BOX:
            continue
        s = o.subject
        if getattr(s, "page", None) != page or o.subject.to_key().split("/")[0] != "glyph":
            continue
        v = o.value
        cls = v[0] if isinstance(v, (list, tuple)) else v
        bb = (o.detail or {}).get("bbox_page_px")
        if bb and is_head_class(cls):
            out[s.to_key()] = dict(cls=str(cls), bbox=[float(x) for x in bb])
    for k, d in out.items():
        mg = log.rows(Q.MARK_GROUP, R.Subject.from_key(k))
        if mg:
            d["mark"] = str(mg[-1].value)
            d["rep"] = (mg[-1].detail or {}).get("rep")
    return out


def size_rows_from_log(log: Any, page: int) -> List[Dict[str, Any]]:
    """the page's own `Q.PAGE_SIZE` rows and refusals (ROADMAP 2.616), as plain dicts"""
    from . import record as R
    from .record import Q
    sub = R.page(int(page))
    out = [dict(value=r.value, detail=dict(r.detail or {}), refused=False) for r in log.rows(Q.PAGE_SIZE, sub)]
    out += [dict(value=None, detail=dict(r.detail or {}), refused=True) for r in log.refusals(Q.PAGE_SIZE, sub)]
    return out


def gather_far_chord_stem_walk(log: Any, page: int, rgb: Any, staves: Dict[Tuple[int, int], Sequence[float]], *,
                               progress: bool = False) -> Dict[str, int]:
    """ROADMAP 2.685 (switch `OMR_FAR_CHORD_STEM_WALK`, ON since landing run 11, 2026-12-27; the caller gates). STAGED GATHER, decides nothing: every column of notehead
    boxes with a box beyond its staff is walked along its stem (`read_page`), and each box gets `Q.FAR_CHORD_STEM_WALK` -- an observation
    whose value is the place of the head it lies on, or an abstention (`why`) where the walk is silent. `staves`: (system, staff in system)
    -> the staff model's five line rows. Read only by `adjudicators.position.adjudicate_notehead_position`."""
    from . import record as R
    from .record import Q, READERS, ABSTAIN
    from .gather import FRAME_PAGE
    if rgb is None:
        return {}
    ink = binarise(rgb)
    rows, summary = read_page(ink, staves, heads_from_log(log, page), size_rows_from_log(log, page))
    for k, d in sorted(rows.items()):
        sub = R.Subject.from_key(k)
        v = value_of(d)
        if d.get("why"):
            log.abstain(sub, Q.FAR_CHORD_STEM_WALK, reader=READERS.FAR_CHORD_STEM_WALK, frame=FRAME_PAGE, reason=ABSTAIN.FAR_CHORD_WALK_SILENT, **d)
        else:
            log.observe(sub, Q.FAR_CHORD_STEM_WALK, v, reader=READERS.FAR_CHORD_STEM_WALK, frame=FRAME_PAGE, **d)
    if progress:
        print("  gather far-chord stem walk (2.685) p%d: %s" % (page, dict(summary)), flush=True)
    return summary


# ---------------------------------------------------------------- the rule (pure; ADJUDICATE calls it)


def is_beyond(p: Any) -> bool:
    """a place outside the five lines (above the top line or below the bottom one)"""
    return isinstance(p, int) and not isinstance(p, bool) and (p < 0 or p > 8)


def written_heads(row: Dict[str, Any], readers_place: Dict[str, Optional[int]]) -> Optional[List[Dict[str, Any]]]:
    """the column's written heads in order down the page, from its boxes (`readers_place`: each box that is a written head -> the readers'
    place): boxes the page-wide pass found on one piece of ink (`marks`) are one head, placed where the box that speaks for the mark (`reps`)
    is placed; two heads next to each other that the readers put on the SAME place are one head too (one ink mark boxed twice a step apart
    and not grouped: Litolff p2 Flutes 52). Each: {boxes, place, mid}. None where a box has no readers' place."""
    marks, reps, mids = row.get("marks") or {}, row.get("reps") or {}, row.get("mids") or {}
    if any(readers_place.get(k) is None for k in readers_place) or any(k not in mids for k in readers_place):
        return None
    by: Dict[str, List[str]] = collections.defaultdict(list)
    for k in readers_place:
        by[str(marks.get(k) or k)].append(k)
    hs = []
    for m, ks in by.items():
        rep = reps.get(m) if reps.get(m) in ks else sorted(ks)[0]
        hs.append(dict(boxes=sorted(ks), place=int(readers_place[rep]), mid=float(np.mean([mids[k] for k in ks]))))
    hs.sort(key=lambda h: h["mid"])
    out: List[Dict[str, Any]] = []
    for h in hs:
        if out and out[-1]["place"] == h["place"]:
            out[-1] = dict(boxes=out[-1]["boxes"] + h["boxes"], place=h["place"], mid=(out[-1]["mid"] + h["mid"]) / 2)
        else:
            out.append(h)
    return out


def rule(me: str, row: Dict[str, Any], readers_place: Dict[str, Optional[int]]) -> Optional[Dict[str, Any]]:
    """Does the walk contest the readers' place of box `me`? `row`: this box's walk detail (the heads along its column's stem; its boxes'
    marks, the box that speaks for each mark, and each box's middle -- boxes only say WHICH head); `readers_place`: each box of the column
    that is a written head (boxes refused as heads left out) -> the place the readers give it today. The written heads (`written_heads`)
    are matched to the walk's heads in their order down the page, and only where there are exactly two of each. Returns None (silent), or
    {walk, readers, partner_place, touching}: the walk's place for this head, the readers' place it contests, the agreed head's place, and
    whether the two heads are one blot of touching ink (then the third FOLLOWS, Sean 2026-12-23)."""
    heads = row.get("heads") or []
    if row.get("why") or len(heads) != 2 or me not in readers_place:
        return None
    places = [h.get("place") for h in heads]
    if not all(is_beyond(p) for p in places):
        return None                                   # never for a head inside the staff, never where the walk is silent on either
    if abs(places[0] - places[1]) != 2:
        return None                                   # never any interval but a third
    wh = written_heads(row, readers_place)
    if wh is None or len(wh) != 2:
        return None                                   # never to add or drop a head
    order = sorted(range(2), key=lambda i: heads[i]["yc"])
    j = next((n for n in range(2) if me in wh[n]["boxes"]), None)
    if j is None:
        return None
    mine, other = places[order[j]], places[order[1 - j]]
    if wh[1 - j]["place"] != other:
        return None                                   # the walk does not agree with the other head: silent
    r = readers_place[me]
    if wh[j]["place"] == mine or r == mine or not is_beyond(r):
        return None                                   # the readers already agree, or the head to move is written inside the staff
    touching = heads[0].get("run") == heads[1].get("run")
    return dict(walk=int(mine), readers=int(r), partner_place=int(other), touching=bool(touching))
