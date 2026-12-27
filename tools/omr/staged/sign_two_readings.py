"""ROADMAP 2.690 rule 1 -- A SIGN TWO READINGS OF ITS INK NAME DIFFERENTLY IS NOT DECIDED BY ONE OF THEM (switch `OMR_SIGN_TWO_READINGS`,
built OFF: an allow-list, only 1/true/yes/on turn it on; unset, empty or any other value file nothing and leave the written file as it was).

PATH: STAGED. EVALUATE `consequences.narrow_sign_two_readings` files the narrowing (two signs fit the ink before the note), INFER
`inferences.choose_sign_two_readings` chooses the one the page's whole-shape reading and the detector both name (labelled), EXPORT
`export.sign_two_readings_guess_of` writes it BLUE with both spellings, the chosen first. This module is the rule's arithmetic on the rows'
own values: it reads, it files nothing.

THE CAUSE IT ANSWERS (lane 2.690, measured on the 12-26 night record and the 12-25 Brahms gather): a boxed sign is read up to three times --
by its STROKES in the bar's staff-erased image (2.201, the kind the sign's row carries), by its WHOLE SHAPE on the page's ink (2.653,
`Q.SIGN_BEFORE_NOTE_INK`) and by the detector's class of its box. Once the box is tied to a note the strokes' kind is the only one applied
(`apply_printed_accidental`), and the page's whole-shape reading is set aside unread: `adjudicate_sign_before_note` abstains
`a_sign_is_already_written` and records beside it that the ink read ANOTHER sign. A natural that lost one upright to a neighbouring sign, a
chord's ink or the erased staff line reads by its strokes as a flat (one upright and a bowl), or with its right upright not hanging as a
natural where a sharp stands; the note is written with that sign first and every later note of the bar at that letter, and every note tied
on from it, inherits it.

THE RULE, as a musician says it: where the strokes of a sign name one sign, and the sign's whole shape on the page AND the detector both name
one other sign, two signs fit -- the note is written blue with both spellings, the one the two other readings share FIRST, the strokes'
second; the later notes of the bar that take their spelling from that sign follow it, blue as well.
NEVERS: never plain (a note this rule touches is blue with both spellings); never where the whole-shape reading keeps the strokes' sign among
its own candidates; never where the detector sides with the strokes, or names a third sign; never where the strokes did not name a kind (their
row then already carries the detector's, 2.201); never where two boxed signs are tied to the note; never a note whose standing spelling is not
that boxed sign's (a nearer sign, an inferred letter); never moves, adds or re-pitches a note; never a sign where none was boxed and tied.

WHAT IS INK AND WHAT IS BOX (rule [4.9]): the strokes' kind -- INK (the sign's strokes, `accidental_family`); the whole-shape kind -- INK (the
page's ink under the sign, fitted against the shapes the movement's own signs taught, 2.653); the detector's class -- BOX (it never decides
here: it must AGREE with the whole-shape reading, and alone it changes nothing -- measured both ways it is right 9 and wrong 105 where it
stands alone against the strokes); which sign stands before which note -- the tie `adjudicate_accidental_owner` already made.
WHO OWNS THE VALUE ([6.7]): the note's spelling -- page-facts "An accidental stands in the same bar as its note", "A natural sign is read by
its shape", and Sean 2026-12-26 "With the signs" / "we should be reading ink always". [4.7]: the three readings are of ONE ink, so they count
once -- which is why this is a GUESS (INFER, blue) and never a decision.
"""

import os
from typing import Any, Dict, Mapping, Optional

ENV = "OMR_SIGN_TWO_READINGS"
DECIDER = "narrow_sign_two_readings"
REASON_OPEN = "the_signs_whole_shape_and_its_class_name_another_sign"
REASON_FOLLOWS = "follows_a_sign_two_readings_name_differently"
REASONS = (REASON_OPEN, REASON_FOLLOWS)
INFER_REASON = "the_sign_its_whole_shape_and_its_class_both_name"
#: the reason `adjudicate_sign_before_note` (2.653) gives where a boxed sign is already tied to the note: the page's ink was read and set aside
SET_ASIDE_REASON = "a_sign_is_already_written"
RULE_WORDS = ("where the strokes of a sign name one sign, and its whole shape on the page and the detector both name one other sign, the note "
              "is blue with both spellings, the one the two other readings share first")

#: a reader's kind word -> the alteration a sign's row carries
ALTERATION_OF_KIND = {"flat": "b", "natural": "natural", "sharp": "#"}


def enabled() -> bool:
    """`OMR_SIGN_TWO_READINGS` (ROADMAP 2.690 rule 1), built OFF: an allow-list -- only 1/true/yes/on turn it on."""
    return os.environ.get(ENV, "").strip().lower() in ("1", "true", "yes", "on")


def other_reading(owner_detail: Optional[Mapping[str, Any]], set_aside_detail: Optional[Mapping[str, Any]]) -> Optional[Dict[str, Any]]:
    """The sign the page's whole-shape reading and the detector both name against the strokes, or None.

    `owner_detail`: the detail of the DECIDED `Q.ACCIDENTAL_OWNER` verdict that ties ONE boxed sign to the note (its `alteration` is the
    strokes' kind where `family.type` names one; `family.detector_type` is the box's class).
    `set_aside_detail`: the detail of the note's `Q.SIGN_BEFORE_NOTE` verdict ABSTAINED `a_sign_is_already_written` (`written`: the tied
    sign's alteration; `the_ink_read`: the kind the page's ink read; `candidates`: every kind that reading keeps).
    Returns {"strokes": alteration, "others": alteration, "strokes_why", "strokes_margin", "ink_candidates"} -- both alterations in the
    row's own words ("b", "natural", "#")."""
    if not owner_detail or not set_aside_detail:
        return None
    fam = owner_detail.get("family") or {}
    strokes = ALTERATION_OF_KIND.get(str(fam.get("type")))
    if strokes is None or owner_detail.get("alteration") != strokes:
        return None                         # the strokes named no kind: the row carries the detector's, and nothing here is two readings
    if set_aside_detail.get("written") != strokes:
        return None                         # the reading set aside was set aside for another sign than this one
    ink = ALTERATION_OF_KIND.get(str(set_aside_detail.get("the_ink_read")))
    cls = ALTERATION_OF_KIND.get(str(fam.get("detector_type")))
    if ink is None or cls is None or ink == strokes or cls != ink:
        return None                         # the shape agrees with the strokes, the class sides with them, or the two name different signs
    kept = [ALTERATION_OF_KIND.get(str(c)) for c in (set_aside_detail.get("candidates") or ())]
    if strokes in kept:
        return None                         # the whole-shape reading itself still allows the strokes' sign: it does not speak against it
    return {"strokes": strokes, "others": ink, "strokes_why": fam.get("why"), "strokes_margin": fam.get("margin"),
            "ink_candidates": [k for k in kept if k]}
