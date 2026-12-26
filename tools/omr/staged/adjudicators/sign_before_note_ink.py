"""ROADMAP 2.653 -- the sign before a note, read from the page's own ink, tied to that note (STAGED ADJUDICATE; switch
`OMR_EVERY_BOXED_MARK_READ_BY_ITS_INK`, LANDED ON 2026-12-25: nothing is filed switched off). The rule, its nevers and what is ink are `sign_before_note_ink`'s
docstring; this module reads the record's rows into the pure `sign_before_note_ink.tie` and files one verdict per note row.

WHY HERE: what the ink read is filed at GATHER (`Q.SIGN_BEFORE_NOTE_INK`, the only stage that holds the ink). Whether another reader already gave
this note a sign (`Q.ACCIDENTAL_OWNER`), whether another reader carries a sign for it as a guess (`Q.SIGN_BY_ITS_INK`, 2.638), whether the very
ink was tied to another note, and whether the head is a note at all are ADJUDICATE facts -- so ADD-ONLY is enforced here, after them
(`adjudicate.ORDER`): THE LAYER SPEAKS ONLY FOR A NOTE THAT HAS NO SIGN FROM ANY OTHER READER; WHERE ONE IS WRITTEN IT IS SILENT WHATEVER THE FIT
SAYS. A plain read is DECIDED (EVALUATE then writes the note's alteration and carries it through the bar); everything less is NARROWED -- the
note without a sign and the note with each kind carried both stand, EXPORT writes the note GUESSED (blue) and never moves its pitch -- through
the same guess list a sign seen and not tied (2.638) uses, never a second way.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional, Sequence

from ..adjudicate import Checkable, Evidence, Ruling, decision
from .. import sign_before_note_ink as SBN
from ..record import Candidate, Kind, Outcome, Q, Scope, Subject


def _signs_of_the_staves(ev: Evidence, staves: Sequence[Any]) -> Dict[str, Any]:
    """What the other readers hold on these staves (the note's own; and, where its head is boxed from two staves, the other box's): `written`
    {note key: alteration} from every DECIDED owner; `owner_of` {sign key: note key}; `guessed` {note key: kind} from 2.638's narrowed ties."""
    written: Dict[str, str] = {}
    owner_of: Dict[str, str] = {}
    guessed: Dict[str, str] = {}
    for staff in staves:
        for v in ev.verdicts(Q.ACCIDENTAL_OWNER, scope=Scope.SELF_AND_DESCENDANTS, subject=staff):
            if v.outcome is Outcome.DECIDED and isinstance(v.value, str):
                owner_of[v.subject.to_key()] = v.value
                written[v.value] = str((v.detail or {}).get("alteration") or "a sign")
        for v in ev.verdicts(Q.SIGN_BY_ITS_INK, scope=Scope.SELF_AND_DESCENDANTS, subject=staff):
            if v.outcome is Outcome.NARROWED:
                for t in (v.detail or {}).get("ties") or ():
                    if t.get("note") and t.get("kind"):
                        guessed.setdefault(str(t["note"]), str(t["kind"]))
    return dict(written=written, owner_of=owner_of, guessed=guessed)


@decision(
    quantity=Q.SIGN_BEFORE_NOTE,
    checkable=Checkable.UNCHECKABLE,
    checked_by=("Sean's bar truth on the truth pages: every plain read is the printed sign (ROADMAP 2.653 dry run, Probe CU's case lists)",),
    implicates=(Q.SIGN_BEFORE_NOTE_INK, Q.ACCIDENTAL_OWNER),
    composed_from=(Q.SIGN_BEFORE_NOTE_INK,),
    scope=Kind.GLYPH,
    wants=(Q.SIGN_BEFORE_NOTE_INK, Q.ACCIDENTAL_OWNER, Q.SIGN_BY_ITS_INK, Q.NOTEHEAD_IS_NOT_A_NOTEHEAD),
    subjects_from=Q.SIGN_BEFORE_NOTE_INK,
    # each a plain word, written out here and at its one Ruling below (`sign_before_note_ink.REASONS` is the same closed set; a test holds the two equal)
    reasons=("sign_read_before_its_note", "sign_joined_to_other_ink", "page_lacks_a_sign_shape", "two_sign_shapes_fit",
             "sign_shape_has_no_place_learned", "another_reader_names_another_kind", "the_sign_is_tied_to_another_note",
             "a_sign_is_already_written", "no_sign_named", "not_a_note"),
)
def adjudicate_sign_before_note(ev: Evidence) -> Ruling:
    """A sharp, flat or natural directly before a note, at that note's own line or space, is that note's sign when its whole shape as this page
    prints it is there -- DECIDED where the shape stands plain, NARROWED (a guess, with its candidates) where it is joined to other ink, two
    shapes both fit, the page lacks one sign's shape or has learned no place for the shape, another reader names another kind or tied this ink
    to another note. ADD-ONLY: never where another reader already gave the note a sign; never a head that is not a note; never a decision out
    of a guess."""
    rows = ev.rows(Q.SIGN_BEFORE_NOTE_INK)
    if not rows or ev.subject.kind is not Kind.GLYPH:
        return Ruling.abstain("no_sign_named")
    row = rows[-1]
    det: Dict[str, Any] = dict(row.detail or {})
    key = ev.subject.to_key()
    refused = ev.verdict(Q.NOTEHEAD_IS_NOT_A_NOTEHEAD)
    is_a_note = not (refused is not None and refused.outcome is Outcome.DECIDED and refused.value is True)
    # one head boxed twice is ONE note: a sign another reader gave either box is this note's sign
    same_note = [key] + [str(k) for k in (det.get("boxes_on_this_head") or ()) if str(k) != key]
    staves = {}
    for k in same_note:
        st = Subject.from_key(k).at(Kind.STAFF)
        if st is not None:
            staves.setdefault(st.to_key(), st)
    held = _signs_of_the_staves(ev, list(staves.values()))
    written = next((held["written"][k] for k in same_note if k in held["written"]), None)
    guessed = next((held["guessed"][k] for k in same_note if k in held["guessed"]), None)
    elsewhere: Optional[str] = None
    for s in det.get("signs_on_this_ink") or ():
        if float(s.get("share") or 0.0) >= SBN.SAME_SIGN_SHARE:
            to = held["owner_of"].get(str(s.get("subject")))
            if to is not None and to not in same_note:
                elsewhere = to
                break
    what, reason, kinds = SBN.tie(det, is_a_note=is_a_note, written_sign=written, other_reading=guessed, sign_tied_elsewhere=elsewhere)
    common = dict(tier=det.get("tier"), words=det.get("words"), centre=det.get("centre"), extent=det.get("extent"), ink_px=det.get("ink_px"),
                  claims_px=det.get("claims_px"), same_head_as=det.get("same_head_as"), boxes_on_this_head=det.get("boxes_on_this_head"),
                  values_from="ink")
    if reason == "a_sign_is_already_written":
        return Ruling.abstain("a_sign_is_already_written", written=written, the_ink_read=det.get("kind"),
                              candidates=det.get("candidates"))
    if reason == "not_a_note":
        return Ruling.abstain("not_a_note", the_ink_read=det.get("kind"))
    if what == "abstain":
        return Ruling.abstain("no_sign_named", words=det.get("words"), one_sign_two_notes=det.get("one_sign_two_notes"),
                              fits={k: f.get("verdict") for k, f in (det.get("fits") or {}).items()})
    if what == "decide":
        kind = kinds[0]
        return Ruling(value=kind, reason="sign_read_before_its_note", used=(row.id,),
                      detail=dict(common, alteration=SBN.ALTERATION_OF_KIND[kind], rule=SBN.RULE_WORDS))
    cands: List[Candidate] = [Candidate(value={"sign": None}, support=1.0)] + [Candidate(value={"sign": k}, support=1.0) for k in kinds]
    detail = dict(common, kinds=list(kinds), alterations=[SBN.ALTERATION_OF_KIND[k] for k in kinds], tied_to=elsewhere,
                  other_reading=guessed, rule=SBN.RULE_WORDS)
    if reason == "sign_joined_to_other_ink":
        return Ruling.narrow(cands, "sign_joined_to_other_ink", used=(row.id,), **detail)
    if reason == "page_lacks_a_sign_shape":
        return Ruling.narrow(cands, "page_lacks_a_sign_shape", used=(row.id,), **detail)
    if reason == "two_sign_shapes_fit":
        return Ruling.narrow(cands, "two_sign_shapes_fit", used=(row.id,), **detail)
    if reason == "sign_shape_has_no_place_learned":
        return Ruling.narrow(cands, "sign_shape_has_no_place_learned", used=(row.id,), **detail)
    if reason == "another_reader_names_another_kind":
        return Ruling.narrow(cands, "another_reader_names_another_kind", used=(row.id,), **detail)
    return Ruling.narrow(cands, "the_sign_is_tied_to_another_note", used=(row.id,), **detail)
