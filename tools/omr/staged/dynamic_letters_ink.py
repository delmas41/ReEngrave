"""ROADMAP 2.644 -- A DYNAMIC IS SPELLED FROM THE LETTERS ITS OWN INK SHOWS (STAGED; switch `OMR_DYNAMIC_SPELLED_FROM_ITS_LETTERS_INK`, built OFF).

Sean 2026-12-16: *"every fix we try should make sure that boxes are only for identifying and the read must come from the ink itself."*
The first wrong step in a lost dynamic is the detector's letter boxes (Probe CI): the s of sf never boxed (one box over s and f), a letter
boxed two or three times, a twin dropped. Today the spelling is the count of the boxes. This module reads the letters from the dynamic's
OWN ink; the boxes only say where the dynamic is.

THE RULE (ours, not yet put to Sean; the same words in the reason words and the controls):
  * an s is a small letter of three curves left of the f's stem, between the f's x-height and its baseline;
  * each f is one slanted stroke rising to its ascender; each p one stroke down through its descender;
  * read with the staff lines lifted;
  * never a stroke running past the letter's height (a barline, a stem); never ink joined to a head or a stem; never a curve running on
    past the f; never ink inside a word the word reader read (that word's ink is cut out before letters are counted); never an s where an m
    is boxed in the dynamic;
  * three boxes of a letter become two only where the ink shows exactly two strokes and the written spelling already holds that letter;
    never one.

Every size the rule compares against is the page's own: the staff space, the staff line's thickness measured in the ink at the dynamic,
and the height of the page's own clear f and p (a letter boxed alone, its ink measured) -- never the height of the dynamic's own box
(Novello boxes a p as an f; that box's height would let a p's stroke count as an f's).

STAGES. GATHER (`gather_dynamic_letters_ink`, once per page, after the word reader: it needs the read words' boxes) files
`Q.DYNAMIC_LETTERS_INK` on the cell: per run of letter boxes, what the ink shows -- f strokes, p strokes, an s or not, how close each call
came, and which never fired. It decides nothing. ADJUDICATE (`adjudicate_dynamic`, switch ON) compares that with the word it spelled from
the boxes: where they agree nothing changes; where they differ the ink's spelling is written GUESSED (blue) carrying both candidates; where
the ink is silent or a never fired today's answer stands untouched. Nothing here is written plain: the cuts were set on two plates and one
check page (CLAUDE.md section 4, a cut-off is a measurement) -- it narrows until another publisher confirms.
"""
from __future__ import annotations

import os
from typing import Any, Dict, List, Optional, Sequence, Tuple

import numpy as np

SWITCH = "OMR_DYNAMIC_SPELLED_FROM_ITS_LETTERS_INK"


def enabled() -> bool:
    """The 2.644 switch, built OFF (allow-list)."""
    return os.environ.get(SWITCH, "").strip().lower() in ("1", "true", "yes", "on")


#: ink is a pixel darker than this (the probe's and the letter readers' cut on a grey page)
INK_BELOW = 128

# ── the cuts (measured on Sean's nine truth pages, Litolff full size and Brahms; checked on Novello pp 4, 5, 8) ──────────────────────
#: an s is a run of columns each crossed three times; the run, in staff spaces, at least this wide (strict: every crossing an s-sized
#: body of its own). Probe CI round 3: Novello's two printed s read 0.064 and 0.097, so 0.1 -> 0.06.
S_STRICT_MIN_SPACES = 0.06
#: the same with the body test relaxed (any crossing counts); never where an m is boxed in the dynamic
S_LOOSE_MIN_SPACES = 0.15
#: how far left of the f's box the s is looked for, in staff spaces
S_LEFT_SPACES = 1.4
#: an s body is never wider than this (a curve running on past the f), never taller than S_BODY_MAX_H
S_BODY_MAX_W = 1.6
S_BODY_MAX_H = 2.0
#: the s band, as shares of the page's clear-f height below the f's own ink top: x-height ... baseline
S_BAND_TOP = 0.22
S_BAND_BOTTOM = 0.90
#: a letter's stroke: at least this share of the page's clear letter height, in the sheared word
STROKE_LONG = 0.62
#: an f's stroke starts within this share of its height of the word's top (it rises to the ascender)
F_TOP_SHARE = 0.3
#: a p's stroke reaches down to this share of its height (through the descender)
P_BOTTOM_SHARE = 0.85
#: two strokes closer than this (staff spaces) are one stroke
STROKE_GAP_SPACES = 0.35
#: a column whose one stroke covers this share of the s band is a stroke running past the letter (a barline, a stem): never an s
FROM_ABOVE_SHARE = 0.6
#: never an s where one of these letters is boxed in the dynamic (an m: `mf`)
S_NEVER_LETTERS = ("m",)
#: a letter of another word standing left of the f on its own line, within this reach of the f, owns the ink between them (`piu f`:
#: the u of piu is never an s)
S_AFTER_A_LETTER_SPACES = 3.0
#: ... unless blank paper of a word space stands between that letter and the s (a dynamic before it, `sf sf`): the s stands apart
S_WORD_SPACE_SPACES = 0.65
#: a tripled letter is reduced only where the written spelling already holds that letter (Novello p5: a printed pp boxed fffpp)
DUPLICATE_NEEDS_THE_LETTER = True
#: the shears tried to stand a slanted stroke upright
SHEARS = (0.15, 0.25, 0.35, 0.45)
#: a vertical run passing the word's height by more than this (spaces) is a stem or a barline, never a letter
THROUGH_SPACES = 0.5
#: letter boxes of one dynamic: the gap between them at most this (spaces), their centres level within RUN_LEVEL_SPACES
RUN_GAP_SPACES = 1.5
RUN_LEVEL_SPACES = 1.0
#: a clear letter: boxed alone (no other letter box within this many spaces), its box read at least this sure
CLEAR_ALONE_SPACES = 1.0
CLEAR_MIN_SCORE = 0.3
#: a page's clear-letter height is the median of at least this many clear letters; fewer, and the ink is silent about that letter
CLEAR_MIN_N = 2
#: no column of a letter's own ink is this tall (spaces): a taller vertical run is a barline or a stem
LETTER_RUN_MAX_SPACES = 2.2
#: the f's own ink, measured whole, is the page's clear f within these shares of its height; else its top says nothing
F_EXTENT_MIN = 0.8
F_EXTENT_MAX = 1.2
#: ink this close to the f's body (px, a hairline in the scan) is the f's
F_TOUCH_PX = 2
#: a share of a letter box inside a read word's box that makes it the word's
WORD_SHARE = 0.5
WORD_SHARE_S = 0.4


# ─────────────────────────────────────────────────────────────────────────────
# ink helpers (pure)
# ─────────────────────────────────────────────────────────────────────────────


def _runs(col: np.ndarray) -> List[Tuple[int, int]]:
    d = np.diff(np.concatenate([[0], col.astype(np.int8), [0]]))
    st = np.nonzero(d == 1)[0]
    en = np.nonzero(d == -1)[0]
    return list(zip(st.tolist(), en.tolist()))


def line_thickness_at(ink: np.ndarray, line_ys: Sequence[float], x0: float, x1: float) -> Optional[float]:
    """The staff line's thickness measured in the ink near the dynamic: the median vertical run through each line, sampled across
    [x0, x1]. None where no line ink was met. Pure."""
    H, W = ink.shape
    runs: List[int] = []
    for y in line_ys:
        yy = int(round(y))
        if not 0 <= yy < H:
            continue
        for x in range(max(0, int(x0)), min(W, int(x1)), 5):
            if not ink[yy, x]:
                continue
            a = yy
            while a > 0 and ink[a - 1, x]:
                a -= 1
            b = yy
            while b < H - 1 and ink[b + 1, x]:
                b += 1
            if b - a + 1 < 15:
                runs.append(b - a + 1)
    return float(np.median(runs)) if runs else None


def lift_lines(B: np.ndarray, ys: Sequence[float], th: float) -> np.ndarray:
    """The staff lines lifted at their own measured thickness: at each line, a vertical run no thicker than a line is the line; a thicker
    run is a letter's stroke crossing it and is kept. (Probe CE round 2's erase.) Pure."""
    E = B.copy()
    H, W = B.shape
    lim = int(round(1.8 * th + 1))
    for y in ys:
        r0, r1 = int(round(y - th)), int(round(y + th)) + 1
        if r1 <= 0 or r0 >= H:
            continue
        for x in range(W):
            col = B[:, x]
            if not col[max(0, r0):r1].any():
                continue
            yy = min(H - 1, max(0, int(round(y))))
            if not col[yy]:
                c = np.where(col[max(0, r0):r1])[0]
                yy = max(0, r0) + int(c[len(c) // 2])
            t = yy
            while t > 0 and col[t - 1]:
                t -= 1
            u = yy
            while u < H - 1 and col[u + 1]:
                u += 1
            if u - t + 1 <= lim:
                E[t:u + 1, x] = False
    return E


def _overlap_share(a: Sequence[float], b: Sequence[float]) -> float:
    ix = max(0.0, min(a[2], b[2]) - max(a[0], b[0]))
    iy = max(0.0, min(a[3], b[3]) - max(a[1], b[1]))
    return ix * iy / max(1.0, (a[2] - a[0]) * (a[3] - a[1]))


def _letter_ink_extent(ink: np.ndarray, box: Sequence[float], sp: float, lines: Sequence[float], th: float
                       ) -> Optional[Tuple[float, float]]:
    """(top, bottom) page rows of a letter's own ink: the lines lifted, the ink body holding most of the box's ink, measured whole (not
    clipped to the box). None where the box holds no ink. Pure."""
    import cv2
    x0, y0, x1, y1 = box
    X0, X1 = max(0, int(x0 - 0.3 * sp)), min(ink.shape[1], int(x1 + 0.3 * sp))
    Y0, Y1 = max(0, int(y0 - 1.5 * sp)), min(ink.shape[0], int(y1 + 1.5 * sp))
    B = ink[Y0:Y1, X0:X1].copy()
    ly = [y - Y0 for y in lines if Y0 - 2 * th <= y <= Y1 + 2 * th]
    if ly:
        B = lift_lines(B, ly, th)
    # never a stroke running past a letter's height: a barline or a stem through or against the letter is taken out first (a letter's
    # own strokes slant, so no column of a letter is this tall)
    for x in range(B.shape[1]):
        col = B[:, x]
        for s_, e_ in _runs(col):
            if e_ - s_ > LETTER_RUN_MAX_SPACES * sp:
                col[s_:e_] = False
    n, lab, st, _ = cv2.connectedComponentsWithStats(B.astype(np.uint8), connectivity=8)
    if n <= 1:
        return None
    core = lab[max(0, int(y0 - Y0)):int(y1 - Y0), max(0, int(x0 - X0)):int(x1 - X0)]
    cnt = np.bincount(core.ravel(), minlength=n)
    cnt[0] = 0
    if cnt.max() <= 0:
        return None
    k = int(cnt.argmax())
    top, hh = st[k, 1], st[k, 3]
    if hh > 3.5 * sp:                      # joined to a stem or a barline: not a clear letter
        return None
    return float(Y0 + top), float(Y0 + top + hh)


def clear_letter_heights(ink: np.ndarray, letters: Sequence[Dict[str, Any]], lines_of: Any) -> Dict[str, Dict[str, Any]]:
    """The page's own clear f and p: a letter boxed ALONE (no other letter box within a space), read sure, its ink measured whole with
    the lines lifted. Returns {"f": {"height_px", "n"}, "p": {...}} for the letters it could measure. `lines_of(letter)` gives the staff
    line ys and the line thickness near that letter (or (None, None)). Pure."""
    out: Dict[str, Dict[str, Any]] = {}
    for kind in ("f", "p"):
        hs: List[float] = []
        for L in letters:
            if L["letter"] != kind or (L.get("score") or 0.0) < CLEAR_MIN_SCORE:
                continue
            b, sp = L["bbox"], L["sp"]
            alone = True
            for M in letters:
                if M is L:
                    continue
                c = M["bbox"]
                if M["letter"] == kind and _overlap_share(b, c) >= 0.5 and _overlap_share(c, b) >= 0.5:
                    continue                     # the same letter boxed twice on one ink: still this letter, still alone
                if (c[0] < b[2] + CLEAR_ALONE_SPACES * sp and c[2] > b[0] - CLEAR_ALONE_SPACES * sp
                        and c[1] < b[3] + 0.5 * sp and c[3] > b[1] - 0.5 * sp):
                    alone = False
                    break
            if not alone:
                continue
            lines, th = lines_of(L)
            ext = _letter_ink_extent(ink, b, sp, lines or [], th or 3.0)
            if ext is None:
                continue
            hs.append(ext[1] - ext[0])
        if len(hs) >= CLEAR_MIN_N:
            out[kind] = {"height_px": float(np.median(hs)), "n": len(hs), "spread_px": [float(np.percentile(hs, 25)), float(np.percentile(hs, 75))]}
    return out


# ─────────────────────────────────────────────────────────────────────────────
# the reader (pure)
# ─────────────────────────────────────────────────────────────────────────────


def _window(ink: np.ndarray, X0: int, Y0: int, X1: int, Y1: int) -> np.ndarray:
    H, W = ink.shape
    out = np.zeros((max(0, Y1 - Y0), max(0, X1 - X0)), bool)
    a, b = max(0, Y0), min(H, Y1)
    c, d = max(0, X0), min(W, X1)
    if a < b and c < d:
        out[a - Y0:b - Y0, c - X0:d - X0] = ink[a:b, c:d]
    return out


#: the dynamics a read word's own text may hold at one of its ends (`f espr.`, `p dolce`, `cresc. f`): the letters there are the dynamic's
_DYNAMIC_TOKENS = frozenset({"p", "pp", "ppp", "pppp", "f", "ff", "fff", "ffff", "mp", "mf", "sf", "sfz", "fp", "rf", "rfz", "sfp", "fz"})


def _own_letter_boxes(run: Sequence[Dict[str, Any]], word_boxes: Sequence[Sequence[Any]]) -> List[Sequence[float]]:
    """The dynamic's own letter boxes: every box of the run, except one lying inside a read word at a letter of the word's text that is not
    a dynamic token holding that box's letter (the l of `legato` boxed as an f or a p is the word's, never the dynamic's). Where the word's
    text is not known the box stays."""
    keep = []
    for x in run:
        b = x["bbox"]
        own = True
        for wb in word_boxes:
            if len(wb) < 5 or not wb[4] or _overlap_share(b, wb) < WORD_SHARE:
                continue
            text = str(wb[4])
            pc = (wb[2] - wb[0]) / max(1, len(text))
            i = int(((b[0] + b[2]) / 2 - wb[0]) // max(1e-6, pc))
            i = min(max(i, 0), len(text) - 1)
            s0 = text.rfind(" ", 0, i) + 1
            s1 = text.find(" ", i)
            token = text[s0:len(text) if s1 < 0 else s1].strip(".,;:!()").lower()
            if token and (token not in _DYNAMIC_TOKENS or str(x.get("letter") or "") not in token):
                own = False         # the word's letter: a token that is no dynamic, or a dynamic token without this box's letter
                break
        if own:
            keep.append(b)
    return keep


def _cut_words(B: np.ndarray, X0: int, Y0: int, word_boxes: Sequence[Sequence[float]], keep: Sequence[Sequence[float]]) -> int:
    """A read word's ink is that word's and is cut out: every ink body lying mostly inside a read word's box and mostly outside the
    dynamic's own letter boxes (the l of `legato`, the letters of `dolce`). A body the dynamic's boxes hold (its own letters, whose tails
    run past their boxes) is kept. Returns how many pixels were cut. In place."""
    import cv2
    if not word_boxes or not B.any():
        return 0
    def mask(boxes):
        M = np.zeros(B.shape, bool)
        for wb in boxes:
            a, b = int(wb[1] - Y0), int(wb[3] - Y0) + 1
            c, d = int(wb[0] - X0), int(wb[2] - X0) + 1
            M[max(0, a):max(0, b), max(0, c):max(0, d)] = True
        return M
    W, K = mask(word_boxes), mask(keep)
    if not (B & W).any():
        return 0
    n, lab = cv2.connectedComponents(B.astype(np.uint8), connectivity=8)
    tot = np.bincount(lab.ravel(), minlength=n)
    inw = np.bincount(lab[W].ravel(), minlength=n)
    ink_ = np.bincount(lab[K].ravel(), minlength=n)
    cut = [k for k in range(1, n) if inw[k] >= WORD_SHARE * tot[k] and ink_[k] < WORD_SHARE * tot[k]]
    if not cut:
        return 0
    M = np.isin(lab, cut)
    n_cut = int(M.sum())
    B[M] = False
    return n_cut


def count_strokes(ink: np.ndarray, run: Sequence[Dict[str, Any]], kind: str, lines: Sequence[float], th: float,
                  ref_height: float, word_boxes: Sequence[Sequence[float]]) -> Optional[Dict[str, Any]]:
    """How many f (or p) strokes the dynamic's own ink holds. `run` = the dynamic's letter boxes (where to look); `ref_height` = the page's
    own clear letter height of this kind (px). Each f is one slanted stroke rising to its ascender, each p one stroke down through its
    descender; the lines lifted; never a stroke running past the letter's height (removed first); a read word's ink cut out first.
    Returns {"n", "longest_share", "margin"} or None where the ink cannot say (no box of the kind). Pure."""
    K = [x for x in run if x["letter"] == kind]
    if not K:
        return None
    sp = float(K[0]["sp"])
    anc = max(K, key=lambda x: x.get("score") or 0.0)
    ac = (anc["bbox"][1] + anc["bbox"][3]) / 2
    K = [x for x in K if abs((x["bbox"][1] + x["bbox"][3]) / 2 - ac) <= 0.7 * sp]
    W = [x for x in run if abs((x["bbox"][1] + x["bbox"][3]) / 2 - ac) <= 1.6 * sp]
    h = float(ref_height)
    # the word's vertical place: where its letters are boxed says where to look; its height is the page's own letter's
    mid = float(np.median([(x["bbox"][1] + x["bbox"][3]) / 2 for x in K]))
    bt, bb = mid - h / 2, mid + h / 2
    x0 = min(x["bbox"][0] for x in W)
    x1 = max(x["bbox"][2] for x in W)
    X0, X1, Y0, Y1 = int(x0 - 0.3 * sp), int(x1 + 0.3 * sp), int(bt - 2.5 * sp), int(bb + 2.5 * sp)
    B = _window(ink, X0, Y0, X1, Y1)
    ly = [y - Y0 for y in lines if Y0 - 2 * th <= y <= Y1 + 2 * th]
    if ly:
        B = lift_lines(B, ly, th)
    _cut_words(B, X0, Y0, word_boxes, _own_letter_boxes(run, word_boxes))
    # the word's own ink frame: from the topmost to the lowest row its letters' ink reaches inside the boxes (ink, not box)
    a, z = bt - Y0, bb - Y0
    for x in range(B.shape[1]):
        col = B[:, x]
        for s, e in _runs(col):
            if s < a - THROUGH_SPACES * sp or e > z + THROUGH_SPACES * sp:   # never a stroke running past the letter's height
                col[s:e] = False
    need = STROKE_LONG * h
    ys, xs = np.nonzero(B)
    if not len(xs):
        return {"n": 0, "longest_share": 0.0, "margin": -STROKE_LONG}
    best = None
    for k in SHEARS:
        xx = (xs + k * (ys - (a + z) / 2)).round().astype(int)
        xx -= xx.min()
        M = np.zeros((B.shape[0], xx.max() + 1), bool)
        M[ys, xx] = True
        longest = np.zeros(M.shape[1])
        for x in range(M.shape[1]):
            col = M[:, x]
            if not col.any():
                continue
            rr = _runs(col)
            st = np.array([r[0] for r in rr])
            en = np.array([r[1] for r in rr])
            L_ = en - st
            if kind == "f":
                L_ = np.where(st <= a + F_TOP_SHARE * h, L_, 0)
            else:
                L_ = np.where(en >= a + P_BOTTOM_SHARE * h, L_, 0)
            longest[x] = L_.max()
        tall = longest >= need
        groups = 0
        gap = 10 ** 6
        group_best: List[float] = []
        for i, v in enumerate(tall):
            if v:
                if gap > STROKE_GAP_SPACES * sp:
                    groups += 1
                    group_best.append(0.0)
                group_best[-1] = max(group_best[-1], longest[i] / h)
                gap = 0
            else:
                gap += 1
        score = longest.max()
        if best is None or score > best[0]:
            # how close the call came: the weakest counted stroke above the cut, and the strongest column left below it
            below = [longest[i] / h for i in range(len(longest)) if not tall[i]]
            m_in = min(group_best) - need / h if group_best else None
            m_out = need / h - max(below) if below else None
            best = (score, groups, float(score / h), m_in, m_out)
    return {"n": int(best[1]), "longest_share": round(best[2], 3),
            "margin": None if best[3] is None else round(float(best[3]), 3),
            "margin_below": None if best[4] is None else round(float(best[4]), 3)}


def _f_of(run: Sequence[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    """Where to look for the f an s would stand before: of the dynamic's f boxes the narrowest (the box over the f alone, never one
    over s and f). Only a lone f (or fz) is ever given an s (`ink_spelling`), so which f of an ff this is never decides anything."""
    ff = [x for x in run if x["letter"] == "f"]
    if not ff:
        return None
    return min(ff, key=lambda x: (x["bbox"][2] - x["bbox"][0], x["bbox"][0]))


def s_columns(ink: np.ndarray, run: Sequence[Dict[str, Any]], lines: Sequence[float], th: float, f_height: float,
              word_boxes: Sequence[Sequence[float]], strict: bool, trace: Optional[Dict[str, Any]] = None) -> Optional[Dict[str, Any]]:
    """Is there an s at the f's waist? Read by its SHAPE: in the band from the f's x-height to its baseline (shares of the page's clear-f
    height below the f's own ink top), left of the f, the columns where the ink is crossed three times (top curve, spine, bottom curve).
    Never a stroke that runs past the letter's height (a barline, a stem); never ink joined to a head or a stem (strict: each crossing an
    s-sized body of its own, or the f's tail); never a body wider than a curve could be (running on past the f); a read word's ink cut out.
    Returns {"width_spaces"} -- the longest run of s columns -- or None where the f's own ink cannot be found. Pure."""
    import cv2
    f = _f_of(run)
    if f is None:
        return None
    sp = float(f["sp"])
    b = f["bbox"]
    lines = list(lines or [])
    ext = _letter_ink_extent(ink, b, sp, lines, th)
    if ext is None:
        return None
    ftop = ext[0]
    h = float(f_height)
    if not (F_EXTENT_MIN <= (ext[1] - ext[0]) / h <= F_EXTENT_MAX):
        # the f's ink is not the size of the page's own f: joined to a stem or a head, or cut by a line -- never measured from
        return {"width_spaces": None, "silent": "f_ink_not_its_size", "f_extent_share": round((ext[1] - ext[0]) / h, 3)}
    by0, by1 = ftop + S_BAND_TOP * h, ftop + S_BAND_BOTTOM * h
    X0, X1 = int(b[0] - S_LEFT_SPACES * sp), int(b[0] + 0.95 * sp)
    Y0, Y1 = int(by0 - 0.6 * sp), int(by1 + 0.6 * sp)
    WX0 = X0 - int(2 * sp)
    B = _window(ink, WX0, Y0, X1 + int(2 * sp), Y1)
    ly = [y - Y0 for y in lines if Y0 - 2 * th <= y <= Y1 + 2 * th]
    if ly:
        B = lift_lines(B, ly, th)
    _cut_words(B, WX0, Y0, word_boxes, _own_letter_boxes(run, word_boxes))
    off, end = X0 - WX0, X1 - WX0          # the columns asked about, inside the wider window the ink bodies are measured in
    a, z = int(by0 - Y0), int(by1 - Y0)
    # ink another letter box of this dynamic names (an m, a first f) is that letter's, never asked to be an s
    for x in run:
        bb = x["bbox"]
        if bb is b or (abs(bb[0] - b[0]) < 0.5 * sp and abs(bb[1] - b[1]) < 0.5 * sp):
            continue
        if bb[3] < by0 or bb[1] > by1:
            continue
        if x["letter"] == "f" and bb[0] >= b[0] - 0.3 * sp:
            continue
        if (bb[2] - bb[0]) < 1.4 * sp:
            continue
        B[:, max(0, int(bb[0] - WX0)):max(0, int(bb[2] - WX0))] = False
    # the ink bodies are measured whole in the wider window (a body cut by the window's edge is not a body)
    n, lab, st, _ = cv2.connectedComponentsWithStats(B.astype(np.uint8), connectivity=8)
    fx0, fx1 = int(b[0] - WX0 + 0.3 * (b[2] - b[0])), int(b[0] - WX0 + 0.9 * sp)
    sub = lab[max(0, a):max(0, z), max(0, fx0):min(B.shape[1], fx1)]
    cnt = np.bincount(sub.ravel(), minlength=n)
    cnt[0] = 0
    fcomp = int(cnt.argmax()) if cnt.max() > 0 else -1
    # a piece of ink all but touching the f's own body (a hairline gap in the scan: the crossbar's tip, the end of the tail) is the f's
    fpart = np.zeros(n, bool)
    if fcomp > 0:
        near_f = cv2.dilate((lab == fcomp).astype(np.uint8), np.ones((2 * F_TOUCH_PX + 1, 2 * F_TOUCH_PX + 1), np.uint8)) > 0
        for k in np.unique(lab[near_f]):
            if k > 0:
                fpart[k] = True
    ok = np.zeros(n, bool)
    for k in range(1, n):
        top, hh = st[k, 1], st[k, 3]
        ok[k] = ((top >= a - 0.35 * sp) and (top + hh <= z + 0.35 * sp) and hh <= S_BODY_MAX_H * sp
                 and st[k, 2] <= S_BODY_MAX_W * sp)
    best = cur = 0
    best_end = None
    hits = []
    for x in range(off, min(end, B.shape[1])):
        runs = _runs(B[:, x])
        inside = [r for r in runs if r[0] < z and r[1] > a]
        if strict:
            good = []
            for r in inside:
                k = lab[(r[0] + r[1]) // 2, x]
                if (ok[k] and not fpart[k]) or (fpart[k] and r[0] > a + 0.6 * (z - a)):
                    good.append(r)
            if len(good) < len(inside):
                inside = []
        from_above = [r for r in runs if (min(r[1], z) - max(r[0], a)) > FROM_ABOVE_SHARE * (z - a)]
        hit = len(inside) >= 3 and not from_above
        hits.append(hit)
        cur = cur + 1 if hit else 0
        if cur > best:
            best, best_end = cur, x
    # how far the s stands from the f: from the s's last column to the f's own ink at the s's height (its waist, not its tail)
    gap = None
    if best_end is not None and fcomp > 0:
        rows_f = (lab[max(0, a):max(0, int(a + 0.6 * (z - a))), :] == fcomp)
        cols = np.where(rows_f.any(axis=0))[0]
        if cols.size:
            gap = round((int(cols.min()) - best_end) / sp, 3)
    if trace is not None:
        trace.update(B=B[:, off:end], a=a, z=z, hits=hits, origin=(X0, Y0))
    s_start = None if best_end is None else float(WX0 + best_end - best + 1)
    return {"width_spaces": round(best / sp, 3), "gap_to_f_spaces": gap, "s_start_px": s_start}


def _blank_run(ink: np.ndarray, x0: float, x1: float, y0: float, y1: float, lines: Sequence[float], th: Optional[float]) -> int:
    """The widest stretch of columns with no ink between x0 and x1 at the letters' height (staff lines lifted). Pure."""
    X0, X1, Y0, Y1 = int(x0), int(x1), int(y0), int(y1)
    if X1 <= X0 or Y1 <= Y0:
        return 0
    B = _window(ink, X0, Y0, X1, Y1)
    ly = [y - Y0 for y in (lines or ()) if Y0 - 3 <= y <= Y1 + 3]
    if ly and th:
        B = lift_lines(B, ly, th)
    best = cur = 0
    for c in B.any(axis=0):
        cur = 0 if c else cur + 1
        best = max(best, cur)
    return best


def _letter_just_before(run: Sequence[Dict[str, Any]], others: Sequence[Dict[str, Any]]) -> Optional[Sequence[float]]:
    """Another letter (not one of this dynamic's boxes, nor the same ink boxed again) stands on the f's own line, left of the f, within
    `S_AFTER_A_LETTER_SPACES`: returns that letter's box (the box only says a letter is there), else None."""
    f = _f_of(run)
    if f is None:
        return False
    sp = float(f["sp"])
    b = f["bbox"]
    own = [x["bbox"] for x in run]
    for o in others:
        ob = o["bbox"]
        if any(_overlap_share(ob, rb) > 0.0 for rb in own):
            continue                       # this dynamic's ink, boxed again (a twin under the next staff)
        vov = min(ob[3], b[3]) - max(ob[1], b[1])
        if vov < 0.5 * min(ob[3] - ob[1], b[3] - b[1]):
            continue                       # not on the f's line
        if b[0] - S_AFTER_A_LETTER_SPACES * sp <= ob[2] <= b[0] - 0.3 * sp:
            return ob
    return None


def read_dynamic_ink(ink: np.ndarray, run: Sequence[Dict[str, Any]], lines: Sequence[float], th: Optional[float],
                     refs: Dict[str, Dict[str, Any]], word_boxes: Sequence[Sequence[float]],
                     other_letters: Sequence[Dict[str, Any]] = ()) -> Dict[str, Any]:
    """What one dynamic's own ink shows: f strokes, p strokes, an s or not, how close each call came, and the nevers that fired. `run` =
    the dynamic's letter boxes [{"letter", "bbox", "score", "sp"}]; `refs` = `clear_letter_heights`; `word_boxes` = the read words'
    boxes on the page. Pure. Silent parts are None, with the reason in `silent`."""
    out: Dict[str, Any] = {"boxes": "".join(sorted(x["letter"] for x in run)), "silent": []}
    if th is None:
        out["silent"].append("no_line_thickness")
        th = None
    letters = {x["letter"] for x in run}
    for kind in ("f", "p"):
        if kind not in letters:
            out["n_" + kind] = None
            continue
        ref = refs.get(kind)
        if ref is None or th is None:
            out["n_" + kind] = None
            out["silent"].append("no_clear_%s_on_the_page" % kind if ref is None else "no_line_thickness")
            continue
        c = count_strokes(ink, run, kind, lines, th, ref["height_px"], word_boxes)
        out["n_" + kind] = None if c is None else c["n"]
        out["count_" + kind] = c
    # the s
    has_m = bool(letters & set(S_NEVER_LETTERS))
    out["has_m"] = has_m
    f = _f_of(run)
    in_word = False
    if f is not None:
        sp = float(f["sp"])
        b = f["bbox"]
        win = [b[0] - S_LEFT_SPACES * sp, b[1], b[0] + 0.95 * sp, b[3]]
        in_word = any(_overlap_share(win, wb) >= WORD_SHARE_S for wb in word_boxes)
    out["s_in_word"] = in_word
    if f is None or "f" not in refs or th is None:
        out["s_strict"] = out["s_loose"] = None
        out["s_seen"] = None
        if f is not None:
            out["silent"].append("no_clear_f_on_the_page" if "f" not in refs else "no_line_thickness")
    else:
        a = s_columns(ink, run, lines, th, refs["f"]["height_px"], word_boxes, strict=True)
        b2 = s_columns(ink, run, lines, th, refs["f"]["height_px"], word_boxes, strict=False)
        if a is None or b2 is None or a.get("width_spaces") is None:
            out["s_strict"] = out["s_loose"] = out["s_seen"] = None
            out["silent"].append("no_f_ink" if a is None else a.get("silent"))
            if a is not None and a.get("f_extent_share") is not None:
                out["f_extent_share"] = a["f_extent_share"]
        else:
            ws, wl = a["width_spaces"], b2["width_spaces"]
            out["s_strict"], out["s_loose"] = ws, wl
            out["s_gap_strict"], out["s_gap_loose"] = a.get("gap_to_f_spaces"), b2.get("gap_to_f_spaces")
            nevers = []
            if in_word:
                nevers.append("inside_a_read_word")
            if has_m:
                nevers.append("an_m_is_boxed")
            prev = _letter_just_before(run, other_letters)
            if prev is not None:
                # the ink between that letter and the s: run on without a word space, it is one word (`piu f`: the u is never an s)
                fb = f["bbox"]
                s_from = a.get("s_start_px") or b2.get("s_start_px") or (fb[0] - S_LEFT_SPACES * sp)
                yy0 = max(prev[1], fb[1]) + 0.25 * (fb[3] - fb[1])
                yy1 = min(prev[3], fb[3]) - 0.1 * (fb[3] - fb[1])
                gap = _blank_run(ink, prev[2], s_from, yy0, yy1, lines, th) / sp
                out["s_word_space_before"] = round(gap, 3)
                if gap < S_WORD_SPACE_SPACES:
                    nevers.append("run_on_from_another_word")
            out["s_nevers"] = nevers
            seen = (ws >= S_STRICT_MIN_SPACES) or (wl >= S_LOOSE_MIN_SPACES)
            out["s_seen"] = bool(seen and not nevers)
            # how close: the signed margin of the nearer arm
            out["s_margin"] = round(max(ws - S_STRICT_MIN_SPACES, wl - S_LOOSE_MIN_SPACES), 3)
    return out


def ink_spelling(written: str, reading: Dict[str, Any], run: Sequence[Dict[str, Any]],
                 word_boxes: Sequence[Sequence[float]]) -> Tuple[str, List[str]]:
    """The spelling the dynamic's own ink gives, from the spelling the boxes gave (`written`) and the ink reading. Returns (spelling,
    the rules that moved it). Where nothing moved, (written, []).

    * DUPLICATE: the boxes hold three or more of a letter, the ink shows exactly two strokes, and the written spelling already holds that
      letter -> two of it. Never one.
    * TWIN: the written spelling holds one of a letter, two boxes of it stand on the ink and the ink shows two strokes, and no box of it is
      inside a read word -> two of it.
    * S: the ink shows an s left of the f and exactly one f stroke, and the written spelling is f (or fz) with no s -> sf (sfz); or the
      boxes are only f and s and spelled ff (a second f box over the s) or nothing -> sf."""
    final = written or ""
    moved: List[str] = []
    for k in ("f", "p"):
        n = reading.get("n_" + k)
        if n != 2:
            continue
        nb = sum(1 for x in run if x["letter"] == k)
        had = final.count(k)
        if (had >= 1 or not DUPLICATE_NEEDS_THE_LETTER) and had != 2 and (nb >= 3 or had >= 3):
            final = final.replace(k * had, k * 2, 1)
            moved.append("duplicate_%s" % k)
        elif had == 1 and nb >= 2:
            if any(_overlap_share(x["bbox"], wb) >= WORD_SHARE for x in run if x["letter"] == k for wb in word_boxes):
                continue
            final = final.replace(k, k * 2, 1)
            moved.append("twin_%s" % k)
    boxes = {x["letter"] for x in run}
    if reading.get("s_seen") and reading.get("n_f") == 1 and "s" not in final:
        if final in ("f", "fz"):
            final = "s" + final
            moved.append("s_seen")
        elif final in ("", "ff") and boxes <= {"s", "f"}:
            # one f stroke and an s, the boxes only f and s: the second f box was over the s, or the boxes spelled nothing
            final = "sf"
            moved.append("s_seen_one_f")
    return final, moved


# ─────────────────────────────────────────────────────────────────────────────
# GATHER: once per page, after the word reader
# ─────────────────────────────────────────────────────────────────────────────


def letter_runs(letters: Sequence[Dict[str, Any]]) -> List[List[Dict[str, Any]]]:
    """The letter boxes of one cell joined into runs (one dynamic each): side by side within RUN_GAP_SPACES, level within
    RUN_LEVEL_SPACES. Where the dynamic is; nothing is read here. Pure."""
    L = sorted(letters, key=lambda x: (x["bbox"][0], x["key"]))
    runs: List[List[Dict[str, Any]]] = []
    for x in L:
        sp = float(x["sp"])
        cy = (x["bbox"][1] + x["bbox"][3]) / 2
        placed = False
        for r in reversed(runs):
            right = max(y["bbox"][2] for y in r)
            ry = float(np.median([(y["bbox"][1] + y["bbox"][3]) / 2 for y in r]))
            if x["bbox"][0] < right + RUN_GAP_SPACES * sp and abs(cy - ry) <= RUN_LEVEL_SPACES * sp:
                r.append(x)
                placed = True
                break
        if not placed:
            runs.append([x])
    return runs


def file_page(log: Any, page: int, gray: Optional[np.ndarray]) -> Dict[str, int]:
    """File `Q.DYNAMIC_LETTERS_INK` for every run of dynamic letter boxes on the page, from the rows already on the log (the letters,
    the staff lines, the read words) and the page's grey raster. Decides nothing. Returns a small census. Used by GATHER and by a replay
    on a saved record (the same function, the same inputs)."""
    from . import record as R
    from .record import ABSTAIN, Q, READERS
    FRAME_PAGE = "page"
    census = {"runs": 0, "read": 0, "silent": 0}
    psub = R.page(int(page))
    rows = [r for r in log.rows(Q.DYNAMIC_LETTER, psub, scope=R.Scope.SELF_AND_DESCENDANTS)
            if (r.detail or {}).get("bbox_page_px") and (r.detail or {}).get("staff_spacing_px")]
    if not rows:
        return census
    if gray is None:
        for c in sorted({r.subject.at(R.Kind.CELL).to_key() for r in rows}):
            log.abstain(R.Subject.from_key(c), Q.DYNAMIC_LETTERS_INK, reader=READERS.DYNAMIC_LETTERS_INK, frame=FRAME_PAGE,
                        reason=ABSTAIN.READER_UNAVAILABLE, note="no page raster")
        return census
    ink = gray < INK_BELOW
    lines_by_staff: Dict[str, List[float]] = {}
    for r in log.rows(Q.STAFF_LINES, psub, scope=R.Scope.SELF_AND_DESCENDANTS):
        lines_by_staff[r.subject.to_key()] = [float(y) for y in r.value]
    all_lines = sorted(y for ys in lines_by_staff.values() for y in ys)
    word_boxes = []
    for w in log.rows(Q.DIRECTION_WORD, psub, scope=R.Scope.SELF_AND_DESCENDANTS):
        d = w.detail or {}
        if d.get("bbox_page_px") and d.get("category") != "dynamic":
            word_boxes.append([float(v) for v in d["bbox_page_px"]] + [str(w.value or "")])
    letters = []
    for r in rows:
        d = r.detail or {}
        letters.append({"key": r.subject.to_key(), "letter": str(d.get("letter") or ""), "bbox": [float(v) for v in d["bbox_page_px"]],
                        "score": float(r.score or 0.0), "sp": float(d["staff_spacing_px"]), "unread": d.get("how") == "unread",
                        "cell": r.subject.at(R.Kind.CELL).to_key()})

    def lines_near(b: Sequence[float], sp: float) -> List[float]:
        return [y for y in all_lines if b[1] - 3 * sp <= y <= b[3] + 3 * sp]

    th_cache: Dict[Tuple[int, int], Optional[float]] = {}

    def thickness(b: Sequence[float], sp: float) -> Optional[float]:
        key = (int(b[0] // 400), int(b[1] // 400))
        if key not in th_cache:
            near = [y for y in all_lines if b[1] - 8 * sp <= y <= b[3] + 8 * sp]
            th_cache[key] = line_thickness_at(ink, near, b[0] - 400, b[0] + 400)
        return th_cache[key]

    refs = clear_letter_heights(ink, [x for x in letters if not x["unread"]],
                                lambda L: (lines_near(L["bbox"], L["sp"]), thickness(L["bbox"], L["sp"])))
    by_cell: Dict[str, List[Dict[str, Any]]] = {}
    for x in letters:
        by_cell.setdefault(x["cell"], []).append(x)
    for cell_key in sorted(by_cell):
        sub = R.Subject.from_key(cell_key)
        for run in letter_runs(by_cell[cell_key]):
            census["runs"] += 1
            keys = sorted(x["key"] for x in run)
            if any(x["unread"] for x in run):
                census["silent"] += 1
                log.abstain(sub, Q.DYNAMIC_LETTERS_INK, reader=READERS.DYNAMIC_LETTERS_INK, frame=FRAME_PAGE,
                            reason=ABSTAIN.NO_READING, why="unread_letter", letters=keys)
                continue
            b = [min(x["bbox"][0] for x in run), min(x["bbox"][1] for x in run),
                 max(x["bbox"][2] for x in run), max(x["bbox"][3] for x in run)]
            sp = float(run[0]["sp"])
            lines = lines_near(b, sp)
            th = thickness(b, sp)
            in_run = {x["key"] for x in run}
            reading = read_dynamic_ink(ink, run, lines, th, refs, word_boxes,
                                       other_letters=[x for x in letters if x["key"] not in in_run])
            value = {"f": reading.get("n_f"), "p": reading.get("n_p"), "s": reading.get("s_seen")}
            census["read"] += 1
            near_words = [w for w in word_boxes if w[0] < b[2] + 6 * sp and w[2] > b[0] - 6 * sp and w[1] < b[3] + 4 * sp
                          and w[3] > b[1] - 4 * sp]
            log.observe(sub, Q.DYNAMIC_LETTERS_INK, value, reader=READERS.DYNAMIC_LETTERS_INK, frame=FRAME_PAGE,
                        letters=keys, bbox_page_px=b, line_thickness_px=th,
                        letter_boxes=[{"key": x["key"], "letter": x["letter"], "bbox": [round(v, 2) for v in x["bbox"]]} for x in run],
                        word_boxes_near=[[round(v, 2) for v in w[:4]] + list(w[4:]) for w in near_words],
                        reading=dict({k: v for k, v in reading.items() if k not in ("boxes",)},
                                     clear_letters={k: round(v["height_px"], 2) for k, v in refs.items()}),
                        boxes=reading.get("boxes"))
    return census


def gather_dynamic_letters_ink(log: Any, pws: Any) -> None:
    """GATHER, once per page, AFTER the word reader (`gather_direction_words`) and the letter rows (`gather_dynamic_letters`,
    `gather_letter_look`): the read words' boxes are what the 'never inside a read word' cuts out. Switch OFF: nothing is filed."""
    if not enabled():
        return
    page = getattr(pws, "page", None)
    p = page.page_index if hasattr(page, "page_index") else 0
    rgb = getattr(page, "rgb", None)
    gray = None
    if rgb is not None:
        import cv2
        gray = cv2.cvtColor(rgb, cv2.COLOR_BGR2GRAY) if rgb.ndim == 3 else rgb
    file_page(log, p, gray)


# ─────────────────────────────────────────────────────────────────────────────
# ADJUDICATE: the connection
# ─────────────────────────────────────────────────────────────────────────────

#: the rule the guessed word names in the file (`_dynamic_guess`'s `rule`)
GUESS_RULE = "dynamic_spelled_from_its_letters_ink"


#: a letter boxed twice for the ink it shares with a neighbouring staff (the detector's box filed under both staves' cells, the lower one
#: cut at its cell's edge): the same ink when one box lies within the other (Brahms p4 bar 74: [3073,4450,3112,4488] inside
#: [3073,4416,3133,4488]); two letters side by side (an ff) cover each other only in part (Brahms p4 Viola 69: 0.6)
TWIN_SHARE = 0.85


def readings_for_word(ink_rows: Sequence[Any], word_letter_keys: Sequence[str], other_word_keys: Sequence[str]) -> List[Any]:
    """The ink readings that speak about this word: every run that holds at least one box of the word, where each other box of the word
    is either in the run or the same ink boxed again (a same-letter box lying within a run box or holding one, as a letter between
    two staves is boxed under each), and no box of another word of the bar is in the run or on its ink. Empty where none matches (the ink is silent).
    Joining goes by the boxes' own ink places, never by which staff's cell filed them."""
    want = set(word_letter_keys)
    other = set(other_word_keys)
    if not want:
        return []
    box_of: Dict[str, Tuple[str, Sequence[float]]] = {}
    for r in ink_rows:
        for x in (r.detail or {}).get("letter_boxes") or ():
            if x.get("key"):
                box_of[x["key"]] = (x["letter"], x["bbox"])

    def twin(k: str, run_boxes: Sequence[Dict[str, Any]]) -> bool:
        if k not in box_of:
            return False
        lt, bb = box_of[k]
        return any(x["letter"] == lt and max(_overlap_share(bb, x["bbox"]), _overlap_share(x["bbox"], bb)) >= TWIN_SHARE
                   for x in run_boxes)

    out = []
    for r in ink_rows:
        d = r.detail or {}
        have = set(d.get("letters") or ())
        boxes = d.get("letter_boxes") or ()
        if not (want & have) or (have & other):
            continue
        if not all(k in have or twin(k, boxes) for k in want):
            continue
        if any(twin(k, boxes) for k in other):
            continue
        out.append(r)
    return out


def reading_for_word(ink_rows: Sequence[Any], word_letter_keys: Sequence[str], other_word_keys: Sequence[str]) -> Optional[Any]:
    """The one ink reading that speaks about this word (the first of `readings_for_word`), None where the ink is silent."""
    rs = readings_for_word(ink_rows, word_letter_keys, other_word_keys)
    return rs[0] if rs else None


def ink_guess_for_word(ink_rows: Sequence[Any], word: Dict[str, Any], key_of: Dict[str, str], other_keys: Sequence[str]
                       ) -> Optional[Dict[str, Any]]:
    """ADJUDICATE's connection for ONE word of `adjudicate_dynamic`: the ink's spelling where it differs from the boxes' one, as a guess
    carrying both candidates; None where they agree, the ink is silent, or no run of letters is this word's. `key_of` maps a letter row id
    to its glyph key; `other_keys` = the glyph keys of the bar's other words. Pure over the rows."""
    keys = [key_of[i] for i in (word.get("letters") or ()) if i in key_of]
    written = str(word.get("text") or "") if word.get("spelled") else ""
    spelt = []
    for r in readings_for_word(ink_rows, keys, other_keys):
        d = r.detail or {}
        reading = dict(d.get("reading") or {})
        run = [{"letter": x["letter"], "bbox": x["bbox"]} for x in (d.get("letter_boxes") or ())]
        spelt.append((r, reading) + tuple(ink_spelling(written, reading, run, d.get("word_boxes_near") or ())))
    if not spelt or len({x[2] for x in spelt}) != 1:
        return None                       # silent, or the readings of one ink under two staves disagree: today's answer stands
    r, reading, final, moved = spelt[0]
    if not moved or final == written:
        return None
    return {"stage": "ADJUDICATE", "rule": GUESS_RULE, "chosen": {"value": final},
            "candidates": [{"value": final, "support": None, "from": "ink"},
                           {"value": written or None, "support": None, "from": "boxes"}],
            "moved_by": moved, "reading_row": getattr(r, "id", None),
            "ink": {k: reading.get(k) for k in ("n_f", "n_p", "s_strict", "s_loose", "s_margin", "s_nevers", "count_f", "count_p", "silent")},
            "evidence": "the dynamic's own ink: f and p strokes counted, an s read by its shape; the letter boxes only say where it is",
            "why_guessed": "the cuts were set on two plates and one check page: narrowed until another publisher confirms"}
