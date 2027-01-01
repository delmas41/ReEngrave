"""ROADMAP 2.752 -- A NOTE BEYOND THE STAFF PRINTED EXACTLY LIKE ITS NEIGHBOURS TAKES THEIR LINE OR SPACE, IN BLUE (switch
`OMR_NOTE_PRINTED_LIKE_ITS_NEIGHBOURS`, default ON 2027-01-01; Sean 2026-12-30, on Litolff Violin II bar 224: *"That is what blue is for - a good guess.
Do it"*). STAGED.

THE RULE, as a musician would say it: the same print on the same staff is the same line or space. Where the ledger lines of a note beyond the
    staff could not be counted, it takes the place of the note printed like it; where they were counted and two notes printed like it both
    say another place, it takes theirs. Always GUESSED (blue), with the place it had beside it.
    NEVER across staves or systems; never where the like prints disagree among themselves; never on ONE like print against a counted note;
    never a place read from a like note's BOX (a like note votes only with its own ledger lines, never with a place it was itself given);
    never in a chord unless every head of the chord has its like; never adds a note. A small (grace) head is not compared.

OWNERS. The place of a far head: page-facts section 3, "the ledger lines name the owner and place a far head" -- the vote IS a ledger count,
    made at another copy of the same print. "Measure against the staff LOCALLY": each print is laid from the staff's own edge line, read at
    that note's own x.

WHAT IS NEW: every earlier reader asked this head's own ink again. A twin is other ink on the same scan. It is the same RASTER, so it is not an
    independent source ([4.7]); a fault in the plate itself (two copies punched wrong alike) fools it, which is why it only ever narrows.

STAGES (CLAUDE.md [3.2], [2.6]).
    GATHER (`gather_same_print`, one call on the page-wide pass after the heads are filed) files `Q.SAME_PRINT` on each notehead box beyond
        a staff: the boxes of its own column, and the other boxes of the same staff whose print is like it, with how like. Decides nothing.
    ADJUDICATE (`adjudicators.position.adjudicate_notehead_position`) hears it last: where `rule` fires the verdict is NARROWED, the like
        prints' place first, this head's own second.
    EVALUATE (`consequences.restate_pitch`) names the two pitches, NARROWED -- the answer does not follow.
    INFER (`inferences.same_print_same_place`) chooses the like prints' pitch: merely BEST, labelled, blue in the file.

INK OR BOX. The likeness is ink against ink on the page's own raster (`far_chord_stem_walk.binarise`); the staff's edge line is ink, at the
    note's x; the vote is the like note's ledger count, ink. BOXES ONLY SAY WHERE TO LOOK: which part of the page holds a head, which heads
    stand in one column, and how far out the strip of paper to compare reaches. (The place a refused head HAD, carried second, is its box's,
    as it is written today.)

CONVENTION ASSUMED (Sean accepted the rule on one tile; the numbers are ours, set on Litolff and Breitkopf: [4.7], they only narrow).
WHAT WOULD FALSIFY IT: two equal prints on one staff that Sean reads at two places.
"""
from __future__ import annotations

import collections
import os
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

import numpy as np

ENV = "OMR_NOTE_PRINTED_LIKE_ITS_NEIGHBOURS"


def enabled() -> bool:
    """`OMR_NOTE_PRINTED_LIKE_ITS_NEIGHBOURS`, ON by default since 2027-01-01 (Sean: "Fix the tie first"; his standing rule of 2026-12-31); 0, false, no or off
    turn it OFF, and then no row is filed and nothing reads it."""
    return os.environ.get(ENV, "").strip().lower() not in ("0", "false", "no", "off")


# ---------------------------------------------------------------- the numbers beside the rule

#: two prints are alike where at least this share of the ink of both lies on the other's (a hair of slack each way)
LIKE_MIN = 0.93
#: a pair less alike than this is not filed at all (nothing between the two is read; it is there to show the margin)
FILE_MIN = 0.90
#: the strip of paper compared: this far either side of the note (spaces), and this far past the head's middle toward and away from the staff
HALF_WIDTH_SP = 0.95
PAST_HEAD_SP = 0.75
#: one print is slid over the other this far to lay them together: sideways freely, up or down by less than a third of a step's half
SLIDE_X_SP = 0.25
SLIDE_Y_SP = 0.15
#: heads whose middles stand further apart than this (spaces from the edge line) are not compared: where to look only
COMPARE_REACH_SP = 1.0
#: a column is looked at where a head's middle stands this far beyond the outer line (the first space and out), and a head belongs to that side past this
FAR_SP = 0.75
BESIDE_SP = 0.25
#: the edge line: looked for within this many spaces of the staff model's, over this many spaces either side of the note; even the least
#: covered of the five lines runs on over this share of it (a ledger line stops)
EDGE_REACH_SP = 0.7
EDGE_WINDOW_SP = 4.0
EDGE_RUNS_ON = 0.6

#: how many like prints must say it against a head whose own ledger lines were counted
NEED_AGAINST_COUNTED = 2
NEED_AGAINST_REFUSED = 1

CONTESTS_REASON = "same_print_contests"
NARROWED_PITCH_REASON = "same_print_narrowed"
GUESS_REASON = "same_print_same_place"
SOURCES = ("same_print", "ledger_or_box")


# ---------------------------------------------------------------- GATHER: the ink


def edge_line(ink: np.ndarray, line_ys: Sequence[float], x: float, side: int, sp: float) -> Optional[float]:
    """The staff's own outer line at `x` (top line for side -1, bottom for +1), from the ink: the one shift of the five lines at which even the
    LEAST covered of them runs on. Taking the shift with the most ink in all slipped a whole space where a note carries two ledger lines
    (Litolff p5 Violin I 170: the ledger lines passed for the staff's top line). None where no shift has all five."""
    H, W = ink.shape
    xa, xb = max(0, int(x - EDGE_WINDOW_SP * sp)), min(W, int(x + EDGE_WINDOW_SP * sp))
    r = int(round(EDGE_REACH_SP * sp))
    y0, y1 = int(round(line_ys[0])) - r - 3, int(round(line_ys[-1])) + r + 4
    if y0 < 0 or y1 >= H or xb - xa < 3:
        return None
    b = ink[y0:y1, xa:xb]
    cov = (b[:-2] | b[1:-1] | b[2:]).mean(axis=1)            # row i: the line's middle at y0 + i + 1
    q = int(round(0.15 * sp))

    def line(y: float) -> Tuple[float, int]:
        i = int(round(y)) - y0 - 1
        lo = max(0, i - q)
        w = cov[lo:i + q + 1]
        if not len(w):
            return 0.0, int(round(y))
        j = int(np.argmax(w - 1e-4 * np.abs(np.arange(lo, lo + len(w)) - i)))
        return float(w[j]), y0 + 1 + lo + j

    best = None
    for d in range(-r, r + 1):
        c = [line(y + d) for y in line_ys]
        k = (min(v for v, _y in c), sum(v for v, _y in c), -abs(d))
        if best is None or k > best[0]:
            best = (k, c[0 if side < 0 else -1][1])
    if best is None or best[0][0] < EDGE_RUNS_ON:
        return None
    return float(best[1])


def _strip(ink: np.ndarray, x: int, ey: float, side: int, lo: int, hi: int, w: int) -> Optional[np.ndarray]:
    """the paper about a note, rows counted outward from the edge line"""
    ys = (ey + side * np.arange(lo, hi)).astype(int)
    if not len(ys) or ys.min() < 0 or ys.max() >= ink.shape[0] or x - w < 0 or x + w >= ink.shape[1]:
        return None
    return ink[ys, x - w:x + w + 1].astype(np.uint8)


def likeness(ink: np.ndarray, a: Dict[str, Any], b: Dict[str, Any], near: float, far: float) -> float:
    """How alike two prints are, 0 to 1: the share of the ink of both that lies on the other's, the strips laid edge line on edge line and
    slid no further than `SLIDE_X_SP` / `SLIDE_Y_SP`. `near`, `far`: the two heads' middles, spaces out from the edge line."""
    import cv2
    sp, side = float(a["sp"]), int(a["side"])
    lo, hi, w = int((near - PAST_HEAD_SP) * sp), int((far + PAST_HEAD_SP) * sp), int(HALF_WIDTH_SP * sp)
    k = np.ones((3, 3), np.uint8)
    u = _strip(ink, int(a["x"]), a["edge_y"], side, lo, hi, w)
    if u is None or not u.any():
        return 0.0
    ud, nu, best = cv2.dilate(u, k), int(u.sum()), 0.0
    my, mx = int(SLIDE_Y_SP * sp), int(SLIDE_X_SP * sp)
    for dy in range(-my, my + 1):
        for dx in range(-mx, mx + 1, 2):
            v = _strip(ink, int(b["x"]) + dx, b["edge_y"] + dy, side, lo, hi, w)
            if v is None:
                continue
            s = (np.count_nonzero(u & cv2.dilate(v, k)) + np.count_nonzero(v & ud)) / float(max(1, nu + int(v.sum())))
            best = max(best, s)
    return float(best)


def read_page(ink: np.ndarray, staves: Dict[Tuple[int, int], Sequence[float]], heads: Dict[str, Dict[str, Any]]) -> Dict[str, Dict[str, Any]]:
    """Every notehead box beyond its staff -> its row's detail: the heads of its column on that side (`unit`, nearest the staff first, one box to
    a mark), the staff's edge line there, and `like`: {another box of the same staff and side: how alike}. `staves`: (system, staff in system)
    -> the five line rows. `why` where the edge line could not be read."""
    from . import far_chord_stem_walk as FW
    heads = {k: h for k, h in heads.items() if "small" not in str(h["cls"]).lower()}
    groups: Dict[Tuple[int, int, int], List[Dict[str, Any]]] = collections.defaultdict(list)
    out: Dict[str, Dict[str, Any]] = {}
    for col in FW._columns(heads):
        p = col[0].split("/")
        ys = staves.get((int(p[2]), int(p[3])))
        if not ys or len(ys) != 5:
            continue
        sp = (ys[-1] - ys[0]) / 4.0
        mid = {k: (heads[k]["bbox"][1] + heads[k]["bbox"][3]) / 2.0 for k in col}
        for side in (-1, 1):
            e0 = ys[0] if side < 0 else ys[-1]
            ks = [k for k in col if side * (mid[k] - e0) > BESIDE_SP * sp]
            if not ks or max(side * (mid[k] - e0) for k in ks) < FAR_SP * sp:
                continue
            x = float(np.median([(heads[k]["bbox"][0] + heads[k]["bbox"][2]) / 2.0 for k in ks]))
            ey = edge_line(ink, ys, x, side, sp)
            marks: Dict[str, str] = {}
            for k in ks:
                marks.setdefault(str(heads[k].get("mark") or k), k)
            unit = sorted(marks.values(), key=lambda k: (side * (mid[k] - (ey if ey is not None else e0)), k))
            c = dict(x=int(x), side=side, sp=sp, edge_y=ey, unit=unit)
            for k in ks:
                out[k] = dict(side=side, edge_y=ey, x=int(x), unit=list(unit), stands_for=marks[str(heads[k].get("mark") or k)], like={})
                if ey is None:
                    out[k]["why"] = "no_staff_line_read_at_the_note"
            if ey is not None:
                c["out"] = [side * (mid[k] - ey) / sp for k in unit]
                groups[(int(p[2]), int(p[3]), side)].append(c)
    for g in groups.values():
        for i, a in enumerate(g):
            for b in g[i + 1:]:
                if abs(a["x"] - b["x"]) < a["sp"]:              # one note is not its own neighbour
                    continue
                for ka, da in zip(a["unit"], a["out"]):
                    for kb, db in zip(b["unit"], b["out"]):
                        if abs(da - db) > COMPARE_REACH_SP:
                            continue
                        s = likeness(ink, a, b, min(da, db), max(da, db))
                        if s >= FILE_MIN:
                            out[ka]["like"][kb] = out[kb]["like"][ka] = round(s, 3)
    for d in out.values():                                      # a second box on the same mark says what the mark's first box says
        d["like"] = dict(sorted((out[d["stands_for"]]["like"]).items()))
    return out


def gather_same_print(log: Any, page: int, rgb: Any, staves: Dict[Tuple[int, int], Sequence[float]], *, progress: bool = False) -> Dict[str, int]:
    """ROADMAP 2.752 (switch `OMR_NOTE_PRINTED_LIKE_ITS_NEIGHBOURS`, default ON 2027-01-01; the caller gates). STAGED GATHER, decides nothing: `Q.SAME_PRINT` on
    each notehead box beyond its staff -- value: how many other boxes of the staff are printed like it (`LIKE_MIN`); an abstention where the
    staff's line could not be read there. Read only by `adjudicators.position.adjudicate_notehead_position`."""
    from . import record as R
    from . import far_chord_stem_walk as FW
    from .record import Q, READERS, ABSTAIN
    from .gather import FRAME_PAGE
    if rgb is None:
        return {}
    rows = read_page(FW.binarise(rgb), staves, FW.heads_from_log(log, page))
    n: Dict[str, int] = collections.Counter()
    for k, d in sorted(rows.items()):
        sub = R.Subject.from_key(k)
        if d.get("why"):
            n["silent"] += 1
            log.abstain(sub, Q.SAME_PRINT, reader=READERS.SAME_PRINT, frame=FRAME_PAGE, reason=ABSTAIN.NO_STAFF_GEOMETRY, **d)
            continue
        v = sum(1 for s in d["like"].values() if s >= LIKE_MIN)
        n["heads"] += 1
        n["with a like print"] += v > 0
        log.observe(sub, Q.SAME_PRINT, v, reader=READERS.SAME_PRINT, frame=FRAME_PAGE, **d)
    if progress:
        print("  gather same print (2.752) p%d: %s" % (page, dict(n)), flush=True)
    return dict(n)


# ---------------------------------------------------------------- the rule (pure; ADJUDICATE calls it)


def rule(me: str, row_of: Callable[[str], Optional[Dict[str, Any]]], written: Callable[[str], bool], counted: Callable[[str], Optional[int]],
         own: Optional[int], own_counted: bool) -> Optional[Dict[str, Any]]:
    """The place `me`'s like prints give it, or None (today's ruling stands).

    `row_of(box)`: its `Q.SAME_PRINT` detail; `written(box)`: is it a head of THIS staff (not refused, not another staff's note);
    `counted(box)`: the place its OWN ledger lines gave it, None where they gave none; `own`: the place `me` has today."""
    d = row_of(me)
    if d is None or d.get("why") or own is None or not written(me):
        return None
    me = d["stands_for"]
    unit = [k for k in d["unit"] if k == me or written(k)]
    votes: Dict[str, int] = {}
    for t, s in sorted((d.get("like") or {}).items()):
        if s < LIKE_MIN or not written(t):
            continue
        o = row_of(t)
        if o is None:
            continue
        ou = [k for k in o["unit"] if k == t or written(k)]
        if len(ou) != len(unit) or ou.index(t) != unit.index(me):
            continue
        # a chord is the same print only where EVERY head of it has its like, in order
        if any(((row_of(a) or {}).get("like") or {}).get(b, 0.0) < LIKE_MIN for a, b in zip(unit, ou)):
            continue
        p = counted(t)
        if p is not None:
            votes[t] = int(p)
    places = set(votes.values())
    if len(places) != 1:
        return None                                             # no like print whose lines were counted, or they disagree: silence
    place = places.pop()
    if place == int(own) or len(votes) < (NEED_AGAINST_COUNTED if own_counted else NEED_AGAINST_REFUSED):
        return None
    return dict(place=place, own=int(own), own_counted=bool(own_counted), voters=sorted(votes),
                least_alike=min(d["like"][t] for t in votes))
