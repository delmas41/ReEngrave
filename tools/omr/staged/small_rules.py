"""ROADMAP 2.721 (switch `OMR_SMALL_PRINT_RULES`, default ON since 2026-12-29, landing run 20; `rest_dot` alone is built OFF): small engraving rules Sean's answered pages almost never break, CONNECTED where the value is
already decided. Pure rules and the switch only: this module reads no record and files no row. Counts below are his 13 answered pages (Litolff 1 2 3 5 7
8 9, Brahms 1 4 5 14 19 25).

`gap_dynamic` (ADJUDICATE, `text.adjudicate_dynamic_gap_owner`) -- a dynamic printed between a staff that rests the whole bar and a staff that plays is
    the playing staff's. Sean, 2026-10-10, for any mark between two staves: "when the other system in question has an empty measure then it has to belong
    to the one with notes in it." NEVER where the rest above is unread, guessed or missing, where both rest, or where the staff below prints the same mark
    under itself there: then the mark stays above, as before.
`beat_place` (EXPORT, `export._bar_holds_out`) -- a note that starts off the beat and runs over the next beat with no tie shows WHERE a bar already red
    goes wrong: the bar's red words name the beat to look at. NEVER a value, never a colour on the note, never a word in a bar that adds up. (The rule
    as first worded named the crossing note itself; on his pages that note was the wrong one in only 3 of 15 bars, so it is not what this says.)
`rest_dot` (ADJUDICATE, `rhythm._rest_ruling`) -- CONVENTION ASSUMED: a rest carries no augmentation dot; the length is made with more rests. WHAT WOULD
    FALSIFY IT: one dotted rest on a page of the score being read -- other scores do print them, in compound time above all. NOT CONFIRMED: Sean ruled the
    same day that a dot no note can own makes a dotted rest, habit and date only leaning a doubtful one (`docs/page-facts.md` section 1).
    So the rule never REFUSES a dot: the rest is written without it, GUESSED (blue), carrying the dotted length as its other candidate.
    BUILT OFF (`DEFAULT_OFF`): a flat never does not match that ruling; only a comma list that names it turns it on.
`whole_rest` -- a whole rest never stands inside a line of notes: it is the resting player's whole bar. Three places where that was known and not used:
    EXPORT `_place_notes` (a head box refused "not a notehead" whose own ink ADJUDICATE read as a whole rest is that rest), EXPORT
    `_size_rest_alone_in_its_voice_core` (a whole rest alone in its voice is the bar however the voices were told apart), ADJUDICATE
    `rhythm.rest_is_arc_ink` (ink another mark's reader owns is not a tie's ink running on from the rest).
`fermata` (EXPORT, `export._mark_missing_fermatas`) -- a fermata stands on every staff at once: where more than half the staves of a system carry one in
    a bar, a staff with none has one we did not read. It gets the red word `fermata unread`, NEVER a fermata; a lone fermata says nothing of the others.
`part_word` (ADJUDICATE, `text.adjudicate_direction`) -- "a 2", "1." and "2." belong to the staff whose line is single (Sean, 2026-12-28: it belongs over
    the note where the writing goes from two voices to one). NEVER moved where both staves have one note there, both have two, or either is not read.
"""
from __future__ import annotations

import os
import re
from typing import Any, Dict, List, Optional, Sequence, Tuple

ENV = "OMR_SMALL_PRINT_RULES"
RULES = ("gap_dynamic", "beat_place", "rest_dot", "whole_rest", "fermata", "part_word")
DEFAULT_OFF = ("rest_dot",)     # built, not landed: does not match Sean's dotted-rest ruling; on only where a comma list names it


def on(rule: str) -> bool:
    """`OMR_SMALL_PRINT_RULES`, default ON (deny-list: only `0/false/no/off` turns every rule off; unset and empty are ON) for every rule but those in
    `DEFAULT_OFF`. A comma list of rule names turns only those on (a dry run of one rule alone, or a test of a default-off rule)."""
    if rule not in RULES:
        raise ValueError("no small rule named %r" % (rule,))
    v = os.environ.get(ENV, "").strip().lower()
    if v in ("0", "false", "no", "off"):
        return False
    named = {p.strip() for p in v.split(",")} & set(RULES)
    return rule in named if named else rule not in DEFAULT_OFF


# ── gap_dynamic ──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
STAFF_ABOVE_RESTS_REASON = "the_staff_above_rests_its_bar"


def gap_mark_is_the_playing_staffs(above_rests_the_bar: Optional[bool], below_has_a_note_at_or_after: bool, below_has_its_own_here: bool) -> bool:
    """`above_rests_the_bar` is None where it cannot be told: the mark then stays above."""
    return above_rests_the_bar is True and below_has_a_note_at_or_after and not below_has_its_own_here


# ── beat_place ───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
def beat_quarters(meter: Optional[Dict[str, Any]]) -> Optional[float]:
    """One beat in quarters: the denominator's note, or three of them in 6/8, 9/8, 12/8 (and /16)."""
    try:
        n, d = int((meter or {}).get("numerator")), int((meter or {}).get("denominator"))
    except (TypeError, ValueError):
        return None
    if n <= 0 or d <= 0:
        return None
    return (3 if d >= 8 and n > 3 and n % 3 == 0 else 1) * 4.0 / d


def beat_to_look_at(events: Sequence[Tuple[float, bool]], beat: float) -> Optional[int]:
    """`events`: one voice in order, (length in quarters, is a rest). The first note that starts off the beat and runs over the next one: the number
    (from 1) of the beat its trouble begins on, which is the last event before it that starts on a beat. None = no such note."""
    t, start = 0.0, 0.0
    for length, is_rest in events:
        pos = t / beat
        if abs(pos - round(pos)) < 1e-6:
            start = t
        elif not is_rest and t + length > (int(pos + 1e-6) + 1) * beat + 1e-6:
            return int(round(start / beat)) + 1
        t += length
    return None


# ── fermata ──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
FERMATA_WORD = "fermata unread"
FERMATA_MIN_STAVES = 3


def staves_missing_a_fermata(has: Dict[Any, bool]) -> List[Any]:
    """`has`: each staff of one system at one bar -> it carries a written fermata. More than half do -> the staves that do not. Else none."""
    n = sum(1 for v in has.values() if v)
    return [k for k, v in has.items() if not v] if len(has) >= FERMATA_MIN_STAVES and 2 * n > len(has) else []


# ── part_word ────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
PART_WORD_RULE = "a_part_word_belongs_to_the_single_line"
_PART_WORD = re.compile(r"^(a\s*2|1|2|i|ii|1mo|2do|1o|2o)$")


def is_part_word(text: Any) -> bool:
    """"a 2", "1.", "2." (and their I. / 1mo spellings), however the reader spaced or dotted them."""
    return bool(_PART_WORD.match(re.sub(r"[.\s]+$", "", str(text or "").strip().lower().replace(".", " ").strip())))


def part_word_is_the_staff_belows(heads_above: Optional[int], heads_below: Optional[int]) -> bool:
    """How many noteheads each staff strikes at the word (None = not read)."""
    return heads_above == 2 and heads_below == 1
