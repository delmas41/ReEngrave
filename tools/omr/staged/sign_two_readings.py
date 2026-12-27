"""ROADMAP 2.690 rule 1 -- A SIGN TWO READINGS OF ITS INK NAME DIFFERENTLY IS NOT DECIDED BY ONE OF THEM (switch `OMR_SIGN_TWO_READINGS`,
ON since landing run 11, 2026-12-27: a deny-list, only 0/false/no/off turn it off; switched off it files nothing and leaves the written file as it was).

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

# ── ROADMAP 2.690 rule 2 (its own switch) ── A FLAT'S BOWL IS SMALL ───────────────────────────────────────────────────────────────────────
# THE CAUSE, in the strokes reader's own figure: `accidental_family.read_type` calls a sign a FLAT on one upright with a piece low to its
# right (`one_stem_with_a_bowl`), asks that the "bowl" be at least a flat's size (2.247) and never asks that it be no BIGGER. A natural or
# a sharp that lost an upright (to a neighbouring sign before a chord, to the erased staff line) leaves one upright and its whole box: a
# "bowl" two spaces tall and more. Counted both ways on the rows (`bowl_h_sp`): full-size Litolff pp 1-9 -- his 74 flats 0.88-1.44, 312
# key-signature flats 0.88-1.81 (311 under 1.8), and every "flat" of 1.8 or more tied to a note is not a flat (5 of 5: Violin 101 and 168,
# Oboe 170 and 300 naturals, Clarinet 155 a sharp); Brahms pp 1, 4 -- his 107 flats 0.92-1.50, 112 key flats 1.05-1.38.
# THE RULE, as a musician says it: a flat is one upright with a small bowl, about a space and a quarter tall. One upright with a "bowl" far
# taller than a flat's is not a flat we can stand on -- where the detector names another sign for that box, two signs fit: the note is blue
# with both spellings, the detector's first, the flat second; the later notes of the bar that take their spelling from that sign follow.
# NEVERS: never plain; never where the detector names a flat too, or nothing (the note stays as it is: counted, not read); never where two
# boxed signs are tied to the note; never a key-signature flat; never moves, adds or re-pitches a note.
# INK / BOX ([4.9]): that the sign is not surely a flat -- INK (the bowl's height in the sign's own strokes, in staff spaces); which sign is
# shown first -- BOX (the detector's class: the only other reading on the row, which is why this is a guess and blue). THE NUMBER beside the
# rule (`FLAT_BOWL_MAX_SP`) is a measurement on two publishers' pages, so it may only NARROW ([4.7]); the fix at the source is the same
# test inside `read_type` (unclear, natural-or-flat), sized from the page's own key-signature flats -- a GATHER change, not made here.
TALL_ENV = "OMR_FLAT_BOWL_TOO_TALL"
TALL_DECIDER = "narrow_flat_bowl_too_tall"
TALL_REASON_OPEN = "one_upright_with_a_bowl_taller_than_a_flats"
TALL_REASON_FOLLOWS = "follows_a_sign_whose_bowl_is_taller_than_a_flats"
TALL_REASONS = (TALL_REASON_OPEN, TALL_REASON_FOLLOWS)
TALL_INFER_REASON = "the_detectors_sign_where_the_bowl_is_no_flats"
TALL_RULE_WORDS = ("one upright with a bowl far taller than a flat's is not surely a flat: where the detector names another sign the note is "
                   "blue with both spellings, the detector's first")
#: a flat's bowl in staff spaces is about 1.25 (SMuFL; measured 0.88-1.50 on his 181 flats of both publishers); at or above this the
#: strokes' "flat" is narrowed. Tuned on two publishers: it narrows, it never decides.
FLAT_BOWL_MAX_SP = 1.6

# ── ROADMAP 2.690 rule 3 (its own switch) ── A SHARP'S UPRIGHTS ARE TALL ──────────────────────────────────────────────────────────────────
# THE SAME CAUSE AS RULE 2, the other way round: `read_type` calls a sign a SHARP on two uprights that stand level (`stems_level`) and
# never asks how TALL they are. A natural whose two uprights lost their stagger (to the erased staff line, to the sign tight against it
# in a chord) is two short level uprights. Counted both ways on the rows (the longer upright, `stem_len_sp`): full-size Litolff pp 1-9 --
# his 68 sharps 2.63-3.4 spaces, and the two "sharps" under 2.5 are his naturals (Bassoons 49 at 2.31, Bassoons 52 at 2.0, each carried
# over ties through three bars); Brahms pp 1, 4 -- his 70 sharps 2.81 and up, none wrong.
# THE RULE, as a musician says it: a sharp's two uprights are tall, each about three spaces; a natural's are short, about two. Two level
# uprights no taller than a natural's are not surely a sharp -- where the detector names another sign for that box the note is blue with
# both spellings, the detector's first, the sharp second; the later notes that take their spelling from that sign follow.
# NEVERS: never plain; never where the detector names a sharp too, or nothing; never where two boxed signs are tied to the note; never a
# key-signature sharp; never moves, adds or re-pitches a note.
# INK / BOX ([4.9]): that the sign is not surely a sharp -- INK (the height of its own uprights, in staff spaces); which sign is shown
# first -- BOX (the detector's class). THE NUMBER (`SHARP_UPRIGHT_MIN_SP`) is a measurement on two publishers' pages: it may only NARROW.
SHORT_ENV = "OMR_SHARP_UPRIGHTS_TOO_SHORT"
SHORT_DECIDER = "narrow_sharp_uprights_too_short"
SHORT_REASON_OPEN = "two_level_uprights_shorter_than_a_sharps"
SHORT_REASON_FOLLOWS = "follows_a_sign_whose_uprights_are_shorter_than_a_sharps"
SHORT_REASONS = (SHORT_REASON_OPEN, SHORT_REASON_FOLLOWS)
SHORT_INFER_REASON = "the_detectors_sign_where_the_uprights_are_no_sharps"
SHORT_RULE_WORDS = ("two level uprights no taller than a natural's are not surely a sharp: where the detector names another sign the note is "
                    "blue with both spellings, the detector's first")
#: a sharp's uprights in staff spaces are about 3 (measured 2.63 and up on his 138 sharps of both publishers; a natural's about 2); under
#: this the strokes' "sharp" is narrowed. Tuned on two publishers: it narrows, it never decides.
SHARP_UPRIGHT_MIN_SP = 2.5
DECIDERS = (DECIDER, TALL_DECIDER, SHORT_DECIDER)

#: a reader's kind word -> the alteration a sign's row carries
ALTERATION_OF_KIND = {"flat": "b", "natural": "natural", "sharp": "#"}


def enabled() -> bool:
    """`OMR_SIGN_TWO_READINGS` (ROADMAP 2.690 rule 1), default ON, landed 2026-12-27 (landing run 11): ON unless set to 0, false, no or off."""
    return os.environ.get(ENV, "").strip().lower() not in ("0", "false", "no", "off")


def tall_bowl_enabled() -> bool:
    """`OMR_FLAT_BOWL_TOO_TALL` (ROADMAP 2.690 rule 2), default ON, landed 2026-12-27 (landing run 11): ON unless set to 0, false, no or off."""
    return os.environ.get(TALL_ENV, "").strip().lower() not in ("0", "false", "no", "off")


def flat_bowl_too_tall(owner_detail: Optional[Mapping[str, Any]], signs_on_the_note: int = 1) -> Optional[Dict[str, Any]]:
    """The sign the detector names where the strokes' FLAT rests on a bowl taller than a flat's, or None.

    `owner_detail`: the detail of the DECIDED `Q.ACCIDENTAL_OWNER` verdict that ties a boxed sign to a note; `signs_on_the_note`: how many
    boxed signs are tied to that note -- None unless it is the only one (two boxed signs on one note are not this rule's: Litolff
    Clarinet 155, where the class of the tall "flat" is not his sign either). Returns
    {"strokes": "b", "others": alteration, "bowl_h_sp", "strokes_why", "strokes_margin", "ink_candidates": []}."""
    if not owner_detail or signs_on_the_note != 1:
        return None
    fam = owner_detail.get("family") or {}
    if fam.get("type") != "flat" or fam.get("why") != "one_stem_with_a_bowl" or owner_detail.get("alteration") != "b":
        return None
    bowl = (fam.get("features") or {}).get("bowl_h_sp")
    if not isinstance(bowl, (int, float)) or isinstance(bowl, bool) or float(bowl) < FLAT_BOWL_MAX_SP:
        return None
    cls = ALTERATION_OF_KIND.get(str(fam.get("detector_type")))
    if cls is None or cls == "b":
        return None                         # nothing names another sign: the note stays as it is
    return {"strokes": "b", "others": cls, "bowl_h_sp": float(bowl), "strokes_why": fam.get("why"), "strokes_margin": fam.get("margin"),
            "ink_candidates": []}


def short_uprights_enabled() -> bool:
    """`OMR_SHARP_UPRIGHTS_TOO_SHORT` (ROADMAP 2.690 rule 3), default ON, landed 2026-12-27 (landing run 11): ON unless set to 0, false, no or off."""
    return os.environ.get(SHORT_ENV, "").strip().lower() not in ("0", "false", "no", "off")


def sharp_uprights_too_short(owner_detail: Optional[Mapping[str, Any]], signs_on_the_note: int = 1) -> Optional[Dict[str, Any]]:
    """The sign the detector names where the strokes' SHARP rests on two level uprights shorter than a sharp's, or None.

    `owner_detail`: the detail of the DECIDED `Q.ACCIDENTAL_OWNER` verdict that ties a boxed sign to a note; `signs_on_the_note`: how many
    boxed signs are tied to that note -- None unless it is the only one. Returns
    {"strokes": "#", "others": alteration, "upright_sp" (the longer upright), "strokes_why", "strokes_margin", "ink_candidates": []}."""
    if not owner_detail or signs_on_the_note != 1:
        return None
    fam = owner_detail.get("family") or {}
    if fam.get("type") != "sharp" or fam.get("why") != "stems_level" or owner_detail.get("alteration") != "#":
        return None
    lens = (fam.get("features") or {}).get("stem_len_sp")
    if (not isinstance(lens, (list, tuple)) or len(lens) < 2
            or not all(isinstance(x, (int, float)) and not isinstance(x, bool) for x in lens)):
        return None
    longest = max(float(x) for x in lens)
    if longest >= SHARP_UPRIGHT_MIN_SP:
        return None
    cls = ALTERATION_OF_KIND.get(str(fam.get("detector_type")))
    if cls is None or cls == "#":
        return None                         # nothing names another sign: the note stays as it is
    return {"strokes": "#", "others": cls, "upright_sp": longest, "strokes_why": fam.get("why"), "strokes_margin": fam.get("margin"),
            "ink_candidates": []}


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
