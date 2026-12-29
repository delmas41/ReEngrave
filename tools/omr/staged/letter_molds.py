"""ROADMAP 2.710 -- LETTER MOLDS: A DYNAMIC OR WORD THE READER WROTE NOTHING FOR IS READ WHOLE FROM ITS OWN INK, IN THIS SCORE'S OWN TYPE
(STAGED GATHER, fill-only; switch `OMR_LETTER_MOLDS_FILL`, ON since landing run 16; on top of ROADMAP 2.707's text-mark claims).

Sean 2026-12-27 (ROADMAP 2.701): *"Every word, whether it is a dynamic or a descriptor of some other kind on the page, will have a font, and it will
all look very similar ... we should be able to separate it cleanly from the other ... replacing it with some form of mold for these letterings"*;
2026-12-27 *"Build it"* (ROADMAP 2.710). North star (2026-10-26): all ink is accounted for one time.

CAUSE (Probe DS rounds 1-4, ledger FINDINGS "PROBE DS (ROADMAP 2.701)"). A printed dynamic or word that no reader boxed, read or claimed leaves its ink
unaccounted for and the bar without the mark: Litolff 6 of 19 lost dynamics and 19 of 20 lost words, Brahms 9 of 12 and 10 of 10, had NOTHING written.
The type of one score is very regular, so the mark can be read from its ink against the score's own clean copies of the same shape -- but only where the
ink is nobody else's: round 3 found a filled head with its stem fits a p mold, and the meter numerals (unclaimed until 2.707) fit p; three quarters of
the shape's ink claimed by no other mark stops them (round 4: nearest false 0.58 Brahms / 0.69 Litolff, lowest real fill 0.76-0.85).

THE RULE, as a musician says it. Where the reader wrote nothing, a dynamic or a word is read whole from its own ink in this score's own type: the
shape is a mold made from this score's own clean copies (the page reader's dynamics and the text reader's words whose ink stands free of all other ink,
sized by the local staff space), and it is accepted only if at least three quarters of its ink is held by no claim on the page (every claim row of the
register, the readers' own letter claims and 2.707's meter and word claims among them).
NEVER: over a reading (a quarter of its ink inside a reading's own place); a second copy of a word in the bar (the same word already read, echoed or
filled on that staff in that bar), or of a dynamic the page reader read there; a shape with fewer than three clean copies; a dot (no dot mold is made,
and a wedge mold only takes ink, it writes nothing); a piece of a larger mark (letter-sized ink no reader holds within a letter's gap beside it on its
line: the f of an mf, the first p of a pp a barline cuts, one f of an ff -- the lane's dry run, 2026-12-27); a part name or a tempo word (as the ink
echo: their staff is not settled by their place, page facts 2026-12-19); a word whose staff cannot be told. Every number in a never that refuses is
ours and may only narrow: `FREE_SHARE_MIN`, `READ_MAX`, `BESIDE_MAX`.

ROUND 3 (2026-12-28): WHAT THE MARK IS IS READ FROM ALL THE PRINTED INK; A CLAIM ONLY SAYS WHETHER IT MAY BE WRITTEN. Rounds 1 and 2 looked for the rest
of a mark in the FREE ink only, so a letter another reader had taken did not exist: Brahms p14 "marc." was fitted onto the "mpre" of "sempre" because
the detector had boxed the "e" as a half note (it stands a letter's gap from the "m"; the "1.1 spaces" of round 2 was the distance to the "s", past the
hidden "e"). So, two nevers on ALL the page ink, whoever holds it:
  * A mark is read whole; a mold that fits only part of a printed mark reads nothing: NEVER where another shape of this score's type (one seen even once
    may refuse, it never writes) explains more of the ink printed there (`_explained_better`: the f of an sf, one p of a pp, "div." on "pizz.", "marc."
    on "sempre", a p on a head with its stem).
  * NEVER a word with another letter of the same word standing beside it: ink as tall as a letter (`LETTER_TALL` of the word) within a letter's gap
    (`BESIDE_GAP`) of the word's own ink, on its line, inside no reading (`letter_beside`). A letter is a letter however long the word is; the share of
    the word's ink rounds 1-2 measured let a long word lose one. DISTANCE ALONE CANNOT TELL A LETTER'S GAP FROM A WORD'S: inside a word 95% of gaps are
    under 0.33-0.45 spaces on both plates, and a word stands 0.1 (after a dynamic) or 0.3 (after a word) spaces from the next.
  * A dynamic whose shape is a word's shape is that word misread, and makes no mold (`misread_dynamics`: Brahms' three "mp" copies are "espr.").
NEVER over a reading includes the detector's note, rest and sign boxes: the ink inside them is held (`gather._lm_held`; a head with its stem fits a p).
A detector letter box the page reader wrote nothing for is NOT a reading: it is the case this rule exists for.

READ OR GUESSED ([4.1], [4.6], [4.7]): GUESSED (blue, carrying its candidate). The three-quarters cut is OURS, measured on two plates (a number tuned on
our plates may only NARROW until another publisher confirms it); a mold match is one witness, the mark's own ink, with nothing in the bar to confirm a
dynamic or a word (the bar sum says nothing about them); and the cost of a wrong fill is a mark the player would obey that is not printed.

INK OR BOX, per value. WHERE to look: every bar of every staff (the cell box only bounds the scan). WHAT the mark is (its spelling or word): ink (the
mold's whole shape against the page ink). Its PLACE (box written on the row): ink (the fitted mold's extent). HOW MUCH is free: ink (the register's
claim rows turned into their own pixels; a box-only claim row holds only the ink inside its rectangle). WHICH STAFF: ink (the fitted shape's centre
against the staff lines: under a staff it is that staff's, in the gap above a staff the staff above's -- a dynamic sits below the staff it belongs to,
Sean 2026-10-08/09 -- and a technique word (`direction_text.ABOVE_STAFF_TERMS`) the staff whose own line runs through its letters, else the staff under
the gap it stands in, r3 `technique_word_staff`). WHICH BAR: the shape's centre x
against the bar's `Q.CELL_BOX` (the bar's box, not the mark's).

CONVENTION ASSUMED: the type of one score repeats its shapes (Sean 2026-12-27); the molds are pooled over the pages of one gather call. WHAT WOULD
FALSIFY IT: a fill Sean reads as no mark, or another mark, on a third publisher; a page read on only a few pages, where the copies of a shape fall
below three. NOT CONFIRMED beyond Litolff full size and Brahms (Breitkopf).

PURE: rasters, rows turned into plain values, and numbers out; no log, no cell, no quantity named. `gather.gather_letter_mold_page` (each page, after
every claim reader) and `gather.gather_letter_mold_fills` (after the page loop) are its stage. OFF: nothing runs, nothing is filed.
"""
from __future__ import annotations

import math
import os
import re
import unicodedata
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Sequence, Tuple

import numpy as np

DERIVED_CHECK = False
ENV = "OMR_LETTER_MOLDS_FILL"
SOURCE = "letter_molds"

#: px per staff space every copy, mold and window is sized to (the page's own space; Probe DS `lib.NORM`)
NORM = 24.0
#: a shape needs this many clean copies in the score before it is a mold (the rule's never)
MIN_COPIES = 3
#: the mold is the mean of at most this many copies (the first, in page order)
MAX_COPIES_IN_MOLD = 60
#: THE CUT (ours, two plates, may only narrow): the share of the shape's ink held by no claim on the page
FREE_SHARE_MIN = 0.75
#: the share of the mold's ink the page has at the place (a word's letter spacing varies a little: WORD_R_SLACK lower)
R_MIN, WORD_R_SLACK = 0.80, 0.05
#: the share of the mold's near surround (a thin ring and its counters) that free ink fills: a blob or another letter fills it
O_MAX = 0.25
#: never over a reading: at most this share of the shape's ink inside a reading's own place
READ_MAX = 0.25
#: never a piece of a larger mark: letter-sized ink no reader holds, within this many spaces beside the fill on its own line (a letter's gap) ...
BESIDE_GAP = 0.6
#: ... more than this share of the fill's own ink means the mold found only part of the mark (the f of an mf, the first p of a pp cut by a
#: barline, one f of an ff). Ours, set on two plates (partial marks 0.18-0.23, real fills at most 0.05): it may only narrow
BESIDE_MAX = 0.10
#: a piece beside it is letter-sized when no taller than this many times the fill's own height (a stem, a beam, a slur is not a letter)
BESIDE_TALL = 1.3
#: r3, a letter beside a word: at least this share of the word's own height (a full stop, a dot, a dash is no letter), at most this many times it (a
#: stem, a barline is none either), and at least LETTER_WIDE spaces of it outside the word (the word's own last letter may overrun the mold a
#: little). Ours, on both plates' read words: it fires on 2 of 204 whole words and on 327 of 408 with their first or last letter cut off (rounds
#: 1-2's share of the ink: 201 of 414)
LETTER_TALL, LETTER_TALLEST, LETTER_WIDE = 0.45, 1.6, 0.3
#: r3, a rival shape speaks only for the same place: it covers this share of the fill's frame, and the page has this share of its ink
RIVAL_COVERS, RIVAL_R_MIN = 0.7, 0.75
#: r3, ... and its own ink is printed there as fully as the fill's own, within this much (a barline beside an sf is not the m of an mf). Ours, over the
#: 11 marks a rival stopped on both plates: the true rivals at most 0.09 worse where they fit best (an f of an sf), the one false one 0.13:
#: one case, so the cut leans to refusing. A weaker rival refuses nothing
RIVAL_WORSE = 0.10
#: r3, the bowl of a p is open: a closed hole of the mold at least BOWL_MIN px (at NORM) that the page fills more than this is a notehead with its
#: stem, never a letter. Ours, five pages of both plates with nothing held: 41 real p and pp at most 0.70 filled, 240 of 242 fits on a boxed
#: notehead over 0.9 (the other two: a hollow half-note head, 0.58 -- the bowl CANNOT tell a hollow head from a p, only
#: the note boxes' hold does -- and a head a pp sits half off, 0.75)
BOWL_MIN, BOWL_FILLED = 50, 0.9
#: r3, a dynamic shape this much like a word's shape is that word misread (ours: Brahms mp / espr. 0.91, pppp / cresc. 0.91; no true pair over 0.76)
MISREAD_AS_DYNAMIC = 0.85
#: r3, a staff line runs THROUGH a word when it lies at least this far (spaces) inside the word's ink: a letter that only touches a line does not stand on it
ON_LINE_MIN = 0.15
#: the scan window: from this many spaces above the top line to this many under the bottom line, the bar's box widened this many spaces
SCAN_ABOVE, SCAN_BELOW, SCAN_SIDE = 2.0, 3.5, 1.0
#: a shape in the gap above a staff is the upper staff's only where the upper staff's bottom line is this near (spaces)
GAP_REACH = 3.5
#: at most this many shapes fitted in one window
MAX_SHAPES = 6
#: a clean copy: a piece of ink is the mark's when this share of it lies in the read box; it stands free when it lies inside the box widened this much
OWN_SHARE, FREE_TOL = 0.5, 0.25
#: frames (rows, cols at NORM) a copy is centred in
DYN_FRAME, WORD_FRAME, SMALL_FRAME = (128, 192), (128, 352), (96, 96)
#: words are cut into tokens at gaps wider than this (spaces)
WORD_GAP = 0.45
#: scales a mold is tried at (a word: a little wider range)
SCALES, WORD_SCALES = (0.92, 1.0, 1.08), (0.88, 0.92, 0.96, 1.0, 1.04, 1.08, 1.12)

#: "a 2" (r3, its own switch): the mold it is read with, and how the marking stands (spaces): over its note or left of it, above the staff's top
#: line (measured up from the note where the note stands above the staff) and below the staff above. Ours, all 28 of Sean's on nine truth pages stand inside it
PLAYERS_ENV, PLAYERS_KEY = "OMR_LETTER_MOLDS_TWO_PLAYERS", "word:a 2"
PLAYERS_ABOVE, PLAYERS_LEFT, PLAYERS_RIGHT, PLAYERS_EDGE = 6.5, 6.0, 3.5, 0.3
#: ... THE CUT (ours, set on the same pages, so what it reads is GUESSED): the share of the shape printed less the share of its near surround filled.
#: On ink no other mark holds: his at least 0.56 (his next one 0.60), the best false one over any head of any staff 0.44
PLAYERS_MIN = 0.50

DYN_RE = re.compile(r"^(s?f+z?p?|p+|m[fp]|f+p|r?fz|sfp)$")


def enabled() -> bool:
    """`OMR_LETTER_MOLDS_FILL` (ROADMAP 2.710), default ON since landing run 16: a deny-list; unset is ON; empty, 0, false, no or off disables."""
    return os.environ.get(ENV, "1").strip().lower() not in ("", "0", "false", "no", "off")


def active() -> bool:
    """Either rule of the lane is ON: the copies and the pages' looks are needed (`gather.gather_letter_mold_page`)."""
    return enabled() or players_enabled()


def players_enabled() -> bool:
    """`OMR_LETTER_MOLDS_TWO_PLAYERS` (ROADMAP 2.710 r3), default ON since landing run 16: a deny-list (empty, 0, false, no, off). Its own switch: "a 2" can be dropped
    alone, and is read with `OMR_LETTER_MOLDS_FILL` OFF or ON."""
    return os.environ.get(PLAYERS_ENV, "1").strip().lower() not in ("", "0", "false", "no", "off")


# ─────────────────────────────────────────────────────────────────────────────
# the copies and the molds
# ─────────────────────────────────────────────────────────────────────────────

def space_at(staves: Dict[Tuple[int, int], Sequence[float]], y: float) -> float:
    """The staff space of the staff nearest this height (the page's own lines, LOCAL)."""
    best = None
    for v in staves.values():
        d = 0.0 if v[0] <= y <= v[-1] else min(abs(y - v[0]), abs(y - v[-1]))
        if best is None or d < best[0]:
            best = (d, (v[-1] - v[0]) / 4.0)
    return best[1] if best else 30.0


def _clean_pieces(ink: np.ndarray, box: Sequence[float], sp: float, tol: float = FREE_TOL) -> Dict[str, Any]:
    """The ink pieces a read box holds, and whether they stand FREE: every piece with most of its ink in the box lies wholly inside the box widened by
    `tol` spaces, and no other piece runs into the box (touching other ink, staff lines included). Values from ink; the box only says where to look."""
    import cv2
    H, W = ink.shape
    m = int(round(sp))
    x0, y0, x1, y1 = [int(round(v)) for v in box[:4]]
    X0, Y0, X1, Y1 = max(0, x0 - m), max(0, y0 - m), min(W, x1 + m), min(H, y1 + m)
    sub = ink[Y0:Y1, X0:X1].astype(np.uint8)
    n, lab, stats, _c = cv2.connectedComponentsWithStats(sub, connectivity=8)
    bx0, by0, bx1, by1 = x0 - X0, y0 - Y0, x1 - X0, y1 - Y0
    t = int(round(tol * sp))
    mp = max(4, int(0.004 * sp * sp))
    inner = np.zeros(lab.shape, bool)
    inner[max(0, by0):max(0, by1), max(0, bx0):max(0, bx1)] = True
    cin = np.bincount(lab[inner], minlength=stats.shape[0])
    own, free = [], True
    for c in range(1, stats.shape[0]):
        if cin[c] < mp:
            continue
        x, y, w, h, a = stats[c]
        inside = x >= bx0 - t and y >= by0 - t and x + w <= bx1 + t and y + h <= by1 + t
        if cin[c] >= OWN_SHARE * a:
            own.append(c)
            if not inside:
                free = False
        elif cin[c] >= max(mp, 0.05 * a) or cin[c] >= 0.015 * (bx1 - bx0) * (by1 - by0):
            free = False
    return dict(origin=(X0, Y0), lab=lab, stats=stats, own=own, free=free)


def _normalize(mask: np.ndarray, sp: float) -> np.ndarray:
    import cv2
    s = NORM / sp
    h, w = mask.shape
    return cv2.resize(mask.astype(np.float32), (max(1, int(round(w * s))), max(1, int(round(h * s)))), interpolation=cv2.INTER_AREA)


def _frame(img: np.ndarray, H: int, W: int) -> Optional[np.ndarray]:
    import cv2
    ys, xs = np.nonzero(img > 0.3)
    if len(xs) == 0 or img.shape[0] > H - 4 or img.shape[1] > W - 4:
        return None
    cy = (img * np.arange(img.shape[0])[:, None]).sum() / img.sum()
    cx = (img * np.arange(img.shape[1])[None, :]).sum() / img.sum()
    return cv2.warpAffine(img, np.float32([[1, 0, W / 2 - cx], [0, 1, H / 2 - cy]]), (W, H), flags=cv2.INTER_LINEAR, borderValue=0)


def word_token(t: str) -> str:
    """A word reading's token as a mold key: accents dropped (ù kept), the full stop and spaces dropped."""
    t = t.strip()
    keep_u = "ù" in t
    t = "".join(c for c in unicodedata.normalize("NFD", t) if unicodedata.category(c) != "Mn")
    if keep_u:
        t = t.replace("u", "ù")
    return t.rstrip(".").replace(" ", "")


def fold(t: str) -> str:
    """Lower case, accents, stops, apostrophes and spaces dropped (comparing a filled word with one already in the bar)."""
    t = "".join(c for c in unicodedata.normalize("NFD", str(t)) if unicodedata.category(c) != "Mn").lower()
    return re.sub(r"[\s.'’]", "", t)


def clean_copies(ink: np.ndarray, staves: Dict[Tuple[int, int], Sequence[float]], reads: Sequence[Dict[str, Any]], page: int) -> Dict[str, List[Tuple[np.ndarray, Tuple[int, List[int]]]]]:
    """This page's clean copies of each shape. `reads` = `{kind, text, bbox}`: kind `dyn` (a dynamic the page reader read: its spelling), `words` (a word
    the text reader read: cut at its wide gaps into one copy per token, only where the gaps give as many groups as tokens), `wedge` (a detector wedge box:
    a mold that only takes ink). A copy is kept only where its ink stands FREE. -> `{key: [(frame float16, (page, ink box, the reading's own token)), ...]}`."""
    out: Dict[str, List[Tuple[np.ndarray, Tuple[int, List[int]]]]] = {}
    for rd in reads:
        bb = [float(v) for v in rd["bbox"][:4]]
        sp = space_at(staves, (bb[1] + bb[3]) / 2)
        r = _clean_pieces(ink, bb, sp)
        if not r["free"]:
            continue
        stats = r["stats"]
        X0, Y0 = r["origin"]
        own = [c for c in r["own"] if stats[c][4] >= max(3, int(0.003 * sp * sp))]
        if not own:
            continue
        if rd["kind"] in ("dyn", "wedge"):
            groups = [(("dyn:" + rd["text"]) if rd["kind"] == "dyn" else "wedge", own, rd["text"])]
        else:
            toks = str(rd["text"]).split()
            if re.sub(r"[\s.]", "", str(rd["text"]).lower()) == "a2":
                groups = [("word:a 2", own, "a 2")]
            else:
                own.sort(key=lambda c: stats[c][0])
                gs: List[List[int]] = []
                for c in own:
                    if gs and stats[c][0] - max(stats[k][0] + stats[k][2] for k in gs[-1]) < WORD_GAP * sp:
                        gs[-1].append(c)
                    else:
                        gs.append([c])
                if len(gs) != len(toks):
                    continue
                keys = []
                for t in toks:
                    nt = word_token(t)
                    keys.append(("dyn:" + nt.lower()) if DYN_RE.match(nt.lower()) and len(nt) <= 3 else "word:" + nt)
                groups = list(zip(keys, gs, toks))
        for k, col, raw in groups:
            m = np.isin(r["lab"], col)
            ys, xs = np.nonzero(m)
            m = m[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
            H, W = DYN_FRAME if k.startswith("dyn:") else (SMALL_FRAME if k == "wedge" else WORD_FRAME)
            c = _frame(_normalize(m, sp), H, W)
            if c is not None:
                out.setdefault(k, []).append((c.astype(np.float16), (int(page), [int(xs.min() + X0), int(ys.min() + Y0), int(xs.max() + X0 + 1), int(ys.max() + Y0 + 1)], str(raw))))
    return out


def _align(img: np.ndarray, ref: np.ndarray, r: int = 4) -> Tuple[np.ndarray, float]:
    best = (-1e9, img)
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            sh = np.roll(np.roll(img, dy, 0), dx, 1)
            s = (sh * ref).sum() / (np.sqrt((sh * sh).sum() * (ref * ref).sum()) + 1e-9)
            if s > best[0]:
                best = (s, sh)
    return best[1], float(best[0])


def _likeness(a: np.ndarray, b: np.ndarray) -> float:
    """How alike two shapes are: their best normalized correlation over every shift."""
    H, W = a.shape[0] + b.shape[0], a.shape[1] + b.shape[1]
    r = np.fft.irfft2(np.fft.rfft2(a, (H, W)) * np.conj(np.fft.rfft2(b, (H, W))), s=(H, W)).max()
    return float(r / (np.sqrt((a * a).sum() * (b * b).sum()) + 1e-9))


def misread_dynamics(shapes: Dict[str, np.ndarray], copies: Dict[str, List[Tuple[np.ndarray, Any]]]) -> Dict[str, str]:
    """r3: the dynamic shapes that are a word misread: `{dynamic key: word key}` where a word's shape with more copies in this score looks the same
    (`MISREAD_AS_DYNAMIC`). Brahms' three "mp" copies are three "espr." the page reader read as mp; a mold of them would write mp on an "espr."."""
    out: Dict[str, str] = {}
    for d in sorted(k for k in shapes if k.startswith("dyn:")):
        for w in sorted(k for k in shapes if k.startswith("word:")):
            if len(copies[w]) > len(copies[d]) and _likeness(shapes[d], shapes[w]) >= MISREAD_AS_DYNAMIC:
                out[d] = w
                break
    return out


def build_shapes(copies: Dict[str, List[Tuple[np.ndarray, Any]]]) -> Dict[str, np.ndarray]:
    """r3: every shape of this score's type, one seen even once among them: what may REFUSE a fill (`_explained_better`). Never a dot or a wedge, never
    a word misread as a dynamic."""
    shapes = _mean_shapes(copies, 1)
    shapes.pop("wedge", None)
    for k in misread_dynamics(shapes, copies):
        shapes.pop(k)
    return shapes


def build_molds(copies: Dict[str, List[Tuple[np.ndarray, Any]]]) -> Dict[str, np.ndarray]:
    """What may WRITE: a mold per shape with at least `MIN_COPIES` clean copies. Never a dot, never a word misread as a dynamic (r3)."""
    bad = misread_dynamics(_mean_shapes({k: v for k, v in copies.items() if k != "wedge"}, 1), copies)
    return {k: m for k, m in _mean_shapes(copies, MIN_COPIES).items() if k not in bad}


def _mean_shapes(copies: Dict[str, List[Tuple[np.ndarray, Any]]], at_least: int) -> Dict[str, np.ndarray]:
    """The mean of each shape's first `MAX_COPIES_IN_MOLD` copies, aligned once to the mean, for shapes with at least this many copies. Never a dot."""
    molds: Dict[str, np.ndarray] = {}
    for k in sorted(copies):
        if k == "dot" or len(copies[k]) < at_least:
            continue
        cs = [c.astype(np.float32) for c, _ in copies[k][:MAX_COPIES_IN_MOLD]]
        m = np.mean(cs, axis=0)
        m = np.mean([_align(c, m)[0] for c in cs], axis=0)
        molds[k] = m
    return molds


def spelling_of(copies: Dict[str, List[Tuple[np.ndarray, Any]]], key: str) -> str:
    """The spelling a fill of mold `key` is written in: the token its copies were read as most often (`cresc.` for the mold `word:cresc`); ties by
    the token itself. The reading's own text, never made up."""
    import collections
    toks = collections.Counter(str(m[2]) for _c, m in copies.get(key, ()) if len(m) > 2)
    if not toks:
        return key.split(":", 1)[-1]
    return max(toks, key=lambda t: (toks[t], t))


# ─────────────────────────────────────────────────────────────────────────────
# the matcher (Probe DS `matcher.parts` + `matcher2.find`, rank `net`)
# ─────────────────────────────────────────────────────────────────────────────

def _parts(mold: np.ndarray) -> Tuple[np.ndarray, np.ndarray, float, float]:
    """The mold's ink (cropped, 6 px margin), its near surround (a thin ring round the ink and its enclosed counters), and their sums."""
    import cv2
    K3 = np.ones((3, 3), np.uint8)
    M = (mold > 0.5).astype(np.uint8)
    ys, xs = np.nonzero(M)
    M = M[max(0, ys.min() - 6):ys.max() + 7, max(0, xs.min() - 6):xs.max() + 7]
    d1 = cv2.dilate(M, K3, iterations=1)
    d3 = cv2.dilate(M, K3, iterations=3)
    ring = (d3 > 0) & (d1 == 0)
    bg = (d1 == 0).astype(np.uint8)
    h, w = bg.shape
    ff = bg.copy()
    cv2.floodFill(ff, np.zeros((h + 2, w + 2), np.uint8), (0, 0), 2)
    sur = (ring | (ff == 1)).astype(np.float32)
    return M.astype(np.float32), sur, float(M.sum()), max(1.0, float(sur.sum()))


def _at_places(F: np.ndarray, T: np.ndarray, norm: float, where: np.ndarray, dense: int = 96) -> np.ndarray:
    """`matchTemplate(F, T, TM_CCORR) / norm`, computed only at the places `where` marks (zero elsewhere): the same numbers, without the whole map
    when few places are asked (more than `dense`: the whole map)."""
    import cv2
    ys, xs = np.nonzero(where)
    if len(ys) > dense:
        return cv2.matchTemplate(F, T, cv2.TM_CCORR) / norm
    out = np.zeros(where.shape, np.float32)
    h, w = T.shape
    for y, x in zip(ys.tolist(), xs.tolist()):
        out[y, x] = float((F[y:y + h, x:x + w] * T).sum()) / norm
    return out


def find(P: np.ndarray, Q: np.ndarray, molds: Dict[str, np.ndarray], *, u0: float = FREE_SHARE_MIN, max_shapes: int = MAX_SHAPES,
         parts_cache: Optional[Dict[Tuple[str, float], Any]] = None) -> List[Dict[str, Any]]:
    """Fit the molds to one window, greedily. `P` = the page ink (float 0/1, NORM px a space); `Q` = the ink another mark holds or a reading's place
    holds (float 0/1). At a place: R = the share of the mold's ink the page has there; O = the share of its near surround free ink fills; U = the share
    of its ink the page has there that NO claim holds (the rule's cut, `u0`). The best fit (R * ink * U less the free ink its frame leaves unexplained)
    is taken first; its ink then counts as held for the next; the same ink is never two shapes. -> fits, left to right."""
    import cv2
    Q = Q.copy()
    kept: List[Dict[str, Any]] = []
    cache = parts_cache if parts_cache is not None else {}
    Rs: Dict[Tuple[str, float], Any] = {}                 # R reads the page ink only: one map per mold and size for the whole window
    for _ in range(max_shapes):
        best = None
        F = P * (1 - Q)
        free = float(F.sum())
        I = cv2.integral(F, sdepth=cv2.CV_64F)              # the free ink under every rectangle: U * ink can never exceed it (exact bound)
        boxes: Dict[Tuple[int, int], Any] = {}
        for k, mold in molds.items():
            wk = k.startswith("word:")
            for s in (WORD_SCALES if wk else SCALES):
                key = (k, s)
                if key not in cache:
                    m = mold if s == 1.0 else cv2.resize(mold, None, fx=s, fy=s, interpolation=cv2.INTER_LINEAR)
                    M, sur, nm, ns = _parts(m)
                    Md = cv2.dilate(M.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(np.float32)
                    cache[key] = (M, sur, nm, ns, 1 - Md)
                M, sur, nm, ns, notM = cache[key]
                if M.shape[0] > P.shape[0] or M.shape[1] > P.shape[1] or free < u0 * nm:
                    continue                                 # the window has too little free ink for this shape anywhere (exact: U <= free / ink)
                h2, w2 = M.shape
                if (h2, w2) not in boxes:
                    boxes[(h2, w2)] = I[h2:, w2:] - I[:-h2, w2:] - I[h2:, :-w2] + I[:-h2, :-w2]
                cand = boxes[(h2, w2)] >= u0 * nm - 1e-6
                if not cand.any():
                    continue                                 # nowhere is there enough free ink under the shape
                if key not in Rs:                            # R at every place that can pass (the free ink only shrinks as shapes are taken)
                    Rs[key] = _at_places(P, M, nm, cand)
                R = Rs[key]
                ok = cand & (R >= (R_MIN - WORD_R_SLACK if wk else R_MIN))
                if not ok.any():
                    continue
                O, U = _at_places(F, sur, ns, ok), _at_places(F, M, nm, ok)
                ok &= (O <= O_MAX) & (U >= u0)
                if kept and ok.any():
                    h2, w2 = M.shape
                    py, px = np.mgrid[0:R.shape[0], 0:R.shape[1]]
                    for e in kept:
                        ix = np.clip(np.minimum(px + w2, e["x"] + e["w"]) - np.maximum(px, e["x"]), 0, None)
                        iy = np.clip(np.minimum(py + h2, e["y"] + e["h"]) - np.maximum(py, e["y"]), 0, None)
                        ok &= (ix * iy) <= 0.3 * min(h2 * w2, e["h"] * e["w"])
                if not ok.any():
                    continue
                N = _at_places(F, notM, 1.0, ok)
                sc = np.where(ok, R * nm * U - N, -1e9)
                j = np.unravel_index(int(np.argmax(sc)), sc.shape)
                if sc[j] > -1e8 and (best is None or sc[j] > best["score"]):
                    h, w = M.shape
                    best = dict(key=k, scale=s, x=int(j[1]), y=int(j[0]), w=w, h=h, R=float(R[j]), O=float(O[j]), U=float(U[j]), score=float(sc[j]), M=M)
        if best is None:
            break
        kept.append(best)
        Mm = cv2.dilate((best["M"] > 0).astype(np.uint8), np.ones((3, 3), np.uint8)).astype(np.float32)
        sl = Q[best["y"]:best["y"] + best["h"], best["x"]:best["x"] + best["w"]]
        np.maximum(sl, Mm, out=sl)
    kept.sort(key=lambda d: d["x"])
    return kept


# ─────────────────────────────────────────────────────────────────────────────
# the page: what is held, and the fills
# ─────────────────────────────────────────────────────────────────────────────

def bare_staff_line_ink(ink: np.ndarray, staves: Dict[Tuple[int, int], Sequence[float]], x_spans: Dict[Tuple[int, int], Tuple[int, int]],
                        thick: Dict[Tuple[int, int], float]) -> np.ndarray:
    """The staff lines' own ink: in each staff's x span, the ink of a line's band in every column where the ink does not run on above or below the
    band (a letter crossing the line keeps its ink there). Read from the ink; the line heights are the page's `Q.STAFF_LINES`."""
    H, W = ink.shape
    out = np.zeros(ink.shape, bool)
    for k, lines in staves.items():
        if k not in x_spans:
            continue
        x0, x1 = max(0, int(x_spans[k][0])), min(W, int(x_spans[k][1]))
        h = int(math.ceil(thick.get(k, 3.0) / 2.0 + 1.5))
        for ly in lines:
            y = int(round(ly))
            a, b = y - h, y + h + 1
            if a - 1 < 0 or b + 1 > H or x1 <= x0:
                continue
            band = ink[a:b, x0:x1]
            bare = ~ink[a - 1, x0:x1] & ~ink[b, x0:x1]
            out[a:b, x0:x1] |= band & bare[None, :]
    return out


def stroke_pixels(ink: np.ndarray, boxes: Dict[int, List[int]], want: Sequence[int]) -> Tuple[np.ndarray, np.ndarray]:
    """`(ys, xs)` of the ink a page stroke holds, from the page's `Q.PAGE_STROKE` boxes: each dark pixel of a wanted stroke's box that no smaller
    stroke's box holds (a head inside an arc's box is the head's). The page map itself is gone by the time a saved record is re-read; this is the
    bounding-box approximation `claim_readout.stroke_ids_on_ink` uses for the same rows."""
    if not want or not boxes:
        return np.zeros(0, np.int64), np.zeros(0, np.int64)
    H, W = ink.shape
    keys = np.array(sorted(boxes), dtype=np.int64)
    B = np.array([boxes[k] for k in keys], dtype=np.int64)
    area = (B[:, 2] - B[:, 0]) * (B[:, 3] - B[:, 1])
    ys_all, xs_all = [], []
    for i in want:
        if i not in boxes:
            continue
        x0, y0, x1, y1 = max(0, boxes[i][0]), max(0, boxes[i][1]), min(W, boxes[i][2]), min(H, boxes[i][3])
        if x1 <= x0 or y1 <= y0:
            continue
        sub = ink[y0:y1, x0:x1].copy()
        a_i = (boxes[i][2] - boxes[i][0]) * (boxes[i][3] - boxes[i][1])
        hit = (B[:, 0] < x1) & (B[:, 2] > x0) & (B[:, 1] < y1) & (B[:, 3] > y0) & ((area < a_i) | ((area == a_i) & (keys < i)))
        for j in np.nonzero(hit)[0]:
            bx0, by0, bx1, by1 = B[j]
            sub[max(0, by0 - y0):max(0, by1 - y0), max(0, bx0 - x0):max(0, bx1 - x0)] = False
        ys, xs = np.nonzero(sub)
        ys_all.append(ys + y0)
        xs_all.append(xs + x0)
    if not ys_all:
        return np.zeros(0, np.int64), np.zeros(0, np.int64)
    return np.concatenate(ys_all), np.concatenate(xs_all)


def _norm_window(a: np.ndarray, sp: float, pad: int = 60) -> np.ndarray:
    import cv2
    o = _normalize(a, sp)
    return cv2.copyMakeBorder((o > 0.4).astype(np.float32), pad, pad, pad, pad, cv2.BORDER_CONSTANT, value=0)


def _cell_at(cells: Dict[Tuple[int, int, int], Sequence[float]], sy: int, st: int, x: float) -> Optional[int]:
    for (a, b, c), cb in cells.items():
        if a == sy and b == st and cb[0] <= x < cb[2]:
            return c
    return None


def is_above_staff_word(text: str) -> bool:
    """A technique word printed ABOVE the staff it governs (`direction_text.ABOVE_STAFF_TERMS`: pizz., arco, sord., divisi, unis.)."""
    from ..direction_text import ABOVE_STAFF_TERMS
    return fold(text) in {fold(t) for t in ABOVE_STAFF_TERMS}


def word_category(text: str) -> Optional[str]:
    """The lexicon's category of a mold word (`direction_lexicon.lookup`), None where the lexicon does not name it."""
    from ..direction_lexicon import lookup
    try:
        hit = lookup(text)
    except Exception:
        return None
    return getattr(hit, "category", None) if hit is not None else None


def beside_share(ink: np.ndarray, held: np.ndarray, readm: np.ndarray, box: Sequence[float], sp: float) -> float:
    """The letter-sized ink no reader holds that stands within a letter's gap (`BESIDE_GAP` spaces) left or right of a fill on its own line, as a
    share of the fill's own free ink: each piece of free ink reaching into that gap counts where it is letter-sized (no taller than `BESIDE_TALL`
    times the fill, inside the fill's line give or take a quarter of its height, at most three spaces wide). Ink, never a box. Pure."""
    import cv2
    H, W = ink.shape
    x0, y0, x1, y1 = [int(round(v)) for v in box]
    h = max(1, y1 - y0)
    g = max(1, int(round(BESIDE_GAP * sp)))
    m = int(3 * sp)
    X0, Y0, X1, Y1 = max(0, x0 - g - m), max(0, y0 - m), min(W, x1 + g + m), min(H, y1 + m)
    if X1 <= X0 or Y1 <= Y0:
        return 0.0
    free = (ink[Y0:Y1, X0:X1] & ~held[Y0:Y1, X0:X1] & ~readm[Y0:Y1, X0:X1]).astype(np.uint8)
    _n, lab, stats, _c = cv2.connectedComponentsWithStats(free, 8)
    own = int(free[max(0, y0 - Y0):y1 - Y0, max(0, x0 - X0):x1 - X0].sum())
    tot = 0
    for a_, b_ in ((x0 - g, x0), (x1, x1 + g)):
        sl = lab[max(0, y0 - Y0):max(0, y1 - Y0), max(0, a_ - X0):max(0, b_ - X0)]
        for i in set(np.unique(sl).tolist()) - {0}:
            _cx, cy, cw, ch, _ca = stats[i]
            top, bot = cy + Y0, cy + ch + Y0
            if ch <= BESIDE_TALL * h and top >= y0 - 0.25 * h and bot <= y1 + 0.25 * h and cw <= 3 * sp:
                tot += int((sl == i).sum())
    return tot / max(1, own)


def letter_beside(letters: np.ndarray, readm: np.ndarray, box: Sequence[float], sp: float) -> Optional[Dict[str, Any]]:
    """r3: another letter of the same word standing beside a fitted word, or None: a piece of page ink (`letters`: the page ink without the bare staff
    lines, WHOEVER holds it) as tall as a letter (`LETTER_TALL`..`LETTER_TALLEST` of the word's height) that reaches into a letter's gap (`BESIDE_GAP`
    spaces) left or right of the word's own ink `box`, on its line, and lies in no reading's place (a read word beside it is another word). Ink. Pure."""
    import cv2
    H, W = letters.shape
    x0, y0, x1, y1 = [int(round(v)) for v in box]
    h, g, m = max(1, y1 - y0), max(1, int(round(BESIDE_GAP * sp))), int(3 * sp)
    X0, Y0, X1, Y1 = max(0, x0 - g - m), max(0, y0 - m), min(W, x1 + g + m), min(H, y1 + m)
    if X1 <= X0 or Y1 <= Y0:
        return None
    _n, lab, stats, _c = cv2.connectedComponentsWithStats(letters[Y0:Y1, X0:X1].astype(np.uint8), 8)
    best = None
    for side, a, b in (("left", x0 - g, x0), ("right", x1, x1 + g)):
        sl = lab[max(0, y0 - Y0):max(0, y1 - Y0), max(0, a - X0):max(0, b - X0)]
        for i in sorted(set(np.unique(sl).tolist()) - {0}):
            x, y, w, hh, area = [int(v) for v in stats[i]]
            on_line = min(y + Y0 + hh, y1) - max(y + Y0, y0)
            out = (x0 - (x + X0)) if side == "left" else (x + X0 + w - x1)     # how much of the piece stands outside the word: its own last letter may
            if not (LETTER_TALL * h <= hh <= LETTER_TALLEST * h and LETTER_WIDE * sp <= out and w <= 3 * sp and on_line >= 0.75 * hh):   # overrun the mold
                continue
            piece = lab[y:y + hh, x:x + w] == i
            if (piece & readm[Y0 + y:Y0 + y + hh, X0 + x:X0 + x + w]).sum() > 0.5 * area:
                continue
            if best is None or hh > best["tall"] * h:
                best = dict(side=side, box=[x + X0, y + Y0, x + w + X0, y + hh + Y0], tall=round(hh / h, 2))
    return best


def _explained_better(ink: np.ndarray, letters: np.ndarray, f: Dict[str, Any], mold: np.ndarray, shapes: Dict[str, np.ndarray],
                      cache: Dict[Tuple[str, float], Any]) -> Optional[Dict[str, Any]]:
    """r3: the shape that explains more of the ink printed at a fill's place than the fill's own mold does, or None. All the page ink counts, whoever
    holds it: what a mark is does not depend on who claimed a piece of it. A shape explains the ink its own strokes cover less the ink its frame leaves
    over (`letters`: without the bare staff lines). Another spelling of the same word is no rival. Ink; the fill's box only says where. Pure."""
    import cv2
    sp, b = f["sp"], f["box"]
    X0, Y0 = max(0, int(b[0] - 5 * sp)), max(0, int(b[1] - 3 * sp))
    sl = (slice(Y0, int(b[3] + 3 * sp)), slice(X0, int(b[2] + 5 * sp)))
    P, L = ((_normalize(a[sl], sp) > 0.4).astype(np.float32) for a in (ink, letters))

    def fit(key: str, m: np.ndarray, s: float) -> Optional[Tuple[np.ndarray, np.ndarray, Tuple[int, int]]]:
        if (key, s) not in cache:
            M, _sur, nm, _ns = _parts(m if s == 1.0 else cv2.resize(m, None, fx=s, fy=s, interpolation=cv2.INTER_LINEAR))
            cache[(key, s)] = (M, nm, 1 - cv2.dilate(M.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(np.float32))
        M, nm, notM = cache[(key, s)]
        if M.shape[0] > P.shape[0] or M.shape[1] > P.shape[1]:
            return None
        R = cv2.matchTemplate(P, M, cv2.TM_CCORR) / nm
        return R, R * nm - cv2.matchTemplate(L, notM, cv2.TM_CCORR), M.shape
    own = fit(f["key"], mold, f["scale"])
    if own is None:
        return None
    R, net, (h, w) = own
    own_R = f["R"]
    y, x = int(round((b[1] - Y0) * NORM / sp)), int(round((b[0] - X0) * NORM / sp))
    a, c = min(max(0, y - 3), net.shape[0] - 1), min(max(0, x - 3), net.shape[1] - 1)
    near = net[a:y + 4, c:x + 4]
    j = np.unravel_index(int(np.argmax(near)), near.shape)
    y, x, mine = a + int(j[0]), c + int(j[1]), float(near[j])
    best = None
    for key in sorted(shapes):
        if fold(key.split(":", 1)[1]) == fold(f["key"].split(":", 1)[1]):
            continue
        for s in SCALES:
            r = fit(key, shapes[key], s)
            if r is None:
                continue
            R, net, (h2, w2) = r
            py, px = np.mgrid[0:R.shape[0], 0:R.shape[1]]
            over = np.clip(np.minimum(px + w2, x + w) - np.maximum(px, x), 0, None) * np.clip(np.minimum(py + h2, y + h) - np.maximum(py, y), 0, None)
            ok = (over >= RIVAL_COVERS * h * w) & (R >= max(RIVAL_R_MIN, own_R - RIVAL_WORSE)) & (net > mine)
            if ok.any():
                v = float(net[ok].max())
                if best is None or v > best["explains"]:
                    best = dict(shape=key, explains=round(v), mine=round(mine))
    return best


def bowl_filled(ink: np.ndarray, f: Dict[str, Any], mold: np.ndarray) -> Optional[float]:
    """r3: how much of the mold's closed holes the page's ink fills at a fill's place (0 open .. 1 solid), or None for a shape with no bowl to look
    into. A p's bowl is open on every copy; a solid one is a notehead. All the page ink counts, staff lines too. Ink; the box only says where. Pure."""
    import cv2
    sp, b = f["sp"], f["box"]
    M = _parts(mold if f["scale"] == 1.0 else cv2.resize(mold, None, fx=f["scale"], fy=f["scale"], interpolation=cv2.INTER_LINEAR))[0]
    out = np.pad((M < 0.5).astype(np.uint8), 1, constant_values=1)
    cv2.floodFill(out, None, (0, 0), 0)
    hole = out[1:-1, 1:-1].astype(np.float32)
    if hole.sum() < BOWL_MIN:
        return None
    X0, Y0 = max(0, int(b[0] - 2 * sp)), max(0, int(b[1] - 2 * sp))
    P = (_normalize(ink[Y0:int(b[3] + 2 * sp), X0:int(b[2] + 2 * sp)], sp) > 0.4).astype(np.float32)
    if M.shape[0] > P.shape[0] or M.shape[1] > P.shape[1]:
        return None
    fit = cv2.matchTemplate(P, M, cv2.TM_CCORR)
    y, x = int(round((b[1] - Y0) * NORM / sp)), int(round((b[0] - X0) * NORM / sp))
    a, c = min(max(0, y - 3), fit.shape[0] - 1), min(max(0, x - 3), fit.shape[1] - 1)
    near = fit[a:y + 4, c:x + 4]
    j = np.unravel_index(int(np.argmax(near)), near.shape)
    y, x = a + int(j[0]), c + int(j[1])
    return float((P[y:y + M.shape[0], x:x + M.shape[1]] * hole).sum() / hole.sum())


def line_at(ink: np.ndarray, y: float, x0: float, x1: float, sp: float) -> float:
    """A staff line's own height beside a mark: the middle of the fullest rows within a third of a space of the page's line, over the three spaces on
    either side of the mark (its LOCAL place, never the staff-wide value); the page's line where no ink is found there."""
    H, W = ink.shape
    r, m = max(1, int(round(sp / 3.0))), int(3 * sp)
    a, b = max(0, int(round(y)) - r), min(H, int(round(y)) + r + 1)
    side = np.concatenate([ink[a:b, max(0, int(x0) - m):max(0, int(x0))], ink[a:b, min(W, int(x1)):min(W, int(x1) + m)]], axis=1)
    if side.size == 0:
        return float(y)
    full = side.mean(axis=1)
    if full.max() < 0.5:
        return float(y)
    return a + float(np.nonzero(full >= 0.9 * full.max())[0].mean())


def technique_word_staff(ink: np.ndarray, box: Sequence[float], sp: float, system: int, staves: Dict[Tuple[int, int], Sequence[float]]) -> Tuple[int, str]:
    """r3: the staff of a technique word (arco, pizz., ...), and why. `box` = the word's own fitted INK.

    As a musician says it: a word printed ON a staff -- one of its lines runs through the letters -- is that staff's; a word in the gap between two
    staves is the lower staff's. NEVER the staff below for a word that stands on the staff above's own line: that word is in no gap.
    The gap half is Sean's (2026-10-08, *"It belongs to the staff below"*; page facts "Words and marks between staves").
    The on-the-line half: CONVENTION ASSUMED: an engraver who has no room under a staff's notes sets the word on the staff's own bottom line, one who has
    none above it on its top line (Brahms p25 bar 478: "arco" on the Viola's bottom line over the Viola's own `p`; Brahms p1 bar 15: three arcos, each on
    its staff's top line). WHAT WOULD FALSIFY IT: a technique word with a staff's line through its letters that Sean gives to another staff. NOT CONFIRMED.
    A letter that only touches a line does not stand on it (`ON_LINE_MIN`): the 63 technique words read on both plates keep their staff."""
    members = sorted(st for (a, st) in staves if a == system)
    x0, y0, x1, y1 = box
    inside = []
    for st in members:
        for y in staves[(system, st)]:
            if y0 - sp <= y <= y1 + sp:
                ly = line_at(ink, float(y), x0, x1, sp)
                deep = min(ly - y0, y1 - ly) / sp
                if deep >= ON_LINE_MIN:
                    inside.append((deep, st))
    if inside:
        return max(inside)[1], "on_the_staffs_own_line"
    cy = (y0 + y1) / 2.0
    for st in members:
        v = staves[(system, st)]
        if v[0] <= cy <= v[-1]:
            return st, "inside_the_staff"
        if cy < v[0]:
            return st, "in_the_gap_above_the_staff"
    return members[-1], "under_the_last_staff"


def page_fills(ink: np.ndarray, held: np.ndarray, readm: np.ndarray, staves: Dict[Tuple[int, int], Sequence[float]],
               cells: Dict[Tuple[int, int, int], Sequence[float]], molds: Dict[str, np.ndarray], *, shapes: Optional[Dict[str, np.ndarray]] = None,
               u0: float = FREE_SHARE_MIN) -> List[Dict[str, Any]]:
    """Every shape the molds fit on one page, in every bar of every staff, with its owner staff and bar (module doc). `ink` = page ink; `held` = ink
    a claim row holds; `readm` = ink inside a reading's own place (a dynamic the page reader read, a word the text reader read). One ink, one fill: a
    place found from two staves' windows is kept once (its owner's). A fill dropped by a never carries `stop` and its why. `shapes` = every shape that may refuse a fill (`build_shapes`; the
    molds themselves where none is given). Pure."""
    H, W = ink.shape
    shapes = shapes if shapes is not None else {k: m for k, m in molds.items() if k != "wedge"}
    spans: Dict[Tuple[int, int], Tuple[int, int]] = {}
    for (sy, stf, _ce), cb in cells.items():
        a_, b_ = spans.get((sy, stf), (10 ** 9, -1))
        spans[(sy, stf)] = (min(a_, int(cb[0])), max(b_, int(math.ceil(cb[2]))))
    letters = ink & ~bare_staff_line_ink(ink, staves, spans, {})         # all the page ink but the bare staff lines, whoever holds it (r3)
    whole: Dict[Tuple[str, float], Any] = {}
    fills: List[Dict[str, Any]] = []
    cache: Dict[Tuple[str, float], Any] = {}
    for (sy, stf, ce), cb in sorted(cells.items()):
        lines = staves.get((sy, stf))
        if not lines:
            continue
        sp = (lines[-1] - lines[0]) / 4.0
        if sp <= 0:
            continue
        x0, y0 = int(max(0, cb[0] - SCAN_SIDE * sp)), int(max(0, lines[0] - SCAN_ABOVE * sp))
        x1, y1 = int(min(W, cb[2] + SCAN_SIDE * sp)), int(min(H, lines[-1] + SCAN_BELOW * sp))
        if x1 <= x0 or y1 <= y0:
            continue
        P = _norm_window(ink[y0:y1, x0:x1], sp)
        Qr = _norm_window(readm[y0:y1, x0:x1], sp)
        Q = np.maximum(_norm_window(held[y0:y1, x0:x1], sp), Qr) * P
        s_ = sp / NORM
        for h in find(P, Q, molds, u0=u0, parts_cache=cache):
            if h["key"] == "wedge":
                continue                                     # a wedge mold only takes ink: it writes nothing
            Mk = h["M"] > 0.5
            sl = (slice(h["y"], h["y"] + h["h"]), slice(h["x"], h["x"] + h["w"]))
            win = P[sl] > 0.5
            own = int((Mk & win).sum())
            inread = float((Mk & win & (Qr[sl] > 0.5)).sum()) / max(1, own)
            bx = [x0 + (h["x"] - 60) * s_, y0 + (h["y"] - 60) * s_, x0 + (h["x"] - 60 + h["w"]) * s_, y0 + (h["y"] - 60 + h["h"]) * s_]
            cx, cy = (bx[0] + bx[2]) / 2, (bx[1] + bx[3]) / 2
            kind = "dynamic" if h["key"].startswith("dyn:") else "word"
            text = h["key"].split(":", 1)[1]
            f = dict(key=h["key"], kind=kind, text=text, box=[round(v, 1) for v in bx], R=round(h["R"], 3), O=round(h["O"], 3), U=round(h["U"], 3),
                     inread=round(inread, 3), scale=h["scale"], sp=round(sp, 3), system=sy, scan_staff=stf, scan_cell=ce, margin=round(h["U"] - u0, 3))
            if not (cb[0] <= cx < cb[2]):
                continue                                     # found again from the bar its centre is in
            if inread > READ_MAX:
                f["stop"] = "over_a_reading"
            # the word's or dynamic's own fitted INK (the frame above carries the mold's margin)
            ys, xs = np.nonzero(Mk & win)
            tight = [x0 + (h["x"] - 60 + xs.min()) * s_, y0 + (h["y"] - 60 + ys.min()) * s_, x0 + (h["x"] - 59 + xs.max()) * s_, y0 + (h["y"] - 59 + ys.max()) * s_]
            f["ink_box"] = [round(v, 1) for v in tight]
            if kind == "word":
                near = letter_beside(letters, readm, tight, sp)
                f["beside"] = near["tall"] if near else 0.0
                if near:
                    f.setdefault("stop", "part_of_a_larger_mark")
            else:
                f["beside"] = round(beside_share(ink, held, readm, bx, sp), 3)
                if f["beside"] > BESIDE_MAX:
                    f.setdefault("stop", "part_of_a_larger_mark")
            if "stop" not in f and kind == "dynamic":
                full = bowl_filled(ink, f, molds[h["key"]])
                if full is not None and full > BOWL_FILLED:
                    f["stop"] = "its_bowl_is_solid_a_notehead"
            if "stop" not in f:
                rival = _explained_better(ink, letters, f, molds[h["key"]], shapes, whole)
                if rival is not None:
                    f["stop"], f["rival"] = "another_shape_explains_more_of_the_ink", rival
            if kind == "word" and is_above_staff_word(text):
                owner, f["why_staff"] = technique_word_staff(ink, tight, sp, sy, staves)
            else:
                up = staves.get((sy, stf - 1))
                owner = stf if (cy >= lines[0] or not up or cy - up[-1] > GAP_REACH * sp) else stf - 1
            f["staff"] = owner
            f["cell"] = _cell_at(cells, sy, owner, cx)
            if f["cell"] is None:
                f.setdefault("stop", "no_bar_of_its_staff_at_its_place")
            if kind == "word":
                cat = word_category(text)
                f["category"] = cat
                if cat in ("part", "tempo"):
                    f.setdefault("stop", "part_name_or_tempo_word")
            fills.append(f)
    keep: List[Dict[str, Any]] = []
    for f in sorted(fills, key=lambda f: (f["staff"] != f["scan_staff"], "stop" in f, -f["R"])):
        b = f["box"]
        if any(k["system"] == f["system"] and min(b[2], k["box"][2]) - max(b[0], k["box"][0]) > 0.5 * (b[2] - b[0])
               and min(b[3], k["box"][3]) - max(b[1], k["box"][1]) > 0.5 * (b[3] - b[1]) for k in keep):
            continue
        keep.append(f)
    return sorted(keep, key=lambda f: (f["system"], f["staff"], f["box"][0]))


def boxes_spell(letters: Sequence[Tuple[Sequence[float], str]]) -> str:
    """What the detector's letter boxes on a fill's ink spell, left to right: one letter per place (a box another crop of the same ink drew again --
    overlapping a kept box by half -- counts once). `letters` = [(box, letter)]; a box naming no letter spells nothing. Pure."""
    kept: List[Tuple[List[float], str]] = []
    for bb, ch in sorted(letters, key=lambda t: t[0][0]):
        if not ch:
            continue
        b = [float(v) for v in bb]
        same = [k for k in kept if min(b[2], k[0][2]) - max(b[0], k[0][0]) > 0.5 * min(b[2] - b[0], k[0][2] - k[0][0])
                and min(b[3], k[0][3]) - max(b[1], k[0][1]) > 0.5 * min(b[3] - b[1], k[0][3] - k[0][1])]
        if same:
            if same[0][1] != ch:
                return "?"                                   # two crops name the same ink differently: the boxes do not spell it
            continue
        kept.append((b, ch))
    return "".join(ch for _b, ch in kept)


def apply_bar_nevers(fills: List[Dict[str, Any]], words_in_bar: Dict[Tuple[int, int, int], List[str]],
                     dynamics_in_bar: Dict[Tuple[int, int, int], List[str]]) -> List[Dict[str, Any]]:
    """The bar's nevers: never a second copy of a word in the bar (one already read, echoed or filled on that staff in that bar), never a second copy
    of a dynamic the page reader read in that bar. `words_in_bar` / `dynamics_in_bar`: `{(system, staff, cell): [text, ...]}`. Marks `stop`. Pure."""
    seen: Dict[Tuple[int, int, int], List[str]] = {k: [fold(t) for t in v] for k, v in words_in_bar.items()}
    for f in fills:
        if "stop" in f:
            continue
        k = (f["system"], f["staff"], f["cell"])
        if f["kind"] == "word":
            if fold(f["text"]) in seen.get(k, []):
                f["stop"] = "second_copy_of_a_word_in_the_bar"
            else:
                seen.setdefault(k, []).append(fold(f["text"]))
        elif f["text"] in (dynamics_in_bar.get(k) or ()):
            f["stop"] = "second_copy_of_a_dynamic_read_in_the_bar"
    return fills


# ─────────────────────────────────────────────────────────────────────────────
# the state carried across the pages of one gather call
# ─────────────────────────────────────────────────────────────────────────────

@dataclass
class PageLook:
    """What one page leaves for the fill after the page loop: its ink and held ink (packed bits), the reading places, staves, bars and readings."""
    page: int
    shape: Tuple[int, int]
    ink_bits: np.ndarray
    held_bits: np.ndarray
    read_bits: np.ndarray
    staves: Dict[Tuple[int, int], List[float]]
    cells: Dict[Tuple[int, int, int], List[float]]
    words_in_bar: Dict[Tuple[int, int, int], List[str]]
    dynamics_in_bar: Dict[Tuple[int, int, int], List[str]]
    #: r3, only with `players_enabled`: the held ink an "a 2" must not take (`gather._lm_held(signs=False)`), and the page's note heads
    #: and rests (`gather._lm_heads`)
    marks_bits: Optional[np.ndarray] = None
    heads: List[Dict[str, Any]] = field(default_factory=list)
    rests: List[Dict[str, Any]] = field(default_factory=list)

    def unpack(self, which: str) -> np.ndarray:
        a = getattr(self, which + "_bits")
        return np.unpackbits(a, count=self.shape[0] * self.shape[1]).reshape(self.shape).astype(bool)


@dataclass
class LetterMoldState:
    """The copies of every page of the gather call and each page's look, pooled until the page loop ends (memory only)."""
    copies: Dict[str, List[Tuple[np.ndarray, Any]]] = field(default_factory=dict)
    pages: List[PageLook] = field(default_factory=list)

    def add(self, copies: Dict[str, List[Tuple[np.ndarray, Any]]], look: Optional[PageLook]) -> None:
        for k, v in copies.items():
            self.copies.setdefault(k, []).extend(v)
        if look is not None:
            self.pages.append(look)


def pack(a: np.ndarray) -> np.ndarray:
    return np.packbits(a.astype(bool).ravel())


# ─────────────────────────────────────────────────────────────────────────────
# "a 2": over a note of a staff two players share (r3, its own rule and switch)
# ─────────────────────────────────────────────────────────────────────────────

def player_marks(ink: np.ndarray, held: np.ndarray, readm: np.ndarray, staves: Dict[Tuple[int, int], Sequence[float]], mold: np.ndarray,
                 heads: Sequence[Dict[str, Any]], *, cut: float = PLAYERS_MIN, u0: float = FREE_SHARE_MIN) -> List[Dict[str, Any]]:
    """Where this score's own "a 2" is printed over a note, whoever reads it (Sean 2026-12-28: yes to adding "a 2" to this lane).

    THE RULE, as a musician says it (OURS): over a lone note on a staff two players share, where nothing else says why there is one note, look for
    "a 2". It stands over the note or just left of it, above its own staff and below the staff above. This function answers only what the INK can: is the
    marking printed there, and is its ink free. Whether the staff is shared, the note alone, the other player resting, a marking already in force: the
    names and rests are decided later, so `adjudicators/text._letter_mold_players` asks them [6.6].
    NEVER: ink a dynamic, a number, any other word or a note has claimed (three quarters of the ink found is held by none of them, at most a quarter in
    a reading's place; the detector's accidental boxes and the key signature's rectangle do NOT hide it: the detector boxes the "2" as a double sharp);
    inside a staff; where the shape is not printed (`cut`). `heads`: `{key, system, staff, cell, x, y}`, page px. One fit per printed marking,
    on the note it stands over. Every fit at `cut` or better comes back, a refused one with its `stop`. Ink. Pure.
    CONVENTION ASSUMED: a player marking stands ABOVE the staff it belongs to. WHAT WOULD FALSIFY IT: an "a 2" Sean gives to the staff above it. NOT
    CONFIRMED by him in words (his 29 on nine pages all stand so)."""
    import cv2
    by_staff: Dict[Tuple[int, int], List[Dict[str, Any]]] = {}
    for h in heads:
        by_staff.setdefault((h["system"], h["staff"]), []).append(h)
    parts = [(s,) + _parts(mold if s == 1.0 else cv2.resize(mold, None, fx=s, fy=s, interpolation=cv2.INTER_LINEAR)) for s in SCALES]
    H, W = ink.shape
    got: List[Dict[str, Any]] = []
    for k, hs in sorted(by_staff.items()):
        lines = staves.get(k)
        if lines is None:
            continue
        sp = (lines[-1] - lines[0]) / 4.0
        over = [v[-1] for v in staves.values() if v[-1] < lines[0]]
        above = max([0.0] + [y - PLAYERS_EDGE * sp for y in over])         # the mold's frame is a little wider than its ink
        y1 = int(min(H, lines[0] + PLAYERS_EDGE * sp))
        f = sp / NORM
        fits: List[Dict[str, Any]] = []
        for h in hs:
            x0, x1 = int(max(0, h["x"] - PLAYERS_LEFT * sp)), int(min(W, h["x"] + PLAYERS_RIGHT * sp))
            y0 = int(max(above, min(lines[0], h["y"]) - PLAYERS_ABOVE * sp))
            if y1 - y0 < 1.2 * sp or x1 - x0 < 2 * sp:
                continue
            P = (_normalize(ink[y0:y1, x0:x1], sp) > 0.4).astype(np.float32)
            best = None
            for s, M, sur, n, ns in parts:
                if M.shape[0] > P.shape[0] or M.shape[1] > P.shape[1]:
                    continue
                R, O = cv2.matchTemplate(P, M, cv2.TM_CCORR) / n, cv2.matchTemplate(P, sur, cv2.TM_CCORR) / ns
                j = np.unravel_index(int(np.argmax(R - O)), R.shape)
                if best is None or R[j] - O[j] > best["likeness"]:
                    best = dict(likeness=float(R[j] - O[j]), R=float(R[j]), O=float(O[j]), scale=s, x=int(j[1]), y=int(j[0]), M=M)
            if best is None or best["likeness"] < cut:
                continue
            M = best.pop("M")
            ys, xs = np.nonzero(M)
            gy = np.clip((y0 + (best["y"] + ys + 0.5) * f).astype(int), 0, H - 1)
            gx = np.clip((x0 + (best["x"] + xs + 0.5) * f).astype(int), 0, W - 1)
            on = ink[gy, gx]
            tot = max(1, int(on.sum()))
            best["U"] = float((on & ~held[gy, gx] & ~readm[gy, gx]).sum() / tot)
            best["inread"] = float((on & readm[gy, gx]).sum() / tot)
            best["box"] = [float(gx.min()), float(gy.min()), float(gx.max() + 1), float(gy.max() + 1)]
            fits.append(best)
        fits.sort(key=lambda b: -b["likeness"])
        kept: List[Dict[str, Any]] = []
        for b in fits:                                      # one printed marking, seen from several notes, is one
            if any(min(b["box"][2], o["box"][2]) > max(b["box"][0], o["box"][0]) and min(b["box"][3], o["box"][3]) > max(b["box"][1], o["box"][1]) for o in kept):
                continue
            kept.append(b)
            # its note: over it or left of it, never right of it -- so the nearest head that does not stand left of the marking,
            # a note under it before one beside it (distance sideways counts twice)
            bx = b["box"]
            right = [h for h in hs if h["x"] >= bx[0] - PLAYERS_EDGE * sp] or hs
            own = min(right, key=lambda h: math.hypot(2 * max(bx[0] - h["x"], h["x"] - bx[2], 0.0), max(bx[1] - h["y"], h["y"] - bx[3], 0.0)))
            b.update(system=k[0], staff=k[1], cell=own["cell"], head=own["key"], head_x=float(own["x"]), sp=sp)
            if b["inread"] > READ_MAX:
                b["stop"] = "over_a_reading"
            elif b["U"] < u0:
                b["stop"] = "ink_another_mark_holds"
        got += kept
    return got


#: a second head of the note's own chord: within this many spaces beside it, and between these two distances above or below it (nearer is the same head
#: boxed twice; further is a neighbour staff's note inside a tall bar box: ours, 7 to 12 spaces on 24 of 24 crops)
COLUMN_X, COLUMN_NEAR, COLUMN_FAR = 1.2, 0.9, 5.5


def note_company(fit: Dict[str, Any], heads: Sequence[Dict[str, Any]], rests: Sequence[Dict[str, Any]], lines: Sequence[float]) -> Dict[str, Any]:
    """What stands with the note an "a 2" was found over, measured only (the decision is ADJUDICATE's): `second_heads`, the other heads of its column on
    its own staff; `rests`, the rests for a second player in its bar (one in the note's column, or a whole rest anywhere in the bar, inside the staff give
    or take two spaces); `last_two_heads_x`, where the staff last had two heads in one column to the left of it. Only heads whose own INK was read count,
    never one lying on the marking itself. Pure."""
    sp, bx = fit["sp"], fit["box"]
    mine = [h for h in heads if h["system"] == fit["system"] and h["staff"] == fit["staff"] and h.get("by") == "ink"
            and not (bx[0] <= h["x"] <= bx[2] and bx[1] <= h["y"] <= bx[3])]

    def _pair(a: Dict[str, Any], b: Dict[str, Any]) -> bool:
        return abs(a["x"] - b["x"]) < COLUMN_X * sp and COLUMN_NEAR * sp <= abs(a["y"] - b["y"]) <= COLUMN_FAR * sp
    own = next((h for h in heads if h["key"] == fit["head"]), None)
    left = sorted((h for h in mine if own is not None and h["x"] < own["x"] - COLUMN_X * sp), key=lambda h: h["x"])
    two = [h["x"] for i, h in enumerate(left) if any(_pair(h, o) for o in left[max(0, i - 4):i + 5] if o is not h)]
    over = [r["key"] for r in rests if own is not None and (r["system"], r["staff"], r["cell"]) == (fit["system"], fit["staff"], fit["cell"])
            and lines[0] - 2 * sp <= r["y"] <= lines[-1] + 2 * sp and (r["whole"] or abs(r["x"] - own["x"]) < COLUMN_X * sp)]
    return dict(second_heads=[h["key"] for h in mine if own is not None and h["key"] != own["key"] and _pair(h, own)], rests=over,
                last_two_heads_x=max(two) if two else None)


def one_player_staff(name: Optional[str]) -> Optional[bool]:
    """Whether a staff of this instrument is one player's: True for a wind printed alone in the orchestra (`ONE_PLAYER_WINDS`), False for a wind printed
    in pairs on one staff, None for anything else (strings, timpani, a name not known): never asked for "a 2".
    CONVENTION ASSUMED (ours): flutes, oboes, clarinets, bassoons, horns, trumpets, trombones share staves in pairs; the auxiliary winds do not. WHAT WOULD
    FALSIFY IT: an "a 2" printed over a contrabassoon or piccolo staff. NOT CONFIRMED."""
    from .. import instruments as I
    inst = I.instrument_named(name) if isinstance(name, str) else None
    if inst is None or inst.family not in ("woodwind", "brass"):
        return None
    return inst.name in ONE_PLAYER_WINDS


#: winds printed one player to a staff (`one_player_staff`)
ONE_PLAYER_WINDS = ("Piccolo", "English horn", "Basset horn", "Bass clarinet", "Contrabassoon", "Heckelphone", "Sarrusophone", "Tuba", "Ophicleide",
                    "Euphonium", "Serpent", "Flugelhorn")
