"""Dynamics and direction words."""

from __future__ import annotations

import collections
import contextvars
import itertools
import os
from typing import Any, Dict, List, NamedTuple, Optional, Sequence, Tuple, Set

from ..adjudicate import (Candidate, Checkable, Evidence, Mode, Ruling,
                          decision, is_relocated_copy)
from ..record import ABSTAIN, Kind, Outcome, Q, Scope, Subject
from .. import small_rules as _small_rules                # ROADMAP 2.721 (switch OMR_SMALL_PRINT_RULES, default ON)
from . import structure as _structure


#: The 17 words MusicXML has a `<dynamics>` child element for. Anything else a
#: run spells is `<other-dynamics>`, or nothing.
DYNAMIC_WORDS = frozenset({
    "p", "pp", "ppp", "pppp", "f", "ff", "fff", "ffff",
    "mp", "mf", "sf", "sfz", "fp", "rf", "rfz", "sfp", "fz",
})

#: ROADMAP 2.27c, registry `[C46 + L53]`
#: (`benchmarks/omr-owner-domain-2026-09/PLACEMENT-CONVENTIONS.md`'s
#: Dynamics-letters row). `Q.DYNAMIC_BAND_POSITION` is staff spaces BELOW
#: the HOME cell's own staff's bottom line (`gather._band_offset_spaces`;
#: negative means above the bottom line). Measured over 1246 letters on 18
#: pages of 9 publishers: 73% sit in their OWN staff's band (this project's
#: own dynamics-band study puts that population at +0.0 to +5.6 spaces) and
#: 24% sit in the band of the staff IMMEDIATELY ABOVE home -- "distance
#: exactly 1, no exceptions" -- with a measured EMPTY interval between the
#: two populations of (-3.04, -0.52) spaces (`capture.py`'s own
#: "UNREAD-POSITION Q.DYNAMIC_BAND_POSITION" note). A reading at or above
#: `DYNAMIC_OWN_BAND_MIN_SPACES` is this staff's own; one at or below
#: `DYNAMIC_ABOVE_BAND_MAX_SPACES` is decisively the staff above's; the gap
#: between the two is left exactly where it already stood (CLAUDE.md rule
#: 8, a fallback never turns "cannot tell" into an answer).
DYNAMIC_OWN_BAND_MIN_SPACES = -0.52
DYNAMIC_ABOVE_BAND_MAX_SPACES = -3.04


#: ROADMAP 2.487 (flag `OMR_DYNAMIC_LETTER_SPELLING`, default ON since 2026-12-14). A printed dynamic is spelled from its letters, left to right as they stand, one letter per printed letter.
#: Written out on its own line so the AST scan in `test_flag_default_direction.py` sees this flag's own `os.environ.get`.
DYNAMIC_LETTER_SPELLING_ENV = "OMR_DYNAMIC_LETTER_SPELLING"
#: ROADMAP 2.550 (default ON since 2026-12-15): a dynamic is one mark on the page -- assembled from its letters' ink whichever barline crosses it -- and is written at the note it
#: stands at (STAGED ADJUDICATE `adjudicate_dynamic_anchor` + the EXPORT placement that reads it, `export._relocate_dynamics_to_their_notes`).
DYNAMIC_AT_ITS_NOTE_ENV = "OMR_DYNAMIC_AT_ITS_NOTE"


def dynamic_at_its_note_enabled() -> bool:
    """Default ON (2.550, landed 2026-12-15): off only for 0/false/no/off/empty."""
    return os.environ.get(DYNAMIC_AT_ITS_NOTE_ENV, "1").strip().lower() not in ("0", "", "false", "no", "off")


def dynamic_letter_spelling_enabled() -> bool:
    """Default ON (2.487, landed 2026-12-14): off only for 0/false/no/off/empty."""
    return os.environ.get(DYNAMIC_LETTER_SPELLING_ENV, "1").strip().lower() not in ("0", "false", "no", "off", "")


#: a box that two other, separate letter boxes both stand inside (by this share of their own width) is drawn over those two letters, not a third letter
UNION_INSIDE_SHARE = 0.7
#: the two boxes it covers are separate letters where they overlap each other by no more than this share of the narrower (a printed `ff` overlaps by about half)
UNION_PAIR_MAX_OVERLAP = 0.6
#: after the drop, two boxes of one letter overlapping by more than this share of the narrower are still one letter boxed twice (Litolff p13 s1 staff 4: five boxes over a printed `ff`)
UNION_LEFT_TWIN_OVERLAP = 0.85


def _letter_order_key(e: Tuple[float, float, float, str, Any]) -> Tuple[float, float, float, str]:
    """Order by the box CENTRE, not its left edge. The ink's own x is not in the record (GATHER files height and width of the ink, not where it stands), so the box centre is the
    nearest measure of where the letter is: the s of a printed `sf` is tucked into the foot of the f, so the two boxes start at the same x and the left edge cannot tell which comes first."""
    return ((e[0] + e[1]) / 2.0, e[0], e[1], e[3])


def _spelling_order(run):
    """The letters of ONE assembled run, in the order they stand (box centre). The runs themselves are formed exactly as before, so a letter at another height is never pulled in between."""
    return sorted(run, key=_letter_order_key) if dynamic_letter_spelling_enabled() else run


def _drop_union_boxes(kept: List[Tuple[float, float, float, str, Any]]) -> Tuple[List[Tuple[float, float, float, str, Any]], int]:
    """ROADMAP 2.487. A box wider than one printed letter, with two other letter boxes standing side by side inside it, is drawn over those two letters (the detector boxes the left `f`,
    the right `f` and the pair): it is those two, never a third letter. NEVER: a wide box with fewer than two separate letters in it is a lone wide letter and stays; a letter that is
    the only reading of its ink is never dropped. Pure over the kept letters, in page pixels."""
    out = list(kept)
    dropped = 0
    for e in sorted(kept, key=lambda t: -(t[1] - t[0])):
        sp = (e[4].detail or {}).get("staff_spacing_px")
        if not sp:
            continue
        one = SINGLE_LETTER_MAX_WIDTH_SPACES * float(sp)
        if (e[1] - e[0]) <= one:
            continue
        inside = [o for o in out if o is not e and (o[1] - o[0]) <= one
                  and (min(o[1], e[1]) - max(o[0], e[0])) >= UNION_INSIDE_SHARE * (o[1] - o[0])]
        pair = any(min(a[1], b[1]) - max(a[0], b[0]) <= UNION_PAIR_MAX_OVERLAP * min(a[1] - a[0], b[1] - b[0])
                   for i, a in enumerate(inside) for b in inside[i + 1:])
        if pair:
            out = [o for o in out if o is not e]
            dropped += 1
    if dropped and any(a[3] == b[3] and min(a[1], b[1]) - max(a[0], b[0]) > UNION_LEFT_TWIN_OVERLAP * min(a[1] - a[0], b[1] - b[0])
                       for i, a in enumerate(out) for b in out[i + 1:]):
        return list(kept), 0        # what is left still holds boxes that are one letter boxed twice: cannot tell, so nothing is dropped (rule 8)
    return out, dropped


def _staff_above(subject: Subject) -> Optional[str]:
    """The key of the staff immediately above `subject`'s own staff, in the
    SAME system, or None where there is no staff above (the top staff of a
    system) or the subject carries no staff at all.

    ⚠️ Staff ordinals run top-to-bottom within a system (CLAUDE.md's own
    "staff is the index WITHIN ITS SYSTEM" -- `record.Subject`'s docstring),
    so "immediately above" is `staff - 1`, never a page-wide index.
    """
    staff_sub = subject.at(Kind.STAFF)
    if staff_sub is None or staff_sub.staff is None or staff_sub.staff <= 0:
        return None
    return Subject(Kind.STAFF, page=staff_sub.page, system=staff_sub.system,
                   staff=staff_sub.staff - 1).to_key()


def _staff_it_is_printed_below(row: Any) -> Optional[str]:
    """ROADMAP 2.68, Sean (DECISIONS 2026-10-08, restated 2026-10-09): *"It
    sits below the staff it belongs to."* The key of the staff this letter is
    printed BELOW -- or INSIDE -- read off the letter's own LOCAL positions
    (`local_position_in_staves`: half-steps from the top line of the staff
    above, its own and the staff beneath, each measured against that staff's
    own cell grid at the letter's x, filed by `gather_dynamic_letters`).

    The staff is the LAST one whose top line lies above the letter's centre:
    under staff N and above staff N+1's top line that is N; inside N+1's lines
    it is N+1. Neither distance nor an instrument range enters.

    None where it cannot tell (rule 8): no positions on the row (an older
    record), no position against its own staff, or the letter stands above
    every staff measured -- above a system's first staff there is nothing in
    this system to be below, and the old chain keeps what it had."""
    pos = (row.detail or {}).get("local_position_in_staves")
    if not isinstance(pos, dict) or "0" not in pos:
        return None
    try:
        measured = {int(k): float(v) for k, v in pos.items()}
    except (TypeError, ValueError):
        return None
    reached = [off for off, half_steps in measured.items() if half_steps >= 0.0]
    if not reached:
        return None
    staff = row.subject.at(Kind.STAFF)
    if staff is None or staff.staff is None:
        return None
    return Subject(Kind.STAFF, page=staff.page, system=staff.system,
                   staff=staff.staff + max(reached)).to_key()


#: Two letter boxes overlapping by this share of the SMALLER area are one
#: printed letter cut from two cells (`gather._same_ink_boxes`' own 0.5). Not
#: IoU: the same `f` boxed tall from one cell and as its lower half from the
#: other overlaps at IoU 0.28 (Brahms p0, the oboe's `f legato`) and was kept
#: twice -- `ff`.
SAME_LETTER_SHARE = 0.5


def _same_ink(a: Tuple[float, float, float, float],
              b: Tuple[float, float, float, float]) -> bool:
    ix = min(a[2], b[2]) - max(a[0], b[0])
    iy = min(a[3], b[3]) - max(a[1], b[1])
    if ix <= 0 or iy <= 0:
        return False
    small = max(1.0, min((a[2] - a[0]) * (a[3] - a[1]),
                         (b[2] - b[0]) * (b[3] - b[1])))
    return ix * iy >= SAME_LETTER_SHARE * small


def _has_a_twin_on(rows: Any, staff_key: str, row: Any) -> bool:
    """Is the SAME printed letter also a row cut from `staff_key`'s own cell?
    Then the copy cut from elsewhere is its duplicate. Without a twin it is
    the only evidence the mark exists, and it is moved, not dropped."""
    mine = (row.detail or {}).get("bbox_page_px")
    if not mine or len(mine) != 4:
        return False
    box = tuple(float(v) for v in mine)
    for other in rows:
        if other is row or other.subject.at(Kind.STAFF).to_key() != staff_key:
            continue
        theirs = (other.detail or {}).get("bbox_page_px")
        if theirs and len(theirs) == 4 and _same_ink(
                box, tuple(float(v) for v in theirs)):
            return True
    return False


#: ROADMAP 2.68 (twins). Two boxes of DIFFERENT letter classes are one printed
#: ink only where they are comparable boxes: the shared area must be at least
#: this share of the LARGER one. Measured on Litolff, the `s` of a printed `sf`
#: is a small box (14 x 26 px) tucked inside the `f`'s (42 x 48): shared area
#: 0.05-0.2 of the larger on 84 same-cell pairs, and those are TWO letters
#: (the 37 `sf` of Litolff p2-p3, seen on the print). One `p` boxed also as
#: `dynamicF` shares 0.47-0.99.
SAME_INK_SHARE_OF_LARGER = 0.4

#: ROADMAP 2.68 (twins). The widest ONE printed dynamic letter can be, in staff
#: spaces, and so the widest that two overlapping boxes can span and still be
#: one letter boxed twice. MEASURED: the union of every same-class same-cell
#: overlapping pair on Brahms p0-1 is <= 2.5 spaces except one 14 px sliver
#: pair (29 pairs; Sean's hand-labelled `f` boxes are 2.2 wide); on Litolff the
#: single `f` is 2.5-2.7 wide and the pairs that are the printed `ff` -- two
#: `f` interlocked, their boxes overlapping by HALF the smaller one -- span 3.1
#: to 4.2 (Sean, tile 2: `ff`). A box-overlap test alone cannot tell the two
#: (a first version collapsed Litolff's `ff` to `f`: the ink-sharing and the
#: x-offset of twins and of a real `ff` run continuously 0.0-0.49); how many
#: letters the ink can HOLD can. WHAT WOULD FALSIFY IT: a plate whose single `f`
#: is wider than 2.9 spaces collapsing nothing it should (a double stays), or a
#: printed `ff` set narrower than 2.9 collapsing to `f` -- the first sign is a
#: `letters_same_ink_collapsed` on a bar Sean reads `ff`.
SINGLE_LETTER_MAX_WIDTH_SPACES = 2.9
#: A dynamic letter is at least this tall (spaces); a thinner box is a sliver
#: of one, never a letter of its own (Brahms p1 `p` slivers 14 px = 0.4 spaces).
LETTER_MIN_HEIGHT_SPACES = 0.8


def same_ink_letters(a_box: Sequence[float], a_letter: Optional[str],
                     b_box: Sequence[float], b_letter: Optional[str],
                     spacing: Optional[float]) -> bool:
    """Are these two dynamic-letter boxes ONE printed letter boxed twice?
    (`rest_is_a_duplicate_box`'s principle: one ink, one mark.) Distinct ink
    side by side (`ff`, `fp`, `sf`) is not. `spacing` is the staff spacing in
    page pixels; with none the answer is no (rule 8: cannot tell is not 'same')."""
    if not spacing or spacing <= 0:
        return False
    ix = min(a_box[2], b_box[2]) - max(a_box[0], b_box[0])
    iy = min(a_box[3], b_box[3]) - max(a_box[1], b_box[1])
    if ix <= 0 or iy <= 0:
        return False
    area_a = max(1.0, (a_box[2] - a_box[0]) * (a_box[3] - a_box[1]))
    area_b = max(1.0, (b_box[2] - b_box[0]) * (b_box[3] - b_box[1]))
    if ix * iy < SAME_LETTER_SHARE * min(area_a, area_b):
        return False
    union_w = (max(a_box[2], b_box[2]) - min(a_box[0], b_box[0])) / float(spacing)
    if union_w > SINGLE_LETTER_MAX_WIDTH_SPACES:
        return False                # wider than one letter: it holds two
    if a_letter == b_letter:
        return True
    return ix * iy >= SAME_INK_SHARE_OF_LARGER * max(area_a, area_b)


def _ink_of_letters(ev: Evidence, rows: Sequence[Any], system: Subject) -> Dict[str, Tuple[Any, ...]]:
    """ROADMAP 2.757 (switch `OMR_DYNAMIC_LETTERS_COUNTED_BY_THEIR_INK`, default ON 2027-01-02): letter row id -> the printed letter it stands on (GATHER
    `Q.DYNAMIC_LETTER_INK`: the mark's ink and which of its one, two or three letters, told by the score's own letter models). Two rows with the same value are ONE printed letter, however many
    boxes sit on it. A row the ink could not tell has no entry and is judged by the box rules as before. `{}` with the switch off
    (GATHER then files no such row)."""
    by_key = {p.subject.to_key(): (tuple(p.value), float((p.detail or {}).get("slot_x_page_px") or 0.0))
              for p in ev.rows(Q.DYNAMIC_LETTER_INK, scope=Scope.SELF_AND_DESCENDANTS, subject=system)}
    return {r.id: by_key[r.subject.to_key()] for r in rows if r.subject.to_key() in by_key}


def _boxed_twice(ev: Evidence, rows: Sequence[Any], system: Subject) -> Dict[str, Set[str]]:
    """ROADMAP 2.757 r2 (same switch): letter row id -> ids of the rows GATHER found on the SAME ink as one letter (`dynamic_mark.one_letter_boxed_twice`, filed as
    `same_ink_as` on the box's `Q.DYNAMIC_LETTER_INK` row, told or refused). Needs no score model. `{}` with the switch off."""
    filed = (list(ev.rows(Q.DYNAMIC_LETTER_INK, scope=Scope.SELF_AND_DESCENDANTS, subject=system))
             + list(ev.refusals(Q.DYNAMIC_LETTER_INK, scope=Scope.SELF_AND_DESCENDANTS, subject=system)))
    ids = {r.subject.to_key(): r.id for r in rows}
    out: Dict[str, Set[str]] = {}
    for f in filed:
        here = ids.get(f.subject.to_key())
        for k in (f.detail or {}).get("same_ink_as") or ():
            if here is not None and k in ids:
                out.setdefault(here, set()).add(ids[k])
                out.setdefault(ids[k], set()).add(here)
    return out


def _same_ink_groups(rows: Sequence[Any], ink_of: Optional[Dict[str, Tuple[Any, ...]]] = None,
                     twice: Optional[Dict[str, Set[str]]] = None) -> Dict[str, List[Any]]:
    """row id -> every row (itself included) on the same printed ink, across
    cells and staves of the system.

    ⚠️ A GROUP IS A CLIQUE, NOT A CHAIN. Every member is the same ink as every
    other. Chained (A~B, B~C -> {A, B, C}) it merged the `s` and the `f` of a
    printed `sf` through their twins on the staff beneath (the `s` boxed big
    on one staff, small on the other): 11 Litolff `sf` came out `f`.

    ROADMAP 2.757: `ink_of` (`_ink_of_letters`, empty with the switch off) adds the ink's own answer -- two rows on one letter of one mark are
    one letter, whatever their boxes' widths say. It only ever joins; a row with no entry is judged by its box as before."""
    ink_of = ink_of or {}
    twice = twice or {}
    items = []
    for r in rows:
        box = (r.detail or {}).get("bbox_page_px")
        if box and len(box) == 4:
            b = tuple(float(v) for v in box)
            sp = (r.detail or {}).get("staff_spacing_px")
            if (b[3] - b[1]) < LETTER_MIN_HEIGHT_SPACES * float(sp or 0.0) and r.id not in ink_of and r.id not in twice:
                continue                    # a sliver is nobody's twin
            items.append((r, b, _letter_of(r), float(sp) if sp else None))
    groups: List[List[Tuple[Any, Tuple[float, ...], Optional[str], Optional[float]]]] = []
    for it in items:
        for g in groups:
            if all((it[0].id in ink_of and ink_of[it[0].id] == ink_of.get(m[0].id))
                   or m[0].id in twice.get(it[0].id, ())
                   or same_ink_letters(it[1], it[2], m[1], m[2], it[3] or m[3]) for m in g):
                g.append(it)
                break
        else:
            groups.append([it])
    out: Dict[str, List[Any]] = {}
    for g in groups:
        members = [m[0] for m in g]
        for m in members:
            out[m.id] = members
    return out


#: ROADMAP 2.68 (twins): the ink HEIGHT, in staff spaces, each dynamic letter
#: can have. An `f` rises above the x-height and falls below it; a `p` only
#: falls; `s m z r` are x-height letters. MEASURED, not fitted to a result:
#: Sean's 12 hand-labelled `f` boxes (Brahms 317803 pdf 0) are 2.4-2.6 spaces
#: tall; the `p`s the two plates' detectors agree on, 1.4-2.1. The bands
#: leave a GAP (2.1-2.3) on purpose: an ink in it is read as neither, and the
#: identity abstains. WHAT WOULD FALSIFY IT: a printed `f` under 2.3 spaces
#: (a small-print edition) -- the first sign is `identity_by_ink` choosing `p`
#: for an ink Sean calls `f`.
INK_HEIGHT_BANDS_SPACES: Dict[str, Tuple[float, float]] = {
    "f": (2.3, 5.0),
    "p": (1.4, 2.1),
    "s": (0.0, 1.5), "z": (0.0, 1.5), "m": (0.0, 1.5), "r": (0.0, 1.5),
}


def _identity_of_ink(group: Sequence[Any]) -> Tuple[Optional[str], str, Tuple[str, ...]]:
    """Which letter is ONE ink the detector boxed as one or several classes?
    `(letter | None, how, the letters still possible)`.

    In order: every box agrees -> that letter (`agreed`). They disagree -> the
    ink's own height (`ink_height`): the letters whose band holds it; exactly
    one -> it. Otherwise None -- present, identity abstained (rule 8). The
    detector's SCORE is not consulted: on Brahms p1 it ranks the `f` twin above
    the printed `p` on 8 of the 22 same-ink f/p inks of Brahms p0-1.
    """
    letters = tuple(sorted({_letter_of(r) for r in group if _letter_of(r)}))
    if len(letters) == 1:
        return letters[0], "agreed", letters
    heights = [float(r.detail["ink_height_spaces"]) for r in group
               if (r.detail or {}).get("ink_height_spaces") is not None]
    if not heights:
        return None, "no_ink_measure", letters
    h = max(heights)
    fits = tuple(l for l in letters
                 if INK_HEIGHT_BANDS_SPACES.get(l) is None
                 or INK_HEIGHT_BANDS_SPACES[l][0] <= h <= INK_HEIGHT_BANDS_SPACES[l][1])
    if len(fits) == 1:
        return fits[0], "ink_height", letters
    return (None, "ink_height_fits_none" if not fits else "ink_height_fits_several",
            fits or letters)


#: ROADMAP 2.139 (Sean 2026-10-15, Brahms p24, the plate prints *marc.*, we wrote a
#: blue `dyn.`). DEFAULT OFF. A dynamic LETTER that lies inside a word the OCR read
#: AND the lexicon accepted, in a token that is not a dynamic, and that stands with no
#: letter ink beside it, is dropped as the WORD's letter when it is a letter that is
#: no dynamic on its own (`m`, `r`, `s`, `z`): a lone `p` is piano and a lone `f` is
#: forte (Sean 2026-10-09), nothing else is. The word itself is written by
#: `adjudicate_direction` (a text direction), unchanged. Written out on its own line so
#: the AST scan in `test_flag_default_direction.py` sees this flag's own
#: `os.environ.get`.
DYNAMIC_LEXICON_WORD_ENV = "OMR_DYNAMIC_LEXICON_WORD"


def dynamic_lexicon_word_enabled() -> bool:
    """Default ON (Sean 2026-10-15, ROADMAP 2.139, tiles 8/8); only an explicit off-word disables."""
    return os.environ.get(DYNAMIC_LEXICON_WORD_ENV, "1").strip().lower() not in (
        "0", "", "false", "no", "off")


#: ROADMAP 2.303 PART 1 (flag `OMR_UNREAD_WORD_SIBLING`, default ON since 2026-11-12; Sean 2026-11-11, Litolff p8 `sempre piu p`, P2/P3 bar 12: "it boxes MP, but it's actually a part of the word sempre").
#: Written out on its own line so the AST scan in `test_flag_default_direction.py` sees this flag's own `os.environ.get`.
UNREAD_WORD_SIBLING_ENV = "OMR_UNREAD_WORD_SIBLING"


def unread_word_sibling_enabled() -> bool:
    """Default ON since 2026-11-12 (Sean "Land it", 15 blind tiles, 14 of 15); "0"/"false"/"no"/"off" turns it off."""
    return os.environ.get(UNREAD_WORD_SIBLING_ENV, "1").strip().lower() not in ("0", "false", "no", "off")


#: candidate windows of ONE staff are one text line where their x-ranges overlap by this share of the narrower and their y-ranges by `UNREAD_LINE_Y_SHARE` of the shorter
#: (the reader proposes sibling windows over one printed line: Litolff p8 staff 2, [1510,1718] and [1573,1830] are `sempre piu p` cut by a barline)
UNREAD_LINE_X_SHARE = 0.1
UNREAD_LINE_Y_SHARE = 0.5
#: a READ word on ANOTHER staff of the system is a witness for an unread line where it covers this share of the WITNESS's own width of the line's x-range and the two widths are within these ratios
#: (line width / witness width). A COUNT-FREE, convention-free guess of a cut-off (CLAUDE 4: a cut-off is a measurement): it only ever GUESSES (blue), never reads.
SIBLING_SPAN_SHARE = 0.5
SIBLING_WIDTH_RATIO = (0.7, 1.5)
#: an unread line is a TEXT line only where the DETECTOR (a reader of its own, not the OCR) boxed at least this many dynamic letters inside it; one lone letter is piano (Sean 2026-10-09)
UNREAD_LINE_MIN_LETTERS = 2
#: a candidate whose x-range shares this much of ITS OWN width with a word the same staff READ (y-ranges touching) is that word's own sibling window, not an unread line
#: (Litolff p8 staff 6: the window right of the READ `dimin` is the same marking, and was taking a second `dimin.` in the first build)
UNREAD_OWN_WORD_X_SHARE = 0.2
#: a text line is wider than its detector letters: its width is at least this many times its MEDIAN letter box (a twin box of one letter can be twice as wide). A line a lone dynamic's own pair of boxes makes (Litolff p8 staff 8 bar 17: `pp`, 60 px for
#: letters of 34) is a dynamic, never an unread word (the first build wrote `p` and `unread text` there: a real `pp` lost)
UNREAD_LINE_MIN_WIDTH_LETTERS = 4.0


#: ROADMAP 2.588 (flag `OMR_UNREAD_LINE_PRINTED_LETTERS`, default OFF): an unread text line needs `UNREAD_LINE_MIN_LETTERS` PRINTED letters, not detector boxes. Three twin boxes on the one `p` of
#: Brahms p1 bar 9 (Flute, Oboe) counted as three letters, so that `p` was taken as an unread word and written `A PIZZ.` (blue) from the violins' `A PIZZ.`; the printed `p` was lost.
UNREAD_LINE_PRINTED_LETTERS_ENV = "OMR_UNREAD_LINE_PRINTED_LETTERS"


def unread_line_printed_letters_enabled() -> bool:
    return os.environ.get(UNREAD_LINE_PRINTED_LETTERS_ENV, "0").strip().lower() in ("1", "true", "yes", "on")


def _box_share(a: Sequence[float], b: Sequence[float]) -> float:
    """Share of `a`'s area inside `b`."""
    ix = max(0.0, min(a[2], b[2]) - max(a[0], b[0]))
    iy = max(0.0, min(a[3], b[3]) - max(a[1], b[1]))
    return (ix * iy) / max(1.0, (a[2] - a[0]) * (a[3] - a[1]))


def unread_text_lines(ev: Evidence, system: Subject) -> List[Dict[str, Any]]:
    """The UNREAD TEXT LINES of `system` (ROADMAP 2.303 part 1): candidate boxes the text reader proposed on one staff that no READ word of that staff covers, merged where windows
    overlap, that hold at least `UNREAD_LINE_MIN_LETTERS` detector dynamic letters. Each: `box` (page px), `staff` (key), `home_cell` (the cell of its leftmost candidate), `letters` (row ids),
    `witness` (a READ word of another staff of the system at the same x-extent: `{text, box, staff, row}`, or None) and `witness_texts` (every distinct text that qualified).
    PURE over the record; empty when nothing qualifies. Never reads the lexicon, never touches `_prepare`."""
    cands = []
    for a in ev.refusals(Q.DIRECTION_WORD, scope=Scope.SELF_AND_DESCENDANTS, subject=system):
        d = a.detail or {}
        bb = d.get("bbox_page_px")
        if a.reason != ABSTAIN.NO_READING or not (isinstance(bb, (list, tuple)) and len(bb) == 4):
            continue
        cands.append(dict(box=[float(v) for v in bb], staff=a.subject.at(Kind.STAFF).to_key(), cell=a.subject.cell, id=a.id))
    if not cands:
        return []
    read = []
    for w in ev.rows(Q.DIRECTION_WORD, scope=Scope.SELF_AND_DESCENDANTS, subject=system):
        bb = (w.detail or {}).get("bbox_page_px")
        if isinstance(bb, (list, tuple)) and len(bb) == 4 and isinstance(w.value, str) and w.value.strip():
            read.append(dict(box=[float(v) for v in bb], staff=w.subject.at(Kind.STAFF).to_key(), text=str(w.value), row=w.id))
    cands = [c for c in cands if not any(
        r["staff"] == c["staff"] and min(c["box"][3], r["box"][3]) > max(c["box"][1], r["box"][1])
        and min(c["box"][2], r["box"][2]) - max(c["box"][0], r["box"][0]) >= UNREAD_OWN_WORD_X_SHARE * (c["box"][2] - c["box"][0]) for r in read)]
    # merge windows of one staff into lines
    lines: List[Dict[str, Any]] = []
    for c in sorted(cands, key=lambda c: (c["staff"], c["box"][0])):
        for ln in lines:
            if ln["staff"] != c["staff"]:
                continue
            b = ln["box"]
            ox = min(b[2], c["box"][2]) - max(b[0], c["box"][0])
            oy = min(b[3], c["box"][3]) - max(b[1], c["box"][1])
            if (ox >= UNREAD_LINE_X_SHARE * min(b[2] - b[0], c["box"][2] - c["box"][0])
                    and oy >= UNREAD_LINE_Y_SHARE * min(b[3] - b[1], c["box"][3] - c["box"][1])):
                ln["box"] = [min(b[0], c["box"][0]), min(b[1], c["box"][1]), max(b[2], c["box"][2]), max(b[3], c["box"][3])]
                if c["box"][0] < ln["_left"]:
                    ln["_left"], ln["home_cell"] = c["box"][0], c["cell"]
                ln["candidates"].append(c["id"])
                break
        else:
            lines.append(dict(box=list(c["box"]), staff=c["staff"], home_cell=c["cell"], _left=c["box"][0], candidates=[c["id"]]))
    letters = [(r, [float(v) for v in (r.detail or {})["bbox_page_px"]]) for r in
               ev.rows(Q.DYNAMIC_LETTER, scope=Scope.SELF_AND_DESCENDANTS, subject=system)
               if len(((r.detail or {}).get("bbox_page_px")) or ()) == 4]
    out = []
    for ln in lines:
        inside = [r for r, b in letters if _box_share(b, ln["box"]) >= INSIDE_READ_WORD_SHARE]
        ln["letters"] = [r.id for r in inside]
        if len(inside) < UNREAD_LINE_MIN_LETTERS:
            continue
        if unread_line_printed_letters_enabled():
            _gm = _same_ink_groups(inside)
            if len({frozenset(g.id for g in (_gm.get(r.id) or [r])) for r in inside}) < UNREAD_LINE_MIN_LETTERS:
                continue                    # one printed letter boxed several times (twin boxes) is one letter, and one lone letter is a dynamic
        _widths = sorted(b[2] - b[0] for r, b in letters if r in inside)
        if (ln["box"][2] - ln["box"][0]) < UNREAD_LINE_MIN_WIDTH_LETTERS * _widths[len(_widths) // 2]:
            continue
        wid = ln["box"][2] - ln["box"][0]
        # SIBLING READINGS: a READ word of another staff at the same x-extent, compared WITHOUT its dynamic tokens at either end (`f espr. e legato` and `espr. e legato` are one marking: the
        # dynamic is the dynamic reader's -- Sean 2026-10-08 "read the dynamic glyph and the word separately, then JOIN them")
        from ...direction_lexicon import _DYNAMIC_LETTERS, _normalise
        texts: Dict[str, Dict[str, Any]] = {}
        lead_n = trail_n = 0
        for r in read:
            if r["staff"] == ln["staff"]:
                continue
            rw = max(1.0, r["box"][2] - r["box"][0])
            ox = min(ln["box"][2], r["box"][2]) - max(ln["box"][0], r["box"][0])
            if not (ox >= SIBLING_SPAN_SHARE * rw and SIBLING_WIDTH_RATIO[0] <= wid / rw <= SIBLING_WIDTH_RATIO[1]):
                continue
            toks = r["text"].split()
            i, j = 0, len(toks)
            while i < j and _normalise(toks[i]) in _DYNAMIC_LETTERS:
                i += 1
            while j > i and _normalise(toks[j - 1]) in _DYNAMIC_LETTERS:
                j -= 1
            if i == j:
                continue                    # the reading is a bare dynamic: no word to witness
            core = " ".join(toks[i:j])
            groups_ = _term_groups(core)
            from ... import musical_terms as _MT
            if groups_ and all(_MT.is_heading(m.term) for m in groups_[0]):
                continue                    # a movement / tempo heading (`Adagio.`) is printed once above a system, not on every staff: it witnesses nothing (Litolff p9 staff 5)
            # readings that differ only in WHERE the OCR put a space (`pesan te` / `pesante`, Brahms p4) are one reading; the one with the fewest tokens is written
            fold = "".join(core.lower().split())
            if fold not in texts or len(core.split()) < len(texts[fold]["core"].split()):
                texts[fold] = dict(r, core=core)
            lead_n = max(lead_n, sum(len(_normalise(t)) for t in toks[:i]))
            trail_n = max(trail_n, sum(len(_normalise(t)) for t in toks[j:]))
        ln["witness_texts"] = sorted(texts)
        # two different readings of the marking: cannot tell, the line stays UNREAD (rule 8)
        one = next(iter(texts.values())) if len(texts) == 1 else None
        ln["witness"] = None if one is None else {"text": one["core"], "box": one["box"], "staff": one["staff"], "row": one["row"], "full_text": one["text"]}
        # THE LETTERS THE LINE WITHHOLDS (ids of every box). A letter group is one printed letter (twin boxes). WITH a witness the sibling's text says how many letters at each end are its dynamic
        # tokens: those groups keep their own ink as the dynamic, every other letter is the word's (Sean 2026-10-09 "only if it makes a word we know"). WITHOUT one only a letter with ink on BOTH
        # sides (the 2.68 convention); a letter at an end may be the line's own dynamic and stays what the detector said.
        gm = _same_ink_groups(inside)
        groups: Dict[frozenset, List[Any]] = {}
        for r in inside:
            groups.setdefault(frozenset(g.id for g in (gm.get(r.id) or [r])), []).append(r)
        ordered = sorted(groups.values(), key=lambda g: min(float(x.detail["bbox_page_px"][0]) for x in g))
        withheld_ids = set()
        if ln["witness"] is not None:
            keep = ordered[:lead_n] + (ordered[len(ordered) - trail_n:] if trail_n else [])
            kept_ids = {x.id for g in keep for x in g}
            withheld_ids = {r.id for r in inside if r.id not in kept_ids}
        else:
            for g in ordered:
                if any(_letter_inside_a_line(n.value) for x in g for n in ev.rows(Q.DYNAMIC_LETTER_NEIGHBOURS, subject=x.subject)[-1:]):
                    withheld_ids |= {x.id for x in g}
        ln["withhold_ids"] = withheld_ids
        ln["withheld"] = len(withheld_ids)
        ln.pop("_left", None)
        out.append(ln)
    return out


def _letter_inside_a_line(sides) -> bool:
    """Letter ink on BOTH sides of the letter. A letter at an END of an unread line (the `p` of `p dolce`, the `f` of `f espr.`, the final `p`) may be the line's own dynamic, so it stays what the detector
    said (rule 8): the first build withheld those too and took real `p` / `f` of Brahms `p dolce sempre`, `p marc.`, `f espr. e legato` (tiles, 2026-11-11)."""
    return isinstance(sides, dict) and bool(sides.get("left")) and bool(sides.get("right"))


def letter_in_unread_line(row: Any, lines: Sequence[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    """The unread line holding this detector letter (its box mostly inside the line's), else None."""
    bb = (row.detail or {}).get("bbox_page_px")
    if not (bb and len(bb) == 4):
        return None
    for ln in lines:
        if row.id in ln["letters"]:
            return ln
    return None


#: the single letters that are a whole dynamic on their own
_LONE_DYNAMIC_LETTERS = frozenset({"p", "f"})


def _lone_letter_of_a_lexicon_word(row: Any) -> bool:
    """Is this letter one that cannot be a dynamic by itself (so, standing alone
    inside a known word's non-dynamic token, it belongs to the word)?"""
    letter = _letter_of(row)
    return bool(letter) and letter.lower() not in _LONE_DYNAMIC_LETTERS


def _letter_of(row: Any) -> Optional[str]:
    letter = row.detail.get("letter")
    if letter:
        return str(letter)
    value = str(row.value or "")
    return value.replace("dynamic", "").lower() or None


def _geometry(row: Any) -> Optional[Tuple[float, float, float]]:
    """`(x0, x1, y_center)` in PAGE pixels, or None if this row has no page box.

    ⚠️ A row without a page box is NOT silently placed in the cell frame. The
    two frames differ by the cell's padding, which is 4 to 6 staff spaces
    depending on how crowded the staff's neighbours are -- so mixing them would
    move a letter's position with the page's crowding rather than with the ink.
    A run assembled from a mixture would be assembled in no frame at all.
    """
    box = row.detail.get("bbox_page_px")
    if not box or len(box) != 4:
        return None
    return float(box[0]), float(box[2]), (float(box[1]) + float(box[3])) / 2.0


def _canonical_grand_staff_owner(ev: Evidence, owned_by: str) -> str:
    """ROADMAP 2.27d, Sean, DECISIONS 2026-09-29 ("build anyway"):
    *"a dynamic between its two staves belongs to BOTH staves (the part),
    not one."* `owned_by` is `Q.GLYPH_OWNER`'s answer for one CONTESTED
    letter -- ink caught by BOTH staves' padded cells, which is exactly
    what makes it "between" them rather than merely detected once (an
    UNCONTESTED letter never reaches this function -- see the call site,
    inside `adjudicate_dynamic` below).

    On a DECIDED brace pair this rewrites that answer to the pair's own
    canonical member -- by convention the staff with the SMALLER staff
    ordinal (the upper of the two, matching where a shared MusicXML
    `<staves>` direction is filed by convention) -- so the SAME letter is
    filed ONCE, on ONE staff: this function is pure and deterministic in
    `owned_by`, so BOTH staves of the pair compute the identical canonical
    answer when their own `adjudicate_dynamic` calls it, and the existing
    `is_relocated_copy` dedupe (below) drops the copy cut from the other
    cell exactly as it already drops a same-staff duplicate detection.

    Off a decided brace (`grand_staff_partner_staff` returns `None`) this
    returns `owned_by` unchanged -- inert on every orchestral system, and
    on any letter that was never contested in the first place.

    ⚠️ A SEPARATE FUNCTION, DELIBERATELY, so 2.27c's own edit to the band
    rule in this same file touches neither this branch nor its call site.

    ⚠️ THE CHEAP HALF OF THE GATE IS READ DIRECTLY, HERE, ON PURPOSE: the
    common case on every orchestral system is that `owned_by`'s own SYSTEM
    never decides `Q.GROUP_SYMBOL` "brace" at all, so checking that (and
    `owned_by`'s own `Q.STAFF_GROUP`) before ever asking `structure` to
    enumerate the system's other staves is a real short-circuit, not
    ceremony -- and it is what makes `wants`' declaration of the two
    quantities true of THIS file's own body, not only of `structure.py`'s.
    """
    home_sub = Subject.from_key(owned_by)
    brace = ev.verdict(Q.GROUP_SYMBOL, subject=home_sub.at(Kind.SYSTEM))
    if brace is None or brace.value != "brace":
        return owned_by
    own_group = ev.verdict(Q.STAFF_GROUP, subject=home_sub)
    if own_group is None or own_group.value is None:
        return owned_by
    partner = _structure.grand_staff_partner_staff(ev, owned_by)
    if partner is None:
        return owned_by
    a = Subject.from_key(owned_by)
    b = Subject.from_key(partner)
    return owned_by if a.staff <= b.staff else partner


@decision(
    quantity=Q.DYNAMIC,
    checkable=Checkable.UNCHECKABLE,
    # ⚠️ 2.27d adds `Q.GROUP_SYMBOL`/`Q.STAFF_GROUP` (grand-staff canonical
    # owner); 2.27c adds `Q.DYNAMIC_BAND_POSITION` (the band rule for an
    # UNCONTESTED letter). Two separate branches below.
    composed_from=(Q.DYNAMIC_LETTER, Q.GLYPH_OWNER, Q.DYNAMIC_BAND_POSITION,
                   Q.DYNAMIC_IS_NOT_A_DYNAMIC, Q.GROUP_SYMBOL, Q.STAFF_GROUP,
                   Q.DIRECTION_WORD, Q.DYNAMIC_LETTER_NEIGHBOURS, Q.DYNAMIC_LETTERS_INK,
                   Q.DYNAMIC_PAGE_READ, Q.DYNAMIC_LETTER_INK),
    scope=Kind.CELL,
    # ⚠️ ROADMAP 2.68 adds `Q.DIRECTION_WORD` and `Q.DYNAMIC_LETTER_NEIGHBOURS`:
    # a letter AMONG letters that make a KNOWN word is that word's letter
    # (`_is_a_letter_of_a_known_word`).
    wants=(Q.DYNAMIC_LETTER, Q.GLYPH_OWNER, Q.DYNAMIC_BAND_POSITION,
           Q.DYNAMIC_IS_NOT_A_DYNAMIC, Q.GROUP_SYMBOL, Q.STAFF_GROUP,
           Q.DIRECTION_WORD, Q.DYNAMIC_LETTER_NEIGHBOURS, Q.DYNAMIC_LETTERS_INK,
                   Q.DYNAMIC_PAGE_READ, Q.DYNAMIC_LETTER_INK),
    # ⚠️ The subjects are the cells `Q.DYNAMIC_LETTER` speaks about --
    # OBSERVATIONS AND ABSTENTIONS ALIKE, because `subjects_for` reads
    # `log.all_rows()` and an abstention is a row. That is what makes this
    # compose with `gather_dynamic_letters` writing a row for EVERY cell: a
    # bar holding no letter of its own still has a subject, so a letter that
    # ownership moves onto it has somewhere to land.
    subjects_from=Q.DYNAMIC_LETTER,
    # ⚠️ Union of both sessions' reasons. `no_page_frame` and
    # `reader_unavailable` are declared and not currently raised -- declaring
    # a reason the code can reach is cheap; discovering one it cannot name is
    # not.
    reasons=("spelled", "unspellable", "no_letters", "no_page_frame",
             "owned_elsewhere", "reader_unavailable", "read_once_from_the_page"),
    mode=Mode.ADDITIVE,
)
def adjudicate_dynamic(ev: Evidence) -> Ruling:
    """Join dynamic letters into the words this cell's staff actually carries.

    ⚠️ **THE FIX IS THE OWNERSHIP QUERY, NOT THE SPELLING.**
    `export.measure_dynamics` uses NO VERTICAL INFORMATION AT ALL: it reads the
    detections of ONE measure dict and joins them by x-adjacency. Measured over
    1246 letters on 18 pages of 9 publishers, 73% of letters stand in their own
    staff's band and **24% in the band of the staff IMMEDIATELY ABOVE** --
    distance exactly 1, no exceptions -- because a measure cell is the staff
    plus four to six staff spaces of air and that air is where the neighbour
    prints its dynamics.

    ⚠️ **AND A BAND GATE IS THE WRONG FIX, MEASURED.** Dropping out-of-band
    letters under-emits on both arms (0.63 engraved, 0.59 scanned), because
    **83% of re-attributed letters are the target staff's SOLE evidence** --
    the mark exists once, in the wrong cell, and it is sole evidence *because
    `_dedupe_cross_staff_detections` already deleted the twin by distance*. A
    gate deletes it a second time. So this asks ownership rather than a
    threshold; that adjudicator already exists and already has a ladder /
    range / distance tier stack, and nothing here re-implements it.

    ⚠️⚠️ **THAT MEASUREMENT IS THE LEGACY PATH'S AND ITS CONCLUSION DOES NOT
    CARRY HERE — CORRECTED 2026-09-11.** The sole-evidence case exists there
    *because the dedupe ran first*. On this path it did not, so the twin is
    still on the record, and a letter this staff is handed from another cell
    is a SECOND COPY of a letter this staff already has. Keeping it is how one
    printed `ff` reached the file as `ffff`. Worse, the rescue the paragraph
    above credits is **structurally unreachable here**: `glyph_owner`'s domain
    is `subjects_from=Q.GLYPH_BAND_DISTANCE`, the CONTESTED population, so a
    letter with no twin is never offered to another staff at all — its verdict
    names its own staff, `reason="no_contest"`, and it stays where it was cut.

    So a letter belongs to this cell when the ownership verdict names this
    cell's STAFF **and it was cut from this staff** — a letter cut from here
    and owned elsewhere is dropped as the neighbour's, and a letter cut
    elsewhere and owned here is dropped as this staff's own duplicate. The two
    drops are reported apart (`letters_moved_out`,
    `letters_dropped_as_duplicate`) because only the second is redundant.

    ⚠️⚠️ ROADMAP 2.27c: `Q.GLYPH_OWNER` NAMES NOTHING FOR THE UNTWINNED CASE,
    AND `Q.DYNAMIC_BAND_POSITION` IS WHAT SPEAKS THERE. `glyph_owner` only
    ever sees the CONTESTED population (`subjects_from=Q.GLYPH_BAND_
    DISTANCE`); a letter whose twin was never independently re-detected in
    the neighbour's own cell reaches this decision as `owner is None`, and
    the code above falls back to `home` unchanged -- which is right for the
    73% that really are home's own, and wrong for the 24% that are not.
    `Q.DYNAMIC_BAND_POSITION` is a SEPARATE, independently-scored reading
    (`READERS.GEOMETRY`, promoted rather than folded into the letter's own
    detector term -- CLAUDE.md's `correlated_groups` rule: "a second witness
    needs its own quantity and its own reader") of exactly the offset the
    band study measured. Only where `Q.GLYPH_OWNER` gave no decisive answer
    is it consulted, and only its own DECISIVE zone moves anything: a
    reading at or below `DYNAMIC_ABOVE_BAND_MAX_SPACES` reassigns `owned_by`
    to the staff immediately above home; the gap between the two measured
    populations, and a home staff with no staff above it, are left exactly
    as `home` already had them. This never overrides a `Q.GLYPH_OWNER`
    verdict that IS decided -- that query runs first and, where it names a
    staff, `owned_by` already differs from `home` before this is reached.

    ⚠️⚠️ ROADMAP 2.68, SEAN (DECISIONS 2026-10-08/09): *"It sits below the
    staff it belongs to."* The three paragraphs above are the FALLBACK. Where
    GATHER filed the letter's LOCAL positions against its neighbours' staves
    (`local_position_in_staves`), the staff it is printed below (or inside) is
    its owner and `Q.GLYPH_OWNER` is not asked: measured on the 10-09 small
    re-gather, 43 of 213 kept Litolff letters and 23 of 94 Brahms ones stood
    under the staff above their cell and the contest gave them to the staff
    beneath by `distance` (3.29 vs 3.02 spaces), `range_veto` (an instrument
    range has no say over a dynamic) or `tied`, and the 2.27c band rule that
    should have caught the rest reads a quantity gathered only under an OFF
    flag. Such a letter is a duplicate only where the same ink is also a row
    of the owner's own cell (`_has_a_twin_on`); otherwise it is the mark's
    sole evidence and MOVES. Not decided (and left to the chain): no
    positions, or above a system's first staff.

    ⚠️ **THE ASSEMBLY RULE IS DELIBERATELY THE EXPORTER'S, UNCHANGED**, so
    that the only difference between this and the shipped path is the
    ownership query and the frame. It is not a good rule: measured on the
    committed Brahms 1 transcription it produces `ppmsf` and `ppzmf` -- five
    letters run together, which no dynamic is -- and re-assembling on the
    MEDIAN letter width instead of the max moves kept runs 159 -> 162 and
    leaves those intact, so the max is not the fault. Changing it is a
    separate, measurable question and this records what a change would need:
    every run carries its own `band_offsets`, the vertical positions in the
    STAFF's frame that the exporter has never had.

    ⚠️ **AN UNSPELLABLE RUN IS `narrow`, NOT `abstain`.** "There is a mark here
    and I cannot spell it" is a different answer from "I saw nothing", and it
    is the answer for the dominant failure -- a lone `s` is an `sf` whose `f`
    was not detected. The candidates are every dynamic word the run could still
    become, which is exactly what a consumer needs to decide whether the
    agreed prefix is worth exporting (`export._partial_dynamic_word`).
    """
    mine = ev.subject.at(Kind.STAFF).to_key()
    system = ev.subject.at(Kind.SYSTEM)

    # ⚠️ Queried across the SYSTEM, not this cell, because ownership can carry
    # a letter INTO this staff from the cell above it. Filtering afterwards on
    # the owner verdict and the measure index is what makes that safe.
    rows = ev.rows(Q.DYNAMIC_LETTER, scope=Scope.SELF_AND_DESCENDANTS,
                   subject=system)
    if not rows:
        # ⚠️ THE THREE-STATE DISTINCTION, AT THE ONE PLACE IT DECIDES SOMETHING.
        # "The reader looked at this system and found no dynamic letter" is a
        # DECISION that this cell carries none. "No reader ran" is not, and
        # returning an empty word list for it would manufacture a fact out of
        # a missing rung -- exactly what `State.DECLINED` exists to prevent.
        blocked = [a for a in ev.refusals(
            Q.DYNAMIC_LETTER, scope=Scope.SELF_AND_DESCENDANTS, subject=system)
            if a.reason in (ABSTAIN.READER_UNAVAILABLE,
                            ABSTAIN.NOT_IMPLEMENTED)]
        if blocked:
            return Ruling.abstain(ABSTAIN.READER_UNAVAILABLE,
                                  blocked_rows=len(blocked))
        # ROADMAP 2.710 r2 (switch OMR_LETTER_MOLDS_FILL, ON since landing run 16): a system with no detector letter box may still hold a dynamic GATHER read
        # whole from its own ink by this score's own mold (`gather.gather_letter_mold_fills`, a `Q.DYNAMIC_PAGE_READ` row of reader `letter_molds`).
        # The page read speaks for the bar exactly as it does where letters were boxed (connect, never guess); with no fill owned by the bar, today's
        # answer stands.
        filled = _letter_mold_bar_reading(ev, system)
        if filled:
            return _ruling_from_the_page_read(filled, rows, None)
        return Ruling(value=[], reason="no_letters",
                      detail={"letters": 0, "scope": "system"})

    # ROADMAP 2.665 (switch OMR_DYNAMIC_READ_ONCE_FROM_THE_PAGE, default ON, landed 2026-12-26): where the page-wide read (GATHER `Q.DYNAMIC_PAGE_READ`) speaks for
    # EVERY letter that could reach this bar, the bar's dynamics are the page read's, INSTEAD of the per-bar box rules below; where any of
    # them was silent, everything below decides the bar exactly as today (connect, never guess).
    # r2: the per-bar box rules still read the bar, as a SECOND witness: a word they also spell, read by them without an ink guess, is
    # READ; a word only the page's ink spells is GUESSED (blue, both candidates).
    from .. import dynamic_page_read as _dpr
    from .. import dynamic_mark as _dmk
    # ROADMAP 2.694 (switch OMR_ONE_DYNAMIC_READ_WHOLE, ON since landing run 13): the rows are `dynamic_mark`'s in place of 2.665's, the same connection
    if _LETTER_INK.get() is None and any(r.subject.cell == ev.subject.cell for r in rows
                                         if r.id in _ink_of_letters(ev, rows, system) or r.id in _boxed_twice(ev, rows, system)):
        return _counted_by_ink_unless_a_word_runs_on(ev, rows, system)

    if (_dpr.enabled() or _dmk.enabled()) and not _BOXES_ONLY.get():
        page_rows = (list(ev.rows(Q.DYNAMIC_PAGE_READ, scope=Scope.SELF_AND_DESCENDANTS, subject=system))
                     + list(ev.refusals(Q.DYNAMIC_PAGE_READ, scope=Scope.SELF_AND_DESCENDANTS, subject=system)))
        got = _dpr.bar_reading(page_rows, rows, ev.subject.at(Kind.CELL).to_key())
        if got is not None and _a_word_holds_it(got, ev, system):
            got = None          # r2: held for Sean (`sempre piu p`, `p cresc.`, `piu f`): today's answer stands
        if got is not None:
            tok = _BOXES_ONLY.set(True)
            try:
                by_boxes = adjudicate_dynamic(ev)
            finally:
                _BOXES_ONLY.reset(tok)
            return _ruling_from_the_page_read(got, rows, by_boxes)

    kept: List[Tuple[float, float, float, str, Any]] = []
    dup_dropped = moved_out = no_frame = not_a_letter = inside_word = 0
    inside_alone = inside_unmeasured = in_a_dynamic_token = 0
    of_lexicon_word = 0
    inside_unread_line = 0
    # ROADMAP 2.303 PART 1 (flag OMR_UNREAD_WORD_SIBLING): the text lines the lexicon refused, where the detector boxed letters
    unread_lines = unread_text_lines(ev, system) if unread_word_sibling_enabled() else []
    # ROADMAP 2.68 (twins): one printed letter boxed twice is ONE letter.
    ink_of = {} if _LETTER_INK.get() == "off" else _ink_of_letters(ev, rows, system)
    twice = {} if _LETTER_INK.get() == "off" else _boxed_twice(ev, rows, system)
    ink_groups = _same_ink_groups(rows, ink_of, twice)
    #: ROADMAP 2.757: the boxes not counted as letters of their own because their ink is a letter already counted (filed, never dropped)
    on_counted_ink: List[str] = []
    seen_ink: set = set()
    alts_of: Dict[str, Tuple[str, ...]] = {}
    #: ROADMAP 2.107: for an UNREAD slot the second look filed (twins of every
    #: letter the library could complete), the letter reader's own score per
    #: letter -- the ink's evidence, the only thing that ranks the candidates.
    alt_scores: Dict[str, Dict[str, float]] = {}
    group_ids: Dict[str, List[str]] = {}
    same_ink_collapsed = identity_by_ink = identity_abstained = 0
    # ⚠️ ROADMAP 2.68: the words the OCR read anywhere on this system, in
    # page pixels -- a second reader (Tesseract/Surya, not the detector).
    word_boxes = [(tuple(float(v) for v in (w.detail or {})["bbox_page_px"]),
                   str(w.value or ""))
                  for w in ev.rows(Q.DIRECTION_WORD,
                                   scope=Scope.SELF_AND_DESCENDANTS,
                                   subject=system)
                  if (w.detail or {}).get("bbox_page_px")]
    # ROADMAP 2.756 rule 4 (switch OMR_KNOWN_WORD_LETTER_IS_NO_DYNAMIC): the bar's dynamic rule also hears the words known by their shape (`word_there`: no direction-word row
    # is written for them until after the last page), and a letter the page read gave to a known word stays the word's -- never the reader's own guess that letters are a `tr`
    from .. import page_words as _page_words
    given_to_a_word: set = set()
    if _page_words.no_dynamic_enabled():
        word_boxes += [(tuple(float(v) for v in (w.detail or {})["bbox_page_px"]), str(w.detail["word_there"]))
                       for w in ev.refusals(Q.DIRECTION_WORD, scope=Scope.SELF_AND_DESCENDANTS, subject=system)
                       if (w.detail or {}).get("word_there") and (w.detail or {}).get("bbox_page_px")]
        given_to_a_word = {k for r in ev.rows(Q.DYNAMIC_PAGE_READ, scope=Scope.SELF_AND_DESCENDANTS, subject=system)
                           if (r.detail or {}).get("kind") == "word" and (r.detail or {}).get("why") == "a_letter_of_a_word_the_word_reader_read"
                           for k in (r.detail or {}).get("letters") or ()}
    grand_staff_shared = 0
    placed_below_n = 0
    from .. import claims as _claims
    word_letter_on = _claims.word_letter_not_dynamic_enabled()
    letters_of_the_word = 0
    for row in rows:
        if row.subject.cell != ev.subject.cell:
            continue
        # ⚠️⚠️ ROADMAP 3.4g — A REFUSED LETTER IS NOT SPELLED. One spurious
        # `f` beside a real one is the difference between `f` and `ff`, which
        # is the exact fault the `dup_dropped` branch below was written for,
        # arriving by the other door: there the second `f` is a TWIN of real
        # ink, here it is ink that is not a letter at all. Counted in
        # `detail` rather than dropped silently, so a word that lost a letter
        # can be traced to the refusal that took it.
        refused = ev.verdict(Q.DYNAMIC_IS_NOT_A_DYNAMIC, subject=row.subject)
        if refused is not None and refused.value is True:
            not_a_letter += 1
            continue
        home = row.subject.at(Kind.STAFF).to_key()
        owner = ev.verdict(Q.GLYPH_OWNER, subject=row.subject)
        # ⚠️ ROADMAP 2.68, SEAN: a dynamic sits below the staff it belongs to.
        # Where the letter's own LOCAL position says which staff it is below,
        # that is the owner -- `Q.GLYPH_OWNER` (distance, an instrument range,
        # a tie) is not asked, because none of them is a reason to move a
        # dynamic to the staff beneath it.
        placed_below = _staff_it_is_printed_below(row)
        owned_by = (placed_below if placed_below is not None
                    else owner.value if owner is not None and owner.value
                    else home)
        if placed_below is None and owner is not None and owner.value:
            # ⚠️ ROADMAP 2.27d, ONLY THE CONTESTED CASE. `owner` exists
            # here only for a letter `glyph_owner` actually adjudicated --
            # i.e. one BOTH staves' padded cells caught, which is the
            # ink this project's own convention calls "between" them
            # (`PLACEMENT-CONVENTIONS.md`, "Dynamics on a grand staff").
            # An uncontested letter (`owner is None`) is left alone: it
            # was printed once, for one staff, and canonicalising it would
            # RELOCATE a mark CLAUDE.md rule 6 says never to relocate from
            # pad position alone.
            owned_by = _canonical_grand_staff_owner(ev, owned_by)
            grand_staff_shared += (owned_by != (owner.value or home))
        # ⚠️ ROADMAP 2.27c: only where ownership gave NO decisive answer
        # (owned_by fell back to home, above) does the band position get a
        # say, and only in its own DECISIVE zone -- see the docstring.
        moved_by_band = False
        # (Merge of 2.27c with 2.27d: the band rule speaks ONLY where no
        # contest was decided -- `owner` absent or valueless -- so it can
        # never override a decided owner, including a grand-staff one.)
        if (placed_below is None and owned_by == home
                and (owner is None or not owner.value)):
            band_rows = ev.rows(Q.DYNAMIC_BAND_POSITION, subject=row.subject)
            if band_rows:
                offset = float(band_rows[-1].value)
                if offset <= DYNAMIC_ABOVE_BAND_MAX_SPACES:
                    above = _staff_above(row.subject)
                    if above is not None:
                        owned_by = above
                        moved_by_band = True
        if owned_by != mine:
            moved_out += (home == mine)
            continue
        # ⚠️ A BAND-POSITION RESCUE IS NEVER A DUPLICATE. `is_relocated_copy`
        # assumes `owned_by` came from `Q.GLYPH_OWNER`, whose domain is the
        # CONTESTED population -- a decided verdict naming another staff
        # exists only because that staff's own cell independently detected
        # the SAME ink, so `mine` already holds a twin and the copy this
        # `row` names must be dropped. A band-position rescue fires only
        # where `owned_by == home` (owner undecided/absent, i.e. UNCONTESTED
        # by construction) -- there is no twin on `mine` to be a duplicate
        # of, so skipping the check here is not a special case of the rule,
        # it is the rule's own premise not holding.
        if placed_below is not None:
            # a letter placed by its position is a duplicate only where the
            # SAME ink is also a row of this staff's own cell; else it is the
            # sole evidence of the mark and is moved here, not dropped
            if owned_by != home and _has_a_twin_on(rows, owned_by, row):
                dup_dropped += 1
                continue
        elif not moved_by_band and is_relocated_copy(row.subject, owned_by):
            # ⚠️⚠️ A LETTER WHOSE HOME IS ANOTHER STAFF IS A SECOND COPY, NOT
            # A RESCUE, AND THE DOCSTRING ABOVE USED TO CLAIM OTHERWISE.
            # `glyph_owner` speaks only about the CONTESTED population
            # (`subjects_from=Q.GLYPH_BAND_DISTANCE`), so a letter it hands to
            # this staff was detected in this staff's own cell too. Keeping
            # both is how one printed `ff` reached the file as `ffff`: on
            # Litolff Beethoven 5 p1-4 every one of the 21 long f/p words
            # traces to an overlapping letter pair, and 11 `ffff` + 10 `fff`
            # stood on a page Sean says prints only `ff`.
            #
            # The "83% of re-attributed letters are the target staff's SOLE
            # evidence" measurement is the LEGACY path's, where
            # `_dedupe_cross_staff_detections` had already deleted the twin
            # before the letters were read. Here it has not, and the sole-
            # evidence case cannot reach this branch at all: a letter with no
            # twin is uncontested, so its verdict names its own staff and it
            # is never offered to another.
            dup_dropped += 1
            continue
        # (after ownership: counted once, on the staff that keeps the letter)
        if unread_lines and letter_in_unread_line(row, unread_lines) is not None:
            # ROADMAP 2.303 PART 1 (Sean 2026-11-11, "it boxes MP, but it's actually a part of the word sempre"; 2026-10-09 "surrounded by other letters the context solves it"): a letter
            # inside a text line the lexicon REFUSED, with letter ink beside it, is not written as a dynamic -- rule 8, "cannot tell" is not "mp". The line is written as its sibling's
            # word (GUESSED) or marked UNREAD by `adjudicate_direction`. A letter with no ink beside it, or no measurement of it, stays what the detector said.
            # WITH a sibling reading every letter but the ones its dynamic tokens name is the word's; WITHOUT one, only a letter with ink on both sides (`unread_text_lines`).
            if row.id in letter_in_unread_line(row, unread_lines)["withhold_ids"]:
                inside_unread_line += 1
                continue
        if given_to_a_word and any(r.subject.to_key() in given_to_a_word for r in (ink_groups.get(row.id) or [row])):
            letters_of_the_word += 1
            continue
        if word_letter_on and _ink_is_the_words(ev, row, ink_groups.get(row.id) or [row], word_boxes):
            # ROADMAP 2.331 fix A (flag OMR_WORD_LETTER_NOT_DYNAMIC): the letter's INK (every twin box of it at once, as GATHER asks it) is a letter of a read
            # word -- inside it, or its own first/last letter read as that letter -- never a dynamic. A dynamic next to a word (`p cresc.`, `piu p`) is not touched.
            letters_of_the_word += 1
            continue
        if _letter_of_a_known_word(row, word_boxes):
            sides = ev.rows(Q.DYNAMIC_LETTER_NEIGHBOURS, subject=row.subject)
            if not sides:
                # inside a known word, but nobody read the ink beside it:
                # CANNOT TELL, so it stays what the detector said (rule 8)
                inside_unmeasured += 1
            elif _is_a_letter_of_a_known_word(sides[-1].value):
                inside_word += 1
                continue
            else:
                inside_alone += 1
                if (dynamic_lexicon_word_enabled()
                        and _lone_letter_of_a_lexicon_word(row)):
                    # ⚠️ ROADMAP 2.139: a word the lexicon knows is a TEXT
                    # direction (`adjudicate_direction` writes it); its own
                    # letter is not also a dynamic. Counted, never silent.
                    of_lexicon_word += 1
                    continue
        elif _inside_a_read_word(row, word_boxes):
            # inside a read word's box, but the word's own text puts the spot
            # at its dynamic (`f espr.`, `P dolce`), or two readings disagree
            # about it: the dynamic stays
            in_a_dynamic_token += 1
        letter = _letter_of(row)
        geom = _geometry(row)
        group = ink_groups.get(row.id) or [row]
        if len(group) > 1:
            # ⚠️ ROADMAP 2.68 (twins, Sean 2026-10-09: *"many dynamic markings
            # could ... get double boxed"*). Every box on this ink is ONE
            # letter, written once; WHICH letter it is comes from the ink, and
            # where nothing separates the candidates the letter stays present
            # and its identity abstains.
            key = frozenset(r.id for r in group)
            if key in seen_ink:
                same_ink_collapsed += 1
                if row.id in ink_of or row.id in twice:
                    on_counted_ink.append(row.subject.to_key())
                continue
            seen_ink.add(key)
            ident, how, possible = _identity_of_ink(group)
            if any((r.detail or {}).get("how") == "unread" for r in group):
                # ⚠️ ROADMAP 2.107. An UNREAD letter is never resolved by the
                # ink's height or by the lexicon: that would turn "a letter
                # nobody read" into a written word. It stays open, and what
                # ranks its candidates is the reader's own score for each.
                ident, how = None, "unread_slot"
                possible = tuple(sorted({_letter_of(r) for r in group
                                         if _letter_of(r)}))
                alt_scores[row.id] = {
                    _letter_of(r): float(r.score or 0.0) for r in group
                    if _letter_of(r)}
            # the run is ordered and measured by THIS row's own box, not the
            # group's union: a twin boxed bigger would pull the letter under
            # its neighbour (an `s` before an `f` came out `fs`)
            group_ids[row.id] = [r.id for r in group]
            if ident is None:
                identity_abstained += 1
                letter = "?"
                alts_of[row.id] = possible
            else:
                identity_by_ink += (how == "ink_height")
                letter = ident
        if letter is None:
            continue
        if geom is None:
            no_frame += 1
            continue
        kept.append((geom[0], geom[1], geom[2], letter, row))
        placed_below_n += placed_below is not None

    if not kept:
        if no_frame:
            return Ruling.abstain("no_page_frame", letters_without_page_box=no_frame)
        if moved_out:
            return Ruling(value=[], reason="owned_elsewhere",
                          detail={"letters_moved_out": moved_out})
        # ⚠️ ROADMAP 3.4g. A cell whose every letter was REFUSED reports the
        # count rather than reading as a cell nobody found a letter in — the
        # READ / DECLINED distinction, one stage along.
        empty_detail = {}
        if not_a_letter:
            empty_detail["letters_refused_as_not_a_dynamic"] = not_a_letter
        if inside_word:
            empty_detail["letters_inside_a_read_word"] = inside_word
        if of_lexicon_word:
            empty_detail["letters_of_a_lexicon_word"] = of_lexicon_word
        if inside_unread_line:
            empty_detail["letters_inside_an_unread_line"] = inside_unread_line
        if letters_of_the_word:
            empty_detail["letters_of_the_word_ink"] = letters_of_the_word
        return Ruling(value=[], reason="no_letters", detail=empty_detail)

    if dynamic_letter_spelling_enabled():
        kept, union_dropped = _drop_union_boxes(kept)
    else:
        union_dropped = 0
    kept.sort()
    width = max(x1 - x0 for x0, x1, _y, _l, _r in kept) or 1.0

    words: List[Dict[str, Any]] = []
    used: List[str] = []
    run: List[Tuple[float, float, float, str, Any]] = [kept[0]]
    prev_right = kept[0][1]
    for entry in kept[1:]:
        x0, x1, y, _letter, _row = entry
        if x0 - prev_right <= width and abs(y - run[0][2]) <= width:
            run.append(entry)
        else:
            words.append(_close(_spelling_order(run), alts_of, alt_scores))
            run = [entry]
        prev_right = x1
    words.append(_close(_spelling_order(run), alts_of, alt_scores))
    for w in words:
        # ⚠️ KEPT PER RUN AS `letters` (ROADMAP 2.68): `used` flattens every
        # run's letters into one list, and the pairing of a word with ITS
        # dynamic (`consequences.pair_word_and_dynamic`) needs to know which
        # letters -- and so which page boxes -- made which dynamic. A letter
        # boxed twice lists every box on its ink.
        w["letters"] = [i for rid in w.pop("_ids") for i in group_ids.get(rid, [rid])]
        used.extend(w["letters"])

    # ROADMAP 2.644 (switch OMR_DYNAMIC_SPELLED_FROM_ITS_LETTERS_INK, landed ON 2026-12-25): a dynamic is spelled from the letters its own ink shows. Where the
    # ink's spelling (GATHER `Q.DYNAMIC_LETTERS_INK`) and the boxes' spelling agree nothing changes; where they differ the ink's spelling is
    # the word, GUESSED (blue in the file), carrying both candidates (`ink_guess`); where the ink is silent or a never fired the word stands.
    ink_guessed = 0
    from .. import dynamic_letters_ink as _dli
    if _dli.enabled():
        ink_rows = ev.rows(Q.DYNAMIC_LETTERS_INK, scope=Scope.SELF_AND_DESCENDANTS, subject=system)
        if ink_rows:
            key_of = {r.id: r.subject.to_key() for r in rows}
            for w in words:
                others = [key_of[i] for o in words if o is not w for i in o["letters"] if i in key_of]
                guess = _dli.ink_guess_for_word(ink_rows, w, key_of, others)
                if guess is None or guess["chosen"]["value"] not in DYNAMIC_WORDS:
                    continue
                w["ink_guess"] = guess
                w["text"] = guess["chosen"]["value"]
                w["spelled"] = True
                ink_guessed += 1
    unspellable = [w for w in words if not w["spelled"]]
    detail: Dict[str, Any] = {
        "words": words, "letters": len(kept),
        **({"letters_union_box_dropped": union_dropped} if union_dropped else {}),
        "letters_dropped_as_duplicate": dup_dropped,
        "letters_moved_out": moved_out,
        "letters_without_page_box": no_frame,
        # ⚠️ ROADMAP 3.4g. Letters a `Q.DYNAMIC_IS_NOT_A_DYNAMIC`
        # verdict refused, counted so a short word names its cause.
        "letters_refused_as_not_a_dynamic": not_a_letter,
        # ⚠️ ROADMAP 2.68. Letters AMONG letters of a word the OCR read and
        # the lexicon knows: the `p` of `più` boxed as `dynamicP`. Kept: a
        # letter inside such a word's box with no letter beside it (a `p`
        # standing alone is piano -- Sean 2026-10-09), and one whose
        # neighbours were never read.
        "letters_inside_a_read_word": inside_word,
        "letters_alone_inside_a_word_box": inside_alone,
        "letters_inside_a_word_box_unmeasured": inside_unmeasured,
        "letters_at_a_words_dynamic_token": in_a_dynamic_token,
        # ⚠️ ROADMAP 2.139 (flag `OMR_DYNAMIC_LEXICON_WORD`): letters dropped as
        # the letter of a lexicon word, standing alone and no dynamic by themselves.
        "letters_of_a_lexicon_word": of_lexicon_word,
        # ⚠️ ROADMAP 2.27d. Contested letters `_canonical_grand_staff_
        # owner` moved onto this staff (or off it) because they sit
        # between the two staves of a decided brace pair -- zero on every
        # system that never decides `Q.GROUP_SYMBOL` "brace".
        "letters_shared_on_grand_staff": grand_staff_shared,
        # ⚠️ ROADMAP 2.68. Letters kept on the staff they are printed BELOW
        # (Sean 2026-10-09), from their own local positions -- not by the
        # contest, the band flag or the cell they were cut from.
        "letters_placed_below_their_staff": placed_below_n,
        # ⚠️ ROADMAP 2.68 (twins). Boxes dropped because the SAME printed ink
        # was already a letter of this bar (one ink, one letter), the inks
        # whose letter the ink's height settled, and the inks whose identity
        # nothing settled (present, not spelled).
        "letters_same_ink_collapsed": same_ink_collapsed,
        "letters_identity_by_ink_height": identity_by_ink,
        "letters_identity_abstained": identity_abstained,
        "assembly": "x_adjacency_max_letter_width_page_px",
    }
    if inside_unread_line:
        # ROADMAP 2.303 PART 1 (flag OMR_UNREAD_WORD_SIBLING): letters inside a text line the lexicon refused, with letter ink beside them: withheld, never a dynamic.
        detail["letters_inside_an_unread_line"] = inside_unread_line
    if letters_of_the_word:
        # ROADMAP 2.331 fix A: letters whose ink is a read word's own letter (every twin asked at once)
        detail["letters_of_the_word_ink"] = letters_of_the_word
    if on_counted_ink:
        # ROADMAP 2.757: boxes standing on a printed letter already counted (the same letter of the same mark)
        detail["boxes_on_a_letter_already_counted"] = on_counted_ink
    if ink_guessed:
        # ROADMAP 2.644: words whose spelling the dynamic's own ink gave (each carries `ink_guess`; written blue)
        detail["words_spelled_from_their_ink"] = ink_guessed
    if unspellable and not any(w["spelled"] for w in words):
        # ⚠️ Only the whole-cell case narrows. A cell holding one good `ff` and
        # one unspellable `s` has DECIDED something, and reporting it as
        # narrowed would lose the `ff`.
        ranked: Dict[str, float] = {}
        for w in unspellable:
            for c in w["completions"]:
                ranked[c] = max(ranked.get(c, 0.0),
                                (w.get("completion_support") or {}).get(c, 1.0))
        if len(ranked) < 2:
            # a single completion is not a narrowing (`Verdict` needs two); it
            # is still a guess and must not be written plain
            return Ruling.abstain("unspellable", completions=sorted(ranked),
                                  **{k: v for k, v in detail.items()
                                     if k != "completions"})
        return Ruling.narrow(
            [Candidate(value=c, support=ranked[c]) for c in sorted(ranked)],
            reason="unspellable", used=used, **detail)
    return Ruling(value=[w["text"] for w in words if w["spelled"]],
                  reason="spelled", used=tuple(used), detail=detail)


#: ROADMAP 2.757 r2: None outside the comparison; "off" / "on" while the bar is asked without and with the letters' ink count.
_LETTER_INK: "contextvars.ContextVar[Optional[str]]" = contextvars.ContextVar("dynamic_letter_ink_count", default=None)


def _letters_running_into_unread_writing(ev: Evidence, rows: Sequence[Any], system: Subject, ids: Sequence[str]) -> List[str]:
    """ROADMAP 2.757 r2: which of these letters (row ids) has writing running on from it that nothing has read -- the `p` of a `più` no reader
    got. Ink: WHETHER writing runs on beside the letter, and how far off (GATHER `Q.DYNAMIC_LETTER_NEIGHBOURS`). Box, only to say what that writing
    is already known to be: another dynamic letter's box, or a word the text reader read. Neither there -> unread. Pure over the record."""
    def boxes_of(found):
        return [[float(v) for v in (r.detail or {})["bbox_page_px"]] for r in found if len((r.detail or {}).get("bbox_page_px") or ()) == 4]
    words = boxes_of(ev.rows(Q.DIRECTION_WORD, scope=Scope.SELF_AND_DESCENDANTS, subject=system))
    words += boxes_of(a for a in ev.refusals(Q.DIRECTION_WORD, scope=Scope.SELF_AND_DESCENDANTS, subject=system) if (a.detail or {}).get("word_there"))
    boxed = [r for r in rows if len((r.detail or {}).get("bbox_page_px") or ()) == 4]
    letters = [(r.id, [float(v) for v in r.detail["bbox_page_px"]]) for r in boxed]
    printed = _same_ink_groups(boxed, _ink_of_letters(ev, boxed, system), _boxed_twice(ev, boxed, system))

    def unread_beside(row, group, side: str) -> bool:
        """Does writing nothing has read stand on this side of this box? None of the other LETTERS (twins of this one are not another) nor a word there."""
        x0, y0, x1, y1 = (float(v) for v in row.detail["bbox_page_px"])
        sp = float(row.detail.get("staff_spacing_px") or 0.0)
        sides = ev.rows(Q.DYNAMIC_LETTER_NEIGHBOURS, subject=row.subject)
        if not sp or not sides or not isinstance(sides[-1].value, dict):
            return False
        far = sides[-1].value.get(side + "_spaces")
        if not sides[-1].value.get(side) or far is None:
            return False
        spot = (x0 - (float(far) * sp + 2.0)) if side == "left" else (x1 + float(far) * sp + 2.0)
        mid, quarter = (y0 + y1) / 2.0, (y1 - y0) / 4.0
        known = [b for k, b in letters if k not in group] + words
        return not any(b[0] - 2.0 <= spot <= b[2] + 2.0 and b[1] <= mid + quarter and b[3] >= mid - quarter for b in known)

    out = []
    for r in boxed:
        if r.id not in ids:
            continue
        twins = printed.get(r.id) or [r]
        group = {t.id for t in twins}
        # one printed letter is asked once: writing stands beside IT only where every box on it says so (a box cut wide reaches past the letter)
        if any(all(unread_beside(t, group, side) for t in twins) for side in ("left", "right")):
            out.append(r.subject.to_key())
    return out


def _counted_by_ink_unless_a_word_runs_on(ev: Evidence, rows: Sequence[Any], system: Subject) -> Ruling:
    """ROADMAP 2.757 r2 (switch `OMR_DYNAMIC_LETTERS_COUNTED_BY_THEIR_INK`). The bar is asked twice, without and with the ink count. Where the two
    answers are the same, or the count is about letters that stand clear, the ink's answer is taken. NEVER where they differ and a letter of the bar
    has writing running on from it that no reader has read: that letter may be the first of a word (`più f`), a count of the f beside it does not
    say so, and the bar keeps the earlier answer, with why."""
    got = {}
    for arm in ("off", "on"):
        tok = _LETTER_INK.set(arm)
        try:
            got[arm] = adjudicate_dynamic(ev)
        finally:
            _LETTER_INK.reset(tok)
    off, on = got["off"], got["on"]

    def said(r):
        return (r.value, r.reason, [c.value for c in (r.candidates or ())])
    if said(off) == said(on):
        return on
    ids = {i for r in (off, on) for w in (r.detail or {}).get("words") or () for i in (w.get("letters") or ())}
    unread = _letters_running_into_unread_writing(ev, rows, system, ids)
    if not unread:
        return on
    off.detail["letter_ink_count_not_used"] = {"why": "a_letter_of_the_bar_runs_into_writing_nobody_read", "letters": unread}
    return off


#: ROADMAP 2.665 r2: set while `adjudicate_dynamic` asks its own per-bar box rules for the second witness (never the page read again).
_BOXES_ONLY: "contextvars.ContextVar[bool]" = contextvars.ContextVar("dynamic_boxes_only", default=False)


def _a_word_holds_it(got: Sequence[Dict[str, Any]], ev: Evidence, system: Subject) -> bool:
    """ROADMAP 2.665 r2: is a page-read dynamic of this bar a token of a longer word the text reader read whole (`sempre piu p`,
    `p cresc.`, `piu f`)? Those conventions wait for Sean (the lane's held question Q3), so the page read does not speak for such a bar:
    its read ink's centre stands inside a read word's box whose text has two or more tokens, one of them the dynamic itself. NEVER a
    word of one token (`p` read as text is the dynamic itself)."""
    import re as _re_
    boxes = []
    for w in ev.rows(Q.DIRECTION_WORD, scope=Scope.SELF_AND_DESCENDANTS, subject=system):
        b = (w.detail or {}).get("bbox_page_px")
        toks = [_re_.sub(r"[^a-z]", "", t.lower()) for t in str(w.value or "").split()]
        if b and len(b) == 4 and len([t for t in toks if t]) >= 2:
            boxes.append((b, set(toks)))
    for g in got:
        bb = g.get("bbox")
        if not bb or len(bb) != 4:
            continue
        cx, cy = (bb[0] + bb[2]) / 2.0, (bb[1] + bb[3]) / 2.0
        if any(b[0] <= cx <= b[2] and b[1] <= cy <= b[3] and str(g.get("text")) in toks for b, toks in boxes):
            return True
    return False


def _letter_mold_bar_reading(ev: Evidence, system: Subject) -> Optional[List[Dict[str, Any]]]:
    """ROADMAP 2.710 r2 (switch `OMR_LETTER_MOLDS_FILL`, ON since landing run 16): the dynamics this score's own molds read in a bar of a system that holds NO
    detector letter box (`dynamic_page_read.bar_reading` over the system's `letter_molds` page-read rows only, no letter rows), or None: switch
    off, no fill owned by the bar, or a fill that is a token of a longer word the text reader read whole (`_a_word_holds_it`, held for Sean as
    for every page read). Pure over the rows; NEVER reads another reader's page-read row, so 2.665's and 2.694's rules are untouched."""
    from .. import letter_molds as _lm
    from .. import dynamic_page_read as _dpr
    from ..record import READERS as _READERS
    if not _lm.enabled() or _BOXES_ONLY.get():
        return None
    page_rows = [r for r in (list(ev.rows(Q.DYNAMIC_PAGE_READ, scope=Scope.SELF_AND_DESCENDANTS, subject=system))
                             + list(ev.refusals(Q.DYNAMIC_PAGE_READ, scope=Scope.SELF_AND_DESCENDANTS, subject=system)))
                 if getattr(r, "reader", None) == _READERS.LETTER_MOLDS]
    if not page_rows:
        return None
    got = _dpr.bar_reading(page_rows, [], ev.subject.at(Kind.CELL).to_key())
    if not got or _a_word_holds_it(got, ev, system):
        return None
    return got


def _boxes_spell(by_boxes: Optional[Ruling]) -> List[str]:
    """The words the per-bar box rules wrote for the bar WITHOUT an ink guess of their own (2.644's): the boxes' own spelling."""
    if by_boxes is None or not isinstance(by_boxes.value, list):
        return []
    ws = (by_boxes.detail or {}).get("words") or []
    guessed = collections.Counter(str(w.get("text")) for w in ws if isinstance(w, dict) and w.get("ink_guess"))
    out = list((collections.Counter(str(v) for v in by_boxes.value) - guessed).elements())
    return out


def _ruling_from_the_page_read(got: List[Dict[str, Any]], rows: Sequence[Any], by_boxes: Optional[Ruling] = None) -> Ruling:
    """ROADMAP 2.665: the bar's dynamics as the page-wide read gave them (`dynamic_page_read.bar_reading`), in the shape the per-bar words
    have (`detail.words`, each listing its letter rows). r2: the second witness is the bar's own per-bar box ruling (`by_boxes`, the rules
    below the page-read block, asked once more): a word it also writes, without a 2.644 ink guess of its own, is READ; a word only the
    page's ink spells (the boxes said `fp`, the ink two p strokes; an s read from the ink beside a lone f) is GUESSED -- written blue
    carrying both candidates, the 2.644 shape (`ink_guess`). An empty list: every letter that reached this bar was a word's, or another bar's."""
    from .. import dynamic_page_read as _dpr
    id_of = {r.subject.to_key(): r.id for r in rows}
    boxes_all = [str(v) for v in by_boxes.value] if (by_boxes is not None and isinstance(by_boxes.value, list)) else []
    boxes_left = _boxes_spell(by_boxes)
    words: List[Dict[str, Any]] = []
    used: List[str] = []
    for g in got:
        letters = [id_of[k] for k in g["letters"] if k in id_of]
        w: Dict[str, Any] = {"text": g["text"], "spelled": True, "identity": "page_read", "completions": [g["text"]],
                             "x_page": float((g["bbox"] or [0.0])[0]), "n_letters": len(g["text"]), "letters": letters,
                             "page_read_row": g["row"]}
        if g.get("level") is not None:
            # ROADMAP 2.694 (switch OMR_ONE_DYNAMIC_READ_WHOLE): the mark carries its own level -- READ only where its ink and the boxes that
            # pointed at it agree letter by letter at the page's own letter sizes (`dynamic_mark.read_word`), so it is written plain; GUESSED is
            # written blue carrying every candidate the ink left. The bar's per-bar boxes are not a second witness here: the mark's own boxes are.
            if g["text"] in boxes_left:
                boxes_left.remove(g["text"])
            if g["level"] != "read":
                w["ink_guess"] = {"stage": "ADJUDICATE", "rule": "one_dynamic_read_whole", "chosen": {"value": g["text"]},
                                  "candidates": [{"value": c, "support": None, "from": "ink"} for c in (g.get("candidates") or [g["text"]])],
                                  "reading_row": g["row"],
                                  "evidence": "the mark read once, whole, from its own ink: " + str(g.get("why") or "the ink's best spelling"),
                                  "why_guessed": "ink and boxes do not agree letter by letter, or a size or shape test fell short"}
        elif g["text"] in boxes_left:
            boxes_left.remove(g["text"])
        else:
            w["ink_guess"] = {"stage": "ADJUDICATE", "rule": "dynamic_read_once_from_the_page", "chosen": {"value": g["text"]},
                              "candidates": [{"value": g["text"], "support": None, "from": "ink"},
                                             {"value": (" ".join(boxes_all) if boxes_all else None), "support": None, "from": "boxes"}],
                              "reading_row": g["row"],
                              "evidence": "the dynamic's own ink, read once from the page: f and p strokes by their reach against the page's own clear f and p",
                              "why_guessed": "the cuts were set on two plates and looked at on a third: narrowed until another publisher confirms"}
        words.append(w)
        used.extend(letters)
    return Ruling(value=[w["text"] for w in words], reason="read_once_from_the_page", used=tuple(used),
                  detail={"words": words, "letters": len(used), "words_read_once_from_the_page": len(words),
                          "assembly": "page_read_once_from_the_ink", "switch": _dpr.SWITCH})


# ─────────────────────────────────────────────────────────────────────────────
# ROADMAP 2.68: a dynamic mark is anchored to ONE NOTE
# ─────────────────────────────────────────────────────────────────────────────


class OnsetColumn(NamedTuple):
    """The notes (and rests) of ONE staff that sound at one x: a chord is one
    column. `x0`/`x1` are page pixels, `keys` the glyph subject keys, `cell`
    the bar the NOTE is printed in, `carrier` `notehead` or `rest`."""
    x0: float
    x1: float
    keys: Tuple[str, ...]
    cell: int
    carrier: str


class AnchorChoice(NamedTuple):
    column: Optional[OnsetColumn]
    relation: Optional[str]      # "at_note" | "next_onset" | None
    why: Optional[str]           # the reason for None


#: Sean (2026-10-09): *"If it is on a note, it starts on the note."* A mark
#: stands AT a note where its ink overlaps the note's horizontal extent by at
#: least this share of the NOTE's width; a graze under it is the mark standing
#: between. CONVENTION ASSUMED (the share is not measured on a corpus; a
#: quarter of a head is a touch, not a position) / WHAT WOULD FALSIFY IT: Sean
#: calling an `at_note` anchor a mark that stands between two notes, or the
#: reverse -- the finding counts how many anchors flip between 0.0 and 0.5.
AT_NOTE_MIN_OVERLAP = 0.25
#: Two columns whose overlap with the mark is within this share of each other
#: are equally plausible, and the anchor abstains (rule 8).
EQUALLY_PLAUSIBLE_SHARE = 0.8


def anchor_for_extent(x0: float, x1: float,
                      columns: Sequence[OnsetColumn]) -> AnchorChoice:
    """THE ONE RULE (Sean, 2026-10-09): *"If it is on a note, it starts on the
    note. If it's between notes, it impacts the next one coming up. It's meant
    to give the musician a heads up."*

    The mark's ink spans `[x0, x1]` on the page (local by construction: a
    position in page pixels, read off boxes at that x). A column the ink
    overlaps by `AT_NOTE_MIN_OVERLAP` of the column's width is AT it; the one
    with the largest overlap is the anchor, unless a second is within
    `EQUALLY_PLAUSIBLE_SHARE` of it (abstain). Otherwise the mark is BETWEEN:
    the anchor is the first column whose centre lies to the right of the
    mark's centre -- across a barline, whatever cell detected the box or holds
    the note. Nothing following: abstain, and say so.

    This is also the answer to a dynamic printed ON a barline: it is between
    the last note of one bar and the first of the next, so it anchors to the
    next bar's first note and its bar is that note's."""
    ordered = sorted(columns, key=lambda c: (c.x0 + c.x1, c.keys))
    centre = (x0 + x1) / 2.0
    under = []
    for col in ordered:
        overlap = min(x1, col.x1) - max(x0, col.x0)
        width = max(1.0, col.x1 - col.x0)
        if overlap > 0 and overlap >= AT_NOTE_MIN_OVERLAP * width:
            under.append((overlap, col))
    if len(under) > 1:
        # a wide mark (`ff`, `sfz`) can overlap several heads; a dynamic is
        # set CENTRED on the note it belongs to, so the head the mark's own
        # centre stands over is the one it starts on
        centred = [(o, c) for o, c in under if c.x0 <= centre <= c.x1]
        if len(centred) == 1:
            under = centred
    if under:
        under.sort(key=lambda oc: -oc[0])
        best_overlap, best = under[0]
        if len(under) > 1 and under[1][0] >= EQUALLY_PLAUSIBLE_SHARE * best_overlap:
            return AnchorChoice(None, None, "equally_plausible")
        return AnchorChoice(best, "at_note", None)
    for col in ordered:
        if (col.x0 + col.x1) / 2.0 > centre:
            return AnchorChoice(col, "next_onset", None)
    return AnchorChoice(None, None, "no_following_note_in_system")


def _onset_columns(heads: Sequence[Tuple[str, int, str, Tuple[float, float]]]
                   ) -> List[OnsetColumn]:
    """Group `(key, cell, carrier, (x0, x1))` heads into columns: heads whose
    centres stand within half a head's width are one onset (a chord; or a note
    and a rest of another voice at the same x -- the column is then a notehead)."""
    if not heads:
        return []
    widths = sorted(h[3][1] - h[3][0] for h in heads)
    tol = 0.5 * widths[len(widths) // 2]
    cols: List[List[Tuple[str, int, str, Tuple[float, float]]]] = []
    for h in sorted(heads, key=lambda h: (h[3][0] + h[3][1], h[0])):
        cx = (h[3][0] + h[3][1]) / 2.0
        if cols:
            last = cols[-1]
            lcx = sum((m[3][0] + m[3][1]) / 2.0 for m in last) / len(last)
            if abs(cx - lcx) <= tol:
                last.append(h)
                continue
        cols.append([h])
    out = []
    for members in cols:
        out.append(OnsetColumn(
            x0=min(m[3][0] for m in members), x1=max(m[3][1] for m in members),
            keys=tuple(sorted(m[0] for m in members)),
            cell=min(m[1] for m in members),
            carrier="notehead" if any(m[2] == "notehead" for m in members) else "rest"))
    return out


#: Two pieces of ink standing no further apart than this share of a staff
#: space, in two different cells, are touching.
HALVES_TOUCH_SPACES = 0.25


def _join_letter_halves(marks: List[Dict[str, Any]], two_letters: bool = False) -> Tuple[List[Dict[str, Any]], int]:
    """A letter printed ON a barline is cut by it: the left piece is detected
    by the bar before, the right piece by the bar after, and each cell spells
    its own `f` (Litolff p2, staff 3: `f` [762, 774] + `f` [774, 801], one
    printed `f` -- 12 + 27 px). Two single-letter marks of the SAME letter, in
    two different cells, touching, whose union is no wider than one letter can
    be (`SINGLE_LETTER_MAX_WIDTH_SPACES`) are ONE mark. A printed `ff` across a
    barline is two full letters, its union twice that, and stays two."""
    ordered = sorted(marks, key=lambda m: (m["x0"], m["x1"]))
    out: List[Dict[str, Any]] = []
    joined = 0
    for m in ordered:
        prev = out[-1] if out else None
        sp = (prev or {}).get("_sp") or m.get("_sp")
        # ROADMAP 2.757: two bars' marks standing on the SAME printed letters are one mark, whatever their boxes' widths say (one f a barline cuts:
        # the left box and the right box are one piece of ink, one stem). NEVER where either has a letter of its own.
        same_letters = bool(prev is not None and prev["detected_in_cell"] != m["detected_in_cell"] and prev.get("_ink") and prev.get("_ink") == m.get("_ink")
                            and prev["text"] and prev["text"] == m["text"] and len(m["text"]) == len(m["_ink"]))
        if same_letters:
            prev["_cut"] = prev["x1"]
            prev["x0"], prev["x1"] = min(prev["x0"], m["x0"]), max(prev["x1"], m["x1"])
            prev["letters"] = list(prev["letters"]) + list(m["letters"])
            prev["also_detected_in_cell"] = m["detected_in_cell"]
            prev["_sources"] = list(prev.get("_sources") or ()) + list(m.get("_sources") or ())
            joined += 1
            continue
        if (prev is not None and sp and prev["detected_in_cell"] != m["detected_in_cell"]
                and prev["text"] and prev["text"] == m["text"] and len(m["text"]) == 1
                and m["x0"] - prev["x1"] <= HALVES_TOUCH_SPACES * sp
                and (max(m["x1"], prev["x1"]) - min(m["x0"], prev["x0"]))
                <= SINGLE_LETTER_MAX_WIDTH_SPACES * sp):
            prev["_cut"] = prev["x1"]
            prev["x0"], prev["x1"] = min(prev["x0"], m["x0"]), max(prev["x1"], m["x1"])
            prev["letters"] = list(prev["letters"]) + list(m["letters"])
            prev["also_detected_in_cell"] = m["detected_in_cell"]
            prev["_sources"] = list(prev.get("_sources") or ()) + list(m.get("_sources") or ())
            joined += 1
            continue
        if (two_letters and prev is not None and sp and prev["text"] and m["text"]
                and abs(int(prev["detected_in_cell"]) - int(m["detected_in_cell"])) == 1
                and prev["detected_in_cell"] != m["detected_in_cell"]
                and len(prev["text"]) == 1 and len(m["text"]) == 1
                and prev["text"] + m["text"] in DYNAMIC_WORDS
                and m["x0"] - prev["x1"] <= HALVES_TOUCH_SPACES * sp
                and (max(m["x1"], prev["x1"]) - min(m["x0"], prev["x0"]))
                <= 2 * SINGLE_LETTER_MAX_WIDTH_SPACES * sp):
            # ROADMAP 2.550 (flag OMR_DYNAMIC_AT_ITS_NOTE): a printed `ff` / `pp` across a barline is two letters touching, one in each bar's crop;
            # they are ONE dynamic (never `f` in one bar and `f` in the next). Two letters that stand apart, or whose union is no known dynamic, stay two.
            prev["text"] = prev["text"] + m["text"]
            prev["_cut"] = prev["x1"]
            prev["x0"], prev["x1"] = min(prev["x0"], m["x0"]), max(prev["x1"], m["x1"])
            prev["letters"] = list(prev["letters"]) + list(m["letters"])
            prev["also_detected_in_cell"] = m["detected_in_cell"]
            prev["_sources"] = list(prev.get("_sources") or ()) + list(m.get("_sources") or ())
            joined += 1
            continue
        out.append(dict(m))
    return out, joined


@decision(
    quantity=Q.DYNAMIC_ANCHOR,
    checkable=Checkable.UNCHECKABLE,
    composed_from=(Q.DYNAMIC, Q.DYNAMIC_LETTER, Q.GLYPH_BOX, Q.GLYPH_OWNER, Q.DYNAMIC_LETTER_INK,
                   Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, Q.REST_IS_NOT_A_REST),
    scope=Kind.STAFF,
    wants=(Q.DYNAMIC, Q.DYNAMIC_LETTER, Q.GLYPH_BOX, Q.GLYPH_OWNER, Q.DYNAMIC_LETTER_INK,
           Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, Q.REST_IS_NOT_A_REST),
    subjects_from=Q.DYNAMIC_LETTER,
    reasons=("anchored", "some_marks_unanchored", "no_marks"),
    mode=Mode.ADDITIVE,
)
def adjudicate_dynamic_anchor(ev: Evidence) -> Ruling:
    """The ONE note each dynamic mark of this staff starts on.

    Sean (2026-10-09): *"Hairpins and dynamic markings will often cross many
    bars. Can we make dynamics system specific rather than cell specific?"* /
    *"They will still need a single point to start or end - connected to a
    note."* / *"If it is on a note, it starts on the note. If it's between
    notes, it impacts the next one coming up."*

    ⚠️ STAFF-LEVEL, READ ACROSS CELLS. `adjudicate_dynamic` still reads and
    spells per cell (a cell is where a letter was DETECTED and where its
    ownership is settled); this reads the marks it filed on EVERY cell of this
    staff in the system, finds the notes and rests of the staff over the whole
    system, and says which one each mark starts on by `anchor_for_extent`.
    The bar is the NOTE's, so a dynamic printed on a barline belongs to the
    bar it announces, whichever padded cell saw it.

    ⚠️ THE NOTES ARE THIS STAFF'S: `Q.GLYPH_OWNER` (else the cell's own staff),
    minus a head refused as `not a notehead` / a rest refused as `not a
    rest`. A mark with no following note in the system abstains and is counted
    (`marks_without_a_following_note`) -- the next system's first note is not
    this system's evidence.

    ⚠️ NOT YET MOVED OFF THE CELL: `Q.DYNAMIC` itself, and the hairpin
    (`Q.WEDGE_ANCHOR` keeps its own `nearest` start rule, measured 4 of 4 on
    the engraved fixture, until a page with hairpins says Sean's rule differs).
    """
    staff = ev.subject
    mine = staff.to_key()
    system = ev.subject.at(Kind.SYSTEM)

    letter_rows = {r.id: r for r in ev.rows(
        Q.DYNAMIC_LETTER, scope=Scope.SELF_AND_DESCENDANTS, subject=system)}

    # the cells of THIS staff (every cell files a letter row or an abstention)
    cell_ids = set()
    for r in ev.rows(Q.DYNAMIC_LETTER, scope=Scope.SELF_AND_DESCENDANTS, subject=staff):
        if r.subject.cell is not None:
            cell_ids.add(int(r.subject.cell))
    for a in ev.refusals(Q.DYNAMIC_LETTER, scope=Scope.SELF_AND_DESCENDANTS, subject=staff):
        if a.subject.cell is not None:
            cell_ids.add(int(a.subject.cell))

    marks: List[Dict[str, Any]] = []
    ink_of = _ink_of_letters(ev, list(letter_rows.values()), system)
    for c in sorted(cell_ids):
        sub = Subject(Kind.CELL, page=staff.page, system=staff.system,
                      staff=staff.staff, cell=c)
        dyn = ev.verdict(Q.DYNAMIC, subject=sub)
        if dyn is None:
            continue
        for w in (dyn.detail or {}).get("words") or ():
            boxes = []
            for lid in w.get("letters") or ():
                row = letter_rows.get(lid)
                box = (row.detail or {}).get("bbox_page_px") if row is not None else None
                if box and len(box) == 4:
                    boxes.append(tuple(float(v) for v in box))
            if not boxes:
                continue
            spacings = [float(letter_rows[lid].detail["staff_spacing_px"])
                        for lid in w.get("letters") or ()
                        if lid in letter_rows
                        and (letter_rows[lid].detail or {}).get("staff_spacing_px")]
            marks.append({"text": w["text"] if w.get("spelled") else None,
                          "spelled": bool(w.get("spelled")),
                          "x0": min(b[0] for b in boxes), "x1": max(b[2] for b in boxes),
                          "detected_in_cell": c, "letters": list(w.get("letters") or ()),
                          "_sp": spacings[0] if spacings else None,
                          # ROADMAP 2.757: the printed letters this mark stands on, only where the ink told for EVERY one of its boxes
                          "_ink": ({ink_of[lid] for lid in w["letters"]} if ink_of and all(lid in ink_of for lid in w.get("letters") or ()) else None),
                          "_sources": [{"cell": c, "text": w.get("text"), "x_page": w.get("x_page")}]})
    if not marks:
        return Ruling(value=[], reason="no_marks", detail={"marks": 0})
    at_its_note = dynamic_at_its_note_enabled()
    marks, halves_joined = _join_letter_halves(marks, two_letters=at_its_note)

    heads: List[Tuple[str, int, str, Tuple[float, float]]] = []
    for row in ev.rows(Q.GLYPH_BOX, scope=Scope.SELF_AND_DESCENDANTS, subject=system):
        category = (row.detail or {}).get("category")
        if category not in ("notehead", "rest"):
            continue
        box = (row.detail or {}).get("bbox_page_px")
        if not box or len(box) != 4 or row.subject.cell is None:
            continue
        owner = ev.verdict(Q.GLYPH_OWNER, subject=row.subject)
        staff_key = owner.value if owner is not None and owner.value \
            else row.subject.at(Kind.STAFF).to_key()
        if str(staff_key) != mine:
            continue
        if category == "notehead":
            refusal = ev.verdict(Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, subject=row.subject)
        else:
            refusal = ev.verdict(Q.REST_IS_NOT_A_REST, subject=row.subject)
        if refusal is not None and refusal.value is True:
            continue
        heads.append((row.subject.to_key(), int(row.subject.cell), category,
                      (float(box[0]), float(box[2]))))
    columns = _onset_columns(heads)
    cells_with_notes = {int(h[1]) for h in heads}

    out: List[Dict[str, Any]] = []
    at_note = next_onset = equal = no_next = 0
    for m in sorted(marks, key=lambda m: (m["x0"], m["x1"])):
        choice = anchor_for_extent(m["x0"], m["x1"], columns)
        if at_its_note and m.get("_cut") is not None:
            # a mark whose letters the BARLINE cut stands across it: it is the note right of the barline's (the engraver sets a dynamic from the note it announces,
            # its foot hanging back over the line -- a head of the bar before that the left half touches is not its note). `_cut` is where the two crops' pieces meet.
            nxt = next((c for c in sorted(columns, key=lambda c: (c.x0 + c.x1, c.keys)) if (c.x0 + c.x1) / 2.0 >= m["_cut"]), None)
            choice = (AnchorChoice(nxt, "next_onset", None) if nxt is not None
                      else AnchorChoice(None, None, "no_following_note_in_system"))
        entry = {k: v for k, v in m.items() if k not in ("_sp", "_sources", "_cut", "_ink")}
        if at_its_note:
            # the cells the letters were read in and the words each cell spelled: what the exporter takes back out of those bars
            entry["sources"] = list(m["_sources"])
            # a bar with no note or rest read in it cannot say the mark is after its last note: the exporter leaves such a mark where it was read
            entry["own_bar_has_notes"] = int(m["detected_in_cell"]) in cells_with_notes
        if choice.column is None:
            entry.update(anchor=None, anchor_cell=None, relation=None, why=choice.why)
            equal += choice.why == "equally_plausible"
            no_next += choice.why == "no_following_note_in_system"
        else:
            entry.update(anchor=choice.column.keys[0], anchor_cell=choice.column.cell,
                         relation=choice.relation, why=None,
                         carrier=choice.column.carrier,
                         n_heads_in_column=len(choice.column.keys))
            at_note += choice.relation == "at_note"
            next_onset += choice.relation == "next_onset"
        out.append(entry)
    unanchored = sum(1 for e in out if e["anchor"] is None)
    detail = {"marks": len(out), "marks_at_a_note": at_note,
              "marks_before_the_next_onset": next_onset,
              "marks_equally_plausible": equal,
              "marks_without_a_following_note": no_next,
              "onset_columns": len(columns),
              "letter_halves_joined_across_a_barline": halves_joined,
              "at_note_min_overlap": AT_NOTE_MIN_OVERLAP}
    if unanchored:
        return Ruling(value=out, reason="some_marks_unanchored", detail=detail)
    return Ruling(value=out, reason="anchored", detail=detail)


#: A letter box with at least this share of its area inside a word box is one
#: of the word's letters (ROADMAP 2.68).
INSIDE_READ_WORD_SHARE = 0.5


def _is_a_letter_of_a_known_word(sides) -> bool:
    """Sean 2026-10-09: *"When p is by itself it is piano when it is
    surrounded by other letter the context solves it ... only if it makes a
    word we know."* The KNOWN word is the caller's test (`_letter_of_a_known_word`:
    a word the OCR read AND the lexicon accepted, the letter in a token of its
    text that is not a dynamic); this is the other half --
    the letter has letter ink beside it on its own line
    (`Q.DYNAMIC_LETTER_NEIGHBOURS`). A letter with space on both sides is a
    dynamic even inside a word's box (`p espr.`: the `p` is the dynamic)."""
    return isinstance(sides, dict) and bool(sides.get("left") or sides.get("right"))


def _inside_a_read_word(row, word_boxes) -> bool:
    """Is this dynamic LETTER one of the letters of a word the OCR read?

    The detector reads italic text letter by letter and calls some of those
    letters dynamics: on Brahms p3 staff 12 it boxes the `p` of `più` as
    `dynamicP` and the `ù` as `dynamicM`, and the run beside the real `f`
    spelled `pmf`, which no dynamic is -- so the bar's dynamic abstained and
    the word could not be paired with its `f`. A word the OCR READ and the
    lexicon ACCEPTED is a second, independent reader saying that ink is text;
    a letter box mostly inside such a word's box is that word's letter, not a
    dynamic. Counted (`letters_inside_a_read_word`), never dropped silently.
    This is the BOX half; `_letter_of_a_known_word` adds the TEXT half.
    """
    return bool(_words_around(row, word_boxes))


def _words_around(row, word_boxes):
    """The read words whose box holds at least `INSIDE_READ_WORD_SHARE` of this
    letter's box: `[(box, text)]`."""
    box = (row.detail or {}).get("bbox_page_px")
    if not box or not word_boxes:
        return []
    x0, y0, x1, y1 = (float(v) for v in box)
    area = max(1.0, (x1 - x0) * (y1 - y0))
    out = []
    for item in word_boxes:
        # a bare box (no text read with it) or (box, text)
        w, text = (item if len(item) == 2 and not isinstance(item[0], (int, float))
                   else (item, None))
        ix = max(0.0, min(x1, w[2]) - max(x0, w[0]))
        iy = max(0.0, min(y1, w[3]) - max(y0, w[1]))
        if ix * iy >= INSIDE_READ_WORD_SHARE * area:
            out.append((w, text))
    return out


def _ink_is_the_words(ev: Evidence, row: Any, group: Sequence[Any], word_boxes) -> bool:
    """ROADMAP 2.331 fix A: is the printed letter `row` stands on -- ALL its twin boxes (`group`, the same ink) taken together, as GATHER's run is -- a letter
    of a read word (`claims.letter_is_the_words`)? Letter ink beside ANY twin counts (two boxes on one ink are one witness, read twice). Every read word
    holding the letter must say so; a word with no text, or none at all, says nothing (False: the letter stays what the detector said)."""
    from .. import claims as _claims
    boxes = [tuple(float(v) for v in (r.detail or {})["bbox_page_px"]) for r in group
             if (r.detail or {}).get("bbox_page_px") and len((r.detail or {})["bbox_page_px"]) == 4]
    if not boxes:
        return False
    holding = {}
    for r in group:
        for w, text in _words_around(r, word_boxes):
            holding[tuple(w)] = text
    if not holding:
        return False
    near = False
    for r in group:
        sides = ev.rows(Q.DYNAMIC_LETTER_NEIGHBOURS, subject=r.subject)
        if sides and _is_a_letter_of_a_known_word(sides[-1].value):
            near = True
            break
    letter = _letter_of(row)
    return all(text is not None and _claims.letter_is_the_words(boxes, letter, w, text, near) is not None
               for w, text in holding.items())


def _letter_of_a_known_word(row, word_boxes) -> bool:
    """Sean's DEDUCTIVE rule (2026-10-09), the TEXT half: *"only if it makes a
    word we know"*. The letter lies inside a word the OCR read and the lexicon
    accepted, AND the word's own text puts that spot in a token that is not a
    dynamic. A reading with no dynamic token in it (`espr. e legato`, `A PIZZ.`)
    holds no dynamic: every dynamic-classed box inside it is a letter of it. A
    reading that names one (`f espr. e legato`, `P dolce`, `p cresc. f`) holds
    the dynamic at its leading and/or trailing end: a letter standing there is
    the dynamic, one past it is the word's. Several words may hold the same ink
    (a sibling window, a joined reading): ALL must say `letter of the word`, or
    nothing is decided -- the letter stays what the detector said (rule 8)."""
    around = _words_around(row, word_boxes)
    if not around:
        return False
    box = row.detail["bbox_page_px"]
    # a word held with no text can say nothing about tokens: cannot tell
    return all(text is not None and _token_is_a_word(box, w, text)
               for w, text in around)


def _token_is_a_word(letter_box, word_box, text: str) -> bool:
    """Does the OCR'd `text`, laid along `word_box` in proportion to its
    characters, put the letter at `letter_box` in a token that is a word rather
    than a dynamic? The proportion is crude (an italic `p` is wider than the
    average letter), so only the two ENDS are asked, and by the letter's OUTER
    edge: a leading dynamic token (`f`, `P`, `fp`) claims the letters whose left
    edge falls in its share of the box plus its space; a trailing one the
    letters whose right edge does."""
    from ...direction_lexicon import _DYNAMIC_LETTERS, _normalise
    tokens = text.split()
    if not tokens:
        return False
    total = sum(len(t) for t in tokens) + len(tokens) - 1
    width = max(1.0, word_box[2] - word_box[0])
    per_char = width / max(1, total)
    lead = 0
    while lead < len(tokens) and _normalise(tokens[lead]) in _DYNAMIC_LETTERS:
        lead += 1
    trail = 0
    while (trail < len(tokens) - lead
           and _normalise(tokens[len(tokens) - 1 - trail]) in _DYNAMIC_LETTERS):
        trail += 1
    if lead == len(tokens):
        return False        # the text IS a dynamic: not a word at all
    if lead:
        chars = sum(len(t) for t in tokens[:lead]) + lead     # tokens + one space each
        if letter_box[0] <= word_box[0] + chars * per_char:
            return False
    if trail:
        chars = sum(len(t) for t in tokens[len(tokens) - trail:]) + trail
        if letter_box[2] >= word_box[2] - chars * per_char:
            return False
    return True


def _close(run: List[Tuple[float, float, float, str, Any]],
           alts: Optional[Dict[str, Tuple[str, ...]]] = None,
           alt_scores: Optional[Dict[str, Dict[str, float]]] = None
           ) -> Dict[str, Any]:
    """One assembled run, with the vertical evidence the exporter never had.

    `alts` maps a row id to the letters its ink may still be (ROADMAP 2.68,
    twins: one ink boxed as `dynamicF` and `dynamicP` whose identity nothing
    settled). Such a slot is written `?`. The run is spelled only where the
    lexicon leaves ONE reading (`s?` -> `sf`: `sp` is not a dynamic) and
    says so (`identity="lexicon"`); where it leaves several the run is not
    spelled and every word it could be is the candidate."""
    alts = alts or {}
    text = "".join(e[3] for e in run)
    slots = [sorted(alts.get(e[4].id) or (e[3],)) for e in run]
    open_slot = any(len(sl) > 1 for sl in slots)
    support: Dict[str, float] = {}
    if open_slot:
        combos = {"".join(c) for c in itertools.product(*slots)}
        full = sorted(c for c in combos if c in DYNAMIC_WORDS)
        # ROADMAP 2.107: a slot the second look filed is NEVER spelled by the
        # lexicon -- one surviving completion is still a guess, not a reading.
        from_look = any(e[4].id in (alt_scores or {}) for e in run)
        spelled = len(full) == 1 and not from_look
        if spelled:
            text = full[0]
        completions = full if full else sorted(
            w for w in DYNAMIC_WORDS if any(w.startswith(c) for c in combos))
        identity = "lexicon" if spelled else "open"
        if from_look:
            # the ink's own evidence for each completion: the product, over the
            # run's open slots, of the reader's score for the letter the word
            # puts there (a slot nobody scored contributes nothing: 0.0)
            for wd in completions:
                if len(wd) != len(run):
                    continue
                sc = 1.0
                for i, e in enumerate(run):
                    scores = (alt_scores or {}).get(e[4].id)
                    if scores is not None:
                        sc *= scores.get(wd[i], 0.0)
                support[wd] = round(sc, 4)
    else:
        spelled = text in DYNAMIC_WORDS
        completions = sorted(w for w in DYNAMIC_WORDS if w.startswith(text))
        identity = "read"
    offsets = [e[4].detail.get("band_offset_spaces") for e in run]
    offsets = [float(o) for o in offsets if o is not None]
    return {
        "text": text,
        "spelled": spelled,
        "identity": identity,
        "completions": completions,
        #: ROADMAP 2.107: the ink's evidence per completion (empty unless the
        #: open letter came from the second look)
        "completion_support": support,
        "x_page": run[0][0],
        "n_letters": len(run),
        #: ⚠️ RECORDED, NOT USED. The letters of one word sit at one height, so
        #: a spread here is the signature of a run joined across two marks --
        #: the `ppmsf` shape. No constant is asserted because none has been
        #: measured; the numbers are emitted so one can be.
        "band_offsets": offsets,
        "band_offset_spread": (max(offsets) - min(offsets)) if offsets else None,
        "_ids": [e[4].id for e in run],
    }


def _unread_line_extras(ev: Evidence) -> Dict[str, Any]:
    """ROADMAP 2.303 PART 1 (flag `OMR_UNREAD_WORD_SIBLING`, default ON): the unread text lines this BAR OF THIS STAFF owns (the cell of the line's leftmost candidate window) where the detector
    boxed letters `adjudicate_dynamic` withheld. With ONE sibling reading (a READ word of another staff of the system at the same x-extent, a different ink) the line is `guessed_words`: that word,
    GUESSED, carrying its candidate and its witness. With none (or two different readings) it is `unread_lines`: UNREAD, marked, nothing invented. `{}` when the flag is off or nothing qualifies."""
    if not unread_word_sibling_enabled():
        return {}
    mine = ev.subject.at(Kind.STAFF).to_key()
    guessed: List[Dict[str, Any]] = []
    unread: List[Dict[str, Any]] = []
    for ln in unread_text_lines(ev, ev.subject.at(Kind.SYSTEM)):
        if ln["staff"] != mine or ln["home_cell"] != ev.subject.cell or not ln["withheld"]:
            continue
        item = {"x_page": ln["box"][0], "box": ln["box"], "letters": list(ln["letters"]), "withheld": ln["withheld"], "candidates_refused": list(ln["candidates"])}
        w = ln["witness"]
        if w is not None and _copy_refused_by_ink(ev, w, mine, ln["box"]):
            unread.append({**item, "why": "copy_not_on_this_staffs_ink", "sibling_texts": ln["witness_texts"]})
        elif w is not None and _string_word_copied_off_the_strings(ev, w):
            unread.append({**item, "why": "pizz_arco_not_copied_to_a_staff_that_is_not_strings", "sibling_texts": ln["witness_texts"]})
        elif w is not None:
            guessed.append({**item, "text": w["text"], "witness": {"row": w["row"], "staff": w["staff"], "box": w["box"], "text": w["text"]},
                            "guess_candidates": [{"value": w["text"], "support": None}]})
        else:
            unread.append({**item, "why": "no_sibling" if not ln["witness_texts"] else "siblings_disagree", "sibling_texts": ln["witness_texts"]})
    out: Dict[str, Any] = {}
    if guessed:
        out["guessed_words"] = guessed
    if unread:
        out["unread_lines"] = unread
    # ROADMAP 2.588 r2 (flag OMR_WORD_NEAR_MISS_SIBLING, OFF): the candidates whose own reading is a near miss of a sibling staff's READ word.
    near = _near_miss_words(ev, mine)
    if near:
        out["guessed_words"] = list(out.get("guessed_words") or []) + near
    # ROADMAP 2.602 r2 (flag OMR_WORD_NEAR_MISS_CATALOG, ON since 2026-12-19): a refused candidate whose own reading is close to a word the score can print.
    cat_near = _catalog_near_miss_words(ev, mine, [g["box"] for g in (out.get("guessed_words") or []) if g.get("box")])
    if cat_near:
        out["guessed_words"] = list(out.get("guessed_words") or []) + cat_near
    # ROADMAP 2.588 r3 (flag OMR_WORD_INK_ECHO, ON): the same printed word found by its ink on this staff, where it was read on another.
    echo = _ink_echo_words(ev, mine, [g["box"] for g in (out.get("guessed_words") or []) if g.get("box")])
    if echo:
        out["guessed_words"] = list(out.get("guessed_words") or []) + echo
    # ROADMAP 2.710 (switch OMR_LETTER_MOLDS_FILL, ON since landing run 16): a word the readers left unread, read whole from its own ink by this score's own mold.
    molded = _letter_mold_words(ev, mine, list(out.get("guessed_words") or []))
    if molded:
        out["guessed_words"] = list(out.get("guessed_words") or []) + molded
    # ROADMAP 2.710 r3 (its own switch OMR_LETTER_MOLDS_TWO_PLAYERS, ON since landing run 16): "a 2" over a lone note of a staff two players share.
    players = _letter_mold_players(ev, mine, list(out.get("guessed_words") or []))
    if players:
        out["guessed_words"] = list(out.get("guessed_words") or []) + players
    return out


def _string_word_copied_off_the_strings(ev: Evidence, w: Dict[str, Any]) -> bool:
    """ROADMAP 2.602 round 3 (flag `OMR_COPY_PIZZ_ARCO_ONLY_TO_STRING_STAVES`, ON since 2026-12-19; page-facts "pizz. and arco name only a STRING staff", Sean
    2026-12-12). True when the sibling's word `w` is `pizz.` / `arco` and THIS staff's instrument is KNOWN (its own name, else its part's) to be
    a family other than strings. NEVER where the staff has no name (cannot tell: left as today), never for a string staff, never for any other word."""
    from .. import word_near_miss as WN
    if not WN.string_words_only_on_strings_enabled() or not WN.is_string_only_word(str(w.get("text") or "")):
        return False
    staff = ev.subject.at(Kind.STAFF)
    family = _staff_family(ev, staff) or _staff_family_by_part(ev, staff)
    return family is not None and family != "string"


def _copy_refused_by_ink(ev: Evidence, w: Dict[str, Any], mine: str, box: Sequence[float]) -> bool:
    """2.588 r3c (flag `OMR_COPIED_WORD_FOUND_ON_ITS_STAFF`, default OFF): a copied word must be found again on the staff's own ink. The
    2.303 copy of the sibling word `w` onto this staff's unread line at `box` is refused unless GATHER found that word's letters on THIS
    staff there (`word_near_miss.ink_confirms` over the witness row's `ink_echoes`). Never confirmed by the reading or the place alone.
    False (no refusal) when the flag is off."""
    from .. import word_near_miss as WN
    if not WN.copy_confirm_enabled():
        return False
    row = next((r for r in ev.rows(Q.DIRECTION_WORD, scope=Scope.SELF_AND_DESCENDANTS, subject=ev.subject.at(Kind.SYSTEM)) if r.id == w["row"]), None)
    echoes = list(((row.detail or {}).get("ink_echoes") or ())) if row is not None else []
    return not WN.ink_confirms(echoes, mine, box, floor=WN.COPY_CONFIRM_MIN)


#: 2.588 round 4: detected glyphs whose ink is another mark's (a word is never written over them), by the first letters of their SMuFL name
_ECHO_CLAIMING_GLYPHS = ("notehead", "flag", "rest", "accidental")


def _ink_echo_words(ev: Evidence, mine: str, taken: Sequence[Sequence[float]]) -> List[Dict[str, Any]]:
    """ROADMAP 2.588 round 3 (flag `OMR_WORD_INK_ECHO`, default ON; the rule in `word_near_miss`'s module doc). A word READ on another
    staff of the system whose own ink GATHER found again on THIS staff, in THIS bar (`ink_echoes`, score >= `ECHO_MIN`), is that word,
    GUESSED (blue). NEVER where this staff READ a word at that place, never where a guess already stands there, never where two
    different read words fit (rule 8), never over blank paper or other ink (the score is the smaller of the two sides)."""
    from .. import word_near_miss as WN
    if not WN.echo_enabled():
        return []
    system = ev.subject.at(Kind.SYSTEM)
    read, hits = [], {}
    for w in ev.rows(Q.DIRECTION_WORD, scope=Scope.SELF_AND_DESCENDANTS, subject=system):
        d = w.detail or {}
        bb = d.get("bbox_page_px")
        if isinstance(bb, (list, tuple)) and len(bb) == 4 and isinstance(w.value, str) and w.value.strip():
            read.append(dict(box=[float(v) for v in bb], staff=w.subject.at(Kind.STAFF).to_key()))
        if d.get("category") in ("tempo", "part") or d.get("dynamics"):
            continue                                       # never a tempo word, a part name, or a reading that carries a dynamic
        for e in d.get("ink_echoes") or ():
            if e.get("staff") != mine or int(e.get("cell", -1)) != ev.subject.cell or float(e.get("score") or 0.0) < WN.ECHO_MIN:
                continue
            if WN.echo_reaches(str(w.value)):                  # the echo's reach: dynamic words, or (round 4 switch) every playing word
                hits.setdefault(WN.fold(str(w.value)), []).append((w, e))
    if not hits:
        return []
    # ROADMAP 2.588 round 4 (flag `OMR_WORD_INK_ECHO_ALL_WORDS`): the nevers that belong to the words the switch adds (a dynamic word is
    # written as landed, byte for byte). A word that is not a dynamic word is dropped where THIS staff is not known to print it:
    # `pizz.` / `arco` unless this staff's family is STRINGS (Sean 2026-12-12: never a timp); any technique word on a staff of another
    # family (`_held_back`, the terms library); and where a detected notehead, flag, rest or accidental covers a quarter of the echo's place
    # (the touching ink is that mark's -- page-facts: a stem or head is the note's).
    if WN.echo_all_words_enabled():
        staff = ev.subject.at(Kind.STAFF)
        family = _staff_family(ev, staff) or _staff_family_by_part(ev, staff)
        solids = []
        for g in ev.rows(Q.GLYPH_BOX, scope=Scope.SELF_AND_DESCENDANTS, subject=system):
            v, gb = g.value, (g.detail or {}).get("bbox_page_px")
            if isinstance(v, (list, tuple)) and v and str(v[0]).startswith(_ECHO_CLAIMING_GLYPHS) and gb and len(gb) == 4:
                solids.append([float(x) for x in gb])
        for k in list(hits):
            kept = []
            for w, e in hits[k]:
                if WN.is_dynamic_word(str(w.value)):
                    kept.append((w, e))
                    continue
                if WN.is_string_only_word(str(w.value)) and family != "string":
                    continue                               # never pizz./arco on a staff not KNOWN to be strings
                if _held_back(ev, {"text": str(w.value)}) is not None:
                    continue                               # a technique word of another family
                if any(_box_share([float(v) for v in e["box"]], s_) >= 0.25 for s_ in solids):
                    continue                               # another mark's ink: a head, flag, rest or accidental stands there
                kept.append((w, e))
            if kept:
                hits[k] = kept
            else:
                del hits[k]
        if not hits:
            return []
    out = []
    groups = sorted(hits.values(), key=lambda g: min(e["box"][0] for _w, e in g))
    for g in groups:
        b = max(g, key=lambda we: we[1]["score"])[1]["box"]
        b = [float(v) for v in b]

        def _over(o: Sequence[float]) -> bool:
            return min(b[3], o[3]) > max(b[1], o[1]) and min(b[2], o[2]) - max(b[0], o[0]) >= UNREAD_OWN_WORD_X_SHARE * (b[2] - b[0])
        if any(r["staff"] == mine and _over(r["box"]) for r in read) or any(_over(t) for t in taken):
            continue                                       # this staff's own READ word, or a guess, stands there
        # round 4: a group of words only the switch adds (a truncated `Cres`, `espr`, ...) never counts as a rival of a dynamic word the landed
        # echo writes -- the switch may add words, never take one away (Litolff p11 bar 231: a read `Cres` made two `cresc.` copies "cannot tell")
        _g_dyn = any(WN.is_dynamic_word(str(w.value)) for w, _e in g)
        rivals = [h for h in groups if h is not g and any(_over([float(v) for v in e["box"]]) for _w, e in h)
                  and not (_g_dyn and not any(WN.is_dynamic_word(str(w.value)) for w, _e in h))]
        if rivals:
            continue                                       # two different read words fit this ink: cannot tell (rule 8)
        texts = [str(w.value) for w, _e in g]
        # The spelling most staves print; where staves tie, the spelling of the sibling whose own ink matched THIS staff's ink best (its bitmap was
        # the template), then the staff nearest above. Never hash order: two runs of one record write one spelling (2.588 r4).
        def _pick(t: str):
            hits_t = [(we[1]["score"], we[0].subject.staff) for we in g if str(we[0].value) == t]
            return (texts.count(t), max(sc for sc, _st in hits_t), -min(st for _sc, st in hits_t), t)
        text = max(set(texts), key=_pick)
        w, e = max(((w, e) for w, e in g if str(w.value) == text), key=lambda we: we[1]["score"])
        taken = list(taken) + [b]
        out.append({"x_page": b[0], "box": b, "letters": [], "withheld": 0, "candidates_refused": [], "text": text,
                    "witness": {"row": w.id, "staff": w.subject.at(Kind.STAFF).to_key(), "box": (w.detail or {}).get("bbox_page_px"), "text": text,
                                "ink_score": e["score"], "recall": e.get("recall"), "precision": e.get("precision")},
                    "guess_candidates": [{"value": text, "support": e["score"]}], "rule": "same_word_by_its_ink"})
    return out


def _letter_mold_words(ev: Evidence, mine: str, guessed: Sequence[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """ROADMAP 2.710 (switch `OMR_LETTER_MOLDS_FILL`, ON since landing run 16; the rule in `letter_molds`' module doc). A word GATHER read whole from its own ink by
    this score's own mold (`Q.LETTER_MOLD_FILL`, kind `word`, observed: every GATHER never held) in THIS bar of THIS staff is that word, GUESSED (blue,
    carrying its one candidate and the fit). NEVER where this staff READ a word at that place or a guess already stands there; never a second copy of
    a word in the bar (the same word read on this staff in this bar, or already guessed here -- an echo, a near miss); never `pizz.` / `arco` on a
    staff not known to be strings (Sean 2026-12-12); never a technique word on a staff of another family (`_held_back`). `guessed` = the bar's
    guessed words so far (`_unread_line_extras`)."""
    from .. import letter_molds as LM
    from .. import word_near_miss as WN
    if not LM.enabled():
        return []
    system = ev.subject.at(Kind.SYSTEM)
    cell_key = ev.subject.at(Kind.CELL).to_key()
    taken = [g["box"] for g in guessed if g.get("box")]
    texts = {LM.fold(t) for g in guessed for t in [str(g.get("text") or "")] + str(g.get("text") or "").split() if t}
    read = []
    for w in ev.rows(Q.DIRECTION_WORD, scope=Scope.SELF_AND_DESCENDANTS, subject=system):
        bb = (w.detail or {}).get("bbox_page_px")
        if isinstance(bb, (list, tuple)) and len(bb) == 4 and isinstance(w.value, str) and w.value.strip() and w.subject.at(Kind.STAFF).to_key() == mine:
            read.append([float(v) for v in bb])
            if w.subject.kind == Kind.GLYPH and w.subject.cell == ev.subject.cell:
                texts |= {LM.fold(t) for t in [w.value] + w.value.split() if t}
    out: List[Dict[str, Any]] = []
    staff = ev.subject.at(Kind.STAFF)
    family = None
    for r in ev.rows(Q.LETTER_MOLD_FILL, scope=Scope.SELF_AND_DESCENDANTS, subject=system):
        d = r.detail or {}
        if d.get("kind") != "word" or d.get("owner") != cell_key or not isinstance(r.value, str) or not r.value.strip():
            continue
        b = [float(v) for v in d.get("bbox_page_px") or ()]
        if len(b) != 4:
            continue

        def _over(o: Sequence[float]) -> bool:
            return min(b[3], o[3]) > max(b[1], o[1]) and min(b[2], o[2]) - max(b[0], o[0]) >= UNREAD_OWN_WORD_X_SHARE * (b[2] - b[0])
        if any(_over(o) for o in read) or any(_over(t) for t in taken):
            continue                                       # this staff's own READ word, or a guess, stands there
        if LM.fold(str(r.value)) in texts:
            continue                                       # a second copy of a word in the bar
        if WN.is_string_only_word(str(r.value)):
            if family is None:
                family = _staff_family(ev, staff) or _staff_family_by_part(ev, staff) or ""
            if family != "string":
                continue                                   # never pizz. / arco on a staff not KNOWN to be strings
        if _held_back(ev, {"text": str(r.value)}) is not None:
            continue                                       # a technique word of another family
        taken = list(taken) + [b]
        texts.add(LM.fold(str(r.value)))
        out.append({"x_page": b[0], "box": b, "letters": [], "withheld": 0, "candidates_refused": [], "text": str(r.value),
                    "witness": {"row": r.id, "mold": d.get("mold"), "copies": d.get("copies"), "free_share": d.get("free_share"), "R": d.get("R"),
                                "cut": d.get("cut")},
                    "guess_candidates": [{"value": str(r.value), "support": d.get("free_share")}], "rule": "letter_mold"})
    return out


def _letter_mold_players(ev: Evidence, mine: str, guessed: Sequence[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """ROADMAP 2.710 r3 (its own switch `OMR_LETTER_MOLDS_TWO_PLAYERS`, ON since landing run 16; Sean 2026-12-28: yes to adding "a 2"). THE RULE, as a musician says it
    (OURS): over a lone note on a staff two players share, where nothing else says why there is one note, the printed "a 2" is read. GATHER found it
    printed in free ink over this note (`Q.LETTER_MOLD_FILL`, kind `players`; every note of every staff was asked); here the staff's decided NAME and the
    note's company say whether it may be written. GUESSED (blue).
    NEVER on strings, timpani or a one-player staff, nor where the staff has no name (cannot tell); never on a head with a stem each way; never where the
    note has a second head in its column or the other player a rest; never where an "a 2" already read on this staff still holds (the staff has not shown
    two heads in one column since it); never a second "a 2" in the bar. A "1." read earlier does not refuse it: it holds until the next marking (Sean
    2026-12-27), and a printed "a 2" is that marking."""
    from .. import letter_molds as LM
    from .. import staff_family as SF
    if not LM.players_enabled():
        return []
    system = ev.subject.at(Kind.SYSTEM)
    staff = ev.subject.at(Kind.STAFF)
    cell_key = ev.subject.at(Kind.CELL).to_key()
    rows = [r for r in ev.rows(Q.LETTER_MOLD_FILL, scope=Scope.SELF_AND_DESCENDANTS, subject=system)
            if (r.detail or {}).get("kind") == "players" and (r.detail or {}).get("owner") == cell_key and isinstance(r.value, str)]
    if not rows:
        return []
    if LM.one_player_staff(SF.part_of(*SF.part_mates_on_evidence(ev, staff)).get("name")) is not False:
        return []                                          # its own printed name, else the one name its part's named staves agree on (2.530)
    mark = LM.fold(str(rows[0].value))
    if any(LM.fold(str(g.get("text") or "")) == mark for g in guessed):
        return []
    before = []
    for w in ev.rows(Q.DIRECTION_WORD, scope=Scope.SELF_AND_DESCENDANTS, subject=system):
        bb = (w.detail or {}).get("bbox_page_px")
        if isinstance(w.value, str) and LM.fold(w.value) == mark and w.subject.kind == Kind.GLYPH and w.subject.at(Kind.STAFF).to_key() == mine:
            if w.subject.cell == ev.subject.cell:
                return []
            if isinstance(bb, (list, tuple)) and len(bb) == 4:
                before.append(float(bb[0]))
    out: List[Dict[str, Any]] = []
    for r in rows:
        d = r.detail or {}
        b = [float(t) for t in d.get("bbox_page_px") or ()]
        if len(b) != 4 or d.get("second_heads") or d.get("rests") or d.get("stem") == "both":
            continue
        last = max((x for x in before if x < b[0]), default=None)
        if last is not None and not (d.get("last_two_heads_x") is not None and float(d["last_two_heads_x"]) > last):
            continue                                       # the "a 2" read before it still holds
        out.append({"x_page": float(d.get("head_x_page") or b[0]), "box": b, "letters": [], "withheld": 0, "candidates_refused": [], "text": str(r.value),
                    "witness": {"row": r.id, "mold": d.get("mold"), "copies": d.get("copies"), "head": d.get("head"), "likeness": d.get("likeness"),
                                "cut": d.get("cut")},
                    "guess_candidates": [{"value": str(r.value), "support": d.get("likeness")}], "rule": "letter_mold_players"})
        break
    return out


def _printed_above_its_staff_word(folded: str) -> bool:
    """A catalog word (folded) that is printed ABOVE the staff it governs: a technique word of `direction_text.ABOVE_STAFF_TERMS` or a tempo
    word of the lexicon (the same words `direction_text._printed_above_its_staff` moves to the staff below)."""
    from ...direction_text import ABOVE_STAFF_TERMS
    from ...direction_lexicon import TERMS
    from .. import word_near_miss as WN
    return folded in {WN.fold(t) for t in ABOVE_STAFF_TERMS} or any(WN.fold(t) == folded and c == "tempo" for t, c in TERMS.items())


def _catalog_near_miss_words(ev: Evidence, mine: str, taken: Sequence[Sequence[float]]) -> List[Dict[str, Any]]:
    """ROADMAP 2.602 round 2 (flag `OMR_WORD_NEAR_MISS_CATALOG`, default ON since 2026-12-19; it keeps the refused readings itself, `word_near_miss.keep_readings_enabled`). The reader saw almost
    a word the score can print: a candidate of THIS bar of THIS staff that the lexicon refused, whose own reading is close
    (`word_near_miss.catalog_near_miss`) to a catalog word of the score's languages, is that word, GUESSED (blue), carrying every catalog
    word it is close to. NEVER a word of four letters or fewer unless another staff of the system READ that word at the same place; NEVER
    a word across a barline (the candidate's box must lie inside its own bar); NEVER plain; close to two words stays two candidates, both
    written, neither chosen; close to nothing stays refused. Never where the staff READ a word at that place, never over a note's head or
    flag, never twice over one place (`taken`: a word another rule, or a second window, already wrote here). A tempo or technique word found
    in the gap under a staff goes to the staff below, as today's rule does for a READ one. `Basso`/`Bassi` follow
    `OMR_BASSO_ON_THE_LOWEST_STAFF` (written on the system's lowest staff, else not at all by this rule); any other part name stays on the
    staff the band rule gives (2.602 r2: the staff of a `Vcl.` between two staves is not settled)."""
    from .. import word_near_miss as WN
    from .. import word_admission as WA
    if not WN.catalog_near_miss_enabled():
        return []
    system = ev.subject.at(Kind.SYSTEM)
    cands = []
    for a in ev.refusals(Q.DIRECTION_WORD, scope=Scope.SELF_AND_DESCENDANTS, subject=system):
        d = a.detail or {}
        bb, rd = d.get("bbox_page_px"), d.get("readings")
        if a.reason == ABSTAIN.NO_READING and rd and "scope_languages" in d and isinstance(bb, (list, tuple)) and len(bb) == 4:
            cands.append(dict(box=[float(v) for v in bb], staff=a.subject.at(Kind.STAFF).to_key(), cell=a.subject.cell, id=a.id,
                              readings=list(rd), languages=d.get("scope_languages"), placement=d.get("placement")))
    if not cands:
        return []
    read = []
    for w in ev.rows(Q.DIRECTION_WORD, scope=Scope.SELF_AND_DESCENDANTS, subject=system):
        bb = (w.detail or {}).get("bbox_page_px")
        if isinstance(bb, (list, tuple)) and len(bb) == 4 and isinstance(w.value, str) and w.value.strip():
            read.append(dict(box=[float(v) for v in bb], staff=w.subject.at(Kind.STAFF).to_key(), folds={WN.fold(t) for t in w.value.split()}))
    solids = []
    for g in ev.rows(Q.GLYPH_BOX, scope=Scope.SELF_AND_DESCENDANTS, subject=system):
        v = g.value
        bb = (g.detail or {}).get("bbox_page_px")
        if isinstance(v, (list, tuple)) and v and str(v[0]).startswith(("notehead", "flag")) and bb and len(bb) == 4:
            solids.append([float(x) for x in bb])
    # the system's lowest staff, from its decided staff count (unknown -> no Basso/Bassi near miss is written)
    _count = ev.verdict(Q.SYSTEM_STAFF_COUNT, subject=system)
    n_staves = getattr(_count, "value", None) if _count is not None else None
    lowest = ("%s/%d" % ("/".join(str(mine).split("/")[:-1]), n_staves - 1)) if isinstance(n_staves, int) and n_staves > 0 else None
    cell_box = None
    for r in ev.rows(Q.CELL_BOX):
        if isinstance(r.value, (list, tuple)) and len(r.value) == 4:
            cell_box = [float(v) for v in r.value]
    out = []
    for c in cands:
        if c["cell"] != ev.subject.cell:
            continue
        b = c["box"]
        if any(_box_share(t, b) > 0 for t in taken):
            continue                                           # another rule already wrote a word here
        if any(r["staff"] == c["staff"] and min(b[3], r["box"][3]) > max(b[1], r["box"][1])
               and min(b[2], r["box"][2]) - max(b[0], r["box"][0]) > 0 for r in read):
            continue                                           # the staff's own READ word stands there
        if any(_box_share(s_, b) >= 0.25 for s_ in solids):
            continue                                           # the window holds a note's head or flag
        words = WN.catalog_near_miss(c["readings"], WN.catalog(c["languages"]))
        if not words:
            continue                                           # close to nothing: stays refused
        keep = []
        for w in words:
            if len(w) >= WN.CATALOG_MIN_LETTERS:
                keep.append(w)
                continue
            if any(r["staff"] != c["staff"] and w in r["folds"] and min(b[2], r["box"][2]) - max(b[0], r["box"][0])
                   >= 0.5 * min(b[2] - b[0], r["box"][2] - r["box"][0]) for r in read):
                keep.append(w)                                 # a short word, read on another staff at the same place
        if not keep:
            continue
        lowest_name = all(w in WA.LOWEST_STAFF_NAMES for w in keep)
        target = c["staff"]
        if c.get("placement") == "below" and all(_printed_above_its_staff_word(w) for w in keep):
            # today's rule for a READ tempo or technique word (`direction_text._give_tempo_to_the_staff_below`, Sean 2026-10-08): found in
            # the gap under a staff, it is the next staff's -- unless this is the system's last staff
            nxt = int(str(c["staff"]).split("/")[-1]) + 1
            if lowest is None:
                continue                                       # the next staff cannot be told: write nothing
            if nxt <= int(str(lowest).split("/")[-1]):
                target = "%s/%d" % ("/".join(str(c["staff"]).split("/")[:-1]), nxt)
        if lowest_name:
            if not WA.basso_enabled() or lowest is None:
                continue                                       # a Basso/Bassi near miss is written only where its staff is known
            target = lowest
        if target != mine:
            continue
        if cell_box is None or b[0] < cell_box[0] or b[2] > cell_box[2]:
            continue                                           # never across a barline (nor where the bar's edges are unknown)
        texts = [WN.catalog(c["languages"]).get(w, w) for w in keep]
        taken = list(taken) + [b]                              # a second window over the same printed word writes nothing
        out.append({"x_page": b[0], "box": b, "letters": [], "withheld": 0, "candidates_refused": [c["id"]],
                    "text": texts[0] if len(texts) == 1 else " / ".join(texts), "reading": c["readings"][0],
                    "witness": None, "guess_candidates": [{"value": t, "support": None} for t in texts],
                    "rule": "near_miss_of_a_catalog_word"})
    return out


def _near_miss_words(ev: Evidence, mine: str) -> List[Dict[str, Any]]:
    """ROADMAP 2.588 round 2 (flag `OMR_WORD_NEAR_MISS_SIBLING`, default OFF). Dynamics and words stand up and down a system at one place (Sean 2026-12-16): a text candidate the lexicon refused
    whose OWN reading (recorded by `OMR_KEEP_REFUSED_WORD_READINGS`) is within one letter of a word READ on another staff of the system, over the same x, is that word, GUESSED (blue). NEVER from a
    neighbour's ink alone, never where two sibling words fit, never a word of four letters or fewer, never over a window that holds a note's flag or head, never a pizz./arco/tempo word,
    and (2.588 r3b) never where the sibling word's own letters are not found on THIS staff's ink at the candidate's place (`word_near_miss.ink_confirms`: a near reading of a wrong word copies the wrong word)."""
    from .. import word_near_miss as WN
    if not WN.near_miss_enabled():
        return []
    from ...direction_text import ABOVE_STAFF_TERMS
    system = ev.subject.at(Kind.SYSTEM)
    cands = []
    for a in ev.refusals(Q.DIRECTION_WORD, scope=Scope.SELF_AND_DESCENDANTS, subject=system):
        d = a.detail or {}
        bb, rd = d.get("bbox_page_px"), d.get("readings")
        if a.reason == ABSTAIN.NO_READING and rd and isinstance(bb, (list, tuple)) and len(bb) == 4:
            cands.append(dict(box=[float(v) for v in bb], staff=a.subject.at(Kind.STAFF).to_key(), cell=a.subject.cell, id=a.id, readings=list(rd)))
    if not cands:
        return []
    read, witnesses = [], []
    for w in ev.rows(Q.DIRECTION_WORD, scope=Scope.SELF_AND_DESCENDANTS, subject=system):
        d = w.detail or {}
        bb = d.get("bbox_page_px")
        if not (isinstance(bb, (list, tuple)) and len(bb) == 4 and isinstance(w.value, str) and w.value.strip()):
            continue
        r = dict(box=[float(v) for v in bb], staff=w.subject.at(Kind.STAFF).to_key(), text=str(w.value), row=w.id, cell=w.subject.cell,
                 echoes=list(d.get("ink_echoes") or ()))
        read.append(r)
        if d.get("category") == "tempo" or ABOVE_STAFF_TERMS & set(d.get("terms") or ()):
            continue
        toks = r["text"].split()
        i, j = 0, len(toks)
        from ...direction_lexicon import _DYNAMIC_LETTERS, _normalise
        while i < j and _normalise(toks[i]) in _DYNAMIC_LETTERS:
            i += 1
        while j > i and _normalise(toks[j - 1]) in _DYNAMIC_LETTERS:
            j -= 1
        core = " ".join(toks[i:j])
        if core and len(WN.fold(core)) >= WN.MIN_WORD_LETTERS:
            witnesses.append(dict(r, core=core))
    solids = []
    for g in ev.rows(Q.GLYPH_BOX, scope=Scope.SELF_AND_DESCENDANTS, subject=system):
        v = g.value
        bb = (g.detail or {}).get("bbox_page_px")
        if isinstance(v, (list, tuple)) and v and str(v[0]).startswith(("notehead", "flag")) and bb and len(bb) == 4:
            solids.append([float(x) for x in bb])
    out, taken = [], []
    for c in sorted(cands, key=lambda c: (c["staff"], c["box"][0])):
        b = c["box"]
        if any(r["staff"] == c["staff"] and min(b[3], r["box"][3]) > max(b[1], r["box"][1])
               and min(b[2], r["box"][2]) - max(b[0], r["box"][0]) >= UNREAD_OWN_WORD_X_SHARE * (b[2] - b[0]) for r in read):
            continue                                           # the staff's own READ word stands there
        if any(_box_share(s_, b) >= 0.25 for s_ in solids):
            continue                                           # the window holds a note's flag or head
        hits = {}
        for w in witnesses:
            if w["staff"] == c["staff"]:
                continue
            ox = min(b[2], w["box"][2]) - max(b[0], w["box"][0])
            if ox < 0.5 * min(b[2] - b[0], w["box"][2] - w["box"][0]):
                continue                                       # not at the same place
            seen = WN.near_miss(c["readings"], w["core"])
            if seen is not None and WN.ink_confirms(w["echoes"], c["staff"], b):     # 2.588 r3b: the letters stand there, by the staff's own ink
                hits.setdefault(WN.fold(w["core"]), []).append((w, seen))
        if len(hits) != 1:
            continue                                           # none fits, or two different words fit: cannot tell (rule 8)
        _group = next(iter(hits.values()))
        _best = max((x[0]["core"] for x in _group), key=lambda t: sum(1 for x in _group if x[0]["core"] == t))   # the spelling most sibling staves print
        w, seen = next(x for x in _group if x[0]["core"] == _best)
        if any(t["staff"] == c["staff"] and min(b[2], t["box"][2]) - max(b[0], t["box"][0]) > 0 for t in taken):
            continue                                           # a second window over the same printed word
        taken.append(c)
        if c["staff"] != mine or w["cell"] != ev.subject.cell:     # the bar is the sibling word's own bar: a wide window may start left of the barline
            continue
        out.append({"x_page": b[0], "box": b, "letters": [], "withheld": 0, "candidates_refused": [c["id"]], "text": w["core"], "reading": seen,
                    "witness": {"row": w["row"], "staff": w["staff"], "box": w["box"], "text": w["text"]},
                    "guess_candidates": [{"value": w["core"], "support": None}], "rule": "near_miss_of_a_sibling_word"})
    return out


@decision(
    quantity=Q.DIRECTION,
    checkable=Checkable.UNCHECKABLE,
    composed_from=(Q.DIRECTION_WORD,),
    scope=Kind.CELL,
    wants=(Q.DIRECTION_WORD, Q.INSTRUMENT, Q.SYSTEM_STAFF_COUNT, Q.DYNAMIC_LETTER, Q.DYNAMIC_LETTER_NEIGHBOURS,
           Q.SLOT_INDEX, Q.CLEF, Q.GLYPH_BOX, Q.CELL_BOX, Q.LETTER_MOLD_FILL,
           Q.GLYPH_OWNER, Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, Q.REST_IS_NOT_A_REST),
    # ROADMAP 2.721 (switch OMR_SMALL_PRINT_RULES, default ON): the last three name the notes at an "a 2" (`_part_words_by_the_line`)
    # ROADMAP 2.710 (LETTER_MOLD_FILL: `_letter_mold_words`, switch OMR_LETTER_MOLDS_FILL)   # ROADMAP 2.602 r2 (CELL_BOX: a near-miss word never crosses its barline)       # ROADMAP 2.588 r2 (GLYPH_BOX: a window that holds a note); ROADMAP 2.530 (flag OMR_ONE_READER_OF_THE_PART): the staff's kind from its part (`_staff_family`)
    # ⚠️ The subjects are the cells `Q.DIRECTION_WORD` speaks about --
    # OBSERVATIONS AND ABSTENTIONS ALIKE, because `subjects_for` reads
    # `log.all_rows()`. That is what makes the reader-unavailable state
    # REACHABLE: `gather_direction_words` files its page-wide reason on every
    # cell, so a machine with no OCR rung still ASKS this decision and still
    # gets a refusal back, rather than producing no subject and reporting a
    # silent `decided: 0`.
    subjects_from=Q.DIRECTION_WORD,
    reasons=("in_lexicon", "no_words", "reader_unavailable", "out_of_scope",
             "no_detections", "held_back"),
    mode=Mode.ADDITIVE,
)
def adjudicate_direction(ev: Evidence) -> Ruling:
    """The direction words this bar of this staff carries.

    ⚠️⚠️ THE LEXICON GATE IS THE READER'S AND NOTHING HERE TOUCHES IT.
    `direction_text` subtracts every detection from the page's ink, refuses
    the curves by fill ratio, OCRs the residue with Surya and Tesseract, and
    accepts only what `direction_lexicon.lookup` names -- **156** strings
    (`direction_lexicon.TERMS` 140 + `CONNECTIVE` 25, counted from the
    module), which CLAUDE.md records as load-bearing and never to be
    loosened. ⚠️ The figure read **181** here, in CLAUDE.md and in the
    2026-09-10 manager log until 2026-09-21; it was never 181, and the
    symbol-dossier sweep found it by counting. A word
    that reaches this decision has already been accepted; a word that did not
    arrives as an abstention with the reader's own reason on it. Re-testing
    the text here would be a second, differently spelled lexicon.

    ⚠️⚠️ SO WHAT IS LEFT TO DECIDE IS THE THREE-STATE ANSWER, AND IT IS THE
    WHOLE JOB. "There are no words in this bar" and "no reader ran over this
    page" produce the SAME empty list in the legacy path and in every figure
    derived from it, because a machine with neither `.venv-surya` nor
    Tesseract reads zero directions on every page exactly as a page with no
    directions printed on it does. `read_directions` says so in its own
    docstring and returns the counts to say it with; nothing consumed them.
    CLAUDE.md's governing rule is that **a fallback must never convert
    *cannot tell* into a definite answer**, and "this bar carries no words" is
    a definite answer. So the two are different outcomes here: a DECISION with
    an empty value, and an ABSTENTION.

    ⚠️ OWNERSHIP IS NOT RE-ASKED, unlike `adjudicate_dynamic`, and the
    asymmetry is geometric rather than an oversight. A dynamic LETTER reaches
    the exporter through a per-measure cell padded 4 to 6 staff spaces into
    the neighbouring staff, so 24% of letters stand in the wrong cell and the
    move is an ownership question. A direction word never passes through that
    frame: `direction_text._bands_for_page` works in PAGE pixels, gives the
    whole within-system gap to the upper staff and splits a between-system gap
    at its midpoint, so it "guarantees that no word is ever offered to two
    staves". The answer is already made, once, geometrically. Asking
    `Q.GLYPH_OWNER` about a word the detector never detected would also have
    nothing to answer with -- there is no contested detection to arbitrate.

    ⚠️ THE TWO RUNGS' DISAGREEMENT IS RECORDED AND NOT RE-ARBITRATED. Where
    Surya and Tesseract both accept and name different words the reader takes
    Surya by a documented precedence and counts the conflict; that count rides
    on the row. Moving the two rungs into the record as two INDEPENDENT
    readings -- which is what `READERS` is for, and what would let this
    decision weigh them -- means returning per-rung readings from
    `read_directions`, a change to the reader itself. That is not a wiring
    change and is deliberately not made here.
    """
    # ROADMAP 2.721: an "a 2" / "1." printed between a staff striking two notes there and one striking a single note is the single line's. ONE
    # verdict says both that it left this bar and which bar has it: the receiving bar may hold no word of its own and is then never asked.
    away = _part_words_by_the_line(ev) if _small_rules.on("part_word") else []
    moved: Dict[str, Any] = {"words_of_the_staff_below": away} if away else {}
    given_below = frozenset(w["witness"]["row"] for w in away)
    # ⚠️ SELF_AND_DESCENDANTS, AND THE DEFAULT WOULD HAVE READ NOTHING. A
    # word is gathered on the CANDIDATE's own glyph subject -- one row per
    # piece of word-shaped ink -- while the page-wide states are filed on the
    # CELL. `Scope.EXACT` sees only the second, so with the default this
    # decision would have reported `no_words` on every bar that HAS a word:
    # the "declared input that could never answer" shape, which this path has
    # now hit three times (`Q.STEM`'s 916 unread rows, `arc_owner`'s frame,
    # `wedge_anchor`'s ORDER position).
    rows = [r for r in ev.rows(Q.DIRECTION_WORD, scope=Scope.SELF_AND_DESCENDANTS) if r.id not in given_below]
    if rows:
        # ⚠️ ORDERED BY PAGE x, the only frame these carry. It is used to
        # order marks WITHIN one bar and is never compared against a notehead
        # box: `Q.GLYPH_BOX` carries a CANONICAL x, and mixing the two frames
        # is the fault that made `Q.ONSET_COLUMN` report 1,062 columns of
        # nothing.
        words = []
        for row in rows:
            d = row.detail or {}
            words.append({
                "text": str(row.value),
                "category": d.get("category"),
                "placement": d.get("placement"),
                "x_page": d.get("x_page"),
                "reader": d.get("winning_reader"),
                # ONE marking: the word and the dynamic glyph(s) it includes
                # (`più f`); the export writes them as one direction and the
                # dynamic reader does not write the glyph a second time.
                "includes_dynamic_glyphs": list(
                    d.get("includes_dynamic_glyphs") or ()),
                "dynamics": list(d.get("dynamics") or ()),
            })
        words.sort(key=lambda w: (w["x_page"] if w["x_page"] is not None
                                  else 0.0, w["text"]))
        # ROADMAP 2.67b: a word printed where its kind is never printed is
        # HELD BACK -- out of the value, counted as unread (Sean 2026-10-12)
        # -- and only on POSITIVE evidence of the wrong place: a staff whose
        # instrument is not decided holds nothing back (rule 8).
        held = []
        kept = []
        for w in words:
            why = _held_back(ev, w)
            if why is None:
                kept.append(w)
            else:
                held.append({**w, **why})
        if not kept:
            return Ruling.abstain("held_back", held_back=held,
                                  n_held_back=len(held), **moved)
        return Ruling(value=[w["text"] for w in kept], reason="in_lexicon",
                      used=tuple(r.id for r in rows),
                      detail={"words": kept, "n_words": len(kept),
                              "held_back": held, "n_held_back": len(held),
                              **_unread_line_extras(ev), **moved})

    blocked = [a for a in ev.refusals(Q.DIRECTION_WORD,
                       scope=Scope.SELF_AND_DESCENDANTS)
               if a.reason in (ABSTAIN.READER_UNAVAILABLE,
                               ABSTAIN.NOT_IMPLEMENTED)]
    if blocked:
        # ⚠️ AN ABSTENTION, NOT AN EMPTY VALUE. This is the one branch the
        # whole family is built around; see the docstring.
        return Ruling.abstain(ABSTAIN.READER_UNAVAILABLE,
                              blocked_rows=len(blocked),
                              note=(blocked[0].detail or {}).get("note"), **moved)
    off = [a for a in ev.refusals(Q.DIRECTION_WORD,
                       scope=Scope.SELF_AND_DESCENDANTS)
           if a.reason == ABSTAIN.OUT_OF_SCOPE]
    if off:
        return Ruling.abstain(ABSTAIN.OUT_OF_SCOPE, blocked_rows=len(off), **moved)

    refusals = ev.refusals(Q.DIRECTION_WORD,
                       scope=Scope.SELF_AND_DESCENDANTS)
    if not refusals and moved:                    # ROADMAP 2.721: its only words were the staff below's; it carries none
        return Ruling(value=[], reason="no_words", detail=moved)
    if not refusals:
        # No row of any kind. `subjects_from` means this cannot be reached
        # from a real gather -- a subject EXISTS because a row named it -- so
        # this is the unreachable-by-construction case, reported rather than
        # assumed away. ⚠️ `NO_DETECTIONS` and not a new word: the vocabulary
        # already names "this reader produced no row here", and inventing a
        # second spelling for it would make a typo indistinguishable from an
        # absent reading, which is what the closed vocabulary is for.
        return Ruling.abstain(ABSTAIN.NO_DETECTIONS)
    reasons: Dict[str, int] = {}
    for a in refusals:
        reasons[str(a.reason)] = reasons.get(str(a.reason), 0) + 1
    # ⚠️ A DECISION, and it is entitled to be one: the rungs RAN over this
    # bar's bands and either found no word-shaped ink or read nothing the
    # lexicon names. That is a reading of the page, not a missing rung.
    return Ruling(value=[], reason="no_words",
                  detail={"refusals": reasons,
                          "candidates_refused": sum(
                              n for r, n in reasons.items()
                              if r in (ABSTAIN.NO_READING,
                                       ABSTAIN.NOT_IN_LEXICON)),
                          **_unread_line_extras(ev), **moved})


def _part_words_by_the_line(ev: Evidence) -> List[Dict[str, Any]]:
    """ROADMAP 2.721 (`OMR_SMALL_PRINT_RULES`, rule `part_word`): this bar's part words that are the staff below's, each with the bar it goes to
    (`cell`). INK OR BOX: where the word stands -- ink (its line's own components); how many notes a staff strikes there -- the heads kept as heads,
    counted by their boxes (where to look), so the answer is written GUESSED (blue) with both owners."""
    me, system = ev.subject, ev.subject.at(Kind.SYSTEM)
    words = [r for r in ev.rows(Q.DIRECTION_WORD, scope=Scope.SELF_AND_DESCENDANTS)
             if _small_rules.is_part_word(r.value) and (r.detail or {}).get("placement") == "below" and (r.detail or {}).get("bbox_page_px")]
    if not words:
        return []
    below, events, away = Subject(Kind.STAFF, page=me.page, system=me.system, staff=me.staff + 1), _gap_staff_events(ev, system), []
    theirs = [o.detail["bbox_page_px"] for o in ev.rows(Q.DIRECTION_WORD, scope=Scope.SELF_AND_DESCENDANTS, subject=below)
              if (o.detail or {}).get("bbox_page_px") and _small_rules.is_part_word(o.value)]
    for r in words:
        box = [float(v) for v in r.detail["bbox_page_px"]]
        cell = next((c.subject.cell for c in ev.rows(Q.CELL_BOX, scope=Scope.SELF_AND_DESCENDANTS, subject=below)
                     if isinstance(c.value, (list, tuple)) and len(c.value) == 4 and c.value[0] <= (box[0] + box[2]) / 2 < c.value[2]), None)
        if cell is None or any(abs(b[0] - box[0]) <= 2 * (box[2] - box[0]) for b in theirs):
            continue          # NEVER a second "a 2" on a staff that has its own there
        n_above = _heads_struck_at(events.get(me.at(Kind.STAFF).to_key(), ()), r.subject.cell, box)
        n_below = _heads_struck_at(events.get(below.to_key(), ()), cell, box)
        if not _small_rules.part_word_is_the_staff_belows(n_above, n_below):
            continue
        away.append({"cell": Subject(Kind.CELL, page=me.page, system=me.system, staff=me.staff + 1, cell=cell).to_key(),
                     "x_page": r.detail.get("x_page"), "box": box, "text": str(r.value), "rule": _small_rules.PART_WORD_RULE,
                     "witness": {"row": r.id, "staff": me.at(Kind.STAFF).to_key(), "box": box, "text": str(r.value)},
                     "guess_candidates": [{"value": str(r.value), "owner": "this staff: a single line at the word", "support": 1.0},
                                          {"value": str(r.value), "owner": "the staff above, under which it is printed: two notes at the word",
                                           "support": 0.0}]})
    return away


def _heads_struck_at(events: Sequence[Dict[str, Any]], cell: Optional[int], box: Sequence[float]) -> Optional[int]:
    """How many noteheads the staff strikes at a word: the column of this bar's heads the word stands most over, else the next one to its right, no
    further on than the word's own width. None = no head there. (Taking the first head that ends right of the word's start gave Brahms p4 Clarinet
    75 the two-note chord BEFORE the single note its "a 2" stands over.)"""
    heads = sorted((e for e in events if e["kind"] == "notehead" and e["cell"] == cell), key=lambda e: e["cx"])
    cols: List[List[Dict[str, Any]]] = []
    for e in heads:
        if cols and e["cx"] - cols[-1][0]["cx"] <= 1.2 * (cols[-1][0]["x1"] - cols[-1][0]["x0"]):
            cols[-1].append(e)
        else:
            cols.append([e])
    over = [(min(box[2], max(e["x1"] for e in c)) - max(box[0], min(e["x0"] for e in c)), c) for c in cols]
    best = max((o for o in over if o[0] > 0), key=lambda o: o[0], default=None)
    if best is None:
        best = next((o for o in over if o[1][0]["x0"] >= box[2] and o[1][0]["x0"] - box[2] <= box[2] - box[0]), None)
    return len({round(e["cy"]) for e in best[1]}) if best else None


def _term_groups(text: str):
    """The terms-library entries a direction's words name: one group for
    the whole string when the library holds it (`con sord.`, `Allegro con
    brio`), else one group per word. A group is every entry its string may
    be (`Ped.` is the English, Italian and French pedal)."""
    from ... import musical_terms as MT
    from ...direction_lexicon import _normalise
    whole = MT.lookup(text)
    if whole:
        return [whole]
    return [g for g in (MT.lookup(_normalise(t)) for t in text.split()) if g]


def _staff_family(ev: Evidence, subject) -> Optional[str]:
    v = ev.verdict(Q.INSTRUMENT, subject=subject)
    value = getattr(v, "value", None) if v is not None else None
    if isinstance(value, dict):
        return value.get("family")
    return None


#: `staff_family` kind -> the `instruments.Instrument.family` word `musical_terms.FAMILY_OF` speaks in.
_PART_KIND_TO_FAMILY = {"strings": "string", "woodwind": "woodwind", "brass": "brass"}


def _staff_family_by_part(ev: Evidence, subject) -> Optional[str]:
    """ROADMAP 2.530 (`OMR_ONE_READER_OF_THE_PART`, off -> None, the old answer). A staff with no name of its own takes the KIND of the part it
    continues (`staff_family.part_of`: its DECIDED slot's named staves, all one of strings / woodwind / brass). NEVER from position alone,
    never where the part's named staves disagree, never percussion or an unknown kind; a staff's own name always wins (asked first, above)."""
    from .. import staff_family as SF
    if not SF.one_reader_enabled() or subject is None:
        return None
    part = SF.part_of(*SF.part_mates_from(
        lambda s: ev.verdict(Q.INSTRUMENT, subject=s), lambda s: ev.verdict(Q.SLOT_INDEX, subject=s),
        lambda d: ev.verdicts(Q.SLOT_INDEX, scope=Scope.SELF_AND_DESCENDANTS, subject=d),
        lambda s: ev.verdict(Q.CLEF, subject=s), subject))
    if part.get("source") != SF.SOURCE_SAME_PART:
        return None
    return _PART_KIND_TO_FAMILY.get(part.get("family"))


def _held_back(ev: Evidence, word: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """Why this word is not where its kind is printed, or None to keep it.

    FAMILY: a technique word on a staff of another family (`pizz.` under a
    horn) -- `musical_terms.FAMILY_OF`. HEADING: a movement or section
    heading (`Allegro`, `Trio`) is printed above the system and above the
    first string staff (Sean 2026-10-12), or under the system's last staff
    (the print: Breitkopf Brahms 1 p3), so in the band under any other staff
    it is not one -- `musical_terms.is_heading`. Each needs the staff's
    instrument DECIDED; undecided keeps the word."""
    from ... import musical_terms as MT
    groups = _term_groups(word.get("text") or "")
    if not groups:
        return None
    staff = ev.subject.at(Kind.STAFF)
    family = _staff_family(ev, staff) or _staff_family_by_part(ev, staff)      # ROADMAP 2.530: else its part

    allowed = None
    for group in groups:
        fams = set()
        for m in group:
            got = MT.FAMILY_OF.get(m.term.id)
            if got is None:
                fams = None
                break
            fams.update(got)
        if fams is not None:
            allowed = fams if allowed is None else (allowed & fams)
    if allowed is not None and family is not None and family not in allowed:
        return {"held_reason": "wrong_family", "staff_family": family,
                "families": sorted(allowed)}

    heading = all(MT.is_heading(m.term) for m in groups[0])
    if not heading or word.get("placement") != "below":
        return None
    count = ev.verdict(Q.SYSTEM_STAFF_COUNT, subject=ev.subject.at(Kind.SYSTEM))
    n = getattr(count, "value", None) if count is not None else None
    if isinstance(n, int) and staff.staff + 1 >= n:
        # ⚠️ KEPT, AND THE PRINT SAYS SO: Breitkopf Brahms 1 p3 prints
        # `Allegro` (bar 38) above the system AND under the K.-B., not above
        # the violins (out/print/2.67b/). An edition repeats a heading over
        # its first string staff OR under its last staff.
        return None
    below = Subject(Kind.STAFF, page=staff.page, system=staff.system,
                    staff=staff.staff + 1)
    below_family = _staff_family(ev, below) or _staff_family_by_part(ev, below)
    if family is None or below_family is None:
        return None
    if below_family == "string" and family != "string":
        return None                     # the band above the first string staff
    return {"held_reason": "heading_out_of_place", "staff_family": family,
            "below_family": below_family}


# ─────────────────────────────────────────────────────────────────────────────
# ROADMAP 2.13: the printed bar number
# ─────────────────────────────────────────────────────────────────────────────

import re as _re

_BAR_NUMBER_DIGITS = _re.compile(r"\d+")


def _bar_number_from_text(text: str) -> Optional[int]:
    """The integer a printed numeral names, or `None` if `text` is not one.

    ⚠️ A SECOND COPY OF `bar_number_text.bar_number_from_text`, DELIBERATELY.
    ADJUDICATE reads a FROZEN log and may import nothing that touches a
    raster or a subprocess -- `bar_number_text` imports `pytesseract` and
    `PIL` at call time inside `read_crop`, which this module must never do.
    The two are asserted equal by `test_staged_printed_bar_number.py` so they
    cannot drift; duplicating the five-line predicate is cheaper than a
    shared import that would make this decision's module graph reach a
    subprocess-capable reader.
    """
    if not text:
        return None
    runs = _BAR_NUMBER_DIGITS.findall(text)
    if len(runs) != 1:
        return None
    try:
        n = int(runs[0])
    except ValueError:
        return None
    if n <= 0 or n > 9999:
        return None
    return n


@decision(
    quantity=Q.PRINTED_BAR_NUMBER,
    checkable=Checkable.UNCHECKABLE,
    composed_from=(Q.PRINTED_BAR_NUMBER,),
    scope=Kind.SYSTEM,
    wants=(Q.PRINTED_BAR_NUMBER,),
    reasons=("read", "no_reading", "not_numeric",
             "ambiguous_multiple_readings"),
    mode=Mode.ADDITIVE,
)
def adjudicate_printed_bar_number(ev: Evidence) -> Ruling:
    """What the numeral GATHER read above this system's first bar MEANS, as
    an integer -- "what does this ONE thing mean, on what evidence" (ADJUDICATE,
    CLAUDE.md §4a).

    ⚠️ IT NEVER COMPARES AGAINST THE FILE'S OWN BAR COUNT. That comparison is
    a fact about the DOCUMENT's joined parts (`tools.omr.staged.export.
    _document_bar_offsets`), which does not exist until EXPORT -- this
    decision runs over the GATHERED log alone, exactly like every other
    ADJUDICATE decision, and reports only what the numeral itself says.
    `_printed_bar_number_check` (`export.py`) is where the two facts meet,
    and it NEVER renumbers or inserts a bar from the result -- see that
    function's own docstring.

    ⚠️ A REHEARSAL LETTER IS NOT THIS QUANTITY. Some editions print a
    rehearsal letter in the same spot a bar number would occupy on another;
    `_bar_number_from_text` refuses anything that is not EXACTLY one run of
    digits, so `"A"`, `"12 3"` (two runs -- which one is the bar number is a
    guess this refuses to make, CLAUDE.md rule 6) and an empty read all
    abstain rather than being coerced into a number.
    """
    rows = ev.rows(Q.PRINTED_BAR_NUMBER)
    if not rows:
        refusals = ev.refusals(Q.PRINTED_BAR_NUMBER)
        return Ruling.abstain("no_reading", n_refusals=len(refusals),
                              reasons=sorted({str(a.reason) for a in refusals}))

    numeric = [(row, _bar_number_from_text(str(row.value))) for row in rows]
    numeric = [(row, n) for row, n in numeric if n is not None]
    if not numeric:
        return Ruling.abstain("not_numeric",
                              texts=[str(row.value) for row in rows])

    values = sorted({n for _row, n in numeric})
    if len(values) > 1:
        candidates = tuple(Candidate(value=n, support=1.0) for n in values)
        return Ruling.narrow(candidates, "ambiguous_multiple_readings",
                             used=tuple(row.id for row, _n in numeric),
                             readings=values)

    row, n = numeric[0]
    return Ruling(value=n, reason="read", used=(row.id,),
                  detail={"raw_text": str(row.value)})


# ─────────────────────────────────────────────────────────────────────────────
# ROADMAP 2.694 (switch OMR_ONE_DYNAMIC_READ_WHOLE, ON since landing run 13): whose is a dynamic printed in the gap between two staves
# ─────────────────────────────────────────────────────────────────────────────

#: a note stands AT a gap dynamic where its centre is within this many staff spaces of the mark's ink centre (the 2.694 dry run's; a
#: cut-off on two plates: it may only NARROW, and `gap_owner` only narrows)
GAP_NOTE_AT_SPACES = 2.0
#: the staff below "has its own like mark there" within this many staff spaces of the gap mark's centre (`dynamic_mark.SAME_PLACE_SPACES`)
GAP_OWN_MARK_SPACES = 1.5


def _gap_staff_events(ev: Evidence, system: Subject) -> Dict[str, List[Dict[str, Any]]]:
    """The notes and rests of every staff of the system, by staff key: each {key, cell, kind, cx, cy, x0, x1} in page pixels (the glyph's
    box: where to look; a head or rest the system refused is left out). The staff is `Q.GLYPH_OWNER`'s, else the cell's own."""
    out: Dict[str, List[Dict[str, Any]]] = collections.defaultdict(list)
    for row in ev.rows(Q.GLYPH_BOX, scope=Scope.SELF_AND_DESCENDANTS, subject=system):
        category = (row.detail or {}).get("category")
        if category not in ("notehead", "rest"):
            continue
        box = (row.detail or {}).get("bbox_page_px")
        if not box or len(box) != 4 or row.subject.cell is None:
            continue
        if category == "notehead":
            refusal = ev.verdict(Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, subject=row.subject)
        else:
            refusal = ev.verdict(Q.REST_IS_NOT_A_REST, subject=row.subject)
        if refusal is not None and refusal.value is True:
            continue
        owner = ev.verdict(Q.GLYPH_OWNER, subject=row.subject)
        staff_key = str(owner.value) if owner is not None and owner.value else row.subject.at(Kind.STAFF).to_key()
        out[staff_key].append({"key": row.subject.to_key(), "cell": int(row.subject.cell), "kind": category,
                               "x0": float(box[0]), "x1": float(box[2]), "cx": (float(box[0]) + float(box[2])) / 2,
                               "cy": (float(box[1]) + float(box[3])) / 2})
    return out


def _comes_in_at(events: Sequence[Dict[str, Any]], before: Sequence[Dict[str, Any]], cx: float, reach: float) -> Tuple[bool, bool]:
    """(a note begins at the mark, it comes in after rests): the note nearest the mark within `reach` px, and the event before it in
    `events` (else the last of `before`, the bar before; none at all counts as coming in) is a rest. The 2.694 dry run's test."""
    notes = [e for e in events if e["kind"] == "notehead" and abs(e["cx"] - cx) <= reach]
    if not notes:
        return False, False
    n = min(notes, key=lambda e: abs(e["cx"] - cx))
    prior = sorted((e for e in events if e["cx"] < n["x0"] - 2), key=lambda e: e["cx"])
    if prior:
        return True, prior[-1]["kind"] == "rest"
    last = sorted(before, key=lambda e: e["cx"])
    return True, (not last) or last[-1]["kind"] == "rest"


def _rests_the_whole_bar(ev: Evidence, cell: Subject, events: Sequence[Dict[str, Any]]) -> Optional[bool]:
    """ROADMAP 2.721 (`OMR_SMALL_PRINT_RULES`, rule `gap_dynamic`). True where this bar of this staff was READ as one whole rest and nothing else
    (its length DECIDED here, from its own shape and ink); False where a note is read in it; None where it cannot be told: no rest read, a rest open
    or refused, or a notehead box refused for any reason but being a second box or another staff's ink."""
    if any(e["kind"] == "notehead" for e in events):
        return False
    if len(events) != 1:
        return None
    rest = Subject.from_key(events[0]["key"])
    d = ev.verdict(Q.DURATION, subject=rest)
    if d is None or d.outcome is not Outcome.DECIDED or str((d.detail or {}).get("rest") or "").lower() != "restwhole":
        return None
    staff = cell.at(Kind.STAFF).to_key()
    for row in ev.rows(Q.GLYPH_BOX, scope=Scope.SELF_AND_DESCENDANTS, subject=cell):
        if (row.detail or {}).get("category") not in ("notehead", "rest") or row.subject.to_key() == rest.to_key():
            continue
        owner = ev.verdict(Q.GLYPH_OWNER, subject=row.subject)
        if owner is not None and owner.value and str(owner.value) != staff:
            continue
        q = Q.NOTEHEAD_IS_NOT_A_NOTEHEAD if row.detail["category"] == "notehead" else Q.REST_IS_NOT_A_REST
        no = ev.verdict(q, subject=row.subject)
        if no is None or no.value is not True or not str(no.reason or "").endswith(("duplicate_box", "belongs_to_a_nearer_staff")):
            return None
    return True


@decision(
    quantity=Q.DYNAMIC_GAP_OWNER,
    checkable=Checkable.UNCHECKABLE,
    composed_from=(Q.DYNAMIC_IN_A_GAP, Q.DYNAMIC_PAGE_READ, Q.VOICES, Q.GLYPH_BOX, Q.GLYPH_OWNER,
                   Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, Q.REST_IS_NOT_A_REST),
    scope=Kind.CELL,
    wants=(Q.DYNAMIC_IN_A_GAP, Q.DYNAMIC_PAGE_READ, Q.VOICES, Q.GLYPH_BOX, Q.GLYPH_OWNER,
           Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, Q.REST_IS_NOT_A_REST,
           Q.DURATION),       # ROADMAP 2.721 (OMR_SMALL_PRINT_RULES, ON): is the rest above read as a whole rest
    subjects_from=Q.DYNAMIC_IN_A_GAP,
    reasons=("every_gap_dynamic_stays_above", "a_part_comes_in_below", _small_rules.STAFF_ABOVE_RESTS_REASON),
    mode=Mode.ADDITIVE,
)
def adjudicate_dynamic_gap_owner(ev: Evidence) -> Ruling:
    """ROADMAP 2.694: which dynamics printed in the gap OVER this bar are this bar's top voice's -- the page-read row ids.

    THE RULE (`dynamic_mark.gap_owner`, in a musician's words): a dynamic between two staves is the staff ABOVE's -- it sits under the
    staff it belongs to (Sean 2026-10-09) -- unless this bar below holds two voices of different rhythm, its top voice comes in at the
    mark after rests, nothing comes in above, this staff has no like mark of its own there, and (a level) the staff above already
    carries it or (an accent) the staff above strikes no note there. Then both owners fit: NARROWED {[], ids} for INFER. Where the mark
    is printed (above or below a staff) is not itself a test (Sean 2026-12-27). NEVER decided on the staff below here; never by
    distance; an unknown (voices not decided, no note read) counts as not holding, so the mark stays above, DECIDED.

    INK OR BOX: the mark's place and spelling -- ink (`dynamic_mark`); the bar's voices -- `Q.VOICES` (stems, rests, onsets); where each
    note and rest stands -- box (the glyph's box: where to look); "at the mark" -- the box centre within `GAP_NOTE_AT_SPACES` of the
    mark's ink centre (a cut-off: it only narrows); what the staff above carries -- its own read marks earlier in the system (ink)."""
    gaps = list(ev.rows(Q.DYNAMIC_IN_A_GAP))
    system = ev.subject.at(Kind.SYSTEM)
    below_staff = ev.subject.at(Kind.STAFF).to_key()
    reads = []
    for r in ev.rows(Q.DYNAMIC_PAGE_READ, scope=Scope.SELF_AND_DESCENDANTS, subject=system):
        d = r.detail or {}
        if d.get("kind") == "dynamic" and d.get("owner") and d.get("bbox_page_px"):
            reads.append({"id": r.id, "spelling": str(r.value), "owner": d["owner"], "bbox": [float(v) for v in d["bbox_page_px"]],
                          "staff_key": Subject.from_key(d["owner"]).at(Kind.STAFF).to_key()})
    events = _gap_staff_events(ev, system)
    cell = int(ev.subject.cell)
    mine = [e for e in events.get(below_staff, ()) if e["cell"] == cell]
    mine_before = [e for e in events.get(below_staff, ()) if e["cell"] == cell - 1]
    vv = ev.verdict(Q.VOICES, subject=ev.subject)
    streams: List[List[Dict[str, Any]]] = []
    if vv is not None and isinstance(vv.value, dict) and int(vv.value.get("n_voices") or 0) >= 2:
        by_key = {e["key"]: e for e in mine}
        streams = [[by_key[k] for k in v if k in by_key] for v in (vv.value.get("voices") or ())]
        streams = [s for s in streams if s]
    differ = False
    top: List[Dict[str, Any]] = []
    if len(streams) >= 2:
        cols = _onset_columns([(e["key"], e["cell"], e["kind"], (e["x0"], e["x1"])) for s in streams for e in s])
        col_of = {k: i for i, c in enumerate(cols) for k in c.keys}
        differ = len({frozenset(col_of.get(e["key"]) for e in s) for s in streams}) >= 2
        heads_y = [(sum(e["cy"] for e in s if e["kind"] == "notehead") / max(1, sum(1 for e in s if e["kind"] == "notehead")), i)
                   for i, s in enumerate(streams) if any(e["kind"] == "notehead" for e in s)]
        if heads_y:
            top = streams[min(heads_y)[1]]
    narrowed: List[str] = []
    the_playing_staffs: List[str] = []        # ROADMAP 2.721: the marks this bar's staff owns because the staff above rests the bar
    facts = []
    from .. import dynamic_mark as _dmk
    for g in gaps:
        d = g.detail or {}
        bb, sp = d.get("bbox_page_px"), d.get("space_page_px")
        if not bb or not sp or not d.get("owner"):
            continue
        cx = (float(bb[0]) + float(bb[2])) / 2
        reach = GAP_NOTE_AT_SPACES * float(sp)
        owner = Subject.from_key(d["owner"])
        above_staff = owner.at(Kind.STAFF).to_key()
        above = [e for e in events.get(above_staff, ()) if e["cell"] == int(owner.cell)]
        above_before = [e for e in events.get(above_staff, ()) if e["cell"] == int(owner.cell) - 1]
        b_at, b_in = _comes_in_at(top, mine_before, cx, reach) if top else (False, False)
        a_at, a_in = _comes_in_at(above, above_before, cx, reach)
        strikes = any(e["kind"] == "notehead" and abs(e["cx"] - cx) <= reach for e in above)
        own_here = any(r["id"] != d.get("page_read_row") and r["staff_key"] == below_staff and r["spelling"] == str(g.value)
                       and abs((r["bbox"][0] + r["bbox"][2]) / 2 - cx) <= GAP_OWN_MARK_SPACES * float(sp) for r in reads)
        earlier = [r for r in reads if r["staff_key"] == above_staff and r["bbox"][0] < float(bb[0]) - 0.5 * float(sp)]
        carries = max(earlier, key=lambda r: r["bbox"][0])["spelling"] if earlier else None
        res = _dmk.gap_owner(str(g.value), differ, b_at and b_in, a_at and a_in, carries, above_strikes_here=strikes,
                             below_has_its_own_here=own_here)
        facts.append({"page_read_row": d.get("page_read_row"), "spelling": str(g.value), "voices_below_differ": differ,
                      "below_top_comes_in": b_at and b_in, "above_comes_in": a_at and a_in, "above_carries": carries,
                      "above_strikes_here": strikes, "below_has_its_own_here": own_here, "narrowed": res["narrowed"]})
        if _small_rules.on("gap_dynamic") and d.get("page_read_row"):
            rests = _rests_the_whole_bar(ev, owner, above)
            plays = any(e["kind"] == "notehead" and e["x1"] >= float(bb[0]) - reach for e in mine)
            facts[-1].update(above_rests_the_bar=rests, below_plays_from_here=plays)
            if _small_rules.gap_mark_is_the_playing_staffs(rests, plays, own_here):
                the_playing_staffs.append(str(d["page_read_row"]))
                continue
        if res["narrowed"] and d.get("page_read_row"):
            narrowed.append(str(d["page_read_row"]))
    if the_playing_staffs and not narrowed:
        return Ruling(value=sorted(the_playing_staffs), reason=_small_rules.STAFF_ABOVE_RESTS_REASON,
                      detail={"marks": facts, "switch": _small_rules.ENV})
    if the_playing_staffs:                    # beside an open mark of the same bar: both are this bar's or only the sure one is
        return Ruling.narrow([Candidate(sorted(narrowed + the_playing_staffs), 0.0), Candidate(sorted(the_playing_staffs), 0.0)],
                             "a_part_comes_in_below", marks=facts, switch=_dmk.SWITCH)
    if not narrowed:
        return Ruling(value=[], reason="every_gap_dynamic_stays_above", detail={"marks": facts, "switch": _dmk.SWITCH})
    return Ruling.narrow([Candidate(sorted(narrowed), 0.0), Candidate([], 0.0)], "a_part_comes_in_below",
                         marks=facts, switch=_dmk.SWITCH)
