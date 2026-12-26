"""ROADMAP 2.638 -- a sign seen and not tied to a note goes with the note its own ink stands level with (STAGED ADJUDICATE; flag
`OMR_SIGN_READ_BY_ITS_INK_GOES_WITH_ITS_NOTE`, LANDED ON 2026-12-24). The rule, its nevers and its numbers are `sign_by_its_ink`'s docstring; this module
reads the record's rows into the pure `sign_by_its_ink.note_for` and files one verdict per sign row.

WHY HERE: the sign's ink reading is filed at GATHER (`Q.SIGN_OWN_INK`, the only stage that holds the ink); whether the sign is already tied to
a note (`Q.ACCIDENTAL_OWNER`), refused, another staff's, and the line or space each note is written at (`Q.NOTEHEAD_POSITION` for a far note,
the ink place where filed) are ADJUDICATE facts -- so the tie is made here, after them (`adjudicate.ORDER`). It is NARROWED, never DECIDED: the
note with the sign and the note without both stand, so EVALUATE carries nothing from it to later notes of the bar and EXPORT writes the note
GUESSED (blue), never argmaxed.
"""
from __future__ import annotations

from typing import Any, Dict, List

from ..adjudicate import Checkable, Evidence, Ruling, decision
from .. import sign_by_its_ink as SB
from ..record import Candidate, Kind, Outcome, Q, Scope

#: the owner reader's abstentions that leave the sign untied for want of a reading this rule can supply (the height between two notes, an absorbed
#: box, no note at the filed height); every other abstention says the sign is not this staff's in-bar sign (refused, a key's, another staff's, on a
#: rest) and is left exactly as it is
OPEN_OWNER_REASONS = ("ambiguous_height", "one_ink_absorbed", "no_candidate", "no_evidence")


def _head_step(ev: Evidence, sub: Any) -> Any:
    """The line or space a note is WRITTEN at: its ledger place for a far note (`Q.NOTEHEAD_POSITION`, decided), else its ink place where filed,
    else the place every reader shares (`head_place_ink.place_rows`). Rounded to its line or space. None where none is on the record."""
    from .. import head_place_ink as HPI
    far = ev.verdict(Q.NOTEHEAD_POSITION, subject=sub)
    if far is not None and far.outcome is Outcome.DECIDED and isinstance(far.value, (int, float)):
        return int(round(float(far.value)))
    rows = HPI.place_rows(ev.rows(Q.NOTEHEAD_STAFF_POSITION_INK, subject=sub), ev.rows(Q.NOTEHEAD_STAFF_POSITION, subject=sub))
    for r in rows:
        if isinstance(r.value, (int, float)):
            return int(round(float(r.value)))
    return None


@decision(
    quantity=Q.SIGN_BY_ITS_INK,
    checkable=Checkable.UNCHECKABLE,
    checked_by=("Sean's bar truth on the truth pages: the note's printed pitch is one of the two readings carried (ROADMAP 2.638 dry run)",),
    implicates=(Q.SIGN_OWN_INK, Q.ACCIDENTAL_OWNER),
    composed_from=(Q.SIGN_OWN_INK, Q.GLYPH_BOX, Q.NOTEHEAD_POSITION),
    scope=Kind.GLYPH,
    wants=(Q.SIGN_OWN_INK, Q.ACCIDENTAL_OWNER, Q.ACCIDENTAL_IS_NOT_AN_ACCIDENTAL, Q.GLYPH_OWNER, Q.GLYPH_BOX, Q.CELL_STAFF_SPACE,
           Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, Q.NOTEHEAD_POSITION, Q.NOTEHEAD_STAFF_POSITION, Q.NOTEHEAD_STAFF_POSITION_INK),
    subjects_from=Q.SIGN_OWN_INK,
    reasons=(SB.REASON, "ink_reads_no_kind", "already_tied", "not_this_rules_sign", "refused_not_an_accidental",
             "owned_by_another_staff", "no_unit", "no_note_level_just_after", "two_kinds_for_one_note"),
)
def adjudicate_sign_by_its_ink(ev: Evidence) -> Ruling:
    """A sharp, flat or natural whose own ink we can read goes with the note of its own bar that stands level with it, just after it -- NARROWED
    to that note with the sign and without it. Never ink that reads no kind (left as today); never a sign already tied, refused, a key's or another
    staff's; never a note another sign is tied to; never a note of another staff."""
    rows = ev.rows(Q.SIGN_OWN_INK)
    if not rows:
        return Ruling.abstain("ink_reads_no_kind")
    det = rows[0].detail or {}
    reads = [r for r in (det.get("reads") or ()) if r.get("kind") in SB.READ_KINDS and r.get("place") is not None]
    if not reads:
        return Ruling.abstain("ink_reads_no_kind", why=((det.get("family") or {}).get("why")), refused_by_its_class=det.get("refused_by_its_class"))
    refusal = ev.verdict(Q.ACCIDENTAL_IS_NOT_AN_ACCIDENTAL)
    if refusal is not None and refusal.outcome is Outcome.DECIDED and refusal.value is True:
        return Ruling.abstain("refused_not_an_accidental", refusal=refusal.id)
    own = ev.verdict(Q.ACCIDENTAL_OWNER)
    if own is not None:
        if own.outcome is Outcome.DECIDED:
            return Ruling.abstain("already_tied", owner=own.id)
        if own.reason not in OPEN_OWNER_REASONS:
            return Ruling.abstain("not_this_rules_sign", owner=own.id, owner_reason=own.reason)
    staff_key = ev.subject.at(Kind.STAFF).to_key()
    gown = ev.verdict(Q.GLYPH_OWNER)
    if gown is not None and gown.outcome is Outcome.DECIDED and isinstance(gown.value, str) and gown.value != staff_key:
        return Ruling.abstain("owned_by_another_staff", owner=gown.value)
    cell = ev.subject.at(Kind.CELL)
    unit = ev.rows(Q.CELL_STAFF_SPACE, scope=Scope.SELF_AND_ANCESTORS, subject=cell)
    if not unit or not unit[0].value:
        return Ruling.abstain("no_unit")
    space = float(unit[0].value)
    # one note, one sign: a note another sign of this bar is already tied to is never this sign's
    taken = {str(v.value) for v in ev.verdicts(Q.ACCIDENTAL_OWNER, scope=Scope.SELF_AND_DESCENDANTS, subject=cell)
             if v.outcome is Outcome.DECIDED and isinstance(v.value, str)}
    heads: List[Dict[str, Any]] = []
    for r in ev.rows(Q.GLYPH_BOX, scope=Scope.SELF_AND_DESCENDANTS, subject=cell):
        if (r.detail or {}).get("category") != "notehead" or not isinstance(r.value, (list, tuple)) or len(r.value) < 5:
            continue
        sub = r.subject
        k = sub.to_key()
        if k in taken:
            continue
        npv = ev.verdict(Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, subject=sub)
        if npv is not None and npv.outcome is Outcome.DECIDED and npv.value is True:
            continue
        ho = ev.verdict(Q.GLYPH_OWNER, subject=sub)
        if ho is not None and ho.outcome is Outcome.DECIDED and isinstance(ho.value, str) and ho.value != staff_key:
            continue                     # never a note of another staff
        _c, hx, _hy, hw, _hh = r.value[:5]
        heads.append({"key": k, "x0": float(hx), "x1": float(hx) + float(hw), "step": _head_step(ev, sub)})
    from .ownership import _ACC_MAX_DX_SPACES
    ties: Dict[str, Dict[str, Any]] = {}
    for rd in reads:
        for k in SB.note_for(rd, heads, space, _ACC_MAX_DX_SPACES):
            got = ties.get(k)
            if got is not None and got["kind"] != rd["kind"]:
                return Ruling.abstain("two_kinds_for_one_note", note=k, kinds=[got["kind"], rd["kind"]])
            ties.setdefault(k, {"note": k, "kind": rd["kind"], "alteration": SB.ALTERATION_OF_KIND[rd["kind"]], "place": rd["place"],
                                "seed": rd["seed"], "ink_box": rd["ink_box"],
                                "step": next(h["step"] for h in heads if h["key"] == k)})
    if not ties:
        return Ruling.abstain("no_note_level_just_after", reads=[[r["kind"], r["place"]] for r in reads], heads_in_bar=len(heads))
    notes = sorted(ties)
    return Ruling.narrow(
        [Candidate(value={"notes": notes, "with_sign": True}, support=1.0), Candidate(value={"notes": notes, "with_sign": False}, support=1.0)],
        SB.REASON, used=(rows[0].id,), ties=[ties[k] for k in notes], refused_by_its_class=det.get("refused_by_its_class"),
        owner_reason=(own.reason if own is not None else None), words=SB.RULE_WORDS)
