"""ROADMAP 2.629 -- A STACCATO IS A SMALL ROUND DOT STANDING ON ITS OWN, AND IT BELONGS TO THE NOTE WHOSE HEAD STANDS NEAREST IT, ON EITHER STAFF
(STAGED ADJUDICATE `rhythm.adjudicate_dot_role`, EXPORT `export._place_dot_role_marks`; switch `OMR_STACCATO_DOT_ON_ITS_OWN`, LANDED ON 2026-12-23, deny-list:
ON unless the value is 0/false/no/off; unset is ON).

THE CAUSE (Probes BS and BT, `benchmarks/loss-ledger-2601-2026-12/FINDINGS.md`; verified in the tree): `adjudicate_dot_role` decided "staccato" from
where the dot's BOX sits and nothing else -- any small-dot box centred over a head and at least 0.75 sp above or below it, with no limit how far -- and
gave it to the head whose BOX CENTRE was nearest, home staff first. So the knob of an f under the staff, a piece of a tie or beam, or the full stop of
"cresc." became a staccato on the note above, and a dot printed between two staves, boxed in BOTH strips, went in the wrong strip to a home head 2 to 9 sp
away while a head of the other staff stood within 1 sp. Each dot was decided once per STRIP, not once per printed dot.

THE RULES, in this order (each runs only on a dot today's reader already decided "staccato": the augmentation windows run first and are untouched, so a
dot beside a head stays an augmentation dot):

 A. IS IT A DOT AT ALL. "A staccato is a small round dot standing on its own, just above or below its note." Never a dot that is one piece with another
    mark; never the full stop of a word.
      Sean 2026-10-09 (DECISIONS): *"a dot can not fully or mostly overlap a flag but it can touch it"*. Sean 2026-11-26 (DECISIONS): a staccato may be
      printed touching a staff line (*"IT is actually a Stacatto mark"*), and touching a staff line is not a test. OURS, NOT PUT BACK TO HIM: the flag
      ruling extended to the knob of a letter (an f or sf) and to a piece of a tie or beam.
    READ FROM INK: the page strokes under the dot's box (`Q.GLYPH_STROKES` `page_ink`, GATHER's page stroke map: staff lines already erased), with the
    stems and lines (`line` strokes) and the ink its own note's head / stem / rest claim names (a dot touching its note shares that ink) taken away.
    One piece with another mark = some ink stroke under the box RUNS ON PAST IT (less than `ink_owner.LETTER_MOSTLY` of the stroke's own extent stands
    inside the box -- the register's existing letter cut, not tuned here), or the ink inside the box is more than one stroke (a dot is one piece of ink).
    A mark that only TOUCHES the dot is a separate stroke outside the box and is never counted (his "it can touch it"). Nothing under the box once the
    stems and lines are gone -> cannot tell -> unchanged (rule 8).
    The full stop of a word: the word reader READ the word ending in "." and its read box ends on this dot's ink, on the word's line. The boxes say where
    to look; that it is a full stop is the word reader's reading of that ink.
    The knob of a dynamic: the dynamic letters reader READ the letters (f, ff, sf: its text is read) and all of the dot's ink lies inside the letters' area
    (the register's own area-by-ink rule, `ink_owner.area_claims_by_ink`, +1 px). NEVER a word claim in general: a direction word's letters or rectangle
    (Brahms p4 Oboe 76: "a 2" names the staccato under it among its letters) and a dynamic area the reader could not read (no text: Brahms p1 Violin 9)
    would each lose a real staccato -- the first dry run lost both.
 B. WHICH NOTE. "A real dot belongs to the note whose head stands nearest it, above or below, on either staff; never to a farther head while a nearer
    one stands in the same column." Sean 2026-10-07 *"9 belongs to viola staff"*; 2026-10-12 *"stacato mark belonging to the staff above"*; 2026-12-22
    *"Stacato and accents need to be attached to a specific note. It doesn't matter what pitch they are or how many heads are on the stem."*
    READ FROM INK: the dot's place is its own ink stroke; each head's place is its own ink (`Q.HEAD_INK` `trimmed`, the head trimmed to its own ink at
    GATHER; where none was filed the head's box is used and the detail says `box`). The column: the dot's ink centre stands over the head's ink. The
    candidates: every real head (not refused, not owned by another staff, not a page-own guess) of this staff's bar and of the staves just above and
    below in the same bar. The nearest by the gap between the two inks wins; the head today's reader chose is replaced only when another head stands
    STRICTLY nearer. THE BOUNDARY: on both truth publishers the head the dot belongs to stands 0.0-1.0 sp from its ink and the far head 2-9 sp; the rule
    takes "nearer", with no distance limit of its own (Probe BS's distance limit failed on Brahms). It may only NARROW until a third publisher confirms it.
 C. ONE PRINTED DOT IS DECIDED ONCE. The copies of one dot in two strips are the same ink; by rule B both go to the same nearest head, and the file
    writes one staccato on a note however many copies name it (`export._place_dot_role_marks`, `one_printed_dot_written_once`).
"""
from __future__ import annotations

import os
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

ENV = "OMR_STACCATO_DOT_ON_ITS_OWN"


def enabled() -> bool:
    """ROADMAP 2.629, LANDED ON 2026-12-23: ON unless the value is 0/false/no/off (deny-list); unset is ON."""
    return os.environ.get(ENV, "").strip().lower() not in ("0", "false", "no", "off")


#: the three refusals rule A adds to `adjudicate_dot_role`'s reasons
ONE_PIECE_REASON = "one_piece_with_another_mark"
FULL_STOP_REASON = "a_words_full_stop"
DYNAMIC_REASON = "ink_of_a_read_dynamic"
REASONS = (ONE_PIECE_REASON, FULL_STOP_REASON, DYNAMIC_REASON)

#: the ink a dot never yields to: its own note's (a dot touching its note shares the note's page stroke; `ink_owner.OWN_KINDS["dot"]`)
NOTE_OWNERS = ("head", "stem", "rest", "whole_rest")


def _share(e: Sequence[Any], bb: Sequence[float]) -> float:
    from . import ink_owner as _IO
    return _IO.stroke_share_in_box(e, bb)


def dot_on_its_own(page_ink: Optional[Sequence[Sequence[Any]]], dot_box_page: Optional[Sequence[float]],
                   note_strokes: Iterable[int] = ()) -> Tuple[str, Dict[str, Any]]:
    """RULE A by ink. PURE. -> (`"alone"` | `"one_piece"` | `"unseen"`, detail). `page_ink` = `[[page stroke, px, line, x0, y0, x1, y1], ...]` under the
    dot's box (`Q.GLYPH_STROKES`); `dot_box_page` = the box in page px (where to look); `note_strokes` = page strokes its note's own claims name.
    `"alone"` carries `ink` = the dot's own ink extent [x0, y0, x1, y1] (page px)."""
    from . import ink_owner as _IO
    if not page_ink or not dot_box_page or len(dot_box_page) < 4:
        return "unseen", {"why": "no page ink under the box"}
    bb = [float(v) for v in dot_box_page[:4]]
    noted = {int(s) for s in note_strokes}
    rest = [e for e in page_ink if len(e) >= 7 and not bool(e[2]) and int(e[0]) not in noted]
    if not rest:
        return "unseen", {"why": "only stems, lines or its own note's ink under the box"}
    past = [e for e in rest if _share(e, bb) < _IO.LETTER_MOSTLY]
    own = [e for e in rest if _share(e, bb) >= _IO.LETTER_MOSTLY]
    det: Dict[str, Any] = {"own": [[int(e[0]), round(_share(e, bb), 3)] for e in own],
                           "past": [[int(e[0]), round(_share(e, bb), 3)] for e in past]}
    if past:
        return "one_piece", {**det, "why": "its ink runs on past the dot"}
    if len(own) > 1:
        return "one_piece", {**det, "why": "more than one piece of ink"}
    e = own[0]
    return "alone", {**det, "ink": [float(v) for v in e[3:7]]}


def words_full_stop(dot_ext: Optional[Sequence[float]], word_claims: Iterable[Dict[str, Any]], slack: Optional[float] = None) -> Optional[Dict[str, Any]]:
    """RULE A, the full stop. PURE. A word the word reader READ ending in "." (`text`), whose read box (`word_box`, page px) ends on the dot's ink and
    whose line holds the dot's centre -> `{"text", "row"}`; else None. `word_claims` = dicts with `text`, `word_box`, `source`, `row`."""
    from . import ink_owner as _IO
    if not dot_ext or len(dot_ext) < 4:
        return None
    sl = _IO.LETTER_SLACK_PX if slack is None else float(slack)
    cy = (float(dot_ext[1]) + float(dot_ext[3])) / 2.0
    for w in word_claims:
        t, wb = str(w.get("text") or ""), w.get("word_box")
        if w.get("source") != "direction_word" or not t.rstrip().endswith(".") or not wb or len(wb) < 4:
            continue
        if float(dot_ext[0]) - sl <= float(wb[2]) <= float(dot_ext[2]) + sl and float(wb[1]) <= cy <= float(wb[3]):
            return {"text": t, "row": w.get("row")}
    return None


def dynamic_read(dot_ext: Optional[Sequence[float]], claims: Iterable[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    """RULE A, the knob of a dynamic. PURE. A dynamic whose letters the reader READ (`source` dynamic_letters, `text` read, standing READ), whose area
    (`rect`, page px) holds ALL of the dot's ink (+1 px, the register's area-by-ink rule) -> `{"text", "row"}`; else None.
    `claims` = dicts with `source`, `text`, `standing`, `rect`, `row`."""
    if not dot_ext or len(dot_ext) < 4:
        return None
    for w in claims:
        rect = w.get("rect")
        if w.get("source") != "dynamic_letters" or not str(w.get("text") or "").strip() or w.get("standing", "READ") != "READ":
            continue
        if not (isinstance(rect, (list, tuple)) and len(rect) == 4):
            continue
        x0, y0, x1, y1 = (float(t) for t in rect)
        if x0 - 1 <= float(dot_ext[0]) and float(dot_ext[2]) <= x1 + 1 and y0 - 1 <= float(dot_ext[1]) and float(dot_ext[3]) <= y1 + 1:
            return {"text": w.get("text"), "row": w.get("row")}
    return None


def nearest_head(dot_ext: Sequence[float], heads: Iterable[Tuple[str, Sequence[float], str, int]], space_page: float) -> List[Tuple[float, str, str, int]]:
    """RULE B. PURE. Every head whose ink the dot's ink centre stands over, above or below it, nearest first:
    `[(gap in spaces, key, "ink"|"box", staff offset), ...]`. `heads` = `(key, ink extent [x0, y0, x1, y1] page px, "ink"|"box", staff offset)`."""
    dcx = (float(dot_ext[0]) + float(dot_ext[2])) / 2.0
    dcy = (float(dot_ext[1]) + float(dot_ext[3])) / 2.0
    out = []
    for key, he, how, ds in heads:
        if he is None or not (float(he[0]) <= dcx <= float(he[2])):
            continue
        if float(he[1]) <= dcy <= float(he[3]):
            continue                    # the dot stands ON the head, not above or below it
        gap = (float(he[1]) - float(dot_ext[3])) if dcy < float(he[1]) else (float(dot_ext[1]) - float(he[3]))
        out.append((max(0.0, gap) / float(space_page), key, how, ds))
    out.sort()
    return out
