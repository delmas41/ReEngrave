"""ROADMAP 2.392 -- A PRINTED DYNAMIC HOLDS EVERY LETTER OF ITS OWN INK (STAGED GATHER; flag `OMR_DYNAMIC_CLAIMS_EVERY_LETTER`, default OFF).

THE RULE, as a musician says it. A dynamic is its letters. Each letter's ink -- every stroke of it, as far as it stays a letter stroke, even where the detector's box stopped
short of it (the hook at the top of an f) -- is the dynamic's. A dynamic is read once, and what it holds, it holds.
NEVER: the ink of a notehead that has a stem of its own (a note the letter merely touches), a stem, a flag, a beam, a staff line, a stroke bigger than a letter; and never
ink an earlier word or header claim already holds. Where a letter touches a real note, the touching ink is the NOTE's (Sean 2026-12-02: word or dynamic ink touching a notehead,
stem, beam or flag belongs to the note; the dynamic is still read).

CAUSE (benchmarks/dynamic-claims-every-letter-2026-12/FINDINGS.md). The dynamic's page-wide claim was filed by RECTANGLE, then cut by note boxes: `gather._file_sparing` removed
every ink component of the letter's box that lies in or touches a note-family detector box and filed nothing where nothing was left (`all_ink_on_a_mark`). The detector draws
false notehead boxes on the hook of an f (confidence 0.28-0.34, no stem), so the whole f was spared and NOBODY claimed it: the notehead reader then wrote the hook as a note
(Sean 2026-12-02, sheet 2.384 tile 11 "part of an F", Brahms p2 tile 6 "part of an F"). Litolff p13 census: 8 of 40 dynamic letters on the page, Brahms p2: 10, claimed nothing.
LESSON: a claim made by rectangle and then cut by boxes is decided by boxes twice; the words already name their letters by INK (`word_ink`, stage 5), and a dynamic is a word.

WHAT: `name_letters` = `word_ink.name_letters` (the letters of the rectangle, a notehead a stem touches left to its note) plus the letters CONNECTED to them by ink: a stroke that
touches a named letter stroke, stands within a letter's reach of the rectangle, is no stem / staff line / more-than-a-letter and is not a stemmed note's. The row is the word row's
(`detail.own_ink`, `how` letters_by_ink) so the consumers that already read a word's named ink (`stroke_owner._areas`, `page_arcs`, the ink gate) read it unchanged.
CONVENTION ASSUMED: a stemless piece welded to a read letter is the letter's. WHAT WOULD FALSIFY IT: a stemless head (a whole note) a letter touches that Sean calls a note.
NOT CONFIRMED beyond Litolff p13 / p15 and Brahms p2.
OFF: nothing here runs; the claim is filed as it was; byte-identical.
"""
from __future__ import annotations

import os
from typing import Any, Dict, List, Mapping, Optional, Sequence, Tuple

import numpy as np

DERIVED_CHECK = False
ENV = "OMR_DYNAMIC_CLAIMS_EVERY_LETTER"
SOURCE = "dynamic_letters"
#: how far past the letter's rectangle (staff spaces) a connected stroke may reach (the hook of an f stands a third of a space beyond the detector's box)
CONNECT_REACH_SPACES = 0.7
#: refusals that are never overturned by touching a letter: the stroke is another mark's, or not a letter at all
#: round 2: the detector classes whose box keeps its ink from the dynamic (what `gather._file_sparing` spared: DYNAMIC_SPARES, less the notehead, whose false boxes on an f's hook were the
#: round-1 cause). Only the accidental has a real mark behind it (Litolff p13, a natural); a stem, flag, beam, rest, dot or ledger box over a letter is untested either way.
KEEP_SPARES = ("accidental",)
HARD = ("staff_line", "stem", "bigger_than_a_letter", "notehead_with_a_stem", "touches_a_stem", "held_by_word", "held_by_header")


def enabled() -> bool:
    """`OMR_DYNAMIC_CLAIMS_EVERY_LETTER` (ROADMAP 2.392), default OFF; `1/true/yes/on` enables. Needs `OMR_WORD_OWN_INK` (the word's own-ink path) and the page map."""
    return os.environ.get(ENV, "").strip().lower() in ("1", "true", "yes", "on")


def name_letters(pm: Any, rect: Sequence[float], sp: float, *, notes: Sequence[Tuple[str, Sequence[float]]] = (), held_rects: Sequence[Sequence[float]] = (),
                 held_strokes: Optional[Mapping[int, Any]] = None, head_by_ink: bool = False, keep_boxes: Sequence[Tuple[str, Sequence[float]]] = ()) -> Dict[str, Any]:
    """The page strokes that are a dynamic's own letters (module doc), in `word_ink.name_letters`' shape; `connected` lists the ones added by touching a named letter. PURE.
    `head_by_ink` = 2.401 r2 (the word rule's stem-meets-head-ink test, passed through: round 1 left it out, so the dynamic's path was the pre-2.401 rule). `keep_boxes` = the
    `(class, page box)` of the marks the dynamic never takes ink from (`KEEP_SPARES`; round 2): a stroke whose ink lies mostly in one is that mark's, named or connected."""
    from . import word_ink as WI
    got = WI.name_letters(pm, rect, sp, notes=notes, held_rects=held_rects, held_strokes=held_strokes, head_by_ink=head_by_ink)
    got["connected"] = []
    if not got["named"] or not getattr(pm, "strokes", None) or not sp:
        return got
    b = WI._boxes(pm)
    kept_mark: List[int] = []                        # round 2: ink that lies in an accidental's box is the accidental's (the natural the round-1 claim took, Litolff p13)
    for cls, bx in keep_boxes:
        for i in list(got["named"]):
            if i not in kept_mark and WI._meets(b[i], bx) and WI.share_in(pm, i, bx) >= WI.INSIDE_SHARE_MIN:
                kept_mark.append(int(i))
                got["refused"].setdefault("inside_a_%s_box" % WI._family(cls), []).append(int(i))
    if kept_mark:
        got["named"] = [i for i in got["named"] if i not in kept_mark]
        got["grown"] = [i for i in got.get("grown", []) if i not in kept_mark]
        if not got["named"]:
            return got
    x0, y0, x1, y1 = (float(v) for v in got["rect"])
    reach, pad = CONNECT_REACH_SPACES * sp, WI.LINE_PAD_SPACES * sp
    window = np.nonzero((b[:, 2] >= x0 - reach) & (b[:, 0] <= x1 + reach) & (b[:, 3] >= y0 - reach) & (b[:, 1] <= y1 + reach))[0]
    hard = {int(i) for why in HARD for i in got["refused"].get(why, ())} | set(kept_mark)
    named = set(int(i) for i in got["named"])
    held = held_strokes or {}
    in_kept = {int(i) for i in window for cls, bx in keep_boxes if WI._meets(b[int(i)], bx) and WI.share_in(pm, int(i), bx) >= WI.INSIDE_SHARE_MIN}     # round 2: ink an accidental's box holds
    cands = [int(i) for i in window if int(i) not in named and int(i) not in hard and int(i) not in held and int(i) not in in_kept and getattr(pm.strokes[int(i)], "kind", "") != "barline"
             and not any(c[0] <= (b[int(i), 0] + b[int(i), 2]) / 2.0 <= c[2] and c[1] <= (b[int(i), 1] + b[int(i), 3]) / 2.0 <= c[3] for c in held_rects)]
    changed = True
    while changed and cands:
        changed = False
        for i in list(cands):
            w_sp, h_sp = (b[i, 2] - b[i, 0]) / sp, (b[i, 3] - b[i, 1]) / sp
            if h_sp > WI.LETTER_MAX_H_SPACES or w_sp > WI.LETTER_MAX_W_SPACES or WI._is_line_remnant(pm.strokes[i]) or WI._is_stem(pm.strokes[i], sp):
                cands.remove(i)
                continue
            touching = [j for j in WI._touching(pm, i) if j < len(pm.strokes)]
            if any(WI._is_head_stem(pm.strokes[j], sp) for j in touching):
                cands.remove(i)                      # a head, a flag or a beam end that stands on a stem is that note's, never the letter's
                continue
            if any(j in named for j in touching):
                named.add(i)
                got["connected"].append(i)
                cands.remove(i)
                changed = True
    got["named"] = sorted(named)
    got["connected"] = sorted(got["connected"])
    for i in got["connected"]:                       # a stroke now named is no longer a refusal
        for why in list(got["refused"]):
            if i in got["refused"][why]:
                got["refused"][why] = [k for k in got["refused"][why] if k != i]
                if not got["refused"][why]:
                    del got["refused"][why]
    return got
