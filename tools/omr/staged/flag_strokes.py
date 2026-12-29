"""HOW MANY FLAGS A STEM CARRIES, COUNTED FROM THE FLAG'S OWN INK AND FROM NOTHING ELSE. STAGED GATHER, ROADMAP 2.714.

Sean, 2026-12-28: *"Yes send it. This is a process issue that will play out later on, even if it's not showing up much right now on these pages. Don't let
the box and the ink interfere, and make sure you're just counting the ink."*

THE RULE, as a musician says it: from the free tip of the stem, count the separate strokes that leave the stem on the flag's side (its RIGHT, whichever
way the stem points) and fall away toward the notehead, down to the notehead's own ink, the staff lines taken out. One is an eighth, two a sixteenth,
three a thirty-second, four a sixty-fourth. NEVER: a box, or a box's name; the notehead; a staff or ledger line (level); a slash, a slur's end or a letter
(they go through the stem, lie level, or rise); a dot or a rest (it does not touch the stem). Where strokes are there and cannot be told apart, the answer
is "at least one, and we could not count them" with the reason -- never a number, never "none".

EVERY VALUE IS INK. No function here takes a box: the caller hands in the stem's own two edges, its free tip and its length (the stem reader's own ink
stroke, `Q.STEM`), and the two rasters -- the staff-erased ink and the raw ink. No box says where the head begins, which ink is another mark's, or how
many flags there are.

THE CASE IT ANSWERS (Brahms p25 Cello 491, Sean: one flag and nothing else touching). The old counter (`gather.stem_tip_hooks`) stopped at the notehead's
BOX edge; the head's own rim showed under that edge and was taken for a second stroke, so the ink said "one or two" and the box's name settled it. The staff
line had been taken out whole and had no share in it.

HOW IT IS READ, in the stem's own frame (row 0 stands `TOP` above the free tip, rows run toward the head, whichever way the stem points):
  1. the tip: a hairline break in the stem does not end it, only where the stem goes straight on past the break (`_real_tip`);
  2. the staff line comes out; where the raw ink is thicker than the line itself, more than the line is there and that ink is kept;
  3. the head: a solid core beside the stem on either side; its ink is wiped and the count stops there;
  4. only ink joined to the stem is looked at;
  5. each stroke is followed outward column by column; where two meet, each one's own reading ends;
  6. a stroke is a flag where it falls away from the tip; level or rising ink is a line, a slur or a beam;
  7. the strokes must stand in a stack as flags do, or the count is refused (`WHY_*`).

ROUND 2, for the flags seen and not counted (every one on Sean's pages that he answered is an eighth, one flag):
  8. WHITE PAPER UNDER THE FLAG (`_stands_alone`): two flags stand one above the other with white paper between them on their way out. Where a flag is already
     seen, and one stroke alone goes out from the stem with white paper above and below it, it is one flag, however a staff line has torn or thickened its
     root. NEVER where a letter, a slur or a second stroke stands in that place; never more than one; never a flag where none was seen.
  9. A STEM ENDS WHERE ITS OWN INK ENDS (`_off_another_head`, `GOES_ON_STRAIGHT`): a head it has run into at its free tip is another note's, and the tip is
     where the stem leaves that head; past a hairline break the stem goes on where a whole flag hangs from what goes on. NEVER the stem's own head (a chord is
     deeper than one head), a staff line, a repeat stroke, or a letter printed under the stem.

CONVENTION ASSUMED: a flag hangs from the free tip on the right and curves toward the head; stacked flags leave the stem about a staff space apart or less.
WHAT WOULD FALSIFY IT: a plate whose flags are straight and level (some modern hand-copied scores). NOT CONFIRMED by Sean for three or four flags: his truth
pages hold none. Measured on four publishers (Litolff, Breitkopf, Simrock, the Berlioz edition); the numbers are in the lane's report, ROADMAP 2.714."""

from __future__ import annotations

import os
from typing import Any, Dict, List, Optional, Sequence, Tuple

FLAG_STROKES_ENV = "OMR_FLAGS_COUNTED_FROM_THEIR_OWN_INK"


def enabled() -> bool:
    """`OMR_FLAGS_COUNTED_FROM_THEIR_OWN_INK` (ROADMAP 2.714), LANDED ON 2026-12-29 (landing run 19), default ON (deny-list: 0/false/no/off). ON, this reader replaces `stem_tip_ink`,
    `stem_tip_window`, `stem_tip_hooks` and their box edges and box blockers in GATHER, and ADJUDICATE takes no count from a flag box."""
    return os.environ.get(FLAG_STROKES_ENV, "").strip().lower() not in ("0", "false", "no", "off")


# All in staff spaces unless the name says otherwise.
BESIDE = 0.35               # the stem stands this near the left edge of the mark called a flag
TOP = 0.4                   # rows kept above the free tip
MAX_FLAGS = 4               # a sixty-fourth: more strokes than that is not a stack of flags
TIP_BREAK = 0.15            # a hairline break in the stem's own ink
TIP_STRAIGHT = 0.10         # past the break the stem's left edge stays this straight (a letter's does not)
TIP_PAST_MIN = 0.4          # ... over at least this much ink
LINE_KEEP = 1.3             # raw ink thicker than this many line thicknesses is more than the line
THROUGH = 0.4               # a stroke crossing a line leaves it no further than this along the line from where it went in
HEAD_SOLID_FROM, HEAD_SOLID_TO = 0.12, 0.85        # the head's solid core stands this far out from the stem
HEAD_SOLID_SHARE = 0.97
HEAD_SOLID_TALL = 0.40
REACH = 4.4                 # flags hang within this far of the tip
ROOM = 1.2                  # less room than this between tip and head (or a beam's solid ink): nothing can be counted
THIN = 0.10                 # a run thinner than this is not a stroke
OUT_FROM, OUT_TO, BORN_BY = 0.08, 0.80, 0.30       # strokes are followed over these columns, and start by the third
JUMP = 0.18                 # a stroke that thickens by more than this from one column to the next has met something else
LONG_ENOUGH = 0.15          # a stroke followed for less than this before it met other ink is a stub
GOES_OUT = 0.30             # ... and one standing alone that ended by itself within this: a slur's end or a swelling at the stem, not a flag
WELL_OUT = 0.45             # ... and on the second look (carried through a staff line) shorter than this
STEEP = 1.0                 # ... or falling less steeply than this: what lies along the line is a slur or a hairpin
FALL = 0.55                 # a flag's middle falls at least this much toward the head per unit outward (515 true first flags: .64 and up; a slur's end: .46)
PAST_TIP = -0.30            # a stroke that starts this far past the tip came from there
UNDERSIDE = 0.05            # the lower edge of a flag standing alone goes down at least this far from where it leaves the stem
SETTLED = 0.12              # ... read once the stroke is this far out and this far down
UPPER_OUT, UPPER_FALL = 0.70, 0.82     # a stroke whose lower side runs into other ink: its UPPER edge alone, all the way out, falling this steeply
#                             (real flags .89 and up; a slur or a repeat stroke .75 and under)
TOUCH_TALL, TOUCH_ABOVE = 0.50, -0.35      # a mark that only touches the stem's left: no taller than this, and it does not go up past the tip
AT_THE_EDGE = 0.10          # a tip this near the edge of the picture may go on past it
LINE_SHARE = 0.75           # a stroke with this share of its rows on a staff or ledger line is the line
FIRST = 1.45                # the first flag starts within this far of the tip
CLEAR_MAX = 0.75            # two flags have no more clear stem than this between them: more, and one of the stack was not read
ROOT_MAX = 1.42             # one flag's root is no taller than this
THICK_ROOT = 0.3            # a root this thick, standing in the stack and followed only a little way out, may be one more flag
ALONE_FROM, ALONE_TO = 0.12, 0.70      # the way out over which white paper is looked for above and below a flag already seen
ALONE_LINE = 0.12           # ink standing off a staff line by less than this is the line's own swelling
ALONE_STACK = 1.2           # the next stroke of a stack starts within this of the last one's end
ALONE_TWO = 0.20            # a second stroke on more of the way out than this is not white paper
ALONE_TALL = 1.35           # one flag is no taller than this once it has left its root
ALONE_TORN = 1.0            # ... and no taller than this where it was seen only on the second look (an accidental's upright and its side: 1.32)
ALONE_DROP, ALONE_DROP_TO = 1.4, 1.25  # with other ink on the stem's left, the stroke must also come down this far (a repeat stroke: 1.27 at most), followed this far out
HEAD_WIDE, HEAD_DEEP, HEAD_ONE = 0.9, 0.7, 1.5       # ink across the free tip this wide over this many rows together is another note's head, which the stem has run into
#                             (a repeat stroke is shallower); no deeper than one head: a chord is
GOES_ON_STRAIGHT = 0.30     # past a break the stem's left edge may wander this far, where a whole flag then hangs from what goes on

WHY_NONE = "nothing_leaves_the_stem"            # a positive reading: no flag
WHY_ROOM = "no_room"                            # the head (or a beam's solid ink) stands at this end
WHY_NO_STEM = "no_stem_ink"
WHY_CROSSES = "crosses_both_sides"              # what is at the tip goes through the stem: a slur, a slash, a letter
WHY_PAST = "starts_past_the_tip"                # the first stroke starts too far from the tip to be a flag's
WHY_UNRESOLVED = "unresolved"                   # strokes run together, or a thick root that could not be followed
WHY_SPACING = "spacing"                         # strokes that do not stand as a stack of flags, or a root too tall to be one flag's
WHY_TORN = "torn_at_a_staff_line"               # one stroke, seen only when it is carried through the staff line that tore it
WHY_HIDDEN = "runs_into_other_ink"              # one stroke, its lower side lost in other ink: another flag could stand there
WHY_TOUCHED = "a_mark_touches_the_stem"         # one stroke, and a short mark on the stem's other side
WHY_EDGE = "tip_at_the_edge_of_the_picture"     # the stem goes to the edge of the crop: its tip, and what hangs there, may lie beyond
WHY_COUNTED = "counted"
#: at least one flag is there and the count is refused; the other refusals say nothing about a flag
FLAG_SEEN = (WHY_UNRESOLVED, WHY_SPACING, WHY_TORN, WHY_HIDDEN, WHY_TOUCHED)


def _runs(v: Any) -> List[Tuple[int, int]]:
    import numpy as np
    d = np.flatnonzero(np.diff(np.concatenate(([0], np.asarray(v, dtype=np.int8), [0]))))
    return list(zip(d[::2].tolist(), d[1::2].tolist()))


def _stem_frame(m: Any, x0: float, x1: float, tip: float, into: float, sp: float, length: float) -> Tuple[Any, int, int]:
    """`m` in the stem's own frame, and the stem's two edges in it."""
    import numpy as np
    H, W = m.shape
    n = int((length + 1.3) * sp)
    ys = int(round(tip - into * TOP * sp)) + int(into) * np.arange(n)
    xa, xb = int(round(x0 - 1.5 * sp)), int(round(x1 + 2.0 * sp))
    out = np.zeros((n, xb - xa), bool)
    ok = (ys >= 0) & (ys < H)
    c0, c1 = max(0, xa), min(W, xb)
    out[np.ix_(np.where(ok)[0], np.arange(c0 - xa, c1 - xa))] = m[np.ix_(ys[ok], np.arange(c0, c1))]
    return out, int(round(x0)) - xa, int(round(x1)) - xa


def _solid_core(ink: Any, edge: int, step: int, sp: float) -> Optional[Tuple[int, int]]:
    """The rows of a head's solid ink beside the stem, or None."""
    a, b = ((edge + int(HEAD_SOLID_FROM * sp), edge + int(HEAD_SOLID_TO * sp)) if step > 0 else
            (edge - int(HEAD_SOLID_TO * sp), edge - int(HEAD_SOLID_FROM * sp)))
    for r0, r1 in _runs(ink[:, max(0, a):b].mean(1) >= HEAD_SOLID_SHARE):
        if r1 - r0 >= HEAD_SOLID_TALL * sp:
            return r0, r1
    return None


def stem_beside(raw: Any, box: Tuple[float, float, float, float], sp: float) -> Optional[Tuple[float, float, float, float]]:
    """The stem's own ink beside a mark called a flag, `(x, y, w, h)`, where no stem was filed; None where no ink stands there. `box` says only where to look:
    a flag of either direction leaves its stem to the RIGHT, so the stem is the longest upright stroke at the mark's left edge that the mark stands beside."""
    H, W = raw.shape
    bx, by, _bw, bh = box
    best: Dict[int, Tuple[int, int]] = {}
    for x in range(max(0, int(bx - BESIDE * sp)), min(W, int(bx + BESIDE * sp) + 1)):
        col, y = raw[:, x], max(0, int(by))
        stop = min(H, int(by + bh))
        while y < stop:
            if not col[y]:
                y += 1
                continue
            a = y
            while a > 0 and col[a - 1]:
                a -= 1
            b = y
            while b < H and col[b]:
                b += 1
            if x not in best or b - a > best[x][1] - best[x][0]:
                best[x] = (a, b)
            y = b
    if not best:
        return None
    at = max(best, key=lambda k: best[k][1] - best[k][0])
    a, b = best[at]
    lo = hi = at
    near = lambda k: k in best and min(best[k][1], b) - max(best[k][0], a) >= .6 * (b - a)
    while near(lo - 1):
        lo -= 1
    while near(hi + 1):
        hi += 1
    return float(lo), float(a), float(hi + 1 - lo), float(b - a)


def _real_tip(raw: Any, x0: float, x1: float, tip: float, into: float, sp: float, straight: Optional[float] = None) -> Tuple[float, float]:
    """`(tip, how far it moved)`: past a hairline break the stem goes on, only where its left edge goes on straight -- a letter's does not."""
    H, W = raw.shape
    a, b = max(0, int(x0)), min(W, int(-(-x1 // 1)) + 1)
    y = int(round(tip - (1 if into < 0 else 0)))
    q: List[bool] = []
    for i in range(1, int(2.0 * sp)):
        z = y - int(into) * i
        if not 0 <= z < H:
            break
        q.append(bool(raw[z, a:b].any()))
    n, i, g = len(q), 0, int(TIP_BREAK * sp)
    while i < n and not q[i]:
        i += 1
    if i > g:
        return tip, 0.0
    j = last = i
    while j < n:
        if q[j]:
            last = j
        elif j - last > g:
            break
        j += 1
    end = last + 1
    if all(q[:max(1, int(TIP_BREAK * sp))]):
        return tip, 0.0                         # no break: the stem's reader ended it there on purpose
    edges = []
    for k in range(i + 1, end + 1):
        row = raw[y - int(into) * k] if 0 <= y - int(into) * k < H else None
        if row is None:
            continue
        c = next((v for v in range(a, min(W, b + int(.1 * sp))) if row[v]), None)
        if c is None:
            continue
        while c > 0 and row[c - 1] and a - c <= .35 * sp:
            c -= 1
        if a - c <= .3 * sp:
            edges.append(c)
    edges.sort()
    n = len(edges)
    if (n < TIP_PAST_MIN * sp or edges[int(.95 * (n - 1))] - edges[int(.05 * (n - 1))] > (TIP_STRAIGHT if straight is None else straight) * sp
            or abs(edges[n // 2] - x0) > .15 * sp or sum(q[:end]) < TIP_PAST_MIN * sp):
        return tip, 0.0
    return tip - into * end, end / sp


def _own_edges(ink: Any, s0: int, s1: int, sp: float, length: float) -> Tuple[int, int]:
    """The stem's two edges from its own ink rows (the box can cut its side)."""
    n, W = ink.shape
    mid, rows = (s0 + s1) // 2, []
    for y in range(int(.7 * sp), min(n, int((min(length - .8, 3.5) + TOP) * sp))):
        c = next((q for q in (mid, mid - 2, mid + 2, s0, s1) if 0 <= q < W and ink[y, q]), None)
        if c is None:
            continue
        a = b = c
        while b + 1 < W and ink[y, b + 1]:
            b += 1
        while a > 0 and ink[y, a - 1]:
            a -= 1
        rows.append((a, b))
    if len(rows) < .5 * sp:
        return s0, s1
    rights, lefts = sorted(b for _a, b in rows), sorted((a for a, _b in rows), reverse=True)
    lim = int(.2 * sp)
    return min(s0, max(lefts[len(lefts) // 4], s0 - lim)), max(s1, min(rights[len(rights) // 4], s1 + lim))


def _line_out_flag_kept(erased: Any, raw: Any, s1: int, sp: float, through: bool = False) -> Any:
    """The staff-erased ink, with the ink put back where the raw run is thicker than the line: the eraser takes a flag's ink where it crosses a line.
    `through` (the second look only): also the line's ink between a stroke's two halves, where it goes in on one side and comes out on the other."""
    W = raw.shape[1]
    gone, out = raw & ~erased, erased.copy()
    th = sorted(b - a for x in range(0, W, 3) for a, b in _runs(gone[:, x]) if b - a <= .45 * sp)
    line = th[len(th) // 2] if th else .15 * sp
    for x in range(max(0, s1), min(W, s1 + int(1.6 * sp))):
        for a, b in _runs(raw[:, x]):
            if b - a > LINE_KEEP * line and gone[a:b, x].any():
                out[a:b, x] = True
    if not through:
        return out
    # a stroke that goes into the line on one side and comes out on the other goes through it: the ink between is the stroke's too
    r, H = max(1, int(round(THROUGH * sp))), raw.shape[0]
    src = erased.copy()
    src[:, :s1 + 1] = False                     # the stem goes through every line: it is no stroke beside itself
    for x in range(max(0, s1 + 1), min(W, s1 + int(1.6 * sp))):
        for a, b in _runs(gone[:, x]):
            if a > 1 and b < H - 1:
                lo, hi = max(s1 + 1, x - r), min(W, x + r + 1)
                if src[a - 2:a, lo:hi].any() and src[b:b + 2, lo:hi].any():
                    out[a:b, x] = True
    return out


def _stop_at_the_head(ink: Any, kept: Any, s0: int, s1: int, sp: float, length: float) -> int:
    """Wipes the head's ink out of `kept` (in place) and returns the row the count stops at. The head is ink: a solid core beside the stem."""
    n, W = ink.shape
    ends = []
    for core, cols in ((_solid_core(ink, s1, 1, sp), range(s1 + 1, min(W, s1 + int(1.9 * sp)))),
                       (_solid_core(ink, s0, -1, sp), range(max(0, s0 - int(1.5 * sp)), s0))):
        if core is None:
            continue
        ends.append(core[0])
        mid, lim = (core[0] + core[1]) // 2, max(0, core[0] - int(.45 * sp))
        for x in cols:
            if not kept[mid, x]:
                continue
            y = z = mid
            while y >= lim and kept[y, x]:
                y -= 1
            while z < n and kept[z, x]:
                z += 1
            kept[y + 1:z, x] = False
    return min(ends) if ends else int((length - .6 + TOP) * sp)


def _follow(comp: Any, line: Any, s1: int, sp: float, through: bool = False) -> List[Tuple[List[Tuple[int, int, int]], Optional[int], bool]]:
    """Every stroke that leaves the stem's right side, followed outward column by column: `(columns, where its own reading ends, it met another)`."""
    W = comp.shape[1]
    tmin = max(2, int(round(THIN * sp)))
    chains: List[List[Tuple[int, int, int]]] = []
    live: List[int] = []
    cut: Dict[int, int] = {}
    met = set()
    for x in range(s1 + max(2, int(OUT_FROM * sp)), min(W - 1, s1 + int(OUT_TO * sp)) + 1):
        here, nxt, taken = [q for q in _runs(comp[:, x]) if q[1] - q[0] >= tmin], [], {}
        for ci in live:
            p = chains[ci][-1]
            q = [v for v in here if v[0] < p[2] and v[1] > p[1]]
            if q:
                taken.setdefault(min(q, key=lambda v: abs(v[0] - p[1]) + abs(v[1] - p[2])), []).append(ci)
        for v, cs in taken.items():
            # second look: a stroke that meets a staff line goes on through it; only another STROKE ends its own reading
            strokes = [ci for ci in cs if line[chains[ci][-1][1]:chains[ci][-1][2]].mean() < LINE_SHARE] if through else []
            for ci in cs:
                p = chains[ci][-1]
                if len(cs) > 1 and len(strokes) == 1:
                    if ci != strokes[0]:
                        continue                # the line's own ink ends where the stroke takes it
                elif len(cs) > 1:
                    met.add(ci)
                    cut.setdefault(ci, len(chains[ci]))
                elif (v[1] - v[0]) - (p[2] - p[1]) > JUMP * sp:
                    cut.setdefault(ci, len(chains[ci]))
                chains[ci].append((x,) + v)
                nxt.append(ci)
        if x <= s1 + int(BORN_BY * sp):
            for v in here:
                if v not in taken:
                    chains.append([(x,) + v])
                    nxt.append(len(chains) - 1)
        live = nxt
    return [(c, cut.get(i), i in met) for i, c in enumerate(chains)]


def _fall(c: Sequence[Tuple[int, int, int]], sp: float) -> Optional[float]:
    """How steeply the stroke's middle falls toward the head; None where it never gets far enough out and down to say."""
    x, a, b = c[0]
    return max(((q[1] + q[2] - a - b) / 2 / (q[0] - x) for q in c
                if q[0] - x >= SETTLED * sp and max(q[1] - a, q[2] - b) >= SETTLED * sp), default=None)


def _wedge(c: Sequence[Tuple[int, int, int]], sp: float) -> bool:
    """Its lower edge never goes down: a slur leaving the stem or meeting a staff line, where only the upper edge comes down to the rest."""
    return max(q[2] for q in c) - c[0][2] < UNDERSIDE * sp


def _upper_edge_falls(c: Sequence[Tuple[int, int, int]], sp: float) -> bool:
    """A flag whose lower side has run into other ink (a line, a slur, a neighbour): its upper edge still falls away all the way out."""
    out = c[-1][0] - c[0][0] + 1
    return bool(out >= UPPER_OUT * sp and -.1 <= c[0][1] / sp - TOP <= FIRST and (c[-1][1] - c[0][1]) >= UPPER_FALL * out)


def count(erased: Any, raw: Any, x0: float, x1: float, tip: float, into: float, sp: float, length: float) -> Dict[str, Any]:
    """The flags at one end of one stem. `erased` / `raw`: boolean ink (True = ink) with and without the staff lines, one frame. `x0`, `x1`: the stem's edges;
    `tip`: its free end's row; `into`: +1 where the tip is the TOP, -1 the bottom; `length`: the stem's length in spaces.

    Returns `{"count": int or None, "lo", "hi", "why", "strokes", "head_at", ...}`. `count` 0 with `why` `nothing_leaves_the_stem` is a READ no-flag. `count`
    None is a refusal: with `why` in `FLAG_SEEN` at least `lo` (>= 1) and at most `hi` flags are there; any other reason says nothing about a flag."""
    at, moved = _real_tip(raw, x0, x1, tip, into, sp)
    out = _count_from(erased, raw, x0, x1, at, into, sp, length + moved)
    if out["why"] == WHY_PAST:
        back = _off_another_head(raw, x0, x1, at, into, sp)
        if back:
            again = _count_from(erased, raw, x0, x1, at + into * back, into, sp, length + moved - back / sp)
            if again["count"] and all(d[3] >= STEEP for d in again["strokes"]):
                out, moved = {**again, "off_a_head": round(back / sp, 2)}, moved - back / sp
    elif out["count"] == 0 and not moved:
        on, further = _real_tip(raw, x0, x1, tip, into, sp, GOES_ON_STRAIGHT)
        if further:
            again = _count_from(erased, raw, x0, x1, on, into, sp, length + further)
            if again["count"] and not again["left"] and again["paper"][2] >= ALONE_DROP:
                out, moved = again, further
    out.pop("paper", None)
    return {**out, "tip_moved": round(moved, 2)}


def _off_another_head(raw: Any, x0: float, x1: float, tip: float, into: float, sp: float) -> int:
    """How many rows of the filed stem, from its free tip, lie in ANOTHER note's head: a stem ends where its own ink ends, and a head it has run into is not
    part of it. 0 where the ink across the tip is not a head's, or never narrows to the stem again. The caller asks only where what hangs from the stem
    starts too far from the filed tip to be a flag's, and takes the answer only where a flag then hangs at the new tip."""
    H, W = raw.shape
    mid, wide, first = int(round((x0 + x1) / 2)), 0, int(round(tip - (1 if into < 0 else 0)))
    for i in range(int(HEAD_ONE * sp)):
        y = first + int(into) * i
        if not (0 <= y < H and 0 <= mid < W):
            return 0
        if not raw[y, mid]:
            if wide or i > .3 * sp:
                return 0
            continue                            # the head's rim is round: a row or two of paper before it
        a = b = mid
        while a > 0 and raw[y, a - 1]:
            a -= 1
        while b + 1 < W and raw[y, b + 1]:
            b += 1
        if b - a + 1 >= HEAD_WIDE * sp:
            wide += 1
        elif wide < HEAD_DEEP * sp:
            wide = 0
        elif b - a + 1 <= (x1 - x0) + .25 * sp:
            return i
    return 0


def _count_from(erased: Any, raw: Any, x0: float, x1: float, tip: float, into: float, sp: float, length: float) -> Dict[str, Any]:
    """`count` at a settled tip; `paper` is `_paper_beside`, for the caller."""
    ink, s0, s1 = _stem_frame(erased, x0, x1, tip, into, sp, length)
    whole, _a, _b = _stem_frame(raw, x0, x1, tip, into, sp, length)
    s0, s1 = _own_edges(ink, s0, s1, sp, length)
    out = _look(ink, whole, s0, s1, sp, length, False)
    if out["why"] == WHY_NONE:
        # The line eraser can part a flag from its root where the two meet ON a line. Before "nothing leaves the stem" is said, look once more with the
        # stroke carried through the line; only a stroke that goes well out counts there (a stem's own swelling at a line never does).
        again = _look(ink, whole, s0, s1, sp, length, True)
        if again["count"] == 1 and again["strokes"][0][0] >= 0:
            out = {**again, "count": None, "lo": 1, "hi": 2, "why": WHY_TORN}      # seen, not sure enough to be written plain
    if out["count"] is None and (out["why"] in FLAG_SEEN or (out["why"] == WHY_CROSSES and len(out["strokes"]) == 1)):
        if _stands_alone(ink, whole, s0, s1, sp, length, out):
            out.update(count=1, lo=1, hi=1, settled=out["why"], why=WHY_COUNTED)
    edge = tip if into > 0 else erased.shape[0] - tip
    if out["count"] == 0 and edge <= AT_THE_EDGE * sp:
        out.update(count=None, lo=1, hi=2, why=WHY_EDGE)
    if out["count"]:
        out["paper"] = _paper_beside(ink, whole, s0, s1, sp, length)
    return out


def _stands_alone(ink: Any, whole: Any, s0: int, s1: int, sp: float, length: float, seen: Dict[str, Any]) -> bool:
    """WHITE PAPER UNDER THE FLAG. Asked only where a flag is already seen and only its number is in doubt. Two flags stand one above the other with white paper
    between them on their way out; where the page shows one stroke and white paper above and below it, all the way out, it is ONE flag, however its root is
    torn or thickened at a staff line. NEVER where a second stroke, a letter or a slur stands in that place; never more than one; never a flag by itself.

    `seen`: the look that refused. Where ink also stands on the stem's left, the stroke must come well down, as a slash does not."""
    if seen["strokes"] and max(d[1] - d[0] for d in seen["strokes"]) < THICK_ROOT:
        return False                            # a flag leaves the stem from a thick root; a slur's end is thin there
    two, tall, drop = _paper_beside(ink, whole, s0, s1, sp, length)
    if two > ALONE_TWO or tall > (ALONE_TORN if seen["why"] == WHY_TORN else ALONE_TALL) or not (drop or seen["strokes"]):
        return False
    return drop >= ALONE_DROP or not (seen["why"] == WHY_CROSSES or (seen["why"] == WHY_HIDDEN and seen["left"]))


def _paper_beside(ink: Any, whole: Any, s0: int, s1: int, sp: float, length: float) -> Tuple[float, float, float]:
    """What stands beside the stem on the flag's way out, on the RAW ink, so nothing the line eraser took or left can stand for a flag: the share of the way
    with two strokes in one stack, the tallest stroke once it has left its root, and how far the stroke comes down (staff spaces)."""
    import numpy as np
    spare = ink.copy()
    end = min(_stop_at_the_head(ink, spare, s0, s1, sp, length), int((REACH + TOP) * sp))
    top, W = int((TOP - .1) * sp), ink.shape[1]
    page = whole[:end]
    if end <= top:
        return 1., 0., 0.
    th = sorted(b - a for x in range(0, W, 3) for a, b in _runs((whole & ~ink)[:, x]) if b - a <= .45 * sp)
    thick = th[len(th) // 2] if th else .15 * sp
    # the rows of a staff or ledger line: it runs on past the flag, or comes through from the stem's other side
    wide = page | np.vstack([page[1:], page[-1:]]) | np.vstack([page[:1], page[:-1]])
    lit = lambda a, b: wide[:, max(0, int(a)):max(0, int(b))].mean(1) >= .85
    near, far, left = lit(s1 + .1 * sp, s1 + .5 * sp), lit(s1 + .9 * sp, s1 + 1.3 * sp), lit(s0 - .6 * sp, s0 - .1 * sp)
    line = (near & (far | left)) | (left & far)

    def strokes(x: int) -> List[Tuple[int, int]]:
        got = []
        for a, b in _runs(page[top:, x]):
            a, b = a + top, b + top
            if line[a:b].any() and (b - a) - max(q - p for p, q in _runs(line[a:b])) < ALONE_LINE * sp:
                continue
            if ink[a:b, x].sum() < THIN * sp and b - a <= LINE_KEEP * thick + THIN * sp:
                continue
            if b >= end - .02 * sp and b - a <= .6 * sp:
                continue                        # what stands on the head is the head's
            got.append((a, b))
        return got

    cols = [strokes(x) for x in range(s1 + int(ALONE_FROM * sp), min(W, s1 + int(ALONE_DROP_TO * sp) + 1))]
    out = cols[:int(ALONE_TO * sp) - int(ALONE_FROM * sp) + 1]
    if not out:
        return 1., 0., 0.
    stacked = [any(q[0] - p[1] <= ALONE_STACK * sp for p, q in zip(r, r[1:])) for r in out]
    body = [max((b - a for a, b in r), default=0) for r in out[int(.08 * sp):int(.38 * sp) + 1]]
    drop = 0.
    for i, r in enumerate(cols[:int((BORN_BY - ALONE_FROM) * sp) + 1]):
        for root in r:
            if root[1] - root[0] < THICK_ROOT * sp:
                continue
            at, low, lost = root, root[1], 0
            for r2 in cols[i + 1:]:
                q = [v for v in r2 if v[0] <= at[1] + .05 * sp and v[1] >= at[0] - .05 * sp]
                if not q:
                    lost += 1
                    if lost > .25 * sp:
                        break
                    continue
                at, lost = max(q, key=lambda v: v[1]), 0
                low = max(low, at[1])
            drop = max(drop, (low - root[0]) / sp)
    return sum(stacked) / len(out), max(body, default=0) / sp, drop


def _look(ink: Any, whole: Any, s0: int, s1: int, sp: float, length: float, through: bool) -> Dict[str, Any]:
    """One look at one free end, in the stem's own frame. `through`: the second look (see `count`)."""
    import cv2
    import numpy as np
    out: Dict[str, Any] = {"count": None, "lo": 1, "hi": 2, "why": None, "strokes": [], "refused": []}
    kept = _line_out_flag_kept(ink, whole, s1, sp, through)
    end = _stop_at_the_head(ink, kept, s0, s1, sp, length)
    out["head_at"] = round(end / sp - TOP, 2)
    end = min(end, int((REACH + TOP) * sp))
    if end / sp - TOP < ROOM:
        out["why"] = WHY_ROOM
        return out
    kept = kept[:end]
    W = kept.shape[1]
    k = max(1, int(round(.06 * sp)))
    closed = cv2.morphologyEx(kept.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((k, k), np.uint8))
    _n, lab = cv2.connectedComponents(closed, connectivity=8)
    seeds = set(np.unique(lab[:, s0:s1 + 1]).tolist()) - {0}
    if not seeds:
        out["why"] = WHY_NO_STEM
        return out
    comp = np.isin(lab, list(seeds))            # only ink joined to the stem: a dot, a rest or a letter standing free is no flag
    line = _line_rows(comp, whole[:end], s0, s1, sp)

    flags: List[Tuple[float, float, float, Optional[float]]] = []
    refused: List[Tuple[str, float, float, float, Optional[float]]] = []
    hidden, weak = False, {}
    for c, cut, met in _follow(comp, line, s1, sp, through):
        hidden = hidden or _upper_edge_falls(c, sp)
        if cut:
            c2 = c[:cut]
            if met or (c[cut - 1][0] - c[0][0] + 1) >= .25 * sp or (len(c2) >= LONG_ENOUGH * sp and (_fall(c2, sp) or 0) >= FALL
                                                                     and not _wedge(c2, sp)):
                c = c2
        far, fall = (c[-1][0] - c[0][0] + 1) / sp, _fall(c, sp)
        on_line = np.concatenate([line[q[1]:q[2]] for q in c]).mean()
        d = (round(c[0][1] / sp - TOP, 2), round(c[0][2] / sp - TOP, 2), round(far, 2), None if fall is None else round(fall, 2))
        if c[0][2] / sp - TOP < .1 and fall is not None:
            refused.append(("beyond",) + d)                     # wholly above the free tip
        elif on_line >= LINE_SHARE:
            refused.append(("line",) + d)
        elif far < (WELL_OUT if through else LONG_ENOUGH):
            refused.append(("stub",) + d)
        elif fall is None or fall < (STEEP if through else FALL):
            refused.append(("level_or_rising",) + d)
        else:
            flags.append(d)
            if _wedge(c, sp):
                weak[d] = "wedge"
            elif not cut and far < GOES_OUT:
                weak[d] = "stub"
    if flags and all(d in weak for d in flags):
        # nothing well formed stands here: a slur leaving the stem, its end, a swelling. In a stack with a well-formed flag the same shape is one more flag.
        refused += [(weak[d],) + d for d in flags]
        flags = []
    flags.sort()
    if flags and all(d[2] < GOES_OUT for d in flags) and (flags[0][0] <= PAST_TIP or any(d[0] == "beyond" for d in refused)):
        # short strokes only, and ink that comes from past the tip: a letter printed on the stem. (A real flag beside such ink goes well out.)
        refused += [("letter",) + d for d in flags]
        out.update(strokes=[], refused=refused, why=WHY_CROSSES)
        return out

    def shared(p: Sequence[float], q: Sequence[float]) -> float:
        return min(p[1], q[1]) - max(p[0], q[0])
    # ink on the stem's other side: what goes through the stem is a slur, a ledger line, a slash or a letter, never a flag
    other = comp[:, max(0, s0 - int(.32 * sp)):max(0, s0 - int(.12 * sp))]
    lit = other.mean(1) >= .6 if other.size else np.zeros(1, bool)
    left = [(a / sp - TOP, b / sp - TOP) for a, b in _runs(lit) if b - a >= .1 * sp and line[a:b].mean() < LINE_SHARE]
    crossed = bool(flags) and any(not (q[0] > flags[0][0] + .25 or q[1] <= 0)
                                  and not any(shared(d[1:3], q) >= -.35 for d in refused if d[0] in ("level_or_rising", "beyond")) for q in left)
    out["strokes"], out["refused"], n = flags, refused, len(flags)
    out["left"] = [(round(q[0], 2), round(q[1], 2)) for q in left]
    if not n:
        out.update(**(dict(why=WHY_HIDDEN) if hidden and not through else dict(count=0, lo=0, hi=0, why=WHY_NONE)))
    elif crossed:
        # one flag, well formed, with one short mark on the stem's left (a slur's end, a dot): the flag is seen. A slash or a letter is taller, goes up past
        # the tip, or comes with level or rising strokes of its own.
        touched = (n == 1 and flags[0][3] >= STEEP and flags[0][0] <= FIRST and flags[0][1] - flags[0][0] <= ROOT_MAX and len(left) == 1
                   and left[0][1] - left[0][0] <= TOUCH_TALL and left[0][0] > TOUCH_ABOVE and not any(d[0] in ("level_or_rising", "wedge") for d in refused))
        out["why"] = WHY_TOUCHED if touched else WHY_CROSSES
    elif flags[0][0] > FIRST:
        out["why"] = WHY_PAST
    elif any(q[0] < p[1] - .12 for p, q in zip(flags, flags[1:])):          # two strokes out of one root: two flags run together, or one split
        out.update(why=WHY_UNRESOLVED, lo=min(n - 1, MAX_FLAGS), hi=min(n, MAX_FLAGS))
    elif (n > MAX_FLAGS or any(d[1] - d[0] > ROOT_MAX for d in flags)
          or any(q[0] - p[1] > CLEAR_MAX for p, q in zip(flags, flags[1:]))):
        out.update(why=WHY_SPACING, lo=min(n, MAX_FLAGS), hi=min(n + 1, MAX_FLAGS))       # a flag of the stack was not read, or two are one root
    elif any(_may_be_a_flag(d, flags, left, shared) for d in refused):
        # a level or rising stroke at the very tip is other ink on the stem (a letter): then any of the strokes may be its, and only one flag is sure
        foreign = any(d[0] in ("level_or_rising", "wedge") and d[1] < flags[0][0] and _may_be_a_flag(d, flags, left, shared) for d in refused)
        out.update(why=WHY_UNRESOLVED, lo=1 if foreign else n, hi=min(n + 1, MAX_FLAGS))
    else:
        out.update(count=n, lo=n, hi=n, why=WHY_COUNTED)
    return out


def _line_rows(comp: Any, raw: Any, s0: int, s1: int, sp: float) -> Any:
    """Which rows a staff or ledger line runs through beside the stem."""
    import numpy as np
    from .gather import _tip_line_rows
    W = comp.shape[1]
    us, ul = (np.arange(W) - s1) / sp, (s0 - np.arange(W)) / sp
    on, bar = _tip_line_rows(comp & (us[None] > .04), comp & (ul[None] > .04), us, ul, sp)
    if bar is not None:
        on = np.zeros(comp.shape[0], bool)
    near = raw[:, s1 + int(.1 * sp):s1 + int(.5 * sp)].mean(1) >= .85
    far = raw[:, s1 + int(.9 * sp):s1 + int(1.2 * sp)].mean(1) >= .85
    return (near & far) | on


def _may_be_a_flag(d: Tuple[Any, ...], flags: Sequence[Any], left: Sequence[Any], shared: Any) -> bool:
    """A thick root standing in the stack that could not be followed out: one more flag, or not one -- the count is refused."""
    kind, a, b, far, _fall_ = d
    tall = b - a
    return bool(kind != "line" and tall >= THICK_ROOT and far >= .09
                and flags[0][0] - 1.2 <= a <= flags[-1][0] + 1.6
                and (a >= -.15 or (kind == "beyond" and b >= -.05))
                and not any(shared((a, b), f) >= .8 * tall for f in flags)
                and not any(shared((a, b), q) >= -.35 for q in left))
