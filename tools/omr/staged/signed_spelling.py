"""ROADMAP 2.669 rule 1 -- THE SIGNED SPELLING FIRST (switch `OMR_SIGNED_SPELLING_FIRST`, ON since landing run 11, 2026-12-27: a deny-list -- only 0/false/no/off turn it
off, and switched off every verdict and every written file stay as they were before it).

PATH: STAGED. EVALUATE goes silent (`consequences.respell_accidental` files a NARROWED alteration, not the key's DECIDED one); INFER chooses
(`inferences.choose_signed_spelling`, labelled); EXPORT writes it blue with both spellings, the signed one first (`export.signed_spelling_guess_of`).
This module holds only the switch, the reason words and the one question both stages ask (`open_signs_on_staff`).

SEAN 2026-12-26 (15:36), shown a natural plainly before a B under three flats written B-flat blue, and asked which spelling a blue note shows first
when a sign stands before it: *"With the signs"* (DECISIONS "A BLUE NOTE WITH A SIGN SEEN BEFORE IT SHOWS THE SPELLING WITH THE SIGN FIRST"; still
blue, both spellings kept, his 2.638 "Yes, blue" stands).

THE RULE, as a musician says it: where a sharp, flat or natural stands before a note and its own ink was read, but we are not sure enough to write
it plain, the note is written with that sign, in blue, the key's spelling kept beside it; the later notes of the bar on the same line or space,
with no sign of their own, follow it the same way (blue, both spellings).
NEVERS: never plain; never where another sign is already written on that note (a box sign tied to it, or a sign read plain from the ink); never
over a DECIDED sign (INFER may not overturn one, and EVALUATE's printed-sign rules supersede this narrowing); never where the readers of that
ink name two different signs for the note (nothing to choose between but readers -- a vote, [4.7]); never where the sign's spelling is the key's
own (nothing changes); never a note of another staff or another bar; never across a sign of the bar at the same letter and octave that stands
between them.

WHY THE KEY RULE GOES SILENT ([3.2]-[3.3]): with a sign read before the note and left open, the key's spelling no longer FOLLOWS -- two answers
fit -- so EVALUATE may not decide it; which one is BEST is INFER's, among the two it kept.

WHAT IS INK AND WHAT IS BOX (rule [4.9]). The sign's kind and the note it stands before are the two own-ink readers' (2.638 `sign_by_its_ink`: the
family reading of the sign's own ink, levelled on the five lines at its x; 2.653 `sign_before_note_ink`: the page's own sign shape fitted to the
ink) -- INK. The order of the bar's notes, for the later notes that follow, is each note's box x (it only orders notes in one bar, as
`apply_printed_accidental` does) -- BOX, used for order only. The key's alteration is the key signature's verdict.

WHO OWNS THE VALUE ([6.7]): the note's alteration -- page-facts "An accidental stands in the same bar as its note" and Sean's "a key signature
applies to all of the notes after until there is another accidental, which will affect all the same notes in that bar only" (`respell_accidental`'s
docstring); which spelling shows first on a blue note -- DECISIONS 2026-12-26 (15:36).

CONVENTION ASSUMED: a sign we only GUESSED governs the later notes of its bar at the same letter and octave, as a printed one does -- written
blue, both spellings kept. WHAT WOULD FALSIFY IT: a bar where the guessed sign is right on its note and a later note at that letter is printed
plain under the key. Held answered by the manager 2026-12-27 under Sean's 2026-12-26 15:36 ruling above ("a blue note with a sign seen
before it shows the spelling with the sign first"): the later notes are blue, with the sign first.
"""
from __future__ import annotations

import os
from typing import Any, Dict, List

ENV = "OMR_SIGNED_SPELLING_FIRST"
#: EVALUATE's reason for the narrowed alteration on the note the sign stands before, and on a later note of the bar that follows it
OPEN_REASON = "a_sign_read_by_its_ink_stands_before_it"
FOLLOWS_REASON = "follows_an_open_sign_in_its_bar"
REASONS = (OPEN_REASON, FOLLOWS_REASON)
#: INFER's pick, and its rule name
INFER_REASON = "the_sign_read_before_the_note"
RULE_WORDS = ("a note with a sign seen before it, read by its ink and left open, is written with that sign, in blue, the key's spelling kept "
              "beside it; the later notes of its bar on the same line or space follow it")
ALTERATION_OF_KIND = {"flat": "b", "natural": "natural", "sharp": "#"}
#: the 2.653 reasons whose first kind is the one the ink itself named (the others are rivals); `two_sign_shapes_fit` and
#: `sign_shape_has_no_place_learned` name none
NAMED_2653_REASONS = ("sign_joined_to_other_ink", "page_lacks_a_sign_shape", "the_sign_is_tied_to_another_note",
                      "another_reader_names_another_kind")


def enabled() -> bool:
    """`OMR_SIGNED_SPELLING_FIRST` (ROADMAP 2.669 rule 1), default ON, landed 2026-12-27 (landing run 11): ON unless set to 0, false, no or off."""
    return os.environ.get(ENV, "").strip().lower() not in ("0", "false", "no", "off")


def open_signs_on_staff(log: Any, staff: Any) -> Dict[str, Dict[str, Any]]:
    """{note key: {"alteration", "kind", "sources": [verdict ids]}} -- the notes of `staff` before which a sign was read by its own ink and left
    open (2.638's NARROWED tie, 2.653's NARROWED verdict naming a kind), where every such reading names ONE kind and no other sign is written on
    the note (a DECIDED box owner, a DECIDED 2.653 read). Empty with the switch off."""
    if not enabled():
        return {}
    from .record import Outcome, Q, Scope
    named: Dict[str, Dict[str, List[str]]] = {}
    written = set()
    for v in log.verdicts(Q.ACCIDENTAL_OWNER, staff, scope=Scope.SELF_AND_DESCENDANTS):
        if v.outcome is Outcome.DECIDED and isinstance(v.value, str):
            written.add(v.value)
    for v in log.verdicts(Q.SIGN_BY_ITS_INK, staff, scope=Scope.SELF_AND_DESCENDANTS):
        if v.outcome is not Outcome.NARROWED or log.verdict(Q.SIGN_BY_ITS_INK, v.subject) is not v:
            continue
        for t in (v.detail or {}).get("ties") or ():
            k, kind = t.get("note"), t.get("kind")
            if k and kind in ALTERATION_OF_KIND:
                named.setdefault(str(k), {}).setdefault(str(kind), []).append(v.id)
    for v in log.verdicts(Q.SIGN_BEFORE_NOTE, staff, scope=Scope.SELF_AND_DESCENDANTS):
        if log.verdict(Q.SIGN_BEFORE_NOTE, v.subject) is not v:
            continue
        k = v.subject.to_key()
        if v.outcome is Outcome.DECIDED:
            written.add(k)
            continue
        if v.outcome is not Outcome.NARROWED or v.reason not in NAMED_2653_REASONS:
            continue
        kinds = (v.detail or {}).get("kinds") or ()
        if kinds and kinds[0] in ALTERATION_OF_KIND:
            named.setdefault(k, {}).setdefault(str(kinds[0]), []).append(v.id)
        if v.reason == "another_reader_names_another_kind":
            for kd in kinds[1:]:
                if kd in ALTERATION_OF_KIND:
                    named[k].setdefault(str(kd), []).append(v.id)
    out: Dict[str, Dict[str, Any]] = {}
    for k, kinds in named.items():
        if k in written or len(kinds) != 1:
            continue
        (kind, ids), = kinds.items()
        out[k] = {"alteration": ALTERATION_OF_KIND[kind], "kind": kind, "sources": sorted(set(ids))}
    return out
