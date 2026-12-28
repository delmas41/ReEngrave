"""ROADMAP 2.707 -- TEXT MARKS CLAIM ALL THEIR OWN INK ON THE PAGE-WIDE PASS (STAGED GATHER; switch `OMR_TEXT_MARKS_CLAIM_THEIR_OWN_INK`, built OFF).

Sean 2026-12-27: *"Can we have a rule that never allows something that looks like a letter to be mistaken for a note?"*; north star (2026-10-26) "all ink is
accounted for one time"; 2026-10-20 (ROADMAP 2.177, DECISIONS): the meter is one object, two numbers, one claimed area. CLAUDE.md [3.4]: a page-wide mark claims
its ink first; a later reader may mark claimed ink but never take it.

CAUSE (lane round 1, ledger FINDINGS "LANE 2.707"). Of Probe DW's four letters written as notes, two had NO claim on the register at all:
  * Brahms p1 system 0 opens with a printed 9/8 (a meter change at a system's head). The template reads 9/8 on 13 of the 14 staves and a stacked numeral pair
    stands in one column on all 14, but `gather_meter_object` claims a header meter only where two detector `timeSig*` boxes witness it (none here: the
    detector boxed the 9 and the 8 as heads), and it reads from what the key leaves -- the key object had counted the numerals as a fourth key piece (a "sharp"
    after three flats) on 9 staves and named their strokes. The Horn's 9 was written a half note D5.
  * Brahms p1 Cello 16: "cresc." was refused by the OCR's lexicon ("CTESC."); the word is found again only by its INK (`word_near_miss.ink_echoes`, the same
    letters as the "Cresc." READ on the Viola staff, score 0.92) and written blue at ADJUDICATE -- but nothing claims that ink in GATHER. Its "e" was written a
    half note D4.
The other two were NOT claim gaps on the register (the readout the probes measured, `claim_readout ink`, does not read a word's own-ink page strokes nor a
dynamic's letter-ink runs): the Litolff p3 Violin 102 ff holds the "G4" box at 0.95 on its READ claim, and the box is NARROWED (blue) only because the A5's stem
ends on the f's hook (joining a stem to its head by ink: lane 2.687); the "o" of arco (Probe DU) is named by the READ arco claim.

THE RULES, as a musician says them (each with its never):
  1. A time signature printed at a system's head is read once and holds its numerals: where the staves read the same meter at the head (two thirds of them
     at least) and a stacked pair of numerals stands in one column on the staves, each staff's pair is the meter's ink even where the detector named no time
     signature. Never a pair outside the column; never a head a stem touches (rule 8, as 2.177: the consult never refuses a stemmed head); never ink an earlier
     header claim already holds (the companion names only free strokes -- the key keeps what it took, recorded contested); never a system where the meter
     object already claimed the head.
  2. A word found again by its own ink -- the same letters as a word READ on another staff of the system at that place, both sides (the echo's own test,
     `word_near_miss.ECHO_MIN`) -- holds its letters, claimed on the page-wide pass as LETTERS (the coarsest kind it is sure of, [3.4]); the word's text
     stays GUESSED (blue) as today. Never a piece of ink taller or wider than a letter (a stem, a beam, a slur through it is not a letter's and is not
     claimed), never a stroke outside the echo's place, never where a READ word already claims the place, never a tempo word, a part name or a reading that
     carries a dynamic (the echo writer's own nevers).
  Both: a box is held only by the share of its OWN ink (bare staff-line runs left out) that lies on the claimed ink; the one consult (`adjudicators/claimed_by`)
  decides what follows (REFUSE a stemless head, NARROW a stemmed one), as for every owner.

CONVENTION ASSUMED: a time signature is two numerals stacked in one column at one x on every staff of its system (2.177); a word or dynamic printed up and down
the system at one place is the same mark on each staff (Sean 2026-12-16). THE CUTS ARE OURS: the two-thirds agreement of the header reads (Brahms p1 headers:
the printed 9/8 read on 13/14 staves; the template's stray reads on headers with no meter 1-3 of 14) and the letter size (`word_ink.LETTER_MAX_*`) may only
narrow until another publisher confirms them. WHAT WOULD FALSIFY IT: a print-confirmed note inside a header meter column read this way, or a real head whose
ink lies on an echo word's letters. NOT CONFIRMED beyond the two plates.

PURE: rasters, boxes and reads in, numbers out; no log, no cell, no quantity named. `gather.gather_text_meter_claims` and `gather.gather_text_word_echo_claims`
are its stage (they read only rows and the page raster, so a saved slice can be re-decided with them). OFF: nothing runs, nothing is filed.
"""
from __future__ import annotations

import math
import os
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

import numpy as np

DERIVED_CHECK = False
ENV = "OMR_TEXT_MARKS_CLAIM_THEIR_OWN_INK"
SOURCE_METER = "text_marks_meter"
SOURCE_ECHO = "word_ink_echo"

#: rule 1: the share of a system's staves whose header read (template / OCR) names ONE meter (ours, may only narrow; module doc)
HEADER_READ_AGREE_SHARE = 2.0 / 3.0
#: rule 2: a letter's ink piece is at most this tall / wide (staff spaces) -- `word_ink.LETTER_MAX_H_SPACES` / `LETTER_MAX_W_SPACES`, one number (a test holds them equal)
LETTER_MAX_H_SPACES = 2.7
LETTER_MAX_W_SPACES = 2.6
#: rule 2: a piece is the word's where at least this share of its ink lies inside the echo's place
PIECE_INSIDE_MIN = 0.5
#: rule 2: the echo's place is read this far beyond its box (a letter's edge pixels past the box)
PLACE_PAD_SPACES = 0.25
#: a pixel run lying wholly within this many pixels of a staff line, at most this long, is bare line (as `meter_object`)
LINE_RUN_SLACK_PX = 2
LINE_TILT_PX = 3


def enabled() -> bool:
    """`OMR_TEXT_MARKS_CLAIM_THEIR_OWN_INK` (ROADMAP 2.707), built OFF: allow-list, so an empty value or a typo cannot switch a document onto an unpriced change."""
    return os.environ.get(ENV, "0").strip().lower() in ("1", "true", "yes", "on")


# ───────────────────────────── rule 1: the header meter's witness ─────────────────────────────

def agreed_header_meter(reads: Iterable[Tuple[Any, Any]], n_staves: int) -> Optional[Dict[str, Any]]:
    """`reads` = (staff key, value) for every header meter read of ONE system (template and OCR; a value is a [numerator, denominator] pair).
    The meter at least `HEADER_READ_AGREE_SHARE` of the system's `n_staves` staves read (one vote per staff and value), or None. Two meters both
    reaching the share (impossible above one half) or no pair at all: None -- never an argmax."""
    votes: Dict[Tuple[int, int], set] = {}
    for staff, v in reads:
        if isinstance(v, (list, tuple)) and len(v) == 2 and all(isinstance(x, int) and not isinstance(x, bool) and x > 0 for x in v):
            votes.setdefault((int(v[0]), int(v[1])), set()).add(staff)
    if not votes or n_staves <= 0:
        return None
    need = int(math.ceil(HEADER_READ_AGREE_SHARE * n_staves - 1e-9))
    hit = [(k, len(s)) for k, s in votes.items() if len(s) >= need]
    if len(hit) != 1:
        return None
    (num, den), n = hit[0]
    return {"value": [num, den], "staves": n, "need": need, "of": n_staves}


# ───────────────────────────── rule 2: a word's letters by ink ─────────────────────────────

def _bare_line_mask(win: np.ndarray, line_ys: Sequence[float], y0: int, thick: float) -> np.ndarray:
    """True where a vertical ink run of the window lies WHOLLY on a staff line (a stroke crossing the line is kept whole)."""
    out = np.zeros(win.shape, dtype=bool)
    if not len(line_ys):
        return out
    lines = [float(v) - y0 for v in line_ys]
    reach = thick / 2.0 + LINE_RUN_SLACK_PX + LINE_TILT_PX
    H = win.shape[0]
    for c in range(win.shape[1]):
        col = win[:, c]
        if not col.any():
            continue
        r = 0
        while r < H:
            if not col[r]:
                r += 1
                continue
            s = r
            while r < H and col[r]:
                r += 1
            mid = (s + r - 1) / 2.0
            if (r - s) <= thick + 2 * LINE_RUN_SLACK_PX and any(abs(mid - ly) <= reach for ly in lines):
                out[s:r, c] = True
    return out


def own_ink(binary: np.ndarray, box: Sequence[float], line_ys: Sequence[float], thick: float) -> Tuple[np.ndarray, Tuple[int, int]]:
    """The ink of the page window `box` (page px; `binary` 0 == ink) with bare staff-line runs left out: (bool window, (x0, y0) origin)."""
    H, W = binary.shape
    x0, y0 = max(0, int(math.floor(box[0]))), max(0, int(math.floor(box[1])))
    x1, y1 = min(W, int(math.ceil(box[2]))), min(H, int(math.ceil(box[3])))
    if x1 <= x0 or y1 <= y0:
        return np.zeros((0, 0), dtype=bool), (x0, y0)
    win = binary[y0:y1, x0:x1] == 0
    return win & ~_bare_line_mask(win, line_ys, y0, thick), (x0, y0)


def letter_mask(binary: np.ndarray, place: Sequence[float], sp: float, line_ys: Sequence[float], thick: float) -> Tuple[np.ndarray, Tuple[int, int], Dict[str, int]]:
    """Rule 2: the ink pieces (8-connected, bare staff lines left out) that are the word's letters at `place` (page px): a piece whose ink lies at least
    `PIECE_INSIDE_MIN` inside the place and is no taller / wider than a letter. A piece running on into a stem, a beam or a slur is bigger than a letter and is
    left out WHOLE -- never cut (cutting by a box is what [4.9] forbids). Returns (bool mask over the padded window, its origin, counts by why)."""
    from scipy import ndimage
    pad = PLACE_PAD_SPACES * sp
    big = [place[0] - 3 * sp, place[1] - 3 * sp, place[2] + 3 * sp, place[3] + 3 * sp]       # wide enough to see where a piece runs on to
    ink, (ox, oy) = own_ink(binary, big, line_ys, thick)
    counts = {"letters": 0, "bigger_than_a_letter": 0, "outside_the_place": 0}
    mask = np.zeros(ink.shape, dtype=bool)
    if ink.size == 0 or not ink.any():
        return mask, (ox, oy), counts
    lab, n = ndimage.label(ink, structure=np.ones((3, 3), dtype=bool))
    px0, py0 = int(round(place[0] - pad)) - ox, int(round(place[1] - pad)) - oy
    px1, py1 = int(round(place[2] + pad)) - ox, int(round(place[3] + pad)) - oy
    inside = np.zeros(ink.shape, dtype=bool)
    inside[max(0, py0):max(0, py1), max(0, px0):max(0, px1)] = True
    for k, sl in enumerate(ndimage.find_objects(lab), start=1):
        if sl is None:
            continue
        piece = lab[sl] == k
        tot = int(piece.sum())
        if tot == 0:
            continue
        ins = int((piece & inside[sl]).sum())
        if ins == 0:
            continue
        if ins < PIECE_INSIDE_MIN * tot:
            counts["outside_the_place"] += 1
            continue
        h, w = (sl[0].stop - sl[0].start) / sp, (sl[1].stop - sl[1].start) / sp
        if h > LETTER_MAX_H_SPACES or w > LETTER_MAX_W_SPACES:
            counts["bigger_than_a_letter"] += 1
            continue
        mask[sl] |= piece
        counts["letters"] += 1
    return mask, (ox, oy), counts


def share_on(mask: np.ndarray, origin: Tuple[int, int], binary: np.ndarray, box: Sequence[float], line_ys: Sequence[float], thick: float) -> Optional[Dict[str, Any]]:
    """Of a box's OWN ink (bare staff-line runs left out), the share lying on `mask` (a window at `origin`, page px). None: off the raster / no ink."""
    ink, (bx, by) = own_ink(binary, box, line_ys, thick)
    tot = int(ink.sum()) if ink.size else 0
    if tot < 4:
        return None
    ox, oy = origin
    ys, xs = np.nonzero(ink)
    my, mx = ys + by - oy, xs + bx - ox
    ok = (my >= 0) & (mx >= 0) & (my < mask.shape[0]) & (mx < mask.shape[1])
    on = int(mask[my[ok], mx[ok]].sum()) if ok.any() else 0
    return {"ink_px": tot, "inside_px": on, "ink_share_inside": round(on / tot, 4)}


def overlap_of_smaller(a: Sequence[float], b: Sequence[float]) -> float:
    """Intersection area / the smaller box's area (0 where they do not meet)."""
    iw, ih = min(a[2], b[2]) - max(a[0], b[0]), min(a[3], b[3]) - max(a[1], b[1])
    if iw <= 0 or ih <= 0:
        return 0.0
    sa, sb = max(1e-9, (a[2] - a[0]) * (a[3] - a[1])), max(1e-9, (b[2] - b[0]) * (b[3] - b[1]))
    return float(iw * ih / min(sa, sb))
