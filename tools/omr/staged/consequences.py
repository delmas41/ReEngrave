"""The EVALUATE stage's rules — what a settled fact forces to be restated.

⚠️ EVERY RULE MUST DECLARE ITS `bound`. Every propagation in the existing
tree that works is bounded, and the boundedness is what makes it safe rather
than the direction alone. `_reconcile_measure_to_meter` is the model: re-read
a beam level by +/-1 ONLY, the bar must land EXACTLY on the meter, the answer
must be UNIQUE, single-voice measures only, and it never adds, deletes or
re-pitches a note.

⚠️ AND EVERY RULE IS CHECKED DOWNHILL AT IMPORT. `evaluate.rule` raises
`UphillRule` if `effect` sits at or above `cause` in `DOWNHILL`, so a loop is
a startup failure rather than a run that does not terminate.
"""

from __future__ import annotations

from collections import Counter
from typing import Any, Dict, List, Optional, Sequence, Tuple

from . import head_extent as _head_extent
from ..annotate import ledger_sides as _ledger_sides
from . import half_note_heads_along_stem as _hns_undecided
from . import signed_spelling as _SS                  # ROADMAP 2.669 rule 1 (switch OMR_SIGNED_SPELLING_FIRST, ON since landing run 11, 2026-12-27)
from . import record as R
from .evaluate import Consequence, rule
from .record import Candidate, Kind, Log, Outcome, Q, Scope, Subject, Verdict


def _ink_place_on() -> bool:
    """ROADMAP 2.593 r10: whether a reader in `head_place_ink.INK_READERS` reads the head\'s place from its ink (`Q.NOTEHEAD_STAFF_POSITION_INK`)."""
    from . import head_place_ink as _hpi_seam
    return _hpi_seam.enabled()


def _verdict(log: Log, subject: Subject, quantity: str, value: Any,
             *, decider: str, reason: str, basis) -> Verdict:
    """Append a consequence as an EVENT.

    ⚠️ Note what is NOT here: no `*_final` field is written anywhere. The
    value-shaped summaries in the existing pipeline went stale precisely
    because each had to be re-maintained by every later writer -- `clef_final`
    9 of 20, `key_signature_final` 19 of 26, and `time_signature_final` with
    no keeper at all. A consequence recorded as an event describes a moment
    and cannot be made wrong by a later one.
    """
    v = Verdict(
        id=log._next_id("vrd"), subject=subject, quantity=quantity,
        outcome=Outcome.DECIDED if value is not None else Outcome.ABSTAINED,
        value=value, decider=decider, reason=reason,
        considered=tuple(basis), basis=tuple(basis))
    return log.record(v)


# ─────────────────────────────────────────────────────────────────────────────
# A clef settles, so pitches restate. THE canonical consequence.
# ─────────────────────────────────────────────────────────────────────────────


@rule(consequence=Consequence.RESTATE_PITCH,
      cause=Q.CLEF, effect=Q.PITCH, scope=Kind.STAFF,
      bound="One pitch per notehead that already has a POSITION row and does "
            "NOT already carry a pitch. Adds no notehead, deletes none, and "
            "re-reads no geometry. A staff whose clef ABSTAINED produces no "
            "pitches from it -- it does not fall back to treble; only a head "
            "after a clef change READ inside the line is pitched, from that "
            "change.",
      fires_unsettled=True)
def restate_pitch(log: Log, subject: Subject, clef: Verdict) -> List[Verdict]:
    """position + clef -> pitch. The interpretation, made explicit.

    ⚠️ THIS IS WHERE THE ARCHITECTURE PAYS. In the existing pipeline the
    pitch is computed at the moment the notehead is measured
    (`pitch_resolver.py:180-183`) and the clef-free position is rounded away
    one line later, so a later decision that wants to reconsider the clef has
    nothing clef-free to reconsider it with. Here the POSITION is a gathered
    row that survives, the CLEF is an adjudicated verdict, and the PITCH is
    a consequence with both in its basis.

    ⚠️ A staff whose clef abstained gets NO PITCHES FROM IT, deliberately. The
    existing behaviour is a positional default that is right about half the
    time and indistinguishable from a reading. Producing nothing is worse for
    a naive metric and better for a reader who needs to know what we do not
    know.

    ROADMAP 2.324 downstream (CLAUDE.md §3, EVALUATE writes what FOLLOWS): a clef printed INSIDE the line and READ by the page-wide
    pass governs the heads after it whatever the staff's opening clef, so those heads are pitched here even where the header clef
    ABSTAINED or NARROWED (`evaluate.Rule.fires_unsettled`) -- before, they waited for INFER to fill the header. The heads BEFORE the
    change stay unread (their clef is unknown); a change the pass could not read, or a candidate after the change, still stops them
    (`clef_pagewide.clef_in_force`, header None). The unsettled header value is never read.

    ⚠️⚠️ ROADMAP 2.42 (Sean, scope change): NO STACKED-HEAD CONNECTION HERE,
    AND THERE WILL NOT BE ONE FROM THIS ITEM. The ink-fit position
    (`Q.STACKED_HEAD_FIT`) was briefly read here via a withdrawn
    `Q.STACKED_HEAD_POSITION`, then replaced with a narrow same-side-second
    rounding-residual rule -- BOTH withdrawn. The real cause of the wrong
    pitches above the staff is that printed LEDGER LINES are not evenly
    spaced (measured: Litolff p3 staff/3/0/0's own ledgers sit 18/13/20 px
    apart against a 15.75 px staff spacing -- extrapolating the staff's own
    spacing drifts ~4 px by the third ledger). Fixing that needs positions
    read from the printed ledgers themselves, a SEPARATE roadmap item
    (2.44), not this one. This function reads the raw `Q.NOTEHEAD_STAFF_
    POSITION` centre for EVERY notehead, exactly as before ROADMAP 2.42 ever
    existed.
    """
    from ..pitch_resolver import _pitch_from_position

    out: List[Verdict] = []
    from . import head_place_ink as _hpi_rows
    rows = _hpi_rows.place_rows(log.rows(Q.NOTEHEAD_STAFF_POSITION_INK, subject, scope=Scope.SELF_AND_DESCENDANTS),
                                log.rows(Q.NOTEHEAD_STAFF_POSITION, subject, scope=Scope.SELF_AND_DESCENDANTS))
    # ROADMAP 2.251 step 2 (flag OMR_CLEF_CARRY, default ON): the clefs printed INSIDE this staff (step 1's page-wide claims), so each
    # head is pitched from the clef printed LAST before it (Sean 2026-11-01 "Build both"); none before it -> the header clef, as before.
    changes = _clef_changes(log, subject)
    from . import clef_pagewide as _CPc
    candidates = _clef_candidates(log, subject) if _CPc.carry_enabled() else []
    # ROADMAP 2.324 downstream: the header clef is used only where it was DECIDED; unsettled, only a read change inside the line pitches
    settled = clef.outcome is Outcome.DECIDED and clef.value is not None
    header = str(clef.value) if settled else None
    if not settled and not changes:
        return out
    for row_in in rows:
        row = row_in
        if log.verdict(Q.PITCH, row.subject) is not None:
            # ⚠️⚠️ IT NEVER OVERTURNS A PITCH THAT ALREADY STANDS, and the
            # guard is a PROVABLE NO-OP ON THE FIRST PASS: this rule is the
            # first writer of `Q.PITCH` in DOWNHILL order, and on the Litolff
            # whole-movement record the only two deciders of the quantity are
            # this one (10,618) and `move_glyph` (2,686), which runs after.
            #
            # It exists for the BOUNDED SECOND PASS (roadmap 2.10). A glyph
            # cut in this staff's cells but awarded to a NEIGHBOUR was
            # re-pitched by `move_glyph` in the first pass, on the winner's
            # clef. When INFER later fills THIS staff's clef, `run_over`
            # brings this rule back over the staff's position rows -- which
            # still include that glyph, because a contest DROPS the loser
            # rather than removing the row. Without this guard the rule
            # re-pitches a note that left, on the clef of the staff it left,
            # and `Log.record` refuses it outright (`AlreadyAdjudicated`),
            # which is how this was found: the whole arm died on
            # `glyph/2/1/9/6/2`.
            continue
        pos = int(round(float(row.value)))
        pos_basis = row.id
        # ROADMAP 2.516 round 4, NEVER 3 (Sean 2026-12-14: "3 is a tenor clef"): a stacked-head move is never made on a box the record has
        # decided is not a notehead (a clef's bulb, a time-signature digit), nor on a pair one of whose boxes is. GATHER filed the move before that
        # verdict existed (the clef and meter claims are read after the heads); here, where the verdict exists, the box's own step stands.
        row = _stacked_move_undone(log, row)
        if row is not row_in:
            pos = int(round(float(row.value)))   # the move, made (or undone) here
        # ⚠️ ROADMAP 2.56. A far head's position DECIDED from its printed
        # ledgers (`adjudicate_notehead_position`) replaces the geometry
        # extrapolation above for that head only; where the decision
        # abstained, or the head was never in its domain, the row stands
        # exactly as before.
        hn_first = None
        hn_undecided = None
        far = log.verdict(Q.NOTEHEAD_POSITION, row.subject)
        if far is not None and far.outcome == Outcome.DECIDED \
                and far.value is not None:
            pos = int(far.value)
            pos_basis = far.id
        else:
            # ROADMAP 2.614 (flag OMR_HALF_NOTE_HEAD_READ_ALONG_ITS_STEM, ON): a half-note head's place DECIDED from its ink along its stem
            # (`adjudicate_half_note_head_place`) replaces the box's row for that head only, as a far head's ledger place does; never a far head
            hn = log.verdict(Q.HALF_NOTE_HEAD_PLACE, row.subject)
            if hn is not None and hn.outcome == Outcome.DECIDED and hn.value is not None:
                pos = int(hn.value)
                pos_basis = hn.id
                hn_first = pos
            elif hn is not None and _hns_undecided.undecided_blue_enabled():
                # ROADMAP 2.626 r3 (`OMR_HALF_NOTE_PLACE_UNDECIDED_IS_BLUE`, LANDED ON 2026-12-24, default ON): read along the stem, not decided, ONE place named
                hn_undecided = (_hns_undecided.undecided_place(hn.outcome, hn.reason, hn.detail), hn)
        in_force = _clef_change_at(log, row.subject, changes, candidates, header)
        if in_force is None and not settled:
            continue                                        # before any change, on a staff whose opening clef is unknown: unread
        if in_force is not None:
            kind, crow = in_force
            if kind is None:
                # ⚠️ 2.251: a clef printed before this head whose kind could not be read: the head gets NO pitch (unread, red),
                # never the header clef's (rule 8)
                # ROADMAP 2.374 (b) (flag OMR_CLEF_UNREAD_CARRY, default ON): "a clef holds until a clef that was READ replaces it; a clef-shaped
                # mark we could not read is a place to look, it is not a new clef and not silence." EVALUATE does not pick: the pitch is
                # NARROWED between the carried clef's and the mark's family's clefs, and INFER (`carry_clef_past_unread_mark`) writes the guess.
                if _CPc.unread_carry_enabled():
                    nv = _unread_carry_pitch(log, row, pos, pos_basis, changes, candidates, header, clef)
                    if nv is not None:
                        out.append(nv)
                continue
            name = _pitch_from_position(pos, str(kind))
            if name is None:
                continue
            fw = _far_chord_walk_pitch(log, row, far, str(kind), (crow.id,)) or _same_print_pitch(log, row, far, str(kind), (crow.id,))
            if fw is not None:
                out.append(fw)
                continue
            sv = _stacked_upper_verdict(log, row, pos_basis, str(kind), (pos_basis, crow.id), first_step=hn_first)
            if sv is not None:
                out.append(sv)
                continue
            gv = _half_note_undecided_verdict(log, row, pos, pos_basis, str(kind), (pos_basis, crow.id), hn_undecided)
            if gv is not None:
                out.append(gv)
                continue
            out.append(_verdict(
                log, row.subject, Q.PITCH, name,
                decider="restate_pitch", reason="position_and_clef_change",
                basis=(pos_basis, crow.id)))
            continue
        name = _pitch_from_position(pos, str(clef.value))
        if name is None:
            # ⚠️ An unknown clef anchor is an ABSTENTION, not a default. The
            # clef vocabulary here is wider than `_CLEF_ANCHORS` knows.
            continue
        # ⚠️ ROADMAP 2.248 r3 (flag OMR_FARHEAD_UNREAD_GUESSED, default ON). A FAR head (outside the first space) whose ledger count
        # ABSTAINED has no pitch the page supports: page-facts says it is placed by its ledger lines only, and "no rungs either way is OUR
        # failure -- abstain and count it". The branch above leaves it on the geometry row's box centre, WRITTEN PLAIN -- an uncertain
        # pitch unmarked (CLAUDE.md section 4, rule 8). With the flag the value is unchanged and the verdict says why it is a guess: its
        # candidates are the box-centre step and the ink-centre step, `export.far_unread_guess_of` writes it blue. Nothing moves.
        # r4 (2026-11-02): never on a box ADJUDICATE REFUSED as a head (`notehead_is_not_a_notehead` decided True -- a cell-edge piece of
        # a neighbour's head, a tremolo slash, a rest). Nothing is written for it, so a far-unread guess there marks no written note: it
        # only made the record show refused boxes as blue far heads, and r3's tile tool drew two of them as "notes on the wrong staff"
        # (r3 tiles 3, 6: `clipped_fragment`, owner already decided to the right staff by the page owner, the whole twin written there).
        if far is not None and far.outcome == Outcome.ABSTAINED and _head_extent.far_guess_enabled() and (pos < -1 or pos > 9) \
                and not _head_extent.refused_as_head(log, row.subject):
            ink = (row.detail or {}).get("ink_centre_position_float")
            ink_name = _pitch_from_position(int(round(float(ink))), str(clef.value)) if ink is not None else None
            cands = [Candidate(name, 1.0)]
            sources = [_head_extent.FAR_GUESS_SOURCES[0]]
            if ink_name is not None:
                cands.append(Candidate(ink_name, 1.0))
                sources.append(_head_extent.FAR_GUESS_SOURCES[1])
            basis = (pos_basis, clef.id)
            value = name
            if ink_name is not None and ink_name != name and _ledger_sides.far_guess_from_ink_enabled():
                # ROADMAP 2.667 (flag OMR_FAR_UNREAD_GUESS_AT_ITS_INK, built OFF): a far note whose ledger count refused is written (blue, as
                # today, with both candidates) at the place of its INK's middle, never its box's middle. Where no ink middle was read the
                # box's stands, as today (a box only says where to look; it is the one candidate left).
                value = ink_name
                cands = [cands[1], cands[0]]
                sources = [sources[1], sources[0]]
            out.append(log.record(Verdict(
                id=log._next_id("vrd"), subject=row.subject, quantity=Q.PITCH, outcome=Outcome.DECIDED, value=value,
                decider="restate_pitch", reason=_head_extent.FAR_GUESS_PITCH_REASON, considered=basis, basis=basis,
                candidates=tuple(cands),
                detail=dict(far_unread=True, ledger_abstention=far.reason, candidate_sources=sources,
                            box_position=pos, ink_position=(int(round(float(ink))) if ink is not None else None),
                            ink_centre_why=(row.detail or {}).get("ink_centre_why")))))
            continue
        fw = _far_chord_walk_pitch(log, row, far, str(clef.value), (clef.id,)) or _same_print_pitch(log, row, far, str(clef.value), (clef.id,))
        if fw is not None:
            out.append(fw)
            continue
        sv = _stacked_upper_verdict(log, row, pos_basis, str(clef.value), (pos_basis, clef.id), first_step=hn_first)
        if sv is not None:
            out.append(sv)
            continue
        gv = _half_note_undecided_verdict(log, row, pos, pos_basis, str(clef.value), (pos_basis, clef.id), hn_undecided)
        if gv is not None:
            out.append(gv)
            continue
        out.append(_verdict(
            log, row.subject, Q.PITCH, name,
            decider="restate_pitch", reason="position_and_clef",
            basis=(pos_basis, clef.id)))
    return out


def _far_chord_walk_pitch(log: Log, row: Any, far: Any, clef_kind: str, clef_basis: Tuple[str, ...]) -> Optional[Verdict]:
    """ROADMAP 2.685 (switch `OMR_FAR_CHORD_STEM_WALK`, ON since landing run 11, 2026-12-27; the NARROWED place is filed only with it on). A far chord head whose place
    the stem walk contested (`adjudicate_notehead_position`, NARROWED, reason `far_chord_stem_walk_contests`: the walk's place first, the
    readers' place beside it). Where the two heads are one blot of touching ink the third FOLLOWS (Sean 2026-12-23: two heads on one stem
    that touch are a third) and the agreed head fixes this one: the pitch at the walk's place, written GUESSED (blue) with both pitches,
    because the agreed head is itself a reading off the same raster. Where they do not touch it is merely BEST: the pitch is NARROWED between
    the two and INFER (`far_chord_third_by_stem_walk`) chooses. None for every other head (today's code runs)."""
    from ..pitch_resolver import _pitch_from_position as _pfp
    from . import far_chord_stem_walk as _FW
    if far is None or far.outcome is not Outcome.NARROWED or far.reason != _FW.WALK_CONTESTS_REASON:
        return None
    d = far.detail or {}
    wp, rp = d.get("walk_place"), d.get("readers_place")
    if wp is None or rp is None:
        return None
    walk_name, readers_name = _pfp(int(wp), clef_kind), _pfp(int(rp), clef_kind)
    if walk_name is None or readers_name is None or walk_name == readers_name:
        return None
    basis = (far.id,) + tuple(clef_basis)
    cands = (Candidate(walk_name, 2.0), Candidate(readers_name, 1.0))
    det = dict(candidate_sources=list(_FW.SOURCES), walk_place=int(wp), readers_place=int(rp), agreed_head_place=d.get("agreed_head_place"),
               touching=bool(d.get("touching")), ledger_ruling=d.get("ledger_ruling"), stem_how=d.get("stem_how"))
    if d.get("touching"):
        return log.record(Verdict(
            id=log._next_id("vrd"), subject=row.subject, quantity=Q.PITCH, outcome=Outcome.DECIDED, value=walk_name,
            decider="restate_pitch", reason=_FW.THIRD_PITCH_REASON, considered=basis, basis=basis, candidates=cands, detail=det))
    return log.record(Verdict(
        id=log._next_id("vrd"), subject=row.subject, quantity=Q.PITCH, outcome=Outcome.NARROWED, value=None,
        decider="restate_pitch", reason=_FW.NARROWED_PITCH_REASON, considered=basis, basis=basis, candidates=cands, detail=det))


def _same_print_pitch(log: Log, row: Any, far: Any, clef_kind: str, clef_basis: Tuple[str, ...]) -> Optional[Verdict]:
    """ROADMAP 2.752 (switch `OMR_NOTE_PRINTED_LIKE_ITS_NEIGHBOURS`, default ON 2027-01-01; the NARROWED place is filed only with it on). A far head the notes printed
    like it put at another place (`adjudicate_notehead_position`, reason `same_print_contests`): its pitch is NARROWED between theirs and its
    own, and INFER (`same_print_same_place`) chooses. It never FOLLOWS, so nothing is decided here. None for every other head."""
    from ..pitch_resolver import _pitch_from_position as _pfp
    from . import same_print as _SP
    if far is None or far.outcome is not Outcome.NARROWED or far.reason != _SP.CONTESTS_REASON:
        return None
    d = far.detail or {}
    like, own = _pfp(int(d["same_print_place"]), clef_kind), _pfp(int(d["readers_place"]), clef_kind)
    if like is None or own is None or like == own:
        return None
    basis = (far.id,) + tuple(clef_basis)
    return log.record(Verdict(
        id=log._next_id("vrd"), subject=row.subject, quantity=Q.PITCH, outcome=Outcome.NARROWED, value=None,
        decider="restate_pitch", reason=_SP.NARROWED_PITCH_REASON, considered=basis, basis=basis, candidates=(Candidate(like, 2.0), Candidate(own, 1.0)),
        detail=dict(candidate_sources=list(_SP.SOURCES), same_print_place=int(d["same_print_place"]), readers_place=int(d["readers_place"]),
                    own_lines_counted=bool(d.get("own_lines_counted")), printed_like=list(d.get("printed_like") or ()),
                    least_alike=d.get("least_alike"), ledger_ruling=d.get("ledger_ruling"))))


def _half_note_undecided_verdict(log: Log, row: Any, pos: int, pos_basis: str, clef_kind: str, basis: Tuple[str, ...],
                                 hn_undecided: Any) -> Optional[Verdict]:
    """ROADMAP 2.626 round 3 (`OMR_HALF_NOTE_PLACE_UNDECIDED_IS_BLUE`, LANDED ON 2026-12-24, default ON; `half_note_heads_along_stem.undecided_place` holds the rule and
    its nevers). A half-note head whose place was read along its stem (INK) but not decided -- held back only by an unbound accidental -- and
    whose box's place (BOX) gives ANOTHER name: written GUESSED, the ink's name first, the box's beside it (full-size p9 Clarinet 296: his G#4,
    the box's A4 went out plain; the ink read G4). None -- today's plain verdict stands -- with the switch off, where nothing was read, where the
    two places give one name, beyond the staff, or on a box ADJUDICATE refused as a head."""
    from ..pitch_resolver import _pitch_from_position as _pfp
    if not hn_undecided or hn_undecided[0] is None:
        return None
    ink_pos, hn = hn_undecided
    if pos < _hns_undecided.EDGE_STEPS[0] or pos > _hns_undecided.EDGE_STEPS[1] or _head_extent.refused_as_head(log, row.subject):
        return None
    box_name, ink_name = _pfp(int(pos), clef_kind), _pfp(int(ink_pos), clef_kind)
    if box_name is None or ink_name is None or box_name == ink_name:
        return None
    basis = tuple(basis) + (hn.id,)
    return log.record(Verdict(
        id=log._next_id("vrd"), subject=row.subject, quantity=Q.PITCH, outcome=Outcome.DECIDED, value=ink_name,
        decider="restate_pitch", reason=_hns_undecided.UNDECIDED_PITCH_REASON, considered=basis, basis=basis,
        candidates=(Candidate(ink_name, 1.0), Candidate(box_name, 1.0)),
        detail=dict(candidate_sources=list(_hns_undecided.UNDECIDED_SOURCES), box_position=int(pos), ink_position=int(ink_pos),
                    held_by=hn.reason, accidentals=list((hn.detail or {}).get("accidentals") or ()))))


def _stacked_move_undone(log: Log, row: Any) -> Any:
    """ROADMAP 2.516 round 4, NEVER 3: the row as it is to be pitched. GATHER moved the row (and names the move, `stacked_move_step`, with
    the box's own step as `detector_position_float`); HERE, where the record's verdict exists, the move is undone if the record has decided the box (or the other box of its pair) is not a notehead (a clef's bulb, a time-signature
    digit): then the box's own step stands, plain as before. A row with no named move is returned as it is."""
    from . import head_extent as _HE
    import copy
    d = row.detail or {}
    mv = d.get("stacked_move_step")
    if mv is None:
        return row
    refused = _HE.refused_as_head(log, row.subject)
    partner = d.get("stacked_pair_with")
    if not refused and partner:
        try:
            refused = _HE.refused_as_head(log, Subject.from_key(str(partner)))
        except Exception:
            refused = False
    r2 = copy.copy(row)
    if refused:
        d2 = {k: v for k, v in d.items() if k not in ("stacked_upper_candidates", "from_stacked_upper", "stacked_pair_with", "from_stacked_pair", "stacked_move_step")}
        d2["stacked_move_undone"] = "box_not_a_notehead"
        object.__setattr__(r2, "detail", d2)
        if d.get("detector_position_float") is not None:
            object.__setattr__(r2, "value", float(d["detector_position_float"]))
        return r2
    return row


def _stacked_upper_verdict(log: Log, row: Any, pos_basis: str, kind: str, basis: tuple, first_step: Optional[int] = None) -> Optional[Verdict]:
    """ROADMAP 2.516 (flag `OMR_STACKED_UPPER_SHARES_INK`; the row carries `stacked_upper_candidates` only with the flag ON): a stacked upper head
    whose position the whole-head middle moved and no hole confirmed is PITCHED at that step and carries both steps -- the whole head's and the
    box's -- as candidates, so EXPORT writes it GUESSED (blue; `export.stacked_upper_guess_of`). None for any other head, and for a head a decided
    far-head ledger count placed (`pos_basis` is then the ledger verdict, never this row)."""
    from ..pitch_resolver import _pitch_from_position
    from . import stacked_upper as _SU
    from . import head_place_ink as _HPI
    d = row.detail or {}
    hc = d.get("head_place_candidates")
    # ROADMAP 2.593 r15 (`head_place_second`, rides `OMR_HEAD_PLACE_FROM_INK`): a head carrying two or more steps gets a second look --
    # where two witnesses of different sources (the line's entry into the head; the page's own heads) name the same one of ITS steps,
    # that step is written first, still GUESSED (blue) with every step carried. A head written as today whose ink's near steps name two
    # or more (`NEAR_STEPS_BLUE`) is carried the same way, the box's step first unless the second look names another.
    # ROADMAP 2.610 (`OMR_BOXED_HOLLOW_HEAD_LIKE_THE_PAGES_OWN`, ON): "a half note sits where it looks like this page's own half notes" --
    # where the two witnesses do not agree, the page's own half-note pictures (gathered on the same row) choose among its own steps; blue.
    from . import head_place_second as _HPS
    # ROADMAP 2.614 r6 (`first_step`, only with `OMR_HALF_NOTE_HEAD_READ_ALONG_ITS_STEM`): the head's place was read along its stem and stands
    # FIRST, but the doubt the box's own readers had stays on the note (GUESSED, blue, their steps carried after it) -- the switch never makes a
    # marked note plain (full-size p5 Viola 165, p9 Violin 268-269: the step read right, an alteration nobody read, written plain otherwise)
    if first_step is not None:
        pos_basis = row.id
    second, near, look = None, None, None
    if pos_basis == row.id and _HPS.enabled():
        # r16: the facts are GATHERED (`Q.HEAD_PLACE_SECOND_LOOK`, filed on the page-wide pass after every head has its ink place)
        look = _HPS.facts_of(log.rows(Q.HEAD_PLACE_SECOND_LOOK, row.subject))
        if hc and len(hc) >= 2:
            hc2, second = _HPS.order(hc, look)
            if second is not None:
                hc = hc2
        elif not hc:
            near = _HPS.near_steps(d, int(d.get("rounded", int(round(float(row.value))))))
            if near:
                hc, second = _HPS.order(near, look)
    if hc and pos_basis == row.id and (len(hc) >= 2 or d.get("head_place_bound")):
        # r4: a head no reading of its ink passed carries the steps its own ink covers -- even ONE is a guess, never written plain
        # ROADMAP 2.593 r2 (flag `OMR_HEAD_PLACE_FROM_INK`): two readings of the head's own ink fit -- the steps they allow, first the one
        # the row is filed at; written GUESSED (blue; `export.stacked_upper_guess_of` reads either reason)
        if first_step is not None:
            hc = [int(first_step)] + [int(s) for s in hc if int(s) != int(first_step)]
        hn = [_pitch_from_position(int(s), kind) for s in hc]
        if hn[0] is None:
            return None
        hcands, seen = [], set()
        for n in hn:
            if n is not None and n not in seen:
                seen.add(n); hcands.append(Candidate(n, 1.0))
        return log.record(Verdict(
            id=log._next_id("vrd"), subject=row.subject, quantity=Q.PITCH, outcome=Outcome.DECIDED, value=hn[0],
            decider="restate_pitch", reason=(_HPS.PICTURES_PITCH_REASON if (second is not None and _HPS.chosen_by(look, hc)[1] == "pictures")
                                             else _HPS.PITCH_REASON if second is not None else _HPS.NEAR_PITCH_REASON if near else
                                             _HPI.DISAGREE_PITCH_REASON if d.get("head_place_box_disagrees") is not None else _HPI.GUESS_PITCH_REASON),
            considered=basis, basis=basis, candidates=tuple(hcands),
            detail=dict(head_place_candidates=[int(s) for s in hc], candidate_sources=[_HPI.SOURCE] * len(hcands),
                        **({_HPS.FACTS_KEY: look, "second_look_first": second} if (second is not None or near) else {}))))
    sc = d.get("stacked_upper_candidates")
    if not sc or pos_basis != row.id or len(sc) != 2:
        return None
    if first_step is not None:
        sc = [int(first_step)] + [int(s) for s in sc if int(s) != int(first_step)][:1]
        if len(sc) < 2:
            sc = sc + [int(first_step)]
    names = [_pitch_from_position(int(s), kind) for s in sc]
    if names[0] is None:
        return None
    cands = [Candidate(names[0], 1.0)]
    if names[1] is not None and names[1] != names[0]:
        cands.append(Candidate(names[1], 1.0))
    return log.record(Verdict(
        id=log._next_id("vrd"), subject=row.subject, quantity=Q.PITCH, outcome=Outcome.DECIDED, value=names[0],
        decider="restate_pitch", reason=_SU.GUESS_PITCH_REASON, considered=basis, basis=basis, candidates=tuple(cands),
        detail=dict(stacked_upper=True, candidate_sources=list(_SU.SOURCES), whole_head_step=int(sc[0]), box_step=int(sc[1]))))


def _clef_changes(log: Log, staff: Subject) -> list:
    """ROADMAP 2.251 step 2: the clefs printed inside `staff` (step 1's `Q.CLAIMED_AREA` rows, source `clef_pagewide`, `change`), left
    to right; [] with `OMR_CLEF_CARRY` off or no change on the staff."""
    from . import clef_pagewide as _CP
    if not _CP.carry_enabled():
        return []
    st = staff.at(Kind.STAFF) if hasattr(staff, "at") else None
    if st is None:
        return []
    return _CP.changes_of(log.rows(Q.CLAIMED_AREA, st))


def _clef_candidates(log: Log, staff: Subject) -> list:  # noqa: D401
    """ROADMAP 2.251 carry (b): the clef-shaped candidates step 1 saw inside `staff` and did not read (its abstentions marked
    `candidate`), left to right -- a carried clef stops at one (`clef_pagewide.clef_in_force`)."""
    from . import clef_pagewide as _CP
    st = staff.at(Kind.STAFF) if hasattr(staff, "at") else None
    if st is None:
        return []
    return _CP.candidates_of(log.refusals(Q.CLAIMED_AREA, st))


#: ROADMAP 2.374 (b): the reason of a pitch EVALUATE could not choose, because the clef-shaped mark before the head was not read
UNREAD_CARRY_NARROWED_REASON = "clef_mark_unread_carried"


def _unread_carry_pitch(log: Log, row: Any, pos: int, pos_basis: str, changes: list, candidates: list, header: Any, clef: Verdict) -> Optional[Verdict]:
    """ROADMAP 2.374 (b), EVALUATE. The head's pitch NARROWED between the clef READ last before the unread mark (carried: "it holds") and the
    clefs the mark may be (its family's own kinds; every family where the mark's family is unknown). EVALUATE writes no pick: two answers both
    fit. None (the head stays unread, as before) where no clef was read before the mark, or the clefs give one pitch."""
    from ..pitch_resolver import _pitch_from_position
    from . import clef_pagewide as _CP
    hx = None
    for b in log.rows(Q.GLYPH_BOX, row.subject):
        bp = (b.detail or {}).get("bbox_page_px")
        if isinstance(bp, (list, tuple)) and len(bp) == 4:
            hx = (float(bp[0]) + float(bp[2])) / 2.0
            break
    if hx is None:
        return None
    car = _CP.carried_past_unread(hx, changes, candidates, header)
    if car is None:
        return None
    carried = car["kind"]
    fam = car.get("family")
    mark_kind = car.get("mark_kind")
    others = _CP.FAMILY_CLEFS.get(str(fam)) if fam in _CP.FAMILY_CLEFS else tuple(k for ks in _CP.FAMILY_CLEFS.values() for k in ks)
    clefs_for: dict = {}
    for k in [carried] + ([mark_kind] if mark_kind else []) + [k for k in others if k != carried]:
        n = _pitch_from_position(pos, str(k))
        if n is not None and k not in clefs_for.get(n, []):
            clefs_for.setdefault(n, []).append(k)
    if carried not in sum(clefs_for.values(), []) or len(clefs_for) < 2:
        return None
    carried_pitch = next(n for n, ks in clefs_for.items() if carried in ks)
    mark_pitch = next((n for n, ks in clefs_for.items() if mark_kind in ks), None) if mark_kind else None
    cands = [Candidate(carried_pitch, 1.0)] + [Candidate(n, 0.5) for n in clefs_for if n != carried_pitch]
    mark, crow = car["mark_row"], car["carried_row"]
    # an Abstention row (a candidate) has no `basis` for the closure walk to follow: it stays in `detail`, never in the basis
    basis = tuple(x for x in (pos_basis, getattr(mark, "id", None) if hasattr(mark, "basis") else None,
                              getattr(crow, "id", None) if crow is not None else clef.id) if x)
    return log.record(Verdict(
        id=log._next_id("vrd"), subject=row.subject, quantity=Q.PITCH, outcome=Outcome.NARROWED, value=None,
        decider="restate_pitch", reason=UNREAD_CARRY_NARROWED_REASON, considered=basis, basis=basis, candidates=tuple(cands),
        detail=dict(carried_clef=carried, carried_pitch=carried_pitch, mark_kind=mark_kind, mark_pitch=mark_pitch, mark_basis=car.get("mark_basis"),
                    candidate_clefs={n: list(ks) for n, ks in clefs_for.items()},
                    unread_mark={"why": car.get("why"), "family": fam, "x_page": car.get("x"), "strong": car.get("mark_basis") == "below_the_bar",
                                 "row": getattr(mark, "id", None)}, position=pos)))


def _clef_change_at(log: Log, glyph: Subject, changes: list, candidates: list = (), header: Any = None):
    """(kind or None, change row) of the clef printed last before the head `glyph` (its own box's centre x, page px), or None where no
    change stands before it / the head has no page box (the header clef governs). A clef-shaped candidate after a change of another
    kind than the header's stops the carry: (None, candidate row)."""
    from . import clef_pagewide as _CP
    if not changes and not _CP.any_strong(candidates):
        return None
    for b in log.rows(Q.GLYPH_BOX, glyph):
        bp = (b.detail or {}).get("bbox_page_px")
        if isinstance(bp, (list, tuple)) and len(bp) == 4:
            return _CP.clef_in_force((float(bp[0]) + float(bp[2])) / 2.0, changes, candidates, header)
    return None


# ─────────────────────────────────────────────────────────────────────────────
# The rest — declared stubs, present so the stage is complete
# ─────────────────────────────────────────────────────────────────────────────


def _standing(log: Log, subject: Subject, quantity: str) -> List[Verdict]:
    """The verdicts of `quantity` under `subject` that a LATER one has not
    superseded.

    ⚠️ `Log.verdicts` returns every ROW; `Log.verdict` resolves `supersedes`
    but answers for ONE subject. A rule that walks a cell's descendants needs
    both, and using the plural alone DOUBLE-COUNTS anything an earlier
    consequence restated. That could not happen while `reconcile_duration`
    was the only writer of `Q.DURATION` in EVALUATE; `size_measure_rest` makes
    it two, so the resolution is written once here rather than twice badly.
    """
    rows = log.verdicts(quantity, subject, scope=Scope.SELF_AND_DESCENDANTS)
    superseded = {v.supersedes for v in rows if v.supersedes}
    return [v for v in rows if v.id not in superseded]


def _bar_beats_at(meter: Verdict, subject: Subject) -> Optional[float]:
    """The length, in quarters, of the meter WRITTEN IN FORCE at THIS bar --
    or None where no meter is in force at it.

    ⚠️⚠️ ROADMAP 2.79: THE ONE WAY A CONSEQUENCE READS A `Q.METER` VERDICT.
    The verdict is a SYSTEM's, and a system may print a change: its `value`
    carries `segments`, one per stretch with the `from_cell` it starts at, and
    its top-level `numerator`/`denominator` describe the FIRST segment only --
    `record.meter_at`'s docstring says in so many words that consumers must
    not read them, *"a bar past a change would get the wrong answer"*. Three
    rules here read them anyway, and on Brahms 1/i Breitkopf p1 (9/8 at bar 8,
    a printed return to 6/8 at bar 9) `size_measure_rest` sized 29 whole-bar
    rests 9/8 long under the `<time>` of 6/8 that EXPORT, which does go
    through `meter_at`, had written for the same bars. Two readers of one
    fact, two answers: the overnight control `bars_add_up` read 29 overfull
    bars.

    ⚠️ ALL THREE ASK HERE: `size_measure_rest`, `reconcile_duration` and
    `reinstate_rest_between_staves`. Connecting the second is a change of its
    own with an effect of its own: `reconcile_duration` now lands bars on the
    RIGHT length, so it fires on bars it could not fire on before -- on
    Brahms p0-1 four, of which the print shows three right and one wrong
    (a missing rest read as a lengthened note; the rule's own known hazard,
    not this helper's) -- `benchmarks/omr-bar-sum-holdout-2026-09/FINDINGS.md`
    §2.79.

    ⚠️ `subject.cell` IS THE BAR, on a cell and on a glyph alike (a glyph's
    cell is the bar it stands in), so every rule asks with the subject it
    was handed.

    ⚠️ NONE IS A REAL ANSWER, NOT A GAP: `meter_at` returns None for a bar no
    segment covers -- "3/4 from bar 8, unknown before" -- and the old reading
    answered 3/4 for bars 0-7 anyway, a meter nobody read. Every caller
    treats None as "no meter, no assertion" (rule 8), exactly as it already
    treats a meter with no numerator.
    """
    here = R.meter_at(meter.value, subject.cell)
    if not here:
        return None
    num, den = here.get("numerator"), here.get("denominator")
    if not num or not den:
        return None
    return float(num) * 4.0 / float(den)


def _is_rest(v: Verdict) -> bool:
    """⚠️ A NARROWED verdict has no `value`; its candidates say what it is
    (2.22: without this a narrowed REST read as "not a rest", and the
    re-reading loop that now offers every candidate of a narrowed note would
    have re-read a rest -- the control test caught it)."""
    if isinstance(v.value, dict):
        return bool(v.value.get("is_rest"))
    return any(isinstance(c.value, dict) and c.value.get("is_rest")
               for c in (v.candidates or ()))


#: ROADMAP 2.713, default ON since 2026-12-28. Sean 2026-12-28: *"We should also create a rule that doesn't allow for an augmentation dot on any note when that note
#: fills the bar by itself."* ON unless set to 0, false, no or off.
NO_DOT_ON_A_FULL_BAR_NOTE_ENV = "OMR_NOTE_THAT_FILLS_THE_BAR_TAKES_NO_DOT"
NO_DOT_ON_A_FULL_BAR_NOTE_REASON = "note_that_fills_the_bar_takes_no_dot"


def no_dot_on_a_full_bar_note_enabled() -> bool:
    import os
    return os.environ.get(NO_DOT_ON_A_FULL_BAR_NOTE_ENV, "").strip().lower() not in ("0", "false", "no", "off")


def _dot_rows_used(log: Log, v: Verdict) -> List[str]:
    """The `Q.AUG_DOT` observation ids this head's duration was composed from, down its chain of superseded verdicts."""
    dots = {o.id for o in log.rows(Q.AUG_DOT, v.subject.at(Kind.CELL), scope=Scope.SELF_AND_DESCENDANTS)}
    by_id = {w.id: w for w in log.verdicts(Q.DURATION, v.subject)}
    out: List[str] = []
    while v is not None:
        out.extend(i for i in (v.used or ()) if i in dots and i not in out)
        v = by_id.get(v.supersedes)
    return out


def _no_dot_also_reads(log: Log, subject: Subject, meter: Verdict) -> List[str]:
    """Besides the meter, the bar's standing durations (declared for `evaluate.run_over`)."""
    return [v.id for v in _standing(log, subject, Q.DURATION)] if no_dot_on_a_full_bar_note_enabled() else []


@rule(consequence=Consequence.NO_DOT_ON_A_NOTE_THAT_FILLS_THE_BAR,
      cause=Q.METER, effect=Q.DURATION, scope=Kind.CELL,
      reads_beyond_cause=_no_dot_also_reads,
      single_pass=True,
      bound="Fires only with its switch on, on a NOTE whose DECIDED duration "
            "carries a dot and whose PLAIN written value is exactly the "
            "length of the meter DECIDED in force at its bar. Removes the "
            "dot and nothing else (the head's value, its beams and its pitch "
            "stay), once. Never where the plain value is longer or shorter "
            "than the bar, never a rest, never a tuplet note, never a "
            "narrowed or abstained duration, and nothing is read from the "
            "bar's other notes.")
def no_dot_on_a_note_that_fills_the_bar(log: Log, subject: Subject, meter: Verdict) -> List[Verdict]:
    """A note that fills the bar by itself takes no augmentation dot.

    THE CONVENTION, Sean 2026-12-28, in his words above: a half note in 2/4 is the whole bar, so a dot beside it cannot be its dot (it is dirt, or
    another mark). A dotted half in 3/4 or 6/8 stays: its plain half does not fill the bar. WHERE THE PLAIN VALUE IS LONGER THAN THE BAR the head is
    misread and the dots are real, so they are left exactly as they are. WHY HERE: the meter is decided AFTER the durations (it reads their sums), so
    at the dot join there is no meter to ask; this is the first stage that holds both facts, and it runs before every rule that sums the bar. A
    stem-mate that took the dot from `share_stem_value` (which runs first) loses it here by the same test. The refused dot files its reason
    (`detail["dot_refused"]`), is in nobody's `used`, and EXPORT counts it by that name."""
    if not no_dot_on_a_full_bar_note_enabled() or meter.outcome is not Outcome.DECIDED:
        return []
    bar = _bar_beats_at(meter, subject)
    if bar is None:
        return []
    out: List[Verdict] = []
    for own in _standing(log, subject, Q.DURATION):
        v = own.value
        if own.outcome is not Outcome.DECIDED or not isinstance(v, dict) or _is_rest(own) or not v.get("dots"):
            continue
        written, beats = v.get("written"), v.get("beats")
        if written is None or beats is None or abs(float(written) - float(beats)) > 1e-6:
            continue        # a tuplet note does not sound its written value: abstain
        plain = float(written) / (2.0 - 0.5 ** int(v["dots"]))
        if abs(plain - bar) > 1e-6:
            continue
        new = Verdict(
            id=log._next_id("vrd"), subject=own.subject, quantity=Q.DURATION,
            outcome=Outcome.DECIDED, value={**v, "beats": plain, "written": plain, "dots": 0},
            decider="no_dot_on_a_note_that_fills_the_bar", reason=NO_DOT_ON_A_FULL_BAR_NOTE_REASON,
            considered=(own.id, meter.id), used=(own.id, meter.id), basis=(own.id, meter.id),
            detail={**(own.detail or {}), "was": {"written": written, "dots": v["dots"]}, "bar_beats": bar,
                    "dot_refused": _dot_rows_used(log, own), "reason_word": NO_DOT_ON_A_FULL_BAR_NOTE_REASON},
            supersedes=own.id, single_pass_revision=True)
        out.append(log.record(new))
    return out


@rule(consequence=Consequence.SIZE_MEASURE_REST,
      cause=Q.METER, effect=Q.DURATION, scope=Kind.CELL,
      reads_beyond_cause=lambda log, subject, meter:
          _size_measure_rest_also_reads(log, subject, meter),
      bound="Fires only on a bar whose ONLY standing duration still IN the "
            "bar (not taken out by a DECIDED not-a-notehead, not-a-rest or "
            "another-staff verdict) is ONE rest, whose glyph is `restWhole`, "
            "with no dots, and only where the meter is DECIDED. A second, "
            "non-rest box on that rest's own ink that ADJUDICATE decided is "
            "a whole rest (EXPORT refuses it) is set aside like 2.19's "
            "removals (2.98). Rewrites "
            "that one duration to the bar's length and marks it. Adds no "
            "event, deletes none, and touches no bar holding anything else.")
def size_measure_rest(log: Log, subject: Subject, meter: Verdict) -> List[Verdict]:
    """A whole-rest glyph means the BAR, not four quarters of silence.

    ⚠️ THE CONVENTION IS THE OTHER WAY ROUND FROM THE ARITHMETIC. An engraver
    fills an otherwise silent bar with ONE centred whole-rest glyph whatever
    the meter, and the glyph stands for the bar -- so its duration is the
    BAR's length and MusicXML says so with `<rest measure="yes"/>` and NO
    `<type>` at all. Measured over the seven scan-gate rows whose part join
    resolves: **558 of 618 wrong rest durations -- 90.3% -- are exactly this
    bar**, 543 of them a `whole`/4.0 against a truth of 2.0.

    ⚠️ THE GLYPH IS PART OF THE RULE, and leaving it out cost 34 edits on
    `brahms-sym4-mvt1`. The first cut of the legacy fix accepted ANY lone rest
    and inflated bars holding a single detected QUARTER rest into full bars.
    Those bars are not silent -- they are bars we read one symbol of.

    ⚠️ IT FIRES EVEN WHEN THE NUMBER DOES NOT MOVE, and that is deliberate: in
    4/4 the bar length IS 4.0, so nothing changes arithmetically and the
    MARKING still has to be made. `measure_rest` is what tells the exporter to
    write `measure="yes"` and omit `<type>`; without it a correct 4.0 is
    exported as an ordinary whole rest, which is a different claim about the
    engraving.

    ⚠️ AND IT IS A CONSEQUENCE RATHER THAN PART OF THE DURATION DECISION
    BECAUSE ITS EVIDENCE IS NOT THE GLYPH'S. It needs the CELL's other
    contents and the SETTLED meter, neither of which `adjudicate_duration`
    has when it reads one rest. Putting it here is what lets the bound be
    stated and the meter be known.
    """
    # ⚠️⚠️ ROADMAP 2.79: THE METER IN FORCE AT THIS BAR, NOT THE SYSTEM'S
    # OPENING ONE. See `_bar_beats_at`: the rest's length must be the length
    # of the `<time>` EXPORT writes at this bar, and EXPORT writes it through
    # `record.meter_at`.
    beats = _bar_beats_at(meter, subject)
    if beats is None:
        # ⚠️ NO METER, NO ASSERTION. Sizing a bar we never read the meter of
        # would be a guess dressed as a fact, and the legacy exporter withholds
        # `measure="yes"` for the same reason.
        return []

    # ⚠️⚠️ ROADMAP 2.19: "ANYTHING ELSE" MEANS ANYTHING STILL IN THE BAR.
    # `_standing` returns a duration for every glyph box the cell was cut
    # with, including boxes a DECIDED verdict has already taken OUT of the bar
    # -- a notehead box refused by the width floor, a second box on the very
    # rest being sized (2.15), a head the contest gave to the next staff.
    # EXPORT writes none of those, so the bar holds ONE whole rest; counting
    # them here left it unmarked, 2.8 summed it as four quarters and held it
    # out. Breitkopf p1: every whole-rest bar of system 0 (FINDINGS §15).
    # Only a DECIDED removal counts: an abstained refusal, a narrowed head or
    # an abstained rest is still something we could not rule out (rule 8).
    set_aside, cleared_by = [], []
    kept = []
    for v in _standing(log, subject, Q.DURATION):
        why = _left_the_bar(log, v.subject)
        if why is None:
            kept.append(v)
        else:
            set_aside.append(v.subject.to_key())
            cleared_by.append(why.id)
    # ⚠️⚠️ ROADMAP 2.98: A NOTEHEAD-CLASS BOX ON THE REST'S OWN INK. The
    # detector fires twice on 30 of Litolff's whole-rest bars: a `restWhole`
    # box and a notehead-class box on the same ink, which ADJUDICATE decided is
    # a whole rest (`Q.NOTEHEAD_IS_A_WHOLE_REST`). EXPORT refuses that box
    # (`ink_is_a_whole_rest`) so the file holds ONE rest -- but 2.19's
    # `_left_the_bar` does not know that verdict, `_standing` kept its 1.0, and
    # the bar read as two things and was never sized. Set aside ONLY a box that
    # (a) is not itself a rest, (b) carries that DECIDED verdict, (c) is the
    # refusal EXPORT will really apply (`whole_rest_ink_enabled`), and (d) sits
    # on the sized rest's own box. A box elsewhere in the bar stays, and so
    # does an abstained or narrowed one (rule 8).
    if len(kept) > 1:
        rests = [v for v in kept
                 if v.outcome is Outcome.DECIDED and _is_rest(v)]
        if len(rests) == 1:
            twins = []
            for v in kept:
                if v is rests[0]:
                    continue
                dup = _whole_rest_ink_twin(log, v, rests[0])
                if dup is None:
                    break
                twins.append((v, dup))
            else:
                for v, dup in twins:
                    kept.remove(v)
                    set_aside.append(v.subject.to_key())
                    cleared_by.append(dup.id)
    if len(kept) != 1:
        return []
    only = kept[0]
    if only.outcome is not Outcome.DECIDED or not _is_rest(only):
        return []
    if only.detail.get("rest") != "restWhole" or only.value.get("dots"):
        return []

    detail = {**only.detail, "bar_beats": beats}
    if set_aside:
        detail["set_aside"] = set_aside
    out = Verdict(
        id=log._next_id("vrd"), subject=only.subject, quantity=Q.DURATION,
        outcome=Outcome.DECIDED,
        value={**only.value, "beats": beats, "written": beats,
               "measure_rest": True},
        decider="size_measure_rest", reason="whole_rest_means_the_bar",
        considered=(only.id, meter.id, *cleared_by),
        basis=(only.id, meter.id, *cleared_by),
        detail=detail,
        supersedes=only.id)
    return [log.record(out)]


#: The DECIDED verdicts that take a glyph box out of its bar, each exactly as
#: `export._place_notes` honours it: the box is not a notehead, the box is not
#: a rest (2.15's duplicate among them), or the ink belongs to another staff.
_LEAVES_THE_BAR = (Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, Q.REST_IS_NOT_A_REST)


def _reinstated_rest(log: Log, glyph: Subject) -> bool:
    """ROADMAP 2.80b: ADJUDICATE read this refused-narrow box, on its own ink,
    as an eighth rest. It is IN its bar, as a rest."""
    v = log.verdict(Q.NOTEHEAD_IS_AN_EIGHTH_REST, glyph)
    return (v is not None and v.outcome is Outcome.DECIDED
            and v.value is True)


WHOLE_REST_INK_LEAVES_BAR_ENV = "OMR_WHOLE_REST_INK_LEAVES_BAR"


def whole_rest_ink_leaves_bar_enabled() -> bool:
    """ROADMAP 2.141h fix 3, default OFF: a decided whole-rest-ink box leaves the bar for every consumer, and INFER's sum
    declines on an abstained standing duration. Only an explicit on-word is ON."""
    import os
    return os.environ.get(WHOLE_REST_INK_LEAVES_BAR_ENV, "").strip().lower() in ("1", "true", "yes", "on")


#: ROADMAP 2.154, default ON at arm a (Sean 2026-10-16, "Land 2.154 with arm a ON?" -- "Yes"; unset = `narrowed`; an explicit
#: off-word `0/false/no/off/""` disables it) (Sean's standing rule, DECISIONS 2026-10-12/13: "Bar arithmetic may CONFIRM a value the page
#: already supports; it never SUPPLIES one"). Two arms, measured apart:
#:   `narrowed` (arm a) -- the bar never chooses among a NARROWED note's candidates: EVALUATE `reconcile_duration` refuses any
#:     bar holding a narrowed note (its sum would rest on an assumed candidate), and INFER `collapse_bare_stem_by_bar` /
#:     `collapse_narrowed_by_bar` propose nothing. The note stays narrowed (EXPORT drops it and marks the gap).
#:   `all` (arm b; also `1/true/yes/on`) -- arm a, and the bar never changes a DECIDED value either (`_admitted`'s +/-1):
#:     `reconcile_duration` writes nothing; the bar that does not add up keeps its held-out mark.
BAR_SUM_CONFIRM_ONLY_ENV = "OMR_BAR_SUM_CONFIRM_ONLY"


def bar_sum_confirm_only() -> str:
    """ROADMAP 2.154: `"narrowed"` (arm a, the default when unset -- Sean 2026-10-16), `"all"` (arm b) or `""` (off: an
    explicit off-word, or anything unrecognised)."""
    import os
    word = os.environ.get(BAR_SUM_CONFIRM_ONLY_ENV, "narrowed").strip().lower()
    if word in ("narrowed", "a"):
        return "narrowed"
    if word in ("all", "b", "1", "true", "yes", "on"):
        return "all"
    return ""


#: ROADMAP 2.158, default ON (Sean 2026-10-17, DECISIONS; landed on his 21 tiles): under `OMR_BAR_SUM_CONFIRM_ONLY` a bar holding exactly ONE event
#: (one head, or one chord on one stem) under a meter that reaches the print may still settle that event's narrowing, where
#: exactly one of its OWN candidates fills the bar -- GUESSED (blue, candidates kept), reason `lone_event_fills_bar`. Lives in
#: INFER `collapse_narrowed_by_bar` (`inferences.lone_event_decline`); EVALUATE `reconcile_duration` still refuses the bar, so
#: the guess is always INFER's and labelled. Unset = ON; an explicit `0/false/no/off` (or empty) disables it.
LONE_EVENT_FILLS_BAR_ENV = "OMR_LONE_EVENT_FILLS_BAR"


def lone_event_fills_bar_enabled() -> bool:
    import os
    raw = os.environ.get(LONE_EVENT_FILLS_BAR_ENV)
    if raw is None:
        return True
    return raw.strip().lower() not in ("0", "false", "no", "off", "")


#: ROADMAP 2.597, default OFF (built OFF; Sean 2026-12-17 "Yes build both"). THE RULE, as a musician says it: where every other note and rest in the
#: bar is read, and one note could be one of two lengths, and the longer of the two fills the bar exactly, write the longer, in blue. Never where
#: anything else in the bar is unread, guessed or left out; never a length the note's own marks do not offer; never move a note that is read.
#: His words, 2026-10-17: *"I don't think the bar total should lengthen a note except under 1 very specific condition: if all of the other notes are
#: confident and the one note in question has 2 options - one shorter and one longer - if the longer one fills the bar then it can lengthen it. If
#: anything else is unsure it could easily start making up durations"*. STAGED INFER, `inferences.two_lengths_decline` / `_two_length_guesses`
#: (beside 2.158's lone-event rule, `collapse_narrowed_by_bar`); reason `bar_fills_with_the_longer`. Allow-list: only `1/true/yes/on` turns it on.
BAR_FILLS_WITH_THE_LONGER_ENV = "OMR_BAR_FILLS_WITH_THE_LONGER"


def bar_fills_with_the_longer_enabled() -> bool:
    import os
    return os.environ.get(BAR_FILLS_WITH_THE_LONGER_ENV, "").strip().lower() in ("1", "true", "yes", "on")


#: ROADMAP 2.597, default OFF, its own switch (judged apart). THE ONE WIDENING, his words 2026-12-09, asked "a black head with ink beside it and no
#: stem joined: quarter or eighth?": *"with no stem it could be either. Probably best to determine with measure math if everything else is sure."*
#: OURS (labelled ours, DECISIONS 2026-12-09): for that note only -- a black head the stem reader found no stem for, narrowed to exactly a quarter or
#: an eighth -- the bar may choose EITHER of the two, whichever one fills the bar exactly (never both, never neither), the note written GUESSED (blue);
#: every other note and rest of the bar read, as above. Reason `bar_settles_stemless_black_head`. Allow-list.
BAR_SETTLES_STEMLESS_BLACK_HEAD_ENV = "OMR_BAR_SETTLES_STEMLESS_BLACK_HEAD"


def bar_settles_stemless_black_head_enabled() -> bool:
    import os
    return os.environ.get(BAR_SETTLES_STEMLESS_BLACK_HEAD_ENV, "").strip().lower() in ("1", "true", "yes", "on")


#: ROADMAP 2.686 (a), LANDED ON 2026-12-27, default ON (landing run 11; Sean 2026-12-26, asked "When every other note in a bar is certain and one note is narrowed to two
#: lengths, may it take whichever length fills the bar, kept blue?": *"Whichever fills only Blue"*). THE RULE, as a musician says it: where every
#: other note and rest of the bar is read, the bar is one voice, the meter is printed, and one note's own marks leave it exactly two lengths, the
#: note takes whichever of the two fills the bar, in blue, both lengths kept. Never a third length; never where a read chord-mate stands on its
#: stem; never where a witness rests on this very note; never a dot the bar alone would add; never move a read note. Three of 2.597's guards ask
#: their real question here instead of tripping on the note's own doubt (`inferences.two_lengths_decline(either=True)`). Reason
#: `bar_fills_with_either`. Deny-list (0/false/no/off turn it off). 2.597's two switches behave exactly as before.
BAR_FILLS_WITH_EITHER_ENV = "OMR_BAR_FILLS_WITH_EITHER"


def bar_fills_with_either_enabled() -> bool:
    import os
    """`OMR_BAR_FILLS_WITH_EITHER` (ROADMAP 2.686 (a)), default ON, landed 2026-12-27 (landing run 11): ON unless set to 0, false, no or off."""
    return os.environ.get(BAR_FILLS_WITH_EITHER_ENV, "").strip().lower() not in ("0", "false", "no", "off")


#: ROADMAP 2.168, default ON (Sean 2026-10-18, DECISIONS: the bar MARKS, never moves, a decided note it disagrees with). Where
#: `reconcile_duration` (meter known, a bar holding NO narrowed note) would have moved a DECIDED note -- one unique landing, the
#: move 2.162's block now declines -- the note keeps its value and is written GUESSED (blue) carrying the bar's alternative as a
#: candidate, reason `bar_disagrees_with_decided`. EXPORT marking only: the value is the same verdict value, and the candidate is
#: never read as a decision by any stage. Needs `OMR_NARROWED_BAR_LENGTH_UNKNOWN` (the block) to mean anything. Explicit `0/false/no/off` disables.
BAR_DISAGREES_BLUE_ENV = "OMR_BAR_DISAGREES_BLUE"
BAR_DISAGREES_REASON = "bar_disagrees_with_decided"


def bar_disagrees_blue_enabled() -> bool:
    import os
    raw = os.environ.get(BAR_DISAGREES_BLUE_ENV)
    if raw is None:
        return True
    return raw.strip().lower() not in ("0", "false", "no", "off")


#: ROADMAP 2.162, default OFF (Sean 2026-10-17, DECISIONS: "a bar holding an undecided note has no known length"). Under it a
#: bar holding a NARROWED note is never summed at that note's first candidate: its length is UNKNOWN, known only as a RANGE
#: (the sum at every narrowing's shortest candidate .. at its longest). The range may CONFIRM -- a meter or a carry whose length
#: lies inside it (`rhythm._resolve_lengths`) -- and never refutes: it casts no vote against a meter, cannot outweigh a carry,
#: and the bar's arithmetic moves a DECIDED note only where the bar is over or short under EVERY candidate
#: (`reconcile_duration`). `reinstate_rest_between_staves` does not sum such a bar at all. Only `1/true/yes/on` enables it.
from .bar_length import NARROWED_BAR_LENGTH_UNKNOWN_ENV, bar_length, narrowed_bar_length_unknown  # noqa: E402,F401


def _left_the_bar(log: Log, glyph: Subject) -> Optional[Verdict]:
    """The DECIDED verdict that took this glyph out of its bar, else None."""
    reinstated = _reinstated_rest(log, glyph)
    for q in _LEAVES_THE_BAR:
        if reinstated and q == Q.NOTEHEAD_IS_NOT_A_NOTEHEAD:
            continue        # not a HEAD -- but a rest, and the bar holds it
        v = log.verdict(q, glyph)
        if v is not None and v.outcome is Outcome.DECIDED and v.value is True:
            return v
    owner = log.verdict(Q.GLYPH_OWNER, glyph)
    if owner is not None and owner.outcome is Outcome.DECIDED:
        # ⚠️ IMPORTED, NOT RESTATED: the one test EXPORT applies to drop a
        # contest's losing copy (`owned_by_another_staff`).
        from .adjudicate import is_relocated_copy
        if is_relocated_copy(glyph, owner.value):
            return owner
    # ROADMAP 2.141h fix 3 (default OFF): a DECIDED `Q.NOTEHEAD_IS_A_WHOLE_REST` on a box that is not itself a rest leaves the bar
    # for EVERY consumer, as EXPORT already refuses it (`ink_is_a_whole_rest`). Without it INFER's sum counted that ink as a note.
    if whole_rest_ink_leaves_bar_enabled():
        wr = log.verdict(Q.NOTEHEAD_IS_A_WHOLE_REST, glyph)
        if wr is not None and wr.outcome is Outcome.DECIDED and wr.value is True:
            from .export import whole_rest_ink_enabled
            dur = log.verdict(Q.DURATION, glyph)
            if whole_rest_ink_enabled() and not (dur is not None and _is_rest(dur)):
                return wr
    return None


#: How much of the smaller box the overlap must cover for two boxes to be the
#: same ink. The 30 Litolff pairs overlap at 0.93-1.0 of the smaller box.
TWIN_BOX_MIN_OVERLAP = 0.8


def _page_box(log: Log, glyph: Subject) -> Optional[Tuple[float, ...]]:
    for r in log.rows(Q.GLYPH_BOX, glyph):
        box = (r.detail or {}).get("bbox_page_px")
        if box and len(box) == 4:
            return tuple(float(x) for x in box)
    return None


def _whole_rest_ink_twin(log: Log, standing: Verdict,
                         rest: Verdict) -> Optional[Verdict]:
    """ROADMAP 2.98: the DECIDED `Q.NOTEHEAD_IS_A_WHOLE_REST` verdict that
    takes this standing, non-rest box out of the file as a second box on
    `rest`'s own ink, else None. See `size_measure_rest`."""
    if _is_rest(standing):
        return None
    wr = log.verdict(Q.NOTEHEAD_IS_A_WHOLE_REST, standing.subject)
    if wr is None or wr.outcome is not Outcome.DECIDED or wr.value is not True:
        return None
    from .export import whole_rest_ink_enabled
    if not whole_rest_ink_enabled():
        return None            # EXPORT would write it as a note: it stands
    a, b = _page_box(log, standing.subject), _page_box(log, rest.subject)
    if a is None or b is None:
        return None
    iw = min(a[2], b[2]) - max(a[0], b[0])
    ih = min(a[3], b[3]) - max(a[1], b[1])
    if iw <= 0 or ih <= 0:
        return None
    small = min((a[2] - a[0]) * (a[3] - a[1]), (b[2] - b[0]) * (b[3] - b[1]))
    if small <= 0 or iw * ih / small < TWIN_BOX_MIN_OVERLAP:
        return None
    return wr


def _size_measure_rest_also_reads(log: Log, subject: Subject,
                                  meter: Verdict) -> List[str]:
    """The removals `size_measure_rest` reads besides its cause (2.19),
    declared for `evaluate.run_over`: a bar INFER or a later pass clears of
    its last stray box has a new consequence and an unchanged meter."""
    out: List[str] = []
    for v in _standing(log, subject, Q.DURATION):
        for q in (*_LEAVES_THE_BAR, Q.GLYPH_OWNER, Q.NOTEHEAD_IS_A_WHOLE_REST):
            got = log.verdict(q, v.subject)
            if got is not None:
                out.append(got.id)
    return out


def _event_totals(log: Log, subject: Subject, notes, current) -> Optional[float]:
    """The bar's length, counting each EVENT once, or None if unknowable -- `notes` valued as `current` gives them.

    ⚠️ ROADMAP 2.162 / 2.165: a thin reading of THE one helper (`bar_length.length_of_events`), for callers that hold
    their own valuation of each note; every bar sum in this module goes through that helper. One event contributes ONE
    duration, the MODE of its members (`voicing.group_chords_in_measure`'s definition); a duration the grouping does not
    mention is still time in the bar.
    """
    from .bar_length import bar_length as _len
    valued = [_Valued(v, current[v.id]) for v in notes]
    got = _len(log, subject, valued, first_candidate=True)
    return got.value


class _Valued:
    """A standing duration seen through a caller's valuation (`current`): DECIDED at that value."""
    __slots__ = ("id", "subject", "value", "outcome", "candidates")

    def __init__(self, v: Verdict, value):
        self.id, self.subject, self.value = v.id, v.subject, value
        self.outcome, self.candidates = Outcome.DECIDED, ()


def _stem_ids_used(log: Log, v: Verdict) -> "set":
    """The `Q.STEM` observation ids THIS duration verdict actually attached
    to, read from its own `used` -- ROADMAP 2.36.

    ⚠️ `used`, NEVER `considered`/`basis`. `adjudicate_duration` reads
    `ev.rows(Q.STEM, scope=SELF_AND_ANCESTORS, subject=cell)` -- EVERY stem
    in the cell -- so `considered` (and the `basis` closure over it) holds
    every stem the cell has, the same set for every note in the bar and
    useless for telling one chord's stem from the next. `used` is narrower
    by construction (`rhythm.py`'s `Ruling.used`, filled by
    `used.extend(s.id for s in attached)` where `attached` is
    `_stem_joined`'s own overlap test between THIS head's box and the
    stem rows) -- the exact id or ids this glyph's own box touched.
    """
    out: set = set()
    for rid in v.used:
        row = log.row(rid)
        if row is not None and row.quantity == Q.STEM:
            out.add(rid)
    return out


def _chord_duration_also_reads(log: Log, subject: Subject,
                               meter: Verdict) -> List[str]:
    """Declared for `run_over`, exactly as `size_measure_rest`/
    `reconcile_duration` declare their own extra reads: every OTHER
    standing `Q.DURATION` verdict in this cell, since this rule's real
    cause -- a chord mate's own decided reading -- is not the meter this
    quantity is registered under."""
    return [v.id for v in _standing(log, subject, Q.DURATION)]


def _same_value(own: Any, stem: Any) -> bool:
    """Do a duration value and a stem value say the SAME written value?
    `written`, `dots` and `beam_levels` are the identity of a value; `beats`
    follows from them and the head's own tuplet scale."""
    if not isinstance(own, dict) or not isinstance(stem, dict):
        return False
    try:
        return (abs(float(own["written"]) - float(stem["written"])) < 1e-9
                and int(own.get("dots") or 0) == int(stem.get("dots") or 0)
                and int(own.get("beam_levels") or 0)
                == int(stem.get("beam_levels") or 0))
    except (KeyError, TypeError, ValueError):
        return False


def _stem_value_also_reads(log: Log, subject: Subject,
                           stem_value: Verdict) -> List[str]:
    """Declared for `run_over`: this rule's effect is its OWN head's standing
    duration, which it reads beside its cause; with 2.447's flag on, also the
    staff's identity verdicts that name its family."""
    own = log.verdict(Q.DURATION, subject)
    out = [own.id] if own is not None else []
    if string_note_keeps_its_length_enabled():
        from . import staff_family as _SF
        staff = subject.at(Kind.STAFF)
        if staff is not None:
            out += _SF.family_on_log(log, staff)[1]
        for key in (stem_value.detail or {}).get("members") or [] if isinstance(stem_value.detail, dict) else []:
            try:
                v = _read_duration(log, Subject.from_key(str(key)))
            except Exception:
                v = None
            if v is not None and v.id not in out:
                out.append(v.id)
    return out


#: ROADMAP 2.447 (Sean 2026-12-12 "Start it"): the flag of `_string_note_keeps_its_length`. Default ON since 2026-12-12 (Sean "Land both"); unset = ON, 0/false/no/off/empty disables.
STRING_NOTE_KEEPS_ITS_LENGTH_ENV = "OMR_STRING_NOTE_KEEPS_ITS_LENGTH"


def string_note_keeps_its_length_enabled() -> bool:
    import os
    return os.environ.get(STRING_NOTE_KEEPS_ITS_LENGTH_ENV, "1").strip().lower() not in ("0", "", "false", "no", "off")


def _string_note_keeps_its_length(log: Log, subject: Subject, own: Verdict, value: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """ROADMAP 2.447 (flag `OMR_STRING_NOTE_KEEPS_ITS_LENGTH`, default ON since 2026-12-12). THE RULE, as a musician says it: on a string staff, a note
    printed on one stem with others keeps the length its own head and its own dot show; it is not given a dot it does not have, and it is
    not made open or black against its own ink. The beams and flags hang at the stem's tip and stay the stem's.

    WHY (cause, 2026-12-12): "one stem, one value" (2.78, Sean 2026-10-09 "no exceptions", on mostly wind tiles) was scoped by Sean on
    2026-11-21 to woodwinds and brass -- "it doesn't work for strings" -- and that scope reached ADJUDICATE only behind flags that never
    landed alone (`OMR_STRING_STOPS_OWN_VALUE`, built and measured only with the page stem reader) or only for stems the ink join made (2.375).
    EXPORT already writes a string stem's heads each with its own length (`export._settle_by_stem`, ON), but this EVALUATE rule moved the
    DECIDED head first, so EXPORT never saw the disagreement: Brahms violin triple stops, two heads dotted and the lowest printed without a
    dot, were all written dotted (census 2.447, `benchmarks/decided-value-kept-2026-12/FINDINGS.md`).

    Returns the reason detail when the head keeps its value, else None (the stem's value is shared as before). NEVER on a woodwind, brass,
    percussion, other or unknown staff (one stem, one value holds there, or the family is not known -- page-facts 2026-11-21); never where the
    head and the stem differ in beams or flags; never where the head's open/black reading is not what its own ink shows (a black class read
    hollow by its ink, a blue guess -- those are misreads the stem corrects); never a whole note (no stem carries one)."""
    if not string_note_keeps_its_length_enabled() or own.outcome is not Outcome.DECIDED or not isinstance(own.value, dict):
        return None
    from .adjudicators import stem_value as _SV
    mine, stem = _SV._parts(own.value), _SV._parts(value)
    if mine is None or stem is None or mine[1] != stem[1]:
        return None                     # the beams and flags are the stem's
    if mine[0] >= _SV.WHOLE_BASE or stem[0] >= _SV.WHOLE_BASE:
        return None
    if mine[0] != stem[0]:
        # the head's own open/black reading, only where its own ink shows that fill and it is not a blue guess
        d = own.detail or {}
        hi = d.get("head_ink") if isinstance(d, dict) else None
        g = d.get("head_ink_guess") if isinstance(d, dict) else None
        if not isinstance(hi, dict) or hi.get("value") not in ("hollow", "filled"):
            return None
        if isinstance(g, dict) and g.get("marks_blue"):
            return None
        if (mine[0] >= _SV.HOLLOW_BASE_MIN) != (hi["value"] == "hollow"):
            return None
    from . import staff_family as _SF
    staff = subject.at(Kind.STAFF)
    if staff is None:
        return None
    fam, _used = _SF.family_on_log(log, staff)
    if fam.get("family") != _SF.STRINGS:
        return None
    if mine[2] < stem[2] and _dot_read_by_its_second_box(log, subject, own, stem[2]) is not None:
        return None
    return {"family": fam, "own": list(mine), "stem": list(stem)}


def _read_duration(log: Log, sub: Subject) -> Optional[Verdict]:
    """The head's duration as ADJUDICATE read it off its own marks (never a value a stem gave it on this pass)."""
    read = [v for v in log.verdicts(Q.DURATION, sub) if v.decider == "adjudicate_duration"]
    return read[-1] if read else None


def _staff_step(log: Log, sub: Subject) -> Optional[int]:
    """The line or space a head stands on (its `Q.NOTEHEAD_STAFF_POSITION` row, rounded), or None when it has none or several that differ."""
    steps = set()
    for row in log.rows(Q.NOTEHEAD_STAFF_POSITION, sub):
        try:
            steps.add(int(round(float(row.value))))
        except (TypeError, ValueError):
            continue
    return steps.pop() if len(steps) == 1 else None


def _dot_read_by_its_second_box(log: Log, subject: Subject, own: Verdict, dots: int) -> Optional[str]:
    """ROADMAP 2.447: a dot printed beside a head is that head's own dot, whichever of its boxes read it. Where the detector boxed ONE head
    twice, the stem's dot may come from the second box -- a stem-mate standing on the SAME line or space (census 2.447: Brahms 8/1/9/5/9,
    11/1/11/5/9, 16/1/9/1/14, each a printed dotted note whose first box read no dot). Returns the mate's key, so the head still takes the
    stem's dot. Matched by the line or space the two stand on, never by their boxes; never a mate at another line or space (that is another
    note of the chord, whose dot is its own)."""
    sv = log.verdict(Q.STEM_VALUE, subject)
    members = list(((sv.detail or {}).get("members") or [])) if sv is not None and isinstance(sv.detail, dict) else []
    me = _staff_step(log, subject)
    if me is None:
        return None
    for key in members:
        if key == subject.to_key():
            continue
        try:
            mate = Subject.from_key(str(key))
        except Exception:
            continue
        v = _read_duration(log, mate)
        if v is None or v.outcome is not Outcome.DECIDED or not isinstance(v.value, dict):
            continue
        if int(v.value.get("dots") or 0) < dots:
            continue
        if _staff_step(log, mate) == me:
            return mate.to_key()
    return None


def _white_guess_settled_by_the_stem(log: Log, subject: Subject, own: Verdict, stem_value: Verdict) -> bool:
    """ROADMAP 2.409 (flag `OMR_SWITCH_BOUNDARIES_KEEP_REAL_NOTES`, default ON). A head's half held only by the white inside its own oval
    (`OMR_WHITE_INSIDE_THE_HEAD`: written blue, the quarter beside it) that stands on a stem whose DECIDED value is that same half, from
    other heads on the stem read hollow plain, takes the stem's value as every head on a stem does: the guess is withdrawn, the value
    unchanged. CAUSE: the bar's two voices cannot be placed in time while one value is guessed, so the whole bar (Litolff 13/1/0/0, four
    real notes) went unread, where flag OFF wrote the head as a plain half by this very rule. NEVER a head whose other stem-mates are
    not read hollow without a guess of their own: it then keeps its guess."""
    from . import stem_group_ink as _SGI
    if not _SGI.keep_real_notes_enabled():
        return False
    g = (own.detail or {}).get("head_ink_guess") or {}
    if g.get("rule") != "white_inside_the_head":
        return False
    hollow = ((stem_value.detail or {}).get("evidence") or {}).get("hollow") or []
    for key in hollow:
        if key == str(subject.glyph if hasattr(subject, "glyph") else subject):
            continue
        try:
            other = log.verdict(Q.DURATION, Subject.from_key(key))
        except Exception:
            continue
        if other is None or other.outcome is not Outcome.DECIDED:
            continue
        if ((other.detail or {}).get("head_ink_guess") or {}).get("rule"):
            continue
        return True
    return False


@rule(consequence=Consequence.SHARE_STEM_VALUE,
      cause=Q.STEM_VALUE, effect=Q.DURATION, scope=Kind.GLYPH,
      single_pass=True,
      reads_beyond_cause=_stem_value_also_reads,
      bound="Fires on ONE notehead only where its own `Q.STEM_VALUE` is "
            "DECIDED and its standing `Q.DURATION` is DECIDED or NARROWED "
            "and does not already say the same written value. Rewrites that "
            "one duration's `beats`/`written`/`dots`/`beam_levels` to the "
            "stem's, once, and touches nothing else on the verdict. A "
            "NARROWED or ABSTAINED stem value fires nothing (EVALUATE goes "
            "silent where two answers both fit), a head whose duration "
            "ABSTAINED is not given one, a rest is never touched, and a "
            "head ADJUDICATE took out of the stem (refused, another staff's "
            "copy) has no stem value at all. Adds, deletes and re-pitches no "
            "note; the revision is single-pass because the stem value READ "
            "this head's duration and nothing is re-derived from the result.")
def share_stem_value(log: Log, subject: Subject,
                     stem_value: Verdict) -> List[Verdict]:
    """One stem, one value: every head on a stem takes the stem's value.

    ⚠️ ROADMAP 2.78, SEAN, DECISIONS 2026-10-09: *"no exceptions"*. The stem's
    value was decided in ADJUDICATE (`adjudicators/stem_value.py`) from the
    stem's own evidence -- the hollow heads, the beams at its tip, the dots --
    and a head that disagrees takes it. This is where that decision reaches the
    duration every later reader (the bar sums, INFER, EXPORT) actually reads.

    ⚠️ WHY A DECIDED OWN DURATION MAY BE OVERRIDDEN HERE AND NOT IN INFER:
    INFER may only collapse a NARROWED verdict to its own candidates; this is
    EVALUATE -- what FOLLOWS -- and the convention (one stem, one value) is
    forced, so a head that disagrees with its stem is wrong by construction. The
    evidence for WHICH value is the stem's, and its refusals to say, are
    ADJUDICATE's: this rule fires only on a DECIDED stem value.

    ⚠️ WHAT THIS DOES NOT COVER: a NARROWED stem value fires nothing here, so
    its heads keep durations that may disagree and `export._events` still takes
    a chord's duration as the mode of its heads' -- an argmax over a
    disagreement. Holding that stem out and counting it is an EXPORT change and
    is not built (see `adjudicators/stem_value.py`).
    """
    # ⚠️ THE STANDING STEM VALUE, read here rather than trusted from the
    # argument: it is the verdict the rule acts on, and `reach` finds a
    # consumer only where a body reads the quantity.
    stem_value = log.verdict(Q.STEM_VALUE, subject) or stem_value
    if stem_value.outcome is not Outcome.DECIDED:
        return []
    value = stem_value.value
    if not isinstance(value, dict):
        return []
    own = log.verdict(Q.DURATION, subject)
    if own is None or own.outcome is Outcome.ABSTAINED or _is_rest(own):
        return []
    if own.outcome is Outcome.DECIDED and _same_value(own.value, value):
        if not _white_guess_settled_by_the_stem(log, subject, own, stem_value):
            return []
    if _string_note_keeps_its_length(log, subject, own, value) is not None:
        return []       # ROADMAP 2.447: on a string staff the head keeps its own length; EXPORT `_settle_by_stem` writes the stop
    base = dict(own.value) if (own.outcome is Outcome.DECIDED
                               and isinstance(own.value, dict)) else {}
    new_value = {**base,
                 "beats": value["beats"], "written": value["written"],
                 "dots": value["dots"], "beam_levels": value["beam_levels"],
                 "head_fill": value.get("head_fill"),
                 "shared_stem": value.get("stem")}
    was = ({"outcome": "decided", "written": own.value.get("written"),
            "dots": own.value.get("dots"),
            "beam_levels": own.value.get("beam_levels")}
           if own.outcome is Outcome.DECIDED and isinstance(own.value, dict)
           else {"outcome": own.outcome.value,
                 "candidates": [c.value for c in own.candidates]})
    out = Verdict(
        id=log._next_id("vrd"), subject=subject, quantity=Q.DURATION,
        outcome=Outcome.DECIDED, value=new_value,
        decider="share_stem_value", reason="stem_value_follows",
        considered=(own.id, stem_value.id), used=(own.id, stem_value.id),
        basis=(own.id, stem_value.id),
        detail={"was": was, "stem": value.get("stem"),
                "stem_value_reason": stem_value.reason,
                **({"head_ink_guess_withdrawn": True} if own.outcome is Outcome.DECIDED and _same_value(own.value, value) else {})},
        supersedes=own.id, single_pass_revision=True)
    return [log.record(out)]


@rule(consequence=Consequence.RECONCILE_CHORD_DURATION,
      cause=Q.METER, effect=Q.DURATION, scope=Kind.CELL,
      reads_beyond_cause=_chord_duration_also_reads,
      bound="Fires on a NARROWED note only where exactly ONE other glyph in "
            "the same cell is DECIDED and its duration verdict's `used` "
            "names the exact SAME `Q.STEM` observation id (not merely an "
            "overlapping box -- the identical row `_stem_joined` attached to "
            "both heads), and only where that mate's OWN `beam_levels` is "
            "one of the narrowed note's OWN candidates -- never a value it "
            "did not already offer. Two or more decided stem-mates that "
            "disagree, or a level the narrowing does not carry, refuse "
            "rather than choose. Touches no rest (`_is_rest` excludes them --"
            " a rest carries no stem) and revises at most the glyphs this "
            "cell's narrowed notes name, one each.")
def reconcile_chord_duration(log: Log, subject: Subject,
                             meter: Verdict) -> List[Verdict]:
    """A chord's heads are struck on ONE stem, so they carry ONE duration.

    ⚠️⚠️ ROADMAP 2.36. `duration_narrowed` is EXPORT's second-largest
    refusal (Brahms ~2,559, Litolff ~902 on the 2026-09-29 acceptance
    records), and its single biggest reason is `beams_ambiguous` -- a
    stroke only POSSIBLY covers this note, so its own beam count is a
    range (`benchmarks/omr-duration-narrowed-2026-09/FINDINGS.md`). Most of
    that ambiguity is genuinely undecidable from what is filed (measured:
    the biggest single class, "no certain beam, one possible", has no
    other reader's row to connect to and would need a NEW one -- not built
    here, rule 6). But where the SAME notehead's stem also carries another
    head the record has already DECIDED, the note is not ambiguous on its
    own terms at all: the two glyphs are one note EVENT, struck together,
    and the sibling's already-settled beam count is what this note's own
    ink was always going to agree with -- this FOLLOWS from two facts
    already on the record (two `Q.DURATION` verdicts sharing one `Q.STEM`
    row), not a guess (rule 6).

    ⚠️ MEASURED, NOT ASSUMED, AND THE REACH IS MODEST: `chord_reach.py`
    against both 2026-09-29 acceptance records finds 32 of 1,149 narrowed
    Litolff notes and 37 of 3,200 narrowed Brahms notes qualify (a decided
    stem-mate whose level the narrowing already admits) -- about 2% and
    1%. This is the connection that FOLLOWS, not the biggest bucket; the
    biggest bucket needs a reader this roadmap item does not build (see
    the module docstring above and `FINDINGS.md`).

    ⚠️ NEVER GUESSES PAST ITS OWN NARROWING, same discipline as
    `reconcile_duration`'s own meter search: the mate's beam level only
    settles this note when that EXACT level is one of the narrowing's own
    candidates. A `head_fill_from_ink` narrowing (three candidates that
    all carry `beam_levels: 0`) is a case in point -- more than one of its
    own candidates would match a beam_levels-0 mate, so `len(admitted) !=
    1` and this refuses rather than picking one: the mate speaks to BEAM
    COUNT, not to notehead fill, and conflating the two would be exactly
    the guess rule 6 forbids.
    """
    notes = [v for v in _standing(log, subject, Q.DURATION) if not _is_rest(v)]
    decided = [v for v in notes if v.outcome is Outcome.DECIDED]
    narrowed = [v for v in notes if v.outcome is Outcome.NARROWED]
    if not decided or not narrowed:
        return []

    decided_stems = [(v, _stem_ids_used(log, v)) for v in decided]
    decided_stems = [(v, s) for v, s in decided_stems if s]
    if not decided_stems:
        return []

    out: List[Verdict] = []
    for n in narrowed:
        n_stems = _stem_ids_used(log, n)
        if not n_stems:
            continue
        mates = [v for v, s in decided_stems if s & n_stems]
        if len(mates) != 1:
            # zero: no decided stem-mate yet. more than one: which stem is
            # this note's own is no longer a single fact -- refuse (rule 8).
            continue
        mate = mates[0]
        mate_levels = (mate.value or {}).get("beam_levels")
        if mate_levels is None:
            continue
        admitted = [c for c in n.candidates
                   if isinstance(c.value, dict)
                   and c.value.get("beam_levels") == mate_levels]
        if len(admitted) != 1:
            continue
        option = admitted[0].value
        out.append(log.record(Verdict(
            id=log._next_id("vrd"), subject=n.subject, quantity=Q.DURATION,
            outcome=Outcome.DECIDED,
            value={**option, "reconciled_by_chord_mate": True},
            decider="reconcile_chord_duration",
            reason="chord_mate_shares_the_stem",
            considered=(n.id, mate.id), used=(n.id, mate.id),
            basis=(n.id, mate.id),
            supersedes=n.id)))
    return out


@rule(consequence=Consequence.SIZE_REINSTATED_REST,
      cause=Q.NOTEHEAD_IS_AN_EIGHTH_REST, effect=Q.DURATION, scope=Kind.GLYPH,
      bound="Fires only on a glyph whose `Q.NOTEHEAD_IS_AN_EIGHTH_REST` is "
            "DECIDED True. Writes ONE duration -- an eighth rest, 0.5 "
            "quarters, no dots, `is_rest` -- superseding the head-reading "
            "ADJUDICATE gave the same box. Reads no bar, no meter and no "
            "other glyph; adds, deletes and re-pitches nothing.")
def size_reinstated_rest(log: Log, subject: Subject,
                         verdict: Verdict) -> List[Verdict]:
    """A narrow box read as an eighth rest takes an eighth's length.

    ⚠️ THE LENGTH FOLLOWS FROM THE CLASS, NOT FROM THE BAR. An eighth rest is
    half a quarter whatever the meter, so this is EVALUATE (the answer
    follows) and it consults nothing about the bar the rest stands in -- the
    bar's sum is what the rest is then counted INTO, never what decided it
    (CLAUDE.md §2 rule 8).
    """
    if verdict.outcome is not Outcome.DECIDED or verdict.value is not True:
        return []
    prior = log.verdict(Q.DURATION, subject)
    if prior is not None and prior.decider == "size_reinstated_rest":
        return []                           # already written
    out = Verdict(
        id=log._next_id("vrd"), subject=subject, quantity=Q.DURATION,
        outcome=Outcome.DECIDED,
        value={"beats": 0.5, "written": 0.5, "dots": 0, "beam_levels": 0,
               "is_rest": True, "reinstated_rest": True},
        decider="size_reinstated_rest", reason="eighth_rest_shape",
        considered=(verdict.id,), basis=(verdict.id,),
        supersedes=prior.id if prior is not None else None)
    return [log.record(out)]


@rule(consequence=Consequence.SIZE_UNBOXED_REST,
      cause=Q.UNBOXED_INK_IS_A_REST, effect=Q.DURATION, scope=Kind.GLYPH,
      bound="Fires only on an unboxed-ink subject whose "
            "`Q.UNBOXED_INK_IS_A_REST` is DECIDED `\"eighth\"` or "
            "`\"quarter\"`. Writes ONE duration -- 0.5 or 1.0 quarters, no "
            "dots, `is_rest`. Reads no bar, no meter and no other glyph; "
            "adds, deletes and re-pitches nothing that ADJUDICATE did not "
            "already read as a rest.")
def size_unboxed_rest(log: Log, subject: Subject,
                      verdict: Verdict) -> List[Verdict]:
    """A rest read off unboxed ink takes its own value's length.

    ROADMAP 2.99. THE LENGTH FOLLOWS FROM THE CLASS, NOT FROM THE BAR (same
    posture as `size_reinstated_rest`): an eighth rest is half a quarter and a
    quarter rest a quarter whatever the meter, so this is EVALUATE and it
    consults nothing about the bar the rest stands in.
    """
    if verdict.outcome is not Outcome.DECIDED or verdict.value not in (
            "eighth", "quarter"):
        return []
    prior = log.verdict(Q.DURATION, subject)
    if prior is not None and prior.decider == "size_unboxed_rest":
        return []                           # already written
    beats = 0.5 if verdict.value == "eighth" else 1.0
    out = Verdict(
        id=log._next_id("vrd"), subject=subject, quantity=Q.DURATION,
        outcome=Outcome.DECIDED,
        value={"beats": beats, "written": beats, "dots": 0, "beam_levels": 0,
               "is_rest": True, "unboxed_rest": True,
               "rest_value": verdict.value},
        decider="size_unboxed_rest", reason=f"{verdict.value}_rest_shape",
        considered=(verdict.id,), basis=(verdict.id,),
        supersedes=prior.id if prior is not None else None)
    return [log.record(out)]


@rule(consequence=Consequence.SIZE_HEAD_INK_REST,
      cause=Q.HEAD_INK_IS_A_REST, effect=Q.DURATION, scope=Kind.GLYPH,
      bound="Fires only on a cluster-of-ink subject whose `Q.HEAD_INK_IS_A_REST` is "
            "DECIDED `\"eighth\"` or `\"quarter\"`. Writes ONE duration -- 0.5 or 1.0 "
            "quarters, no dots, `is_rest` (and `unboxed_rest`, so EXPORT's rest loop "
            "writes it). Reads no bar, no meter and no other glyph; adds, deletes and "
            "re-pitches nothing that ADJUDICATE did not already read as a rest.")
def size_head_ink_rest(log: Log, subject: Subject,
                       verdict: Verdict) -> List[Verdict]:
    """The ink a stemless head box stood on, read as a rest, takes its own value's length.

    ROADMAP 2.145. THE LENGTH FOLLOWS FROM THE CLASS, NOT FROM THE BAR (as
    `size_unboxed_rest`): an eighth rest is half a quarter whatever the meter.
    """
    if verdict.outcome is not Outcome.DECIDED or verdict.value not in (
            "eighth", "quarter"):
        return []
    prior = log.verdict(Q.DURATION, subject)
    if prior is not None and prior.decider == "size_head_ink_rest":
        return []                           # already written
    beats = 0.5 if verdict.value == "eighth" else 1.0
    out = Verdict(
        id=log._next_id("vrd"), subject=subject, quantity=Q.DURATION,
        outcome=Outcome.DECIDED,
        value={"beats": beats, "written": beats, "dots": 0, "beam_levels": 0,
               "is_rest": True, "unboxed_rest": True, "head_ink_rest": True,
               "rest_value": verdict.value},
        decider="size_head_ink_rest", reason=f"{verdict.value}_rest_shape",
        considered=(verdict.id,), basis=(verdict.id,),
        supersedes=prior.id if prior is not None else None)
    return [log.record(out)]


# ─────────────────────────────────────────────────────────────────────────────
# ROADMAP 2.80: a bar short by a MISSED REST looks exactly like a note one beam
# too short.
# ─────────────────────────────────────────────────────────────────────────────

#: A piece narrower than this (staff spaces) is a stem or a barline crumb --
#: never a head, a rest or a flag half (an eighth rest's thinnest half
#: measures 0.62; a stem 0.1-0.2).
INK_PIECE_THIN_SPACES = 0.3
#: A piece with at least this share of its box inside the standing glyphs'
#: boxes is explained by them.
INK_PIECE_EXPLAINED_SHARE = 0.5
#: A glyph box wider than this (staff spaces) is a staff, a slur's rectangle
#: or a hairpin -- mostly paper, so no account of the ink inside it (the same
#: rule `gather._explaining_detections` applies, restated as a bound only).
INK_EXPLAINER_MAX_WIDTH_SPACES = 8.0
#: A piece at least this tall and no wider than the next constant is a
#: barline (a staff is 4 spaces; no rest or head is taller than 3.1) -- the
#: cell is cut at its barlines and a scan leaves 0.5-wide remnants of them.
INK_PIECE_TALL_SPACES = 4.5
INK_PIECE_TALL_THIN_SPACES = 0.8
#: A piece whose BOX is larger than this (staff spaces squared) is a merge of
#: several marks, not a rest: the largest rest piece measured is 1.25 x 2.4 =
#: 3.0 (a quarter rest); the smallest merge worth the name is a head plus its
#: stem, 1.3 x 3 = 3.9.
INK_PIECE_MERGED_MIN_BOX_SP2 = 3.5

#: The three answers of `_missed_rest_witness`.
WITNESS_CLEAR = "clear"            # read, and nothing is left unexplained
WITNESS_UNEXPLAINED = "unexplained"  # read, and ink is left that no glyph owns
WITNESS_UNREAD = "unread"          # no ink reading for this bar (rule 8)


def _missed_rest_witness(log: Log, subject: Subject, *, pieces_out=None):
    """Is there ink in this bar that no STANDING glyph explains?

    Returns `(answer, n_unexplained)`. A bar short by an eighth is short
    either because a note's beam was over-read or because a REST was never
    boxed; the first is a re-reading, the second is ink the detector missed
    -- and ink the detector missed is still ON THE PAGE. So the test is
    positive evidence in both directions: every staff-sized piece of ink in
    the bar (`Q.CELL_INK_PIECES`, GATHER) minus what the glyph boxes that
    still stand account for. Nothing left = the rest explanation is refuted
    and the re-reading is the only one standing; anything left = a mark was
    missed and the bar's shortfall is no longer evidence about a note.

    ⚠️ WHAT EXPLAINS INK is every glyph box in the cell except one a DECIDED
    verdict says is not what the detector called it (`not_a_notehead`,
    `not_a_rest` -- a duplicate rest box is explained by the box it
    duplicates). A losing copy of a cross-staff contest DOES explain: that
    ink is real and another staff's. A box DECIDED a whole rest explains.
    ⚠️ "UNREAD" IS NOT "CLEAR" (rule 8): no pieces row, or one with no
    staff unit, answers `unread`. `pieces_out`, if a list, receives the
    unexplained pieces' boxes (for a crop; nothing decides on it).
    """
    cell = subject.at(Kind.CELL)
    rows = log.rows(Q.CELL_INK_PIECES, cell)
    if not rows:
        return WITNESS_UNREAD, None
    detail = rows[-1].detail or {}
    pieces = detail.get("pieces")
    space = detail.get("staff_space_page_px")
    if pieces is None or not space:
        return WITNESS_UNREAD, None
    boxes, centres = [], []
    for r in log.rows(Q.GLYPH_BOX, cell, scope=Scope.SELF_AND_DESCENDANTS):
        box = (r.detail or {}).get("bbox_page_px")
        if not box or len(box) != 4:
            continue
        gone = any(
            (v := log.verdict(q, r.subject)) is not None
            and v.outcome is Outcome.DECIDED and v.value is True
            for q in _LEAVES_THE_BAR)
        whole = log.verdict(Q.NOTEHEAD_IS_A_WHOLE_REST, r.subject)
        is_whole = ((whole is not None and whole.outcome is Outcome.DECIDED
                     and whole.value is True)
                    or _reinstated_rest(log, r.subject))   # ROADMAP 2.80b
        if gone and not is_whole:
            continue          # decided: not what the detector called it
        b = tuple(float(v) for v in box)
        if (b[2] - b[0]) / float(space) > INK_EXPLAINER_MAX_WIDTH_SPACES:
            continue
        boxes.append(b)
        centres.append(((b[0] + b[2]) / 2.0, (b[1] + b[3]) / 2.0))
    # A WORD the direction reader read ("pizz.") is ink somebody named.
    for r in log.rows(Q.DIRECTION_WORD, cell, scope=Scope.SELF_AND_DESCENDANTS):
        box = (r.detail or {}).get("bbox_page_px")
        if box and len(box) == 4:
            boxes.append(tuple(float(v) for v in box))

    import numpy as np
    left = 0
    for (x0, y0, x1, y1, _area) in pieces:
        if (x1 - x0) / float(space) <= INK_PIECE_THIN_SPACES:
            continue                      # a stem or a barline crumb
        if (y1 - y0) / float(space) >= INK_PIECE_TALL_SPACES \
                and (x1 - x0) / float(space) <= INK_PIECE_TALL_THIN_SPACES:
            continue                      # a barline remnant at the cell edge
        w, h = int(np.ceil(x1 - x0)), int(np.ceil(y1 - y0))
        if w <= 0 or h <= 0:
            continue
        mask = np.zeros((h, w), dtype=bool)
        for (bx0, by0, bx1, by1) in boxes:
            ix0, iy0 = max(x0, bx0), max(y0, by0)
            ix1, iy1 = min(x1, bx1), min(y1, by1)
            if ix1 <= ix0 or iy1 <= iy0:
                continue
            mask[int(iy0 - y0):int(np.ceil(iy1 - y0)),
                 int(ix0 - x0):int(np.ceil(ix1 - x0))] = True
        if float(mask.mean()) >= INK_PIECE_EXPLAINED_SHARE:
            continue
        # A MERGED piece (a beamed group, a head with its stem and flag) is
        # bigger than any rest, and one standing glyph's centre inside it
        # explains it; a REST-SIZED piece must be covered by its own box.
        if (x1 - x0) / float(space) * (y1 - y0) / float(space) \
                > INK_PIECE_MERGED_MIN_BOX_SP2 and any(
                    x0 <= cx <= x1 and y0 <= cy <= y1 for cx, cy in centres):
            continue
        left += 1
        if pieces_out is not None:
            pieces_out.append([x0, y0, x1, y1])
    return (WITNESS_UNEXPLAINED if left else WITNESS_CLEAR), left


@rule(consequence=Consequence.RECONCILE_DURATION,
      cause=Q.METER, effect=Q.DURATION, scope=Kind.CELL,
      bound="Searches only the levels a note ADMITS -- its own narrowed "
            "candidates, or +/-1 for a note that decided. Changes at most ONE "
            "EVENT (a note, or a chord whose every head is narrowed -- they "
            "change together, one stem one value, 2.97). The corrected bar must land "
            "EXACTLY on the meter. The "
            "answer must be UNIQUE. Never adds, deletes or re-pitches a note. "
            "Tuplet members are excluded -- re-deriving a level would "
            "silently drop the ratio. Sums only what is still IN the bar "
            "(a DECIDED not-a-notehead, not-a-rest or another-staff verdict "
            "sets a box aside), and a narrowed note's every candidate is a "
            "re-reading.",
      # ⚠️ 2.22: the removals it reads besides its cause, declared exactly as
      # `size_measure_rest` declares the same ones (the same helper).
      reads_beyond_cause=lambda log, subject, meter:
          _size_measure_rest_also_reads(log, subject, meter),
      # ⚠️⚠️ THE PIPELINE'S ONE SANCTIONED LOOP, DECLARED. Since the meter
      # carry is corroborated by the bars, the meter now DEPENDS ON the very
      # durations this rule revises -- and the fixpoint guard refuses that by
      # default, correctly, because it cannot see that the loop terminates.
      # This one does: `duration_v1 -> meter -> duration_v2` is a straight
      # line unrolled, run once and stopped, which is the rule `transcribe`
      # has always stated as "vote once, repair once". The BOUND above is what
      # makes it safe -- at most one note, an exact landing, a unique answer,
      # so it cannot iterate even in principle. Sean's call, 2026-09-09, after
      # the guard escalated it exactly as its message says to.
      single_pass=True)
def reconcile_duration(log: Log, subject: Subject, meter: Verdict) -> List[Verdict]:
    """The meter settles, so a bar that does not fit it is re-read -- ONCE.

    ⚠️ THIS IS THE ONLY LOOP IN THE PIPELINE AND THE BOUND REPLACES A FIXPOINT.
    Durations vote the meter; the meter then re-reads the durations. The
    existing pipeline breaks it by ORDERING -- vote once, repair once -- and
    the bound stops the repair laundering a guess.

    ⚠️⚠️ SINCE CANDIDATE SETS IT SEARCHES WHAT THE NOTE ADMITS, NOT ARITHMETIC.
    A NARROWED duration already says *"two levels, possibly three"*, so the
    meter is choosing among readings the beams actually support rather than
    among numbers one step away. That is a strictly better bound: a +/-1 that
    the strokes do not support is no longer reachable, and the uniqueness test
    now runs over REAL alternatives.

    ⚠️ AND IT STILL REFUSES WHEN THE ANSWER IS NOT UNIQUE. That is
    "certain about the GROUP, silent about the MEMBER" implemented: a failed
    bar sum implicates the meter, every duration, a spurious note, a missing
    one and a mis-owned glyph, so where more than one re-reading lands the bar
    exactly, NOTHING changes and the warning stands. It must never condemn the
    cheapest member.
    """
    # ⚠️ ROADMAP 2.79: the meter in force at THIS bar (`_bar_beats_at`), not
    # the opening segment of the system's verdict. In a 6/8 bar of a system
    # that opens in 9/8 this rule was trying to land the bar on 4.5 beats.
    expected = _bar_beats_at(meter, subject)
    if expected is None:
        return []
    confirm_only = bar_sum_confirm_only()

    # ⚠️⚠️ ROADMAP 2.22: "THE BAR" MEANS WHAT IS STILL IN IT -- 2.19's fault,
    # found again in the second EVALUATE rule that sums a cell. `_standing`
    # returns a duration for every box the cell was cut with, including boxes
    # a DECIDED verdict already took OUT of the bar (not a notehead, not a
    # rest, a contest's losing copy). EXPORT writes none of them, so summing
    # them measured a bar nobody will write: on Litolff 1/i (whole movement)
    # 48 held bars had exactly one landing once they were set aside, and
    # none before. `_left_the_bar` is `size_measure_rest`'s own helper, and
    # only a DECIDED removal counts (rule 8).
    notes, set_aside, cleared_by = [], [], []
    for v in _standing(log, subject, Q.DURATION):
        if v.outcome not in (Outcome.DECIDED, Outcome.NARROWED):
            continue
        why = _left_the_bar(log, v.subject)
        if why is None:
            notes.append(v)
        else:
            set_aside.append(v.subject.to_key())
            cleared_by.append(why.id)
    if not notes:
        return []
    # ⚠️ ROADMAP 2.154 (`OMR_BAR_SUM_CONFIRM_ONLY`). Arm a (`narrowed`): a bar holding a NARROWED note has no known sum --
    # the total below would take that note's best candidate, so any landing (on it or on a decided neighbour) would be the
    # bar choosing its candidate. Refuse; the note stays narrowed. Arm b (`all`): a DECIDED value is never moved either, so
    # a bar with no narrowing has nothing left to land. BOTH arms keep one case (Sean 2026-10-16, "it can confirm"): where
    # every narrowed note of the bar is a bare stem, the bar may land one of them on its UNBEAMED value. 2.319: that case was the
    # bar-crop beam reader's `beam_discounted_uncertain`, retired with the reader; no narrowing is a bare stem now, so the bar lands none.
    narrowed_here = [n for n in notes if n.outcome is Outcome.NARROWED]
    if confirm_only:
        if narrowed_here:
            # ROADMAP 2.162 (Sean 2026-10-17, "Spilt it"): under `OMR_NARROWED_BAR_LENGTH_UNKNOWN` too, a bar holding
            # a narrowing gets NO move -- its length is only a range (`bar_length`), which may confirm a meter and
            # never refutes a reading. The range-gated move was built and refused on Sean's tiles (2 of 7 right).
            return []
        elif confirm_only == "all":
            return []
    elif narrowed_here and narrowed_bar_length_unknown():
        return []          # 2.162 with 2.154 off: a bar holding a narrowing has no known length, so it moves nothing

    # A narrowed note contributes its BEST-SUPPORTED reading to the running
    # total. ⚠️ That is NOT what the exporter does with it (2.22): EXPORT
    # refuses to argmax a narrowing (`duration_narrowed`), so a bar that
    # "already fits" only through a narrowed note's best candidate is a bar
    # EXPORT writes without that note and then holds out. See the landing
    # loop below.
    def _current(v: Verdict):
        if v.outcome is Outcome.DECIDED:
            return v.value
        return v.candidates[0].value if v.candidates else None

    current = {v.id: _current(v) for v in notes}
    if any(c is None for c in current.values()):
        return []

    # ⚠️ A BAR IS SUMMED OVER EVENTS, NOT OVER NOTEHEADS. A chord's members
    # sound together and advance time ONCE, so summing each of them was a
    # double-count -- and it was silent, because an inflated total simply
    # never equals the meter and this rule then does nothing. Measured on
    # Beethoven 5 / Litolff p.17: 38.2% of bars hold a chord, and ungrouped
    # the bars landing exactly on the printed meter fell 18 -> 13. The
    # inflation is not a constant to subtract either: 13 distinct values from
    # 0.125 to 6.0 quarter-lengths.
    #
    # ⚠️ NO EVENT VERDICT MEANS NO REPAIR, rather than a fall back to the old
    # per-notehead sum. A bar whose grouping is unknown is a bar whose sum is
    # unknown, and repairing against a total that may be inflated is exactly
    # the laundered guess `bound` exists to prevent.
    # ⚠️ ROADMAP 2.162 / 2.165: THE one helper. Here every narrowing left in the bar is either 2.154's bare stem (whose
    # confirm the 2.162 brief keeps as it was: the total at the stem's first candidate, every landing re-tested below) or,
    # with 2.154 off and 2.162 off, the pre-2.162 reading -- so the total is asked at the first candidate explicitly.
    grouped = bar_length(log, subject, notes, first_candidate=True)
    if grouped.unknown:
        return []
    total = grouped.value
    fits = abs(total - expected) < 1e-6
    if fits and not any(n.outcome is Outcome.NARROWED and not _is_rest(n)
                        for n in notes):
        return []                       # the bar already fits, all DECIDED

    # ⚠️⚠️ ROADMAP 2.22: A NARROWED NOTE HAS NO READING OF ITS OWN, SO EVERY
    # CANDIDATE IS A RE-READING -- INCLUDING THE ONE THE TOTAL USED. The old
    # loop skipped the candidate sharing the current `beam_levels`, which is
    # right for a DECIDED note (its own reading is not a repair) and wrong
    # for a narrowed one: where the bar fits ONLY through that candidate, the
    # meter has already chosen it, and the rule returned "already fits" and
    # left the note NARROWED -- which EXPORT then refused, holding the bar
    # (Litolff 1/i: 36 held bars whose only unwritten head is one narrowed
    # note the meter settles). The bound is unchanged: one note, an exact
    # landing, a UNIQUE answer -- two narrowed notes that both fit at their
    # best candidate are two landings and the rule refuses.
    # ⚠️⚠️ ROADMAP 2.97: THE UNIT OF A LANDING IS AN EVENT, NOT A NOTEHEAD. A
    # chord whose every head is NARROWED is one stem and one value (2.78), so
    # its heads change TOGETHER. Searched per head, the two heads of one
    # chord were two landings of the same arithmetic and the rule refused on
    # "not unique" -- Litolff 25 / Brahms 175 held bars whose only unwritten
    # heads were one narrowed chord. A chord is one unit only when EVERY head
    # of the event is narrowed and not a rest (a mixed event stays per-head,
    # exactly as before) and the option is a length every head admits.
    chord_units = _narrowed_chords(log, subject, notes)
    if chord_units and (not _bar_heads_are_clean(log, subject, notes)
                        or _bar_has_tuplet(log, subject, notes)):
        chord_units = []        # 2.97: not this staff's own heads
    in_chord = {m.id for ms in chord_units for m in ms}
    landings = []
    shadow_landings = []
    for ms in chord_units:
        if any(float(current[m.id].get("beats") or 0.0)
               != float(current[m.id].get("written") or -1.0) for m in ms):
            continue                    # a tuplet member (see below)
        now_b = Counter(float(current[m.id].get("beats") or 0.0)
                        for m in ms).most_common(1)[0][0]
        for new_b, opts in _common_options(ms):
            moved = total - now_b + new_b
            if abs(moved - expected) < 1e-6:
                landings.append((ms, opts, now_b, new_b))
    for note in notes:
        if note.id in in_chord:
            continue
        # ⚠️ A REST IS NOT RE-READ HERE, and the case is concrete rather than
        # tidy. `_admitted` offers a DECIDED event its own level +/-1, so a
        # lone 4.0 whole rest in a 2/4 bar would "land exactly" at 2.0 and be
        # UNIQUE -- the right number by the wrong reasoning, reported as a
        # HALF rest with `<type>half</type>` where the engraving prints a
        # measure rest with no type at all. A rest carries no beam to re-read;
        # the bar-length convention is `size_measure_rest`'s, and it has
        # already run.
        if _is_rest(note):
            continue
        now = current[note.id]
        # ⚠️ A tuplet member's `beats` is already scaled by the ratio, so
        # re-deriving a level would silently drop it.
        if float(now.get("beats") or 0.0) != float(now.get("written") or -1.0):
            continue
        if narrowed_bar_length_unknown() and note.outcome is Outcome.DECIDED:
            # 2.162 (Sean 2026-10-18 "2. Block"; CLAUDE section 4): the bar never moves a DECIDED note. 2.168: but where the bar
            # holds no narrowed note, ask what the old rule WOULD have moved, so that note can be marked (value unchanged).
            from . import one_note as _one
            if not ((bar_disagrees_blue_enabled() or _one.enabled()) and not narrowed_here):
                continue
            shadow = True
        else:
            shadow = False
        for option in _admitted(note):
            if note.outcome is Outcome.DECIDED \
                    and option.get("beam_levels") == now.get("beam_levels"):
                continue
            moved = total - float(now.get("beats") or 0.0) \
                + float(option.get("beats") or 0.0)
            if abs(moved - expected) < 1e-6:
                (shadow_landings if shadow else landings).append(
                    ([note], [option], float(now.get("beats") or 0.0), float(option.get("beats") or 0.0)))

    if shadow_landings and not landings:
        # 2.168: the old rule's answer is only counted when it is the ONLY landing (its own uniqueness test), and a
        # lengthening still needs the missed-rest witness clear -- exactly the moves 2.162 declines, nothing more.
        if len(shadow_landings) == 1:
            members, options, was_b, new_b = shadow_landings[0]
            if new_b > was_b + 1e-9 and _missed_rest_witness(log, subject)[0] != WITNESS_CLEAR:
                return []
            note, option = members[0], options[0]
            if note.reason == BAR_DISAGREES_REASON and not _one.enabled():
                return []                # already marked (the bounded second EVALUATE pass revisits cells)
            kept ={k: v for k, v in note.value.items() if k != "reconciled"}
            alt = {**option}
            refused = None
            if _one.enabled():
                # ROADMAP 2.165: the ONE-NOTE CORRECTION. Every gate (one_note.refusal) or the note keeps its value and is
                # only marked (2.168) -- the refusal is recorded on the mark, so a near miss says which gate it missed.
                refused = _one.refusal(
                    log, subject, meter, notes, note, option, set_aside=sorted({getattr(log.row(i), 'quantity', '?') for i in cleared_by} - {Q.GLYPH_OWNER, Q.NOTEHEAD_IS_A_WHOLE_REST}),
                    bar_known=grouped.known,
                    ink_clear=_missed_rest_witness(log, subject)[0] == WITNESS_CLEAR,
                    heads_clean=_bar_heads_are_clean(log, subject, notes, ledger_owner_aware=True),   # CLAUDE section 5: the ledger lines name the owner
                    tuplet=_bar_has_tuplet(log, subject, notes))
                if refused is None:
                    return [log.record(Verdict(
                        id=log._next_id("vrd"), subject=note.subject, quantity=Q.DURATION,
                        outcome=Outcome.DECIDED, value={**alt, "reconciled": True},
                        candidates=(Candidate(alt, 0.0), Candidate(kept, 0.0)),
                        decider="reconcile_duration", reason=_one.CORRECTS_REASON,
                        considered=(note.id, meter.id, *cleared_by), basis=(note.id, meter.id, *cleared_by),
                        detail={"bar_expected_beats": expected, "bar_total_beats": total,
                                "kept_beats": was_b, "corrected_to_beats": new_b, "set_aside": set_aside,
                                "mode": _one.mode()},
                        supersedes=note.id, single_pass_revision=True))]
            if not bar_disagrees_blue_enabled() or note.reason == BAR_DISAGREES_REASON:
                return []                # not marking, or already marked and still refused
            return [log.record(Verdict(
                id=log._next_id("vrd"), subject=note.subject, quantity=Q.DURATION,
                outcome=Outcome.DECIDED, value=kept,
                candidates=(Candidate(kept, 0.0), Candidate(alt, 0.0)),
                decider="reconcile_duration", reason=BAR_DISAGREES_REASON,
                considered=(note.id, meter.id, *cleared_by), basis=(note.id, meter.id, *cleared_by),
                detail={"bar_expected_beats": expected, "bar_total_beats": total,
                        "kept_beats": was_b, "bar_alternative_beats": new_b, "set_aside": set_aside,
                        **({"one_note_refusal": refused} if refused else {})},
                supersedes=note.id, single_pass_revision=True))]
        return []

    if len(landings) != 1:
        # ⚠️ Zero: no admitted reading of any single event explains the bar, so
        # the fault is elsewhere in the group. More than one: the evidence does
        # not distinguish them. BOTH refuse, and the bar keeps its warning.
        return []

    members, options, was_b, new_b = landings[0]
    detail = {}
    # ⚠️⚠️ ROADMAP 2.80: A LENGTHENING IS NOT FORCED WHILE A MISSED REST WOULD
    # FILL THE SAME GAP. A bar short by an eighth is explained equally by a
    # note one beam too short and by an eighth rest the detector never boxed
    # (Brahms Contrabass bar 13: the second of two eighth rests was boxed as
    # a narrow notehead and refused, and this rule stretched the eighth note
    # to a quarter -- a bar that adds up to the WRONG music, which the
    # bar-sum control cannot see). The re-reading stands only where the bar
    # holds no ink that no standing glyph explains. A SHORTENING needs no such
    # witness: a missed rest cannot make a bar too long.
    if new_b > was_b + 1e-9:
        answer, left = _missed_rest_witness(log, subject)
        if answer != WITNESS_CLEAR:
            return []
        detail["missed_rest_refuted_by_ink"] = True
    if set_aside:
        detail["set_aside"] = set_aside
    if fits:
        detail["bar_fit_only_through_this_narrowing"] = True
    if len(members) > 1:
        detail["chord_of"] = len(members)
    # ⚠️ ROADMAP 2.97: NO "SETTLE THE NARROWED HEADS BESIDE A LANDING ON A
    # DECIDED NOTE". It was built (joint search: narrowed events x one decided
    # re-reading) and REFUSED on Sean's blind tiles -- singles 1-4 all wrong,
    # every one a bare stem settled to an eighth that prints a quarter
    # (out/print/2.97-review, answers.json). The decided neighbour's re-read
    # is the old rule's; the narrowed head beside it stays narrowed.
    verdicts: List[Verdict] = []
    for note, option in zip(members, options):
        verdicts.append(log.record(Verdict(
            id=log._next_id("vrd"), subject=note.subject, quantity=Q.DURATION,
            outcome=Outcome.DECIDED,
            value={**option, "reconciled": True},
            decider="reconcile_duration", reason="meter_reconciliation",
            considered=(note.id, meter.id, *cleared_by),
            basis=(note.id, meter.id, *cleared_by),
            detail={**detail, **({"eighth_evidence": list(_eighth_evidence(note))}
                                 if int(option.get("beam_levels") or 0) > 0
                                 and note.outcome is Outcome.NARROWED else {})},
            supersedes=note.id,
            # ⚠️ MUST MATCH THIS RULE'S OWN `single_pass=` DECLARATION, and
            # `test_the_single_pass_flag_matches_its_rule` asserts that it
            # does -- a verdict claiming the exemption its rule does not
            # declare would be the guard disabled by a typo.
            single_pass_revision=True)))
    return verdicts


#: How far (staff spaces) beyond its outer line a head may stand and still be
#: read as THIS staff's own without ledger evidence.
CLEAN_HEAD_OFF_STAFF_SPACES = 1.6
#: Two boxes over the same ink: IoU above this.
CLEAN_HEAD_DUPLICATE_IOU = 0.3


def _box_iou(a, b) -> float:
    x0, y0 = max(a[0], b[0]), max(a[1], b[1])
    x1, y1 = min(a[2], b[2]), min(a[3], b[3])
    i = max(0.0, x1 - x0) * max(0.0, y1 - y0)
    u = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - i
    return i / u if u else 0.0


def _bar_has_tuplet(log: Log, subject: Subject, notes=(), markers: bool = True) -> bool:
    """Does this bar carry TUPLET evidence -- a gathered `Q.TUPLET_MARKER` (digit
    or bracket) anywhere in the cell, or a duration that already carries a
    ratio? ROADMAP 2.97 / 2.101: in a 3-quarter triplet the bar's arithmetic
    settles a quarter as an eighth (the sum is right, the notes are in a
    ratio), so every bar-sum settlement of a narrowed note abstains here.
    TODO: replace by 2.102's shared `bar_has_tuplet` when it lands."""
    cell = subject.at(Kind.CELL)
    # `markers=False` (2.319 r2, the 2.97 bar rule): the notes only; that rule reads the markers through `inferences.bar_has_tuplet`
    if markers and log.rows(Q.TUPLET_MARKER, cell, scope=Scope.SELF_AND_DESCENDANTS):
        return True
    for v in notes:
        vals = [v.value] if isinstance(v.value, dict) else \
            [c.value for c in (v.candidates or ()) if isinstance(c.value, dict)]
        if any(x.get("tuplet") or x.get("ratio") for x in vals):
            return True
    return False


def _bar_heads_are_clean(log: Log, subject: Subject, notes,
                         ledger_owner_aware: bool = False) -> bool:
    """Is every kept notehead of this bar ONE head on THIS staff's own lines?
    ROADMAP 2.97, found on the blind tiles: a bar summed from a head boxed
    twice, from a head another staff also boxed, or from a head standing
    above the staff (a neighbour's note) is a bar of the wrong music, and an
    exact landing through it is a confident wrong answer. False -- never
    "True by default" (rule 8) -- if any head fails; True where nothing is
    wrong OR where there is no geometry to ask (then nothing is claimed
    either way, and the other conditions stand).

    ROADMAP 2.136 W2 (`ledger_owner_aware`, passed only by INFER's bar rule behind
    `OMR_INFER_LEDGER_OWNER_HEADS`, default OFF): a head beyond the staff whose
    `Q.GLYPH_OWNER` is DECIDED and names THIS staff is this staff's own (the ledger
    lines name the owner, CLAUDE.md section 5). Only the off-staff clause stands
    down for it; the duplicate-box and another-staff-same-ink clauses are untouched,
    and an abstained, narrowed or other-staff owner still fails it."""
    cell = subject.at(Kind.CELL)
    own_staff = subject.at(Kind.STAFF).to_key()
    boxes = []
    for v in notes:
        if _is_rest(v):
            continue
        r = log.rows(Q.GLYPH_BOX, v.subject)
        b = (r[-1].detail or {}).get("bbox_page_px") if r else None
        if b and len(b) == 4:
            boxes.append((v.subject, [float(x) for x in b]))
    lines = log.rows(Q.STAFF_LINES, subject.at(Kind.STAFF))
    ln = lines[-1].value if lines else None
    for i, (s_, b) in enumerate(boxes):
        for t_, c in boxes[i + 1:]:
            if _box_iou(b, c) > CLEAN_HEAD_DUPLICATE_IOU:
                return False            # one head boxed twice
        if ln and len(ln) == 5:
            sp = (ln[-1] - ln[0]) / 4.0
            cy = (b[1] + b[3]) / 2.0
            if sp > 0 and (cy < ln[0] - CLEAN_HEAD_OFF_STAFF_SPACES * sp
                           or cy > ln[-1] + CLEAN_HEAD_OFF_STAFF_SPACES * sp):
                own = log.verdict(Q.GLYPH_OWNER, s_) if ledger_owner_aware else None
                if not (own is not None and own.outcome is Outcome.DECIDED
                        and str(own.value) == own_staff):
                    return False        # not on this staff's own lines
    if boxes:
        for r in log.rows(Q.GLYPH_BOX, subject.at(Kind.SYSTEM),
                          scope=Scope.SELF_AND_DESCENDANTS):
            if r.subject.staff == subject.staff:
                continue
            ob = (r.detail or {}).get("bbox_page_px")
            if not ob or len(ob) != 4 or _left_the_bar(log, r.subject) is not None:
                continue
            ob = [float(x) for x in ob]
            if any(_box_iou(b, ob) > CLEAN_HEAD_DUPLICATE_IOU
                   for _s, b in boxes):
                return False            # another staff boxed the same ink
    return True


def _narrowed_chords(log: Log, subject: Subject, notes) -> List[List[Verdict]]:
    """The events of this bar that are a CHORD of two or more heads, every one
    of them a NARROWED note (not a rest). ROADMAP 2.97. A mixed event is not
    returned: its decided heads already carry a value the narrowed ones would
    have to agree with, which is `chord_value_undecided`'s question (2.89)."""
    grouping = log.verdict(Q.EVENT, subject)
    if grouping is None or grouping.outcome is not Outcome.DECIDED:
        return []
    by_glyph = {v.subject.glyph: v for v in notes}
    out = []
    for event in (grouping.value or {}).get("events", ()):
        ms = [by_glyph[g] for g in event.get("glyphs", ()) if g in by_glyph]
        if len(ms) >= 2 and all(m.outcome is Outcome.NARROWED
                                and not _is_rest(m) for m in ms) \
                and _on_one_stem(log, ms):
            out.append(ms)
    return out


def _on_one_stem(log: Log, ms: Sequence[Verdict]) -> bool:
    """Do ALL these heads stand on ONE decided stem (`Q.HEAD_STEM`)? A "chord"
    the grouping built from x alone may be two voices (Sean's hand-truth page,
    Brahms pdf 0, cell 0/0/6/2: one grouped event whose heads print a dotted
    quarter and a quarter -- settling it as one value wrote one of them wrong).
    One stem is the thing that makes the heads ONE value (2.78); no decided
    stem, or two, and they change nothing together (rule 8). ROADMAP 2.97."""
    ids = set()
    for m in ms:
        h = log.verdict(Q.HEAD_STEM, m.subject)
        if h is None or h.outcome is not Outcome.DECIDED or not h.value:
            return False
        ids.add(str(h.value))
    return len(ids) == 1


def _common_options(ms: Sequence[Verdict]):
    """`[(beats, [one admitted value per head])]` for every length ALL heads of
    a chord admit, each head taking its OWN candidate of that length. A head
    with two candidates of one length (two different values, one duration)
    drops that length: choosing between them is not the bar's to do."""
    per_head = []
    for m in ms:
        by_beats: dict = {}
        for o in _admitted(m):
            key = round(float(o.get("beats") or 0.0), 9)
            by_beats.setdefault(key, []).append(o)
        per_head.append({k: v[0] for k, v in by_beats.items() if len(v) == 1})
    common = set(per_head[0]).intersection(*[set(p) for p in per_head[1:]])
    return [(b, [p[b] for p in per_head]) for b in sorted(common)]


#: What on a narrowed duration's own detail counts as POSITIVE evidence, off
#: the ink and not off the bar, that the stem carries a flag or beam. A refused
#: stroke (`beams_not_by_ink`, e.g. `too_thin`) is NOT on this list: it was
#: measured on Sean's blind tiles 2026-10-12 -- 4 of 4 singles had one or two
#: such strokes, and all four were quarters. Floor not met; revisit with more tiles.
def _eighth_evidence(note: Verdict) -> Tuple[str, ...]:
    d = note.detail or {}
    out = []
    if (d.get("flag_levels") or 0) > 0 or (d.get("flags_attached") or 0) > 0             or note.reason in ("flags_disagree", "hooks_counted",
                                       "flag_ink_unread", "flag_seen_not_counted"):     # the last: ROADMAP 2.714
        out.append("flag_read_on_stem")
    if d.get("beam_strokes"):          # 2.319: the one beam count's beam ink at the stem (was the bar-crop reader's join)
        out.append("beam_joined_to_stem")
    if (d.get("levels_certain") or 0) > 0:
        out.append("beam_levels_certain")
    if (d.get("levels_possible") or 0) > 0:
        out.append("beam_levels_possible")
    return tuple(out)


def _shortens_without_evidence(note: Verdict, value: Any) -> bool:
    """SEAN'S RULE (2026-10-12, CLAUDE.md §10): *"only when we see evidence of
    an eigth shoulf it be called that"*, refined: the bar's sum may CONFIRM a
    candidate that carries positive evidence of its own, never SUPPLY one that
    has none. A candidate with beam levels is an eighth or shorter; without
    `_eighth_evidence` on the narrowing it is not available to a bar-sum
    settlement (ROADMAP 2.97: 4 of 4 bare quarters made eighths)."""
    try:
        levels = int((value or {}).get("beam_levels") or 0)
    except (TypeError, ValueError):
        return False
    return levels > 0 and not _eighth_evidence(note)


def _admitted(note: Verdict) -> List[dict]:
    """The readings this note allows.

    ⚠️ A NARROWED note offers exactly its candidates -- readings the BEAMS
    support. A DECIDED note keeps the old arithmetic +/-1, because a note whose
    strokes were unambiguous can still have had a stroke missed entirely, and
    that is the case the original bound was built for.
    """
    if note.outcome is Outcome.NARROWED:
        return [c.value for c in note.candidates if isinstance(c.value, dict)
                and not _shortens_without_evidence(note, c.value)]
    out = []
    written = float(note.value.get("written") or 0.0)
    old = int(note.value.get("beam_levels") or 0)
    base = written * (2 ** old)
    for level in (old - 1, old + 1):
        if level < 0:
            continue
        beats = base / (2 ** level)
        out.append({**note.value, "beats": beats, "written": beats,
                    "beam_levels": level})
    return out


def _move_glyph_also_reads(log: Log, subject: Subject,
                           owner: Verdict) -> List[str]:
    """The WINNING STAFF'S CLEF -- the verdict this rule reads that is not its
    cause.

    ⚠️ DECLARED BECAUSE `evaluate.run_over` CANNOT GUESS IT. A glyph awarded
    to a staff whose clef abstained gets no pitch (`move_glyph` returns []
    rather than inventing one). When INFER later fills that clef, the glyph
    has a NEW consequence and its OWNERSHIP has not changed -- so a bounded
    second pass keyed on the cause alone would skip it, silently, and the
    heads a contest moved onto the repaired staff would stay unwritten while
    the heads cut on it were restated. That is a half-repair that reads as a
    whole one.
    """
    if not isinstance(owner.value, str):
        return []
    clef = log.verdict(Q.CLEF, Subject.from_key(owner.value))
    return [clef.id] if clef is not None else []


@rule(consequence=Consequence.MOVE_GLYPH,
      cause=Q.GLYPH_OWNER, effect=Q.PITCH, scope=Kind.GLYPH,
      reads_beyond_cause=_move_glyph_also_reads,
      bound="Restates one glyph's pitch against the staff that won it. Emits "
            "no detection and destroys none -- a losing copy is SUPERSEDED, "
            "not deleted, so the contest stays on the record.")
def move_glyph(log: Log, subject: Subject, owner: Verdict) -> List[Verdict]:
    """Ownership settles, so the glyph's pitch is restated on its NEW staff.

    ⚠️ THE LOSING COPY IS SUPERSEDED, NOT DELETED. A contest resolved by
    deleting the loser leaves nothing to re-examine when the identity that
    decided it turns out to be wrong -- and identity is exactly the evidence
    this arbitration was starved of until the split. `supersedes` keeps both.
    """
    if not isinstance(owner.value, str):
        return []
    winner = Subject.from_key(owner.value)
    if winner.to_key() == subject.at(Kind.STAFF).to_key():
        return []                       # it stayed where it was cut

    clef = log.verdict(Q.CLEF, winner)
    if clef is None or clef.value is None:
        # ⚠️ No clef on the winning staff means no pitch, exactly as
        # `restate_pitch` refuses. A moved glyph must not acquire a pitch the
        # staff it moved to could not have given it.
        return []

    band = [r for r in log.rows(Q.GLYPH_BAND_DISTANCE, subject)
            if r.detail.get("candidate") == owner.value]
    pos = band[0].detail.get("position_in_candidate") if band else None
    if pos is not None:
        source = band[0]
        reason = "reowned"
    else:
        # ⚠️ ROADMAP 2.58. A head the owner staff holds NO copy of has no
        # band-distance row toward that staff -- the contest is built from a
        # PAIR -- so the geometry row above cannot exist for exactly the heads
        # Sean ruled must be written on their owner. The decision that NAMED
        # the owner (`ledger_note_first`, ROADMAP 2.56b) read a position
        # toward it: an integer half-step from THAT staff's top line, counted
        # off the head's own printed ledgers, in the same unit as
        # `position_in_candidate`. Connecting it is not a guess -- it is the
        # reading the ownership verdict stands on.
        led = [r for r in log.rows(Q.FAR_HEAD_OWNER_LEDGER, subject)
               if r.detail.get("candidate") == owner.value
               and isinstance(r.value, (int, float))]
        if not led:
            return []
        source = led[0]
        pos = led[0].value
        reason = "reowned_by_ledger_reading"

    from ..pitch_resolver import _pitch_from_position
    kind = str(clef.value)
    # ROADMAP 2.251 carry (flag OMR_CLEF_CARRY): a glyph moved onto a staff is pitched from the clef in force THERE at its x, as
    # `restate_pitch` pitches the staff's own heads; after an unread clef (or a carry stopped by a clef-shaped candidate) no pitch.
    changes = _clef_changes(log, winner)
    from . import clef_pagewide as _CPm
    cands = _clef_candidates(log, winner) if _CPm.carry_enabled() else []
    if changes or _CPm.any_strong(cands):
        in_force = _clef_change_at(log, subject, changes, cands, kind)
        if in_force is not None:
            if in_force[0] is None:
                return []
            kind = str(in_force[0])
    name = _pitch_from_position(int(round(float(pos))), kind)
    if name is None:
        return []

    prior = log.verdict(Q.PITCH, subject)
    cands: tuple = ()
    detail: dict = {}
    # ROADMAP 2.248 r3 (flag OMR_FARHEAD_UNREAD_GUESSED, default ON): the `reowned` branch writes the geometry step on the NEW staff. Where
    # that step is FAR (outside the first space) page-facts says its ledger lines place it, and no ledger count toward the new owner was
    # used here -- the same plain fallback as `restate_pitch`'s. Where a ledger count toward the owner AGREES the step has a second
    # witness and stays plain; where none was read (or it disagrees) the head is written GUESSED, both steps carried. The value is unchanged.
    #
    # r4 (2026-11-02, Sean's r3 tiles: "the ledger lines name the owner" and place the head): r3 had this backwards where the ledger count
    # toward the new owner DISAGREES with the geometry step -- it wrote the geometry step blue and carried the ledger reading as a mere
    # candidate. page-facts: a far head's position is its ledger lines ONLY (never a grid extended past the outer line), and the same
    # reading is what NAMED the owner (2.56b). So where that reading exists it IS the position, written plain (`reowned_by_ledger_reading`,
    # the branch 2.58 already uses when no band row exists); only where none was read is the geometry step written GUESSED.
    if reason == "reowned" and _head_extent.far_guess_enabled() and (int(round(float(pos))) < -1 or int(round(float(pos))) > 9):
        lrows = [r for r in log.rows(Q.FAR_HEAD_OWNER_LEDGER, subject)
                 if r.detail.get("candidate") == owner.value and isinstance(r.value, (int, float))]
        geo = int(round(float(pos)))
        if lrows and int(lrows[0].value) != geo:
            led_name = _pitch_from_position(int(lrows[0].value), str(clef.value))
            if led_name is not None:
                name, source, reason = led_name, lrows[0], "reowned_by_ledger_reading"
                detail = dict(geometry_position=geo, ledger_position=int(lrows[0].value))
        elif not lrows:
            reason = _head_extent.FAR_GUESS_PITCH_REASON
            cands = (Candidate(name, 1.0),)
            detail = dict(far_unread=True, ledger_abstention="reowned_geometry_on_new_staff",
                          candidate_sources=[_head_extent.FAR_GUESS_SOURCES[0]], box_position=geo, ink_position=None)
    out = Verdict(
        id=log._next_id("vrd"), subject=subject, quantity=Q.PITCH,
        outcome=Outcome.DECIDED, value=name, decider="move_glyph",
        reason=reason, considered=(owner.id, clef.id, source.id),
        basis=(owner.id, clef.id, source.id),
        supersedes=prior.id if prior is not None else None, candidates=cands, detail=detail)
    return [log.record(out)]


UNREAD_CARRY_INFER_DECIDER_NAME = "infer:carry_clef_past_unread_mark"
SAME_PRINT_INFER_DECIDER_NAME = "infer:same_print_same_place"          # ROADMAP 2.752


def _carry_pitched(log: Log, subject: Subject) -> List[str]:
    """ROADMAP 2.374 r3 (flag `OMR_UNREAD_CARRY_ACCIDENTAL`, default ON since 2026-12-01): the ids of the pitches INFER wrote after an unread clef under `subject`,
    declared so `evaluate.run_over` brings the two accidental rules back over them. Empty with the flag off (nothing is declared, nothing re-fires).
    ROADMAP 2.752: and the pitches INFER chose for a note printed like its neighbours (`OMR_NOTE_PRINTED_LIKE_ITS_NEIGHBOURS`, default ON 2027-01-01; no such verdict
    without it). Its pitch was open when the sign rules first ran, so the sign printed before the note was applied to nothing (Litolff p7 Violin II 224:
    a natural A written A flat; Brahms p13: a printed flat lost)."""
    from . import clef_pagewide as _CP
    if not _CP.unread_carry_accidental_enabled():
        return []
    return [v.id for v in log.verdicts(Q.PITCH, subject, scope=Scope.SELF_AND_DESCENDANTS)
            if v.decider in (UNREAD_CARRY_INFER_DECIDER_NAME, SAME_PRINT_INFER_DECIDER_NAME) and v.outcome is Outcome.DECIDED]


_KEY_MARK_CLASSES = ("keySharp", "keyFlat", "keyNatural")


# ─────────────────────────────────────────────────────────────────────────────
# ROADMAP 2.684 (a) -- a pitch INFER decides takes the key signature (flag OMR_KEY_ON_INFERRED_PITCH, ON since landing run 11, 2026-12-27)
# ─────────────────────────────────────────────────────────────────────────────
#
# STAGE: EVALUATE, STAGED path. Fenced functions (2.684): `key_on_inferred_pitch_enabled`, `_key_mark_stands_where_a_key_can`, and the
# one line in `_key_printed_unread_before` that calls them. `respell_accidental`'s body is 2.669's and is NOT touched.
#
# THE CAUSE (lane 2.684, OURS, from the tree, not Probe DK's reading): the connect already exists -- 2.374 r3 brings `respell_accidental`
# back over the heads INFER pitched (`_respell_also_reads`, `OMR_UNREAD_CARRY_ACCIDENTAL`, ON). On full-size Litolff p3 Bassoon bars
# 111-112 it is stopped by its own guard, `_key_printed_unread_before`, which takes ANY box of a key-signature class on the staff in a
# later bar for "a key printed here that nobody read". The three boxes it finds (glyph/3/1/3/8/4, 9/4, 10/4) are `keyFlat` boxes three
# spaces BELOW the bassoon staff (their own place 14.4-14.9 steps from the top line; the page-wide owner gives two of them to the staff
# below) -- the detector's class name, a box, was read as a key change.
#
# THE RULE, as a musician says it: the key printed in a staff stands IN that staff -- every sharp or flat of a key signature sits on a
# line or space of the staff (or the space just outside it), in the fixed order. A sign three spaces below the staff is not a key printed
# on it, so it never stops the key in force from reaching a note. NEVER drops a key mark that has no reading of its own place (no row:
# today's answer stands); never one whose place stands in or next to the staff; never changes a letter, a staff position, or a note that
# carries its own sign (`respell_accidental`'s own guards, untouched); never makes the note plain (INFER's verdict and candidates stay).
# The value it changes: whether the HEADER's key is the key in force at the head (page-facts: a key HOLDS until the printed return;
# the quote in `respell_accidental`: "a key signature applies to all of the notes after until there is another accidental").
# The place is read from the sign's own row (`Q.ACCIDENTAL_STAFF_POSITION`: the accidental family's box of its own strokes where the
# family reader ran -- ink -- else the detector box's centre -- box); the decision reads nothing else.
#
# CONVENTION ASSUMED: no key-signature sign stands more than one step outside the staff (-1 .. 9 in steps from the top line, every
# clef's sharp and flat order). WHAT WOULD FALSIFY IT: a printed key change whose sign the gather reads more than a ledger step outside
# its staff (a key in a ledger-line clef, or a misread grid). NOT CONFIRMED by Sean; the band below is the convention plus one step.
KEY_ON_INFERRED_PITCH_ENV = "OMR_KEY_ON_INFERRED_PITCH"
#: the band a key-signature sign can stand in, in steps from the top line (0 top line, 8 bottom line): the convention's -1 .. 9, one step wider
KEY_SIGN_BAND = (-2.0, 10.0)


def key_on_inferred_pitch_enabled() -> bool:
    """`OMR_KEY_ON_INFERRED_PITCH` (ROADMAP 2.684 (a)), default ON, landed 2026-12-27 (landing run 11): ON unless set to 0, false, no or off. EVALUATE only."""
    import os
    return os.environ.get(KEY_ON_INFERRED_PITCH_ENV, "").strip().lower() not in ("0", "false", "no", "off")


def _key_mark_stands_where_a_key_can(log: Log, mark: Subject) -> bool:
    """ROADMAP 2.684 (a): False only where the key-class mark's own place on the staff (`Q.ACCIDENTAL_STAFF_POSITION`) was read and lies
    outside `KEY_SIGN_BAND` -- a sign that cannot be a key printed on this staff. True with no such row (today's answer stands)."""
    rows = [r for r in log.rows(Q.ACCIDENTAL_STAFF_POSITION, mark) if isinstance(r.value, (int, float)) and not isinstance(r.value, bool)]
    if not rows:
        return True
    lo, hi = KEY_SIGN_BAND
    return any(lo <= float(r.value) <= hi for r in rows)


def _key_printed_unread_before(log: Log, staff: Subject, head: Subject) -> bool:
    """ROADMAP 2.374 r3. A musician: "a key printed in the middle of a staff changes the key from there on; if we could not read it, the header's key
    is NOT the key in force after it." True where the detector boxed a key-signature mark (sharp, flat or natural) on this staff in a bar after the
    header's own, to the left of `head` -- by the mark's own page position. Only called for a head whose letter INFER wrote after an unread clef
    (the caller tests the decider), and False with `OMR_UNREAD_CARRY_ACCIDENTAL` OFF."""
    from . import clef_pagewide as _CP
    if not _CP.unread_carry_accidental_enabled():
        return False

    def page_x(row: Any) -> Optional[float]:
        bp = (row.detail or {}).get("bbox_page_px")
        return float(bp[0]) if isinstance(bp, (list, tuple)) and len(bp) == 4 else None

    hx = None
    for row in log.rows(Q.GLYPH_BOX, head):
        hx = page_x(row)
    if hx is None:
        return False
    for row in log.rows(Q.GLYPH_BOX, staff, scope=Scope.SELF_AND_DESCENDANTS):
        v = row.value
        if not (isinstance(v, (list, tuple)) and v and v[0] in _KEY_MARK_CLASSES):
            continue
        parts = row.subject.to_key().split("/")
        if len(parts) < 6 or not parts[4].isdigit() or int(parts[4]) < 1:
            continue                    # the header's own key stands in the staff's first bar
        if key_on_inferred_pitch_enabled() and not _key_mark_stands_where_a_key_can(log, row.subject):
            continue                    # ROADMAP 2.684 (a): a sign far off this staff is no key printed on it
        x = page_x(row)
        if x is not None and x < hx:
            return True
    return False


def _respell_also_reads(log: Log, subject: Subject, key: Verdict) -> List[str]:
    """Declared for `run_over`: the staff's pitches INFER wrote after an unread clef (2.374 r3). The key was READ, so it applies to them."""
    return _carry_pitched(log, subject)


@rule(consequence=Consequence.RESPELL_ACCIDENTAL,
      cause=Q.KEY_SIGNATURE, effect=Q.ACCIDENTAL, scope=Kind.STAFF,
      reads_beyond_cause=_respell_also_reads,
      bound="Re-spells the LETTER of an existing pitch only. Never changes a "
            "staff position, never adds or removes a note, and NEVER "
            "re-derives the key from the new spelling -- which is what keeps "
            "the edge downhill.")
def respell_accidental(log: Log, subject: Subject, key: Verdict) -> List[Verdict]:
    """The key settles, so the notes on this staff carry its alterations.

    ⚠️ IT MUST NEVER RE-DERIVE THE KEY FROM THE NEW SPELLING. That is the one
    move that would turn this edge uphill, and `key_signature_corroboration`
    -- the pattern this ports -- pointedly does not make it: it re-spells the
    notes AND their candidates, and reads the restored key back rather than
    recomputing it.

    ⚠️ SCOPE, AND SEAN STATES BOTH IN ONE SENTENCE: *"a key signature applies
    to all of the notes after until there is another accidental, which will
    affect all the same notes in that bar only."* The signature is
    part-scoped and until-revoked; an inline accidental is bar-scoped AND
    pitch-scoped and OVERRIDES it. This rule may only supply the DEFAULT --
    a note carrying its own accidental is left alone.
    """
    fifths = key.value if isinstance(key.value, int) else None
    changes = _key_changes_of(log, subject)        # ROADMAP 2.380: [] with OMR_KEY_CHANGE_MIDLINE off or no change on this staff
    if not fifths and not changes:
        return []                       # C major alters nothing

    sharps = ("F", "C", "G", "D", "A", "E", "B")

    def _altered(f: int):
        return set(sharps[:f] if f > 0 else list(reversed(sharps))[:abs(f)]), ("#" if f > 0 else "b")

    out: List[Verdict] = []
    open_plan = _signed_spelling_plan(log, subject)   # ROADMAP 2.669 rule 1 (`OMR_SIGNED_SPELLING_FIRST`, ON since landing run 11, 2026-12-27): {} switched off
    for pitch in log.verdicts(Q.PITCH, subject,
                              scope=Scope.SELF_AND_DESCENDANTS):
        if pitch.outcome is not Outcome.DECIDED or not isinstance(pitch.value, str):
            continue
        letter = pitch.value[0]
        here, reason, change_row = fifths, "from_key_signature", None
        if changes:
            # ROADMAP 2.380: a key printed inside the line is the key from its bar on; an unread one leaves the note without the old key's
            # alteration (EXPORT marks the bar red "key?") -- never the header's key silently
            ch = _key_change_in_force(log, changes, pitch.subject)
            if ch is not None:
                if ch["state"] in ("read", "guessed"):
                    here, change_row = ch["fifths"], ch.get("row")
                    reason = "from_key_change" if ch["state"] == "read" else "from_key_change_guessed"
                elif ch["state"] == "unread":
                    continue
                # "none_printed": this staff prints nothing at the bar the system changes -- its own key HOLDS (nothing printed changes it)
        if not here:
            continue
        altered, accidental = _altered(here)
        if letter not in altered:
            continue
        # ⚠️⚠️ AN INLINE ACCIDENTAL OVERRIDES THE SIGNATURE, AND IN THE FIRST
        # PASS THIS GUARD IS NOT THE PLACE THAT ENFORCES IT -- roadmap 2.7
        # measured the ordering. `evaluate.run` orders rules by the DOWNHILL
        # index of their CAUSE, this rule's cause is `Q.KEY_SIGNATURE` and
        # `apply_printed_accidental`'s is `Q.ACCIDENTAL_OWNER`, below it, so
        # in the first pass the key-derived row is always written FIRST and
        # the override is done by SUPERSESSION, exactly as `move_glyph`
        # supersedes `Q.PITCH` for the same ordering reason.
        #
        # ⚠️⚠️ IN THE BOUNDED SECOND PASS IT IS THE ENFORCEMENT, and that is
        # what changed when 2.7 was merged onto 2.9b (2026-09-27). The 2.7
        # branch called this guard unreachable; it was, on a tree where the
        # key was only ever READ. `fill_part_key` now INFERS a key where the
        # reader abstained, and `evaluate.run_over` brings this rule back
        # over that staff AFTER `apply_printed_accidental` wrote the page's
        # alterations in the first pass -- so without this line an inferred
        # key would overwrite every printed natural and every carried
        # alteration on the staff. Pinned by
        # `test_staged_accidental.py::test_an_inferred_key_does_not_overwrite_a_printed_accidental`.
        if log.verdict(Q.ACCIDENTAL, pitch.subject) is not None:
            continue
        if change_row is None and pitch.decider == UNREAD_CARRY_INFER_DECIDER_NAME and _key_printed_unread_before(log, subject, pitch.subject):
            # (2.380: where the key printed here WAS read -- `change_row` -- it is the key in force and is applied)
            continue        # ROADMAP 2.374 r3: the header's key is not the key in force after a key printed here that nobody read
        opened = open_plan.get(pitch.subject.to_key())
        if opened is not None and opened["alteration"] != accidental:
            # ROADMAP 2.669 rule 1: a sign read by its own ink stands before this note (or before an earlier note of the bar at its letter and
            # octave) and was left open -- the key's spelling no longer FOLLOWS, two answers fit, so EVALUATE goes silent: NARROWED between
            # the key's alteration and the sign's; INFER chooses (`inferences.choose_signed_spelling`), labelled.
            basis = (pitch.id, key.id) + ((change_row,) if change_row else ()) + tuple(opened["sources"])
            out.append(log.record(Verdict(
                id=log._next_id("vrd"), subject=pitch.subject, quantity=Q.ACCIDENTAL, outcome=Outcome.NARROWED, value=None,
                decider="respell_accidental", reason=opened["reason"], considered=basis, basis=basis,
                candidates=(Candidate(accidental, 1.0), Candidate(opened["alteration"], 1.0)),
                detail={"key_alteration": accidental, "key_reason": reason, "signed_alteration": opened["alteration"],
                        "signed_kind": opened["kind"], "sign_before": opened["sign_note"], "printed": opened["printed"],
                        "read_from": "ink", "rule": _SS.RULE_WORDS})))
            continue
        out.append(_verdict(
            log, pitch.subject, Q.ACCIDENTAL, accidental,
            decider="respell_accidental", reason=reason,
            basis=(pitch.id, key.id) + ((change_row,) if change_row else ())))
    return out


def _signed_spelling_plan(log: Log, staff: Subject) -> Dict[str, Dict[str, Any]]:
    """ROADMAP 2.669 rule 1 (switch `OMR_SIGNED_SPELLING_FIRST`, ON since landing run 11, 2026-12-27: {} switched off). {note key: {alteration, kind, sources, reason,
    sign_note, printed}} -- the notes of this staff whose key spelling no longer follows: the note a sign read by its own ink stands before and
    was left open (`signed_spelling.open_signs_on_staff`, INK), and the later notes of its bar at its letter and octave with no sign of their own,
    up to the next sign of the bar at that letter and octave. The bar's order is each note's box x (order only, as `apply_printed_accidental`).
    Never a note another staff's contest took; never past a written or another open sign at that letter and octave."""
    opened = _SS.open_signs_on_staff(log, staff)
    if not opened:
        return {}
    staff_key = staff.to_key()
    signed = set()                                   # notes with a sign of their own written (box owner, plain ink read)
    for v in log.verdicts(Q.ACCIDENTAL_OWNER, staff, scope=Scope.SELF_AND_DESCENDANTS):
        if v.outcome is Outcome.DECIDED and isinstance(v.value, str):
            signed.add(v.value)
    for v in log.verdicts(Q.SIGN_BEFORE_NOTE, staff, scope=Scope.SELF_AND_DESCENDANTS):
        if v.outcome is Outcome.DECIDED and log.verdict(Q.SIGN_BEFORE_NOTE, v.subject) is v:
            signed.add(v.subject.to_key())
    cells: Dict[str, List[Tuple[float, str, Tuple[str, int]]]] = {}
    for pitch in _standing(log, staff, Q.PITCH):
        if pitch.outcome is not Outcome.DECIDED:
            continue
        lo = _letter_octave(pitch.value)
        cell = pitch.subject.at(Kind.CELL)
        if lo is None or cell is None:
            continue
        moved = log.verdict(Q.GLYPH_OWNER, pitch.subject)
        if moved is not None and isinstance(moved.value, str) and moved.value != staff_key:
            continue
        x = None
        for row in log.rows(Q.GLYPH_BOX, pitch.subject):
            if isinstance(row.value, (list, tuple)) and len(row.value) >= 5:
                x = float(row.value[1])
        if x is None:
            continue
        cells.setdefault(cell.to_key(), []).append((x, pitch.subject.to_key(), lo))
    plan: Dict[str, Dict[str, Any]] = {}
    for notes in cells.values():
        governing: Dict[Tuple[str, int], Optional[Dict[str, Any]]] = {}
        for _x, key, lo in sorted(notes):
            if key in opened:
                governing[lo] = dict(opened[key], sign_note=key)
                plan[key] = dict(governing[lo], reason=_SS.OPEN_REASON, printed=True)
            elif key in signed:
                governing[lo] = None
            elif governing.get(lo) is not None:
                plan[key] = dict(governing[lo], reason=_SS.FOLLOWS_REASON, printed=False)
    return plan


def _key_changes_of(log: Log, staff: Subject) -> List[Dict[str, Any]]:
    """ROADMAP 2.380 (flag `OMR_KEY_CHANGE_MIDLINE`): this staff's key changes printed inside its line, from its system's `Q.KEY_CHANGE`
    verdict (`key_change.changes_for_staff`); [] with the flag off or no verdict."""
    from . import key_change as _KC
    if not _KC.enabled():
        return []
    sysub = staff.at(Kind.SYSTEM)
    v = log.verdict(Q.KEY_CHANGE, sysub) if sysub is not None else None
    if v is None or v.outcome is not Outcome.DECIDED:
        return []
    return _KC.changes_for_staff(v.value, staff.staff)


def _key_change_in_force(log: Log, changes: Sequence[Dict[str, Any]], head: Subject) -> Optional[Dict[str, Any]]:
    """ROADMAP 2.380: the key change in force at `head` -- the last one at or before its bar (and, in the change's own bar, left of the
    head's own page x)."""
    from . import key_change as _KC
    cell = head.at(Kind.CELL)
    k = cell.cell if cell is not None else None
    hx = None
    for row in log.rows(Q.GLYPH_BOX, head):
        bp = (row.detail or {}).get("bbox_page_px")
        if isinstance(bp, (list, tuple)) and len(bp) == 4:
            hx = float(bp[0])
    return _KC.in_force(changes, k, hx)


def _letter_octave(pitch_value: Any) -> Optional[Tuple[str, int]]:
    """`'F4'` -> `('F', 4)`, through the LEGACY parser and not a slice.

    ⚠️ NOT `value[0]` AND `int(value[1:])`. `_legacy._parse_pitch` is what
    `_mxl_pitch_block` uses on the way out, so a spelling it cannot read is a
    note that reaches the file with no `<pitch>` block at all; asking it here
    means the two cannot come to disagree about what a pitch string is.
    """
    if not isinstance(pitch_value, str):
        return None
    from .. import export as _legacy
    parsed = _legacy._parse_pitch(pitch_value)
    if parsed is None:
        return None
    letter, _existing, octave = parsed
    return letter, int(octave)


def _apply_printed_also_reads(log: Log, subject: Subject,
                              owner: Verdict) -> List[str]:
    """The OWNED HEAD'S STAFF'S CLEF -- the verdict this rule reads besides
    its cause, declared for `evaluate.run_over` (roadmap 2.10's mechanism,
    which 2.7 was merged onto on 2026-09-27).

    ⚠️ WITHOUT IT A FILLED CLEF LEAVES EVERY PRINTED ACCIDENTAL ON THAT STAFF
    UNWRITTEN, SILENTLY. The rule needs the head's PITCH (C21 is keyed on
    letter and octave), and a staff whose clef abstained has no pitches, so
    the first pass returns [] for every glyph on it. When INFER then fills the
    clef (`fill_clef_gap`), `restate_pitch` fires again over that staff in the
    bounded second pass -- and a rule keyed on its cause alone, the OWNER,
    which did not change, would be skipped as `not_downstream_of_an_
    inference`. That is `_move_glyph_also_reads`' failure one rule down.
    """
    if not isinstance(owner.value, str):
        return []
    head = Subject.from_key(owner.value)
    staff = head.at(Kind.STAFF)
    if staff is None:
        return []
    clef = log.verdict(Q.CLEF, staff)
    ids = [clef.id] if clef is not None else []
    # ROADMAP 2.374 r3: the heads of this bar whose letter INFER wrote after an unread clef (the owned head, and any later head it carries to)
    cell = head.at(Kind.CELL)
    if cell is not None:
        ids += _carry_pitched(log, cell)
    return ids


@rule(consequence=Consequence.APPLY_PRINTED_ACCIDENTAL,
      cause=Q.ACCIDENTAL_OWNER, effect=Q.ACCIDENTAL, scope=Kind.GLYPH,
      reads_beyond_cause=_apply_printed_also_reads,
      bound="Writes an alteration onto the owned notehead and onto later "
            "noteheads IN THE SAME CELL at the SAME letter and octave that "
            "carry no printed glyph of their own. Never leaves the cell, "
            "never adds, deletes, moves or re-pitches a note, never touches a "
            "note that stands to the LEFT of the glyph, and never overrules "
            "another printed accidental.")
def apply_printed_accidental(log: Log, subject: Subject,
                             owner: Verdict) -> List[Verdict]:
    """The engraver drew it, so it governs -- to the end of the bar (C21).

    ⚠️⚠️ THIS FOLLOWS, IT IS NOT A GUESS, and that is why it is EVALUATE and
    not INFER. Given that this glyph alters that head, nothing about which
    notes in the bar carry the alteration is open: C21 is a closed rule of
    the notation -- *"an accidental is not a property of one notehead: once
    printed it governs later notes at the same letter and octave until the
    barline"* -- and the ABSENCE of a glyph on a later note is a positive
    statement about its pitch rather than a gap. A reader attaching the
    alteration only to its immediate note reads every later note of that
    pitch in the bar a semitone wrong.

    ⚠️⚠️ IT SUPERSEDES RATHER THAN DEFERS, AND THE ORDER IS THE REASON.
    `evaluate.run` sorts the rules by the DOWNHILL index of their CAUSE.
    `respell_accidental` is caused by `Q.KEY_SIGNATURE` (index 8) and this by
    `Q.ACCIDENTAL_OWNER` (index 11), so the key-derived row is ALWAYS already
    on the record when this runs and `respell_accidental`'s own "leave a note
    that carries one alone" guard can never see this rule's output. Deferring
    would therefore be silent no-op. `move_glyph` supersedes `Q.PITCH` for
    exactly this reason and this mirrors it, `supersedes=` and all, so the
    record shows the key's answer AND the page's answer with the page's
    winning visibly.

    ⚠️ A NATURAL CANCELS, AND THE CANCELLATION IS BAR-SCOPED LIKE ANY OTHER
    ACCIDENTAL. A `natural` verdict is written exactly as a sharp is, and it
    carries to the end of the bar in exactly the same way; the exporter turns
    it into `<alter>0</alter>` plus a drawn `<accidental>natural</accidental>`
    because the two facts are independent. Writing nothing instead -- letting
    the note fall back to the key -- would put the key's flat back on a note
    the engraver explicitly cancelled, which is the whole of what a natural is
    for.

    ⚠️ THE CARRY IS ORDER-FREE, and it has to be: this rule fires once per
    accidental glyph and the firing order within a cell is the subject
    iteration order, not the page's left-to-right. So a later note is written
    only where THIS glyph is the LAST printed accidental at that (letter,
    octave) standing at or before it -- a question asked of the record rather
    than of the sequence, which gives the same answer whichever glyph fired
    first. `explicit_in_measure` gets this from its left-to-right walk; a
    rule that cannot walk must ask instead.

    ⚠️ THE CELL IS THE BAR. `Q.MEASURE_PARTITION` cut it, and CLAUDE.md §10's
    *"a cell index restarts per system"* is why the carry is keyed on the CELL
    subject and never on a bar NUMBER.
    """
    if not isinstance(owner.value, str):
        return []
    head = Subject.from_key(owner.value)
    alteration = (owner.detail or {}).get("alteration")
    if not isinstance(alteration, str) or not alteration:
        return []

    pitch = log.verdict(Q.PITCH, head)
    if pitch is None or pitch.outcome is not Outcome.DECIDED:
        # ⚠️ NO PITCH, NO ALTERATION. A staff whose clef abstained produces no
        # pitches (`restate_pitch`), and an alteration written onto a note
        # whose letter nobody read would be an alteration of nothing. The
        # glyph stays DECIDED on the record and the exporter counts it.
        return []
    target = _letter_octave(pitch.value)
    if target is None:
        return []

    cell = head.at(Kind.CELL)
    if cell is None:
        return []

    # ⚠️⚠️ TWO GLYPHS THAT CLAIM ONE HEAD WITH DIFFERENT ALTERATIONS: NOTHING
    # FOLLOWS, SO NOTHING IS WRITTEN. Measured on the MERGED tree
    # (2026-09-27), not foreseen by the branch: on the Litolff whole movement
    # 100 heads are owned by more than one decided glyph, and 79 of them by
    # glyphs that DISAGREE -- flat vs natural 45, sharp vs natural 23 (the
    # merging plate boxes one piece of ink twice under two classes, or two
    # glyphs stand within the window of one head). `accidental_owner` decides
    # per GLYPH and cannot see the other claim; this rule is where both are
    # on the record at once. Before this guard the rule fired once per glyph
    # and the LAST to fire superseded the first, so the written alteration
    # depended on subject iteration order -- exactly what the order-free
    # docstring above says this rule must not do. Two claims that agree are
    # one fact read twice and are written (the second supersedes the first
    # with the same value); two that disagree are a contradiction, and a
    # contradiction is not converted into an answer (CLAUDE.md §2 rule 8).
    # The head keeps whatever the key gave it, and `accidental_reading`
    # counts it under `heads_contradicted`.
    for other in _standing(log, cell, Q.ACCIDENTAL_OWNER):
        if (other.id != owner.id and other.outcome is Outcome.DECIDED
                and other.value == owner.value
                and (other.detail or {}).get("alteration") != alteration):
            return []

    x_of = {}
    for row in log.rows(Q.GLYPH_BOX, cell, scope=Scope.SELF_AND_DESCENDANTS):
        v = row.value
        if isinstance(v, (list, tuple)) and len(v) >= 5:
            x_of[row.subject.to_key()] = float(v[1])
    own_x = x_of.get(head.to_key())
    if own_x is None:
        return []

    # Every OTHER printed accidental in this bar, so the carry can ask which
    # of them governs a later note rather than depending on firing order.
    # ⚠️ `_standing`, NOT `log.verdicts`, and the module's own note says why:
    # the plural returns every ROW including ones a later consequence
    # superseded, and `move_glyph` restates `Q.PITCH` on exactly the glyphs
    # this rule then reads. Walking the raw rows would let a re-pitched note
    # be governed by the letter it used to have.
    rivals = []
    for other in _standing(log, cell, Q.ACCIDENTAL_OWNER):
        if other.id == owner.id or other.outcome is not Outcome.DECIDED:
            continue
        if not isinstance(other.value, str):
            continue
        rival_head = Subject.from_key(other.value)
        rx = x_of.get(rival_head.to_key())
        rp = log.verdict(Q.PITCH, rival_head)
        if rx is None or rp is None or rp.outcome is not Outcome.DECIDED:
            continue
        if _letter_octave(rp.value) != target:
            continue
        rivals.append(rx)

    out: List[Verdict] = []
    owned_keys = {head.to_key()}
    if not _written_already(log, head, alteration, owner):
        out.append(_supersede(log, head, alteration,
                              reason="printed_glyph", owner=owner,
                              basis=(owner.id, pitch.id), printed=True))

    for later in _standing(log, cell, Q.PITCH):
        if later.outcome is not Outcome.DECIDED:
            continue
        key = later.subject.to_key()
        if key in owned_keys:
            continue
        lx = x_of.get(key)
        if lx is None or lx <= own_x:
            continue                    # standing to the LEFT: not governed
        if _letter_octave(later.value) != target:
            continue
        # ⚠️ A HEAD THE CONTEST AWARDED TO ANOTHER STAFF IS NOT IN THIS BAR.
        # Its `Q.PITCH` was restated by `move_glyph` on the WINNER's clef, so
        # a letter match here compares this staff's accidental against
        # another staff's note; the exporter drops it from this staff
        # (`owned_by_another_staff`), and the carry must not reach it either.
        moved = log.verdict(Q.GLYPH_OWNER, later.subject)
        if (moved is not None and isinstance(moved.value, str)
                and moved.value != head.at(Kind.STAFF).to_key()):
            continue
        # ⚠️ A NOTE THAT CARRIES ITS OWN PRINTED GLYPH IS LEFT ALONE. That
        # glyph's own firing writes it, with `printed=True`; overwriting it
        # here would turn a drawn natural back into the sharp it cancelled.
        if log.verdict(Q.ACCIDENTAL_OWNER, later.subject) is not None:
            continue
        if any(own_x < rx <= lx for rx in rivals):
            continue                    # a nearer printed accidental governs
        if _written_already(log, later.subject, alteration, owner):
            continue
        out.append(_supersede(log, later.subject, alteration,
                              reason="carried_in_bar", owner=owner,
                              basis=(owner.id, later.id), printed=False))
    return out


def _written_already(log: Log, subject: Subject, alteration: str, owner: Verdict) -> bool:
    """ROADMAP 2.374 r3: with `OMR_UNREAD_CARRY_ACCIDENTAL` ON this rule is brought back over a bar for the heads INFER pitched, so it must not write
    a second copy of what its first pass wrote for the others. OFF: never true (the rule is as it was)."""
    from . import clef_pagewide as _CP
    if not _CP.unread_carry_accidental_enabled():
        return False
    prior = log.verdict(Q.ACCIDENTAL, subject)
    return (prior is not None and prior.decider == "apply_printed_accidental" and prior.value == alteration
            and (prior.detail or {}).get("accidental_glyph") == owner.subject.to_key())


def _supersede(log: Log, subject: Subject, alteration: str, *, reason: str,
               owner: Verdict, basis: Tuple[str, ...],
               printed: bool) -> Verdict:
    """One `Q.ACCIDENTAL` write that displaces the key-derived one visibly.

    ⚠️ `printed` IS THE WHOLE OF THE `<accidental>` DECISION AND IT IS A FACT
    ABOUT THIS NOTE, not about the alteration. The owned head carries a glyph
    the engraver drew; the notes it carries to in the bar carry the same
    SOUND and no glyph at all, because the engraver did not draw one on them.
    `e8cf5b26` fixed the inverse of this -- the key-derived alteration emitted
    as a printed glyph, 334 `<accidental>` elements against 0 `<alter>` on
    Litolff pp.1-4 -- and the two must never be re-joined.
    """
    prior = log.verdict(Q.ACCIDENTAL, subject)
    out = Verdict(
        id=log._next_id("vrd"), subject=subject, quantity=Q.ACCIDENTAL,
        outcome=Outcome.DECIDED, value=alteration,
        decider="apply_printed_accidental", reason=reason,
        considered=tuple(basis), basis=tuple(basis),
        detail={"printed": printed, "accidental_glyph": owner.subject.to_key(),
                "from": (prior.value if prior is not None else None),
                "from_decider": (prior.decider if prior is not None else None)},
        supersedes=prior.id if prior is not None else None)
    return log.record(out)


@rule(consequence=Consequence.NARROW_BY_ANOTHER_STAFFS_SIGN,
      cause=Q.ONSET_COLUMN, effect=Q.ACCIDENTAL, scope=Kind.SYSTEM,
      bound="Files a NARROWING only, between the spelling this staff's own reading gives a note and the one another staff's plainly printed "
            "sign gives at that sounding note (same bar for a note whose own ink left its sign open, same beat for a plain note). Never decides, "
            "never moves, adds or re-pitches a note, never changes the letter, never a note with a sign of its own written or carried, never "
            "a note another rule left open, never a staff whose part's pitch was not read.")
def narrow_by_another_staffs_sign(log: Log, subject: Subject, columns: Verdict) -> List[Verdict]:
    """ROADMAP 2.669 rule 2 (switch `OMR_OTHER_STAFF_SIGN`, ON since landing run 11, 2026-12-27: returns [] switched off). Where the other players of the bar print a
    sharp, flat or natural on the note this player sounds, and this note shows no sign of its own we could read, two spellings fit: what
    this staff's own reading gives (the key's, or none) and the other staff's. EVALUATE goes silent between them -- NARROWED -- and INFER
    chooses (`inferences.choose_other_staff_sign`, labelled). The plan, its nevers and the ink/box of every value: `other_staff_sign`.

    ⚠️ ITS CAUSE IS THE SYSTEM'S ONSET COLUMNS, and it runs AFTER every sign's rule (`evaluate.DOWNHILL`): every pitch is final (after
    `move_glyph`), every staff's part pitch decided (`Q.PART_TRANSPOSITION`), the key's spellings, every boxed sign with its carry and every
    sign read from the ink applied -- a note any of those settled is never touched (only a note whose standing alteration is the key's, or
    none, is narrowed). The plan reads the signs themselves (ADJUDICATE facts) for the witnesses."""
    from . import other_staff_sign as _OS
    if not _OS.enabled() or columns.outcome is not Outcome.DECIDED:
        return []
    out: List[Verdict] = []
    for key, got in sorted(_OS.system_plan(log, subject).items()):
        note = Subject.from_key(key)
        pitch = log.verdict(Q.PITCH, note)
        if pitch is None or pitch.outcome is not Outcome.DECIDED:
            continue
        prior = log.verdict(Q.ACCIDENTAL, note)
        if prior is not None and (prior.outcome is not Outcome.DECIDED or prior.decider != "respell_accidental"):
            continue
        basis = tuple(dict.fromkeys((columns.id, pitch.id) + ((prior.id,) if prior is not None else ())
                                    + tuple(x for x in got["sources"] if x)))
        out.append(log.record(Verdict(
            id=log._next_id("vrd"), subject=note, quantity=Q.ACCIDENTAL, outcome=Outcome.NARROWED, value=None,
            decider=_OS.DECIDER, reason=got["reason"], considered=basis, basis=basis,
            candidates=(Candidate(got["current"], 1.0), Candidate(got["proposed"], 1.0)),
            supersedes=prior.id if prior is not None else None,
            detail={"written_alteration": got["current"], "other_staff_alteration": got["proposed"], "case": got["case"],
                    "own_ink_kinds": got["own_ink_kinds"], "sounding_letter": got["sounding_letter"], "witnesses": got["witnesses"],
                    "printed": False, "rule": _OS.RULE_WORDS})))
    return out


@rule(consequence=Consequence.CONFIRM_SIGN_BY_ANOTHER_PART,
      cause=Q.ONSET_COLUMN, effect=Q.SIGN_PRINTED_BY_ANOTHER_PART, scope=Kind.SYSTEM,
      bound="Files, on a note with a sign on it, that another staff plainly prints that sign on the same sounding note at the same beat, before "
            "1900 only. Never moves, adds, re-spells or re-pitches a note, never a note with no sign on it or carried to it, never where two "
            "notes of that letter at the beat disagree, never a staff whose part's transposition is not known; where no composed year before 1900 is "
            "on file it abstains on the system and says why.")
def confirm_sign_by_another_part(log: Log, subject: Subject, columns: Verdict) -> List[Verdict]:
    """ROADMAP 2.762 rule A (switch `OMR_SIGN_FROM_ANOTHER_PART`, default ON 2027-01-01: returns [] switched off). Sean 2027-01-01, on Probe EM's first idea:
    "the first one could be turned on for music before 1900". It FOLLOWS (a ruled convention and a partner's decided sign), so EVALUATE; its
    cause is the system's onset columns and it runs after every sign's rule, so every staff's sign, carry and pitch is on the record. The
    plan, its nevers and the ink/box of every value: `sign_from_another_part`. EXPORT checks that the partner is itself written black."""
    from . import sign_from_another_part as _SA
    if not _SA.enabled():
        return []
    kept_out = _SA.why_not_old(log)
    if kept_out is not None:                            # cannot tell, or not old: said on the system, no note is touched
        if log.verdict(Q.SIGN_PRINTED_BY_ANOTHER_PART, subject) is not None:
            return []
        reason, ident = kept_out
        basis = (columns.id,) + ((ident,) if ident else ())
        return [log.record(Verdict(id=log._next_id("vrd"), subject=subject, quantity=Q.SIGN_PRINTED_BY_ANOTHER_PART,
                                   outcome=Outcome.ABSTAINED, value=None, decider=_SA.DECIDER, reason=reason,
                                   considered=basis, basis=basis))]
    out: List[Verdict] = []
    for key, got in sorted(_SA.system_plan(log, subject).items()):
        note = Subject.from_key(key)
        if log.verdict(Q.SIGN_PRINTED_BY_ANOTHER_PART, note) is not None:
            continue                                    # a bounded second pass files no second copy
        basis = tuple(dict.fromkeys(x for x in got["basis"] if x))
        out.append(log.record(Verdict(
            id=log._next_id("vrd"), subject=note, quantity=Q.SIGN_PRINTED_BY_ANOTHER_PART, outcome=Outcome.DECIDED,
            value=got["alteration"], decider=_SA.DECIDER, reason=got["reason"], considered=basis, basis=basis,
            detail={k: got[k] for k in ("source", "partners", "partners_same_pitch", "old_music")})))
    return out


def _sign_before_note_also_reads(log: Log, subject: Subject, sign: Verdict) -> List[str]:
    """What `apply_sign_read_before_its_note` reads besides its cause: the note's staff's clef, and the heads of its bar whose letter INFER
    wrote (`_apply_printed_also_reads`, for its reason)."""
    staff = subject.at(Kind.STAFF)
    if staff is None:
        return []
    clef = log.verdict(Q.CLEF, staff)
    ids = [clef.id] if clef is not None else []
    cell = subject.at(Kind.CELL)
    if cell is not None:
        ids += _carry_pitched(log, cell)
    return ids


@rule(consequence=Consequence.APPLY_SIGN_READ_BEFORE_ITS_NOTE,
      cause=Q.SIGN_BEFORE_NOTE, effect=Q.ACCIDENTAL, scope=Kind.GLYPH,
      reads_beyond_cause=_sign_before_note_also_reads,
      bound="Writes an alteration onto the note the sign was read before and onto later noteheads IN THE SAME CELL at the SAME letter and "
            "octave that carry no sign of their own. Never leaves the cell, never adds, deletes, moves or re-pitches a note, never touches a "
            "note that stands to the LEFT of it, never a note another reader's sign is tied to, and never where the sign was only narrowed.")
def apply_sign_read_before_its_note(log: Log, subject: Subject, sign: Verdict) -> List[Verdict]:
    """ROADMAP 2.653 (switch `OMR_EVERY_BOXED_MARK_READ_BY_ITS_INK`, LANDED ON 2026-12-25: `Q.SIGN_BEFORE_NOTE` is never filed with the switch off, so this never fires).
    A sign read PLAIN from the page's own ink before a note that had none (ADJUDICATE, DECIDED, add-only) governs as a boxed sign does: that note
    and the later notes of the bar at its letter and octave (`apply_printed_accidental`, C21) -- it FOLLOWS, which is why it is here.

    It runs AFTER every boxed sign's rule (`evaluate.DOWNHILL`) and is order-free the same way: a later note is written only where THIS sign is
    the last one -- boxed or read from ink -- standing at or before it at that letter and octave. The left-to-right order of the bar's notes is
    the one `apply_printed_accidental` uses (each note's box x: it only orders the notes, no value is read from it). NEVER a note a boxed sign is
    tied to; never from a NARROWED sign (a guess is EXPORT's to mark, not this rule's to apply)."""
    if sign.outcome is not Outcome.DECIDED:
        return []
    alteration = (sign.detail or {}).get("alteration")
    if not isinstance(alteration, str) or not alteration:
        return []
    head = subject
    pitch = log.verdict(Q.PITCH, head)
    if pitch is None or pitch.outcome is not Outcome.DECIDED:
        return []                               # no pitch, no alteration: the sign stays DECIDED on the record and EXPORT marks its note
    target = _letter_octave(pitch.value)
    cell = head.at(Kind.CELL)
    if target is None or cell is None:
        return []
    # ONE HEAD BOXED TWICE AND WRITTEN AS TWO NOTES (Litolff full size p7 Violin bar 218: one half-note head, boxed once as on the line and once
    # as in the space, read C and D). The layer traced ONE head's ink under both boxes (`boxes_on_this_head`: two inks compared, never two
    # boxes); where this staff holds the other box as a note at another letter or octave, which of the two the sign stands before does not
    # FOLLOW. One sign, one note: nothing is applied, and EXPORT marks each as a guess with the sign among its candidates.
    own_staff = head.at(Kind.STAFF)
    for other_key in (sign.detail or {}).get("boxes_on_this_head") or ():
        if str(other_key) == head.to_key():
            continue
        other = Subject.from_key(str(other_key))
        if own_staff is None or other.at(Kind.STAFF) != own_staff:
            continue                            # boxed from another staff's bar: the contest gives the head to one staff, it is not a second note here
        refused = log.verdict(Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, other)
        if refused is not None and refused.outcome is Outcome.DECIDED and refused.value is True:
            continue
        op = log.verdict(Q.PITCH, other)
        if op is not None and op.outcome is Outcome.DECIDED and _letter_octave(op.value) != target:
            return []
    x_of = {}
    for row in log.rows(Q.GLYPH_BOX, cell, scope=Scope.SELF_AND_DESCENDANTS):
        v = row.value
        if isinstance(v, (list, tuple)) and len(v) >= 5:
            x_of[row.subject.to_key()] = float(v[1])
    own_x = x_of.get(head.to_key())
    if own_x is None:
        return []
    # every OTHER sign of this bar at this letter and octave: the boxed ones (by the note each is tied to) and the others read from ink
    owned = set()
    rivals = []
    for other in _standing(log, cell, Q.ACCIDENTAL_OWNER):
        if other.outcome is Outcome.DECIDED and isinstance(other.value, str):
            owned.add(other.value)
    for other in _standing(log, cell, Q.SIGN_BEFORE_NOTE):
        if other.id != sign.id and other.outcome is Outcome.DECIDED:
            owned.add(other.subject.to_key())
    if head.to_key() in owned:
        return []                               # ADD-ONLY, held here too: another sign is tied to this very note
    for key in owned:
        rx = x_of.get(key)
        rp = log.verdict(Q.PITCH, Subject.from_key(key))
        if rx is not None and rp is not None and rp.outcome is Outcome.DECIDED and _letter_octave(rp.value) == target:
            rivals.append(rx)

    def write(note: Subject, reason: str, basis: Tuple[str, ...], printed: bool) -> Optional[Verdict]:
        prior = log.verdict(Q.ACCIDENTAL, note)
        if (prior is not None and prior.decider == "apply_sign_read_before_its_note" and prior.value == alteration
                and (prior.detail or {}).get("sign_read_before") == head.to_key()):
            return None                         # a second pass over the bar writes no second copy
        return log.record(Verdict(
            id=log._next_id("vrd"), subject=note, quantity=Q.ACCIDENTAL, outcome=Outcome.DECIDED, value=alteration,
            decider="apply_sign_read_before_its_note", reason=reason, considered=tuple(basis), basis=tuple(basis),
            detail={"printed": printed, "sign_read_before": head.to_key(), "read_from": "ink",
                    "from": (prior.value if prior is not None else None), "from_decider": (prior.decider if prior is not None else None)},
            supersedes=prior.id if prior is not None else None))

    out: List[Verdict] = []
    w = write(head, "sign_read_from_ink", (sign.id, pitch.id), True)
    if w is not None:
        out.append(w)
    staff = head.at(Kind.STAFF)
    for later in _standing(log, cell, Q.PITCH):
        if later.outcome is not Outcome.DECIDED:
            continue
        key = later.subject.to_key()
        if key == head.to_key():
            continue
        lx = x_of.get(key)
        if lx is None or lx <= own_x or _letter_octave(later.value) != target:
            continue
        moved = log.verdict(Q.GLYPH_OWNER, later.subject)
        if moved is not None and isinstance(moved.value, str) and staff is not None and moved.value != staff.to_key():
            continue                            # a head the contest awarded to another staff is not in this bar
        if any(own_x < rx <= lx for rx in rivals):
            continue                            # a nearer sign governs (a note a boxed sign is tied to is at its own sign: rx == lx)
        w = write(later.subject, "carried_in_bar", (sign.id, later.id), False)
        if w is not None:
            out.append(w)
    return out


@rule(consequence=Consequence.NARROW_SIGN_TWO_READINGS,
      cause=Q.SIGN_BEFORE_NOTE, effect=Q.ACCIDENTAL, scope=Kind.GLYPH,
      fires_unsettled=True,     # its cause is the reading 2.653 SET ASIDE (ABSTAINED `a_sign_is_already_written`); switched off it returns []
      bound="Files a NARROWING only, between the sign a note's one boxed sign was read as by its strokes and the one other sign its whole "
            "shape on the page and the detector's class both name -- on that note and on the later notes of the SAME CELL whose standing "
            "spelling was carried from that very sign. Never decides, never moves, adds or re-pitches a note, never touches a note whose "
            "standing spelling is not that boxed sign's, never where two boxed signs are tied to the note, never leaves the cell.")
def narrow_sign_two_readings(log: Log, subject: Subject, set_aside: Verdict) -> List[Verdict]:
    """ROADMAP 2.690 rule 1 (switch `OMR_SIGN_TWO_READINGS`, ON since landing run 11, 2026-12-27: returns [] switched off). One boxed sign is tied to this note and its
    strokes named its kind; the page's whole-shape reading of the same ink (2.653) was set aside because a sign was already written, and it
    read ANOTHER sign -- the one the detector's class names too. Two signs fit, so the spelling `apply_printed_accidental` wrote no longer
    FOLLOWS: EVALUATE goes silent between them -- NARROWED -- and INFER chooses (`inferences.choose_sign_two_readings`, labelled). The rule's
    arithmetic, its nevers and the ink/box of every value: `sign_two_readings`.

    ⚠️ IT RUNS AFTER EVERY SIGN'S RULE: caused by `Q.SIGN_BEFORE_NOTE` and registered after `apply_sign_read_before_its_note`, so every boxed
    sign with its carry and every sign read from the ink are on the record; only a note whose STANDING spelling is this boxed sign's own
    (`apply_printed_accidental`, `accidental_glyph` = the sign) is narrowed -- a nearer sign's note is left alone.
    ⚠️ NOT BROUGHT BACK AFTER INFER: where `apply_printed_accidental` is re-run over a bar for a head INFER pitched (2.374), it writes the
    strokes' sign again over INFER's choice and the note is as it is with the switch off (the strokes' sign first, blue by 2.201's guess)."""
    from . import sign_two_readings as _ST
    if not _ST.enabled() or set_aside.outcome is not Outcome.ABSTAINED or set_aside.reason != _ST.SET_ASIDE_REASON:
        return []
    cell = subject.at(Kind.CELL)
    if cell is None:
        return []
    key = subject.to_key()
    tied = [o for o in _standing(log, cell, Q.ACCIDENTAL_OWNER) if o.outcome is Outcome.DECIDED and o.value == key]
    if len(tied) != 1:
        return []
    owner = tied[0]
    got = _ST.other_reading(owner.detail, set_aside.detail)
    if got is None:
        return []
    return _reopen_notes_of_sign(log, cell, key, owner, got, decider=_ST.DECIDER, reason_open=_ST.REASON_OPEN,
                                 reason_follows=_ST.REASON_FOLLOWS, basis_first=(set_aside.id,), words=_ST.RULE_WORDS)


def _sign_at_notes_height_also_reads(log: Log, subject: Subject, level: Verdict) -> List[str]:
    """What `narrow_sign_at_notes_height` reads besides its cause: the staff's clef and the letters INFER wrote (as its sibling), and the staff's KEY --
    a key INFER filled spells the note only in the bounded second pass (Litolff p10, Bassoon, a natural plainly printed before a B)."""
    staff = subject.at(Kind.STAFF)
    key = log.verdict(Q.KEY_SIGNATURE, staff) if staff is not None else None
    return _sign_before_note_also_reads(log, subject, level) + ([key.id] if key is not None else [])


@rule(consequence=Consequence.NARROW_SIGN_AT_NOTES_HEIGHT,
      cause=Q.SIGN_AT_NOTES_HEIGHT, effect=Q.ACCIDENTAL, scope=Kind.GLYPH,
      fires_unsettled=True,     # its cause never decides ([4.7]); switched off no such verdict exists
      unsettled_in_bounded_pass=True,       # a key, clef or letter INFER filled spells the note only in the second pass: the sign level with it is asked again
      reads_beyond_cause=_sign_at_notes_height_also_reads,
      bound="Files a NARROWING only, between the spelling a chord's note has and the sign standing level with it, on that note and on the later notes of "
            "the SAME CELL at the same letter and octave up to the next sign of the bar there. Never decides, never moves, adds or re-pitches "
            "a note, never where the note already has that spelling, never leaves the cell.")
def narrow_sign_at_notes_height(log: Log, subject: Subject, level: Verdict) -> List[Verdict]:
    """ROADMAP 2.751 (switch `OMR_SIGN_READ_AT_ITS_OWN_NOTES_HEIGHT`, when off its cause is never filed). One sign was read level with this note of a chord
    (NARROWED `sign_level_with_this_note`), and the note is spelled otherwise: two spellings fit, so EVALUATE goes silent between them and
    INFER chooses (`inferences.choose_sign_at_notes_height`, labelled). A sign lasts to the end of the bar, so the later notes at that letter
    and octave follow, up to the next sign of their own (a boxed one, one read from ink, or another level with its note). The bar's order is
    each note's box x (order only, as `apply_printed_accidental`)."""
    from . import sign_at_notes_height as _SNH
    from .infer import is_inferred as _is_inferred
    det = level.detail or {}
    if level.outcome is not Outcome.NARROWED or level.reason != "sign_level_with_this_note" or len(det.get("alterations") or ()) != 1:
        return []
    want, cell, staff = str(det["alterations"][0]), subject.at(Kind.CELL), subject.at(Kind.STAFF)
    pitch = log.verdict(Q.PITCH, subject)
    target = _letter_octave(pitch.value) if pitch is not None and pitch.outcome is Outcome.DECIDED else None
    if target is None or cell is None or staff is None:
        return []
    x_of = {r.subject.to_key(): float(r.value[1]) for r in log.rows(Q.GLYPH_BOX, cell, scope=Scope.SELF_AND_DESCENDANTS)
            if isinstance(r.value, (list, tuple)) and len(r.value) >= 5}
    key = subject.to_key()
    if key not in x_of:
        return []
    signed = {str(o.value) for o in _standing(log, cell, Q.ACCIDENTAL_OWNER) if o.outcome is Outcome.DECIDED and isinstance(o.value, str)}
    signed |= {o.subject.to_key() for o in _standing(log, cell, Q.SIGN_BEFORE_NOTE) if o.outcome is Outcome.DECIDED}
    signed |= {o.subject.to_key() for o in _standing(log, cell, Q.SIGN_AT_NOTES_HEIGHT) if o.outcome is Outcome.NARROWED and o.reason == level.reason}
    notes = []
    for p in _standing(log, cell, Q.PITCH):
        k = p.subject.to_key()
        moved = log.verdict(Q.GLYPH_OWNER, p.subject)
        if p.outcome is not Outcome.DECIDED or _letter_octave(p.value) != target or k not in x_of \
                or (moved is not None and isinstance(moved.value, str) and moved.value != staff.to_key()):
            continue
        notes.append((x_of[k], k, p))
    stop = min([x for x, k, _p in notes if k != key and k in signed and x > x_of[key]] or [float("inf")])
    out: List[Verdict] = []
    for x, k, p in sorted(notes, key=lambda n: n[:2]):
        if k != key and (k in signed or not x_of[key] < x < stop):
            continue
        prior = log.verdict(Q.ACCIDENTAL, p.subject)
        if prior is not None and _is_inferred(prior):
            continue                                # INFER has chosen this note's spelling (the bounded second pass): never reopened
        if prior is not None and prior.outcome is Outcome.DECIDED:
            now = str(prior.value or "natural")
        elif prior is not None and prior.candidates:
            now = str((prior.detail or {}).get("signed_alteration") or (prior.detail or {}).get("others_alteration") or prior.candidates[0].value or "natural")
        else:
            now = "natural"
        if now in ("", "n"):
            now = "natural"
        if now == want:
            continue                                # it is spelled so already: nothing is open
        basis = tuple(dict.fromkeys((level.id, p.id) + ((prior.id,) if prior is not None else ())))
        out.append(log.record(Verdict(
            id=log._next_id("vrd"), subject=p.subject, quantity=Q.ACCIDENTAL, outcome=Outcome.NARROWED, value=None, decider=_SNH.DECIDER,
            reason=_SNH.REASON_OPEN if k == key else _SNH.REASON_FOLLOWS, considered=basis, basis=basis,
            candidates=(Candidate(want, 1.0), Candidate(now, 1.0)), supersedes=prior.id if prior is not None else None,
            detail={"others_alteration": want, "strokes_alteration": now, "accidental_glyph": None, "sign_before": key, "printed": k == key,
                    "read_from": "ink", "rule": _SNH.RULE_WORDS})))
    return out


def _reopen_notes_of_sign(log: Log, cell: Subject, key: str, owner: Verdict, got: Dict[str, Any], *, decider: str, reason_open: str,
                          reason_follows: str, basis_first: Tuple[str, ...], words: str) -> List[Verdict]:
    """ROADMAP 2.690 (rules 1 and 2, both built OFF): the notes of `cell` whose STANDING spelling is the boxed sign `owner` ties to the note
    `key` -- that note and the later notes `apply_printed_accidental` carried it to -- each NARROWED between `got["others"]` and
    `got["strokes"]`. Nothing where the note's own standing spelling is not that sign's (a nearer sign, an inferred letter)."""
    sign_key = owner.subject.to_key()
    governed = [v for v in _standing(log, cell, Q.ACCIDENTAL)
                if v.outcome is Outcome.DECIDED and v.decider == "apply_printed_accidental" and v.value == got["strokes"]
                and (v.detail or {}).get("accidental_glyph") == sign_key]
    if not any(v.subject.to_key() == key for v in governed):
        return []                               # the note's standing spelling is not this sign's: nothing of this rule's to reopen
    out: List[Verdict] = []
    for v in governed:
        own = v.subject.to_key() == key
        basis = tuple(dict.fromkeys(tuple(basis_first) + (owner.id, v.id)))
        out.append(log.record(Verdict(
            id=log._next_id("vrd"), subject=v.subject, quantity=Q.ACCIDENTAL, outcome=Outcome.NARROWED, value=None,
            decider=decider, reason=reason_open if own else reason_follows, considered=basis, basis=basis,
            candidates=(Candidate(got["others"], 1.0), Candidate(got["strokes"], 1.0)),
            supersedes=v.id,
            detail={"strokes_alteration": got["strokes"], "others_alteration": got["others"], "accidental_glyph": sign_key,
                    "sign_before": key, "strokes_why": got["strokes_why"], "strokes_margin": got["strokes_margin"],
                    "ink_candidates": got["ink_candidates"], "bowl_h_sp": got.get("bowl_h_sp"), "upright_sp": got.get("upright_sp"),
                    "printed": bool((v.detail or {}).get("printed")), "read_from": "ink", "rule": words})))
    return out


def _narrow_boxed_sign_by_its_size(log: Log, owner: Verdict, reader, *, decider: str, reason_open: str, reason_follows: str,
                                   words: str) -> List[Verdict]:
    """ROADMAP 2.690 rules 2 and 3 (both built OFF; the callers return [] switched off): `reader` (a pure function of
    `sign_two_readings`) is given the tied sign's own figures and HOW MANY boxed signs are tied to its note -- it answers only for a
    note with one -- and where it names another sign the notes whose standing spelling is that sign's are reopened."""
    if owner.outcome is not Outcome.DECIDED or not isinstance(owner.value, str):
        return []
    head = Subject.from_key(owner.value)
    cell = head.at(Kind.CELL)
    if cell is None:
        return []
    tied = [o for o in _standing(log, cell, Q.ACCIDENTAL_OWNER) if o.outcome is Outcome.DECIDED and o.value == owner.value]
    got = reader(owner.detail, signs_on_the_note=len(tied))
    if got is None:
        return []
    return _reopen_notes_of_sign(log, cell, owner.value, owner, got, decider=decider, reason_open=reason_open,
                                 reason_follows=reason_follows, basis_first=(), words=words)


@rule(consequence=Consequence.NARROW_FLAT_BOWL_TOO_TALL,
      cause=Q.ACCIDENTAL_OWNER, effect=Q.ACCIDENTAL, scope=Kind.GLYPH,
      bound="Files a NARROWING only, between the flat a note's one boxed sign was read as by its strokes -- one upright and a bowl taller "
            "than a flat's -- and the other sign the detector's class names for that box, on that note and on the later notes of the SAME "
            "CELL whose standing spelling was carried from that very sign. Never decides, never moves, adds or re-pitches a note, never "
            "touches a note whose standing spelling is not that boxed sign's, never where two boxed signs are tied to the note, never "
            "where the detector names a flat too, never a key-signature mark, never leaves the cell.")
def narrow_flat_bowl_too_tall(log: Log, subject: Subject, owner: Verdict) -> List[Verdict]:
    """ROADMAP 2.690 rule 2 (switch `OMR_FLAT_BOWL_TOO_TALL`, ON since landing run 11, 2026-12-27: returns [] switched off). The strokes called this boxed sign a FLAT
    on one upright with a "bowl" far taller than a flat's bowl -- a natural or a sharp that lost an upright leaves exactly that. Where the
    detector names another sign two signs fit, so the flat `apply_printed_accidental` wrote no longer FOLLOWS: NARROWED here, chosen by INFER
    (`inferences.choose_flat_bowl_too_tall`, labelled). The figures, the nevers and the ink/box of every value: `sign_two_readings`.

    ⚠️ Registered after `apply_printed_accidental` on the same cause, so every boxed sign's spelling and carry are on the record when it
    runs (rules run one after another over all signs). A sign read from the page's ink before a later note (`apply_sign_read_before_its_note`,
    which runs after) supersedes the narrowing on that note: a nearer sign governs."""
    from . import sign_two_readings as _ST
    if not _ST.tall_bowl_enabled():
        return []
    return _narrow_boxed_sign_by_its_size(log, owner, _ST.flat_bowl_too_tall, decider=_ST.TALL_DECIDER, reason_open=_ST.TALL_REASON_OPEN,
                                          reason_follows=_ST.TALL_REASON_FOLLOWS, words=_ST.TALL_RULE_WORDS)


@rule(consequence=Consequence.NARROW_SHARP_UPRIGHTS_TOO_SHORT,
      cause=Q.ACCIDENTAL_OWNER, effect=Q.ACCIDENTAL, scope=Kind.GLYPH,
      bound="Files a NARROWING only, between the sharp a note's one boxed sign was read as by its strokes -- two level uprights shorter than "
            "a sharp's -- and the other sign the detector's class names for that box, on that note and on the later notes of the SAME CELL "
            "whose standing spelling was carried from that very sign. Never decides, never moves, adds or re-pitches a note, never touches "
            "a note whose standing spelling is not that boxed sign's, never where two boxed signs are tied to the note, never where the "
            "detector names a sharp too, never a key-signature mark, never leaves the cell.")
def narrow_sharp_uprights_too_short(log: Log, subject: Subject, owner: Verdict) -> List[Verdict]:
    """ROADMAP 2.690 rule 3 (switch `OMR_SHARP_UPRIGHTS_TOO_SHORT`, ON since landing run 11, 2026-12-27: returns [] switched off). The strokes called this boxed sign a
    SHARP on two level uprights no taller than a natural's -- a natural whose uprights lost their stagger leaves exactly that. Where the
    detector names another sign two signs fit, so the sharp `apply_printed_accidental` wrote no longer FOLLOWS: NARROWED here, chosen by
    INFER (`inferences.choose_sharp_uprights_too_short`, labelled). The figures, the nevers and the ink/box of every value:
    `sign_two_readings`. Registered after `apply_printed_accidental` on the same cause, as rule 2 is and for the same reason."""
    from . import sign_two_readings as _ST
    if not _ST.short_uprights_enabled():
        return []
    return _narrow_boxed_sign_by_its_size(log, owner, _ST.sharp_uprights_too_short, decider=_ST.SHORT_DECIDER, reason_open=_ST.SHORT_REASON_OPEN,
                                          reason_follows=_ST.SHORT_REASON_FOLLOWS, words=_ST.SHORT_RULE_WORDS)


@rule(consequence=Consequence.NAME_PART,
      cause=Q.INSTRUMENT, effect=Q.PART_NAME, scope=Kind.STAFF,
      bound="Writes a name onto a staff. Changes no note, no clef and no "
            "structure.",
      fires_unsettled=True)     # ROADMAP 2.547: a staff whose own name is unread asks its part (flag OFF: returns [] exactly as the skip did)
def name_part(log: Log, subject: Subject, instrument: Verdict) -> List[Verdict]:
    """The instrument settles, so the part gets its name.

    ⚠️ INVISIBLE TO EVERY STANDING MEASUREMENT -- musicdiff does not score
    `<part-name>` at all -- so this consequence cannot be checked by the
    metric and must be checked by the label-contradiction audit instead: a
    staff whose OWN margin label was read on THIS page, exported under a
    different name. Adjudicated over 158 firings, 0.873 the EXPORT is wrong.

    ⚠️ AND ONE WRONG SLOT RENAMES A PART ACROSS A WHOLE DOCUMENT, because a
    name is stamped per SLOT and written onto every staff of that slot on
    every page -- 93 `Tp.` staves once exported as Trumpet on one Beethoven
    run. That is why the name's `basis` carries the slot: the blast radius is
    traceable rather than merely large.
    """
    if instrument.outcome is not Outcome.DECIDED or not isinstance(instrument.value, dict) or not instrument.value.get("name"):
        # ROADMAP 2.547 (`OMR_NAMELESS_STAFF_TAKES_ITS_PARTS_NAME`, OFF -> []): the staff prints no name of its own; it is the part it continues. The
        # name the part's named staves read, only where this staff is in their clef and its slot rests on a printed name or a lineup carried
        # from one (`staff_family.name_backed`). NEVER over a name of its own, never from the staff's count or position, never a clef.
        from . import staff_family as _SF
        if not _SF.name_from_part_enabled() or log.verdict(Q.PART_NAME, subject) is not None:
            return []
        part, used = _SF.name_backed_part_on_log(log, subject)
        if not part.get("name"):
            return []
        return [_verdict(log, subject, Q.PART_NAME, part["name"], decider="name_part", reason="from_part",
                         basis=tuple(dict.fromkeys(used)))]
    name = instrument.value.get("name")
    slot = log.verdict(Q.SLOT_INDEX, subject)
    basis = (instrument.id,) + ((slot.id,) if slot is not None else ())
    return [_verdict(log, subject, Q.PART_NAME, name,
                     decider="name_part", reason="from_instrument",
                     basis=basis)]


def _standing_decided(log: Log, q: str, sub: Subject, used: List[str]):
    v = log.verdict(q, sub)
    if v is None or v.outcome is not Outcome.DECIDED:
        return None
    used.append(v.id)
    return v.value


def _instrument_of_staff(log: Log, sub: Subject, used: List[str]) -> Optional[str]:
    """ROADMAP 2.671: the staff's own decided instrument, else its part's name (`name_part`, which takes a part's name only where the
    slot rests on a printed name or a lineup carried from one)."""
    iv = _standing_decided(log, Q.INSTRUMENT, sub, used)
    if isinstance(iv, dict) and iv.get("name"):
        return str(iv["name"])
    pn = _standing_decided(log, Q.PART_NAME, sub, used)
    return pn if isinstance(pn, str) and pn else None


def _system_concert_key(log: Log, sub: Subject, used: List[str]) -> Optional[int]:
    """ROADMAP 2.671: the concert key the SYSTEM's concert-pitch staves read -- their most common decided key, None on a tie or none.
    Horns, trumpets, timpani and harp are no witness (`key_consensus.NO_SIGNATURE_CONVENTION`, `MAY_DIFFER_NOT_A_WITNESS`)."""
    from tools.omr import instruments as _I
    from tools.omr.key_consensus import MAY_DIFFER_NOT_A_WITNESS, NO_SIGNATURE_CONVENTION
    c: Counter = Counter()
    ids: List[str] = []
    for kv in log.verdicts(Q.KEY_SIGNATURE, sub.at(Kind.SYSTEM), scope=Scope.SELF_AND_DESCENDANTS):
        if kv.subject.kind is not Kind.STAFF or log.verdict(Q.KEY_SIGNATURE, kv.subject) is not kv or kv.outcome is not Outcome.DECIDED:
            continue
        if not isinstance(kv.value, int):
            continue
        name = _instrument_of_staff(log, kv.subject, ids)
        inst = _I.instrument_named(name) if name else None
        if (inst is None or inst.unpitched or inst.chromatic is None or inst.chromatic % 12 or inst.name in NO_SIGNATURE_CONVENTION
                or inst.name in MAY_DIFFER_NOT_A_WITNESS):
            continue
        c[int(kv.value)] += 1
        ids.append(kv.id)
    top = c.most_common(2)
    if not top or (len(top) == 2 and top[0][1] == top[1][1]):
        return None
    used.extend(ids)
    return top[0][0]


@rule(consequence=Consequence.CARRY_PART_TRANSPOSITION,
      cause=Q.TRANSPOSITION_NAMED, effect=Q.PART_TRANSPOSITION, scope=Kind.STAFF,
      bound="Writes one transposition onto a staff, from a pitch printed for it or for its part earlier in the score. Changes no note, "
            "no key signature, no clef and no part.",
      fires_unsettled=True)     # a staff whose own name prints no pitch takes its part's (the carry); unset its cause is never filed
def carry_part_transposition(log: Log, subject: Subject, named: Verdict) -> List[Verdict]:
    """ROADMAP 2.671 (`OMR_PART_TRANSPOSITION_FROM_ITS_NAME`, default ON, landed 2026-12-26). A part plays in the key its printed name says, and that holds
    for the same player's staff on every later system and page until the page prints another pitch for that part (FROM REFERENCES:
    Forsyth, "at a change of key the name of a new crook is inserted in the part"). It FOLLOWS: a crook holds until changed. The part is
    the staff's DECIDED slot. NEVER across parts, never past a pitch printed and not read, never where the part's staves print two
    pitches at one system (a staff naming the same instrument with NO pitch -- Litolff `Cl.` -- does not contradict one that names it),
    never from the instrument's name alone except an instrument built in one key on a staff of its own. Where a woodwind's own key
    differs from what the name says: abstain and mark. The interval is `part_transposition.INTERVALS`' row or an abstention.

    A horn whose row leaves the OCTAVE open (no alto/basso word on "in C"/"in B"; any bass-clef horn) is closed HERE, after `restate_pitch`
    has decided the written pitches (Sean 2026-12-25, "One way would be able to look at the range"): the part's own plainly read notes
    (DECIDED `Q.PITCH` from position and clef, no candidates -- never a guessed head) on every staff of the part in that same crook and
    clef, sounded under each reading, against the instrument's sounding range (`part_transposition.octave_by_range`). One reading fits:
    it follows (`octave_by_range`). The default (Adler) fits and so does the other: a LABELLED default (`octave_by_default`, written
    with a note at the part). The pure body: `part_transposition.decide_staff`.

    ROADMAP 2.740 (`OMR_OLD_HORN_NOTATION`, default ON 2026-12-31 (Sean)): a note ADJUDICATE gave to another staff, or left without an owner, is no
    witness to the range test (`move_glyph` restates its pitch only after this rule), and horns of the old notation take Sean's reading
    (`part_transposition.apply_old_notation`)."""
    from . import part_transposition as PT
    if not PT.enabled():
        return []
    used: List[str] = [named.id]
    slot = _standing_decided(log, Q.SLOT_INDEX, subject, used)
    staves = [subject]
    if isinstance(slot, int):
        for sv in log.verdicts(Q.SLOT_INDEX, subject.at(Kind.DOCUMENT), scope=Scope.SELF_AND_DESCENDANTS):
            if sv.subject == subject or log.verdict(Q.SLOT_INDEX, sv.subject) is not sv or sv.outcome is not Outcome.DECIDED or sv.value != slot:
                continue
            used.append(sv.id)
            staves.append(sv.subject)
    named_of = {}
    for st in staves:
        nv = named if st == subject else log.verdict(Q.TRANSPOSITION_NAMED, st)
        if nv is None:
            continue
        used.append(nv.id)
        named_of[st] = nv.value if nv.outcome is Outcome.DECIDED else {"pitch": None, "why": nv.reason, "label": (nv.detail or {}).get("label")}
    shared = any(_condensed(log, st, used) for st in staves) or any(_label_is_shared(n.get("label")) for n in named_of.values())

    def base(st: Subject, as_clef: Optional[str] = None, as_inside: Optional[Sequence[Optional[str]]] = None):
        mates = [((m.page or 0, m.system or 0), m.to_key(), n) for m, n in named_of.items() if m != st]
        clef = _standing_decided(log, Q.CLEF, st, used)
        kw = _standing_decided(log, Q.KEY_SIGNATURE, st, used)
        inside = [k for _x, k, _r in _clef_changes(log, st)]
        if as_clef is not None:                 # ROADMAP 2.740: the printed pitch alone, asked as a staff in one clef
            clef, inside = as_clef, list(as_inside or ())
        return PT.decide_staff(named=named_of.get(st), instrument=_instrument_of_staff(log, st, used), clef=clef if isinstance(clef, str) else None,
                               here=(st.page or 0, st.system or 0), mates=mates, key_written=kw if isinstance(kw, int) else None,
                               system_concert=_system_concert_key(log, st, used), shared=shared, clefs_inside=inside)
    value, reason, detail = base(subject)
    if reason == PT.OPEN:
        row = detail["open"]["row"]
        witnesses: List[Tuple[str, str]] = []
        owner_first, not_its_own = PT.old_notation_enabled(), 0      # ROADMAP 2.740: ownership settles before a note may witness
        for st in staves:
            got = base(st) if st != subject else (value, reason, detail)
            if got[1] != PT.OPEN or got[2]["open"]["row"] != row:
                continue
            for pv in log.verdicts(Q.PITCH, st, scope=Scope.SELF_AND_DESCENDANTS):
                if log.verdict(Q.PITCH, pv.subject) is not pv or pv.outcome is not Outcome.DECIDED or pv.candidates \
                        or pv.reason not in ("position_and_clef", "position_and_clef_change"):
                    continue
                if owner_first:
                    ov = log.verdict(Q.GLYPH_OWNER, pv.subject)     # ADJUDICATE's word, filed; `move_glyph` restates the pitch only later
                    if ov is not None and (ov.outcome is not Outcome.DECIDED or ov.value != st.to_key()):
                        not_its_own += 1
                        used.append(ov.id)
                        continue
                witnesses.append((str(pv.value), "%s/%s/%s" % (pv.subject.page, pv.subject.system, pv.subject.cell)))
        chosen, outcome, rdetail = PT.octave_by_range(witnesses, detail["open"]["candidates"], detail["open"]["default"],
                                                      PT.RANGES.get(row[0]), instrument=str(row[0]).lower())
        if owner_first:
            rdetail = dict(rdetail, left_out_not_this_staffs=not_its_own)
        detail.update(range_test=rdetail, octave=outcome)
        reason = outcome
        if chosen is not None:
            iv = detail["open"]["candidates"][chosen]
            value = {"instrument": row[0], "pitch": row[1], "register": row[2], "diatonic": iv["diatonic"], "chromatic": iv["chromatic"],
                     "octave_change": iv["octave_change"], "source": detail.get("source"), "octave": outcome, "reading": chosen,
                     "note": rdetail.get("note_words") or ("octave by default" if outcome == "octave_by_default" else None)}
    if PT.old_notation_enabled() and _instrument_of_staff(log, subject, used) == "Horn":
        # ROADMAP 2.740 (`OMR_OLD_HORN_NOTATION`, default ON 2026-12-31 (Sean)): horns of the classical and romantic periods (Sean 2026-12-29)
        ident = log.rows(Q.DOCUMENT_IDENTITY, R.DOCUMENT)
        d = (ident[-1].detail or {}) if ident else {}
        by = PT.old_notation_by(d.get("composer"), d.get("publisher"), d.get("publisher_year"))
        clef = _standing_decided(log, Q.CLEF, subject, used)
        if by is not None and isinstance(clef, str):
            used.append(ident[-1].id)
            inside = [k for _x, k, _r in _clef_changes(log, subject)]
            value, reason, detail = PT.apply_old_notation(value, reason, detail, clef=clef, clefs_inside=inside,
                                                          named=base(subject, "treble", ()), by=by)
    basis = tuple(dict.fromkeys(used))
    v = Verdict(id=log._next_id("vrd"), subject=subject, quantity=Q.PART_TRANSPOSITION,
                outcome=Outcome.DECIDED if value is not None else Outcome.ABSTAINED, value=value,
                decider="carry_part_transposition", reason=reason, considered=basis, basis=basis, detail=detail)
    return [log.record(v)]


def _label_is_shared(label: Optional[str]) -> bool:
    """ROADMAP 2.671: the margin label itself names two instruments ("Flauto II e Piccolo."): the lexicon's `condensed_with`. Read off
    the label's TEXT because the standing `Q.INSTRUMENT` (the roster's) need not carry the partner (Novello p4, measured 2026-12-25)."""
    if not label:
        return False
    from tools.omr import instruments as _I
    m = _I.lookup(str(label))
    return bool(m is not None and m.condensed_with)


def _condensed(log: Log, sub: Subject, used: List[str]) -> bool:
    """ROADMAP 2.671: the staff is printed for two instruments (its decided `Q.INSTRUMENT` names a `condensed_with` partner)."""
    iv = _standing_decided(log, Q.INSTRUMENT, sub, used)
    return bool(isinstance(iv, dict) and iv.get("condensed_with"))


@rule(consequence=Consequence.JOIN_PARTS,
      cause=Q.PART_PARTITION, effect=Q.PART_NAME, scope=Kind.DOCUMENT,
      bound="Decides which staves are the same part. Emits no music and moves "
            "no note between staves.",
      stub=True)
def join_parts(log, subject, partition) -> List[Verdict]:
    """⚠️ DECLARED STUB, and deliberately the last one.

    It is the consequence of the decision a pre-registered gate already
    falsified once: where the ordinal join REFUSES, the slot join succeeded
    and was wrong on 3 of 27 staves, grafting a horn's continuation onto a
    genuinely-tacet trumpet's slot. `adjudicate_part_partition` abstains there
    rather than joining, so there is nothing for this rule to carry -- and
    wiring it before that abstention is priced would be building on the one
    result we know to be wrong.
    """
    return []


# ─────────────────────────────────────────────────────────────────────────────
# ROADMAP 2.45. A rest refused on BOTH staves it was detected on belongs to
# whichever staff's own bar is missing it. Sean, DECISIONS 2026-09-30 (found
# on Brahms 1/i Breitkopf p1, bar 5, three printed eighth rests between
# staves 2 and 3 of system 0, `glyph/1/0/2/5/{0,3,10}` and
# `glyph/1/0/3/5/{1,0,2}`, all six refused `rest_outside_its_staff`):
#
#   *"They belong to the lower staff. I was able to determine that based on
#   the amount of voices in each of the staffs. The one above has 2 voices
#   and both the voices are accounted for. The one below has a voice that
#   crosses as they both jump up higher. If the 8th note rests didn't belong
#   to the lower staff then it would be missing a voice."*
#
# ⚠️⚠️ MANAGER CORRECTION 2026-09-30, after the first build's A/B fired zero
# times on Sean's own case. Three faults, all in the FIRST build, all fixed
# here:
#
#   1. **A staff's expected total is VOICES × bar length, not one bar
#      length.** Sean reasons per VOICE ("the one above has 2 voices and
#      both are accounted for"): a staff carrying two simultaneous voices
#      must sum to TWICE the bar, because each voice independently spans the
#      whole bar. `_voice_count` (below) reads `Q.VOICES` where decided, else
#      counts by stem direction exactly as `adjudicate_voices` (ROADMAP 2.21)
#      does at its own first rule -- two DECIDED `Q.STEM_DIRECTION`s that
#      disagree is two voices; one direction only is one voice; neither
#      decided is UNDECIDED, and this rule then abstains (rule 8) rather
#      than assume one.
#   2. **The contested rests are ONE GROUP per bar, not six independent
#      0.5-beat tests.** `_contest_group` (below) collects every glyph in
#      one cell that is ALSO refused `rest_outside_its_staff` against the
#      SAME neighbour staff, and the group's own total length (not one
#      rest's own `Q.DURATION`) is what a staff's shortfall must equal.
#      Sean's three eighth rests are one group of 1.5 beats, not three
#      separate 0.5-beat questions -- his own reasoning is about the VOICE
#      being short, not about any one rest in isolation.
#   3. **The meter it reads is whatever `Q.METER` DECIDED, never a better
#      guess.** ROADMAP 2.12h records this exact system (Brahms 1/i
#      Breitkopf p1, `system/1/0`) misreading its opening meter as `9/4`
#      where the plate prints `6/8` (with one `9/8` hemiola bar, m. 8) --
#      and on the record this item measures against, the misread persists
#      for the bar in question (§21c in FINDINGS names the bar, the printed
#      meter and the DECIDED verdict). This rule may not repair that; it is
#      a BLOCKER on this specific bar, named not built, and is why the tests
#      below exercise the mechanism with a CORRECT meter injected directly
#      (Sean's process convention: microscopic fixtures, no re-gather) rather
#      than only against the mis-metered real record.
#
# ⚠️⚠️ MANAGER CORRECTION 2026-09-30, SECOND ROUND, after the first fix's A/B
# still fired zero times -- this time correctly diagnosed as blocked by the
# meter (§21c), but the manager caught a FOURTH fault the meter blocker was
# masking: the candidate staff was required to be COMPLETE (shortfall zero),
# when it only needs to be UNABLE TO EXPLAIN THIS GROUP (its own shortfall
# not equal to the group's length). Sean's upper staff carries its own
# unrelated ~1-beat gap in the same bar; that gap must never block the lower
# staff's own exact match. Fixed: the candidate test now compares its own
# shortfall to the GROUP's length, not to zero -- see the comment at the
# call site below. Both staves matching the group (genuinely ambiguous) or
# neither matching still refuses (rule 8); one match and one unrelated
# non-match does not.
#
# ⚠️ WHY THIS READS THE BAR SUM AND NOT `Q.VOICES`'S OWN GROUPING. `Q.VOICES`
# (`adjudicators/rhythm.py`) is decided from `Q.EVENT`'s grouping, and
# `adjudicate_event` reads `Q.REST` -- a GATHER-level class fact -- never
# `Q.REST_IS_NOT_A_REST`. So a rest's own ADJUDICATE-time refusal never
# removes it from its cell's `Q.EVENT`/`Q.VOICES` computation at all: BOTH
# staves' voice splits already "see" their own local copy of the ink,
# refused or not, and the grouping cannot tell a staff that NEEDS the rest
# from one that does not. `Q.VOICES`'s own `n_voices` COUNT is still read
# (fault 1's fix) -- it is only the per-bar TOTAL that must come from
# `_bar_total_excluding_refused` (below, built from `reconcile_duration`'s
# own `_standing`/`_left_the_bar`/`_event_totals`), because that is the one
# reader in the tree that DOES respect a DECIDED `Q.REST_IS_NOT_A_REST`.
# ─────────────────────────────────────────────────────────────────────────────

#: Two floating-point bar sums (target vs. standing total) are compared
#: exactly, the same tolerance `reconcile_duration`'s own landing test uses.
REST_BAR_SUM_EPS = 1e-6


def _bar_total_excluding(log: Log, cell_subject: Subject,
                        force_exclude: frozenset) -> Optional[float]:
    """This bar's own length, RIGHT NOW: every standing duration under
    `cell_subject`, excluding anything `_left_the_bar` already took out (a
    DECIDED not-a-notehead, not-a-rest or another-staff verdict) OR named in
    `force_exclude` -- `None` where the bar cannot be summed at all (no
    standing duration, an undecided `Q.EVENT`, or a still-NARROWED note with
    no candidates).

    ⚠️ `force_exclude` EXISTS SO A GROUP IS EXCLUDED AS ONE GROUP, ORDER
    -INDEPENDENTLY. This rule runs once per GLYPH (`evaluate.run`'s own
    loop), so a group's members are visited one at a time within the same
    EVALUATE pass; `_left_the_bar` alone would report a DIFFERENT total for
    the second member visited than the first, once the first has already
    been reinstated (superseded) -- the total would silently grow mid-pass
    and the second member's own equality test would be answering a different
    question than the first member's. Naming every group member here, once,
    up front (computed from the group's members as GATHER/ADJUDICATE left
    them, never from what THIS rule has written so far this pass) keeps the
    same bar total for every member's own test regardless of visiting order.

    ⚠️ THE SAME QUESTION `reconcile_duration` ASKS, ANSWERED THE SAME WAY,
    on purpose: its own preamble (this function's body, before the landing
    search) is not restated here, it is CALLED — `_standing`, `_left_the_bar`
    and `_event_totals` are each already paid for and each already correct
    about which boxes a bar still holds.
    """
    notes = []
    for v in _standing(log, cell_subject, Q.DURATION):
        if v.outcome not in (Outcome.DECIDED, Outcome.NARROWED):
            continue
        if v.subject in force_exclude:
            continue
        if _left_the_bar(log, v.subject) is not None:
            continue
        notes.append(v)
    if not notes:
        return None
    # ROADMAP 2.162 / 2.165: THE one helper. Under `OMR_NARROWED_BAR_LENGTH_UNKNOWN` a bar holding a narrowed note has only
    # a RANGE, so it can neither show the shortfall a group fills nor rule a staff out of taking it: no total.
    return bar_length(log, cell_subject, notes).value


def _contest_group(log: Log, cell_subject: Subject, partner_key: str
                   ) -> List[Subject]:
    """Every glyph under `cell_subject` that is ITSELF refused
    `rest_outside_its_staff` (its ORIGINAL ADJUDICATE verdict, never a
    verdict this rule already wrote — `decider` excludes this rule's own
    name, so a group computed mid-pass, after an earlier sibling in the
    SAME group has already been reinstated, still names the whole original
    group) AND contests THIS SAME neighbour staff (`Q.GLYPH_BAND_DISTANCE`
    naming `partner_key`). Sean's three eighth rests are one call to this
    function, not three.
    """
    out = []
    for v in log.verdicts(Q.REST_IS_NOT_A_REST, cell_subject,
                         scope=Scope.SELF_AND_DESCENDANTS):
        if (v.outcome is not Outcome.DECIDED or v.value is not True
                or v.reason != "rest_outside_its_staff"
                or v.decider == "reinstate_rest_between_staves"):
            continue
        bands = log.rows(Q.GLYPH_BAND_DISTANCE, v.subject)
        keys = {str(r.detail.get("candidate")) for r in bands
               if r.detail and r.detail.get("candidate") is not None}
        if partner_key in keys:
            out.append(v.subject)
    return out


def _group_length(log: Log, group: Sequence[Subject]) -> Optional[float]:
    """The group's own total length, from each member's OWN `Q.DURATION` --
    `None` if any member's length is not itself settled."""
    total = 0.0
    for g in group:
        dur = log.verdict(Q.DURATION, g)
        if dur is None or dur.outcome is not Outcome.DECIDED:
            return None
        beats = (dur.value or {}).get("beats")
        if beats is None:
            return None
        total += float(beats)
    return total


def _voice_count(log: Log, cell_subject: Subject) -> Optional[int]:
    """How many voices this bar carries, read `Q.VOICES` first (2.21's own
    decision), else counted by stem direction exactly as `adjudicate_voices`
    counts it at its own first rule -- two DECIDED `Q.STEM_DIRECTION`s that
    disagree is two voices, one direction only (at least one DECIDED) is
    one voice. `None` where neither is decided (rule 8 -- this rule must
    never assume a voice count it was not given).
    """
    voices = log.verdict(Q.VOICES, cell_subject)
    if voices is not None and voices.outcome is Outcome.DECIDED:
        n = (voices.value or {}).get("n_voices")
        if isinstance(n, int) and n > 0:
            return n

    directions = set()
    for v in log.verdicts(Q.STEM_DIRECTION, cell_subject,
                         scope=Scope.SELF_AND_DESCENDANTS):
        if v.outcome is Outcome.DECIDED and _left_the_bar(log, v.subject) is None:
            directions.add(v.value)
    if "up" in directions and "down" in directions:
        return 2
    if directions:
        return 1
    return None


@rule(consequence=Consequence.REINSTATE_REST_BETWEEN_STAVES,
      cause=Q.METER, effect=Q.REST_IS_NOT_A_REST, scope=Kind.GLYPH,
      bound="Fires only on a glyph DECIDED `rest_outside_its_staff` that is "
            "also in a genuine cross-staff contest (`Q.GLYPH_BAND_DISTANCE` "
            "rows naming another staff), as part of a GROUP of such glyphs "
            "against the same neighbour. Reinstates the WHOLE GROUP on ITS "
            "OWN staff only, never moves it, and only where that staff's "
            "own (VOICE COUNT x bar length) shortfall EQUALS the group's "
            "own total length once every currently-refused glyph is "
            "excluded, AND the other contested staff's own shortfall does "
            "NOT also equal the group's length -- the other staff need not "
            "be COMPLETE, only unable to explain the SAME group. Any other "
            "shape -- no contest, an undecided voice count or candidate, "
            "a shortfall that does not match on the own staff, BOTH "
            "staves' shortfalls matching the group (ambiguous) or NEITHER "
            "matching -- changes nothing (rule 8).")
def reinstate_rest_between_staves(log: Log, subject: Subject,
                                  meter: Verdict) -> List[Verdict]:
    """A GROUP of rests doubly refused `rest_outside_its_staff` is
    reinstated on the one staff whose voice it completes.

    ⚠️ NEVER RELOCATED, NEVER DUPLICATED. Every glyph in the group already
    sits on its own staff's own cell -- the neighbour staff's padded cell
    independently detected its own twin copies, separate glyph subjects with
    their own verdicts, untouched here. Superseding each of THIS staff's own
    group members is the entire repair; the sibling copies on the other
    staff stay refused because nothing about THEM changed (that staff's own
    total is not short by this amount).

    ⚠️ SYMMETRIC BY CONSTRUCTION, NOT BY A SPECIAL CASE. This rule runs once
    per glyph, so every member of both staves' copies of one group is
    offered the same test independently, and each recomputes the SAME group
    (`_contest_group`) and the SAME two bar totals regardless of visit
    order (`_bar_total_excluding`'s `force_exclude`). Only the staff whose
    total is actually short by the group's own length reinstates; the other
    staff's own equality fails and the function returns `[]` for it.
    """
    refusal = log.verdict(Q.REST_IS_NOT_A_REST, subject)
    if (refusal is None or refusal.outcome is not Outcome.DECIDED
            or refusal.value is not True
            or refusal.reason != "rest_outside_its_staff"):
        return []

    own_key = subject.at(Kind.STAFF).to_key()
    bands = log.rows(Q.GLYPH_BAND_DISTANCE, subject)
    others = sorted({str(r.detail.get("candidate")) for r in bands
                     if r.detail and r.detail.get("candidate") is not None
                     and str(r.detail.get("candidate")) != own_key})
    if not others:
        return []          # not a cross-staff contest at all -- an ordinary
                            # off-staff refusal, untouched

    # ⚠️ ROADMAP 2.79: the meter in force at THIS bar (`_bar_beats_at`).
    bar_len = _bar_beats_at(meter, subject)
    if bar_len is None:
        return []

    own_cell = subject.at(Kind.CELL)
    own_voices = _voice_count(log, own_cell)
    if own_voices is None:
        return []           # this staff's own voice count is undecided
    own_expected = own_voices * bar_len

    for partner_key in others:
        group = _contest_group(log, own_cell, partner_key)
        if subject not in group:
            continue        # this glyph's own contest partner, not this one
        group_len = _group_length(log, group)
        if group_len is None:
            return []
        own_total = _bar_total_excluding(log, own_cell, frozenset(group))
        if own_total is None:
            return []
        own_shortfall = own_expected - own_total
        if abs(own_shortfall - group_len) > REST_BAR_SUM_EPS:
            # Zero (already complete without the group), negative (already
            # over -- something ELSE is wrong here), or a shortfall that does
            # not match the GROUP's own length: not this group's own gap.
            continue

        cand_staff = Subject.from_key(partner_key)
        cand_cell = R.cell(cand_staff.page, cand_staff.system,
                          cand_staff.staff, subject.cell)
        cand_voices = _voice_count(log, cand_cell)
        if cand_voices is None:
            return []
        cand_expected = cand_voices * bar_len
        cand_group = _contest_group(log, cand_cell, own_key)
        cand_total = _bar_total_excluding(log, cand_cell, frozenset(cand_group))
        if cand_total is None:
            return []
        cand_shortfall = cand_expected - cand_total
        # ⚠️⚠️ MANAGER CORRECTION 2026-09-30 (second round). The other staff
        # does NOT have to be COMPLETE -- it only has to be UNABLE to take
        # the group itself, i.e. ITS OWN shortfall must not also equal the
        # group's length. An unrelated gap of some OTHER size on the other
        # staff (Sean's own upper-staff ~1-beat gap, unconnected to these
        # rests) is not evidence either way and must never block the one
        # staff whose shortfall DOES match. Only when BOTH staves' own
        # shortfalls equal the group's length (genuinely ambiguous -- the
        # group could belong to either) or NEITHER does is this refused
        # (rule 8 -- a fallback never converts "cannot tell" into an
        # answer); one match and one non-match is not ambiguous.
        if abs(cand_shortfall - group_len) <= REST_BAR_SUM_EPS:
            continue

        out = Verdict(
            id=log._next_id("vrd"), subject=subject,
            quantity=Q.REST_IS_NOT_A_REST,
            outcome=Outcome.DECIDED, value=False,
            decider="reinstate_rest_between_staves",
            reason="rest_reinstated_missing_voice",
            considered=(refusal.id, meter.id),
            basis=(refusal.id, meter.id),
            detail={"own_shortfall_beats": round(own_shortfall, 6),
                    "candidate_shortfall_beats": round(cand_shortfall, 6),
                    "group_len_beats": round(group_len, 6),
                    "own_voices": own_voices, "candidate_voices": cand_voices,
                    "group": [g.to_key() for g in group],
                    "candidate": partner_key},
            supersedes=refusal.id)
        return [log.record(out)]
    return []


# ─────────────────────────────────────────────────────────────────────────────
# ROADMAP 2.68: a word and the dynamic beside it are ONE marking.
# ─────────────────────────────────────────────────────────────────────────────

#: How far apart a word and a dynamic may stand and still be one marking, in
#: staff spaces (Sean 2026-10-08: "same line, close" -- about one and a half
#: spaces, the reach `direction_text._link_dynamics` already uses).
MARKING_MAX_GAP_SPACES = 1.5


def _union_box(boxes):
    boxes = [b for b in boxes if b]
    if not boxes:
        return None
    return (min(b[0] for b in boxes), min(b[1] for b in boxes),
            max(b[2] for b in boxes), max(b[3] for b in boxes))


def _same_line(a, b) -> bool:
    """Each box's vertical centre lies inside the other's height: the two
    marks share a line of text (a `più` and the `f` beside it), where a mark a
    line higher or lower does not."""
    ca, cb = (a[1] + a[3]) / 2.0, (b[1] + b[3]) / 2.0
    return a[1] <= cb <= a[3] and b[1] <= ca <= b[3]


#: A dynamic box with at least this share of its width inside a word's box is
#: one of the WORD's letters the detector also boxed as a dynamic -- the `p` of
#: `più` (Brahms p3 staff 13: `dynamicP` 4781-4830 inside `più` 4782-4908) --
#: not a dynamic printed beside it. The reader already read that ink as part
#: of the word.
INSIDE_WORD_SHARE = 0.5


def _inside_word(d, w) -> bool:
    overlap = max(0.0, min(d[2], w[2]) - max(d[0], w[0]))
    return overlap >= INSIDE_WORD_SHARE * max(1.0, d[2] - d[0])


def _gap(a, b) -> float:
    """Horizontal distance between two boxes (0 where they overlap)."""
    return max(0.0, max(a[0], b[0]) - min(a[2], b[2]))


def _marking_words(log: Log, subject: Subject):
    out = []
    for row in log.rows(Q.DIRECTION_WORD, subject,
                        scope=Scope.SELF_AND_DESCENDANTS):
        d = row.detail or {}
        box = d.get("bbox_page_px")
        out.append({"text": str(row.value), "row": row.id,
                    "category": d.get("category"),
                    "box": tuple(float(v) for v in box) if box else None,
                    "dynamics": list(d.get("dynamics") or ()),
                    "includes": set(d.get("includes_dynamic_glyphs") or ())})
    return out


def _marking_dynamics(log: Log, dynamic: Optional[Verdict]):
    if dynamic is None or dynamic.outcome is not Outcome.DECIDED:
        return [], None
    out, spacings = [], []
    for run in (dynamic.detail or {}).get("words") or ():
        if not run.get("spelled"):
            continue
        letters = [log.row(i) for i in run.get("letters") or ()]
        letters = [r for r in letters if r is not None]
        boxes = [tuple(float(v) for v in (r.detail or {}).get("bbox_page_px"))
                 for r in letters if (r.detail or {}).get("bbox_page_px")]
        spacings += [float(r.detail["staff_spacing_px"]) for r in letters
                     if (r.detail or {}).get("staff_spacing_px")]
        out.append({"text": run.get("text"), "box": _union_box(boxes),
                    "letters": [r.id for r in letters],
                    "glyphs": {r.subject.to_key() for r in letters}})
    spacing = sorted(spacings)[len(spacings) // 2] if spacings else None
    return out, spacing


def _pair_also_reads(log: Log, subject: Subject, cause: Verdict):
    found = log.verdict(Q.DYNAMIC, subject)
    return (found.id,) if found is not None else ()


@rule(consequence=Consequence.PAIR_WORD_AND_DYNAMIC,
      cause=Q.DIRECTION, effect=Q.MARKING, scope=Kind.CELL,
      reads_beyond_cause=_pair_also_reads,
      bound="Pairs a direction word with ONE dynamic of the SAME cell: same "
            "line, nothing between, at most MARKING_MAX_GAP_SPACES apart, and "
            "only where neither could pair with anything else. Reads no ink, "
            "changes no word, no dynamic and no note; a bar with no measured "
            "spacing pairs nothing.")
def pair_word_and_dynamic(log: Log, subject: Subject,
                          direction: Verdict) -> List[Verdict]:
    """A word and the dynamic printed beside it are ONE marking (`più f`).

    Sean 2026-10-08: dynamic markings and descriptive words "only mean
    something together", and *"we may just need a later stage to take the
    words and letters in a bar and determine if they belong together and what
    that means"* -- after joining them by POSITION inside the reader invented
    `f Adagio.` and `a 2 f` (ROADMAP 2.66). Here both have already been
    decided -- the word by `adjudicate_direction`, the dynamic by
    `adjudicate_dynamic` (after OWNERSHIP, so a neighbour's dynamic is not in
    this bar) -- and the pairing FOLLOWS from where they stand: same staff
    and bar, same line, nothing printed between them (no other word or
    dynamic of the bar), at most `MARKING_MAX_GAP_SPACES` apart. Where a
    dynamic could pair with two words, or a word with two dynamics, the rule
    goes SILENT for that pair and says so (`ambiguous`): EVALUATE never picks.

    A marking the reader already read whole (`più f` from one OCR crop,
    `includes_dynamic_glyphs`) is listed as `read_together`, so this cell's
    `Q.MARKING` is the one place a consumer looks. The dynamic it includes is
    not offered to any other word.

    ⚠️ Positions are PAGE pixels on both sides (`bbox_page_px` on the word's
    row and on each letter row) -- the only frame these two share.
    """
    words = _marking_words(log, subject)
    if not words:
        return []
    dynamic = log.verdict(Q.DYNAMIC, subject)
    dyns, spacing = _marking_dynamics(log, dynamic)

    markings: List[dict] = []
    taken: set = set()
    for w in words:
        if w["dynamics"]:
            # The reader's text holds both (`piu f`): split it back into the
            # word and its dynamic token(s), in print order, so a consumer
            # writes each as its own kind inside the one marking.
            tokens = w["text"].split()
            dyn_set = {t.lower() for t in w["dynamics"]}
            word = " ".join(t for t in tokens if t.lower() not in dyn_set)
            first_dyn = next((i for i, t in enumerate(tokens)
                              if t.lower() in dyn_set), len(tokens))
            markings.append({"text": w["text"], "word": word or w["text"],
                             "dynamics": w["dynamics"], "word_row": w["row"],
                             "word_first": first_dyn > 0,
                             "dynamic_glyphs": sorted(w["includes"]),
                             # the bar's own spelled dynamic(s) this marking
                             # already holds -- not to be written twice
                             "absorbs_dynamics": [d["text"] for d in dyns
                                                  if d["glyphs"] & w["includes"]],
                             "reason": "read_together"})
            taken |= w["includes"]
    free_dyns = [d for d in dyns if not (d["glyphs"] & taken) and d["box"]]
    # A PART name (`Basso`, `Vcl.`, `a 2`) says WHO plays, not how: it never
    # takes a dynamic (the re-gather of 2026-10-09 paired `Basso p`; `a 2 f`
    # was refused for the same reason in ROADMAP 2.66).
    free_words = [w for w in words
                  if not w["dynamics"] and w["box"] and w["category"] != "part"]

    unpaired: List[dict] = []
    if spacing is None or not free_dyns or not free_words:
        why = "no_spacing" if (spacing is None and free_dyns) else "no_dynamic_beside"
        unpaired = [{"word": w["text"], "why": why} for w in free_words]
    else:
        reach = MARKING_MAX_GAP_SPACES * spacing
        others = [w["box"] for w in free_words] + [d["box"] for d in free_dyns]

        def nothing_between(a, b) -> bool:
            lo, hi = min(a[2], b[2]), max(a[0], b[0])
            return not any(o is not a and o is not b and _same_line(o, a)
                           and o[0] < hi and o[2] > lo for o in others)

        fits = {}
        for wi, w in enumerate(free_words):
            for di, d in enumerate(free_dyns):
                if _inside_word(d["box"], w["box"]):
                    continue    # one of the word's own letters, boxed as a dynamic
                if (_same_line(w["box"], d["box"])
                        and _gap(w["box"], d["box"]) <= reach
                        and nothing_between(w["box"], d["box"])):
                    fits.setdefault(wi, []).append(di)
        claimed = Counter(di for dis in fits.values() for di in dis)
        for wi, w in enumerate(free_words):
            dis = fits.get(wi, [])
            if not dis:
                unpaired.append({"word": w["text"], "why": "no_dynamic_beside"})
                continue
            if len(dis) > 1 or claimed[dis[0]] > 1:
                unpaired.append({"word": w["text"], "why": "ambiguous"})
                continue
            d = free_dyns[dis[0]]
            word_first = w["box"][0] <= d["box"][0]
            text = (f"{w['text']} {d['text']}" if word_first
                    else f"{d['text']} {w['text']}")
            markings.append({
                "text": text, "word": w["text"], "dynamics": [d["text"]],
                "word_first": word_first, "word_row": w["row"],
                "dynamic_letters": d["letters"],
                "dynamic_glyphs": sorted(d["glyphs"]),
                "absorbs_dynamics": [d["text"]],
                "gap_spaces": round(_gap(w["box"], d["box"]) / spacing, 2),
                "reason": "same_line_adjacent"})
    basis = (direction.id,) + ((dynamic.id,) if dynamic is not None else ())
    return [log.record(Verdict(
        id=log._next_id("vrd"), subject=subject, quantity=Q.MARKING,
        outcome=Outcome.DECIDED, value=[m["text"] for m in markings],
        decider="pair_word_and_dynamic",
        reason="paired" if any(m["reason"] == "same_line_adjacent"
                               for m in markings) else "none_paired",
        considered=basis, basis=basis,
        detail={"markings": markings, "unpaired": unpaired,
                "spacing_px": spacing}))]


# ──────────────────────────────────────────────────────────────────────────────
# ROADMAP 2.344 round 2: an arc between the same notes is a tie -- what each note SOUNDS settles it.
# ──────────────────────────────────────────────────────────────────────────────

#: the alterations the reader and the key write, as one spelling (`natural` is the bare letter)
_ALTERATION_KEY = {"#": "#", "sharp": "#", "b": "b", "flat": "b", "##": "##", "double-sharp": "##", "bb": "bb", "double-flat": "bb", "natural": "", "": ""}


def _cause_for_key(log: Log, head: Subject) -> Optional[Verdict]:
    """The key verdict `respell_accidental` read for this head's staff (`evaluate._cause_for`: at the staff or an ancestor)."""
    from .evaluate import _cause_for
    staff = head.at(Kind.STAFF)
    return None if staff is None else _cause_for(log, Q.KEY_SIGNATURE, staff)


def _sounding_of(log: Log, head: Subject) -> Optional[Tuple[str, int, str]]:
    """`(letter, octave, alteration)` the head SOUNDS -- its pitch as `restate_pitch` placed it, and the alteration `respell_accidental` (the key) or
    `apply_printed_accidental` (its own glyph, or one earlier in the bar) filed on it, a bare letter being a natural -- or None where that cannot be said:
    no decided pitch (a clef nobody read), an alteration of a spelling not known here, or a printed glyph decided for this head whose alteration was not read
    or that two glyphs claim with different alterations (a printed accidental is then what the engraver drew and nothing here knows what; never the key's answer
    put in its place -- CLAUDE.md rule 8)."""
    pitch = log.verdict(Q.PITCH, head)
    if pitch is None or pitch.outcome is not Outcome.DECIDED:
        return None
    lo = _letter_octave(pitch.value)
    if lo is None:
        return None
    cell = head.at(Kind.CELL)
    owned = set()
    if cell is not None:
        for ow in _standing(log, cell, Q.ACCIDENTAL_OWNER):
            if ow.outcome is Outcome.DECIDED and ow.value == head.to_key():
                owned.add((ow.detail or {}).get("alteration"))
    if owned and (len(owned) != 1 or not isinstance(next(iter(owned)), str) or not next(iter(owned))):
        return None
    acc = log.verdict(Q.ACCIDENTAL, head)
    if acc is None or acc.outcome is not Outcome.DECIDED or acc.value in (None, ""):
        # no alteration filed: the bare letter -- but only where the KEY is read (a signature nobody read leaves the note's alteration unknown, not natural) or the head's own
        # printed glyph says so
        if not owned:
            key = _cause_for_key(log, head)
            if key is None or key.outcome is not Outcome.DECIDED or not isinstance(key.value, int):
                return None
        alt = ""
    else:
        alt = _ALTERATION_KEY.get(str(acc.value))
        if alt is None:
            return None
    if owned and _ALTERATION_KEY.get(next(iter(owned))) != alt:
        return None                     # the glyph's own word and the filed alteration disagree: nothing follows
    return lo[0], lo[1], alt


def _settle_pair_by_sounding(log: Log, s_key: str, e_key: str):
    """`(kind, rule, start_sounds, stop_sounds, basis)` for two heads at ONE staff position: the same sounding pitch is a `tie`, a different one a `slur`; None where either note's
    sounding is unread or the two are not at one letter and octave (nothing then follows)."""
    head_a, head_b = Subject.from_key(s_key), Subject.from_key(e_key)
    a, b = _sounding_of(log, head_a), _sounding_of(log, head_b)
    if a is None or b is None or a[:2] != b[:2]:
        return None
    new_kind = "tie" if a == b else "slur"
    rule_name = "same_sounding_pitch" if new_kind == "tie" else "sounding_pitch_changed_by_accidental"
    basis = tuple(v.id for v in (log.verdict(Q.PITCH, head_a), log.verdict(Q.PITCH, head_b), log.verdict(Q.ACCIDENTAL, head_a), log.verdict(Q.ACCIDENTAL, head_b)) if v is not None)
    return new_kind, rule_name, a, b, basis


@rule(consequence=Consequence.SETTLE_PAGE_ARC_BY_SOUNDING,
      cause=Q.PAGE_ARC_BINDING, effect=Q.ARC_KIND, scope=Kind.PAGE,
      bound="Only a page-ink run the page pass bound at BOTH ends to two heads at one staff position whose kind it left `same_pitch_awaits_sounding`, and only where both heads' sounding "
            "pitch is read: the run becomes a WRITTEN tie (same sounding pitch) or slur (a different one). Changes no other run, adds no run, no note; where a pitch is unread the run stays "
            "abstained (EXPORT then marks it `arc: tie or slur unread`).")
def settle_page_arc_by_sounding(log: Log, subject: Subject, binding: Verdict) -> List[Verdict]:
    """The page pass's runs, settled by what their two notes sound (ROADMAP 2.344 r2) -- the same rule as `settle_arc_by_sounding`, at the unit EXPORT writes: with the page pass ON a tie
    or slur is written from its RUN (one arc, one ink), never from the detector boxes that witness it. The boxes' own verdicts are settled beside it so the two never disagree."""
    if binding.outcome is not Outcome.DECIDED:
        return []
    detail = dict(binding.detail or {})
    runs = list(detail.get("runs") or ())
    new_runs, basis, n_set = [], [], 0
    for r in runs:
        ke = r.get("kind_evidence") or {}
        if r.get("status") != "abstained" or r.get("why") != "same_pitch_awaits_sounding" or not ke.get("start") or not ke.get("stop") or ke["start"] == ke["stop"]:
            new_runs.append(r)
            continue
        settled = _settle_pair_by_sounding(log, str(ke["start"]), str(ke["stop"]))
        if settled is None:
            new_runs.append(r)
            continue
        kind, rule_name, a, b, bs = settled
        basis.extend(bs)
        n_set += 1
        new_runs.append(dict(r, status="written", kind=kind, start=ke["start"], stop=ke["stop"], relation="same", crosses_barline=ke.get("crosses_barline"),
                             rule="page_binding_" + rule_name, closest=[], settled_by="settle_page_arc_by_sounding", sounds=[list(a), list(b)]))
    if not n_set:
        return []
    value = dict(binding.value or {})
    value["written"] = int(value.get("written") or 0) + n_set
    value["abstained"] = max(0, int(value.get("abstained") or 0) - n_set)
    detail["runs"] = new_runs
    basis_t = tuple(dict.fromkeys(basis))
    return [log.record(Verdict(
        id=log._next_id("vrd"), subject=subject, quantity=Q.PAGE_ARC_BINDING, outcome=Outcome.DECIDED, value=value, decider="settle_page_arc_by_sounding", reason="bound",
        considered=basis_t, basis=basis_t, detail=detail, supersedes=binding.id))]


@rule(consequence=Consequence.SETTLE_ARC_BY_SOUNDING,
      cause=Q.ARC_KIND, effect=Q.TIE_PAIR, scope=Kind.GLYPH, fires_unsettled=True,
      bound="Only an arc whose kind ADJUDICATE left `same_pitch_awaits_sounding` (two heads at one staff position, the stop printing an accidental the start does not) and only "
            "where BOTH heads have a decided pitch and a readable alteration at one letter and octave: the same sounding pitch is a tie (its pair is the two heads), a different "
            "one a slur. Writes the arc's kind and its tie pair; adds, deletes, moves and re-pitches no note, and decides nothing where a pitch or an alteration is unread.")
def settle_arc_by_sounding(log: Log, subject: Subject, kind: Verdict) -> List[Verdict]:
    """Same position, and the notes SOUND the same -> a tie; sound two pitches -> a slur (ROADMAP 2.344 r2).

    Sean (2026-11-24): "The rule should be as simple as the same notes. And if the tie carries over to the next measure, there may or may not be an accidental but if there
    is not one, it is implied." Two noteheads at one staff position are one note when no accidental changes the pitch between them: the stop's printed accidental then
    restates what the start already sounds (the key, or an accidental earlier in its bar -- a courtesy) and the arc is a tie; where it changes the pitch (C then C-sharp) the
    arc is a slur and never a tie.

    ⚠️ WHY HERE AND NOT IN `adjudicate_arc_kind`: what the START note sounds when it prints nothing is the key's alteration or an earlier accidental in its bar -- facts
    `respell_accidental` and `apply_printed_accidental` file, after ADJUDICATE. A reading made earlier would re-derive them (a second spelling of C21) or guess. THIS FOLLOWS: it is
    asked only of an arc whose two ends ADJUDICATE bound and read at one position, and it answers from the two sounding pitches alone. Where a pitch or an alteration is unread
    it writes nothing -- the arc stays an arc, not a tie, not a slur, and EXPORT marks it (`arc: tie or slur unread`); the detector's class is never the answer.
    """
    if kind.outcome is not Outcome.ABSTAINED or kind.reason != "same_pitch_awaits_sounding":
        return []
    ends = (kind.detail or {}).get("pending_sounding") or {}
    s_key, e_key = ends.get("start"), ends.get("stop")
    if not s_key or not e_key or s_key == e_key:
        return []
    settled = _settle_pair_by_sounding(log, s_key, e_key)
    if settled is None:
        return []
    new_kind, rule_name, a, b, basis = settled
    detail = dict(kind.detail or {})
    grammar = dict(detail.get("grammar") or {})
    grammar["sounding"] = {"start": s_key, "stop": e_key, "start_sounds": list(a), "stop_sounds": list(b), "rule": rule_name}
    detail["grammar"] = grammar
    pb = dict(grammar.get("page_binding") or {})
    if pb.get("start") and pb.get("stop"):
        pb.update(kind=new_kind, rule="page_binding_" + rule_name, accidental="restated" if new_kind == "tie" else "changed")
        pb.pop("why", None)
        detail["page_binding"] = pb
        grammar["page_binding"] = pb
    out = [log.record(Verdict(
        id=log._next_id("vrd"), subject=subject, quantity=Q.ARC_KIND, outcome=Outcome.DECIDED, value=new_kind,
        decider="settle_arc_by_sounding", reason=new_kind, considered=basis, basis=basis, detail=detail,
        supersedes=kind.id))]
    if new_kind == "tie":
        prior = log.verdict(Q.TIE_PAIR, subject)
        # a pair the curve's own two bound heads name is `paired_by_page_binding` -- the one reason EXPORT keeps with the page pass on (`_retire_old_tie_pairs`: a tie is written only from
        # ink traced to its two notes); a pair read off the two-note search is the old pairing's and is treated as it is
        by_binding = pb.get("start") == s_key and pb.get("stop") == e_key
        pair = Verdict(
            id=log._next_id("vrd"), subject=subject, quantity=Q.TIE_PAIR, outcome=Outcome.DECIDED,
            value={"start": s_key, "stop": e_key}, decider="settle_arc_by_sounding", reason="paired_by_page_binding" if by_binding else "paired",
            considered=basis + (out[0].id,), basis=basis + (out[0].id,),
            detail={"curve": pb.get("curve"), "crosses_barline": pb.get("crosses_barline"), "home_staff": pb.get("home"), "sounds": list(a)},
            supersedes=prior.id if prior is not None else None)
        out.append(log.record(pair))
    return out
