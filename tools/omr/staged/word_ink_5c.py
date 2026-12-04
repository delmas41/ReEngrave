"""ROADMAP 2.378 stage 5c -- THE METRONOME NOTE AND THE LABEL'S CLAIM (STAGED GATHER; part of `OMR_WORD_OWN_INK`, no flag of its own).

    benchmarks/claim-order-2026-12/FINDINGS.md "Stage 5c".

Two things the first real page reads of `OMR_WORD_OWN_INK` found (both Litolff, both a word naming LESS than the ink it stood for). New functions only: `word_ink.name_letters`
and `cell_pieces_of_letters` are untouched (their callers add one call each).

1. THE METRONOME NOTE (Litolff p1, `Allegro con brio  (half note) = 108`). THE RULE, as a musician says it: a note symbol standing in a line of text, followed by "=" and a
   number, is part of the metronome mark -- the tempo word's own ink, its head, its stem, its flag and its dot -- never a note of the staff below. NEVER a note of the staff,
   never ink the symbol does not touch, never a stroke bigger than a letter that is not a stem (a beam: that is a group of notes, not the symbol), never a stroke another word
   or a header claim already holds. `claims.metronome_mark` (GATHER, 2.221) already finds the symbol -- the detector's notehead standing right of the word within a few spaces,
   with ink continuing right of it (the `= 108`) -- and the claim row carries it as `metronome_note`. The letters rule (`name_letters`) takes the `= 108` as letters but refuses
   the symbol (a head a stem stands on is a note: register rule 2.221), so it was left to the staff and written as a blue half note in the bar below.

2. THE LABEL'S CLAIM (Litolff p4, `Fag.`). THE RULE: an instrument name stands left of the staff; its claim never runs into the bars. The OCR rectangle of `Fag.` is 456 px
   wide (the word is 71); the claim row kept that rectangle as its `value`, and the ink-owner gate (`ink_owner.area_claims_by_ink`, ADJUDICATE: an area claim holds every stroke
   wholly inside it) read the rectangle, not the letters the row names -- so it took a real half-note chord head of bar 1 as the label's. The claim is the rectangle cut at the
   staff's start (`name_letters`' own `clip_right`, the cut the letters rule has always made). NEVER a bar's music.
"""
from __future__ import annotations

from typing import Any, Dict, List, Mapping, Optional, Sequence, Tuple

import numpy as np

from . import word_ink as WI

DERIVED_CHECK = False
#: how far (steps of ink contact) the symbol may grow from its head's strokes: a stem, then a flag or a dot on it
METRONOME_CHAIN_STEPS = 3


def metronome_note_ink(pm: Any, note_box: Sequence[float], rect: Sequence[float], sp: float, *, held_strokes: Optional[Mapping[int, Any]] = None,
                       held_rects: Sequence[Sequence[float]] = ()) -> Dict[str, Any]:
    """The page strokes of a tempo word's metronome NOTE SYMBOL (module doc, 1). PURE. `note_box` = the detector's box of the symbol's head (page px, the row's `metronome_note`),
    `rect` = the claim's rectangle (the word and its metronome mark: `claims.metronome_mark`), `sp` = the system's staff space, `held_strokes` = what an earlier word named,
    `held_rects` = what a clef / key / meter claim holds. Returns `{named, seeds, refused: {reason: [ids]}}`.

    A SEED is a stroke at least half of whose own ink (its mask, never its box) lies inside the head's box. From the seeds the symbol grows through INK CONTACT (the page map's
    `touches`, never a box meeting a box) to a stem (vertical, thin, at least `HEAD_STEM_MIN_SPACES` long) or a stroke the size of a letter (a flag, a dot), at most
    `METRONOME_CHAIN_STEPS` contacts from a seed, and only strokes whose centre stands inside the claim's rectangle."""
    out: Dict[str, Any] = dict(named=[], seeds=[], refused={})
    if not note_box or not getattr(pm, "strokes", None) or not sp:
        return out
    held_strokes = held_strokes or {}
    b = WI._boxes(pm)
    rx0, ry0, rx1, ry1 = (float(v) for v in rect)
    nb = [float(v) for v in note_box]
    refused: Dict[str, List[int]] = {}

    def _no(i: int, why: str) -> None:
        refused.setdefault(why, []).append(int(i))

    def _ok(i: int) -> bool:
        st = pm.strokes[i]
        if getattr(st, "kind", "") == "barline":
            _no(i, "barline")
            return False
        if i in held_strokes:
            _no(i, "held_by_word")
            return False
        cx, cy = (b[i, 0] + b[i, 2]) / 2.0, (b[i, 1] + b[i, 3]) / 2.0
        if any(h[0] <= cx <= h[2] and h[1] <= cy <= h[3] for h in held_rects):
            _no(i, "held_by_header")
            return False
        if WI._is_line_remnant(st):
            _no(i, "staff_line")
            return False
        if not (rx0 - 1 <= cx <= rx1 + 1 and ry0 - 1 <= cy <= ry1 + 1):
            _no(i, "outside_the_mark")
            return False
        return True

    near = np.nonzero((b[:, 2] >= nb[0]) & (b[:, 0] <= nb[2]) & (b[:, 3] >= nb[1]) & (b[:, 1] <= nb[3]))[0]
    seeds = [int(i) for i in near if WI.share_in(pm, int(i), nb) >= WI.INSIDE_SHARE_MIN and _ok(int(i))]
    named = set(seeds)
    frontier = list(seeds)
    for _step in range(METRONOME_CHAIN_STEPS):
        nxt: List[int] = []
        for i in frontier:
            for j in WI._touching(pm, i):
                if j in named or j >= len(pm.strokes):
                    continue
                w_sp, h_sp = (b[j, 2] - b[j, 0]) / sp, (b[j, 3] - b[j, 1]) / sp
                if not (WI._is_head_stem(pm.strokes[j], sp) or (h_sp <= WI.LETTER_MAX_H_SPACES and w_sp <= WI.LETTER_MAX_W_SPACES)):
                    _no(j, "bigger_than_a_letter_and_no_stem")
                    continue
                if not _ok(j):
                    continue
                named.add(j)
                nxt.append(j)
        frontier = nxt
    out["named"] = sorted(named)
    out["seeds"] = sorted(seeds)
    out["refused"] = {k: sorted(set(v)) for k, v in refused.items()}
    return out


def with_metronome_note(got: Dict[str, Any], pm: Any, note_box: Optional[Sequence[float]], rect: Sequence[float], sp: float, *, held_strokes: Optional[Mapping[int, Any]] = None,
                        held_rects: Sequence[Sequence[float]] = ()) -> Dict[str, Any]:
    """`name_letters`' result with the metronome note symbol's strokes added to `named` (and taken out of `refused`, where the letters rule had refused them as a stemmed head or a
    stem). A row with no `metronome_note`, or a symbol with no ink, is returned as it is. The strokes added are listed under `metronome`."""
    if not note_box:
        return got
    mm = metronome_note_ink(pm, note_box, rect, sp, held_strokes=held_strokes, held_rects=held_rects)
    if not mm["named"]:
        return got
    had = set(got.get("named") or ())
    take = set(mm["named"])
    got = dict(got)
    got["named"] = sorted(had | take)
    kept = {k: [i for i in v if i not in take] for k, v in (got.get("refused") or {}).items()}
    got["refused"] = {k: v for k, v in kept.items() if v}
    got["metronome"] = sorted(take - had)
    return got


def filed_rect(area: Sequence[float], own_ink: Optional[Mapping[str, Any]]) -> Tuple[List[float], Optional[Dict[str, Any]]]:
    """The rectangle a word's claim row files, and its `own_ink` row: an instrument name's claim is its rectangle CUT at the staff's start (module doc, 2), the OCR rectangle kept
    on the row as `ocr_rect`. Any other row, and a cut that leaves nothing (the label stands inside the staff: the cut says nothing), is returned as it was."""
    area = [float(v) for v in area]
    if not isinstance(own_ink, Mapping):
        return area, own_ink
    if not own_ink.get("cut_rect"):
        return area, dict(own_ink)
    cut = [float(v) for v in own_ink["cut_rect"]]
    if cut[2] - cut[0] < 1.0 or cut[3] - cut[1] < 1.0 or cut == area:
        return area, dict(own_ink)
    return cut, dict(own_ink, ocr_rect=area)


# ---------------------------------------------------------------------------------------------------------------------------------------------------------------------
# STAGE 5g -- AN INSTRUMENT NAME STANDS LEFT OF WHERE THE SYSTEM'S STAVES START, AS MOST OF THEM DO
# ---------------------------------------------------------------------------------------------------------------------------------------------------------------------
#: the cut is a third of a space left of the staves' start, as it always was
LABEL_CUT_SPACES = 0.3


def label_clip(starts: Sequence[float], sp: float) -> Optional[float]:
    """STAGE 5g -- THE RULE, as a musician says it: an instrument name stands left of the staves; its letters run up to where the system's staves start -- where MOST of them start,
    so one staff whose lines were found a little early or late decides nothing. NEVER a bar's music. `starts` = the x each staff of the system starts at, `sp` = the system's staff
    space. Returns the x an instrument name's rectangle is cut at: the MEDIAN start less `LABEL_CUT_SPACES` (the leftmost start where the system holds fewer than three staves; None
    where it holds none). Before this the cut was always the leftmost start: one staff of Brahms p5 system 1 starts at 537, 100 px left of the other thirteen (619-643), so the
    cut fell through the `g` and the full stop of `Fag.` (which ends at 588). A staff that starts LATE (Litolff p4: two of eleven staves start at 1103 and 1133, the rest at 341-351)
    decides nothing either way: the median keeps the cut where the page's staves are, the cut that stops `Fag.`'s 456 px rectangle at bar 1 (stage 5c)."""
    xs = sorted(float(x) for x in starts)
    if not xs:
        return None
    start = xs[0] if len(xs) < 3 else (xs[len(xs) // 2] if len(xs) % 2 else (xs[len(xs) // 2 - 1] + xs[len(xs) // 2]) / 2.0)
    return start - LABEL_CUT_SPACES * float(sp)


# ---------------------------------------------------------------------------------------------------------------------------------------------------------------------
# STAGE 5d -- A WORD CLAIMS THE PAPER ITS LETTERS STAND ON (every word row: direction word, dynamic word, instrument name)
# ---------------------------------------------------------------------------------------------------------------------------------------------------------------------
#: a word that names no letter claims a box this wide (page px), centred where the OCR looked: a claim row needs a rectangle, and this one holds no stroke
NO_LETTERS_BOX_PX = 2.0


def letters_area(pm: Any, named: Sequence[int]) -> Tuple[Optional[List[float]], List[List[float]]]:
    """`(the tight bounds of the named letters' ink, the same per printed line)`. PURE. A printed line is a run of letters whose vertical extents overlap (a descender or an ascender
    stays in its line); the lines are sorted top to bottom. `(None, [])` when no named stroke has ink."""
    ids = [int(i) for i in named if 0 <= int(i) < len(getattr(pm, "strokes", ()))]
    if not ids:
        return None, []
    b = WI._boxes(pm)[ids]
    order = np.argsort(b[:, 1], kind="stable")
    lines: List[List[float]] = []
    for k in order:
        x0, y0, x1, y1 = (float(v) for v in b[k])
        if lines and y0 <= lines[-1][3]:
            ln = lines[-1]
            ln[0], ln[1], ln[2], ln[3] = min(ln[0], x0), min(ln[1], y0), max(ln[2], x1), max(ln[3], y1)
        else:
            lines.append([x0, y0, x1, y1])
    whole = [min(l[0] for l in lines), min(l[1] for l in lines), max(l[2] for l in lines), max(l[3] for l in lines)]
    return whole, lines


def filed_area(area: Sequence[float], own_ink: Optional[Mapping[str, Any]], pm: Any) -> Tuple[List[float], Optional[Dict[str, Any]]]:
    """STAGE 5d -- THE RULE, as a musician says it: a word claims the paper its letters stand on, never the notes beside it. The rectangle a word's claim row files, and its
    `own_ink` row, for EVERY word row that names its letters by ink (direction word, dynamic word, instrument name): the tight bounds of the strokes the row NAMES (the metronome
    symbol among them where the word has one), the OCR rectangle kept on the row as `ocr_rect`, the same bounds per printed line as `line_rects`. The ink-owner gate reads a word
    row's `value` as a rectangle (`ink_owner.area_claims_by_ink`), so a notehead the OCR rectangle ran over (Litolff p8 `sempre piu p`) is no longer the word's.
    NEVER the OCR rectangle: a word that names NO letter (its strokes were named by another word that held them first, or are staff lines) claims no paper of its own -- a
    `NO_LETTERS_BOX_PX` box at the centre of where the OCR looked, `own_ink.no_letters` true. A row that is not `letters_by_ink` is returned as it was."""
    area = [float(v) for v in area]
    if not isinstance(own_ink, Mapping) or own_ink.get("how") != "letters_by_ink":
        return area, own_ink
    whole, lines = letters_area(pm, own_ink.get("page_strokes") or ())
    if whole is None:
        cx, cy, h = (area[0] + area[2]) / 2.0, (area[1] + area[3]) / 2.0, NO_LETTERS_BOX_PX / 2.0
        return [cx - h, cy - h, cx + h, cy + h], dict(own_ink, ocr_rect=area, no_letters=True)
    return whole, dict(own_ink, ocr_rect=area, line_rects=lines)
