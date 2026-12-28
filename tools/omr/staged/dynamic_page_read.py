"""ROADMAP 2.665 -- A DYNAMIC IS READ ONCE, WHOLE, FROM THE PAGE (switch `OMR_DYNAMIC_READ_ONCE_FROM_THE_PAGE`, default ON, landed 2026-12-26).

PATH: STAGED. GATHER (`file_page`, called from `gather.gather_page_claims`, the page-wide pass, after the word reader) reads each printed
dynamic ONCE from the page's own ink and files one `Q.DYNAMIC_PAGE_READ` row per mark on its SYSTEM; the same pass claims the read
dynamic's own ink (`gather_page_claims`' dynamic-letter branch). ADJUDICATE (`adjudicators/text.py::adjudicate_dynamic`) connects it:
where every letter that could reach a bar was read here, the bar's dynamics are the page read's, INSTEAD of the per-bar box rules; where
any of them was not (silent, or an unread letter), the bar is decided exactly as today. Nothing here guesses.

THE CAUSE (ROADMAP 2.661 study, `benchmarks/loss-ledger-2601-2026-12/dynamics-study-2026-12-25.md`). The detector sees one staff and one
bar per crop, so a dynamic printed between two staves arrives as one to five boxes; each bar then decided from box overlap, width and
centre against fixed bands. One printed mark became several partial ones.

THE RULE, IN A MUSICIAN'S WORDS. A dynamic is one mark: its letters stand together on one line of type in the heavy italic dynamic face,
under its staff (Sean 2026-10-08/09 "It sits below the staff it belongs to"; "Same line, close"). It is read once, from its own ink: the
letter boxes of every crop only say where to look. An f's stroke reaches as far as this page's own clear f, a p's as its own clear p
(the boundary between them is measured on the page). Letters that run on at letter spacing with ink no dynamic box names are a WORD
(`cresc.`, `dim.`, `pizz.`) and no dynamic. Ink a note, a stem, a beam or a line runs into is the note's (Sean 2026-12-02); where taking
that ink out leaves a letter that cannot be measured, the reader is SILENT.
NEVER: a letter whose ink is larger than its letter, cut by another mark, or not its size is spelled; a lone unnamed letter beside a
dynamic is read as part of it or as a word; a page whose own f is not clearly taller than its own p reads f or p by height; a silence
becomes an answer (the bar then stands as today: the brief's "connect, never guess").

INK OR BOX, per value: WHERE to look -- box (the letter boxes); HOW MANY letters and WHICH f / p -- ink (stroke reach against the
page's own clear letters); s / z / m / r -- box (a small box naming ink no f / p stroke stands on, in the letters' lower band) or ink
(2.644's s reader over a lone f); WORD or dynamic -- ink (run-on letters no box names); SIZE checks -- ink; WHICH STAFF -- ink (the
read ink's centre against the staff lines, the last staff whose top line is above it); WHICH BAR -- the read ink's centre x against
the bar's `Q.CELL_BOX` (box of the bar, not of the mark).

CONVENTION ASSUMED: the sizes below are this page's own (its clear f and p, its staff space); the shares were set on two plates
(Litolff full size, Brahms) and looked at on a third (Novello) / WHAT WOULD FALSIFY IT: a dynamic Sean reads one way that this reads
another on a third publisher / NOT CONFIRMED beyond those plates.
"""
from __future__ import annotations

import collections
import os
from typing import Any, Dict, List, Optional, Sequence, Tuple

import numpy as np

SWITCH = "OMR_DYNAMIC_READ_ONCE_FROM_THE_PAGE"


def enabled() -> bool:
    """`OMR_DYNAMIC_READ_ONCE_FROM_THE_PAGE` (ROADMAP 2.665), default ON, landed 2026-12-26 (landing run 10): ON unless set to 0, false, no or off; unset and empty are ON."""
    return os.environ.get(SWITCH, "").strip().lower() not in ("0", "false", "no", "off")


DYNAMIC_WORDS = frozenset({"p", "pp", "ppp", "pppp", "f", "ff", "fff", "ffff", "mp", "mf", "sf", "sfz", "fp", "rf", "rfz", "sfp", "fz"})
SMALL_LETTERS = ("s", "z", "m", "r")

#: one place: letter boxes (every crop) that overlap, or stand side by side this close (staff spaces) and level
JOIN_GAP_SPACES = 0.8
#: the window round a place, staff spaces (and three more sideways, for the whole line of type)
PAD_X_SPACES, PAD_Y_SPACES, LINE_REACH_SPACES = 1.2, 1.4, 3.0
#: a piece of ink is NAMED by the boxes when this share of it lies inside the place's own boxes
NAMED_SHARE = 0.35
#: the line of type: level ink chained at most this far apart (staff spaces)
LINE_GAP_SPACES = 1.6
#: a word space: ink further apart than this (staff spaces) is two words
WORD_SPACE_SPACES = 0.4
#: smaller than this (square staff spaces), or lower than DOT_H of the page's p: a dot or speck, never a letter
MIN_AREA_SQ_SPACES, DOT_H = 0.04, 0.3
#: a letter's size against the page's own clear letter of that name
F_LO, F_HI, P_LO, P_HI, SMALL_LO, SMALL_HI = 0.75, 1.3, 0.75, 1.3, 0.25, 0.8
#: a stroke is a letter's stroke when at least this share of the page's own p long (a p's bowl reaches 0.62-0.73 of it)
STROKE_LONG = 0.8
#: f or p: a stroke longer than the page's p by this share of the f-p difference is an f's
FP_CUT = 0.4
#: the line of type's height: the own boxes' top and bottom, this much more (staff spaces)
BAND_PAD_SPACES = 0.3
#: ink wider than this many times its height is a line (a hairpin arm, a slur), never a letter
LONG_RATIO = 2.5
#: ink running level this long (staff spaces) is a beam or a line, taken out before the letters are read
LEVEL_LINE_SPACES = 2.5
#: a word's letter in the text face: no narrower / wider than this (staff spaces), no fuller than this
TEXT_MIN_W_SPACES, TEXT_MAX_W_SPACES, TEXT_MAX_FILL = 0.1, 1.4, 0.62
#: a small letter box names a letter of its own only this far (staff spaces) from every f / p stroke
SMALL_OFF_STROKE_SPACES = 0.45
#: ... and, beside an f, only in the letters' lower band (its centre below this share of the f's height)
SMALL_BAND_TOP = 0.35
#: a letter our own taking-out of a stem / beam / line left at least this share of its size: cannot tell (silent), never "not a letter"
CUT_MIN = 0.5
#: the page's own f must be at least this much taller than its own p, else f and p are not told by height on this page
FP_MIN_RATIO = 1.2


def _runs(col: np.ndarray) -> List[Tuple[int, int]]:
    d = np.diff(np.concatenate([[0], col.astype(np.int8), [0]]))
    return list(zip(np.nonzero(d == 1)[0].tolist(), np.nonzero(d == -1)[0].tolist()))


def _overlap_area(a: Sequence[float], b: Sequence[float]) -> float:
    ix = max(0.0, min(a[2], b[2]) - max(a[0], b[0]))
    iy = max(0.0, min(a[3], b[3]) - max(a[1], b[1]))
    return ix * iy


def places(letters: Sequence[Dict[str, Any]]) -> List[List[Dict[str, Any]]]:
    """The page's letter boxes (every crop) joined into places, one per printed mark at most: overlapping, or side by side within
    JOIN_GAP_SPACES and level. Where to look; nothing is read here. Pure; order follows the input."""
    n = len(letters)
    par = list(range(n))

    def root(i: int) -> int:
        while par[i] != i:
            par[i] = par[par[i]]
            i = par[i]
        return i
    for i in range(n):
        a, sp = letters[i]["bbox"], letters[i]["sp"]
        for j in range(i + 1, n):
            b = letters[j]["bbox"]
            if _overlap_area(a, b) > 0:
                par[root(i)] = root(j)
                continue
            gx = max(b[0] - a[2], a[0] - b[2])
            vy = min(a[3], b[3]) - max(a[1], b[1])
            if gx <= JOIN_GAP_SPACES * sp and vy >= 0.3 * min(a[3] - a[1], b[3] - b[1]):
                par[root(i)] = root(j)
    groups: Dict[int, List[Dict[str, Any]]] = collections.OrderedDict()
    for i in range(n):
        groups.setdefault(root(i), []).append(letters[i])
    return list(groups.values())


def text_letter(c: Dict[str, Any], sp: float, hf: float, hp: float) -> bool:
    """Ink shaped like a letter of a word in the text face: compact, not solid (a notehead is solid), not a line, not cut by the line's
    height, not touching ink taken out as another mark's, no wider than a letter."""
    if c["cut"] or c["long"] or c["on_note"]:
        return False
    if not (0.3 * hp <= c["h"] <= 1.0 * hf):
        return False
    if c["w"] < TEXT_MIN_W_SPACES * sp or c["w"] > TEXT_MAX_W_SPACES * sp:
        return False
    fill = c["area"] / max(1, c["w"] * c["h"])
    return not (fill > TEXT_MAX_FILL and c["w"] >= 0.3 * sp)


def stroke_letters(M: np.ndarray, sp: float, hf: float, hp: float) -> List[Tuple[int, str, float]]:
    """The f and p strokes in the ink M (window coordinates): each long slanted stroke stood upright by a shear (2.644's shears); a stroke
    reaching past the page's p by FP_CUT of the f-p difference is an f's. Returns [(x, 'f'|'p', reach_px)]. Pure."""
    from . import dynamic_letters_ink as DLI
    ys, xs = np.nonzero(M)
    if not len(xs):
        return []
    ymid = (ys.min() + ys.max()) / 2
    best = None
    for k in DLI.SHEARS:
        xx = (xs + k * (ys - ymid)).round().astype(int)
        off = int(xx.min())
        xx -= off
        A = np.zeros((M.shape[0], int(xx.max()) + 1), bool)
        A[ys, xx] = True
        longest = np.zeros(A.shape[1])
        for x in range(A.shape[1]):
            rr = _runs(A[:, x])
            if rr:
                longest[x] = max(e - s for s, e in rr)
        sc = longest.max()
        if best is None or sc > best[0]:
            best = (sc, longest, off)
    _, longest, off = best
    need = STROKE_LONG * hp
    cut_fp = hp + FP_CUT * (hf - hp)
    out: List[Tuple[int, str, float]] = []
    i, n = 0, len(longest)
    while i < n:
        if longest[i] >= need:
            j, mx, arg, gap = i, longest[i], i, 0
            while j + 1 < n and (longest[j + 1] >= need or gap < DLI.STROKE_GAP_SPACES * sp):
                j += 1
                if longest[j] >= need:
                    gap = 0
                    if longest[j] > mx:
                        mx, arg = longest[j], j
                else:
                    gap += 1
            out.append((arg + off, "f" if mx >= cut_fp else "p", float(mx)))
            i = j + 1
        else:
            i += 1
    return out


def read_place(ink: np.ndarray, place: Sequence[Dict[str, Any]], all_lines: Sequence[float], th: Optional[float],
               refs: Dict[str, Dict[str, Any]], word_boxes: Sequence[Sequence[Any]]) -> List[Dict[str, Any]]:
    """Read one place from the page's ink. Returns one entry per word on its line of type: {"kind": "dynamic" | "word" | "silent",
    "spelling", "bbox" (the read ink, page px), "why", ...}. Pure over its inputs."""
    import cv2
    from . import dynamic_letters_ink as DLI
    sp = float(np.median([x["sp"] for x in place]))
    hf = (refs.get("f") or {}).get("height_px")
    hp = (refs.get("p") or {}).get("height_px")
    if not hf or not hp:
        return [{"kind": "silent", "why": "no_clear_letters", "sp": sp}]
    if hf < FP_MIN_RATIO * hp:
        return [{"kind": "silent", "why": "page_f_not_taller_than_its_p", "sp": sp}]
    X0 = int(min(x["bbox"][0] for x in place) - (PAD_X_SPACES + LINE_REACH_SPACES) * sp)
    X1 = int(max(x["bbox"][2] for x in place) + (PAD_X_SPACES + LINE_REACH_SPACES) * sp)
    Y0 = int(min(x["bbox"][1] for x in place) - PAD_Y_SPACES * sp)
    Y1 = int(max(x["bbox"][3] for x in place) + PAD_Y_SPACES * sp)
    X0, Y0 = max(0, X0), max(0, Y0)
    B = DLI._window(ink, X0, Y0, X1, Y1)
    Braw = B.copy()
    th_ = th or 0
    ly = [y - Y0 for y in all_lines if Y0 - 2 * th_ <= y <= Y1 + 2 * th_]
    if ly and th:
        B = DLI.lift_lines(B, ly, th)
    for x in range(B.shape[1]):                       # never a stroke running past a letter's height: a stem, a barline
        col = B[:, x]
        for s_, e_ in _runs(col):
            if e_ - s_ > DLI.LETTER_RUN_MAX_SPACES * sp:
                col[s_:e_] = False
    hk = max(3, int(LEVEL_LINE_SPACES * sp))          # never a line: a beam, a ledger line, a hairpin's arm
    B &= ~(cv2.morphologyEx(B.astype(np.uint8), cv2.MORPH_OPEN, np.ones((1, hk), np.uint8)) > 0)
    taken = cv2.dilate((Braw & ~B).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0   # another mark's ink, and where it ran
    own = DLI._own_letter_boxes(place, word_boxes)    # a box inside a read word at a non-dynamic token is the word's
    bt, bb = 0, B.shape[0]
    B_full = B.copy()
    if own:
        bt = max(0, int(min(o[1] for o in own) - BAND_PAD_SPACES * sp - Y0))
        bb = min(B.shape[0], int(max(o[3] for o in own) + BAND_PAD_SPACES * sp - Y0))
        B[:bt, :] = False
        B[bb:, :] = False
    nlab, lab, st, _ = cv2.connectedComponentsWithStats(B.astype(np.uint8), connectivity=8)
    comps = []
    for k in range(1, nlab):
        x, y, w, h, a = (int(v) for v in st[k])
        if a < MIN_AREA_SQ_SPACES * sp * sp or h < DOT_H * hp:
            continue
        m = lab[y:y + h, x:x + w] == k
        votes: collections.Counter = collections.Counter()
        U = np.zeros_like(m)
        for L in place:
            if not any(L["bbox"] is o for o in own):
                continue
            b = L["bbox"]
            bx0, by0, bx1, by1 = int(b[0] - X0 - x), int(b[1] - Y0 - y), int(b[2] - X0 - x), int(b[3] - Y0 - y)
            sub = m[max(0, by0):max(0, by1), max(0, bx0):max(0, bx1)]
            c = int(sub.sum()) if sub.size else 0
            if c:
                votes[L["letter"]] += c * (0.5 + L["score"])
            U[max(0, by0):max(0, by1), max(0, bx0):max(0, bx1)] = True
        inbox = int((m & U).sum())
        cut = False
        if y <= bt + 1 and bt > 0:
            cut = bool((B_full[bt - 1, x:x + w] & m[0, :]).any())
        if y + h >= bb - 1 and bb < B.shape[0]:
            cut = cut or bool((B_full[bb, x:x + w] & m[-1, :]).any())
        lng = w > LONG_RATIO * h
        comps.append(dict(k=k, x0=X0 + x, y0=Y0 + y, x1=X0 + x + w, y1=Y0 + y + h, w=w, h=h, area=a, votes=votes,
                          named=inbox >= NAMED_SHARE * a and not lng, cut=cut, long=lng,
                          on_note=bool((taken[y:y + h, x:x + w] & m).any())))
    named = [c for c in comps if c["named"]]
    if not named:
        return [{"kind": "silent", "why": "no_named_ink", "sp": sp}]
    band_t = float(np.median([c["y0"] for c in named]))
    band_b = float(np.median([c["y1"] for c in named]))

    def level(c: Dict[str, Any]) -> bool:
        return (min(c["y1"], band_b) - max(c["y0"], band_t)) >= 0.5 * min(c["h"], band_b - band_t)
    line = {c["k"]: c for c in named}
    changed = True
    while changed:
        changed = False
        lx0, lx1 = min(c["x0"] for c in line.values()), max(c["x1"] for c in line.values())
        for c in comps:
            if c["k"] in line or not level(c) or c["h"] > F_HI * hf or c["w"] > 4 * sp or c["cut"] or c["long"]:
                continue
            if max(c["x0"] - lx1, lx0 - c["x1"]) <= LINE_GAP_SPACES * sp:
                line[c["k"]] = c
                changed = True
    L_ = sorted(line.values(), key=lambda c: c["x0"])
    words = [[L_[0]]]
    for c in L_[1:]:
        if c["x0"] - max(d["x1"] for d in words[-1]) >= WORD_SPACE_SPACES * sp:
            words.append([c])
        else:
            words[-1].append(c)
    out: List[Dict[str, Any]] = []
    for wd in words:
        if not any(c["named"] for c in wd):
            continue
        bodies: List[Dict[str, Any]] = []       # pieces of one letter (cut by a stem taken out) measured together
        for c in sorted([c for c in wd if c["named"]], key=lambda c: c["x0"]):
            for bd in bodies:
                if min(bd["x1"], c["x1"]) - max(bd["x0"], c["x0"]) >= 0.5 * min(bd["x1"] - bd["x0"], c["w"]):
                    bd.update(x0=min(bd["x0"], c["x0"]), x1=max(bd["x1"], c["x1"]), y0=min(bd["y0"], c["y0"]), y1=max(bd["y1"], c["y1"]))
                    bd["votes"] = bd["votes"] + c["votes"]
                    bd["ks"].append(c["k"])
                    bd["on_note"] = bd["on_note"] or c["on_note"]
                    break
            else:
                bodies.append(dict(x0=c["x0"], x1=c["x1"], y0=c["y0"], y1=c["y1"], votes=collections.Counter(c["votes"]), ks=[c["k"]],
                                   on_note=c["on_note"]))
        valid, bad = [], []
        for bd in bodies:
            bd["h"] = bd["y1"] - bd["y0"]
            top = bd["votes"].most_common(1)[0][0] if bd["votes"] else None
            hh = bd["h"]
            if top == "f":
                ok = F_LO * hf <= hh <= F_HI * hf
            elif top == "p":
                ok = P_LO * hp <= hh <= P_HI * hp
            elif top in SMALL_LETTERS:
                ok = SMALL_LO * hp <= hh <= SMALL_HI * hp or F_LO * hf <= hh <= F_HI * hf
            else:
                ok = False
            (valid if ok else bad).append((bd, top))
        unnamed = [c for c in wd if not c["named"] and text_letter(c, sp, hf, hp)]
        bx = [min(c["x0"] for c in wd), min(c["y0"] for c in wd), max(c["x1"] for c in wd), max(c["y1"] for c in wd)]
        small_bad = [(c, t) for c, t in bad if c["h"] < (F_LO * hf if t == "f" else P_LO * hp if t == "p" else SMALL_LO * hp)]
        big_bad = [(c, t) for c, t in bad if all(c is not s_ for s_, _ in small_bad)]
        cut_bad = [(c, t) for c, t in small_bad if c["on_note"] and c["h"] >= CUT_MIN * (hf if t == "f" else hp)]
        base = {"bbox": [float(v) for v in bx], "sp": sp}
        if big_bad or cut_bad:
            out.append(dict(base, kind="silent", why="named_ink_larger_than_its_letter" if big_bad else "named_ink_cut_by_a_note",
                            bad=[(t, round(c["h"] / sp, 2)) for c, t in big_bad + cut_bad]))
            continue
        if len(unnamed) == 1:
            out.append(dict(base, kind="silent", why="one_letter_beside_it"))
            continue
        if unnamed or (bad and not valid):
            # 2.665 r2: a word's own ink is its letters -- named, or letter-like run-on -- never a beam's end left on its line
            wl = [c for c in wd if c["named"]] + unnamed
            wbox = [float(min(c["x0"] for c in wl)), float(min(c["y0"] for c in wl)), float(max(c["x1"] for c in wl)), float(max(c["y1"] for c in wl))]
            out.append(dict(base, bbox=wbox, kind="word", why="unnamed_run_on" if unnamed else "not_letter_sized", n_unnamed=len(unnamed)))
            continue
        if bad:
            out.append(dict(base, kind="silent", why="some_named_ink_not_its_size", bad=[(t, round(c["h"] / sp, 2)) for c, t in bad]))
            continue
        mask = np.zeros(B.shape, bool)
        for c, _t in valid:
            mask |= np.isin(lab, c["ks"])
        strokes = stroke_letters(mask, sp, hf, hp)
        letters = [(float(x + X0), t) for x, t, _mx in strokes]
        ink_fp = "".join(sorted({t for _, t in letters}))
        box_fp = "".join(sorted({t for c, t in valid if t in ("f", "p")}))
        if ink_fp != box_fp and any(c["on_note"] for c, _t in valid):
            out.append(dict(base, kind="silent", why="ink_and_boxes_disagree_where_other_ink_was_taken_out", ink=ink_fp, boxes=box_fp))
            continue
        small_boxes: List[Sequence[float]] = []
        for Lx in place:                         # s z m r: a small box naming ink no f / p stroke stands on, in the letters' lower band
            if Lx["letter"] not in SMALL_LETTERS or not any(Lx["bbox"] is o for o in own):
                continue
            b = Lx["bbox"]
            cx = (b[0] + b[2]) / 2
            if not (bx[0] - 0.2 * sp <= cx <= bx[2] + 0.2 * sp):
                continue
            cy_share = ((b[1] + b[3]) / 2 - bx[1]) / hf
            if all(abs(cx - x) > SMALL_OFF_STROKE_SPACES * sp for x, _ in letters) and \
                    (cy_share >= SMALL_BAND_TOP or not any(t == "f" for _x, t, _m in strokes)):
                letters.append((cx, Lx["letter"]))
                small_boxes.append(b)
        s_ink = None
        f_at = [x for x, t in letters if t == "f"]
        if len(f_at) == 1 and not any(t == "s" for _, t in letters):
            fx = f_at[0]                         # the s of sf where no box names it: 2.644's s reader, asked about this f
            fboxes = [o for o in place if o["letter"] == "f" and any(o["bbox"] is q for q in own)
                      and o["bbox"][0] - 0.5 * sp <= fx <= o["bbox"][2] + 0.5 * sp]
            if fboxes:
                rd = DLI.read_dynamic_ink(ink, fboxes, all_lines, th, refs, word_boxes)
                s_ink = {k: rd.get(k) for k in ("s_seen", "s_strict", "s_loose")}
                if rd.get("s_seen"):
                    letters.append((fx - 0.6 * sp, "s"))
        letters.sort()
        merged: List[Tuple[float, str]] = []
        for x, t in letters:                     # one small letter boxed twice is one letter
            if merged and merged[-1][1] == t and t in SMALL_LETTERS and x - merged[-1][0] < 0.5 * sp:
                continue
            merged.append((x, t))
        spelling = "".join(t for _, t in merged)
        box_letters = sorted([(c["x0"], t) for c, t in valid])
        # ROADMAP 2.665 r2: the dynamic's own ink -- what GATHER claims -- runs from its first read letter to its last. Ink on its line
        # beyond them (a beam's end between two stems, cut short by the stems taken out; pocket Litolff p8 Bassoon bar 240, where the ff's
        # box reached the beam and the claim took it: six eighths written as quarters) is never the dynamic's.
        lo = min([c["x0"] for c, _t in valid] + [b_[0] for b_ in small_boxes] + ([s_x - 1.2 * sp for s_x, t in letters if t == "s"]))
        hi = max([c["x1"] for c, _t in valid] + [b_[2] for b_ in small_boxes])
        mine = [c for c in wd if lo <= (c["x0"] + c["x1"]) / 2 <= hi]
        ibox = ([float(min(c["x0"] for c in mine)), float(min(c["y0"] for c in mine)), float(max(c["x1"] for c in mine)), float(max(c["y1"] for c in mine))]
                if mine else base["bbox"])           # the ink's own extent; a small box only says where to look
        out.append(dict(base, bbox=ibox, kind="dynamic" if spelling in DYNAMIC_WORDS else "silent", spelling=spelling,
                        why=None if spelling in DYNAMIC_WORDS else "unspellable",
                        boxes_say="".join(t for _x, t in box_letters if t),
                        strokes=[(round((x + X0 - bx[0]) / sp, 2), t, round(mx / hp, 2)) for x, t, mx in strokes],
                        clear_f_over_p=round(hf / hp, 3), s_ink=s_ink))
    return out or [{"kind": "silent", "why": "nothing_on_the_line", "sp": sp}]


def staff_below(bbox: Sequence[float], staves: Dict[Tuple[int, int], Sequence[float]]) -> Optional[Tuple[int, int]]:
    """(system, staff) the read ink is printed below or inside: the LAST staff of its system whose top line lies above the ink's centre
    (Sean 2026-10-09 "It sits below the staff it belongs to" -- today's `_staff_it_is_printed_below`, asked of the read ink, not a box).
    Above a system's first staff: that first staff. None when no system is near. Pure."""
    cy = (bbox[1] + bbox[3]) / 2
    systems: Dict[int, List[Tuple[int, Sequence[float]]]] = collections.defaultdict(list)
    for (sy, stf), ys in staves.items():
        systems[sy].append((stf, ys))
    best = None
    for sy, L in sorted(systems.items()):
        L.sort()
        top, bot = L[0][1][0], L[-1][1][-1]
        sp = (L[0][1][-1] - L[0][1][0]) / 4
        if top - 6 * sp <= cy <= bot + 8 * sp:
            above = [stf for stf, ys in L if ys[0] < cy]
            d = 0 if top <= cy <= bot else min(abs(cy - top), abs(cy - bot))
            if best is None or d < best[0]:
                best = (d, (sy, max(above) if above else L[0][0]))
    return None if best is None else best[1]


def page_reads(ink: np.ndarray, letters: Sequence[Dict[str, Any]], staves: Dict[Tuple[int, int], Sequence[float]],
               word_boxes: Sequence[Sequence[Any]], cell_boxes: Dict[Tuple[int, int, int], Sequence[float]]) -> List[Dict[str, Any]]:
    """Every place on the page read once. `letters` as `dynamic_letters_ink.file_page` builds them; `cell_boxes[(sys, staff, cell)]` the
    bars' page boxes. Each read carries `letters` (the glyph keys of its place) and, for a dynamic, `owner` (sys, staff, cell) or None.
    Pure."""
    from . import dynamic_letters_ink as DLI
    all_lines = sorted(y for ys in staves.values() for y in ys)
    th = DLI.line_thickness_at(ink, all_lines, 300, ink.shape[1] - 300) if all_lines else None
    read_letters = [x for x in letters if not x["unread"]]
    refs = DLI.clear_letter_heights(ink, read_letters, lambda L: ([y for y in all_lines if L["bbox"][1] - 3 * L["sp"] <= y <= L["bbox"][3] + 3 * L["sp"]], th))
    out: List[Dict[str, Any]] = []
    for place in places(read_letters):
        keys = sorted(x["key"] for x in place)
        pb = [min(x["bbox"][0] for x in place), min(x["bbox"][1] for x in place), max(x["bbox"][2] for x in place), max(x["bbox"][3] for x in place)]
        for r in read_place(ink, place, all_lines, th, refs, word_boxes):
            r = dict(r, letters=keys, place_bbox=[float(v) for v in pb])
            bb = r.get("bbox") or pb
            so = staff_below(bb, staves)
            r["staff"] = so
            r["owner"] = None
            if so is not None:
                cx = (bb[0] + bb[2]) / 2
                for (sy, stf, ce), b in cell_boxes.items():
                    if (sy, stf) == so and b[0] <= cx < b[2]:
                        r["owner"] = (sy, stf, ce)
                        break
            if r["kind"] == "dynamic" and r["owner"] is None:
                r = dict(r, kind="silent", why="no_bar_under_it")
            out.append(r)
    for x in letters:
        if x["unread"]:
            out.append({"kind": "silent", "why": "unread_letter", "letters": [x["key"]], "bbox": [float(v) for v in x["bbox"]],
                        "place_bbox": [float(v) for v in x["bbox"]], "sp": x["sp"], "staff": None, "owner": None})
    return out


def file_page(log: Any, page: int, gray: Optional[np.ndarray]) -> List[Dict[str, Any]]:
    """GATHER: read the page's dynamics once and file one `Q.DYNAMIC_PAGE_READ` row per read on its SYSTEM (a dynamic observed with its
    spelling; a word observed as `""`, no dynamic; a silence abstained with its why). Returns the reads (the claims pass uses them).
    Decides no bar; files nothing when no letter is on the page."""
    from . import record as R
    from .record import ABSTAIN, Q, READERS
    psub = R.page(int(page))
    rows = [r for r in log.rows(Q.DYNAMIC_LETTER, psub, scope=R.Scope.SELF_AND_DESCENDANTS)
            if (r.detail or {}).get("bbox_page_px") and (r.detail or {}).get("staff_spacing_px")]
    if not rows:
        return []
    systems = sorted({r.subject.system for r in rows})
    if gray is None:
        for s in systems:
            log.abstain(R.system(int(page), s), Q.DYNAMIC_PAGE_READ, reader=READERS.DYNAMIC_PAGE_READ, frame="page",
                        reason=ABSTAIN.READER_UNAVAILABLE, note="no page raster")
        return []
    from . import dynamic_letters_ink as DLI
    ink = gray < DLI.INK_BELOW
    staves: Dict[Tuple[int, int], List[float]] = {}
    for r in log.rows(Q.STAFF_LINES, psub, scope=R.Scope.SELF_AND_DESCENDANTS):
        staves[(r.subject.system, r.subject.staff)] = [float(y) for y in r.value]
    word_boxes = []
    for w in log.rows(Q.DIRECTION_WORD, psub, scope=R.Scope.SELF_AND_DESCENDANTS):
        d = w.detail or {}
        if d.get("bbox_page_px") and d.get("category") != "dynamic":
            word_boxes.append([float(v) for v in d["bbox_page_px"]] + [str(w.value or "")])
    cell_boxes: Dict[Tuple[int, int, int], List[float]] = {}
    for r in log.rows(Q.CELL_BOX, psub, scope=R.Scope.SELF_AND_DESCENDANTS):
        if isinstance(r.value, (list, tuple)) and len(r.value) == 4:
            cell_boxes[(r.subject.system, r.subject.staff, r.subject.cell)] = [float(v) for v in r.value]
    letters = []
    for r in rows:
        d = r.detail or {}
        letters.append({"key": r.subject.to_key(), "letter": str(d.get("letter") or ""), "bbox": [float(v) for v in d["bbox_page_px"]],
                        "score": float(r.score or 0.0), "sp": float(d["staff_spacing_px"]), "unread": d.get("how") == "unread",
                        "cell": r.subject.at(R.Kind.CELL).to_key()})
    sys_of_key = {x["key"]: R.Subject.from_key(x["key"]).system for x in letters}
    reads = page_reads(ink, letters, staves, word_boxes, cell_boxes)
    for i, r in enumerate(reads):
        s = r["owner"][0] if r.get("owner") else (r["staff"][0] if r.get("staff") else sys_of_key[r["letters"][0]])
        sub = R.system(int(page), s)
        detail = dict(read=i, kind=r["kind"], letters=r["letters"], bbox_page_px=r.get("bbox"), place_bbox_page_px=r.get("place_bbox"),
                      why=r.get("why"), owner=("cell/%d/%d/%d/%d" % ((int(page),) + tuple(r["owner"]))) if r.get("owner") else None,
                      staff=list(r["staff"]) if r.get("staff") else None, boxes_say=r.get("boxes_say"), strokes=r.get("strokes"),
                      clear_f_over_p=r.get("clear_f_over_p"), s_ink=r.get("s_ink"), bad=r.get("bad"), space_page_px=r.get("sp"))
        detail = {k: v for k, v in detail.items() if v is not None}
        if r["kind"] == "silent":
            log.abstain(sub, Q.DYNAMIC_PAGE_READ, reader=READERS.DYNAMIC_PAGE_READ, frame="page", reason=ABSTAIN.NO_READING, **detail)
        else:
            log.observe(sub, Q.DYNAMIC_PAGE_READ, r.get("spelling") if r["kind"] == "dynamic" else "",
                        reader=READERS.DYNAMIC_PAGE_READ, frame="page", **detail)
    return reads


def gray_of(pws: Any) -> Optional[np.ndarray]:
    """The page's grey raster (2.644's: the page render the cells were cut from), None where the page carries none."""
    rgb = getattr(getattr(pws, "page", None), "rgb", None)
    if rgb is None:
        return None
    import cv2
    return cv2.cvtColor(rgb, cv2.COLOR_BGR2GRAY) if rgb.ndim == 3 else rgb


# ─────────────────────────────────────────────────────────────────────────────
# ADJUDICATE: the connection (read by `adjudicators/text.py::adjudicate_dynamic`)
# ─────────────────────────────────────────────────────────────────────────────

def bar_reading(page_rows: Sequence[Any], letter_rows: Sequence[Any], cell_key: str) -> Optional[List[Dict[str, Any]]]:
    """The dynamics the page read gives bar `cell_key`, or None where the page read does not speak for it (the per-bar rules then stand).

    It speaks for a bar only where EVERY letter that could reach the bar was read: no silent read holds a letter cut from this bar or
    would have been owned by it, and no letter cut from this bar is outside every read (an unread letter is a silent read). Then the
    bar's dynamics are the dynamic reads owned by it, left to right (an empty list where every letter was a word's, or another bar's).
    `page_rows` = the system's `Q.DYNAMIC_PAGE_READ` rows, observations and abstentions; `letter_rows` = the system's `Q.DYNAMIC_LETTER`
    rows. Pure over the rows."""
    if not page_rows:
        return None
    from .record import Subject, Kind
    covered = set()
    for r in page_rows:
        covered.update((r.detail or {}).get("letters") or ())
    mine = [r for r in letter_rows if r.subject.at(Kind.CELL).to_key() == cell_key]
    if any(r.subject.to_key() not in covered for r in mine):
        return None
    mine_keys = {r.subject.to_key() for r in mine}
    box_of = {r.subject.to_key(): (getattr(r, "detail", None) or {}).get("bbox_page_px") for r in letter_rows}

    def its_own(keys: Sequence[str], bb: Any) -> List[str]:
        """r2: the dynamic's OWN letter boxes -- those whose centre stands on its read ink -- never every box of its place (`sempre piu p`:
        the boxes on `sempre piu` are the word's; handing them to the p stretched its mark over the word, so its note and its bar were lost)."""
        if not bb or len(bb) != 4 or not any(box_of.get(k) for k in keys):
            return list(keys)
        out = []
        for k in keys:
            b = box_of.get(k)
            if b and len(b) == 4 and bb[0] <= (b[0] + b[2]) / 2 <= bb[2] and bb[1] <= (b[1] + b[3]) / 2 <= bb[3]:
                out.append(k)
        return out
    words = []
    for r in page_rows:
        d = r.detail or {}
        if d.get("kind") == "silent" or getattr(r, "reason", None):
            if mine_keys & set(d.get("letters") or ()) or d.get("owner") == cell_key:
                return None
            continue
        if d.get("kind") == "dynamic" and d.get("owner") == cell_key:
            wd = dict(text=str(r.value), bbox=d.get("bbox_page_px"), boxes_say=d.get("boxes_say") or "", row=r.id,
                      letters=its_own(list(d.get("letters") or ()), d.get("bbox_page_px")))
            if d.get("level") is not None:
                # ROADMAP 2.694 (switch OMR_ONE_DYNAMIC_READ_WHOLE): the mark's own level, candidates and why (rows of `dynamic_mark.file_page`)
                wd.update(level=d.get("level"), candidates=list(d.get("candidates") or ()), why=d.get("why"))
            words.append(wd)
    words.sort(key=lambda w: (w["bbox"] or [0])[0])
    return words
