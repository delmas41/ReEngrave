"""ROADMAP 2.651 -- A TIE ACROSS THE BARLINE BETWEEN TWO NOTES BEYOND THE STAFF IS JUDGED BY EACH NOTE'S OWN LEDGER LINES, NEVER BY THE BOXES'
HEIGHTS. PATH: STAGED, ADJUDICATE only (the arc binder `adjudicators/ownership._page_binding`, one call site, reached page-wide through
`page_arc_bind`). PURE helpers here (no pipeline import); the caller reads the record and hands in each end's `Q.NOTEHEAD_POSITION` verdict.

Switch `OMR_FAR_TIE_ACROSS_BARLINE_BY_LEDGER_COUNT`, LANDED ON 2026-12-24, default ON (deny-list: 0/false/no/off turns it off; unset is ON). With it at 0 the record and the written
file are byte-identical to before. `OMR_FAR_TIE_ACROSS_BARLINE_BY_LEDGER_COUNT_MODE`: `plain` (the default: the tie is READ, written plain) or `guessed`
(the tie is written blue, both kinds its candidates, by the 2.593 r7 carrier `kind_follows_guessed_head`) -- the manager's choice.

THE CAUSE (Probe CJ rounds 1-2, `benchmarks/loss-ledger-2601-2026-12/FINDINGS.md`): two far heads joined by an arc across the barline were refused
`step_conflict` because their two BOXES stood 0.39 to 0.89 of a staff space apart, though each head's own ledger lines counted it to the same line or
space ("on ledger 1, 0 between it and the staff" at both ends). The binder compared the box heights as a witness against the count; the tie was lost,
and with it the accidental the tie carries into the next bar.

THE RULES THAT OWN THE VALUES: page-facts s3 (Sean 2026-10-27): a far head is placed by its ledger lines only -- there is no far note without one;
Sean 2026-12-23: "we've measured all the spaces and know that many of these spaces are not even. And that measurements don't work."; Sean 2026-12-16:
boxes only identify, the read comes from the ink; Sean 2026-12-24: "We need to get ties and slurs judged by ink!".

THE RULE, as a musician says it (`RULE`, the same sentence in the reason word, the test names and the ROADMAP row):
  TWO NOTES BEYOND THE STAFF JOINED BY AN ARC ACROSS THE BARLINE STAND AT ONE LINE OR SPACE WHEN COUNTING EACH NOTE'S OWN LEDGER LINES PUTS THEM THERE;
  THE BOXES' HEIGHTS NEVER OVERRULE THAT COUNT.
  NEVER inside one bar (Litolff p1 Violin I 43: both counts read one place, his bar is C then B); never where the two counts differ; never a count that
  was not read from the head's own ledger lines -- a line found through the middle of the BOX, at the box's edge, beyond the box, or at a row where a
  line "must be" is not a count of this head's own lines (`OWN_INK_HOWS`); never a box taller than a head (two heads fused: whose count is it?); never
  an end whose place is guessed; never into a bar beyond the next one (a tie goes to the next note, over one barline). It counts lines and uses NO
  distance.

INK OR BOX, per value: the two places -- ink (the ledger count's own words say how its last line was found: `ink:...` = on the head's own ink rows;
`through_the_middle` = a ledger line jutting out of the head's own ink, `ledger_grid._jut_from_head_ink`; `off_staff_by_the_notes_own_ink` = the
2.635 reader of the note's own ink at the staff's edge). The bar each note stands in -- the cell the head was read in (the measure extractor's barlines).
Tie or slur after that -- the binder's own rules, unchanged (notes between, the accidental).
"""
from __future__ import annotations

import os
import re
from typing import Any, Dict, Optional, Tuple

ENV = "OMR_FAR_TIE_ACROSS_BARLINE_BY_LEDGER_COUNT"
MODE_ENV = "OMR_FAR_TIE_ACROSS_BARLINE_BY_LEDGER_COUNT_MODE"
MODE_PLAIN = "plain"
MODE_GUESSED = "guessed"

#: the musician's sentence (docstring, reason, tests, ROADMAP row)
RULE = ("two notes beyond the staff joined by an arc across the barline stand at one line or space when counting each note's own ledger lines puts "
        "them there; the boxes' heights never overrule that count")
#: the binder's `relation_source` where this rule decided "one line or space" (the reason word, in a musician's words)
REASON = "far_notes_across_the_barline_at_one_place_by_their_own_ledger_lines"

#: the ledger count reason the far-head reader files (`ledger_grid.read_far_head...`): "<on|in the space beyond> ledger <k> (<how>; <n> between it and
#: the staff, <d> sp out)" -- `how` says where the head's own line was found
_LEDGER_REASON = re.compile(r"^(on|in the space beyond) ledger (\d+) \(([^;()]+);")
#: the far-head ledger verdict's reasons (`adjudicators/position.py`)
LEDGER_POSITION = "ledger_position"
OWN_INK_FIRST_LEDGER = "off_staff_by_the_notes_own_ink"
#: the ways of finding the head's own last line that read the HEAD'S INK (the rest -- `through_the_box_middle`, `staff_side_edge`,
#: `staff_side_edge_ink`, `far_side`, `through_the_head`, `staff_side_edge_over_hidden_middle`, `hidden_ledger_jut_looked_for` -- stand at the box's
#: middle or edge, beyond it, or at a row a line "must be": a box answer, not a count of the head's own lines)
OWN_INK_HOWS = ("through_the_middle",)
OWN_INK_HOW_PREFIX = "ink:"


def enabled() -> bool:
    """`OMR_FAR_TIE_ACROSS_BARLINE_BY_LEDGER_COUNT` (ROADMAP 2.651), LANDED ON 2026-12-24: default ON; an explicit off-word turns it off."""
    return os.environ.get(ENV, "").strip().lower() not in ("0", "false", "no", "off")


def mode() -> str:
    """`plain` (default: READ, written plain) or `guessed` (written blue with both kinds its candidates)."""
    return MODE_GUESSED if os.environ.get(MODE_ENV, "").strip().lower() == MODE_GUESSED else MODE_PLAIN


def _decided(outcome: Any) -> bool:
    name = getattr(outcome, "name", None) or str(outcome)
    return str(name).split(".")[-1].upper() == "DECIDED"


def own_ledger_count(outcome: Any, value: Any, reason: Any, detail: Optional[Dict[str, Any]]) -> Tuple[Optional[int], str]:
    """A far head's place as its OWN ledger lines count it: `(place in half-steps from the top line, how the head's own line was found)`, or
    `(None, why not)`. From the head's `Q.NOTEHEAD_POSITION` verdict (its outcome, value, reason and detail). NEVER a count whose last line was
    found through the box's middle, at its edge, beyond it, or at a row where a line must be (`OWN_INK_HOWS`)."""
    if not _decided(outcome) or value is None:
        return None, "place_not_read"
    d = detail or {}
    if reason == OWN_INK_FIRST_LEDGER:
        if d.get("own_ink") in ("ledger_1", "first_space"):
            return int(value), "own_ink:" + str(d.get("own_ink"))
        return None, "own_ink_silent"
    if reason != LEDGER_POSITION:
        return None, "not_a_ledger_count"
    m = _LEDGER_REASON.match(str(d.get("ledger_reason") or ""))
    if m is None:
        return None, "ledger_count_words_unread"
    how = m.group(3).strip()
    if how.startswith(OWN_INK_HOW_PREFIX) or how in OWN_INK_HOWS:
        return int(value), how
    return None, "line_found_at_the_box:" + how


def judge(start_step: Optional[int], stop_step: Optional[int], start_src: str, stop_src: str,
          start_verdict: Optional[Dict[str, Any]], stop_verdict: Optional[Dict[str, Any]],
          start_cell: Optional[int], stop_cell: Optional[int],
          *, tall: bool = False, guessed: bool = False) -> Tuple[Optional[Dict[str, Any]], str]:
    """THE RULE (`RULE`) for one arc the binder refused only because its two ends' heights conflict while their steps agree: `(detail, REASON)` where
    the two notes stand at one line or space by their own ledger lines, else `(None, why not)`. `start_verdict` / `stop_verdict`: each head's
    `Q.NOTEHEAD_POSITION` verdict as `{outcome, value, reason, detail}`; `*_src`: how the binder took each step (`ledger` = that verdict).

    NEVER inside one bar; never into a bar beyond the next; never where the two counts differ; never a count not read from the head's own ledger
    lines; never a box taller than a head; never a guessed end."""
    if start_src != "ledger" or stop_src != "ledger":
        return None, "an_end_not_placed_by_its_ledger_lines"
    if tall:
        return None, "a_box_taller_than_a_head"
    if guessed:
        return None, "an_end_guessed"
    if start_cell is None or stop_cell is None or start_cell == stop_cell:
        return None, "inside_one_bar"
    if stop_cell != start_cell + 1:
        return None, "not_into_the_next_bar"
    ca, why_a = own_ledger_count(**_v(start_verdict))
    if ca is None:
        return None, "start_" + why_a
    cb, why_b = own_ledger_count(**_v(stop_verdict))
    if cb is None:
        return None, "stop_" + why_b
    if ca != cb:
        return None, "the_two_counts_differ"
    if start_step != ca or stop_step != cb:
        return None, "step_is_not_the_count"
    return dict(place=ca, start_how=why_a, stop_how=why_b, rule=RULE), REASON


def _v(v: Optional[Dict[str, Any]]) -> Dict[str, Any]:
    v = v or {}
    return dict(outcome=v.get("outcome"), value=v.get("value"), reason=v.get("reason"), detail=v.get("detail"))


def guessed_carrier() -> Dict[str, Any]:
    """MODE `guessed`: the tie written blue, the slur its other candidate (EXPORT's `_arc_follows_guess_index` reads `kind_follows_guessed_head`)."""
    return {"chosen": "tie", "candidates": ["tie", "slur"], "why": REASON}
