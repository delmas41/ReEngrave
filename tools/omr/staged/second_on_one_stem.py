"""ROADMAP 2.625 -- THE TWO HEADS OF A SECOND ON ONE STEM SOUND TOGETHER (flag `OMR_SECOND_ON_ONE_STEM_SOUNDS_TOGETHER`, built OFF,
allow-list: ON only for 1 / true / yes / on). STAGED. A WIRING change (CLAUDE.md rule 6, connect, never guess): nothing new is read.

THE RULE, in Sean's words: *"stem shares seconds which put note heads on both sides of the stem"* (2026-10-26); the higher note on the
right -- *"Yes, always"* (2026-11-13; the higher on the left is two voices); *"any 2 notes that are a step away will always be on opposite
sides of the stem"* (2026-12-22); on a woodwind or brass staff *"whenever there are multiple notes, it has to be a different voice"*
(2026-12-14, page-facts stems/voices).
OURS, in a musician's words: two heads a line and the next space apart, found along ONE stem's ink on opposite sides of it with the higher
on the right, are one chord at that stem and share its written value -- on a wind or brass staff two voices at that one onset, on a string
staff one chord.
NEVER two heads on the same side (one head seen twice: the reader's own rule); never the higher on the left (two voices); never heads
reached from two different stems, or from no stem; never beyond the staff (a far head is placed by its ledger lines only, page-facts
2026-10-27: the reader is silent there and so is this); never a black head (the reader files only hollow boxes; a black second is already
right by its boxes and is left alone); never a place the reader called contested; never a unit of more or fewer than two heads.

INK OR BOX, for every value this touches: the two heads, their places, their sides and the one stem are all GATHER's along-the-stem INK
reading (`half_note_heads_along_stem.read_page`, `Q.HALF_NOTE_HEADS_ALONG_STEM`: `heads` step / side, `walks` stem / got); which box is
which head is that reader's own ink share (`head`); a box only says where to look. What sounds together was decided from box x-centres
(`rhythm.adjudicate_event`, `voicing.group_chords_in_measure`, `one_chord.is_second`); under this switch, for these units only, it is
decided by the ink unit.

STAGES. ADJUDICATE `adjudicators.position.adjudicate_half_note_head_place` lifts its abstention `half_note_second_left_as_it_is` for such a
unit (each box takes the place the walk read, detail `second_on_one_stem`); `rhythm.adjudicate_event` puts the unit's boxes in one event.
EXPORT `_stem_facts_of` carries the unit (`INK_SECOND`) onto each written head; `_group_chords` joins a string staff's two heads into one
chord, `_wind_columns` stands a wind staff's two heads in one column (two voices at one onset, `_wind_column_streams`).

CONVENTION ASSUMED: the rule above (his, quoted). WHAT WOULD FALSIFY IT: two heads a step apart on opposite sides of one stem printed as
two notes one after the other. NOT CONFIRMED: the musician's wording as a whole has not been put back to him.
"""
from __future__ import annotations

import os
from typing import Any, Dict, Optional, Tuple

ENV = "OMR_SECOND_ON_ONE_STEM_SOUNDS_TOGETHER"

#: the steps the along-the-stem reader answers for (inside the staff and the space next to it; `half_note_heads_along_stem.EDGE_STEPS`)
EDGE_STEPS = (-1, 9)

#: the detection key EXPORT carries (`_stem_facts_of`): the unit's id, the same on both heads of one second
INK_SECOND = "ink_second_on_one_stem"


def enabled() -> bool:
    """`OMR_SECOND_ON_ONE_STEM_SOUNDS_TOGETHER` (ROADMAP 2.625), OFF unless set to 1, true, yes or on (allow-list; unset = off)."""
    return os.environ.get(ENV, "").strip().lower() in ("1", "true", "yes", "on")


def read_second(detail: Optional[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    """The one-stem second GATHER's along-the-stem reader read in this unit (`Q.HALF_NOTE_HEADS_ALONG_STEM` row detail), or None.

    Returns `{"stem": walk's stem stroke, "steps": (higher, lower), "id": unit id}` only where every rule above holds: the reader spoke
    (no `why`); exactly two heads; a step apart; on opposite sides; the higher (the smaller step) on the right; neither contested; both
    inside the reader's reach; and exactly ONE walk, along a stem it found, reached both. Pure: reads the row, never the page."""
    d = detail or {}
    if d.get("why"):
        return None
    heads = d.get("heads") or []
    if len(heads) != 2:
        return None
    a, b = sorted(heads, key=lambda h: int(h.get("step", 0)))
    sa, sb = int(a.get("step", 0)), int(b.get("step", 0))
    if sb - sa != 1:
        return None
    if a.get("side") == b.get("side"):
        return None                     # NEVER the same side: one head seen twice
    if a.get("side") != "R":
        return None                     # NEVER the higher on the left: two voices
    if a.get("contested") or b.get("contested"):
        return None
    if not (EDGE_STEPS[0] <= sa and sb <= EDGE_STEPS[1]):
        return None                     # NEVER beyond the staff
    walks = [w for w in (d.get("walks") or []) if isinstance(w, dict)]
    reaching = [w for w in walks if {sa, sb} & set(int(s) for s in (w.get("got") or []))]
    if len(reaching) != 1 or reaching[0].get("stem") is None:
        return None                     # NEVER from two stems, or from none
    w = reaching[0]
    if not {sa, sb} <= set(int(s) for s in (w.get("got") or [])):
        return None
    unit = sorted(str(k) for k in (d.get("unit") or []))
    if not unit:
        return None
    return {"stem": w.get("stem"), "steps": (sa, sb), "id": "%s@stem%s" % (unit[0], w.get("stem"))}


#: the `Q.HALF_NOTE_HEAD_PLACE` abstention that still names the unit: only the PITCH waits on an accidental nobody bound
#: (`position.HALF_NOTE_ACCIDENTAL_UNBOUND`; spelled here so this module imports nothing of ADJUDICATE)
_UNIT_STILL_NAMED = "half_note_accidental_beside_it_unbound"


def unit_of(outcome: Any, reason: Any, detail: Optional[Dict[str, Any]]) -> Optional[Tuple[str, bool]]:
    """(unit id, is the lower head) of a `Q.HALF_NOTE_HEAD_PLACE` verdict that names a one-stem second: DECIDED, or abstained only because
    an accidental beside it is unbound (which heads sound together does not wait on the alteration; the pitch does). Else None."""
    o = getattr(outcome, "value", outcome)
    d = detail or {}
    if not d.get("second_on_one_stem"):
        return None
    if o == "decided" or (o == "abstained" and reason == _UNIT_STILL_NAMED):
        return str(d["second_on_one_stem"]), bool(d.get("second_lower"))
    return None
