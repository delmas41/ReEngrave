"""ROADMAP 2.378 stage 5 -- A PRINTED WORD HOLDS THE INK OF ITS OWN LETTERS, NOT THE OCR RECTANGLE (STAGED GATHER; flag `OMR_WORD_OWN_INK`, default ON).

    benchmarks/claim-order-2026-12/FINDINGS.md "Stage 5".

THE RULE, as a musician says it. A printed word holds the ink of its own letters -- every letter, and nothing that is not a letter. The OCR rectangle is only where
to look. A letter is ink that stands on the word's own line of text with the height and weight of its neighbours.
NEVER: a notehead, stem, beam, slur or staff line because it lies inside the rectangle; a note read as a letter (ink that sits ON the staff as a head with a stem is
a note -- the register's rule 2.221, `adjudicators/claimed_by`: a head a stem stands on is a note's reading); a letter left out because the rectangle stopped short
of it (the final `o` of `legato`, Brahms p21); ink over blank paper. Where a slur passes through a letter, the crossing is BOTH marks' (Sean 2026-12-01): the
slur is not cut there -- a stroke that is a slur's piece is never named, so the pixels where a letter and a slur touch stay in the slur's stroke.
The rectangle stays as "where it looked" (the claim row's `value`); the letters are the strokes named on the same row (`detail.own_ink`).

WHY (FINDINGS "Stage 5", two verified cases, both a word claiming a RECTANGLE instead of its ink): (1) Brahms p21 tile 20 -- one slur read as two because
`page_arcs.blank_mask` takes only ink COMPONENTS wholly inside the word's rectangle (the letters and the slur are ONE component, so nothing is blanked) and the OCR
rectangle stops before the final `o`. (2) Litolff p4 / p8 -- an OCR box that runs over music (the `Fag.` margin label's box reaches into bars 1-2; `sempre A`
where OCR read a NOTE as the letter A) claims five real half notes Sean judged on 2026-12-01.

WHAT (this file is the pure core and the row; the readers are called out in the FINDINGS):
  `name_letters` -- the page strokes (`page_strokes.PageMap`) that are a word's own letters: the strokes with at least half of their own ink inside the rectangle
    (measured on the stroke's mask, never its box), plus the letters that stand beside the rectangle's edge on the same line within a letter gap and have the
    neighbours' height and weight (the final `o`), MINUS the strokes that are not letters: a staff-line remnant, a stem, a stroke taller or wider than a letter, ink an
    earlier header claim holds, and a notehead a stem touches (a detector rest / accidental / dot box is NOT a reason: Litolff p2 `cresc.`, Sean's claim tile 2.288 r1 #10, has a rest box over its `cr`).
    An instrument name (a margin label) stands LEFT of the staff, so its rectangle is cut at the staff's start (the `Fag.` box that runs over bars 1-2).
  `ink_mask` -- the named strokes as page pixels (what `page_arcs.blank_mask` blanks).
OFF: nothing here runs; no row gains a field; byte-identical.

CONVENTION ASSUMED: a letter is a small stroke of the word's own line (`LETTER_MAX_*`, `GAP_SPACES`, `NEIGHBOUR_*`: measured on Brahms p21 `legato`, Litolff p4 `Fag.`,
p8 `sempre`, NOT CONFIRMED beyond those two plates). WHAT WOULD FALSIFY IT: a real letter named by nobody (a capital taller than `LETTER_MAX_H_SPACES`, an `m` wider
than `LETTER_MAX_W_SPACES`), or a mark that is not a letter named by a word (an unboxed accidental or dot on the word's line).
"""
from __future__ import annotations

import os
from typing import Any, Dict, List, Mapping, Optional, Sequence, Tuple

import numpy as np

DERIVED_CHECK = False
ENV = "OMR_WORD_OWN_INK"
#: a stroke counts as the word's own where at least this share of ITS ink lies inside the rectangle (`claims.INSIDE_SHARE_MIN`, the register's one cut)
INSIDE_SHARE_MIN = 0.5
#: a stroke with at least this share inside (or beside) is a recorded near miss (a refusal says how close it came)
NEAR_SHARE_MIN = 0.2
#: a letter is at most this tall and this wide (staff spaces); a stem, a beam, a slur or a tie is bigger. Measured: Brahms `legato` 1.9 sp tall (sp 27.5), Litolff `Fag.` / `sempre` 1.9 sp.
LETTER_MAX_H_SPACES = 2.7
LETTER_MAX_W_SPACES = 2.6
#: a vertical stroke at least this long and no thicker than this is a stem, whatever its width (a letter's own vertical bar is at most 1.9: `F`, `l`; a stem is 2.5-6)
STEM_MIN_SPACES = 2.4
STEM_MAX_THICK_SPACES = 0.45
#: a stem touching a notehead's stroke makes the head a note (the register's 2.221 rule): the stem's own length
HEAD_STEM_MIN_SPACES = 2.4
#: the final letter beyond the rectangle: how far (spaces) past an edge to look, and the widest letter gap that still chains it to the word
REACH_SPACES = 1.2
GAP_SPACES = 0.45
#: the stretch of the word's line (spaces) that decides whether a stroke beside the rectangle is level with it
LINE_STRETCH_SPACES = 2.5
#: a neighbour joins the word with the word's own height and weight: between these multiples of the named letters' median height / at most this multiple of their median thickness
NEIGHBOUR_H_MIN, NEIGHBOUR_H_MAX = 0.4, 2.0
NEIGHBOUR_THICK_MAX = 2.5
#: the vertical slack (spaces) given the rectangle when asking which strokes lie on its line
LINE_PAD_SPACES = 0.3
#: a rectangle taller than this (spaces) is not one text line (the `sempre A` box, 5 spaces, holds the word and the notes above it): the word's line is the band of this height
#: that holds the most letter ink, and a stroke whose centre stands off it is not on the line
LINE_RECT_MAX_SPACES = 3.4
LINE_BAND_SPACES = 3.2
#: a staff line's own remnant on the page map (`header_ink.is_line_remnant`'s measure): a level stroke this long (spaces) lying on one staff line
LINE_REMNANT_MIN_SPACES = 2.0
LINE_STEP_TOL = 0.45
#: the detector classes of another mark whose box holds ink that is not a letter (`gather.DYNAMIC_SPARES`: the same list the word's in-staff claim spares)
SPARES = ("notehead",)
#: the register's earlier header claims, whose ink an earlier claim already holds
HELD_OWNERS = ("clef", "key_signature", "meter")
CLEF_OF_PLAIN_HEAD = "notehead"
#: the word claims that name their letters: a printed direction word and an instrument name (a dynamic's spelled letters, a bar number and a heading keep the rectangle: not changed here)
SOURCES = ("direction_word", "margin_label")


#: ROADMAP 2.401 r2 (flag `OMR_WORD_GIVES_UP_A_HEAD_BY_INK`, default ON, Sean 2026-12-08): a stem touches a head's ink where at most this many empty pixel columns lie between the stem's mask and the head's (the
#: page-stroke splitter cuts a head from its own stem and writes no `touches` row; on Litolff p7 `7/0/3/5/0` the cut leaves TWO empty columns, x 1163-1164, measured on the real page map).
#: OURS; NOT CONFIRMED beyond that one head.
HEAD_STEM_CONTACT_PX = 2
ENV_HEAD_BY_INK = "OMR_WORD_GIVES_UP_A_HEAD_BY_INK"


def head_by_ink_enabled() -> bool:
    """`OMR_WORD_GIVES_UP_A_HEAD_BY_INK` (ROADMAP 2.401 r2), default ON (Sean 2026-12-08 "land on"; unset = ON, 0/false/no/off/empty disables). Asked by `gather` and handed to `name_letters`."""
    return os.environ.get(ENV_HEAD_BY_INK, "1").strip().lower() not in ("0", "", "false", "no", "off")


def enabled() -> bool:
    """`OMR_WORD_OWN_INK` (ROADMAP 2.378 stage 5), default ON since 2026-12-03 (Sean: "Switch on"; an explicit 0/false/no/off/empty disables)."""
    return os.environ.get(ENV, "1").strip().lower() not in ("", "0", "false", "no", "off")


# ───────────────────────────── the page map, as arrays ─────────────────────────────

def _boxes(pm: Any) -> np.ndarray:
    """`[n, 4]` page-px boxes `(x0, y0, x1, y1)` of the map's strokes, cached on the map (one page's, never changed)."""
    got = getattr(pm, "_word_ink_boxes", None)
    if got is None:
        got = np.array([[float(st.box[0]), float(st.box[1]), float(st.box[0]) + float(st.box[2]), float(st.box[1]) + float(st.box[3])]
                        for st in pm.strokes], float).reshape(-1, 4)
        try:
            pm._word_ink_boxes = got
        except Exception:
            pass
    return got


def _pixels(pm: Any, i: int) -> Tuple[np.ndarray, np.ndarray]:
    """The page-px centres `(x, y)` of the ink of stroke `i` (its mask is in the map's reduced frame)."""
    m, mx, my = pm.masks[i]
    if getattr(m, "size", 0) == 0:
        return np.zeros(0), np.zeros(0)
    ys, xs = np.nonzero(m)
    s = float(pm.scale)
    return (mx + xs + 0.5) / s, (my + ys + 0.5) / s


def share_in(pm: Any, i: int, rect: Sequence[float]) -> float:
    """The share of stroke `i`'s OWN ink (its mask, never its box) that lies inside the page-px rectangle."""
    px, py = _pixels(pm, i)
    if not px.size:
        return 0.0
    x0, y0, x1, y1 = (float(v) for v in rect)
    return float(((px >= x0) & (px <= x1) & (py >= y0) & (py <= y1)).sum()) / float(px.size)


def _is_line_remnant(st: Any) -> bool:
    steps = getattr(st, "end_steps", None)
    ln = getattr(st, "length_sp", None)
    if getattr(st, "kind", "") != "horizontal" or not steps or ln is None or float(ln) < LINE_REMNANT_MIN_SPACES:
        return False
    a, b = float(steps[0]), float(steps[1])
    line = round(a / 2.0) * 2.0
    return abs(a - line) <= LINE_STEP_TOL and abs(b - line) <= LINE_STEP_TOL


def _is_stem(st: Any, sp: float) -> bool:
    return getattr(st, "kind", "") == "vertical" and float(st.length_sp or 0.0) >= STEM_MIN_SPACES and float(st.thickness_sp or 0.0) <= STEM_MAX_THICK_SPACES


def _touching(pm: Any, i: int) -> List[int]:
    """The strokes stroke `i` touches, either way (the map lists each contact on the stroke that found it)."""
    adj = getattr(pm, "_word_ink_adj", None)
    if adj is None:
        adj = {}
        for k, st in enumerate(pm.strokes):
            for j, _c in (getattr(st, "touches", None) or ()):
                adj.setdefault(k, set()).add(int(j))
                adj.setdefault(int(j), set()).add(k)
        try:
            pm._word_ink_adj = adj
        except Exception:
            pass
    return sorted(adj.get(i, ()))


# ───────────────────────────── the pure core ─────────────────────────────

def name_letters(pm: Any, rect: Sequence[float], sp: float, *, notes: Sequence[Tuple[str, Sequence[float]]] = (), held_rects: Sequence[Sequence[float]] = (),
                 held_strokes: Optional[Mapping[int, Any]] = None, clip_right: Optional[float] = None, head_by_ink: bool = False) -> Dict[str, Any]:
    """The page strokes that are the word's own letters (module doc). PURE. `rect` = the OCR rectangle (page px); `sp` = the system's staff space; `notes` =
    `(detector class, page box)` of the marks of the word's system; `held_rects` = the rectangles earlier header claims hold; `held_strokes` = `{stroke: owner}` of what an
    earlier word named; `clip_right` = where the rectangle is cut (an instrument name stands left of the staff); `head_by_ink` = 2.401 r2 (a stem that meets a head's ink by pixels, not by a `touches` row, makes
    the head a note: `_stem_meets_head_ink`). Returns `{named, grown, refused: {reason: [ids]},
    near: [[stroke, reason, share]], rect}`. A stroke is named at most once; nothing is named for a rectangle that holds no letter."""
    held_strokes = held_strokes or {}
    x0, y0, x1, y1 = (float(v) for v in rect)
    if clip_right is not None:
        x1 = min(x1, float(clip_right))
    out: Dict[str, Any] = dict(named=[], grown=[], refused={}, near=[], rect=[x0, y0, x1, y1])
    if x1 <= x0 or y1 <= y0 or not getattr(pm, "strokes", None) or not sp:
        return out
    b = _boxes(pm)
    reach = REACH_SPACES * sp
    pad = LINE_PAD_SPACES * sp
    rx1 = x1 if clip_right is not None else x1 + reach
    near_ids = np.nonzero((b[:, 2] >= x0 - reach) & (b[:, 0] <= rx1) & (b[:, 3] >= y0 - pad) & (b[:, 1] <= y1 + pad))[0]
    inside = (x0, y0 - pad, x1, y1 + pad)
    refused: Dict[str, List[int]] = {}
    near: List[List[Any]] = []

    def _no(i: int, why: str, share: float = 1.0) -> None:
        refused.setdefault(why, []).append(int(i))
        if NEAR_SHARE_MIN <= share and len(near) < 24:
            near.append([int(i), why, round(float(share), 3)])

    letters: List[int] = []
    head_of: Dict[int, List[int]] = {}               # detector head box index -> strokes inside it
    head_boxes = [(c, bx) for c, bx in notes if str(c).startswith(CLEF_OF_PLAIN_HEAD)]
    other_boxes = [(c, bx) for c, bx in notes if str(c).startswith(SPARES) and not str(c).startswith(CLEF_OF_PLAIN_HEAD)]
    for i in (int(v) for v in near_ids):
        st = pm.strokes[i]
        if getattr(st, "kind", "") == "barline":
            continue
        sh = share_in(pm, i, inside)
        w_sp, h_sp = (b[i, 2] - b[i, 0]) / sp, (b[i, 3] - b[i, 1]) / sp
        if i in held_strokes:
            _no(i, "held_by_word", sh)
            continue
        if any(h[0] <= (b[i, 0] + b[i, 2]) / 2.0 <= h[2] and h[1] <= (b[i, 1] + b[i, 3]) / 2.0 <= h[3] for h in held_rects):
            _no(i, "held_by_header", sh)
            continue
        if _is_line_remnant(st):
            _no(i, "staff_line", sh)
            continue
        if _is_stem(st, sp):
            _no(i, "stem", sh)
            continue
        if h_sp > LETTER_MAX_H_SPACES or w_sp > LETTER_MAX_W_SPACES:
            _no(i, "bigger_than_a_letter", sh)
            continue
        ob = next((c for c, bx in other_boxes if _meets(b[i], bx) and share_in(pm, i, bx) >= INSIDE_SHARE_MIN), None)
        if ob is not None:
            _no(i, "inside_a_%s_box" % _family(ob), sh)
            continue
        hb = next((k for k, (c, bx) in enumerate(head_boxes) if _meets(b[i], bx) and share_in(pm, i, bx) >= INSIDE_SHARE_MIN), None)
        if hb is not None:
            head_of.setdefault(hb, []).append(i)
            continue
        if any(_is_head_stem(pm.strokes[j], sp) for j in _touching(pm, i) if j < len(pm.strokes)):
            _no(i, "touches_a_stem", sh)          # a head, a flag or a beam end stands on a stem: that ink joins the stem's mark by ink, never the word's
            continue
        letters.append(i)
    # a notehead a stem touches is a note, whatever the rectangle holds (register rule 2.221); a head no stem touches is as it was: the word takes it
    after: List[int] = []                           # r2: the head strokes the ink join gave to the note
    for hb, members in head_of.items():
        stemmed = any(_is_head_stem(pm.strokes[j], sp) for i in members for j in _touching(pm, i) if j < len(pm.strokes))
        if not stemmed and head_by_ink:
            stemmed = any(_stem_meets_head_ink(pm, b, sp, i) for i in members)
            if stemmed:
                after.extend(members)
        for i in members:
            if stemmed:
                _no(i, "notehead_with_a_stem", share_in(pm, i, inside))
            else:
                letters.append(i)
    if after:
        # r2: a sliver of a head's edge that touches the head's body is the head's too (one note, cut by the splitter into pieces)
        for i in list(letters):
            if any(j in after for j in _touching(pm, i)):
                letters.remove(i)
                _no(i, "touches_a_notehead_with_a_stem", share_in(pm, i, inside))
    if letters and (y1 - y0) > LINE_RECT_MAX_SPACES * sp:
        # a rectangle taller than a text line holds one or more LINES of text (an instrument name over two staves: `Klar.` / `(B)`) and may hold stray ink: the letters are
        # chained by the gaps between their boxes (at most `GAP_SPACES`), and a chain is the word's where it holds at least two strokes or a third of the densest chain's ink
        ink = {i: float(pm.masks[i][0].sum()) for i in letters}
        parent = {i: i for i in letters}

        def _root(i: int) -> int:
            while parent[i] != i:
                parent[i] = parent[parent[i]]
                i = parent[i]
            return i
        g = GAP_SPACES * sp
        for ai, i in enumerate(letters):
            for j in letters[ai + 1:]:
                if b[i, 0] - g <= b[j, 2] and b[j, 0] - g <= b[i, 2] and b[i, 1] - g <= b[j, 3] and b[j, 1] - g <= b[i, 3]:
                    parent[_root(i)] = _root(j)
        chains: Dict[int, List[int]] = {}
        for i in letters:
            chains.setdefault(_root(i), []).append(i)
        heavy = max(sum(ink[j] for j in ln) for ln in chains.values())
        for ln in chains.values():
            if len(ln) >= 2 or sum(ink[j] for j in ln) >= heavy / 3.0:
                continue
            for i in ln:
                letters.remove(i)
                _no(i, "off_the_words_line", share_in(pm, i, inside))
    core = [i for i in letters if share_in(pm, i, inside) >= INSIDE_SHARE_MIN]
    out["refused"] = {k: sorted(set(v)) for k, v in refused.items()}
    out["near"] = near
    if not core:
        return out
    named = sorted(core)
    # the letters standing beside the rectangle's edge on the same line within a letter gap, with the neighbours' height and weight (the `o` the OCR box stopped short of)
    med_h = float(np.median([b[i, 3] - b[i, 1] for i in named]))
    med_t = float(np.median([float(pm.strokes[i].thickness_sp or 0.0) for i in named])) or 0.0
    rest = [i for i in letters if i not in set(named)]
    grown: List[int] = []
    changed = True
    while changed and rest:
        changed = False
        for i in list(rest):
            h = b[i, 3] - b[i, 1]
            # beside the word's line: a named letter a letter gap away at most, and at least half of this stroke's height level with the stretch of the line near it
            # (the named strokes within `LINE_STRETCH_SPACES`, so a letter's own parts that are only a corner of it do not decide)
            gap_of = {j: max(b[j, 0] - b[i, 2], b[i, 0] - b[j, 2]) for j in named}
            near_j = [j for j in named if gap_of[j] <= LINE_STRETCH_SPACES * sp]
            beside = bool(near_j) and min(gap_of[j] for j in near_j) <= GAP_SPACES * sp \
                and min(max(b[j, 3] for j in near_j), b[i, 3]) - max(min(b[j, 1] for j in near_j), b[i, 1]) >= 0.5 * h
            if not beside:
                continue
            if clip_right is not None and b[i, 0] > clip_right:
                continue
            if not (NEIGHBOUR_H_MIN * med_h <= h <= NEIGHBOUR_H_MAX * med_h) or float(pm.strokes[i].thickness_sp or 0.0) > NEIGHBOUR_THICK_MAX * max(med_t, 0.2):
                _no(i, "not_the_neighbours_height_or_weight", 0.5)
                rest.remove(i)
                continue
            named.append(i)
            grown.append(i)
            rest.remove(i)
            changed = True
    out["named"] = sorted(named)
    out["grown"] = sorted(grown)
    return out


def _stem_meets_head_ink(pm: Any, b: np.ndarray, sp: float, i: int) -> bool:
    """ROADMAP 2.401 r2. Stroke `i` (the ink of a detector head box) is joined by INK to a stem: some stroke that can be a head's stem (`_is_head_stem`) has a pixel within
    `HEAD_STEM_CONTACT_PX` empty columns from one of `i`'s (the masks, never the boxes: the boxes only say where to look). Litolff p7 `piu`: the head's body (1564) and its stem (1546, 7 sp long)
    are two page strokes with no `touches` row between them, one pixel apart."""
    g = HEAD_STEM_CONTACT_PX
    pad = g + 3
    for j in np.nonzero((b[:, 2] >= b[i, 0] - pad) & (b[:, 0] <= b[i, 2] + pad) & (b[:, 3] >= b[i, 1] - pad) & (b[:, 1] <= b[i, 3] + pad))[0]:
        j = int(j)
        if j == i or not _is_head_stem(pm.strokes[j], sp):
            continue
        win = (int(np.floor(min(b[i, 0], b[j, 0]))) - pad, int(np.floor(min(b[i, 1], b[j, 1]))) - pad, int(np.ceil(max(b[i, 2], b[j, 2]))) + pad + 1, int(np.ceil(max(b[i, 3], b[j, 3]))) + pad + 1)
        if (window_mask(pm, [i], win, g) & window_mask(pm, [j], win, 1)).any():
            return True
    return False


def _meets(a: Sequence[float], bx: Sequence[float]) -> bool:
    return a[2] >= bx[0] and a[0] <= bx[2] and a[3] >= bx[1] and a[1] <= bx[3]


def _family(cls: str) -> str:
    for k in ("accidental", "rest", "augmentationDot", "dot", "flag", "beam", "ledger", "stem"):
        if str(cls).startswith(k):
            return "dot" if k == "augmentationDot" else k
    return "mark"


def _is_head_stem(st: Any, sp: float) -> bool:
    """A stroke that can be a notehead's stem: vertical, at least `HEAD_STEM_MIN_SPACES` long and thin."""
    return getattr(st, "kind", "") == "vertical" and float(st.length_sp or 0.0) >= HEAD_STEM_MIN_SPACES and float(st.thickness_sp or 0.0) <= STEM_MAX_THICK_SPACES


# ───────────────────────────── what the readers ask ─────────────────────────────

def window_mask(pm: Any, strokes: Sequence[int], win: Tuple[int, int, int, int], grow_px: int = 1) -> np.ndarray:
    """The named strokes as page pixels inside the page-px window `(xa, ya, xb, yb)` (bool, `(yb - ya, xb - xa)`): each stroke's mask resampled from the map's reduced
    frame and grown by `grow_px` (the quantisation of the reduced frame)."""
    import cv2
    xa0, ya0, xb0, yb0 = (int(v) for v in win)
    out = np.zeros((max(0, yb0 - ya0), max(0, xb0 - xa0)), bool)
    if not out.size:
        return out
    s = float(pm.scale)
    k = np.ones((2 * grow_px + 1, 2 * grow_px + 1), np.uint8)
    boxes = _boxes(pm)
    for i in strokes:
        m, mx, my = pm.masks[int(i)]
        if getattr(m, "size", 0) == 0:
            continue
        bx0, by0, bx1, by1 = boxes[int(i)]
        xa, xb = max(xa0, int(np.floor(bx0)) - 1 - grow_px), min(xb0, int(np.ceil(bx1)) + 2 + grow_px)
        ya, yb = max(ya0, int(np.floor(by0)) - 1 - grow_px), min(yb0, int(np.ceil(by1)) + 2 + grow_px)
        if xb <= xa or yb <= ya:
            continue
        rr = np.floor((np.arange(ya, yb) + 0.5) * s).astype(int) - my
        cc = np.floor((np.arange(xa, xb) + 0.5) * s).astype(int) - mx
        okr, okc = (rr >= 0) & (rr < m.shape[0]), (cc >= 0) & (cc < m.shape[1])
        sub = np.zeros((yb - ya, xb - xa), bool)
        sub[np.ix_(okr, okc)] = m[np.ix_(rr[okr], cc[okc])]
        if grow_px > 0:
            sub = cv2.dilate(sub.astype(np.uint8), k) > 0
        out[ya - ya0:yb - ya0, xa - xa0:xb - xa0] |= sub
    return out


def ink_mask(pm: Any, strokes: Sequence[int], shape: Tuple[int, int], ink: Optional[np.ndarray] = None, grow_px: Optional[int] = None) -> np.ndarray:
    """The named strokes as PAGE pixels (bool, `shape` = the page raster's), kept only where the page has ink when `ink` is given -- never over blank paper."""
    H, W = shape
    out = window_mask(pm, strokes, (0, 0, W, H), grow_px if grow_px is not None else max(1, int(np.ceil(1.0 / float(pm.scale)))))
    if ink is not None:
        out &= ink
    return out


def share_on_letters(pm: Any, named: Sequence[int], binary: np.ndarray, box: Sequence[float]) -> float:
    """The share of the page ink inside a detector box (page px; `binary` 0 = ink) that lies on the named letters' ink: what the register asks of a word that
    holds a box (`claims.INSIDE_SHARE_MIN`). 0.0 where the box holds no ink."""
    H, W = binary.shape
    xa, ya, xb, yb = max(0, int(np.floor(box[0]))), max(0, int(np.floor(box[1]))), min(W, int(np.ceil(box[2])) + 1), min(H, int(np.ceil(box[3])) + 1)
    if xb <= xa or yb <= ya:
        return 0.0
    ink = binary[ya:yb, xa:xb] == 0
    n = int(ink.sum())
    if not n:
        return 0.0
    b = _boxes(pm)
    mine = [i for i in named if b[i, 2] >= xa and b[i, 0] <= xb and b[i, 3] >= ya and b[i, 1] <= yb]
    if not mine:
        return 0.0
    return float((window_mask(pm, mine, (xa, ya, xb, yb)) & ink).sum()) / float(n)


def cell_pieces_of_letters(links: Mapping[int, Sequence[float]], named: Sequence[int]) -> List[int]:
    """The cell strokes that are the word's letters, given the cell's links `{cell stroke: (page stroke, share, cover, cut)}` and the named page strokes.

    THE RULE, as a musician says it: a piece of a letter is the letter's -- a cell piece most of whose OWN ink lies on a letter the word named. NEVER a piece most of whose ink
    lies on something else (a piece the cell edge cut off a neighbour), never a piece of a stroke no word named. Boundary measured on Litolff p2: the `cr` of `cresc.` (Sean's claim
    tile 2.288 r1 #10) was cut by the cell into pieces holding 75% and 100% of their ink on the named letters (kept); the pieces most of whose ink lay on a neighbour held
    0.29-0.42 (left out). The ledger's link rule (80% of the piece's ink, and a whole or edge-cut view) is a rule for pooling a MARK across cells; a letter is small and named, so the
    word's own cut is the register's (`INSIDE_SHARE_MIN`, half of the piece's own ink). Flag OFF: never called."""
    want = {int(i) for i in named}
    return sorted(int(o) for o, ln in links.items() if int(ln[0]) in want and float(ln[1]) >= INSIDE_SHARE_MIN)


# ───────────────────────────── ROADMAP 2.407 r2: a spelled dynamic holds its letters by ink ─────────────────────────────

ENV_LETTER_INK = "OMR_DYNAMIC_HOLDS_ITS_LETTERS_BY_INK"
#: THE RULE, as a musician says it: the letters of a printed dynamic ("ff") are the ink that stands inside the word's box and runs no farther than the letters do. A letter's last pixels may
#: stand a little past the OCR box (a quarter space); a beam or a stem that crosses the box runs on beyond it -- a beam far to the side, a stem for spaces above or below -- and is the
#: note's, never the word's (Sean 2026-11-18: claim the ink, not the box). A beam is thick, so it is judged to the side only; a stem is judged by how far it runs on above or below
#: (a full space: a beam's thickness lying over a letter does not count). OURS; Litolff p13 two "ff" (letter pixels 1-2 px past the box, a beam 14 px, a stem 3+ sp); NOT CONFIRMED on a second plate.
LETTER_PAST_BOX_SPACES = 0.25
STEM_RUNS_ON_SPACES = 1.0


def letter_ink_enabled() -> bool:
    """`OMR_DYNAMIC_HOLDS_ITS_LETTERS_BY_INK` (ROADMAP 2.407 r2), default ON (landed 2026-12-10, Sean "Read one Brahms page then land"; unset = ON, 0/false/no/off/empty disables)."""
    return os.environ.get(ENV_LETTER_INK, "1").strip().lower() not in ("0", "", "false", "no", "off")


def _runs(line: np.ndarray) -> List[Tuple[int, int]]:
    if line.size == 0:
        return []
    d = np.diff(np.concatenate(([0], line.astype(np.int8), [0])))
    return list(zip(np.flatnonzero(d == 1).tolist(), np.flatnonzero(d == -1).tolist()))


# ROADMAP 2.407 r3 (same flag): A LETTER IS SPLIT FROM THE BEAM IT TOUCHES, BY INK. Sean 2026-12-10 (2.419): "A beam will always have a unique thickness from a staff line ... beams are unique
# because they have stems attached to them at the edge of its unique thickness, both in the front and behind"; Sean 2026-11-18: join and separate by ink, never by box. A beam is a straight band of
# its own thickness that runs on past the letter; a letter is curved strokes of a letter's width. Where they touch, the beam's band -- carried through the letter at the thickness and slope it
# has where it stands clear -- is the beam's; what stands outside that band is the letter's. NEVER: a beam left unowned because a letter touches it; a letter's hook taken for a beam; a word's
# box deciding whose the touching pixels are. Measured (Litolff pp2/13/16, page render): a beam stands 9-11 px (0.6-0.7 sp) where it is clear of the letters, the band's edges straight to a
# pixel; an "f" or "s" stroke is 3-7 px wide and where it touches, its outline leaves the beam's straight edge as a bump of 2-8 px (the f's top hook) -- under the beam, never inside it.
#: a beam is thicker than a staff line (a line is ~0.25 sp, a beam ~0.5-0.7 sp; two beams fused by the scan at most ~1.4 sp): what a band must measure where it stands clear of the letters
BEAM_MIN_SPACES = 0.35
BEAM_MAX_SPACES = 1.4
#: a beam runs on past the letter's box (to a stem front or back); a row run counts toward a band only where it reaches this far past a side of the box
BEAM_RUNS_ON_SPACES = 0.5
#: the beam is looked for this far to each side of the box (it is measured where it stands clear of the letters) and this far above and below it
BEAM_LOOK_SPACES = 2.0
BEAM_LOOK_UPDOWN_SPACES = 1.0
#: a band read where it stands clear on fewer columns than this (spaces) is not measured: nothing is carried through
BEAM_CLEAR_MIN_SPACES = 0.25
#: a beam is straight: each of its two edges, where it stands clear, lies on a straight line to this many pixels at at least half its clear columns; a slur or a letter's curve does not
BEAM_EDGE_TOL_PX = 1.5
#: the band carried through the letter keeps a pixel of slack each side (the scan's edge noise)
BEAM_EDGE_PX = 1
#: where a beam was split off, the letter's own ink joined to it is the letter's this far past the box (the f's hook under a beam stands up to ~0.6 sp past the OCR box: Litolff 16/1/1/2;
#: 2.392's measured reach for an f's hook, 0.7 sp)
LETTER_REACH_SPACES = 0.7


def _stem_leaves(ink: np.ndarray, x: int, c: float, half: float, sp: float, paper_ink: Optional[np.ndarray] = None) -> bool:
    """At column `x`, ink runs on at least `STEM_RUNS_ON_SPACES` from one edge of a band centred at row `c` (half-thickness `half`, its slack included) while the other edge is paper
    (read on `paper_ink`, the canvas, when given: a staff line touching the beam's other edge is not ink there). PURE."""
    h = ink.shape[0]
    if not (0 <= x < ink.shape[1]):
        return False
    top, bot = int(np.floor(c - half)), int(np.ceil(c + half))
    need = int(round(STEM_RUNS_ON_SPACES * sp))
    col = ink[:, x]
    pcol = col if paper_ink is None else paper_ink[:, x]

    def run_from(y: int, step: int) -> int:
        n, gap, yy = 0, 0, y
        while 0 <= yy < h and gap <= 1:
            if col[yy]:
                n, gap = abs(yy - y) + 1, 0
            else:
                gap += 1
            yy += step
        return n

    def paper(y: int, step: int) -> bool:
        return not any(pcol[yy] for yy in (y + step, y + 2 * step) if 0 <= yy < h)
    return (run_from(top, -1) >= need and paper(bot, 1)) or (run_from(bot, 1) >= need and paper(top, -1))


def beam_bands(ink: np.ndarray, area: Sequence[float], sp: float, canvas: Optional[np.ndarray] = None) -> np.ndarray:
    """The ink of every beam that crosses or touches the box `area` (page px), each carried through the box at the thickness and slope it has where it stands clear of the letters (module
    note above, ROADMAP 2.407 r3): a bool mask the shape of `ink`. A band is the long row runs that reach `BEAM_RUNS_ON_SPACES` past a side of the box, connected; it is measured on its CLEAR
    columns -- one unbroken run of rows, `BEAM_MIN_SPACES`..`BEAM_MAX_SPACES` thick -- outside the box, and inside it where no thicker than that; a band whose clear centre is not straight
    (a slur), that stands clear on too few columns, or that has no stem joined at its edge out past the box (a staff line with a letter on it) is not carried. Inside the band's reach (where
    ink stands on its centre line) the rows between its edges are the beam's. The band is read on `canvas` (staff lines erased) when given -- a sloped beam crossing a line is one run with
    it on the render -- and the beam's ink is taken from the render `ink`. PURE."""
    from scipy import ndimage
    h, w = ink.shape
    out = np.zeros(ink.shape, dtype=bool)
    if not sp:
        return out
    x0, y0, x1, y1 = (int(round(float(v))) for v in area)
    E, V = int(round(BEAM_LOOK_SPACES * sp)), int(round(BEAM_LOOK_UPDOWN_SPACES * sp))
    wx0, wx1, wy0, wy1 = max(0, x0 - E), min(w, x1 + E), max(0, y0 - V), min(h, y1 + V)
    if wx1 - wx0 < 3 or wy1 - wy0 < 3:
        return out
    cv = ink if canvas is None or canvas.shape != ink.shape else np.asarray(canvas, dtype=bool)
    sub = cv[wy0:wy1, wx0:wx1]
    rsub = ink[wy0:wy1, wx0:wx1]
    bx0, bx1 = x0 - wx0, x1 - wx0
    on = int(round(BEAM_RUNS_ON_SPACES * sp))
    run_min = max(2, int(round(0.6 * sp)))
    longr = np.zeros(sub.shape, dtype=bool)
    for yy in range(sub.shape[0]):
        for a, b in _runs(sub[yy]):
            if b - a >= run_min:
                longr[yy, a:b] = True
    if not longr.any():
        return out
    lab, n = ndimage.label(longr, structure=np.ones((3, 3), dtype=bool))
    tmin, tmax = BEAM_MIN_SPACES * sp, BEAM_MAX_SPACES * sp
    pad = int(round(LETTER_PAST_BOX_SPACES * sp)) + 1
    for k, sl in enumerate(ndimage.find_objects(lab), start=1):
        if sl is None or sl[1].stop <= bx0 or sl[1].start >= bx1 or not (sl[1].start <= bx0 - on or sl[1].stop >= bx1 + on):
            continue                                      # a band meets the box and runs on past a side of it (a sloped beam's rows are short: the band, not a row, runs on)
        m = lab == k
        cols = np.flatnonzero(m.any(axis=0))
        samples: List[Tuple[int, float, float, bool]] = []
        for xx in cols.tolist():
            ys = np.flatnonzero(m[:, xx])
            top, bot = int(ys[0]), int(ys[-1])
            th = bot - top + 1
            if th != ys.size or not (tmin <= th <= tmax):
                continue                                  # broken, or a line's thickness, or a letter's ink fused under it: not clear here
            outside = xx < bx0 - pad or xx >= bx1 + pad
            samples.append((xx, float(top), float(bot), outside))
        clear_out = [s for s in samples if s[3]]
        if len(clear_out) < max(3, int(round(BEAM_CLEAR_MIN_SPACES * sp))):
            continue
        # each straight edge is fitted on its own, the columns where something else stands against it (a letter under it, a staff line the eraser left on it) set aside as
        # the ones off the line the rest agree on
        xs = np.array([s[0] for s in samples], dtype=float)
        tops = np.array([s[1] for s in samples])
        bots = np.array([s[2] for s in samples])
        outs = np.array([s[3] for s in samples], dtype=bool)
        ft, fb, ok_t, ok_b = _band_edges(xs, tops, bots, outs)
        if ft is None or fb is None:
            continue                                      # not straight where it stands clear: a slur or a letter's curve, not a beam
        T = float(np.median((np.polyval(fb, xs) - np.polyval(ft, xs) + 1)[ok_t & ok_b])) if (ok_t & ok_b).any() else 0.0
        if not (tmin <= T <= tmax):
            continue
        half = (T - 1) / 2.0 + BEAM_EDGE_PX

        def centre(xx: int) -> float:
            return (float(np.polyval(ft, xx)) + float(np.polyval(fb, xx))) / 2.0

        def edges(xx: int) -> Tuple[int, int]:
            return int(np.floor(float(np.polyval(ft, xx)))) - BEAM_EDGE_PX, int(np.ceil(float(np.polyval(fb, xx)))) + BEAM_EDGE_PX

        def inked(xx: int) -> bool:
            c = int(round(centre(xx)))
            return bool(sub[max(0, c - 1):min(sub.shape[0], c + 2), xx].any()) if 0 <= c < sub.shape[0] else False
        seed = int(clear_out[len(clear_out) // 2][0])
        lo_x = seed
        while lo_x - 1 >= 0 and inked(lo_x - 1):
            lo_x -= 1
        hi_x = seed
        while hi_x + 1 < sub.shape[1] and inked(hi_x + 1):
            hi_x += 1
        # a beam has a stem joined at the edge of its thickness, out where it stands clear of the letters: ink running on a full space from one edge of the band while
        # the other edge is paper (a stem crossing a staff line runs on both sides of it; a letter's own stroke stands inside the box)
        if not any(_stem_leaves(ink, wx0 + xx, wy0 + centre(xx), half, sp, paper_ink=cv) for xx in range(lo_x, hi_x + 1) if xx < bx0 - pad or xx >= bx1 + pad):
            continue
        for xx in range(lo_x, hi_x + 1):
            ea, eb = edges(xx)
            ra, rb = max(0, ea), min(sub.shape[0], eb + 1)
            if rb > ra:
                out[wy0 + ra:wy0 + rb, wx0 + xx] |= rsub[ra:rb, xx]
    return out


def _band_edges(xs: np.ndarray, tops: np.ndarray, bots: np.ndarray, outs: np.ndarray):
    """The two straight edges of a band -- parallel, a beam being one thickness along its length (Sean 2026-12-10) -- as `(top fit, bottom fit, top inliers, bottom inliers)`, fits as
    polyfit coefficients or None. Of the pair fitted first where the band stands clear of the box and the pair fitted first on every column, the one more columns agree with: a letter
    fused under one side of the beam spoils the second, a staff line the eraser left along one edge where the beam stands clear can spoil the first (Litolff 2/1/9/5, a sloped beam whose
    top runs into a line). Kept only where at least half the clear columns lie on each edge. PURE."""
    best = (None, None, np.zeros(xs.shape, dtype=bool), np.zeros(xs.shape, dtype=bool))
    if not outs.any():
        return best
    for first in (outs, np.ones(xs.shape, dtype=bool)):
        got = _parallel_edges(xs, tops, bots, first)
        if got[0] is None or got[2][outs].mean() < 0.5 or got[3][outs].mean() < 0.5:
            continue
        if best[0] is None or got[2].sum() + got[3].sum() > best[2].sum() + best[3].sum():
            best = got
    return best


def _parallel_edges(xs: np.ndarray, tops: np.ndarray, bots: np.ndarray, first: np.ndarray):
    """Two parallel straight lines through the top and bottom edge points: fitted first on the columns `first`, then refitted twice on every point within `BEAM_EDGE_TOL_PX` of its own
    line (one slope for both). `(top fit, bottom fit, top inliers, bottom inliers)`. PURE."""
    ok_t = np.asarray(first, dtype=bool).copy()
    ok_b = ok_t.copy()
    ft = fb = None
    for _ in range(3):
        if ok_t.sum() < 2 or ok_b.sum() < 2:
            return None, None, ok_t, ok_b
        xt, yt, xb, yb = xs[ok_t], tops[ok_t], xs[ok_b], bots[ok_b]
        den = float(((xt - xt.mean()) ** 2).sum() + ((xb - xb.mean()) ** 2).sum())
        slope = float(((xt - xt.mean()) * (yt - yt.mean())).sum() + ((xb - xb.mean()) * (yb - yb.mean())).sum()) / den if den > 0 else 0.0
        ft = np.array([slope, float(yt.mean() - slope * xt.mean())])
        fb = np.array([slope, float(yb.mean() - slope * xb.mean())])
        ok_t = np.abs(tops - np.polyval(ft, xs)) <= BEAM_EDGE_TOL_PX
        ok_b = np.abs(bots - np.polyval(fb, xs)) <= BEAM_EDGE_TOL_PX
    return ft, fb, ok_t, ok_b


def letter_ink(ink: np.ndarray, area: Sequence[float], sp: float, canvas: Optional[np.ndarray] = None) -> np.ndarray:
    """The ink of a printed dynamic's letters inside its OCR rectangle `area` (page px; `ink` bool, True = ink): a bool mask the shape of `ink`. A pixel is a letter's where its row run stays inside the box
    (to `LETTER_PAST_BOX_SPACES` past a side) and its column run does not run on `STEM_RUNS_ON_SPACES` past the top or the bottom. r3: first the band of every beam the box meets, carried through
    at its own thickness and slope (`beam_bands`), is the beam's and set aside -- the letter's ink touching it then stands as the letter's own, and a stem is read up to the beam's edge. PURE."""
    return letter_parts(ink, area, sp, canvas=canvas)[0]


def letter_parts(ink: np.ndarray, area: Sequence[float], sp: float, canvas: Optional[np.ndarray] = None,
                 not_letters: Optional[np.ndarray] = None) -> Tuple[np.ndarray, np.ndarray]:
    """`letter_ink` and the stem ink it set aside near the box (column runs that run on a full space past the box's top or bottom, read up to a beam's edge): `(letters, stems)`. PURE.
    r3: `canvas` (bool, the page canvas the page stroke map and the beam reader read: staff lines erased, `page_strokes.Assembly`), when given, is where the letters' rows are read -- a
    letter's stroke crossing a staff line is one run with the line on the render, run on past the box, and was lost to the letter there (Litolff 2/0/5/5: the tops of an "ff" on a line), and
    the beam's band is read there (`beam_bands`); the stems are followed on the render `ink` (the eraser cuts a stem at each line).
    ROADMAP 2.623 round 6, step 2 (`not_letters`, given only under `OMR_SLASH_READ_IN_ORDER_BY_INK`: `slash_in_order.letters_not_through_a_stem`): a dynamic claims its
    letters' strokes and nothing else -- a straight slanted bar running on through a note's stem is no letter's stroke, and its band (that mask: the bar's own INK
    band, read by the slash's shape test) is given back from the letters, last, after every step above. NEVER an f's curve or crossbar: only the bar's band is
    taken, and a bar is only one that crosses a stem on both sides as one straight band (the f's curve and crossbar are not). None = exactly as before."""
    h, w = ink.shape
    x0, y0, x1, y1 = (int(round(float(v))) for v in area)
    x0, y0, x1, y1 = max(0, x0), max(0, y0), min(w, x1), min(h, y1)
    out = np.zeros(ink.shape, dtype=bool)
    if x1 - x0 < 2 or y1 - y0 < 1:
        return out, np.zeros(ink.shape, dtype=bool)
    band = beam_bands(ink, area, sp, canvas=canvas)
    split = bool(band.any())
    ink = ink & ~band
    rows_ink = ink if canvas is None or canvas.shape != ink.shape else (np.asarray(canvas, dtype=bool) & ~band)
    pad = int(round(LETTER_PAST_BOX_SPACES * sp))
    on = int(round(STEM_RUNS_ON_SPACES * sp))
    lo, hi = max(0, x0 - 1 - pad), min(w, x1 + 1 + pad)
    for y in range(y0, y1):
        row = rows_ink[y, lo:hi]
        for a, b in _runs(row):
            if (a == 0 and x0 > 0) or (b == row.size and x1 < w):
                continue                                  # runs on past the box and past the letter's allowance: a beam's or a stroke's, not a letter's
            out[y, lo + a:lo + b] = True
    # a stem crossing the box: a column run that runs on a full space past the top or the bottom of the box is the note's
    R = int(round(LETTER_REACH_SPACES * sp))
    gx0, gx1, gy0, gy1 = max(0, x0 - R), min(w, x1 + R), max(0, y0 - R), min(h, y1 + R)
    stem = np.zeros(ink.shape, dtype=bool)
    for x in range(min(lo, gx0), max(hi, gx1)):
        for ya, yb in _runs(ink[:, x]):
            if yb <= y0 or ya >= y1:
                continue
            if ya <= y0 - on or yb >= y1 + on:
                out[max(ya, y0):min(yb, y1), x] = False
                stem[max(ya, gy0):min(yb, gy1), x] = True
    out &= rows_ink
    if split and out.any():
        # r3: where a beam was split off, the letter's own strokes that stood against it -- the hook of an f under the beam, past the box's edge -- are the letter's: the ink joined to the
        # letter within a letter's reach, never a stem, never a piece that runs on out of that reach
        from scipy import ndimage
        win = rows_ink[gy0:gy1, gx0:gx1] & ~stem[gy0:gy1, gx0:gx1]
        lab, n = ndimage.label(win, structure=np.ones((3, 3), dtype=bool))
        if n:
            border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]])).tolist())
            touch = set(np.unique(lab[out[gy0:gy1, gx0:gx1]]).tolist())
            grow = sorted((touch - border) - {0})
            if grow:
                out[gy0:gy1, gx0:gx1] |= np.isin(lab, grow)
    if not_letters is not None and getattr(not_letters, "shape", None) == out.shape:
        out &= ~np.asarray(not_letters, dtype=bool)               # ROADMAP 2.623 r6 step 2: the bar through a stem is given back (switch on only)
    return out, stem


# ─────────────────────────────────────────────────────────────────────────────
# ROADMAP 2.626 round 2 (switch `OMR_HOLLOW_HEAD_ON_A_DYNAMIC_KEEPS_ITS_RING`, LANDED ON 2026-12-24, default ON; the predicate is
# `adjudicators.notehead_precision.hollow_head_on_a_dynamic_enabled`): A NOTEHEAD THAT TOUCHES A DYNAMIC KEEPS ITS OWN INK -- the dynamic's
# word claim gives it back.
# ─────────────────────────────────────────────────────────────────────────────
#
# STAGED, GATHER. THE CAUSE (lane 2.626 round 1, loss-ledger FINDINGS): `letter_parts` keeps every short row of ink inside the dynamic's box as
# the letter's, so where a head's ink runs into an `f` or `ff` the head's own oval or ring is filed in the claim's `letter_ink_runs`, and the
# ADJUDICATE ink owner then refuses the head as the word's (full-size Litolff p3 Viola bar 94, `claimed_by:page_claim`; p8 Violin bar 268,
# `claimed_by:word`). Round 1 gave the hollow head back at ADJUDICATE; these two never reached it.
#
# THE RULE. Sean 2026-12-02 (`docs/DECISIONS.md`, words touching notes): *"My gut is that it should go to whichever symbol would be harder to
# read without the ink. Since words are pretty easy to read, I think they should give up the ink?"*, and "Yes" to ours: where a dynamic's ink
# runs into a notehead the touching ink is the NOTE's. OURS (the wording): a head's own ink -- for a hollow head the ring closed round paper,
# for a black head the filled oval -- is the note's, and the letters give it up. NEVER ink with neither (a letter's tail or hook boxed as a
# head: no closed hole, no filled oval); NEVER a box holding the bulk of a letter's ink (a `p`'s bowl: 0.4 of the letters' ink, the cut
# `notehead_precision.DYNAMIC_LETTER_BODY_SHARE`); a worn open ring has no closed hole and stays as today; no page size = cannot tell = today.
#
# WHERE EACH VALUE IS READ FROM. The head's kind: the detector's class (the box says what to look for). The SEED: INK -- the largest white
# piece the head's ink closes (it may not reach past the box by more than a pixel), or the ink where a disc this page's head would hold fits
# (`HEAD_OVAL_CORE_OF_PAGE_HEAD` of the page's own black-head height as a radius; an `f`'s stroke is thinner). The head's own ink: the seed
# grown one pixel at a time through ink until it is as wide or as tall as THIS page's own head of that kind (`Q.PAGE_SIZE`, ROADMAP 2.616) --
# the size from the page's own measured heads, never a number tuned on one publisher; the box only says where to look.
# BOTH SIDES (lane 2.626 r2 dry run, every READ dynamic claim on his truth pages, full-size Litolff pp 1-3, 5, 7-9, Brahms pp 1, 4): the closed
# holes of the given-back hollow heads hold 0.09-0.18 of the page's head; every letter piece boxed as a head 0.000. The widest disc in the black
# heads given back has radius 0.55-0.61 sp against a seed of 0.52 (Litolff) / 0.48 (Brahms); the black letter pieces 0.26-0.39. ⚠️ BOTH ARE
# CUTS SET ON OUR TWO PUBLISHERS' PAGES: they may only NARROW (give back less) until a third publisher confirms them.

#: a hollow head's closed hole: at least this share of THIS page's own head of its kind (width x height medians) -- the same floor as ADJUDICATE's
#: `notehead_precision.HOLLOW_RING_HOLE_OF_PAGE_HEAD` (a test holds them equal)
HEAD_RING_HOLE_OF_PAGE_HEAD = 0.05
#: a black head's filled oval: a disc of radius this share of THIS page's own black-head height fits in its ink (an `f`'s stroke: at most 0.42 sp)
HEAD_OVAL_CORE_OF_PAGE_HEAD = 0.40
#: never a box holding this share of the letters' ink (`notehead_precision.DYNAMIC_LETTER_BODY_SHARE`; a test holds them equal)
HEAD_HOLDS_LETTERS_BODY_SHARE = 0.4
#: a head's own ink lies in its own box: never ink of which less than this share stands inside the box (the p's bowl of Sean's 2026-10-09 tile 10,
#: "Not a note - dynamic p": the disc fits in the p's stem-and-bowl join and grows out along the stroke, 0.23 inside the box; the heads given back
#: on his truth pages 0.47-1.00)
HEAD_OWN_INK_IN_ITS_BOX_MIN = 0.4


def head_own_ink(ink: np.ndarray, box: Sequence[float], kind: Optional[str], sp: float, page_head: Optional[Sequence[float]],
                 letters: Optional[np.ndarray] = None) -> Tuple[Optional[np.ndarray], Dict[str, Any]]:
    """ROADMAP 2.626 r2. PURE. The head's OWN ink, as a page-shaped bool mask: its ring closed round paper (`kind` half / whole) or its filled
    oval (`kind` black), grown from that seed through ink to this page's own head size (`page_head` = (width_sp, height_sp) of that kind on this
    page). `ink` bool page (True = ink); `box` the head box (page px), only where to look; `sp` page px per staff space; `letters` the dynamic's
    letter ink, for the never. `(mask, info)`; mask None where the head has no ink of its own of that shape (a letter's tail or hook), where its
    box holds the bulk of the letters' ink, or where it cannot tell (no page size) -- info says why (`why`) and how close it came."""
    from scipy import ndimage
    info: Dict[str, Any] = {}
    if kind not in ("black", "half", "whole") or not page_head or not page_head[0] or not page_head[1] or not sp or sp <= 0:
        info["why"] = "cannot_tell"
        return None, info
    H, W = ink.shape
    hw, hh = float(page_head[0]) * float(sp), float(page_head[1]) * float(sp)
    x0, y0, x1, y1 = (float(v) for v in box)
    g = int(round(0.5 * hh)) + 2
    wx0, wy0 = max(0, int(np.floor(x0)) - g), max(0, int(np.floor(y0)) - g)
    wx1, wy1 = min(W, int(np.ceil(x1)) + g), min(H, int(np.ceil(y1)) + g)
    win = np.asarray(ink[wy0:wy1, wx0:wx1], dtype=bool)
    if win.size == 0 or not win.any():
        info["why"] = "no_ink"
        return None, info
    bx0, by0, bx1, by1 = int(np.floor(x0)) - wx0, int(np.floor(y0)) - wy0, int(np.ceil(x1)) - wx0, int(np.ceil(y1)) - wy0
    if kind in ("half", "whole"):
        holes = ndimage.binary_fill_holes(win) & ~win
        lab, _n = ndimage.label(holes)
        best, area = 0, 0
        for k, sl in enumerate(ndimage.find_objects(lab), start=1):
            if sl is None:
                continue
            ys, xs = sl
            if xs.start >= bx0 - 1 and xs.stop <= bx1 + 1 and ys.start >= by0 - 1 and ys.stop <= by1 + 1:
                a = int((lab[sl] == k).sum())
                if a > area:
                    best, area = k, a
        of_head = area / (hw * hh)
        info.update(hole_px=area, hole_of_page_head=round(of_head, 3), floor=HEAD_RING_HOLE_OF_PAGE_HEAD,
                    margin=round(of_head - HEAD_RING_HOLE_OF_PAGE_HEAD, 3))
        if not best or of_head < HEAD_RING_HOLE_OF_PAGE_HEAD:
            info["why"] = "no_closed_ring"
            return None, info
        seed = lab == best
    else:
        dt = ndimage.distance_transform_edt(win)
        r = HEAD_OVAL_CORE_OF_PAGE_HEAD * hh
        inside = dt[max(0, by0):max(0, by1), max(0, bx0):max(0, bx1)]
        widest = float(inside.max()) if inside.size else 0.0
        info.update(widest_radius_sp=round(widest / float(sp), 3), core_radius_sp=round(r / float(sp), 3), margin=round((widest - r) / float(sp), 3))
        core = dt >= r
        core[:max(0, by0), :] = False
        core[max(0, by1):, :] = False
        core[:, :max(0, bx0)] = False
        core[:, max(0, bx1):] = False
        if not core.any():
            info["why"] = "no_filled_oval"
            return None, info
        lab, n = ndimage.label(core)
        if n > 1:
            sizes = ndimage.sum(core, lab, range(1, n + 1))
            core = lab == (int(np.argmax(sizes)) + 1)
        seed = core
    # the seed grown one pixel ring at a time through ink (and its own hole) until it is as wide or as tall as this page's own head of the kind
    region = seed.copy()
    allowed = win | seed
    st = np.ones((3, 3), dtype=bool)
    for _ in range(int(hh + hw) + 1):
        ys, xs = np.nonzero(region)
        if xs.max() - xs.min() + 1 >= hw or ys.max() - ys.min() + 1 >= hh:
            break
        nxt = ndimage.binary_dilation(region, structure=st) & allowed
        if int(nxt.sum()) == int(region.sum()):
            break
        region = nxt
    out = np.zeros(ink.shape, dtype=bool)
    out[wy0:wy1, wx0:wx1] = region & win
    info["own_px"] = int(out[wy0:wy1, wx0:wx1].sum())
    in_box = int(region[max(0, by0):max(0, by1), max(0, bx0):max(0, bx1)].__and__(win[max(0, by0):max(0, by1), max(0, bx0):max(0, bx1)]).sum())
    info["in_its_box"] = round(in_box / max(1, info["own_px"]), 3)
    if info["in_its_box"] < HEAD_OWN_INK_IN_ITS_BOX_MIN:
        info["why"] = "beside_its_box"
        return None, info
    if letters is not None:
        lt = int(np.asarray(letters, dtype=bool).sum())
        took = int((out & np.asarray(letters, dtype=bool)).sum())
        info.update(letter_px=lt, from_letters_px=took, of_letters=round(took / max(1, lt), 3))
        if lt and took >= HEAD_HOLDS_LETTERS_BODY_SHARE * lt:
            info["why"] = "holds_the_letters_body"
            return None, info
    info["why"] = "own_ink"
    return out, info


def heads_given_back(ink: np.ndarray, letters: np.ndarray, boxes: Sequence[Tuple[Sequence[float], str]], sp: float,
                     page_head_of: Any) -> Tuple[np.ndarray, List[Dict[str, Any]]]:
    """ROADMAP 2.626 r2. PURE. Of the note-mark `boxes` (`(page box, detector class)`), every notehead box the dynamic's `letters` reach into:
    its own ink (`head_own_ink`), the mask to hold out of the letters -- the same as `letter_parts(..., not_letters=)`, applied last -- and one
    entry per head asked (`box`, `class`, `kind`, `given` px, `why` and the measures). `page_head_of(kind)` gives this page's own (width_sp,
    height_sp) of that kind, or None."""
    from . import page_sizes as _ps
    held = np.zeros(letters.shape, dtype=bool)
    asked: List[Dict[str, Any]] = []
    if not letters.any():
        return held, asked
    H, W = letters.shape
    for b, name in boxes:
        if not str(name).startswith("notehead"):
            continue
        x0, y0 = max(0, int(round(float(b[0])))), max(0, int(round(float(b[1]))))
        x1, y1 = min(W, int(round(float(b[2])))), min(H, int(round(float(b[3]))))
        if x1 <= x0 or y1 <= y0 or not letters[y0:y1, x0:x1].any():
            continue
        kind = _ps.kind_of(name)
        m, info = head_own_ink(ink, b, kind, sp, page_head_of(kind) if kind else None, letters=letters)
        given = 0
        if m is not None:
            given = int((m & letters).sum())
            held |= m
        asked.append(dict(box=[round(float(v), 1) for v in b], cls=str(name), kind=kind, given_px=given, **info))
    return held, asked


def spare_marks(mask: np.ndarray, boxes: Sequence[Tuple[Sequence[float], str]], sp: float, stems: Optional[np.ndarray] = None) -> Tuple[np.ndarray, List[List[float]]]:
    """ROADMAP 2.407 r3: the letter ink `mask` less the pieces of it (8-connected, on the letters' OWN ink, after the beams and stems were split off by ink) that are a note mark's -- by INK, the
    box saying only where to look (Sean 2026-11-18): a piece at least half of whose ink lies in a note mark's box (`boxes` = `(page box, detector class)`: a head, flag, rest, accidental, dot or
    ledger) is that mark, standing apart from the letters; a piece a head's box meets and a stem joins (`stems`, the stem ink `letter_parts` split off) is the note's head. A box that merely sits
    on a letter's stroke -- a dot or head box on the hook of an f (Litolff 16/1/2/2; 2.392's cause A) -- takes nothing: the letter is one piece of ink and most of it lies outside. `(kept, boxes
    that took a piece)`. The claim's old cut (`hairpin_reach.word_area_sparing_heads`) spared every RAW ink piece any such box (or a stem's, a beam's) touched; a letter touching a beam is one
    raw piece with the beam, its stems and their heads, so the whole dynamic was nobody's (Litolff 16/1/7/2). PURE."""
    from scipy import ndimage
    from . import hairpin_reach as _hr
    kept = np.asarray(mask, dtype=bool).copy()
    if not kept.any() or not boxes:
        return kept, []
    ys, xs = np.nonzero(kept)
    ax0, ay0, ax1, ay1 = int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1
    hit = [([float(v) for v in b], str(n)) for b, n in boxes if b[0] < ax1 and b[2] > ax0 and b[1] < ay1 and b[3] > ay0]
    if not hit:
        return kept, []
    g = int(round(_hr.HEAD_BOX_GROW_SPACES * float(sp or 0))) + 1
    H, W = kept.shape
    lab, n = ndimage.label(kept, structure=np.ones((3, 3), dtype=bool))
    size = np.bincount(lab.ravel(), minlength=n + 1)
    stem_near = None
    if stems is not None and stems.any():
        stem_near = ndimage.binary_dilation(stems, structure=np.ones((3, 3), dtype=bool))
    drop: set = set()
    took: List[List[float]] = []
    for b, name in hit:
        y0_, y1_ = max(0, int(b[1]) - g), min(H, int(np.ceil(b[3])) + g)
        x0_, x1_ = max(0, int(b[0]) - g), min(W, int(np.ceil(b[2])) + g)
        win = lab[y0_:y1_, x0_:x1_]
        inside = np.bincount(win[kept[y0_:y1_, x0_:x1_]].ravel(), minlength=n + 1)
        mine = False
        for k in np.flatnonzero(inside).tolist():
            if k == 0:
                continue
            if inside[k] >= INSIDE_SHARE_MIN * size[k]:
                drop.add(k)                               # the piece lies in the mark's box: a mark of its own, not a letter
                mine = True
            elif name.startswith("notehead") and stem_near is not None and bool((stem_near[y0_:y1_, x0_:x1_] & (win == k)).any()):
                drop.add(k)                               # a head a stem joins, there in the head's box: the note's, never the letter's (Sean 2026-12-02)
                mine = True
        if mine:
            took.append(b)
    if drop:
        kept &= ~np.isin(lab, sorted(drop))
    return kept, took


def pieces(mask: np.ndarray, sp: float, boxes: Sequence[Sequence[float]] = ()) -> List[Tuple[List[float], np.ndarray]]:
    """ROADMAP 2.407 r3: the letter ink `mask` as one or more claim areas, each with its own ink: the 8-connected pieces' boxes, chained left to right where the gap is at most 0.6 sp and the
    chained box meets none of `boxes` (the note marks left out) -- the old cut's own chaining (`hairpin_reach.word_area_sparing_heads`). `[(area page px, mask), ...]`. PURE."""
    from scipy import ndimage
    if not mask.any():
        return []
    lab, n = ndimage.label(mask, structure=np.ones((3, 3), dtype=bool))
    sl = ndimage.find_objects(lab)
    comps = sorted(([s[1].start, s[0].start, s[1].stop, s[0].stop], k + 1) for k, s in enumerate(sl) if s is not None)
    groups: List[Tuple[List[int], List[int]]] = []
    for r, k in comps:
        if groups:
            g, ks = groups[-1]
            m = [min(g[0], r[0]), min(g[1], r[1]), max(g[2], r[2]), max(g[3], r[3])]
            if not any(b[0] < m[2] and b[2] > m[0] and b[1] < m[3] and b[3] > m[1] for b in boxes) and r[0] - g[2] <= 0.6 * float(sp or 0):
                groups[-1] = (m, ks + [k])
                continue
        groups.append((list(r), [k]))
    return [([float(v) for v in g], np.isin(lab, ks) & mask) for g, ks in groups]


def ink_runs(mask: np.ndarray) -> List[List[int]]:
    """A bool mask as `[y, x_start, x_stop)` row runs (page px), the form a claim saves its ink in (`letter_ink_runs`). PURE."""
    out: List[List[int]] = []
    for y in np.flatnonzero(mask.any(axis=1)).tolist():
        for a, b in _runs(mask[y]):
            out.append([int(y), int(a), int(b)])
    return out
