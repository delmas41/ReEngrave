"""ROADMAP 2.378 stage 5h -- A DYNAMIC CLAIMS THE PAPER ITS LETTERS STAND ON, NEVER THE NOTES BESIDE IT (STAGED GATHER; flag `OMR_DYNAMIC_OWN_INK`, default OFF).

    benchmarks/claim-order-2026-12/FINDINGS.md "Stage 5h".

THE RULE, as a musician says it (Sean 2026-12-03, asked "Shelve this rule [OMR_WORD_YIELDS_TOUCH] and make dynamics claim only their letters' ink instead?": "Do that"):
    A dynamic claims the paper its letters stand on, never the notes beside it.
NEVER: a dynamic dropped or re-read because its claim got smaller (the dynamic is still read and written whatever it claims); a letter's own ink given away -- the shelved
rule's fault: 16 of 17 give-ups were pieces of the letter itself (the crossbar and hook of an `f`, one `p` of `pp`). A dynamic whose letters cannot be named keeps its
old rectangle, and says so on its row and why.

WHAT. A dynamic (`gather.gather_page_claims`, source `dynamic_letters`: a spelled `ff` / `sf`, a lone `p` the detector boxed, a dynamic split out of a compound marking)
files, as its claim, the tight bounds of the page strokes that are its letters, with the old rectangle kept on the row (`own_ink.ocr_rect`). The strokes are named by the
word rule that is already ON for words -- `word_ink.name_letters`, and the paper they stand on by `word_ink_5c.filed_area`, with every one of their refusals: a stemmed
head, a stem, a beam, a slur, a staff-line remnant is never a letter. Nothing here is a second letter rule. One thing a dynamic adds, a join and not a letter:

  JOINING BY INK, never by box (Manager 2026-12-03: the rule's own "never a letter's ink given away"; CLAUDE section 4: joining goes by ink). Counted per page in the
  readout (`own_ink.taken_back`, census `word:dynamic_letters:own_ink_letters:taken_back`).`name_letters` refuses a piece whose ink touches a stem ("a head, a flag or a beam end
  stands on a stem: that ink joins the stem's mark"). For a WORD that is right; a dynamic's own crossbar touching a note's stem or beam is the letter's own join, and the
  shelved rule gave exactly those pieces away. A piece refused ONLY for touching a stem, with at least half its own ink inside the dynamic's rectangle, that touches a
  stroke the dynamic itself names, stays the dynamic's (`taken_back`). NEVER a piece that touches only the stem (a flag, a beam end, a head part), never a piece the
  letters do not touch, never a stem.

OFF: nothing here runs; no row gains a field; byte-identical.

CONVENTION ASSUMED: a dynamic's strokes touching a stem or beam belong to the dynamic where they also touch a letter of it (Sean's 2026-12-02 ruling said the touching ink
is the note's; the 2026-12-03 sheets showed the touching ink given up was the letter's own). WHAT WOULD FALSIFY IT: a crossbar-shaped piece taken back that is a note's flag
or a beam's end (look at `own_ink.taken_back` on the five pages). NOT CONFIRMED beyond Litolff and Brahms.
"""
from __future__ import annotations

import os
from typing import Any, Dict, List, Mapping, Optional, Sequence, Tuple

from . import word_ink as WI
from . import word_ink_5c as WI5

DERIVED_CHECK = False
ENV = "OMR_DYNAMIC_OWN_INK"
SOURCE = "dynamic_letters"
#: the `own_ink.how` of a dynamic that keeps its rectangle (`stroke_owner` and `page_arcs` read only `letters_by_ink`, so the rectangle stands as before)
HOW_KEPT = "rectangle_kept"


def enabled() -> bool:
    """`OMR_DYNAMIC_OWN_INK` (ROADMAP 2.378 stage 5h), default OFF: only an explicit 1/true/yes/on enables."""
    return os.environ.get(ENV, "").strip().lower() in ("1", "true", "yes", "on")


#: the detector classes whose box holds ink that is never a letter of p / f / s / m / r / z: a dot after a note, a slur or tie (`word_ink.name_letters` refuses a slur's own stroke by
#: size only, so a small piece of a slur's tail, or a note's dot, passes for a letter: Brahms p5 `ff`, which then claimed paper reaching over its note's head)
MARK_CLASSES = ("augmentationDot", "slur", "tie")


def is_mark_class(cls: str) -> bool:
    return str(cls).startswith(MARK_CLASSES)


def name_dynamic_letters(pm: Any, rect: Sequence[float], sp: float, *, notes: Sequence[Tuple[str, Sequence[float]]] = (), held_rects: Sequence[Sequence[float]] = (),
                         held_strokes: Optional[Mapping[int, Any]] = None, clip_right: Optional[float] = None,
                         marks: Sequence[Tuple[Sequence[float], str]] = ()) -> Dict[str, Any]:
    """The page strokes that are a dynamic's letters: `word_ink.name_letters` (every refusal kept), then the pieces it refused ONLY for touching a stem that the dynamic's own
    letters touch (module doc, JOINING BY INK). PURE. Returns `name_letters`'s dict with `taken_back` (ids, sorted) and the taken-back ids removed from `refused`."""
    got = WI.name_letters(pm, rect, sp, notes=notes, held_rects=held_rects, held_strokes=held_strokes, clip_right=clip_right)
    got["taken_back"] = []
    if marks and got["named"]:
        # a dot's or a slur's ink is never a letter: a named stroke with at least half its own ink inside such a detector box goes back to that mark
        ref = {k: list(v) for k, v in got["refused"].items()}
        keep = []
        for i in got["named"]:
            why = next(("inside_a_dot_box" if str(c).startswith("augmentationDot") else "inside_a_slur_box" for b, c in marks if WI.share_in(pm, int(i), b) >= WI.INSIDE_SHARE_MIN), None)
            if why:
                ref.setdefault(why, []).append(int(i))
            else:
                keep.append(i)
        got["named"] = keep
        got["grown"] = [i for i in got["grown"] if i in set(keep)]
        got["refused"] = {k: sorted(set(v)) for k, v in ref.items()}
    if not got["named"]:
        return got
    named = set(got["named"])
    back: List[int] = []
    for i, why, share in got["near"]:
        if why != "touches_a_stem" or float(share) < WI.INSIDE_SHARE_MIN or int(i) in named:
            continue
        # joins a letter of THIS dynamic by ink (the page map's own contact list), never only a stem
        if any(j in named for j in WI._touching(pm, int(i))):
            back.append(int(i))
    if back:
        got["named"] = sorted(named | set(back))
        got["taken_back"] = sorted(set(back))
        ref = dict(got["refused"])
        ref["touches_a_stem"] = [i for i in ref.get("touches_a_stem", []) if i not in set(back)]
        if not ref["touches_a_stem"]:
            ref.pop("touches_a_stem")
        got["refused"] = ref
    return got


def kept_why(own_ink: Mapping[str, Any]) -> str:
    """Why a dynamic's letters could not be named: the refusal that held the most strokes (`name_letters`'s own word), else `no_stroke_in_the_rectangle`."""
    ref = own_ink.get("refused") or {}
    if not ref:
        return "no_stroke_in_the_rectangle"
    return max(sorted(ref), key=lambda k: len(ref[k]))


def filed_dynamic_area(area: Sequence[float], own_ink: Optional[Mapping[str, Any]], pm: Any, boxes_before: Mapping[str, Any],
                       boxes_after: Mapping[str, Any]) -> Tuple[List[float], Dict[str, Any], Dict[str, Any]]:
    """`(the rectangle the dynamic's claim row files, its `own_ink` row, its `boxes_inside`)`. Letters named: the tight bounds of their ink (`word_ink_5c.filed_area`, the OCR
    rectangle kept as `ocr_rect`) and the boxes that stand on the letters. No letter named: the dynamic keeps its old rectangle AND its old `boxes_inside` (nothing is freed
    because nothing was named), `own_ink.how` = `rectangle_kept`, `kept_why` the refusal that held most. A dynamic is never dropped and never re-read here."""
    area = [float(v) for v in area]
    oi = dict(own_ink or {})
    if oi.get("how") == "letters_by_ink" and oi.get("page_strokes"):
        new, row = WI5.filed_area(area, oi, pm)
        return new, dict(row or oi, dynamic_own_ink=True), dict(boxes_after)
    oi["how"] = HOW_KEPT
    oi["kept_why"] = kept_why(oi)
    oi["ocr_rect"] = area
    oi["dynamic_own_ink"] = True
    return area, oi, dict(boxes_before)


def census_key(own_ink: Mapping[str, Any]) -> str:
    """The gather census name of a dynamic's filing: letters named, or the rectangle kept and why."""
    if own_ink.get("how") == HOW_KEPT:
        return "word:dynamic_letters:own_ink_rectangle_kept:%s" % own_ink.get("kept_why")
    return "word:dynamic_letters:own_ink_letters" + (":taken_back" if own_ink.get("taken_back") else "")
