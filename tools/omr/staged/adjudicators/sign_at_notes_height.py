"""ROADMAP 2.751 -- the sign level with one note of a chord is that note's sign (STAGED ADJUDICATE; switch `OMR_SIGN_READ_AT_ITS_OWN_NOTES_HEIGHT`, default ON
2027-01-01; nothing is filed switched off). The rule, its nevers and its numbers are `sign_at_notes_height`'s docstring; this module reads the record's rows
into the pure `sign_at_notes_height.read_notes` and files one verdict per chord note.

WHY HERE: where uprights fit is measured at GATHER (the only stage that holds the ink); the note's final line or space (`Q.NOTEHEAD_POSITION`,
`Q.HALF_NOTE_HEAD_PLACE`), which notes share a stem, which head is no note or another staff's, and what sign the note already has are
known here. It NARROWS and never decides ([4.7]).

IT SPEAKS OVER A WRITTEN SIGN ONLY where that sign came from a box shared with another note: two boxed signs tied to this note, a box that
reaches another note of the chord, or one whose ink holds more than two uprights (two signs) -- and only where the strokes of a lone
tied box did not themselves name a sign. A sign read from its own ink for this note (the boxed sign's strokes, or `Q.SIGN_BEFORE_NOTE`) stands."""
from __future__ import annotations

from typing import Any, Dict, List, Optional, Set

from ..adjudicate import Checkable, Evidence, Ruling, decision
from .. import sign_at_notes_height as SNH
from ..record import Candidate, Kind, Outcome, Q, Scope, Subject


def _place(ev: Evidence, sub: Subject, gathered: int) -> int:
    """The line or space the note is written at, as `restate_pitch` takes it: its ledger place, else its place along its stem, else the gathered one."""
    for q in (Q.NOTEHEAD_POSITION, Q.HALF_NOTE_HEAD_PLACE):
        v = ev.verdict(q, subject=sub)
        if v is not None and v.outcome is Outcome.DECIDED and isinstance(v.value, (int, float)):
            return int(round(float(v.value)))
    return gathered


def _stands(ev: Evidence, sub: Subject, staff_key: str) -> bool:
    """The head is a note, and this staff's."""
    v = ev.verdict(Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, subject=sub)
    if v is not None and v.outcome is Outcome.DECIDED and v.value is True:
        return False
    o = ev.verdict(Q.GLYPH_OWNER, subject=sub)
    return not (o is not None and o.outcome is Outcome.DECIDED and isinstance(o.value, str) and o.value != staff_key)


def _stems(ev: Evidence, sub: Subject) -> Set[int]:
    rows = ev.rows(Q.NOTE_STEM_AT, subject=sub)
    return {int(j["stem"]) for j in ((rows[-1].detail or {}).get("joins") or ()) if j.get("stem") is not None} if rows else set()


@decision(
    quantity=Q.SIGN_AT_NOTES_HEIGHT,
    checkable=Checkable.UNCHECKABLE,
    checked_by=("Sean's bar truth on the truth pages: the printed sign of every chord note it names (Probe EH's dry run, lane 2.751)",),
    implicates=(Q.SIGN_AT_NOTES_HEIGHT_INK, Q.ACCIDENTAL_OWNER),
    composed_from=(Q.SIGN_AT_NOTES_HEIGHT_INK, Q.NOTE_STEM_AT),
    scope=Kind.GLYPH,
    wants=(Q.SIGN_AT_NOTES_HEIGHT_INK, Q.NOTE_STEM_AT, Q.NOTEHEAD_POSITION, Q.HALF_NOTE_HEAD_PLACE, Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, Q.GLYPH_OWNER, Q.ACCIDENTAL_OWNER,
           Q.SIGN_BEFORE_NOTE, Q.GLYPH_BOX),
    subjects_from=Q.SIGN_AT_NOTES_HEIGHT_INK,
    reasons=("sign_level_with_this_note", "signs_level_with_it_not_told_apart", "no_sign_level_with_this_note", "not_a_note", "shares_no_stem_with_another_note",
             "its_sign_is_read_from_its_own_ink", "its_boxed_sign_is_shared_with_no_other_note", "a_page_census"),
)
def adjudicate_sign_at_notes_height(ev: Evidence) -> Ruling:
    """The sharp, flat or natural standing before a chord at this note's own height is this note's -- NARROWED (the note with it, the note as it
    stands). Never one sign to two notes, never over a sign read from this note's own ink, never where the notes share no stem."""
    rows = ev.rows(Q.SIGN_AT_NOTES_HEIGHT_INK)
    if not rows or ev.subject.kind is not Kind.GLYPH:
        return Ruling.abstain("a_page_census")
    row, key = rows[-1], ev.subject.to_key()
    staff_key = ev.subject.at(Kind.STAFF).to_key()
    if not _stands(ev, ev.subject, staff_key):
        return Ruling.abstain("not_a_note")
    det: Dict[str, Any] = dict(row.detail or {})
    # the notes of this stem, and the notes beside it in the same column
    cell = ev.subject.at(Kind.CELL)
    here = {r.subject.to_key(): r for r in ev.rows(Q.SIGN_AT_NOTES_HEIGHT_INK, scope=Scope.SELF_AND_DESCENDANTS, subject=cell)}
    asked = set(here) | {str(k) for r in here.values() for k, _x in (r.detail or {}).get("before") or ()}
    stand = {k: _stands(ev, Subject.from_key(k), staff_key) for k in sorted(asked)}
    stems = {k: _stems(ev, Subject.from_key(k)) for k in here if stand[k]}
    group, joined = {key}, set(stems.get(key) or ())
    while True:
        more = {k for k, s in stems.items() if k not in group and s & joined}
        if not more:
            break
        group |= more
        joined |= {s for k in more for s in stems[k]}
    if not joined or len(group) < 2:
        return Ruling.abstain("shares_no_stem_with_another_note")
    # what sign the note already has, and how it was read
    before = ev.verdict(Q.SIGN_BEFORE_NOTE)
    if before is not None and before.outcome is Outcome.DECIDED:
        return Ruling.abstain("its_sign_is_read_from_its_own_ink", by=before.id)
    tied = [v for v in ev.verdicts(Q.ACCIDENTAL_OWNER, scope=Scope.SELF_AND_DESCENDANTS, subject=ev.subject.at(Kind.STAFF))
            if v.outcome is Outcome.DECIDED and v.value == key]
    shared: Optional[str] = None
    if tied:
        family = [dict((v.detail or {}).get("family") or {}) for v in tied]
        if len(tied) == 1 and family[0].get("type") in SNH.KINDS:
            return Ruling.abstain("its_sign_is_read_from_its_own_ink", by=tied[0].id)
        if len(tied) > 1:
            shared = "two boxed signs are tied to this note"
        elif family[0].get("why") == "more_than_two_stems":
            shared = "the box holds more than one sign's uprights"
        else:
            box = _page_box(ev, tied[0].subject)
            for k in sorted(group - {key}):
                r = dict(here[k].detail or {})
                y = float(r["top"]) + _place(ev, Subject.from_key(k), int(r["place"])) * float(r["space"]) / 2
                if box and box[1] <= y <= box[3]:
                    shared = "the box reaches another note of the chord"
                    break
        if shared is None:
            return Ruling.abstain("its_boxed_sign_is_shared_with_no_other_note", by=tied[0].id)
    near = {k for g in group for k in (here[g].detail or {}).get("column") or () if stand.get(k) and k in here} - group
    notes = [dict(key=k, row=dict(here[k].detail or {}), place=_place(ev, Subject.from_key(k), int((here[k].detail or {})["place"])), stem=k in group)
             for k in sorted(group | near)]
    got = SNH.read_notes(notes, {k for k, ok in stand.items() if not ok}).get(key)
    if got is None:
        return Ruling.abstain("shares_no_stem_with_another_note")
    common = dict(costs=got["costs"], shapes=got["by"], shared=shared, boxed_signs=[v.subject.to_key() for v in tied], chord=sorted(group), values_from="ink",
                  rule=SNH.RULE_WORDS)
    kinds: List[str] = [got["kind"]] if got["kind"] else list(got["seen"])
    if not kinds:
        return Ruling.abstain("no_sign_level_with_this_note", costs=got["costs"])
    cands = [Candidate(value={"sign": k}, support=1.0) for k in kinds] + [Candidate(value={"sign": "as it stands"}, support=1.0)]
    detail = dict(common, kinds=kinds, alterations=[SNH.ALTERATION_OF_KIND[k] for k in kinds], at=got["at"])
    if got["kind"]:
        return Ruling.narrow(cands, "sign_level_with_this_note", used=(row.id,), **detail)
    return Ruling.narrow(cands, "signs_level_with_it_not_told_apart", used=(row.id,), **detail)


def _page_box(ev: Evidence, sub: Subject) -> Optional[List[float]]:
    for r in ev.rows(Q.GLYPH_BOX, subject=sub):
        b = (r.detail or {}).get("bbox_page_px")
        if isinstance(b, (list, tuple)) and len(b) == 4:
            return [float(v) for v in b]
    return None
