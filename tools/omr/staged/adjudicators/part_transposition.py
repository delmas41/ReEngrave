"""ROADMAP 2.671 -- the pitch a staff's own printed name states (STAGED ADJUDICATE; switch `OMR_PART_TRANSPOSITION_FROM_ITS_NAME`,
default ON, landed 2026-12-26: files nothing with the switch at 0).

The rule, the nevers and the CONVENTION ASSUMED block are `part_transposition`'s docstring; this module reads the staff's own last margin
label (READ TEXT) into `part_transposition.read_named` and files one verdict per staff. It decides no interval and no carry.
"""
from __future__ import annotations

from ..adjudicate import Checkable, Evidence, Mode, Ruling, decision
from ..record import Kind, Q


@decision(
    quantity=Q.TRANSPOSITION_NAMED,
    checkable=Checkable.UNCHECKABLE,
    composed_from=(Q.MARGIN_LABEL,),
    scope=Kind.STAFF,
    wants=(Q.MARGIN_LABEL,),
    reasons=("pitch_printed_in_its_name", "pitch_printed_without_an_instrument_word", "no_label_read", "prints_no_pitch",
             "a_timpani_tuning_is_not_a_transposition", "pitch_word_not_read", "name_read_two_ways",
             "pitch_printed_for_a_concert_instrument"),
    mode=Mode.ADDITIVE,
)
def adjudicate_transposition_named(ev: Evidence) -> Ruling:
    """What pitch THIS staff's own printed name states. The label is the staff's LAST `Q.MARGIN_LABEL` row, the one
    `header._transposition_of_labels` reads for the key check, so the two never read different labels. DECIDED with the pitch, or
    ABSTAINED with `read_named`'s exit word. NEVER a pitch from the instrument's name alone; never a timpani tuning."""
    from .. import part_transposition as PT
    labels = ev.rows(Q.MARGIN_LABEL, subject=ev.subject)
    row = labels[-1] if labels else None
    got = PT.read_named(str(row.value) if row is not None else None)
    used = (row.id,) if row is not None else ()
    if not got.get("pitch"):
        detail = {"label": got.get("label"), "instrument": got.get("instrument"),
                  **({"lexicon_offset": got["lexicon_offset"]} if "lexicon_offset" in got else {})}
        why = got["why"]
        # each exit spelled out, so the reason vocabulary is judged statically (`brakes`)
        if why == "no_label_read":
            return Ruling(value=None, reason="no_label_read", used=used, detail=detail)
        if why == "prints_no_pitch":
            return Ruling(value=None, reason="prints_no_pitch", used=used, detail=detail)
        if why == "a_timpani_tuning_is_not_a_transposition":
            return Ruling(value=None, reason="a_timpani_tuning_is_not_a_transposition", used=used, detail=detail)
        if why == "pitch_word_not_read":
            return Ruling(value=None, reason="pitch_word_not_read", used=used, detail=detail)
        if why == "pitch_printed_for_a_concert_instrument":
            return Ruling(value=None, reason="pitch_printed_for_a_concert_instrument", used=used, detail=detail)
        return Ruling(value=None, reason="name_read_two_ways", used=used, detail=dict(detail, why=why))
    value = {k: got[k] for k in ("pitch", "letter", "alter", "register", "instrument", "spelled", "label")}
    # Sean 2026-12-25: a horn "in C" / "in B" with no alto/basso word -- the name settles the pitch, not the octave ("C, octave open"):
    # EVALUATE's range step closes it once the written pitches are decided
    if any(r.get("status") == PT.OPEN for (i, p, w, _c, _e), r in PT.INTERVALS.items()
           if i == got.get("instrument") and p == got["pitch"] and w == got.get("register")):
        value["octave"] = "open"
    if got.get("instrument"):
        return Ruling(value=value, reason="pitch_printed_in_its_name", used=used, detail={"read_from": "margin_label text"})
    return Ruling(value=value, reason="pitch_printed_without_an_instrument_word", used=used, detail={"read_from": "margin_label text"})
