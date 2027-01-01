"""The inference rules. Two so far, and they are two on purpose.

⚠️ Registered by importing this module, which `infer._ensure_rules` does
LAZILY -- so a tree carrying INFER imports nothing extra until the stage is
actually asked to run. That is part of the bypass: off means ABSENT, not
quiet.

⚠️⚠️ BOTH RULES MAKE ONE CLAIM AND DIFFER IN THEIR ENDPOINT. *An onset column
is an instant; if this note and a neighbour span the same two instants, they
are the same length.* `COLLAPSE_DURATION_BY_COLUMN` takes the case where the
second instant is another onset column; `COLLAPSE_DURATION_TO_BARLINE` takes
the case where it is the BARLINE. They share `_walk` and `_propose` so the
guards cannot drift apart, and they are nonetheless two registered rules
rather than one with a branch, because:

  * the barline case needs a guard the column case does not (a witness whose
    length came from the METER is refused), and a guard hidden behind a
    branch is a guard a later reader will not know is there; and
  * `Report.reach` is per rule, so one bucket would hide what the second
    claim actually bought.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Mapping, Optional, Sequence, Set, Tuple

from .adjudicators.rhythm import ONSET_COLUMN_TOLERANCE_SPACES, _page_x_of
from .infer import (HEAD_STEM_FROM_THE_NOTE_STEM_SWITCH, UNREAD_CARRY_SWITCH, FAR_CHORD_STEM_WALK_SWITCH, SAME_PRINT_SWITCH, SIGNED_SPELLING_SWITCH, OTHER_STAFF_SIGN_SWITCH, SIGN_FROM_ANOTHER_PART_SWITCH, SIGN_TWO_READINGS_SWITCH, SIGN_AT_NOTES_HEIGHT_SWITCH, FLAT_BOWL_TOO_TALL_SWITCH, SHARP_UPRIGHTS_TOO_SHORT_SWITCH, ONE_DYNAMIC_READ_WHOLE_SWITCH, FLAGS_FROM_INK_SWITCH, OTHERS_PRINT_DOT_SWITCH, ALWAYS_ON, carried_meter_fix_enabled, ledger_owner_heads_enabled, NARROWED_BAR_SWITCH, DYNAMIC_INK_PICK_SWITCH, Inference, PART_KEY_SWITCH, Proposal, independent_groups, rule)
# ⚠️ PRIVATE, SAME MODULE FAMILY (matches `log._next_id` elsewhere in this
# stage, the SLF001 case): `_admit`'s own candidate-membership check for a
# NARROWED prior is exactly the test roadmap 2.10b's declines need to make
# BEFORE proposing, so a value the reader never admitted reads as a named
# decline here rather than a `ValueNotAdmitted` crash in the harness.
from .infer import _candidate_values, _same_value  # noqa: SLF001,E501
from . import record as R
from .record import Kind, Log, Outcome, Q, Scope, Subject, Verdict

# ─────────────────────────────────────────────────────────────────────────────
# Collapse a narrowed duration by the COLUMN — the sideways rule
# ─────────────────────────────────────────────────────────────────────────────

#: How many INDEPENDENT witnesses must agree before a narrowing is collapsed.
#:
#: ⚠️ INDEPENDENT, counted by `infer.independent_groups`, never merely
#: DISTINCT. Two staves whose duration verdicts reach a shared provenance row
#: are one signal, and hazard (b) is precisely that counting them as two is
#: invisible unless somebody computes it.
#:
#: ⚠️⚠️ THIS CONSTANT IS NOT MEASURED AND SAYS SO. It is 2 because one
#: witness is not corroboration -- the same floor `ONSET_COLUMN_MIN_WITNESSES`
#: uses for forming a column at all, and imported nowhere from because it is a
#: different question (forming vs believing). What carries the weight here is
#: not the floor but the UNANIMITY requirement below: a single dissenting
#: witness refuses the whole inference. Do not raise this to buy precision
#: without measuring what it costs in reach.
COLUMN_MIN_INDEPENDENT_WITNESSES = 2


def _events_with_x(log: Log, system: Subject) -> Dict[Tuple[int, int], List[dict]]:
    """(staff, cell) -> that bar's events, sorted by page x, each with `x`.

    ⚠️ `Q.EVENT` IS CONSUMED, NOT REDONE. Within-staff simultaneity is already
    decided per cell under a tolerance measured off that bar's own noteheads;
    re-clustering the glyphs here would answer the same question twice and let
    the two answers disagree -- which is `adjudicate_onset_column`'s own stated
    discipline, inherited rather than re-derived.

    ⚠️ A glyph with no PAGE frame is dropped, never fallen back to its
    canonical x. A canonical x is measured inside one rescaled cell, so two
    staves' canonical frames coincide BY CONSTRUCTION and agreeing there is
    evidence of nothing -- the fault that made `Q.ONSET_COLUMN` report 1,062
    columns of nothing.
    """
    boxes = _page_x_of(log.rows(Q.GLYPH_BOX, system,
                                scope=Scope.SELF_AND_DESCENDANTS))

    # ⚠️⚠️ A CELL IS A CROP, AND ITS INK IS NOT ALL ITS OWN. The measure cell
    # is padded 4 staff spaces (6 where the neighbour is far), and on a
    # conductor's page that pad reaches the next staff's ink, so the detector
    # fires on the neighbour's notes inside this staff's crop. `glyph/p/s/9/c/5`
    # means "the 5th detection in staff 9's cell-c crop", never "a note
    # belonging to staff 9" -- and `adjudicate_glyph_owner` is the decision
    # that settles which. Until 2026-09-23 these rules did not ask: they took
    # every glyph in the crop as the staff's own and borrowed a length from
    # that staff's neighbours for ink another staff owns.
    #
    # Measured on the Litolff shared record: of 16 inferences, 2 stood on a
    # glyph ownership had already awarded elsewhere. On `glyph/4/0/9/5/7` the
    # record says `staff/4/0/10` (Basso) and the rule inferred 0.25 from
    # VIOLONCELLO's column structure; Sean read the print as a Basso eighth and
    # the reference encoding agrees (`[0.5, 0.5, 0.5]`).
    #
    # ⚠️ THE LOSER IS DROPPED, NOT RELOCATED (CLAUDE.md §10: "a resolved
    # contest DROPS the loser -- it never relocates it"). Moving the glyph into
    # the winner's bar would be a second ownership decision taken by a
    # duration rule, which is not its to take.
    #
    # ⚠️ SILENCE IS NOT A VERDICT. A glyph with NO `Q.GLYPH_OWNER` verdict was
    # never contested -- `adjudicate_glyph_owner`'s domain is the CONTESTED
    # population -- so the detection cell is the only claim there is and the
    # glyph is kept. 13 of the same 16 are in that state; widening the domain
    # is `subjects_from`'s question and not this rule's.
    owner_of: Dict[str, str] = {}
    for ov in log.verdicts(Q.GLYPH_OWNER, system,
                           scope=Scope.SELF_AND_DESCENDANTS):
        if isinstance(ov.value, str):
            owner_of[ov.subject.to_key()] = ov.value

    def _owned_here(staff: int, cell: int, g: int) -> bool:
        sub = R.glyph(system.page, system.system, staff, cell, g)
        owner = owner_of.get(sub.to_key())
        if owner is None:
            return True                       # never contested: keep
        return owner == R.staff(system.page, system.system, staff).to_key()

    out: Dict[Tuple[int, int], List[dict]] = {}
    for v in log.verdicts(Q.EVENT, system, scope=Scope.SELF_AND_DESCENDANTS):
        sub = v.subject
        if sub.cell is None or sub.staff is None or not isinstance(v.value, dict):
            continue
        for e in v.value.get("events", ()):
            glyphs = [g for g in e.get("glyphs", ())
                      if (sub.staff, sub.cell, g) in boxes
                      and _owned_here(sub.staff, sub.cell, g)]
            if not glyphs:
                continue
            xs = [boxes[(sub.staff, sub.cell, g)] for g in glyphs]
            out.setdefault((sub.staff, sub.cell), []).append(
                {"x": sum(xs) / len(xs), "glyphs": glyphs})
    for key in out:
        out[key].sort(key=lambda e: e["x"])
    return out


def _column_index(columns: Sequence[dict], x: float,
                  tol_px: float) -> Optional[int]:
    """Which column an event stands in, or None.

    ⚠️ A LOOKUP INTO A PARTITION SOMEBODY ELSE MADE, NOT A RE-CLUSTERING.
    The columns were built from exactly these points, so every point lies
    within `tol` of its own column's centre; nearest-centre-within-tolerance
    recovers that assignment. A point that matches NOTHING is returned as None
    rather than snapped to the closest column -- if the two disagree, that is
    a fact worth reporting, not one to paper over. `probe/reach.py` counts
    them.
    """
    best, best_d = None, None
    for i, c in enumerate(columns):
        d = abs(x - float(c["x_page"]))
        if d <= tol_px and (best_d is None or d < best_d):
            best, best_d = i, d
    return best


def _event_beats(log: Log, staff: int, cell: int, system: Subject,
                 glyphs: Sequence[int]) -> Tuple[Optional[float], Tuple[str, ...]]:
    """The DECIDED sounding length of one event, and the verdicts behind it.

    ⚠️ Every glyph of the event must be DECIDED and they must agree. A chord
    whose members disagree about their own length is not a witness to
    anything, and taking a majority inside it here would be a tie-break --
    which is the one thing the stage boundary says belongs in a rule that
    declares it, not in a helper.
    """
    beats: Optional[float] = None
    ids: List[str] = []
    for g in glyphs:
        sub = Subject(Kind.GLYPH, page=system.page, system=system.system,
                      staff=staff, cell=cell, glyph=g)
        v = log.verdict(Q.DURATION, sub)
        if v is None or v.outcome is not Outcome.DECIDED:
            return None, ()
        if not isinstance(v.value, dict):
            return None, ()
        b = v.value.get("beats")
        if b is None:
            return None, ()
        b = float(b)
        if beats is None:
            beats = b
        elif abs(beats - b) > 1e-9:
            return None, ()
        ids.append(v.id)
    return beats, tuple(ids)

# ─────────────────────────────────────────────────────────────────────────────
# The walk — ONE traversal, shared by both rules
# ─────────────────────────────────────────────────────────────────────────────


@dataclass(frozen=True)
class _Span:
    """One NARROWED note, the stretch of time it occupies, and its bar.

    ⚠️ `end` IS THE WHOLE DIFFERENCE BETWEEN THE TWO RULES. An integer is the
    column index of this staff's own next onset; `None` means there is no
    further onset in the bar, so the note runs to the BARLINE. Everything
    else about the two claims is identical, which is why one walk serves both
    and the endpoint is a field rather than a fork in the traversal.
    """

    sub: Subject
    prior: Verdict
    staff: int
    cell: int
    k: int
    #: This note's endpoint, as `(next_column, no_events_follow)`.
    #:
    #: ⚠️⚠️ THREE STATES, NOT TWO, AND THE THIRD IS WHY THIS IS A PAIR.
    #:   `(m, False)`     -> it ends at onset column m.
    #:   `(None, True)`   -> nothing follows it in the bar: the BARLINE.
    #:   `(None, False)`  -> something follows it and that something landed
    #:                       in NO column, so where this note ends is
    #:                       UNKNOWN and both rules must decline.
    #: The first draft collapsed the last two, because it derived "runs to
    #: the barline" from *no later COLUMNED event* rather than from *no later
    #: event*. An event that misses every column centre by more than the
    #: tolerance is dropped by `_column_index` -- `probe/reach.py` counts
    #: them on the real page -- so that draft would have called a note
    #: barline-bound while an undetected-column event sat after it, and then
    #: borrowed a neighbour's whole-bar length for a note that is not whole.
    endpoint: Tuple[Optional[int], bool]
    at_col: Dict[int, Dict[int, dict]]
    #: (staff, column) -> that staff's endpoint pair, same three states.
    endpoints: Dict[Tuple[int, int], Tuple[Optional[int], bool]]
    col_v: Verdict
    bar: dict

    @property
    def end(self) -> Optional[int]:
        """The column this note ends at, or None for the barline/unknown."""
        return self.endpoint[0]

    @property
    def runs_to_barline(self) -> bool:
        return self.endpoint == (None, True)

    @property
    def endpoint_is_unknown(self) -> bool:
        """Something follows, and it landed in no column."""
        return self.endpoint == (None, False)


def _walk(log: Log, system: Subject) -> List[_Span]:
    """Every narrowed duration on this system that stands in a known column.

    ⚠️ IT DECIDES NOTHING AND REFUSES NOTHING ABOUT THE ENDPOINT. Both
    endpoints come back and each rule filters for its own, so the two reach
    numbers are taken from one population and are therefore comparable --
    which they would not be if each rule did its own traversal.
    """
    col_v = log.verdict(Q.ONSET_COLUMN, system)
    if col_v is None or col_v.outcome is not Outcome.DECIDED:
        return []
    spacing = (col_v.detail or {}).get("staff_spacing_px")
    if not spacing:
        return []
    # ⚠️ The unit is the COLUMN VERDICT'S OWN, read off its detail rather than
    # re-measured, so the lookup cannot drift from the partition it looks into.
    tol_px = float(spacing) * ONSET_COLUMN_TOLERANCE_SPACES

    bars = {int(b["measure"]): b for b in (col_v.value or {}).get("bars", ())
            if "columns" in b}
    if not bars:
        return []

    events = _events_with_x(log, system)
    out: List[_Span] = []

    for (staff, cell), evs in sorted(events.items()):
        bar = bars.get(cell)
        if bar is None:
            continue
        columns = sorted(bar["columns"], key=lambda c: float(c["x_page"]))
        # every staff's events in this bar, keyed by column index
        at_col: Dict[int, Dict[int, dict]] = {}
        endpoints: Dict[Tuple[int, int], Tuple[Optional[int], bool]] = {}
        for (st2, c2), evs2 in events.items():
            if c2 != cell:
                continue
            idx = [(_column_index(columns, e["x"], tol_px), e) for e in evs2]
            for pos, (ci, e) in enumerate(idx):
                if ci is None:
                    continue
                at_col.setdefault(ci, {})[st2] = e
                # Where THIS staff's note ends, in three states -- see
                # `_Span.endpoint`. `follow` is the next COLUMNED event;
                # `nothing_follows` is the stronger fact that there is no
                # further event of any kind, which is the only thing that
                # licenses calling this note barline-bound.
                later = idx[pos + 1:]
                follow = next((ci2 for ci2, _e in later if ci2 is not None),
                              None)
                endpoints[(st2, ci)] = (follow, not later)

        for e in evs:
            k = _column_index(columns, e["x"], tol_px)
            if k is None:
                continue
            # ⚠️⚠️ THE NEXT ONSET, NOT THE NEXT COLUMN, AND THE FIRST DRAFT HAD
            # IT WRONG. A column is an instant on the SYSTEM, so a staff
            # playing a half note while its neighbours play eighths SKIPS
            # several columns — and requiring `k + 1` therefore only ever
            # admitted the staff with the finest subdivision in the bar, which
            # is the staff least likely to have been narrowed in the first
            # place. Measured on Litolff Beethoven 5 p1-4: **335 of 356
            # narrowed durations stopped here**, and only 191 of those had no
            # next onset at all — the other 144 simply jumped.
            #
            # The claim never needed adjacency. It needs the WITNESS TO END
            # WHERE THIS NOTE ENDS: if both go from column k to column m, the
            # stretch of time is the same one for both, whatever lies between.
            # `k + 1` is just the special case m == k + 1.
            endpoint = endpoints.get((staff, k), (None, False))
            for g in e["glyphs"]:
                sub = Subject(Kind.GLYPH, page=system.page,
                              system=system.system, staff=staff, cell=cell,
                              glyph=g)
                prior = log.verdict(Q.DURATION, sub)
                if prior is None or prior.outcome is not Outcome.NARROWED:
                    continue
                out.append(_Span(sub=sub, prior=prior, staff=staff,
                                 cell=cell, k=k, endpoint=endpoint,
                                 at_col=at_col, endpoints=endpoints,
                                 col_v=col_v, bar=bar))
    return out


# ─────────────────────────────────────────────────────────────────────────────
# Rule 1 — the second instant is another ONSET COLUMN
# ─────────────────────────────────────────────────────────────────────────────


@rule(
    inference=Inference.COLLAPSE_DURATION_BY_COLUMN,
    target=Q.DURATION,
    # ⚠️⚠️ THE READS LIST IS LOAD-BEARING FOR THE SELF-CHECK, not decoration.
    # `Q.METER` is NOT here and must not be: the moment this rule reads the
    # meter or a bar sum, `probe/bar_fill.py` stops being an independent
    # invariant and becomes the quantity this rule optimises -- the fault
    # CLAUDE.md records against the tie-pairing repair. `infer.scoring_conflict`
    # computes the overlap and `probe/self_check.py` REFUSES to print a score
    # when it is non-empty.
    reads=(Q.ONSET_COLUMN, Q.EVENT, Q.DURATION, Q.GLYPH_BOX, Q.GLYPH_OWNER),
    scope=Kind.SYSTEM,
    sideways=True,
    bound=(
        "It collapses a NARROWED duration to one of that reader's OWN "
        "candidates and nothing else; it acts only on an event that stands in "
        "a corroborated onset column k and has a next onset at some column m "
        "IN THE SAME BAR, and only on witnesses that span that same k to m; "
        "every independent witness must agree on one length, and one dissenter "
        "refuses the whole inference; where two candidates carry that length "
        "it refuses rather than choosing. It writes at most one verdict per "
        "glyph and reads no value it has written."),
    why_witnesses_are_independent=(
        "Each witness is a DIFFERENT STAFF's reading of DIFFERENT INK, and "
        "that is checked rather than asserted: `independent_groups` "
        "partitions the witness verdicts by whether their provenance closures "
        "intersect, so two staves resting on a shared row count once. ⚠️ It "
        "is ONE-SIDED -- disjoint closures prove the rows differ, they do NOT "
        "prove the readings fail independently, and two staves of one badly "
        "printed page share no row and still degrade together."),
)
def collapse_duration_by_column(log: Log, system: Subject) -> List[Proposal]:
    """A narrowed duration, settled by what the OTHER staves say.

    ⚠️⚠️ THIS IS THE THING `EVALUATE` STRUCTURALLY CANNOT DO. Every
    consequence is `cause -> effect`, vertical, from a settled decision down
    to what depends on it -- so a bar sitting in a system with eleven other
    staves playing the same stretch of time has eleven readings of it that no
    consequence may look at. Sean's efficiency argument (*"we don't need much
    info from a particular symbol because we have what we need elsewhere"*) is
    entirely horizontal, and until this rule there was nowhere for it to live.

    **The claim, stated so it can be argued with.** An onset column is an
    instant. If this staff's event stands at column k and its own next event
    stands at column m, then this note sounds for exactly the gap between
    those two instants. If a NEIGHBOURING staff also goes k -> m and its note
    there is DECIDED at d, then the gap IS d -- so this note is d too.

    ⚠️ **m, NOT k+1**, and the first draft got that wrong in a way worth
    keeping: a column is an instant on the SYSTEM, so a staff playing a half
    note while its neighbours play eighths skips columns, and adjacency
    admitted only the finest-subdivided staff in each bar. Measured, that cost
    335 of 356. See the comment at the `end` lookup in `_walk`.

    ⚠️ IT IS NOT ENTAILMENT AND THAT IS WHY IT IS HERE AND NOT IN EVALUATE.
    Three ways it can be wrong, all real: the note may be followed by a rest
    the detector never read, so its own next EVENT is not its end; the column
    grouping may have merged two instants; and a tie or a held note can cross
    a column without a new onset. Each makes the answer BEST rather than
    FORCED, which is this stage's whole remit -- and each is why the verdict
    is labelled.

    ⚠️ IT NEVER READS THE METER OR A BAR SUM. Not an accident: a bar-sum
    arbiter falls silent exactly where the reading is worst (*the bars are not
    an independent umpire over a bad reading*), and it would also make
    `bar_fill.py` -- the only self-check this stage has that needs no truth
    file -- a measurement of the quantity the rule optimises.
    """
    out: List[Proposal] = []
    for span in _walk(log, system):
        if span.end is None:
            # Either it runs to the BARLINE -- which is
            # `collapse_duration_to_barline`'s population, and needs a guard
            # this rule does not carry -- or its endpoint is UNKNOWN, which
            # is nobody's population.
            continue
        p = _propose(log, system, span,
                     reason="the_neighbours_name_this_gap")
        if p is not None:
            out.append(p)
    return out


# ─────────────────────────────────────────────────────────────────────────────
# Rule 2 — the second instant is the BARLINE
# ─────────────────────────────────────────────────────────────────────────────


@rule(
    inference=Inference.COLLAPSE_DURATION_TO_BARLINE,
    target=Q.DURATION,
    # ⚠️⚠️ `Q.METER` IS ABSENT HERE TOO, AND FOR THIS RULE THAT IS A CLAIM
    # THAT HAD TO BE EARNED RATHER THAN DECLARED. A note running to the
    # barline has the BAR's length, and the bar's length is the meter -- so
    # the obvious way to reach this population is to read `Q.METER`, and that
    # is exactly what would make `probe/bar_fill.py` a measurement of the
    # quantity this rule optimises. This rule never reads it. It borrows a
    # NEIGHBOUR'S READING of the same stretch of time, and refuses any
    # neighbour whose own reading came from the meter -- see
    # `_witness_is_meter_derived`. `infer.scoring_conflict` stays empty and
    # the self-check stays legitimate.
    reads=(Q.ONSET_COLUMN, Q.EVENT, Q.DURATION, Q.GLYPH_BOX, Q.GLYPH_OWNER),
    scope=Kind.SYSTEM,
    sideways=True,
    bound=(
        "It collapses a NARROWED duration to one of that reader's OWN "
        "candidates and nothing else; it acts only on an event that stands in "
        "a corroborated onset column k and has NO further onset in its bar, "
        "so it runs to the barline; its witnesses are the other staves "
        "standing at that same column k that ALSO have no further onset, so "
        "they run to the SAME barline; a witness whose own length reaches "
        "`Q.METER` through its provenance closure is REFUSED, so no borrowed "
        "length is one the meter handed out; every independent witness must "
        "agree on one length, one dissenter refuses the whole inference, and "
        "where two candidates carry that length it refuses rather than "
        "choosing. It writes at most one verdict per glyph and reads no value "
        "it has written."),
    why_witnesses_are_independent=(
        "Each witness is a DIFFERENT STAFF's reading of DIFFERENT INK, "
        "checked by `independent_groups` against the provenance closures -- "
        "plus a SECOND refusal this rule needs and the column rule does not: "
        "a witness whose closure contains `Q.METER` is dropped, because a "
        "length the meter handed out is not a reading and borrowing it would "
        "launder the meter into an answer this rule claims not to read. "
        "⚠️ BOTH TESTS ARE ONE-SIDED, and here there is a NAMED correlation "
        "neither can see: the subject and its witness take their barline from "
        "the SAME CELL SEGMENTATION, so a bar cut in the wrong place is wrong "
        "for both together. That is the CONVENTION correlation CLAUDE.md "
        "records as real and unquantified, and it is one of the reasons this "
        "answer is BEST rather than FORCED."),
)
def collapse_duration_to_barline(log: Log, system: Subject) -> List[Proposal]:
    """The last note of a bar, settled by a neighbour that ends where it ends.

    ⚠️⚠️ THIS IS THE BIGGEST BUCKET IN THE FIRST RULE'S FUNNEL, AND IT WAS
    OUT OF REACH BY DESIGN RATHER THAN BY ACCIDENT. Measured on Litolff
    Beethoven 5 p1-4, **191 of 357 narrowed durations have no next onset in
    their bar** -- more than half the population, and the first rule declines
    every one of them with a comment saying why: *"its length is the bar's --
    which is the meter, which this rule may not read"*.

    **That reasoning is right about the METER and wrong about the NEIGHBOUR.**
    The note's length is indeed the gap from column k to the barline. But we
    do not have to compute that gap from the meter to know it: if a
    neighbouring staff ALSO stands at column k, ALSO has no further onset in
    the bar, and its note there is DECIDED at d, then that staff has already
    measured the same gap and called it d. The barline is a system-wide
    event, so both notes end at the same instant. The claim is the first
    rule's, with the barline standing in for column m.

    ⚠️⚠️ THE GUARD THAT MAKES IT LEGAL. A witness's length is only evidence
    if the witness READ it. Two consequences in this pipeline hand a duration
    out FROM the meter -- `size_measure_rest` (a lone whole rest takes the
    bar's length) and `reconcile_duration` (a bar that does not sum is
    re-read until it does) -- and both put the meter row in their `basis`.
    Borrowing such a length would be reading `Q.METER` through a proxy: the
    value would be meter-derived while `reads` truthfully said it was not,
    `infer.scoring_conflict` would report clean, and `bar_fill.py` would
    quietly become a measurement of this rule's own output. So a witness
    whose provenance closure contains `Q.METER` is refused, by
    `Log.quantities_in_closure` -- the same primitive `adjudicate.py` already
    uses for circularity, not a new mechanism.

    ⚠️ IT IS STILL NOT ENTAILMENT. Every hazard the first rule lists applies
    -- an unread rest, a merged column, a tie crossing without a new onset --
    and this rule adds one of its own: **the two staves share a barline
    because they share a cell segmentation**, so a mis-cut bar is mis-cut for
    witness and subject alike. That correlation is invisible to the closure
    test, is declared in `why_witnesses_are_independent`, and is why the
    answer is labelled.
    """
    out: List[Proposal] = []
    for span in _walk(log, system):
        if not span.runs_to_barline:
            # ⚠️ Two different exclusions and only one of them is rule 1's.
            # `span.end is not None` is the column case; `endpoint_is_unknown`
            # is a note followed by an event that landed in NO column, where
            # nobody knows when this note stops. Declining it is the whole
            # reason the endpoint is a pair.
            continue
        p = _propose(log, system, span,
                     reason="the_neighbours_run_to_the_same_barline",
                     meter_free_witnesses=True)
        if p is not None:
            out.append(p)
    return out


# ─────────────────────────────────────────────────────────────────────────────
# The witness gathering — ONE path, both rules
# ─────────────────────────────────────────────────────────────────────────────


def _witness_is_meter_derived(log: Log, verdict_ids: Sequence[str]) -> bool:
    """True if any of these duration verdicts reached its value via the METER.

    ⚠️⚠️ THE GUARD THAT LETS `collapse_duration_to_barline` EXIST WITHOUT
    READING `Q.METER`. `size_measure_rest` and `reconcile_duration` both put
    the meter verdict in their `basis`, so a length they handed out carries
    `Q.METER` in its provenance closure and a length the reader READ does
    not. Borrowing the former would put a meter-derived number into an answer
    whose `reads` list truthfully says it never read the meter -- the value
    would be laundered, `infer.scoring_conflict` would report clean, and
    `probe/bar_fill.py` would silently become a measurement of this rule's
    own output rather than an independent invariant.

    ⚠️ `Log.quantities_in_closure` IS BORROWED, NOT INVENTED: `adjudicate.py`
    already uses exactly this primitive for its circularity filter. A second
    implementation of provenance-walking would be a second thing to keep in
    agreement with the first.
    """
    return any(Q.METER in log.quantities_in_closure(vid) for vid in verdict_ids)


def _propose(log: Log, system: Subject, span: _Span, *, reason: str,
             meter_free_witnesses: bool = False) -> Optional[Proposal]:
    """Gather the witnesses for one narrowed glyph and propose, or not.

    ⚠️ A witness must begin at column `k` AND END WHERE THIS NOTE ENDS -- the
    same two instants. `span.end` carries the endpoint for both rules: a
    column index, or `None` for the barline. A witness that ends anywhere
    else is measuring a different stretch of time and is not a witness to
    this note's length at all.

    ⚠️ ONE FUNCTION FOR BOTH RULES ON PURPOSE. Every guard below -- unanimity,
    independence, the single-candidate requirement -- then runs for both
    claims with no chance of one rule's version drifting from the other's.
    The only difference either rule may express is `meter_free_witnesses`,
    and it is a refusal, so it can only ever make a rule speak LESS.
    """
    prior = span.prior
    votes: Dict[float, List[str]] = {}
    witness_ids: List[str] = []
    refused_meter_derived = 0

    for st2, e2 in sorted(span.at_col.get(span.k, {}).items()):
        if st2 == span.staff:
            continue
        if span.endpoints.get((st2, span.k)) != span.endpoint:
            # ⚠️ THE WHOLE PAIR, not just the column, so a witness that runs
            # to the barline is never matched against one that stops at a
            # column and vice versa.
            #
            # ⚠️⚠️ IT DOES NOT ALSO EXCLUDE THE UNKNOWN-ENDPOINT CASE, AND AN
            # EARLIER COMMENT HERE CLAIMED IT DID. Two unknown endpoints
            # compare EQUAL as `(None, False)`, so this test would happily
            # pair them. What actually keeps them apart is one layer up:
            # BOTH rules exclude an unknown SUBJECT before calling this, so
            # `_propose` is never reached with one. The exclusion is real and
            # this line is not where it lives -- and a comment claiming a
            # guard that sits elsewhere is how an unreachable branch gets
            # read as a live one.
            continue
        beats, ids = _event_beats(log, st2, span.cell, system, e2["glyphs"])
        if beats is None:
            continue
        if meter_free_witnesses and _witness_is_meter_derived(log, ids):
            # ⚠️ Its length came from the meter, so it is not a READING of
            # this gap and borrowing it would read `Q.METER` by proxy.
            refused_meter_derived += 1
            continue
        votes.setdefault(beats, []).extend(ids)
        witness_ids.extend(ids)

    if not votes:
        return None
    if len(votes) > 1:
        # ⚠️ ONE DISSENTER REFUSES THE WHOLE INFERENCE. A majority here would
        # be a tie-break on an uncalibrated count, and the disagreement is
        # itself the more useful fact: it says these staves did not read the
        # same bar.
        return None

    beats = next(iter(votes))
    groups = independent_groups(log, tuple(witness_ids))
    if len(groups) < COLUMN_MIN_INDEPENDENT_WITNESSES:
        return None

    matching = [c for c in (prior.candidates or ())
                if isinstance(c.value, dict)
                and c.value.get("beats") is not None
                and abs(float(c.value["beats"]) - beats) < 1e-9]
    if len(matching) != 1:
        # ⚠️ NONE: the neighbours name a length this reader never admitted, so
        # the reader and the neighbours disagree and the narrowing stands.
        # MORE THAN ONE: two spellings of one length, and choosing between
        # them would be a tie-break -- `reconcile_duration`'s own uniqueness
        # rule, arriving one stage later.
        return None

    return Proposal(
        subject=span.sub,
        value=matching[0].value,
        reason=reason,
        basis=(span.col_v.id,) + tuple(witness_ids),
        witnesses=tuple(witness_ids),
        detail={
            "beats": beats,
            "column": span.k,
            "measure": span.cell,
            # ⚠️ `None` HERE MEANS THE BARLINE and is not a missing value.
            # Reported so a reader of the record can tell the two claims
            # apart without consulting the rule name.
            "ends_at_column": span.end,
            "runs_to_barline": span.runs_to_barline,
            "witness_staves": sorted(
                st for st in span.at_col.get(span.k, {}) if st != span.staff),
            # ⚠️⚠️ THE FLAG AND THE COUNT, BECAUSE A LONE ZERO IS AMBIGUOUS
            # IN EXACTLY THE WAY THIS REPOSITORY KEEPS PAYING FOR. "this rule
            # checked and refused nobody" and "this rule does not check" are
            # different facts and both render as 0. The flag separates them;
            # the count is written even when zero so an absent key never
            # stands for either. Same lesson as
            # `empty_bars_padded_without_meter`, which was incremented only
            # on the bad branch and so vanished from the report exactly when
            # everything was fine.
            "refuses_meter_derived_witnesses": meter_free_witnesses,
            "witnesses_refused_meter_derived": refused_meter_derived,
            "n_candidates_before": len(prior.candidates or ()),
            # ⚠️ REPORTED, NEVER THE REASON. See hazard (a): `support` is in
            # the reader's own units and is not a probability. It is here so a
            # human can see whether the inference agreed with the reader's own
            # ordering -- which is a diagnostic, not a justification.
            "chosen_candidate_support": matching[0].support,
            "was_readers_top_candidate": bool(
                prior.candidates and prior.candidates[0].value
                is matching[0].value),
            "events_per_space": span.bar.get("events_per_space"),
        },
    )


# ─────────────────────────────────────────────────────────────────────────────
# Rule 3 — the unnamed block at the foot of a system
# ─────────────────────────────────────────────────────────────────────────────

#: The two canonical instrument NAMES a condensed low-string staff can be.
#: ⚠️ NAMES, NOT A WORD LIST OVER MARGIN TEXT. `Q.INSTRUMENT.value["name"]`
#: is already `instruments.Instrument.name` -- the canonical spelling
#: `_reference_instruments` (identity.py) reads off the reference's OWN
#: `Q.INSTRUMENT` verdicts -- so this is a comparison of two already-resolved
#: facts, never a second lexicon.
_CELLO_NAME = "Cello"
_CONTRABASS_NAME = "Contrabass"


def _reference_instrument_names(log: Log, ref_system: Subject) -> Dict[int, str]:
    """`{staff ordinal on ref_system: instrument name}`.

    ⚠️ THE SAME READ `identity._reference_instruments` MAKES, over a `Log`
    rather than an `Evidence`, because `_place_in_family_block` already ran
    in ADJUDICATE and this rule never gets an `Evidence` for that system's
    subject. Re-deriving the name from a label string here would be a second
    resolution of a question `adjudicate_instrument` already answered --
    exactly the drift `_reference_instruments`'s own docstring is written to
    avoid.
    """
    out: Dict[int, str] = {}
    for v in log.verdicts(Q.INSTRUMENT, ref_system,
                          scope=Scope.SELF_AND_DESCENDANTS):
        sub = v.subject
        if sub.kind is not Kind.STAFF or not isinstance(v.value, dict):
            continue
        name = v.value.get("name")
        if isinstance(name, str):
            out[sub.staff] = name
    return out


def _cello_and_contrabass_slots(names: Dict[int, str], a: int,
                                b: int) -> Optional[Tuple[int, int]]:
    """`(cello slot, contrabass slot)` if `{a, b}` is exactly that pair.

    Order-independent: the reference's own listing order names which is
    which, never the position of `a` and `b` in the narrowing.
    """
    na, nb = names.get(a), names.get(b)
    if na == _CELLO_NAME and nb == _CONTRABASS_NAME:
        return a, b
    if nb == _CELLO_NAME and na == _CONTRABASS_NAME:
        return b, a
    return None


def _block_members(log: Log, system: Subject) -> Dict[int, List[Verdict]]:
    """`{block_first_ordinal: [narrowed slot verdicts, by block index]}`.

    One entry per unnamed block of this system -- in practice one, because a
    block is by definition the system's own trailing run, but keyed rather
    than assumed so that a record holding something else is reported instead
    of silently merged.
    """
    out: Dict[int, List[Verdict]] = {}
    for v in log.verdicts(Q.SLOT_INDEX, system,
                          scope=Scope.SELF_AND_DESCENDANTS):
        # ⚠️⚠️ A MEMBER THE PAGE ALREADY FORCED IS NOT A HOLE IN THE BLOCK.
        # `adjudicate_slot_index`'s constraint filter can settle some members
        # of a block outright (`forced_by_constraints`), and until 2026-09-22
        # this saw only NARROWED ones -- so a partly-settled block failed the
        # `0..k-1` cover below, the rule skipped it whole, and TWO Violas the
        # shipped path places correctly came out narrowed instead. Measured by
        # a per-staff base-vs-arm control; invisible in every aggregate.
        #
        # A decided member is admitted purely so the block RECONSTRUCTS. It is
        # never proposed for: `infer.INFERABLE` is `{NARROWED, ABSTAINED}`, so
        # the stage cannot overturn a decided verdict whatever this returns,
        # and the front-alignment below already skips `members[-1]`.
        if v.outcome is Outcome.DECIDED:
            if v.reason != "forced_by_constraints":
                continue
        elif v.outcome is not Outcome.NARROWED \
                or v.reason != "family_block_not_forced":
            continue
        d = v.detail or {}
        b0 = d.get("block_first_ordinal")
        k = d.get("block_size")
        i = d.get("block_index")
        if not isinstance(b0, int) or not isinstance(k, int) \
                or not isinstance(i, int):
            continue
        row = out.setdefault(b0, [None] * k)          # type: ignore[list-item]
        if i < len(row):
            row[i] = v
    return out


def _clef_read_on(log: Log, staff: Subject) -> Tuple[Optional[str], Tuple[str, ...]]:
    """`(the clef this staff's glyphs name, the row ids)`, or `(None, ())`.

    ⚠️ ONE ANSWER OR NONE, NEVER A VOTE. Where a staff's glyph rows name two
    different clefs this returns None: a staff that cannot agree with itself
    is not a witness, and picking its majority here would be a second clef
    DECISION sitting outside `adjudicate_clef` and disagreeing with it.

    ⚠️ THESE ARE `Q.CLEF_GLYPH` OBSERVATIONS AND NOT THE `Q.CLEF` VERDICT.
    The verdict weights the INSTRUMENT at 1.0, so consuming it to place a
    staff's instrument would close a loop; the raw detection is a reading of
    ink and closes nothing. It is also why this term lives here rather than
    in ADJUDICATE, where `Q.CLEF` is ORDER 9 against `slot_index`'s 6 and
    would simply have read `None`.
    """
    from . import clef_pagewide as _CP
    named: Dict[str, List[str]] = {}
    # ROADMAP 2.324 (landed ON 2026-11-21): GATHER's one clef reading is the page-wide pass's header read (a READ kind)
    for o in _CP.header_reads(log.rows(Q.CLAIMED_AREA, staff)):
        if (o.detail or {}).get("kind"):
            named.setdefault(str(o.detail["kind"]), []).append(o.id)
    if len(named) != 1:
        return None, ()
    (name, ids), = named.items()
    return name, tuple(ids)


@rule(
    inference=Inference.COLLAPSE_SLOT_INDEX_TO_FAMILY_BLOCK,
    # ⚠️⚠️ NO FLAG (promoted 2026-10-07, roadmap 0.2c; was
    # `OMR_SLOT_FAMILY_BLOCK`) -- the one rule in this stage that has been
    # put to the PRINT most thoroughly. 25 of 25 placements correct,
    # ZERO grafts, `staff_not_identified` 783 -> 141, 562 pitched notes
    # joining the parts they belong to rather than inventing any. The two
    # duration rules below now default ON too (`OMR_INFER`, Sean 2026-09-23,
    # roadmap 2.3 -- three subjects checked against the print, all three
    # corrected by the `Q.GLYPH_OWNER` fix; see
    # `benchmarks/omr-infer-duration-print-2026-09/FINDINGS.md` §7-§9). They
    # keep their OWN flag (`OMR_INFER`) rather than sharing this rule's
    # absence of one, because the duration rules are not equally evidenced.
    switch=ALWAYS_ON,
    target=Q.SLOT_INDEX,
    # ⚠️ `Q.CLEF` IS NOT HERE AND MUST NOT BE. The raw glyph is a reading of
    # ink; the verdict is an argument that already weighs the instrument this
    # rule is placing, and consuming it would close exactly the loop
    # `clef_correction.py:566` exists to prevent.
    reads=(Q.SLOT_INDEX, Q.INSTRUMENT, Q.CLEF_GLYPH,
           Q.CLAIMED_AREA),       # ROADMAP 2.324: the page-wide clef read
    scope=Kind.SYSTEM,
    sideways=True,
    bound=(
        "It collapses a NARROWED slot index to one of that reader's OWN "
        "candidates and nothing else; it acts only on a staff inside a "
        "bottom-contiguous unnamed block that `adjudicate_slot_index` has "
        "already matched to the reference's trailing family run and found "
        "SHORT by exactly one slot, and only on the members ABOVE the last, "
        "since the last is where the missing slot is claimed to be. The "
        "last member is collapsed too, ONLY where its own two candidates "
        "are exactly the reference's Cello and Contrabass slots (Sean, "
        "2026-09-22: a condensed `Violoncello e Basso` staff), and never "
        "onto any other pair -- it is placed on the Cello slot and its "
        "detail names the Contrabass slot it also belongs to "
        "(`condensed_with_slot`), for EXPORT to double, never this rule. It "
        "proposes nothing at all for the whole block if any member's own "
        "clef glyph contradicts the alignment. It can move a staff onto "
        "another slot of the same family and can never move one out of the "
        "block, because every candidate the reader admitted is inside the "
        "run."),
    why_witnesses_are_independent=(
        "The witnesses are the block members' own `Q.CLEF_GLYPH` "
        "observations, one per staff. An observation's provenance closure is "
        "itself, so two staves' clef detections share no row and "
        "`independent_groups` returns one group each -- they are separate "
        "detections of separate ink. ⚠️ THEY ARE NOT INDEPENDENT OF THE "
        "PLACEMENT in the stronger sense a reader might hope: they corroborate "
        "the ALIGNMENT, which is one claim, so agreeing clefs raise "
        "confidence in that claim and do not independently establish each "
        "staff's slot. ⚠️ AND THE CORROBORATION IS HALF-BLIND ON THE ONE "
        "DOCUMENT IT IS MEASURED ON: the record holds 74 `clefG`, 17 `clefF` "
        "and ZERO `clefC`, so the ALTO clef -- the only clef that uniquely "
        "names a member of a string block -- is never read. What the bass "
        "clef still catches is a block shifted by one, which is the failure "
        "this term is here for."),
)
def collapse_slot_index_to_family_block(log: Log,
                                        system: Subject) -> List[Proposal]:
    """The missing slot of a short block is the CONDENSED PAIR at its foot.

    Sean, 2026-09-17: *"If we had 4 or 5 staves that showed up last in the
    system without a name in the margin they are almost surely strings. If
    the first 2 clefs are treble the 3rd is alto and the 4th is bass clef it
    is further reinforcement."*

    `adjudicate_slot_index` does the first half of that and stops where the
    page stops forcing it: a block that exactly fills the reference's
    trailing family run is DECIDED there, and a block one slot short is
    NARROWED, because four staves can sit on five slots five ways and
    position alone cannot choose. This rule chooses, and says so.

    **The claim.** A string section printed on four staves rather than five
    is short because the bottom two parts share one -- `Violoncello e Basso`,
    the condensation this plate prints on six systems of seven. So the
    deficit is at the FOOT of the block: every member above the last is
    front-aligned, and the last one covers both remaining slots and is left
    exactly as the reader left it.

    ⚠️⚠️ IT IS A CLAIM ABOUT ENGRAVING PRACTICE AND NOT ABOUT THIS PAGE, which
    is why it is here and not one stage earlier. Two ways it is wrong, both
    real: a tacet Violino II would put the deficit at the TOP and shift three
    staves, and a plate that condenses a DIFFERENT pair would put it in the
    middle. Neither is refuted by anything the record holds, so the answer is
    BEST rather than FORCED -- and it is labelled, and the narrowing stays in
    the log underneath it with every candidate it admitted.

    ⚠️ THE CLEF IS A TERM THAT CAN PULL INTO ABSTENTION AND IS NEVER A GATE.
    It is not consulted to CHOOSE a slot -- the alignment does that -- it is
    consulted to CONTRADICT one, and a block with no clef readings at all is
    inferred exactly as before. That asymmetry is deliberate: a clef that
    agrees adds nothing the alignment did not already claim, while a clef
    that disagrees is the one signal here that is not downstream of the
    margin labels.

    ⚠️ THE REFUSAL IS WHOLE-BLOCK. One contradicting clef withdraws the
    inference from every member, because the alignment is ONE claim: if the
    third staff is in bass clef where the run says alto, the block is shifted
    and the two staves above it are wrong too. Refusing only the
    contradicting member would keep the two errors the contradiction is
    evidence for.
    """
    out: List[Proposal] = []
    for b0, members in sorted(_block_members(log, system).items()):
        if any(m is None for m in members):
            # A block whose narrowings do not cover `0..k-1` is not the shape
            # this rule reasons about. Reported by absence rather than
            # guessed around.
            continue
        # ⚠️ THE RUN COMES FROM WHICHEVER MEMBER STILL CARRIES IT, not from
        # `members[0]`. Every member's detail holds the same run -- they are
        # one claim about one block -- but a member the constraint filter
        # decided carries it only when it was narrowed first, so keying on the
        # first member would reintroduce exactly the hole this admits.
        detail = next((m.detail for m in members
                       if (m.detail or {}).get("run")), None) or {}
        run = list(detail.get("run") or ())
        run_clefs = list(detail.get("run_clefs") or ())
        if len(run) != len(members) + 1:
            # The reader admitted a deficit this rule does not claim to
            # resolve. `FAMILY_BLOCK_MAX_DEFICIT` already holds it to one;
            # this is the same statement made where the value is used.
            continue

        reads = [_clef_read_on(log, m.subject) for m in members]
        conflict = None
        witnesses: List[str] = []
        for i, (name, ids) in enumerate(reads):
            if name is None:
                continue
            want = run_clefs[i] if i < len(run_clefs) else None
            if want is None:
                continue
            if name != want:
                # ROADMAP 2.93's overrule (a detector glyph the CV locator
                # contradicted was not a witness) went with the locator
                # (2.324): the page-wide read is the one reader here.
                conflict = {"block_index": i, "read": name, "expected": want,
                            "staff": members[i].subject.to_key()}
                break
            witnesses.extend(ids)
        if conflict is not None:
            continue

        for i, m in enumerate(members[:-1]):
            d = m.detail or {}
            if d.get("front_aligned") is None:
                # a member already settled carries no front-aligned slot to
                # propose, and must not be proposed for in any case.
                continue
            out.append(Proposal(
                subject=m.subject,
                value=int(d.get("front_aligned")),
                reason="the_short_block_is_condensed_at_its_foot",
                basis=tuple(witnesses),
                witnesses=tuple(witnesses),
                detail={
                    "block_size": d.get("block_size"),
                    "block_index": i,
                    "family": d.get("family"),
                    "instrument": d.get("instrument"),
                    "run": run,
                    # ⚠️ WRITTEN EVEN WHEN ZERO, and the flag beside it, for
                    # the reason rule 2 records: "checked and found nothing
                    # to contradict me" and "did not check" both render as 0.
                    "clefs_read_in_block": sum(1 for n, _ in reads
                                               if n is not None),
                    "clefs_agreeing": len(witnesses),
                    "refuses_on_a_contradicting_clef": True,
                    # ⚠️ The member this rule DECLINES, named so a reader of
                    # the record can see the condensed pair was left alone
                    # rather than missed.
                    "member_left_narrowed": members[-1].subject.to_key(),
                }))

        # ⚠️⚠️ THE LAST MEMBER -- SEAN, 2026-09-22, AFTER THE PRINT
        # (`benchmarks/omr-cello-bass-convention-2026-09/FINDINGS.md`): "the
        # string family always includes all five; if there are only four
        # lines the bass is doubling the celli or it comes in later." A block
        # short by one is short at its FOOT (the front-aligning claim just
        # above), and the two slots the deficit leaves the FOOT staff
        # standing on are therefore adjacent in the reference -- when that
        # pair is exactly [Cello, Contrabass] the staff is not merely one OF
        # them, it is the condensed line BOTH sections play. That is still a
        # claim about engraving practice and not about this page, so it is
        # collapsed here, labelled, exactly like every other member -- and
        # placed on the CELLO slot, never invented as a third option, because
        # `Ruling.narrow` never admitted one. `condensed_with_slot` names the
        # Contrabass slot it also belongs to; EXPORT reads that detail to
        # double the line, not this rule -- see `staged/export.py`'s
        # `_condensed_doubling`.
        #
        # ⚠️ NO NEW EVIDENCE IS CONSULTED. The pair comes from `run`, already
        # read off the SAME reference this block's clef witnesses were
        # checked against, so a document whose reference prints no Contrabass
        # at all -- or condenses a different pair -- proposes nothing here,
        # exactly as `_cello_and_contrabass_slots` refuses any other pair.
        last = members[-1]
        if len(run) >= 2:
            names = _reference_instrument_names(
                log, Subject.from_key(str((last.detail or {}).get("reference"))))
            slots = _cello_and_contrabass_slots(names, run[-2], run[-1])
            if slots is not None:
                cello_slot, contrabass_slot = slots
                d = last.detail or {}
                out.append(Proposal(
                    subject=last.subject,
                    value=int(cello_slot),
                    reason="a_condensed_violoncello_e_basso_staff_takes_the_cello_slot",
                    basis=tuple(witnesses),
                    witnesses=tuple(witnesses),
                    detail={
                        "block_size": d.get("block_size"),
                        "block_index": d.get("block_index"),
                        "family": d.get("family"),
                        "instrument": names.get(cello_slot),
                        "run": run,
                        "clefs_read_in_block": sum(1 for n, _ in reads
                                                   if n is not None),
                        "clefs_agreeing": len(witnesses),
                        "refuses_on_a_contradicting_clef": True,
                        # ⚠️ THE ONE DETAIL EXPORT READS. A staff placed here
                        # is doubled onto this slot too, an octave down,
                        # with `condensed_from` naming the source staff in
                        # the doubled part's own report entry.
                        "condensed_with_slot": int(contrabass_slot),
                    }))
    return out


# ─────────────────────────────────────────────────────────────────────────────
# Rule 4 — the clef nobody could read, on a part the record has already placed
# ─────────────────────────────────────────────────────────────────────────────

#: The prior outcomes this rule will speak into.
#:
#: ⚠️⚠️ ROADMAP 2.10b WIDENED THIS FROM ABSTAINED-ONLY (`benchmarks/omr-no-
#: pitch-2026-09/FINDINGS.md` §2: `staff/6/1/9` on the Litolff whole-movement
#: record narrowed to a genuine 3-way tie under 2.11b and stayed `no_pitch`
#: forever, because the old exclusion below gave it nowhere to go). A
#: NARROWED clef means `adjudicate_clef` READ the staff, scored two or more
#: candidates and could not separate them under `MARGIN_FLOOR` -- that
#: contest, and its own floor, are NOT re-argued here. This rule still never
#: overturns it by re-scoring; it only asks whether the SAME evidence ladder
#: as the abstained case -- (2) the same part's clef DECIDED on other
#: systems, (3) the instrument's conventional header clef -- lands on a value
#: the contest ITSELF already kept as a candidate. Where it does not, the
#: narrowing is declined exactly as before (CLAUDE.md §4a: INFER may collapse
#: a NARROWED verdict only to one of that reader's OWN candidates, never
#: overturn a DECIDED one, and never widen the field -- `infer._admit`
#: enforces the second half by raising `ValueNotAdmitted`; this rule enforces
#: the first half itself, by name, so a decline reads as a decline rather
#: than crashing the stage).
_CLEF_GAP_PRIORS: Tuple[Outcome, ...] = (Outcome.ABSTAINED, Outcome.NARROWED)


@dataclass(frozen=True)
class _ClefGap:
    """What this rule concluded about ONE staff, proposed or not.

    ⚠️ A RECORD OF THE DECLINES AS WELL AS THE FILLS, because the roadmap
    gate is *"inferred by (2) / by (3) / still abstained, with reasons"* and a
    rule that returns only its proposals cannot answer the third column. The
    probe reads THIS rather than re-deriving the population beside the rule,
    which is how a benchmark's own copy of a refusal table came to report 542
    where the exporter refused 738.
    """

    staff: Subject
    #: `clef_from_other_systems` | `clef_from_instrument_convention` |
    #: a decline word
    outcome: str
    value: Optional[str] = None
    detail: Optional[Dict[str, Any]] = None
    basis: Tuple[str, ...] = ()
    witnesses: Tuple[str, ...] = ()


def _part_of(log: Log, staff: Subject) -> Tuple[Optional[int], Optional[str],
                                                Tuple[str, ...]]:
    """`(slot, instrument name, the verdict ids that said so)` for one staff.

    ⚠️⚠️ THE SLOT IS THE PART AND THE NAME IS ONLY A LABEL ON IT. Sean's rule
    says *"a part whose instrument is decided"*, and on the document this was
    built for `Q.INSTRUMENT` ABSTAINS on all 9 staves whose clef abstained --
    the Viola prints no margin label on those systems, which is the same fault
    twice over. What IS decided there is `Q.SLOT_INDEX`, which is the
    document-wide part the staff sits on, and its detail carries the
    reference's own name for that slot. So the identity this rule requires is
    the SLOT, and the name is read off whichever verdict carries one.

    A staff with no decided slot has no part, and this returns `(None, ...)`.
    """
    slot = log.verdict(Q.SLOT_INDEX, staff)
    if slot is None or slot.outcome is not Outcome.DECIDED \
            or not isinstance(slot.value, int):
        return None, None, ()
    used = [slot.id]
    name = None
    inst = log.verdict(Q.INSTRUMENT, staff)
    if inst is not None and inst.outcome is Outcome.DECIDED \
            and isinstance(inst.value, dict):
        name = inst.value.get("name")
        used.append(inst.id)
    if not name:
        name = (slot.detail or {}).get("instrument")
    return int(slot.value), (str(name) if name else None), tuple(used)


def _clef_reads_by_slot(log: Log) -> Dict[int, List[Verdict]]:
    """`{slot: [the DECIDED clef verdicts of every staff on that slot]}`.

    ⚠️ DECIDED ONLY. A narrowed or abstained clef is not a read, and a rule
    that tallied them would be counting the very silence it exists to fill.
    """
    out: Dict[int, List[Verdict]] = {}
    for staff in log.subjects(Kind.STAFF):
        clef = log.verdict(Q.CLEF, staff)
        if clef is None or clef.outcome is not Outcome.DECIDED \
                or not isinstance(clef.value, str):
            continue
        slot = log.verdict(Q.SLOT_INDEX, staff)
        if slot is None or slot.outcome is not Outcome.DECIDED \
                or not isinstance(slot.value, int):
            continue
        out.setdefault(int(slot.value), []).append(clef)
    return out


def clef_gap_census(log: Log) -> List[_ClefGap]:
    """Every staff whose clef ABSTAINED or NARROWED, and what this rule
    makes of it (roadmap 2.10b widened this from abstained-only).

    ⚠️ THE RULE'S WHOLE BODY LIVES HERE and the rule below is only the part
    that turns fills into `Proposal`s. One function, so the probe and the rule
    cannot disagree about the population, the tally or the tier -- the fault
    `omr-cleanup-count-2026-09/build_sheet.py` paid for by keeping its own
    copy of "the three refusals" and reporting 542 where the exporter refused
    738.
    """
    from ..instruments import instrument_named

    reads = _clef_reads_by_slot(log)
    out: List[_ClefGap] = []
    for staff in log.subjects(Kind.STAFF):
        clef = log.verdict(Q.CLEF, staff)
        if clef is None:
            continue
        if clef.outcome not in _CLEF_GAP_PRIORS:
            # ⚠️ A DECIDED clef is a READING and is never overruled (rule 3 of
            # the stage, enforced again by `_admit`). DECLINED here rather
            # than left to the harness, so the census can name it.
            out.append(_ClefGap(
                staff, f"declined_prior_is_{clef.outcome.value}"))
            continue

        # ⚠️⚠️ ROADMAP 2.10b. A NARROWED clef carries its own surviving
        # candidates, and EVERY value this rule proposes below for such a
        # staff must be one of them -- `admitted` is empty for an ABSTAINED
        # prior (it kept none), which is exactly why the checks below only
        # fire `if narrowed`.
        narrowed = clef.outcome is Outcome.NARROWED
        admitted = _candidate_values(clef) if narrowed else ()

        slot, name, part_rows = _part_of(log, staff)
        if slot is None:
            out.append(_ClefGap(staff, "declined_part_not_decided"))
            continue

        # ── (2) the same part, read on OTHER systems of this document ───────
        others = [v for v in reads.get(slot, ())
                  if v.subject.to_key() != staff.to_key()]
        tally: Dict[str, int] = {}
        for v in others:
            tally[str(v.value)] = tally.get(str(v.value), 0) + 1
        if tally:
            ranked = sorted(tally.items(), key=lambda kv: (-kv[1], kv[0]))
            if len(ranked) > 1 and ranked[0][1] == ranked[1][1]:
                # ⚠️ SEAN: *"a split abstains"*. Not the alphabetical winner,
                # not the closest system, and NOT the instrument's convention
                # either -- a part the document disagrees with itself about is
                # not a part this rule knows the clef of, and falling through
                # to tier (3) would answer a contested question with a weaker
                # kind of evidence than the one that failed to settle it.
                out.append(_ClefGap(staff, "split", None,
                                    {"slot": slot, "instrument": name,
                                     "tally": tally}))
                continue
            won = ranked[0][0]
            if narrowed and not any(_same_value(won, v) for v in admitted):
                # ⚠️⚠️ ROADMAP 2.10b, RULE 4 OF THE STAGE, ENFORCED HERE BY
                # NAME rather than by letting `_admit` raise. The other
                # systems agree on a clef this staff's OWN contest never kept
                # as a candidate -- proposing it would be widening the field,
                # which CLAUDE.md §4a reserves for ADJUDICATE. The narrowing
                # stands, exactly as `declined_prior_is_narrowed` used to
                # leave EVERY narrowed staff, except now it is named WHY.
                out.append(_ClefGap(
                    staff, "declined_not_a_candidate", won,
                    {"slot": slot, "instrument": name, "tally": tally,
                     "tier": "other_systems", "candidates": list(admitted)}))
                continue
            witnesses = tuple(v.id for v in others if str(v.value) == won)
            out.append(_ClefGap(
                staff, "clef_from_other_systems", won,
                {"slot": slot, "instrument": name, "tally": tally,
                 "n_systems_read": len(others),
                 "n_agreeing": ranked[0][1],
                 # ⚠️ WRITTEN EVEN WHEN THE SLOT ITSELF WAS INFERRED. On
                 # Litolff p3 the Viola's `Q.SLOT_INDEX` is
                 # `infer:collapse_slot_index_to_family_block`, so this clef
                 # rests on another inference -- legible from the basis, and
                 # named here so it does not have to be walked for.
                 "part_from_an_inference": any(
                     str(getattr(log.row(r), "decider", "") or "").startswith(
                         "infer:") for r in part_rows)},
                basis=part_rows + witnesses, witnesses=witnesses))
            continue

        # ── (3) the instrument's conventional header clef ───────────────────
        inst = instrument_named(name) if name else None
        if inst is None:
            out.append(_ClefGap(staff, "declined_no_instrument_name",
                                None, {"slot": slot, "name": name}))
            continue
        conv = str(inst.default_clef)
        if narrowed and not any(_same_value(conv, v) for v in admitted):
            # ⚠️ Same guard as tier (2), roadmap 2.10b: a bare convention with
            # no witness on the page is weaker evidence than the reader's own
            # contest and may not widen it either.
            out.append(_ClefGap(
                staff, "declined_not_a_candidate", conv,
                {"slot": slot, "instrument": inst.name,
                 "tier": "instrument_convention", "candidates": list(admitted)}))
            continue
        out.append(_ClefGap(
            staff, "clef_from_instrument_convention", conv,
            {"slot": slot, "instrument": inst.name,
             # ⚠️ NAMED AS A CONVENTION AND NOT AS A WITNESS. Nothing on this
             # page was read to reach this answer; the `instrument_header_clef`
             # entry in `tools/omr/conventions.py` is the claim being made.
             "convention": "instrument_header_clef",
             "n_systems_read": 0},
            basis=part_rows, witnesses=()))
    return out


@rule(
    inference=Inference.FILL_CLEF_GAP,
    # ⚠️ NO FLAG (promoted 2026-10-07, roadmap 0.2c; was `OMR_CLEF_GAP`):
    # this rule's evidence is neither the duration rules' nor the family
    # block's, and it stays registered apart from `OMR_INFER`.
    switch=ALWAYS_ON,
    target=Q.CLEF,
    # ⚠️ `Q.CLEF` IS IN `reads` AND THAT IS THE POINT: tier (2) is other
    # staves' CLEF VERDICTS, which is the sideways read EVALUATE structurally
    # cannot make. It is not a loop -- `Log.record`'s `UphillConsequence`
    # guard refuses a verdict that reaches its own prior, and no staff is ever
    # its own witness (`v.subject != staff` above).
    reads=(Q.CLEF, Q.SLOT_INDEX, Q.INSTRUMENT),
    scope=Kind.DOCUMENT,
    sideways=True,
    bound=(
        "It speaks ONLY where `adjudicate_clef` ABSTAINED or NARROWED and "
        "the staff's `Q.SLOT_INDEX` is DECIDED. A DECIDED clef is never "
        "touched. A NARROWED clef's own contest is never re-argued -- "
        "roadmap 2.10b bounds this rule's answer to that contest's OWN "
        "surviving candidates (CLAUDE.md §4a); a tier's answer that is not "
        "one of them is declined `declined_not_a_candidate` and the "
        "narrowing stands. The value is either (2) the MAJORITY of the "
        "clefs DECIDED on the same slot on OTHER systems of this document "
        "-- a tie for top abstains, and no other-system read means no "
        "tier-(2) answer -- or, where no other system decided one, (3) the "
        "`default_clef` of the instrument the record already named for "
        "that slot, read from `tools/omr/instruments.py` and never typed "
        "here. It proposes one clef per staff, invents no value, moves no "
        "glyph and writes no pitch: the pitches are `restate_pitch`'s, "
        "reached by `evaluate.run_over` over this verdict alone."),
    why_witnesses_are_independent=(
        "Tier (2)'s witnesses are OTHER STAVES' `Q.CLEF` verdicts, one per "
        "system, each resting on that system's own header ink -- so "
        "`independent_groups` normally returns one group per system and the "
        "count is recorded on the verdict as `n_independent_witnesses`. "
        "⚠️⚠️ AND THIS IS EXACTLY WHERE HAZARD (b) BITES, SO THE NUMBER IS "
        "COMPUTED RATHER THAN CLAIMED: `adjudicate_clef` has a CARRY term, so "
        "a clef read once and carried down a document is one signal wearing "
        "N hats, and the closure partition is what says which. This rule does "
        "NOT gate on that count, because Sean's rule is stated over the "
        "READS ('the majority of those decided reads; a split abstains') and "
        "adding an independence floor he did not ask for would silently "
        "refuse the Viola this item exists to repair. The partition and the "
        "full tally both ride on the verdict, so a reader can see whether 14 "
        "witnesses were 14 or 1. ⚠️ Tier (3) has NO witness at all and says "
        "so: `witnesses=()`, `n_systems_read: 0`, and a `convention` key "
        "naming the registry entry. It is a claim about engraving practice, "
        "which is what this stage is for and what the label is for."),
)
def fill_clef_gap(log: Log, document: Subject) -> List[Proposal]:
    """An unread clef on a placed part: other systems first, then convention.

    Sean, 2026-09-23: *"yes — viola staff with unreadable clef reads as alto
    and it should check other systems if the alto clef can be found"*.

    ⚠️⚠️ ROADMAP 2.10b, `benchmarks/omr-no-pitch-2026-09/FINDINGS.md` §2. The
    Litolff whole-movement `no_pitch` diagnosis found a NARROWED clef
    (`staff/6/1/9`, a genuine 3-way tie under 2.11b's off-staff discount)
    that this rule had never been ABLE to fill, structurally, because
    `_CLEF_GAP_PRIORS` used to admit only an abstention. That staff's other
    systems settle it outright, so the ladder now speaks to a NARROWED prior
    too -- bounded, per `clef_gap_census`, to that contest's OWN surviving
    candidates. A clef that could not be read AT ALL (abstained) and a clef
    that was read into an unresolved tie (narrowed) reach the SAME two-tier
    ladder here; only the bound they are each checked against differs.

    **Why it is an inference and not a reading.** On Litolff page 3 the alto
    C-clef is MERGED into the staff lines by the plate and the detector boxed
    it as two noteheads, so `adjudicate_clef` ends with no candidate at all
    and abstains `no_candidates`. `restate_pitch` then produces nothing for
    the staff -- correctly, because a positional default is right about half
    the time -- and all 48 detected heads die at EXPORT, 40 of them under
    `no_pitch`. That is the whole of the page's `no_pitch` refusals on ONE
    staff (`benchmarks/omr-notehead-funnel-2026-09/FINDINGS.md`).

    **What makes the answer available.** §10: *a clef is printed at the start
    of every system*, and a part's clef is stable across systems unless a
    change is printed. The same part one system down reads its alto clef and
    writes 24 of 27 boxes. So the document already holds a reading of this
    part's clef; nothing read it.

    ⚠️⚠️ IT IS A CLAIM AND NOT A DEDUCTION, WHICH IS WHY IT IS HERE. A clef
    CHANGE is printed, and a part that changes clef mid-movement -- a bassoon
    going to tenor, a cello to treble -- is exactly the case where the other
    systems say the wrong thing with a large majority. Nothing the record
    holds refutes that here, so the answer is BEST rather than FORCED; it is
    labelled, and the abstention stays in the log underneath it.

    ⚠️ IT MUST RUN AFTER `collapse_slot_index_to_family_block`, and it does
    because `infer.run` walks `RULES` in REGISTRATION order and this file is
    read top to bottom. On Litolff all 9 of the staves it repairs are placed
    by that rule; registered first, this one would find no decided slot and
    report a clean, false zero. `test_infer_clef_gap` pins the order.
    """
    return [Proposal(subject=g.staff, value=g.value, reason=g.outcome,
                     basis=g.basis, witnesses=g.witnesses,
                     detail=dict(g.detail or {}))
            for g in clef_gap_census(log)
            if g.outcome in ("clef_from_other_systems",
                             "clef_from_instrument_convention")]


# ─────────────────────────────────────────────────────────────────────────────
# Rule 5 — the key the document reads, on a staff whose own reading is a gap
# ─────────────────────────────────────────────────────────────────────────────

#: The prior outcomes this rule will speak into.
#:
#: ⚠️ ABSTAINED ONLY, and `NARROWED` is absent because `adjudicate_key_
#: signature` never narrows: a key is read or it is not. The constant is
#: written out anyway, beside `_CLEF_GAP_PRIOR`, so that a future narrowing
#: reader has to come here and decide rather than inherit an answer.
_PART_KEY_PRIOR = Outcome.ABSTAINED


@dataclass(frozen=True)
class _KeyGap:
    """What this rule concluded about ONE staff, proposed or not.

    ⚠️ A RECORD OF THE DECLINES TOO, for `clef_gap_census`' reason: a rule
    that returns only its proposals cannot answer *"and what about the rest"*,
    and the benchmark then grows its own copy of the population, which is how
    one reported 542 where the exporter refused 738.
    """

    staff: Subject
    #: `key_from_document_majority` | `key_from_other_systems` | a decline word
    outcome: str
    value: Optional[int] = None
    detail: Optional[Dict[str, Any]] = None
    basis: Tuple[str, ...] = ()
    witnesses: Tuple[str, ...] = ()


def _staff_offset(log: Log, staff: Subject) -> Optional[int]:
    """This staff's `fifths_offset`, but only where a LABEL stated it.

    ⚠️⚠️ THE TRANSPOSITION MUST BE **READ**, NEVER DEFAULTED, and the test is
    `key_consensus.resolve_label`'s third value, imported rather than
    restated: comparing the matched offset against the instrument's default
    cannot tell *named B-flat* from *defaulted to B-flat*, the default
    clarinet being the B-flat one. `adjudicators/header._transposition` runs
    the identical test off `Evidence`; this is the `Log` side of the same
    question and both call `resolve_label`, so the two cannot diverge on
    which staves may be spoken for.
    """
    from ..key_consensus import (MAY_DIFFER_NOT_A_WITNESS,
                                 NO_SIGNATURE_CONVENTION, resolve_label)
    rows = log.rows(Q.MARGIN_LABEL, staff)
    if not rows:
        return None
    name, offset, known = resolve_label(str(rows[-1].value))
    if name is None or offset is None or not known:
        return None
    if name in NO_SIGNATURE_CONVENTION or name in MAY_DIFFER_NOT_A_WITNESS:
        return None
    return int(offset)


def _key_witnesses(log: Log, want: int, *, slot: Optional[int],
                   concert: bool) -> Tuple[str, ...]:
    """The DECIDED key verdicts that read `want`, as verdict ids.

    ⚠️⚠️ THE WITNESSES ARE THE OTHER STAVES' OWN VERDICTS, not a number this
    rule computed. Hazard (b) is live here and the partition is what answers
    it: `independent_groups` will merge any two of these that rest on a
    shared row, so `n_independent_witnesses` can come back far below
    `n_witnesses` and a reader can see it. ⚠️ And it rules out only the
    correlation the RECORD can see: a plate that merges its flats merges them
    on every system, and two staves of one bad plate share no row while
    failing together. That is CLAUDE.md §10's unquantified correlation and
    this rule cannot repair it — it is named on the verdict rather than
    argued away.
    """
    out = []
    for staff in log.subjects(Kind.STAFF):
        key = log.verdict(Q.KEY_SIGNATURE, staff)
        if key is None or key.outcome is not Outcome.DECIDED \
                or not isinstance(key.value, int):
            continue
        if concert:
            offset = _staff_offset(log, staff)
            if offset is None or int(key.value) - offset != want:
                continue
        else:
            sv = log.verdict(Q.SLOT_INDEX, staff)
            if sv is None or sv.outcome is not Outcome.DECIDED \
                    or sv.value != slot or int(key.value) != want:
                continue
        out.append(key.id)
    return tuple(out)


# ROADMAP 2.432 (flag `OMR_FILL_KEEPS_OWN_KEY`, default ON; only 0/false/no/off disable). STAGED INFER.
# THE RULE, as a musician says it (Sean 2026-12-02, page-facts "A staff that prints no new key keeps its own last printed key",
# *"make it a general rule"*): where the other staves print a key change and this staff goes on printing the key it printed
# before, it keeps that key; the fill never hands it the concert change moved by its crook. Never over a staff whose own
# reading differs from what it printed before the change (a misread is still filled).
# CAUSE (Brahms 1 mvt 1, B&H, p11 sys0/sys1): the strings change to D major; `Klar. (B)` -- the B-flat clarinet, named on the
# staff itself, 53 of 53 clarinet labels read `B` -- prints one flat as it did before. The staff reads -1; the system check
# abstains it (the system's concert +2 moved by +2 is +4), and this rule's DOCUMENT tier wrote the concert change moved by the
# crook, +4: 19 notes written at wrong pitches. The crook was right; the tier assumed every part follows the concert change.
# WHAT IT READS: only the record's own `Q.PART_KEY` stretches and the staff's own abstained reading (`written_fifths`). Two
# witnesses, different ink: the concert key of the stretch BEFORE the change moved by this staff's read crook, and this
# PART's own written key on that stretch (its other systems' headers). Both must equal what the staff reads now.
# The value it writes is the staff's own reading, still GUESSED (an INFER verdict, blue); writing it plain is ADJUDICATE's
# (`header._system_checked` / `_part_checked`, not this lane's code).
FILL_KEEPS_OWN_KEY_ENV = "OMR_FILL_KEEPS_OWN_KEY"


def fill_keeps_own_key_enabled() -> bool:
    import os
    return os.environ.get(FILL_KEEPS_OWN_KEY_ENV, "1").strip().lower() not in ("0", "", "false", "no", "off")


def _own_key_kept(log: Log, part_key_value, slot: Optional[int], offset: Optional[int], sys_key, staff_read: int,
                  want: int) -> Optional[Dict[str, Any]]:
    """Does this staff keep the key it printed before the change? `{...}` (what says so) or None.

    Speaks only on a stretch that follows a change the document admitted, only where the fill's value differs from the
    staff's own reading, and only where BOTH the stretch before (concert key moved by this staff's read crook) and this
    part's own written key on that stretch equal the staff's reading now."""
    from .adjudicators.header import _segment_at
    if offset is None or slot is None or not part_key_value or int(staff_read) == int(want):
        return None
    document = list(part_key_value.get("document") or ())
    i, _seg = _segment_at(document, sys_key)
    if not i:
        return None
    before = document[i - 1].get("fifths")
    if before is None or int(before) + int(offset) != int(staff_read):
        return None
    part = (part_key_value.get("parts") or {}).get(str(slot)) or {}
    psegs = list(part.get("segments") or ())
    j, _pseg = _segment_at(psegs, sys_key)
    if not j or psegs[j - 1].get("fifths") is None or int(psegs[j - 1]["fifths"]) != int(staff_read):
        return None
    change_at = tuple(document[i].get("from") or ())
    witnesses = []
    for staff in log.subjects(Kind.STAFF):
        if (staff.page or 0, staff.system or 0) >= change_at:
            continue
        key = log.verdict(Q.KEY_SIGNATURE, staff)
        sv = log.verdict(Q.SLOT_INDEX, staff)
        if key is None or key.outcome is not Outcome.DECIDED or key.value != int(staff_read) \
                or sv is None or sv.outcome is not Outcome.DECIDED or sv.value != slot:
            continue
        witnesses.append(key.id)
    if not witnesses:
        return None
    return {"change_at": list(change_at), "concert_before": int(before), "part_before": int(psegs[j - 1]["fifths"]),
            "fill_would_be": int(want), "witnesses": tuple(witnesses)}


def part_key_census(log: Log) -> List[_KeyGap]:
    """Every staff whose key ABSTAINED, and what this rule makes of it.

    ⚠️ THE RULE'S WHOLE BODY LIVES HERE and the rule below only turns fills
    into `Proposal`s — `clef_gap_census`' discipline, so the probe and the
    rule cannot disagree about the population, the tally or the tier.

    ⚠️⚠️ AND THE VALUE IS `header.expected_fifths`', NOT A SECOND COPY OF THE
    TIER ORDER. `adjudicate_key_signature` abstained this staff because its
    reading disagreed with what that function returned; computing the fill a
    second way here would let the check abstain on one value and the
    inference write another — a contradiction with nothing in the file to
    show for it. One function, two stages.
    """
    from .adjudicators.header import effective_offset, expected_fifths

    part_key = log.verdict(Q.PART_KEY, R.DOCUMENT)
    out: List[_KeyGap] = []
    for staff in log.subjects(Kind.STAFF):
        key = log.verdict(Q.KEY_SIGNATURE, staff)
        if key is None:
            continue
        if key.outcome is not _PART_KEY_PRIOR:
            out.append(_KeyGap(staff, f"declined_prior_is_{key.outcome.value}"))
            continue
        if part_key is None or part_key.outcome is not Outcome.DECIDED:
            out.append(_KeyGap(staff, "declined_no_document_key"))
            continue
        slot_v = log.verdict(Q.SLOT_INDEX, staff)
        slot = (int(slot_v.value)
                if slot_v is not None and slot_v.outcome is Outcome.DECIDED
                and isinstance(slot_v.value, int) else None)
        # ⚠️ THE EFFECTIVE OFFSET, NOT THIS STAFF'S OWN LABEL. The check used
        # the part's where the staff printed none, and an inference computing
        # it differently would fill a staff with a value the check never
        # abstained it for.
        offset = effective_offset(part_key.value, slot,
                                  _staff_offset(log, staff))
        sys_key = (staff.page or 0, staff.system or 0)
        want, tier = expected_fifths(part_key.value, slot, offset, sys_key)
        if want is None:
            out.append(_KeyGap(staff, "declined_" + tier,
                               None, {"slot": slot, "offset": offset}))
            continue
        basis = [part_key.id]
        if slot_v is not None:
            basis.append(slot_v.id)
        staff_read = (key.detail or {}).get("written_fifths")
        kept = (_own_key_kept(log, part_key.value, slot, offset, sys_key, int(staff_read), int(want))
                if (tier == "document_majority" and isinstance(staff_read, int)
                    and fill_keeps_own_key_enabled()) else None)
        if kept is not None:
            # ROADMAP 2.432: the staff keeps the key it printed before the change (see `_own_key_kept`).
            witnesses = kept.pop("witnesses")
            out.append(_KeyGap(
                staff, "key_kept_own_printed", int(staff_read),
                dict(kept, slot=slot, fifths_offset=offset, tier=tier, abstained_because=key.reason,
                     staff_read=staff_read, document_segments=(part_key.value or {}).get("document")),
                basis=tuple(basis) + witnesses, witnesses=witnesses))
            continue
        if tier == "document_majority":
            witnesses = _key_witnesses(log, want - int(offset), slot=None,
                                       concert=True)
            outcome = "key_from_document_majority"
        else:
            witnesses = _key_witnesses(log, want, slot=slot, concert=False)
            outcome = "key_from_other_systems"
        out.append(_KeyGap(
            staff, outcome, int(want),
            {"slot": slot, "fifths_offset": offset, "tier": tier,
             "abstained_because": key.reason,
             # ⚠️ WHAT THE STAFF ITSELF READ, carried onto the inference so a
             # reader sees the dissent beside the value that replaced it
             # without walking back to the superseded row.
             "staff_read": (key.detail or {}).get("written_fifths"),
             "document_segments": (part_key.value or {}).get("document"),
             "part_from_an_inference": bool(
                 slot_v is not None
                 and str(getattr(slot_v, "decider", "") or "").startswith(
                     "infer:"))},
            basis=tuple(basis) + witnesses, witnesses=witnesses))
    return out


@rule(
    inference=Inference.FILL_PART_KEY,
    # ⚠️ ITS OWN FLAG, DEFAULT ON. See `infer.PART_KEY_ENV`.
    switch=PART_KEY_SWITCH,
    target=Q.KEY_SIGNATURE,
    # ⚠️ `Q.KEY_SIGNATURE` IS IN `reads` AND THAT IS THE POINT, exactly as
    # `Q.CLEF` is for the clef-gap rule: the witnesses are OTHER staves' key
    # verdicts, which is the sideways read EVALUATE structurally cannot make.
    # Not a loop — `Log.record`'s `UphillConsequence` guard refuses a verdict
    # that reaches its own prior, and no staff is ever its own witness (a
    # witness must be DECIDED and this rule only speaks where it is not).
    reads=(Q.KEY_SIGNATURE, Q.PART_KEY, Q.SLOT_INDEX, Q.MARGIN_LABEL),
    scope=Kind.DOCUMENT,
    sideways=True,
    bound=(
        "It speaks ONLY where `adjudicate_key_signature` ABSTAINED. A DECIDED "
        "key is never touched. The value is `header.expected_fifths`' and no "
        "other: (2) the DOCUMENT-WIDE majority of the concert keys the record "
        "DECIDED over this stretch of systems, re-transposed by THIS staff's "
        "own READ `fifths_offset` — unavailable to a staff whose margin label "
        "never stated one — or (3) the majority of the WRITTEN keys the same "
        "PART's other systems decided. A tie abstains at both tiers and the "
        "stretch boundaries are `Q.PART_KEY`'s, so a corroborated key CHANGE "
        "is never flattened. It proposes one key per staff, invents no value, "
        "moves no glyph and writes no accidental: the re-spellings are "
        "`respell_accidental`'s, reached by `evaluate.run_over` over this "
        "verdict alone."),
    why_witnesses_are_independent=(
        "The witnesses are OTHER STAVES' `Q.KEY_SIGNATURE` verdicts, each "
        "resting on its own system's header ink and its own detector cell — "
        "so `independent_groups` normally returns one group per staff and the "
        "count rides on the verdict as `n_independent_witnesses`. ⚠️⚠️ AND "
        "HAZARD (b) BITES HERE IN A FORM THE PARTITION CANNOT SEE, so it is "
        "stated rather than computed away: a plate that MERGES its flats "
        "merges them on every system, and two staves of one bad plate share "
        "no row while failing together (CLAUDE.md §10, measured on Litolff in "
        "`benchmarks/omr-key-majority-2026-09/FINDINGS.md` §6a, where three "
        "staves of one system corroborated the same wrong −1). What makes "
        "the DOCUMENT tier survivable where the SYSTEM tier did not is "
        "population: it tallies every readable staff of every system of the "
        "movement, so a correlated misreading has to hold across pages and "
        "not merely across one header. The rule does NOT gate on the "
        "independent count — Sean's rule is stated over the reads — and the "
        "full tally rides on `Q.PART_KEY` so a reader can see whether a "
        "majority of 200 was 200 or 3."),
)
def fill_part_key(log: Log, document: Subject) -> List[Proposal]:
    """The document's own key, on a staff whose reading was a gap or a dissent.

    Sean, 2026-09-23, adjudicating 2.9's four system-header crops: *"all 4 of
    those crops are pieces with 3 flats and the staffs that have fewer flats
    are transposing clefs."* Both works are in C minor and both count pages
    print three flats on every non-transposing staff — and the 2.9 reader is
    wrong on 20 of 46 of them, with the wrong values scattered (+2, −4, +1)
    while the right one repeats.

    **Why it is an inference and not a reading.** Nothing on this staff's own
    header was read differently by this rule; the answer comes from OTHER
    staves, on other systems, whose ink this staff's reader never saw. It is
    BEST rather than FORCED, and a movement that really does change key on
    some parts and not others would make it wrong — which is why the stretch
    boundaries come from `Q.PART_KEY`'s corroborated changes and not from
    this rule, and why the abstention stays in the log underneath the fill.

    ⚠️ IT MUST RUN AFTER `collapse_slot_index_to_family_block`, and it does
    because `infer.run` walks `RULES` in REGISTRATION order and this file is
    read top to bottom: tier (3) needs a decided `Q.SLOT_INDEX`, and on
    Litolff 28 of them are that rule's. Registered first, this one would find
    fewer parts and report a clean, false number. `test_infer_part_key` pins
    the order.
    """
    return [Proposal(subject=g.staff, value=g.value, reason=g.outcome,
                     basis=g.basis, witnesses=g.witnesses,
                     detail=dict(g.detail or {}))
            for g in part_key_census(log)
            if g.outcome in ("key_from_document_majority",
                             "key_from_other_systems",
                             # ROADMAP 2.432 (OMR_FILL_KEEPS_OWN_KEY, ON): only filed with the flag on
                             "key_kept_own_printed")]



# ─────────────────────────────────────────────────────────────────────────────
# Rule 6 -- ROADMAP 2.81 PHASE 2: a bare stem, settled only by the bar's sum
# ─────────────────────────────────────────────────────────────────────────────

#: How many unknown events one bar may hold before the rule declines. The DP
#: below is linear in it; the cap is not for speed, it is that a bar with more
#: than this many undecided events is a bar nobody read.
BARE_STEM_MAX_UNKNOWNS = 24


def _frac(x: Any):
    from fractions import Fraction
    return Fraction(float(x)).limit_denominator(1000)


def bar_has_tuplet(log: Log, cell: Subject) -> Tuple[str, ...]:
    """Does this bar PRINT a tuplet? The reasons we know, or `()`.

    ROADMAP 2.102 (Sean's tiles 2026-10-12: a quarter in a 3-quarter tuplet
    settled as an eighth). EVERY bar-sum settlement counts a tuplet note at its
    written length -- a third too long -- so a bar that prints one is not a
    sum the arithmetic can speak for (rule 8: the answer is "cannot tell").
    Any bar-sum rule calls this first and declines on a non-empty answer.

    ⚠️ IT ONLY SEES WHAT THE READERS SAW, and that is the rule (Sean
    2026-10-13): a tuplet exists only where its printed marking (the 3 /
    bracket) is seen; an unmarked triplet is never inferred. The detector filed
    no `tuplet*`/`fingering3` box anywhere on Dvorak 8 pdf p4, where tile 6 is
    a real triplet, so there this returns `()`.

    Reasons: `tuplet_marker` (a `Q.TUPLET_MARKER` row under the cell that no
    human struck out) and `tuplet_ratio` (`adjudicate_tuplet` DECIDED a ratio
    on the cell).
    """
    reasons: List[str] = []
    for m in log.rows(Q.TUPLET_MARKER, cell, scope=Scope.SELF_AND_DESCENDANTS):
        refusal = log.verdict(Q.TUPLET_MARKER_IS_NOT_A_MARKER, m.subject)
        if (refusal is not None and refusal.outcome is Outcome.DECIDED
                and refusal.value is True):
            continue
        reasons.append("tuplet_marker")
        break
    ratio = log.verdict(Q.TUPLET_RATIO, cell)
    if ratio is not None and ratio.outcome is Outcome.DECIDED:
        reasons.append("tuplet_ratio")
    return tuple(reasons)


def _simultaneous_heads(log: Log, cell: Subject,
                        events: Sequence[Dict[str, Any]]) -> bool:
    """Do two heads of DIFFERENT events stand in one column?

    ROADMAP 2.102, tile 10 (Schumann 2, Peters p3): six dyads whose two heads
    sit 3-13 px apart in x were grouped as 12 events, so the bar sum counted
    every column twice and "landed" 6/4 on twelve eighths where the print has
    six quarters. A voice is a sequence: two heads whose centres are less
    than half a head apart cannot follow each other.
    """
    boxes = []
    for e in events:
        if e.get("kind") == "rest":
            continue
        for g in e.get("glyphs", ()):
            rows = log.rows(Q.GLYPH_BOX, Subject(
                Kind.GLYPH, cell.page, cell.system, cell.staff, cell.cell, g))
            if not rows:
                continue
            v = rows[0].value
            try:
                boxes.append((float(v[1]) + float(v[3]) / 2.0, float(v[3]),
                              id(e)))
            except (TypeError, ValueError, IndexError):
                continue
    boxes.sort()
    for (xa, wa, ea), (xb, wb, eb) in zip(boxes, boxes[1:]):
        if ea != eb and (xb - xa) < 0.5 * min(wa, wb):
            return True
    return False


@dataclass
class BarOutcome:
    """What `solve_bare_stem_bar` found in one bar. A probe's whole surface."""

    #: why the bar yielded nothing, or None when it was solved (even if no
    #: member was forced -- see `ambiguous`)
    decline: Optional[str] = None
    members: int = 0            # bare-stem narrowings in the bar
    unknowns: int = 0           # events with more than one admitted length
    landings: int = 0           # assignments of the unknowns that land the bar
    forced: int = 0             # bare-stem members the arithmetic forces
    ambiguous: int = 0          # members two landings disagree about
    lengthening_unwitnessed: int = 0   # 2.97: forced, but longer than the reader's best and the bar's ink is not wholly explained
    shortened_refused: int = 0  # forced to the shorter length, refused (Sean 2026-10-12)
    tip_not_clean: int = 0      # members the arithmetic forces but whose tip was not SEEN clean
    proposals: Optional[List[Proposal]] = None


#: The `adjudicate_meter` reasons whose value IS a printed reading (or an
#: unchanged carry of one that the bars did not overturn).
_PRINTED_METER_REASONS = ("voted", "carried", "carried_uncontested")


def _printed_meter_roots(log: Log, meter: Verdict, cell: Subject,
                         _depth: int = 0) -> Optional[Tuple[str, ...]]:
    """The printed time-signature READINGS a meter verdict ultimately used.

    `None` where the meter does not reach the print by `used` alone: a reason
    outside `_PRINTED_METER_REASONS`, a bar AT OR AFTER a printed CHANGE in its
    system (a different reading is the evidence there, and this rule does not
    guess which), or a chain that never reaches a template/glyph/OCR row.

    ⚠️ A SYSTEM WITH A PRINTED CHANGE STILL SERVES ITS BARS BEFORE IT. Brahms
    1's count page prints 9/8 at bar 8 and a return to 6/8 at bar 9; the first
    draft declined every bar of that system (all 45 narrowings on the page).
    The opening segment's evidence is the system's opening readings (or the
    carried meter), and a bar before the change is in force under exactly that.
    """
    if _depth > 40 or meter.outcome is not Outcome.DECIDED \
            or meter.reason not in _PRINTED_METER_REASONS:
        return None
    if _depth == 0:
        segs = (meter.value or {}).get("segments") or ()
        if len(segs) > 1 and cell.cell is not None \
                and int(cell.cell) >= int(segs[1].get("from_cell") or 0):
            return None
    if meter.reason == "voted":
        rows = [r for r in meter.used
                if (log.row(r) is not None
                    and log.row(r).quantity in (Q.METER_TEMPLATE, Q.METER_GLYPH,
                                                Q.METER_OCR))]
        return tuple(rows) or None
    for r in meter.used:
        src = log.row(r)
        if isinstance(src, Verdict) and src.quantity == Q.METER:
            # ROADMAP 2.136 W1 (flag `OMR_INFER_CARRIED_METER_FIX`, default ON): what a
            # carry carries is the meter in force at the END of the source system, not
            # its opening segment (2.79). Brahms 1/i opens 9/8, prints a return to 6/8
            # at bar 1, and every later system carries 6/8.
            sv = src.value or {}
            if carried_meter_fix_enabled():
                sv = (sv.get("segments") or [sv])[-1] or sv
            if sv.get("numerator") != (meter.value or {}).get(
                    "numerator") or sv.get(
                        "denominator") != (meter.value or {}).get("denominator"):
                return None
            return _printed_meter_roots(log, src, cell, _depth + 1)
    return None


def solve_bare_stem_bar(log: Log, cell: Subject, *,
                        any_reason: bool = False) -> BarOutcome:
    """One staff's bar: which bare-stem members does the arithmetic force?

    ⚠️⚠️ THE CLAIM, AND WHERE IT IS WEAK. Every DECIDED duration in the bar is
    held fixed; every NARROWED one may take any of its OWN candidates; the bar
    must land EXACTLY on the meter in force at it. A bare-stem member is
    settled only if EVERY landing gives it the same length, and the bar has at
    least one landing. It is NOT entailment: a missed note, a note the reader
    invented, a wrong DECIDED neighbour, a second voice on the staff or a
    mis-read meter each move the sum, and a unique landing through any of them
    is a confident wrong answer (rule 8). That is why the verdict is labelled
    INFERRED, why the flag is default OFF, and why the only legitimate score
    is the print.

    ⚠️ IT DOES NOT USE THE RANKING. The quarter-first order `adjudicate_
    duration` carries where the bare-stem evidence holds is a likelihood;
    nothing here reads `support` (rule (a) of `infer.py`). Where two landings
    exist the member stays narrowed -- choosing between them by the prior
    would be Sean's 0.76-0.80 laundered into an answer.
    """
    from collections import Counter
    from .consequences import (WITNESS_CLEAR, _bar_beats_at, _is_rest,
                               _left_the_bar, _missed_rest_witness,
                               _on_one_stem, _standing,
                               _bar_heads_are_clean, _bar_has_tuplet,
                               _shortens_without_evidence, _eighth_evidence)
    out = BarOutcome(proposals=[])
    notes = []
    abstained_elements = []
    for v in _standing(log, cell, Q.DURATION):
        if _left_the_bar(log, v.subject) is not None:
            continue
        if v.outcome not in (Outcome.DECIDED, Outcome.NARROWED):
            abstained_elements.append(v)
            continue
        notes.append(v)
    # ⚠️ ROADMAP 2.97 (`any_reason`): the SAME bar arithmetic over every
    # narrowed note of the bar, whatever refused its beams. The bare-stem rule
    # (2.81) keeps its own reading of the word; this widening is the second
    # rule's, and it is what `collapse_narrowed_by_bar` passes.
    def _is_member(v):
        return bool(any_reason and v.candidates and not _is_rest(v))

    members = [v for v in notes if v.outcome is Outcome.NARROWED
               and _is_member(v)]
    out.members = len(members)
    if not members:
        return out
    # ⚠️ ROADMAP 2.141h fix 3 (flag `OMR_WHOLE_REST_INK_LEAVES_BAR`, default OFF), RULE 8: a standing duration nobody sized
    # (ABSTAINED) is an element of the bar whose time we CANNOT TELL, and the sum below skips it as if it held none.
    # "Cannot tell" is never zero time: the bar's sum declines.
    from .consequences import whole_rest_ink_leaves_bar_enabled
    if abstained_elements and whole_rest_ink_leaves_bar_enabled():
        out.decline = "abstained_element_in_bar"
        return out
    # ROADMAP 2.102 (a): a bar that prints a tuplet is not a sum this
    # arithmetic can speak for.
    seen = bar_has_tuplet(log, cell)
    if "tuplet_marker" in seen and "tuplet_ratio" not in seen:
        # a tuplet is printed here but no ratio was decided, so the members'
        # lengths are not scaled and the sum is not the bar's
        out.decline = "tuplet_in_bar"
        return out
    meter = log.verdict(Q.METER, cell.at(Kind.SYSTEM))
    if meter is None or meter.outcome is not Outcome.DECIDED:
        out.decline = "no_decided_meter"
        return out
    expected = _bar_beats_at(meter, cell)
    if expected is None:
        out.decline = "no_meter_in_force"
        return out
    grouping = log.verdict(Q.EVENT, cell)
    if grouping is None or grouping.outcome is not Outcome.DECIDED:
        out.decline = "no_event_grouping"
        return out
    # ROADMAP 2.102, tile 10: heads standing in one column that the grouping
    # left as separate events are counted as successive in time.
    if _simultaneous_heads(log, cell, (grouping.value or {}).get("events", ())):
        out.decline = "simultaneous_heads_not_grouped"
        return out

    # ⚠️⚠️ THE METER MAY NOT BE THE BARS' OWN. `adjudicate_meter` weighs the
    # carry by the bars (its verdict's `basis` holds every duration of the
    # system), so reading its verdict would make the bar an umpire of itself
    # -- measured on both count pages: EVERY meter verdict has `Q.DURATION` in
    # its closure, and the first draft of this rule declined 99 of 102 Brahms
    # members and 24 of 26 Litolff ones for exactly that. What the meter
    # verdict USED is narrower: a `voted` meter used the template/glyph/OCR
    # readings of the printed time signature, a `carried` one used the earlier
    # system's meter verdict. Follow `used` to the printed readings and take
    # THOSE as the basis; a meter that does not reach the print that way (a
    # change, a meter derived from the bars) is declined by name.
    roots = _printed_meter_roots(log, meter, cell)
    if roots is None:
        out.decline = "meter_not_from_the_print"
        return out
    meter_closure = set()
    for rid in roots:
        meter_closure |= log.closure(rid)
    if any(v.id in meter_closure for v in members):
        out.decline = "meter_rests_on_these_bars"
        return out

    _witness: List[str] = []

    def _ink_witness(c):
        if not _witness:
            _witness.append(_missed_rest_witness(log, c)[0])
        return _witness[0]

    if any_reason and not _bar_heads_are_clean(
            log, cell, notes, ledger_owner_aware=ledger_owner_heads_enabled()):
        out.decline = "heads_not_this_staffs_own"
        return out
    # ROADMAP 2.319 r2 (manager, keeping what a tuplet marker means when the 2.81 bare-stem rule retired): the bar may not sum an UNREAD tuplet,
    # and only that. A marker a HUMAN struck out is no tuplet (human evidence outranks ours: `bar_has_tuplet` skips it); a marker whose ratio
    # was DECIDED is a tuplet seen and read (CLAUDE s4), its members' lengths already scaled, so the sum is the bar's -- the retired rule's
    # guard (`tuplet_marker` without `tuplet_ratio`, above). Declines here: a note carrying a tuplet/ratio on a bar with no decided ratio.
    if any_reason:
        seen = bar_has_tuplet(log, cell)
        if "tuplet_ratio" not in seen and ("tuplet_marker" in seen or _bar_has_tuplet(log, cell, notes, markers=False)):
            out.decline = "bar_holds_tuplet_evidence"
            return out
    by_glyph = {v.subject.glyph: v for v in notes}
    fixed = _frac(0)
    unknown_events: List[Tuple[List[Verdict], List[Any]]] = []
    seen = set()
    basis: List[str] = list(roots) + [grouping.id]
    for ev in (grouping.value or {}).get("events", ()):
        ms = [by_glyph[g] for g in ev.get("glyphs", ()) if g in by_glyph]
        if not ms:
            continue
        seen.update(m.id for m in ms)
        narrowed = [m for m in ms if m.outcome is Outcome.NARROWED]
        if not narrowed:
            beats = Counter(_frac(m.value.get("beats") or 0.0) for m in ms)
            fixed = fixed + beats.most_common(1)[0][0]
            basis.extend(m.id for m in ms)
            continue
        if len(narrowed) != len(ms):
            out.decline = "event_mixes_decided_and_narrowed"
            return out
        if any_reason and len(ms) >= 2 and not _on_one_stem(log, ms):
            out.decline = "chord_not_on_one_decided_stem"
            return out
        # ⚠️ SEAN'S RULE (2026-10-12): the widened rule never chooses a
        # shorter reading for a stem with no flag or beam read on it.
        opts = [tuple(sorted({_frac(c.value.get("beats")) for c in m.candidates
                              if isinstance(c.value, dict)
                              and c.value.get("beats") is not None
                              and not (any_reason
                                       and _shortens_without_evidence(m, c.value))}))
                for m in ms]
        if len(set(opts)) != 1 or not opts[0]:
            out.decline = "event_members_admit_different_lengths"
            return out
        unknown_events.append((ms, list(opts[0])))
    for v in notes:
        if v.id in seen:
            continue
        if v.outcome is Outcome.NARROWED:
            out.decline = "narrowed_note_outside_every_event"
            return out
        fixed = fixed + _frac(v.value.get("beats") or 0.0)
        basis.append(v.id)
    # the bar rests on the decided neighbours' verdicts; none of them may rest
    # on a narrowing it is about to collapse
    reach = set()
    for rid in basis:
        reach |= log.closure(rid)
    if any(m.id in reach for m in members):
        out.decline = "decided_neighbour_rests_on_the_narrowing"
        return out

    n = len(unknown_events)
    out.unknowns = n
    if n > BARE_STEM_MAX_UNKNOWNS:
        out.decline = "too_many_unknowns"
        return out
    target = _frac(expected)
    # prefix[i]: sum -> ways, using the unknowns before i, on top of `fixed`;
    # suffix[i]: sum -> ways, using the unknowns from i on
    prefix: List[Dict[Any, int]] = [{fixed: 1}]
    for _ms, opts in unknown_events:
        nxt: Dict[Any, int] = {}
        for s_, c_ in prefix[-1].items():
            for o in opts:
                nxt[s_ + o] = nxt.get(s_ + o, 0) + c_
        prefix.append(nxt)
    out.landings = prefix[-1].get(target, 0)
    if out.landings == 0:
        out.decline = "bar_does_not_add_up"
        return out
    suffix: List[Dict[Any, int]] = [dict() for _ in range(n + 1)]
    suffix[n] = {_frac(0): 1}
    for i in range(n - 1, -1, -1):
        cur: Dict[Any, int] = {}
        for s_, c_ in suffix[i + 1].items():
            for o in unknown_events[i][1]:
                cur[s_ + o] = cur.get(s_ + o, 0) + c_
        suffix[i] = cur
    # SEAN 2026-10-13: a tuplet exists only where its printed marking is SEEN
    # (the 3 / bracket); three unread stems never imply a hidden 3:2 group. A
    # bar that would add up only under an unmarked triplet gives no
    # confirmation (`bar_does_not_add_up`), and the written value stays what
    # the shape says (quarter: no flag or beam read).
    for i, (ms, opts) in enumerate(unknown_events):
        feasible = [o for o in opts
                    if any((target - s_ - o) in suffix[i + 1]
                           for s_ in prefix[i])]
        for m in ms:
            if not (m.outcome is Outcome.NARROWED and _is_member(m)):
                continue
            if len(feasible) != 1:
                out.ambiguous += 1
                continue
            # ⚠️ SEAN'S OWN CONDITION (2026-10-10): *a tip SEEN clean*. A head
            # whose stem-tip window was occupied, held flag ink, or was never
            # read is not that head, and a bar that "adds up" through a missed
            # note settles it wrongly -- the one wrong decision on Sean's hand
            # truth page (Brahms pdf 0, a flagged eighth) was exactly this: the
            # arithmetic landed through a note nobody read, and the tip window
            # was occupied. The 33 right ones all had a clean window.
            # ⚠️ 2.97: the bare-stem rule keeps Sean's tip condition as it
            # was. The widened rule (`any_reason`) asks for the OTHER
            # evidence the tip window stood in for -- that no mark was missed
            # -- instead: a head on a bare stem whose tip was not seen clean
            # is settled only if the bar's ink is wholly explained by the
            # standing glyphs (2.80's witness), and ANY lengthening past the
            # reader's own best candidate needs that witness too (a missed
            # rest or note fills the same gap: 2.80).
            top = next((c for c in m.candidates if isinstance(c.value, dict)
                        and c.value.get("beats") is not None), None)
            if any_reason and top is not None \
                    and feasible[0] > _frac(top.value["beats"]) \
                    and _ink_witness(cell) != WITNESS_CLEAR:
                out.lengthening_unwitnessed += 1
                continue
            hit = [c for c in m.candidates if isinstance(c.value, dict)
                   and c.value.get("beats") is not None
                   and _frac(c.value["beats"]) == feasible[0]]
            if len(hit) != 1:
                out.ambiguous += 1
                continue
            # ⚠️ SEAN 2026-10-12 (CLAUDE.md §10): *"only when we see evidence of
            # an eighth should it be called that"*, refined: the bar sum may
            # CONFIRM a value the ink supports, never SUPPLY one. A shorter
            # candidate (more beam levels than the longest) is settled only
            # where the member's OWN reading holds a stroke at least that deep
            # (`levels_certain` / `levels_possible`, refused-but-present
            # strokes included); a bare stem is never shortened by arithmetic
            # (tiles 6 and 10).
            levels = int(hit[0].value.get("beam_levels") or 0)
            floor = min(int(c.value.get("beam_levels") or 0)
                        for c in m.candidates if isinstance(c.value, dict))
            if levels > floor and not any_reason:
                d_ = m.detail or {}
                seen_levels = max(int(d_.get("levels_certain") or 0),
                                  int(d_.get("levels_possible") or 0))
                if seen_levels < levels:
                    out.shortened_refused += 1
                    continue
            out.forced += 1
            out.proposals.append(Proposal(
                subject=m.subject, value=hit[0].value,
                reason="the_bars_arithmetic_forces_this_length",
                basis=tuple(dict.fromkeys(basis)), witnesses=(),
                detail={
                    "expected_beats": float(target),
                    "bar_landings": out.landings,
                    "bar_unknown_events": n,
                    "bare_stem_likelihood": (m.detail or {}).get(
                        "bare_stem_likelihood"),
                    "chosen_candidate_support": hit[0].support,
                    # ⚠️ REPORTED, NEVER THE REASON (infer.py rule (a))
                    "was_readers_top_candidate": bool(
                        m.candidates and m.candidates[0].value is hit[0].value),
                    "reads_meter": True,
                    "eighth_evidence": (
                        list(_eighth_evidence(m)) if int(
                            hit[0].value.get("beam_levels") or 0) > 0 else None),
                }))
    return out


#: ROADMAP 2.158 (Sean 2026-10-17): the reason a lone event's narrowing is guessed from the bar.
LONE_EVENT_REASON = "lone_event_fills_bar"


def lone_event_decline(log: Log, cell: Subject) -> Tuple[Optional[str], Optional[Any]]:
    """ROADMAP 2.158 (`OMR_LONE_EVENT_FILLS_BAR`, Sean 2026-10-17: *"when there is just one note head type in the measure,
    and we know the meter, then I'm totally okay with it guessing"*). `(None, beats)` where this staff's bar holds exactly
    ONE event -- one head, or one chord on one decided stem -- every head of it NARROWED and none a rest, after setting aside
    what a DECIDED verdict took out of the bar; the meter at the bar is DECIDED and reaches the print (read, or a decided
    carry of a reading: never a meter the bars chose); no tuplet is seen; and exactly ONE of the event's OWN candidates (per
    head, and common to every head) fills the bar. Else `(why, None)`. A second event of any kind (a rest, an abstained
    element standing alone, a decided note) refuses: it is the busy bar Sean left confirm-only."""
    from .consequences import (_bar_beats_at, _bar_has_tuplet, _is_rest, _left_the_bar, _on_one_stem, _standing)
    standing = [v for v in _standing(log, cell, Q.DURATION) if _left_the_bar(log, v.subject) is None]
    if not standing:
        return "empty_bar", None
    if any(_is_rest(v) for v in standing):
        return "a_rest_in_the_bar", None
    grouping = log.verdict(Q.EVENT, cell)
    if grouping is None or grouping.outcome is not Outcome.DECIDED:
        return "no_event_grouping", None
    glyphs = {v.subject.glyph for v in standing}
    events = [set(ev.get("glyphs", ())) & glyphs for ev in (grouping.value or {}).get("events", ())]
    events = [e for e in events if e]
    if len(events) != 1:
        return "not_one_event", None
    if glyphs - events[0]:
        return "a_glyph_outside_every_event", None
    members = [v for v in standing if v.outcome in (Outcome.DECIDED, Outcome.NARROWED)]
    narrowed = [v for v in members if v.outcome is Outcome.NARROWED]
    if not narrowed or len(narrowed) != len(members):
        return "event_not_wholly_narrowed", None
    if len(narrowed) >= 2 and not _on_one_stem(log, narrowed):
        return "chord_not_on_one_decided_stem", None
    meter = log.verdict(Q.METER, cell.at(Kind.SYSTEM))
    if meter is None or meter.outcome is not Outcome.DECIDED:
        return "meter_not_decided", None
    if _printed_meter_roots(log, meter, cell) is None:
        return "meter_not_from_the_print", None
    expected = _bar_beats_at(meter, cell)
    if expected is None:
        return "no_meter_in_force", None
    if bar_has_tuplet(log, cell) or _bar_has_tuplet(log, cell, narrowed):
        return "tuplet_in_bar", None
    target = _frac(expected)
    fills = None
    for m in narrowed:
        lengths = [_frac(c.value.get("beats")) for c in (m.candidates or ())
                   if isinstance(c.value, dict) and c.value.get("beats") is not None]
        if sum(1 for b in lengths if b == target) != 1:
            return "not_exactly_one_candidate_fills", None
        if fills is None:
            fills = target
    return None, float(fills)


def _lone_event_guesses(log: Log, cell: Subject, props: List[Proposal], kept: List[Proposal]) -> List[Proposal]:
    """ROADMAP 2.158: the bar's proposals the 2.154 filter dropped that `lone_event_decline` admits, re-labelled
    `lone_event_fills_bar` (GUESSED; the harness carries the reader's candidates forward)."""
    import dataclasses
    from .consequences import lone_event_fills_bar_enabled
    if not lone_event_fills_bar_enabled():
        return []
    why, beats = lone_event_decline(log, cell)
    if why is not None:
        return []
    have = {id(p) for p in kept}
    out = []
    for p in props:
        if id(p) in have or not isinstance(p.value, dict) or _frac(p.value.get("beats")) != _frac(beats):
            continue
        out.append(dataclasses.replace(p, reason=LONE_EVENT_REASON,
                                       detail={**dict(p.detail or {}), "lone_event": True,
                                               "expected_beats": float(beats)}))
    return out


#: ROADMAP 2.597 (flags `OMR_BAR_FILLS_WITH_THE_LONGER` and `OMR_BAR_SETTLES_STEMLESS_BLACK_HEAD`, both default OFF): the reasons a note of two lengths is
#: guessed from the bar.
TWO_LENGTHS_LONGER_REASON = "bar_fills_with_the_longer"
TWO_LENGTHS_STEMLESS_REASON = "bar_settles_stemless_black_head"
#: ROADMAP 2.686 (a) (flag `OMR_BAR_FILLS_WITH_EITHER`, ON since landing run 11, 2026-12-27): whichever of the note's two lengths fills the bar, in blue.
TWO_LENGTHS_EITHER_REASON = "bar_fills_with_either"
#: 2.686 (a), guard two's ink test: a stem is a vertical stroke of at least this many of its own cell's staff spaces (`Q.STROKE` `length_spaces`,
#: the stroke's own ink). OURS, a cut: the two refused boxes it serves measure 3.7 and 4.3 (Brahms Timpani 8, Violin II 12); a quarter rest's
#: whole height is about 3 spaces, and a rest's zig-zag is read as several strokes, none of them one long vertical.
EITHER_STEM_MIN_SPACES = 2.5


def _real_refusal_in_bar(log: Log, cell: Subject) -> Optional[str]:
    """2.597: the fate of a box this bar refused that was a mark of its own (the counter's own test, `red_bar_reasons`: a duplicate, a clipped
    piece of the next staff, another mark's ink and another staff's box are not a loss), else None. The bar then holds something we did not read."""
    from .export import _NOT_A_GAP_REASONS
    from .red_bar_reasons import _is_piece
    from .consequences import _left_the_bar, _standing
    for q, pre in ((Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, "not_a_notehead:"), (Q.REST_IS_NOT_A_REST, "not_a_rest:")):
        for v in _standing(log, cell, q):
            if v.outcome is not Outcome.DECIDED or v.value is not True or _left_the_bar(log, v.subject) is None:
                continue
            reason = str(v.reason)
            if pre + reason in _NOT_A_GAP_REASONS or _is_piece(reason) or reason.startswith("owned_by"):
                continue
            return pre + reason
    return None


def _cell_strokes(log: Log, cell: Subject) -> Dict[int, Any]:
    """2.686 (a): this cell's `Q.STROKE` rows by stroke ordinal (the cell's own ink, GATHER)."""
    from .record import STROKE_GLYPH_BASE, Scope
    out: Dict[int, Any] = {}
    for r in log.rows(Q.STROKE, cell, scope=Scope.SELF_AND_DESCENDANTS):
        g = r.subject.glyph
        if g is not None and g >= STROKE_GLYPH_BASE:
            out[int(g) - STROKE_GLYPH_BASE] = r
    return out


def _box_strokes(log: Log, glyph: Subject) -> Tuple[int, ...]:
    """2.686 (a): the cell strokes a box claims (`Q.GLYPH_STROKES`, ink shares of the box's own ink)."""
    rows = log.rows(Q.GLYPH_STROKES, glyph)
    return tuple(int(k) for k in ((rows[-1].value or ()) if rows else ()))


def _refused_box_is_a_stem(log: Log, cell: Subject, glyph: Subject, head_strokes: Set[int], strokes: Dict[int, Any]) -> bool:
    """2.686 (a), guard two asked its real question: is the refused box's ink a note's STEM (with what hangs on it), so the box took no time?
    Read from the INK, never the box: the box's own claimed strokes hold one vertical stroke at least `EITHER_STEM_MIN_SPACES` long that TOUCHES a
    head's round ink (a `blob` stroke a note of this bar claims), and every other stroke of the box touches that vertical (a flag or beam piece on
    the stem) and is no head's ink. Brahms Timpani 8: the quarter-rest box is the stem of the note before (stroke into a head); Brahms Violin II 12:
    three rest boxes on the narrowed note's own stem and flag. NEVER: a box with no stroke of its own, a box holding a head's ink, a short stroke."""
    own = _box_strokes(log, glyph)
    if not own or any(k in head_strokes for k in own):
        return False

    def touches(k):
        r = strokes.get(k)
        return {int(t[0]) for t in ((r.detail or {}).get("touches") or ()) if isinstance(t, (list, tuple)) and t} if r is not None else set()

    stems = []
    for k in own:
        r = strokes.get(k)
        if r is None or r.value != "vertical":
            continue
        if float((r.detail or {}).get("length_spaces") or 0.0) < EITHER_STEM_MIN_SPACES:
            continue
        if any(t in head_strokes and strokes.get(t) is not None and strokes[t].value == "blob" for t in touches(k)):
            stems.append(k)
    if not stems:
        return False
    return all(k in stems or (touches(k) & set(stems)) for k in own)


def _ink_runs_past_the_crop(log: Log, cell: Subject, glyph: Subject) -> bool:
    """2.686 (a), guard two: a box refused as cut by the bar's crop (`rest_clipped_by_crop`) whose every ink component (`Q.GLYPH_STROKES`
    `page_ink`, page pixels) runs out past this bar's own rectangle (`Q.CELL_BOX`) at the top or the bottom: the mark is the neighbour staff's ink
    the crop cut, read in that staff's own bar (family_precision's own docstring), not a mark of this bar. Ink, never the box: the box's edge is
    what the refusal measured; this asks where the ink itself goes. NEVER a box with no ink, nor one whose ink stays inside the bar."""
    from .record import Scope
    rows = log.rows(Q.GLYPH_STROKES, glyph)
    comps = [c for c in (((rows[-1].detail or {}).get("page_ink") or ()) if rows else ()) if isinstance(c, (list, tuple)) and len(c) >= 7]
    cb = log.rows(Q.CELL_BOX, cell, scope=Scope.SELF_AND_ANCESTORS)
    box = cb[-1].value if cb else None
    if not comps or not (isinstance(box, (list, tuple)) and len(box) == 4):
        return False
    y0, y1 = float(box[1]), float(box[3])
    return all(float(c[4]) < y0 or float(c[6]) > y1 for c in comps)


def _refusal_left_in_bar(log: Log, cell: Subject, *, either: bool = False) -> Optional[str]:
    """`_real_refusal_in_bar`, and under 2.686 (a) (`either`) a refused box whose own ink is a note's stem (`_refused_box_is_a_stem`) is no
    unread mark: it took no time."""
    if not either:
        return _real_refusal_in_bar(log, cell)
    from .export import _NOT_A_GAP_REASONS
    from .red_bar_reasons import _is_piece
    from .consequences import _is_rest, _left_the_bar, _standing
    head_strokes: Optional[Set[int]] = None
    strokes: Optional[Dict[int, Any]] = None
    for q, pre in ((Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, "not_a_notehead:"), (Q.REST_IS_NOT_A_REST, "not_a_rest:")):
        for v in _standing(log, cell, q):
            if v.outcome is not Outcome.DECIDED or v.value is not True or _left_the_bar(log, v.subject) is None:
                continue
            reason = str(v.reason)
            if pre + reason in _NOT_A_GAP_REASONS or _is_piece(reason) or reason.startswith("owned_by"):
                continue
            if head_strokes is None:
                head_strokes = set()
                for d in _standing(log, cell, Q.DURATION):
                    if _left_the_bar(log, d.subject) is None and not _is_rest(d):
                        head_strokes.update(_box_strokes(log, d.subject))
                strokes = _cell_strokes(log, cell)
            if _refused_box_is_a_stem(log, cell, v.subject, head_strokes, strokes or {}):
                continue
            if reason == "rest_clipped_by_crop" and _ink_runs_past_the_crop(log, cell, v.subject):
                continue
            return pre + reason
    return None


def _printed_segment_in_force(meter: Verdict, cell: Subject) -> bool:
    """2.686 (a), guard `meter_not_from_the_print` asked its real question for a bar AFTER a printed change in its system: the change in force at
    this bar was itself read off the print (page fact: a meter change is printed on every staff at one bar and HOLDS until the printed return).
    True where the segment in force is corroborated, read on at least two staves, and no bar contradicts it. NEVER for the bars before the
    change (the 2.597 path serves those) or a segment the bars outweigh."""
    if meter is None or meter.outcome is not Outcome.DECIDED or cell.cell is None:
        return False
    segs = (meter.value or {}).get("segments") or ()
    if len(segs) < 2 or int(cell.cell) < int(segs[1].get("from_cell") or 0):
        return False
    seg = [s for s in segs if int(s.get("from_cell") or 0) <= int(cell.cell)][-1]
    return (seg.get("corroborated") is True and not int(seg.get("bars_contradict") or 0)
            and len(seg.get("staves_reading_it") or ()) >= 2)


def _one_voice_but_for_this_note(log: Log, cell: Subject) -> bool:
    """2.686 (a), guard `not_one_voice` asked its real question: the voices reader abstained ONLY because the narrowed note's own line cannot be
    summed (`no_voice_convention_fits` with the merged sum unknown and exactly one stream unknown), and the other line alone does NOT fill the
    bar -- so it is no voice of its own and the bar is one line. The caller then needs the whole line (every other event plus the chosen length)
    to fill the bar exactly: the voices reader's own `one_voice_sums` rule. NEVER where the reader decided two voices, nor where the other line
    fills the bar by itself (two full voices fit), nor where the merged sum was known."""
    from .adjudicators.rhythm import VOICE_SUM_EPSILON_QUARTERS
    v = log.verdict(Q.VOICES, cell.at(Kind.CELL))
    if v is None or v.outcome is not Outcome.ABSTAINED or v.reason != "no_voice_convention_fits":
        return False
    d = v.detail or {}
    if d.get("merged_quarters") is not None or d.get("target_quarters") is None:
        return False
    sq = list(d.get("stream_quarters") or ())
    if len(sq) != 2 or sum(1 for x in sq if x is None) != 1:
        return False
    known = [float(x) for x in sq if x is not None][0]
    return known < float(d["target_quarters"]) - VOICE_SUM_EPSILON_QUARTERS


def _is_guessed_length(log: Log, v: Verdict) -> bool:
    """2.597: a DECIDED length that is itself a guess (written blue): an INFER / `reconcile_duration` value, a head-ink guess that marks blue, or
    the black head with no stem found (2.399) that EXPORT writes blue. A bar holding one is no witness for another note."""
    if any((v.decider or "").startswith(p) for p in _GUESSED_LENGTH_DECIDERS):
        return True
    d = v.detail or {}
    g = d.get("head_ink_guess")
    if g and g.get("marks_blue", g.get("rule") != "head_ink_not_one_head"):
        return True
    from .adjudicators.rhythm import no_stem_found_guess
    hs = log.verdict(Q.HEAD_STEM, v.subject)
    if hs is not None and no_stem_found_guess(
            {"outcome": v.outcome.value, "value": v.value, "supersedes": v.supersedes, "detail": d},
            {"outcome": hs.outcome.value, "reason": hs.reason}) is not None:
        return True
    return False


def _stemless_black_head(log: Log, members: Sequence[Verdict]) -> bool:
    """2.597 (the 2026-12-09 widening): every head is a BLACK head the stem reader found NO stem for (its own abstention, 2.399's test), with no flag
    attached, narrowed to exactly a quarter or an eighth (no dots). The stem reader says it; this reads no ink."""
    from .adjudicators.rhythm import _NO_STEM_FOUND_REASONS
    for m in members:
        hs = log.verdict(Q.HEAD_STEM, m.subject)
        d = m.detail or {}
        if (hs is None or hs.outcome is not Outcome.ABSTAINED or hs.reason not in _NO_STEM_FOUND_REASONS
                or d.get("flags_attached") or d.get("flag_levels") or d.get("stems_attached")
                or "Black" not in str(d.get("head") or "")):
            return False
        vals = [c.value for c in (m.candidates or ()) if isinstance(c.value, dict)]
        if sorted((float(x.get("beats") or 0), int(x.get("dots") or 0)) for x in vals) != [(0.5, 0), (1.0, 0)]:
            return False
    return True


def _lengths_differ_by_a_dot(per: Sequence[Dict[Any, List[Any]]], shorter: Any, longer: Any) -> bool:
    """2.597: the longer exists only by a dot the shorter lacks (or the reverse): no dot reader placed it for the pair, so the bar may not pick it
    (2.596: a Litolff Horns bar took a dot nobody placed that way)."""
    return any(int(b[shorter][0].get("dots") or 0) != int(b[longer][0].get("dots") or 0) for b in per)


def two_lengths_decline(log: Log, cell: Subject, *, either: bool = False) -> Tuple[Optional[str], Optional[Dict[str, Any]]]:
    """ROADMAP 2.597 (`OMR_BAR_FILLS_WITH_THE_LONGER`, `OMR_BAR_SETTLES_STEMLESS_BLACK_HEAD`, both default OFF). `(None, plan)` where this staff's bar may
    settle ONE note of two lengths from the bar, else `(why, plan-or-None)`. THE RULE, as a musician says it: where every other note and rest in the bar is
    read, and one note could be one of two lengths, and the longer of the two fills the bar exactly, write the longer, in blue. Never where anything else
    in the bar is unread, guessed or left out; never a length the note's own marks do not offer; never move a note that is read. THE WIDENING (his
    2026-12-09 words, ours in scope): a black head the stem reader found no stem for, a quarter or an eighth, takes whichever of the two fills the bar.
    The two lengths are the note's own readers' candidates; the bar only chooses between them (no ink, no box is read here).

    `plan` carries `members`, `shorter`, `longer`, `fills` ("longer" / "shorter" / None), `stemless`. The caller applies the switches. Reused from
    `lone_event_decline` (2.158): `no_event_grouping`, `chord_not_on_one_decided_stem`, `meter_not_decided`, `meter_not_from_the_print`,
    `no_meter_in_force`, `tuplet_in_bar`; its `a_glyph_outside_every_event` is `more_than_one_note_unread` here. Not applicable: `not_one_event` and
    `a_rest_in_the_bar` (a bar of several events and rests is this rule's very case), `event_not_wholly_narrowed` (here the OTHER notes are decided).
    Added: one voice (as 2.359), every other length DECIDED and not itself a guess, no abstained element, no refused box that was a mark of its own, no
    dot that differs between the two lengths.

    `either=True` is ROADMAP 2.686 (a) (`OMR_BAR_FILLS_WITH_EITHER`): three guards ask their real question instead of tripping on the note's own
    doubt -- a refused box whose own ink is a note's stem took no time (`_refused_box_is_a_stem`); a bar after a printed change in its system is
    under that printed change (`_printed_segment_in_force`); a bar the voices reader left open only because this note's line cannot be summed is
    one line when the other line alone does not fill it (`_one_voice_but_for_this_note`, the whole line must then fill). The dot guard keeps only
    its dotted direction: the bar may choose the plain length, never add a dot (`the_bar_would_add_a_dot`). `either=False` is 2.597 unchanged."""
    from .consequences import (_bar_beats_at, _bar_has_tuplet, _is_rest, _left_the_bar, _on_one_stem, _standing)
    from . import one_note as _one
    from .bar_length import bar_length
    standing = [v for v in _standing(log, cell, Q.DURATION) if _left_the_bar(log, v.subject) is None]
    if not standing:
        return "empty_bar", None
    if any(v.outcome not in (Outcome.DECIDED, Outcome.NARROWED) for v in standing):
        return "something_else_in_the_bar_unread", None
    if _refusal_left_in_bar(log, cell, either=either) is not None:
        return "a_box_of_the_bar_was_refused", None
    narrowed = [v for v in standing if v.outcome is Outcome.NARROWED]
    if not narrowed:
        return "nothing_narrowed", None
    if any(_is_rest(v) for v in narrowed):
        return "a_rest_of_the_bar_is_narrowed", None
    grouping = log.verdict(Q.EVENT, cell)
    if grouping is None or grouping.outcome is not Outcome.DECIDED:
        return "no_event_grouping", None
    glyphs = {v.subject.glyph for v in narrowed}
    events = [set(ev.get("glyphs", ())) for ev in (grouping.value or {}).get("events", ())]
    holding = [e for e in events if e & glyphs]
    if len(holding) != 1 or not glyphs <= holding[0]:
        return "more_than_one_note_unread", None
    mates = [v for v in standing if v.subject.glyph in holding[0]]
    if len(mates) != len(narrowed):
        return "event_mixes_decided_and_narrowed", None
    if len(narrowed) >= 2 and not _on_one_stem(log, narrowed):
        return "chord_not_on_one_decided_stem", None
    others = [v for v in standing if v.outcome is Outcome.DECIDED]
    if any(_is_guessed_length(log, v) for v in others):
        return "something_else_in_the_bar_guessed", None
    meter = log.verdict(Q.METER, cell.at(Kind.SYSTEM))
    if meter is None or meter.outcome is not Outcome.DECIDED:
        return "meter_not_decided", None
    if _printed_meter_roots(log, meter, cell) is None and not (either and _printed_segment_in_force(meter, cell)):
        return "meter_not_from_the_print", None
    expected = _bar_beats_at(meter, cell)
    if expected is None:
        return "no_meter_in_force", None
    if bar_has_tuplet(log, cell) or _bar_has_tuplet(log, cell, standing):
        return "tuplet_in_bar", None
    one_line = False
    if not _one.one_voice(log, cell):
        if not (either and _one_voice_but_for_this_note(log, cell)):
            return "not_one_voice", None
        one_line = True             # the reader's own one-line sum, with the chosen length: checked by `fills` below
    per = []
    for m in narrowed:
        by: Dict[Any, List[Any]] = {}
        for c in (m.candidates or ()):
            if isinstance(c.value, dict) and c.value.get("beats") is not None:
                by.setdefault(_frac(c.value["beats"]), []).append(c.value)
        per.append(by)
    if len({frozenset(b) for b in per}) != 1:
        return "event_members_admit_different_lengths", None
    lengths = sorted(per[0])
    if len(lengths) != 2 or any(len(v) != 1 for b in per for v in b.values()):
        return "not_exactly_two_lengths", None
    shorter, longer = lengths
    by_dot = _lengths_differ_by_a_dot(per, shorter, longer)
    if by_dot and not either:
        return "the_two_lengths_differ_by_a_dot", None
    rest = bar_length(log, cell, others)
    if rest.unknown or not rest.known:
        return "bar_length_unknown", None
    target = _frac(expected)
    got = _frac(rest.value)
    fills = "longer" if got + longer == target else "shorter" if got + shorter == target else None
    plan = {"members": narrowed, "shorter": float(shorter), "longer": float(longer), "fills": fills,
            "stemless": _stemless_black_head(log, narrowed), "expected_beats": float(target), "others": others}
    if either:
        plan.update(one_line_mended=one_line, differ_by_a_dot=bool(by_dot))
    if fills is None:
        return "neither_length_fills_the_bar", plan
    if either and by_dot:
        chosen, other = (longer, shorter) if fills == "longer" else (shorter, longer)
        if any(int(b[chosen][0].get("dots") or 0) > int(b[other][0].get("dots") or 0) for b in per):
            return "the_bar_would_add_a_dot", plan
    return None, plan


def _two_length_guesses(log: Log, cell: Subject, props: List[Proposal]) -> List[Proposal]:
    """ROADMAP 2.597: the note of two lengths a bar of read notes settles, as a GUESSED proposal (the harness carries both candidates forward and
    writes it blue). Switch one (`OMR_BAR_FILLS_WITH_THE_LONGER`): the longer, where it fills. Switch two (`OMR_BAR_SETTLES_STEMLESS_BLACK_HEAD`): for a
    black head with no stem found, quarter or eighth, whichever fills. A note another rule of this stage already settled is not taken twice."""
    from .consequences import (_standing, bar_fills_with_either_enabled, bar_fills_with_the_longer_enabled,
                               bar_settles_stemless_black_head_enabled)
    one, two = bar_fills_with_the_longer_enabled(), bar_settles_stemless_black_head_enabled()
    out = _two_length_guesses_2597(log, cell, props, one, two) if (one or two) else []
    if out or not bar_fills_with_either_enabled():
        return out
    return _either_length_guesses(log, cell, props)


def _either_length_guesses(log: Log, cell: Subject, props: List[Proposal]) -> List[Proposal]:
    """ROADMAP 2.686 (a) (`OMR_BAR_FILLS_WITH_EITHER`, default ON since landing run 11, 2026-12-27; Sean 2026-12-26 "Whichever fills only Blue"). THE RULE, as a musician says
    it: where every other note and rest of the bar is read, the bar is one line, the meter is printed, and one note's own marks leave it exactly
    two lengths, it takes whichever of the two fills the bar, in blue, both lengths kept. NEVER a third length (only the note's own two
    candidates); never where a read chord-mate stands on its stem (`event_mixes_decided_and_narrowed`); never where a witness rests on this very
    note (`_missed_dot_basis`'s cycle check); never a dot the bar alone would add; never a read note moved. Runs only where 2.597's two switches
    proposed nothing; their behaviour is untouched."""
    from .consequences import _standing
    why, plan = two_lengths_decline(log, cell, either=True)
    if why is not None:
        return []
    standing = list(_standing(log, cell, Q.DURATION))
    why_b, basis = _either_basis(log, cell, plan["members"], standing)
    if why_b is not None:
        return []
    have = {p.subject for p in props}
    chosen = plan[plan["fills"]]
    out = []
    for m in plan["members"]:
        if m.subject in have:
            continue
        cand = [c.value for c in m.candidates if isinstance(c.value, dict) and _frac(c.value.get("beats")) == _frac(chosen)]
        if len(cand) != 1:
            return []
        out.append(Proposal(
            subject=m.subject, value=cand[0], reason=TWO_LENGTHS_EITHER_REASON, basis=basis, witnesses=(),
            detail={"expected_beats": plan["expected_beats"], "two_lengths": [plan["shorter"], plan["longer"]], "fills": plan["fills"],
                    "one_line_mended": bool(plan.get("one_line_mended")), "differ_by_a_dot": bool(plan.get("differ_by_a_dot")),
                    "reads_meter": True}))
    return out


def _either_basis(log: Log, cell: Subject, marked: Sequence[Verdict], standing: Sequence[Verdict]) -> Tuple[Optional[str], Tuple[str, ...]]:
    """2.686 (a): `_missed_dot_basis`'s rule (the cycle check: no witness may rest on the marked note), with two differences. For a bar after a
    printed change (the mended meter guard) the printed roots are the meter verdict's own printed readings (`Q.METER_TEMPLATE` / `Q.METER_GLYPH` /
    `Q.METER_OCR` it used), never the meter verdict itself; none of them -> declines `meter_not_from_the_print`. An ABSTAINED voices verdict is
    left out of the basis (it witnesses nothing)."""
    meter = log.verdict(Q.METER, cell.at(Kind.SYSTEM))
    if meter is None:
        return "meter_not_decided", ()
    roots = _printed_meter_roots(log, meter, cell)
    if roots is None:
        roots = tuple(r for r in meter.used if log.row(r) is not None
                      and log.row(r).quantity in (Q.METER_TEMPLATE, Q.METER_GLYPH, Q.METER_OCR))
    if not roots:
        return "meter_not_from_the_print", ()
    grouping = log.verdict(Q.EVENT, cell)
    voices = log.verdict(Q.VOICES, cell)
    # a voices reader that ABSTAINED (the mended one-line guard) is no witness the guess rests on: the line's own sum is, and that is the
    # bar's other notes below. A DECIDED voices verdict stays in the basis, as 2.597's.
    if voices is not None and voices.outcome is not Outcome.DECIDED:
        voices = None
    mine = {m.id for m in marked}
    basis = list(roots) + [grouping.id] + ([voices.id] if voices is not None else []) + [v.id for v in standing if v.id not in mine]
    reach = set()
    for rid in basis:
        reach |= log.closure(rid)
    if mine & reach:
        return "a_witness_rests_on_the_marked_note", ()
    return None, tuple(dict.fromkeys(basis))


def _two_length_guesses_2597(log: Log, cell: Subject, props: List[Proposal], one: bool, two: bool) -> List[Proposal]:
    """2.597's two switches, exactly as before 2.686 (moved out of `_two_length_guesses` unchanged)."""
    from .consequences import _standing
    why, plan = two_lengths_decline(log, cell)
    if why is not None:
        return []
    stemless = bool(plan["stemless"] and two)
    if plan["fills"] == "longer":
        if not (one or stemless):
            return []
    elif not stemless:                      # only the shorter fills: this is the widening's, for a stemless black head alone
        return []
    standing = list(_standing(log, cell, Q.DURATION))
    why_b, basis = _missed_dot_basis(log, cell, plan["members"], standing)
    if why_b is not None:
        return []
    have = {p.subject for p in props}
    chosen = plan[plan["fills"]]
    out = []
    for m in plan["members"]:
        if m.subject in have:
            continue
        cand = [c.value for c in m.candidates if isinstance(c.value, dict) and _frac(c.value.get("beats")) == _frac(chosen)]
        if len(cand) != 1:
            return []
        out.append(Proposal(
            subject=m.subject, value=cand[0],
            reason=TWO_LENGTHS_STEMLESS_REASON if stemless else TWO_LENGTHS_LONGER_REASON,
            basis=basis, witnesses=(),
            detail={"expected_beats": plan["expected_beats"], "two_lengths": [plan["shorter"], plan["longer"]], "fills": plan["fills"],
                    "stemless_black_head": bool(plan["stemless"]), "reads_meter": True}))
    return out


#: ROADMAP 2.359 (flag `OMR_MISSED_DOT_TWO_WITNESSES`, default ON): the reason a note held {plain, dotted} by an unread round mark
#: in its dot place (ADJUDICATE `rhythm.MISSED_DOT_REASON`) is guessed dotted from the bar.
MISSED_DOT_FILLS_REASON = "missed_dot_fills_bar"
#: what already wrote a value GUESSED; a bar holding one is no witness for another note (the bar inherits every guess in it)
_GUESSED_LENGTH_DECIDERS = ("infer:", "reconcile_duration")


def missed_dot_decline(log: Log, cell: Subject) -> Tuple[Optional[str], List[Verdict]]:
    """ROADMAP 2.359: `(None, marked)` where this staff's bar may be guessed to dot every note an unread round mark holds between
    plain and dotted (`marked`, each NARROWED `dot_ink_no_box`), else `(why, [])`. The rule, as a musician says it: the bar -- every
    other note and rest in it read -- is short by exactly the dots of the marked notes. Two witnesses from two sources: the ink (its
    own round mark) and the bar. NEVER: a bar holding anything unread, narrowed for another reason, or already guessed for its length
    (the bar is then no witness); a marked note in a chord or a tuplet; a bar that is not one voice; a meter that does not reach the
    print; a bar that adds up only with SOME of the marked notes dotted (every mark must be a dot, or none is written: rule 8)."""
    from . import one_note as _one
    from .adjudicators.rhythm import MISSED_DOT_REASON, missed_dot_enabled
    from .consequences import _bar_beats_at, _bar_has_tuplet, _is_rest, _left_the_bar, _standing
    if not missed_dot_enabled():
        return "flag_off", []
    standing = [v for v in _standing(log, cell, Q.DURATION) if _left_the_bar(log, v.subject) is None]
    marked = [v for v in standing if v.outcome is Outcome.NARROWED and v.reason == MISSED_DOT_REASON]
    if not marked:
        return "no_marked_note", []
    for v in standing:
        if v in marked:
            continue
        if v.outcome is not Outcome.DECIDED:
            return "something_else_in_the_bar_unread", []
        if any((v.decider or "").startswith(p) for p in _GUESSED_LENGTH_DECIDERS):
            return "a_length_in_the_bar_is_already_guessed", []
    meter = log.verdict(Q.METER, cell.at(Kind.SYSTEM))
    if meter is None or meter.outcome is not Outcome.DECIDED:
        return "meter_not_decided", []
    if _printed_meter_roots(log, meter, cell) is None:
        return "meter_not_from_the_print", []
    expected = _bar_beats_at(meter, cell)
    if expected is None:
        return "no_meter_in_force", []
    if bar_has_tuplet(log, cell) or _bar_has_tuplet(log, cell, standing):
        return "tuplet_in_bar", []
    if not _one.one_voice(log, cell):
        return "not_one_voice", []
    grouping = log.verdict(Q.EVENT, cell)
    if grouping is None or grouping.outcome is not Outcome.DECIDED:
        return "no_event_grouping", []
    glyphs = {v.subject.glyph for v in standing}
    for ev in (grouping.value or {}).get("events", ()):
        members = set(ev.get("glyphs", ())) & glyphs
        if len(members) > 1 and any(m.subject.glyph in members for m in marked):
            return "marked_note_in_a_chord", []
    from .bar_length import bar_length
    plain = bar_length(log, cell, standing, first_candidate=True)      # every marked note at its plain (first) candidate
    if plain.unknown:
        return "bar_length_unknown", []
    add = 0.0
    for m in marked:
        vals = [c.value for c in (m.candidates or ()) if isinstance(c.value, dict)]
        if len(vals) != 2 or int(vals[0].get("dots") or 0) != 0 or int(vals[1].get("dots") or 0) != 1:
            return "marked_note_not_plain_or_dotted", []
        add += float(vals[1]["beats"]) - float(vals[0]["beats"])
    if _frac(plain.value) == _frac(expected):
        return "bar_adds_up_plain", []
    if _frac(plain.value + add) != _frac(expected):
        return "bar_not_short_by_exactly_the_dots", []
    why, _ = _missed_dot_basis(log, cell, marked, standing)
    if why is not None:
        return why, []
    return None, marked


def _missed_dot_basis(log: Log, cell: Subject, marked: Sequence[Verdict], standing: Sequence[Verdict]
                      ) -> Tuple[Optional[str], Tuple[str, ...]]:
    """ROADMAP 2.359: what the guess rests on -- the PRINTED meter readings (never the meter verdict: the carry is weighed by
    the bars, so its closure holds every duration of the system, this note's narrowing included -- meter -> dot -> meter, which
    `Log.record` refuses: the first replay of this lane raised `UphillConsequence` on Brahms), the event grouping, the one-voice
    verdict and the bar's other read notes; exactly `solve_bare_stem_bar`'s basis rule. `(why, ())` where any of them rests on a
    marked note's narrowing (then the bar is no independent witness and the rule declines)."""
    meter = log.verdict(Q.METER, cell.at(Kind.SYSTEM))
    roots = _printed_meter_roots(log, meter, cell) if meter is not None else None
    if not roots:
        return "meter_not_from_the_print", ()
    grouping = log.verdict(Q.EVENT, cell)
    voices = log.verdict(Q.VOICES, cell)
    mine = {m.id for m in marked}
    basis = list(roots) + [grouping.id] + ([voices.id] if voices is not None else []) + [v.id for v in standing if v.id not in mine]
    reach = set()
    for rid in basis:
        reach |= log.closure(rid)
    if mine & reach:
        return "a_witness_rests_on_the_marked_note", ()
    return None, tuple(dict.fromkeys(basis))


def _missed_dot_guesses(log: Log, cell: Subject) -> List[Proposal]:
    """ROADMAP 2.359: each marked note of a bar `missed_dot_decline` admits, dotted -- GUESSED (blue; the harness carries both
    candidates forward). The basis is `_missed_dot_basis` (no meter verdict: no cycle)."""
    why, marked = missed_dot_decline(log, cell)
    if why is not None:
        return []
    from .consequences import _bar_beats_at, _left_the_bar, _standing
    standing = [v for v in _standing(log, cell, Q.DURATION) if _left_the_bar(log, v.subject) is None]
    _, basis = _missed_dot_basis(log, cell, marked, standing)
    meter = log.verdict(Q.METER, cell.at(Kind.SYSTEM))
    expected = _bar_beats_at(meter, cell)
    out = []
    for m in marked:
        dotted = [c.value for c in m.candidates if isinstance(c.value, dict) and int(c.value.get("dots") or 0) == 1][0]
        out.append(Proposal(
            subject=m.subject, value=dotted, reason=MISSED_DOT_FILLS_REASON,
            basis=basis, witnesses=(),
            detail={"expected_beats": float(expected), "marked_notes_in_bar": len(marked),
                    "mark_row": ((m.detail or {}).get("missed_dot") or {}).get("mark_row"), "reads_meter": True}))
    return out


@rule(
    inference=Inference.COLLAPSE_NARROWED_BY_BAR,
    target=Q.DURATION,
    reads=(Q.METER, Q.EVENT, Q.DURATION, Q.GLYPH_OWNER,
           Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, Q.REST_IS_NOT_A_REST,
           Q.VOICES,        # ROADMAP 2.359 (OFF): the missed-dot bar is one voice
           Q.HEAD_STEM,     # ROADMAP 2.597 (OFF): a black head the stem reader found no stem for
           Q.GLYPH_STROKES, Q.STROKE,   # ROADMAP 2.686 (a) (OFF): a refused box whose own ink is a note's stem,
           Q.CELL_BOX),                 # or the neighbour's ink the crop cut
    scope=Kind.CELL,
    sideways=False,
    switch=NARROWED_BAR_SWITCH,
    bound=(
        "It collapses a NARROWED duration -- a head, or every head of a "
        "chord together (one stem, one value) -- to one of that reader's OWN "
        "candidates and nothing else; only inside one staff's bar whose "
        "meter is DECIDED and reaches the PRINTED time signature by `used` "
        "(never a meter the bars themselves chose), whose events are grouped, "
        "whose decided notes are held fixed, and where the bar lands EXACTLY "
        "on the meter under at least one assignment of the narrowed events "
        "and EVERY landing gives the member the same length. Two landings "
        "that disagree leave it narrowed. A member whose reason is a bare "
        "stem needs its tip seen clean (Sean's 2.81 condition) or the bar's "
        "ink wholly explained by the standing glyphs; any lengthening past "
        "the reader's best-supported candidate needs that ink witness too "
        "(a missed rest or note fills the same gap, 2.80). It never reads "
        "`support` and never overturns a DECIDED verdict."),
    why_witnesses_are_independent=(
        "It counts no witnesses: the evidence is arithmetic over the bar's "
        "other durations and the printed meter, which are NOT independent "
        "of the ink being summed -- a missed note, a second voice or a "
        "wrong decided neighbour move the sum and the rule cannot see them. "
        "That correlation is declared here rather than hidden behind a "
        "witness count, which is why the verdict is labelled and the rule "
        "is gated."),
)
def collapse_narrowed_by_bar(log: Log, cell: Subject) -> List[Proposal]:
    """A narrowed head's (or chord's) value, settled by the bar's sum alone.

    ROADMAP 2.97. Which stage, and why: the answer does not FOLLOW (a missed
    rest, a spurious head or a wrong decided neighbour each move the sum), it
    is merely BEST -- so it is INFER's, labelled, gated, and bounded to the
    reader's own candidates. See `solve_bare_stem_bar(any_reason=True)`.
    """
    from .consequences import bar_sum_confirm_only
    props = solve_bare_stem_bar(log, cell, any_reason=True).proposals or []
    if bar_sum_confirm_only():
        # ROADMAP 2.154: the bar never chooses among a narrowing's candidates (either arm) -- except that it may CONFIRM a
        # bare stem's unbeamed value (Sean 2026-10-16, "it can confirm"), never its eighth.
        kept: List[Proposal] = []     # 2.319: the bare-stem confirmation went with the bar-crop beam reader's `beam_discounted_uncertain`
        # ROADMAP 2.158 (`OMR_LONE_EVENT_FILLS_BAR`, default ON, Sean 2026-10-17): and a bar holding ONE event under a known meter may
        # still be guessed to the one candidate that fills it (Sean 2026-10-17).
        props = kept + _lone_event_guesses(log, cell, props, kept)
    # ROADMAP 2.359 (`OMR_MISSED_DOT_TWO_WITNESSES`, default ON): a note an unread round mark holds {plain, dotted}, dotted where the
    # read bar is short by exactly the marks' dots; its own label, and it takes the note from any other guess of this rule.
    props = props + _two_length_guesses(log, cell, props)       # ROADMAP 2.597 (both switches default OFF)
    dots = _missed_dot_guesses(log, cell)
    if dots:
        mine = {p.subject for p in dots}
        props = [p for p in props if p.subject not in mine] + dots
    return props


# ─────────────────────────────────────────────────────────────────────────────
# Rule 9 -- a NARROWED dynamic, collapsed to the candidate the INK scores closest
# ─────────────────────────────────────────────────────────────────────────────

#: The letter reader must have scored the winning completion at least this well
#: (its confidence over the open letter's ink, the lower of two erasures), and
#: its lead over the runner-up must be at least `INK_PICK_MARGIN`. Both are
#: CONVENTION ASSUMED -- not measured on a corpus -- and NOT CONFIRMED by Sean;
#: WHAT WOULD FALSIFY THEM: a blue dynamic that is the wrong letter on a print
#: the margin would have refused. Each pick records its scores and winning
#: margin (ROADMAP 2.106), so the near calls are countable.
INK_PICK_MIN_SCORE = 0.3
INK_PICK_MARGIN = 0.15


@rule(
    inference=Inference.COLLAPSE_DYNAMIC_BY_INK,
    switch=DYNAMIC_INK_PICK_SWITCH,
    target=Q.DYNAMIC,
    reads=(Q.DYNAMIC, Q.DYNAMIC_LETTER),
    scope=Kind.CELL,
    sideways=False,
    bound=(
        "It collapses a NARROWED `dynamic` -- a bar whose only dynamic run has "
        "an unread letter beside the letters that were read -- to one of that "
        "reader's OWN completions and nothing else, only where the cell holds "
        "exactly one unspellable run, the winning completion's ink score "
        f"(`completion_support`: the letter reader's own confidence for the "
        f"letter it puts in each open slot, the lower of two staff-line "
        f"erasures) is at least {INK_PICK_MIN_SCORE} and leads the runner-up "
        f"by at least {INK_PICK_MARGIN}. A tie, or an open letter nobody "
        "scored, leaves it narrowed (EXPORT then writes `dyn.`). It reads no "
        "word frequency from the document and never overturns a DECIDED "
        "verdict."),
    why_witnesses_are_independent=(
        "It counts no witnesses: the evidence is ONE reader's scores for the "
        "open letter over the same ink (two erasures of it), so it is one "
        "signal and is labelled a guess; a second witness would have to come "
        "from a different source, and the document's own dynamics are not "
        "evidence about THIS mark's letter (Sean 2026-10-13)."),
)
def collapse_dynamic_by_ink(log: Log, cell: Subject) -> List[Proposal]:
    """The closest dynamic the ink can name, for a dynamic with an unread letter.

    ROADMAP 2.107. Which stage, and why: the letter reader saw the letters and
    could not read one; the answer does not FOLLOW, it is merely BEST -- so it
    is INFER's, labelled (blue in the file), bounded to the reader's own
    completions, and recorded with the margin it won by."""
    prior = log.verdict(Q.DYNAMIC, cell)
    if prior is None or prior.outcome is not Outcome.NARROWED:
        return []
    detail = prior.detail or {}
    unspellable = [w for w in (detail.get("words") or [])
                   if isinstance(w, dict) and not w.get("spelled")]
    if len(unspellable) != 1:
        return []
    ranked = sorted(((float(c.support), str(c.value))
                     for c in (prior.candidates or ())), reverse=True)
    if len(ranked) < 2:
        return []
    (top, word), (second, runner) = ranked[0], ranked[1]
    if top < INK_PICK_MIN_SCORE or (top - second) < INK_PICK_MARGIN:
        return []
    return [Proposal(
        subject=cell, value=word, reason="ink_evidence", basis=(), witnesses=(),
        detail={"ink_scores": {w: s for s, w in ranked},
                "margin": round(top - second, 4), "margin_axis": "ink_score_gap",
                "margin_unit": "letter-reader confidence, lower of two erasures",
                "runner_up": runner, "min_score": INK_PICK_MIN_SCORE,
                "required_margin": INK_PICK_MARGIN})]


# ─────────────────────────────────────────────────────────────────────────────
# Rule 10 -- a clef holds until a clef that was READ replaces it (ROADMAP 2.374 (b))
# ─────────────────────────────────────────────────────────────────────────────


@rule(
    inference=Inference.CARRY_CLEF_PAST_UNREAD_MARK,
    switch=UNREAD_CARRY_SWITCH,
    target=Q.PITCH,
    reads=(Q.PITCH, Q.CLEF, Q.CLAIMED_AREA, Q.NOTEHEAD_STAFF_POSITION),
    scope=Kind.STAFF,
    sideways=False,
    bound=(
        "It collapses a NARROWED pitch -- one `restate_pitch` filed because a clef-shaped mark before the head was not read -- to the pitch "
        "under the clef that was READ last before that mark, which is one of that verdict's OWN candidates (the others are the pitches "
        "under the mark's family's clefs), and nothing else. It acts only on a head whose position was read and whose clef was read BEFORE "
        "the unread mark (the header's if it was DECIDED, or a change read inside the line); with no clef read before the mark EVALUATE "
        "filed nothing and there is nothing to carry. It never overturns a DECIDED pitch, never moves a head, never reads `support`, and "
        "never lets a clef READ after the mark be carried over: a read change after the mark has already pitched the head."),
    why_witnesses_are_independent=(
        "It counts no witnesses: the evidence is that the clef was read before the mark and nothing read replaced it, which is a prior "
        "(a clef holds until the printed return), not a count. A mark that really IS a change makes every note after it wrong, and the rule "
        "cannot see that -- which is why the verdict is labelled (blue in the file), carries the other clefs' pitches as candidates, and "
        "the unread mark itself is still counted and marked."),
)
def carry_clef_past_unread_mark(log: Log, staff: Subject) -> List[Proposal]:
    """The carried clef's pitch for a head an unread clef-shaped mark stopped, as a labelled guess.

    ROADMAP 2.374 (b). Which stage, and why: that the clef holds is a convention (page-facts: a change HOLDS until the printed return), but
    that a mark we could not read is NOT the return is the bet -- the mark may well be a clef (24 of 24 judged notes stood after one that is a
    real clef in the print). The answer does not FOLLOW, it is merely BEST, so it is INFER's, labelled, bounded to EVALUATE's own candidates."""
    from .consequences import UNREAD_CARRY_NARROWED_REASON
    out: List[Proposal] = []
    for v in log.verdicts(Q.PITCH, staff, scope=Scope.SELF_AND_DESCENDANTS):
        if v.outcome is not Outcome.NARROWED or v.reason != UNREAD_CARRY_NARROWED_REASON:
            continue
        cur = log.verdict(Q.PITCH, v.subject)
        if cur is None or cur.id != v.id:
            continue
        d = dict(v.detail or {})
        # the pick, among EVALUATE's own candidates only: where the reader saw the mark as a clef of a kind and only lacked room on its cuts
        # (a STRONG candidate: both witnesses passed), that below-the-bar reading; else the clef that holds
        pitch, pick = d.get("carried_pitch"), "carried_clef"
        if d.get("mark_pitch") is not None and any(str(c.value) == str(d.get("mark_pitch")) for c in (v.candidates or ())):
            pitch, pick = d.get("mark_pitch"), ("mark_read_below_the_bar" if d.get("mark_basis") == "below_the_bar" else "mark_family_prior")
        if pitch is None or not any(str(c.value) == str(pitch) for c in (v.candidates or ())):
            continue
        out.append(Proposal(subject=v.subject, value=pitch, reason="clef_carried_past_unread_mark", basis=tuple(v.basis or ()), witnesses=(),
                            detail={"carried_clef": d.get("carried_clef"), "carried_pitch": d.get("carried_pitch"), "mark_kind": d.get("mark_kind"),
                                    "mark_pitch": d.get("mark_pitch"), "mark_basis": d.get("mark_basis"), "pick": pick, "candidate_clefs": d.get("candidate_clefs"),
                                    "unread_mark": d.get("unread_mark"), "position": d.get("position")}))
    return out


# ─────────────────────────────────────────────────────────────────────────────
# Rule 11 -- a far chord's third by the walk along its stem (ROADMAP 2.685)
# ─────────────────────────────────────────────────────────────────────────────


@rule(
    inference=Inference.FAR_CHORD_THIRD_BY_STEM_WALK,
    switch=FAR_CHORD_STEM_WALK_SWITCH,
    target=Q.PITCH,
    reads=(Q.PITCH, Q.NOTEHEAD_POSITION, Q.FAR_CHORD_STEM_WALK),
    scope=Kind.STAFF,
    sideways=False,
    bound=(
        "It collapses a NARROWED pitch -- one `restate_pitch` filed where the walk along a far chord's stem contested this head's place and "
        "the two heads do not touch -- to the pitch at the walk's place, which is the first of that verdict's OWN two candidates (the other "
        "is the pitch at the readers' place), and nothing else. It never acts where the heads touch (there the third follows and EVALUATE "
        "wrote it), never overturns a DECIDED pitch, never moves a head the walk did not contest, never reads `support`."),
    why_witnesses_are_independent=(
        "It counts no witnesses: the walk and the ledger count come off one raster and count once. The choice rests on a prior -- two heads "
        "on one stem a third apart is the common chord, and the walk's count crosses the same ledger lines the reader counts at the head, "
        "read at the bare stem where no head ink covers them. A stroke across the stem that is not a ledger line (a slur, a beam) would fool "
        "it, which is why the verdict is labelled (blue in the file) and carries the readers' pitch beside it."),
)
def far_chord_third_by_stem_walk(log: Log, staff: Subject) -> List[Proposal]:
    """The walk's pitch for a far chord head the walk contested where the two heads do not touch, as a labelled guess.

    ROADMAP 2.685. Which stage, and why: where the heads are one blot of touching ink they are a third (Sean 2026-12-23) and EVALUATE writes
    it; where they stand apart a third is merely the likelier chord -- nothing forbids a fourth or a second there -- so it is INFER's,
    labelled, bounded to EVALUATE's own two candidates."""
    from . import far_chord_stem_walk as _FW
    out: List[Proposal] = []
    for v in log.verdicts(Q.PITCH, staff, scope=Scope.SELF_AND_DESCENDANTS):
        if v.outcome is not Outcome.NARROWED or v.reason != _FW.NARROWED_PITCH_REASON:
            continue
        cur = log.verdict(Q.PITCH, v.subject)
        if cur is None or cur.id != v.id:
            continue
        cands = list(v.candidates or ())
        if len(cands) != 2:
            continue
        d = dict(v.detail or {})
        out.append(Proposal(subject=v.subject, value=cands[0].value, reason=_FW.THIRD_GUESS_REASON, basis=tuple(v.basis or ()), witnesses=(),
                            detail={"walk_place": d.get("walk_place"), "readers_place": d.get("readers_place"),
                                    "agreed_head_place": d.get("agreed_head_place"), "touching": False,
                                    "candidate_sources": list(_FW.SOURCES)}))
    return out


# ─────────────────────────────────────────────────────────────────────────────
# Rule 11b -- a note printed exactly like its neighbours on the staff takes their place (ROADMAP 2.752)
# ─────────────────────────────────────────────────────────────────────────────


@rule(
    inference=Inference.SAME_PRINT_SAME_PLACE,
    switch=SAME_PRINT_SWITCH,
    target=Q.PITCH,
    reads=(Q.PITCH, Q.NOTEHEAD_POSITION, Q.SAME_PRINT),
    scope=Kind.STAFF,
    sideways=False,
    bound=(
        "It collapses a NARROWED pitch -- one `restate_pitch` filed because the notes of the same staff printed exactly like this one stand at "
        "another line or space by their own ledger lines -- to the pitch at their place, which is the first of that verdict's OWN two "
        "candidates (the other is the pitch at this head's own place), and nothing else. The likeness, the vote and its nevers are "
        "`same_print.rule`'s, asked at ADJUDICATE; this rule never looks at another staff, never overturns a DECIDED pitch, never adds a "
        "note, never reads `support`."),
    why_witnesses_are_independent=(
        "They are not independent sources, and it does not count them as such: every copy of the print is on one scan. Each is OTHER ink than "
        "this head's, read by its own ledger count, so a fault of this head's ink or box is not shared; a fault of the plate itself, or of "
        "the counter on every copy alike, would be. That is why the verdict is labelled (blue in the file) and carries this head's own "
        "pitch beside it."),
)
def same_print_same_place(log: Log, staff: Subject) -> List[Proposal]:
    """The like prints' pitch for a far head they contest, as a labelled guess.

    ROADMAP 2.752 (Sean 2026-12-30). Which stage, and why: that the same print stands for the same note is the likeliest reading, not a forced
    one -- an engraver can print two notes a step apart nearly alike -- so the choice is INFER's, bounded to EVALUATE's own two candidates."""
    from . import same_print as _SP
    out: List[Proposal] = []
    for v in log.verdicts(Q.PITCH, staff, scope=Scope.SELF_AND_DESCENDANTS):
        if v.outcome is not Outcome.NARROWED or v.reason != _SP.NARROWED_PITCH_REASON:
            continue
        cur = log.verdict(Q.PITCH, v.subject)
        if cur is None or cur.id != v.id:
            continue
        cands = list(v.candidates or ())
        if len(cands) != 2:
            continue
        d = dict(v.detail or {})
        out.append(Proposal(subject=v.subject, value=cands[0].value, reason=_SP.GUESS_REASON, basis=tuple(v.basis or ()), witnesses=(),
                            detail={k: d.get(k) for k in ("same_print_place", "readers_place", "own_lines_counted", "printed_like",
                                                          "least_alike", "candidate_sources")}))
    return out


# ─────────────────────────────────────────────────────────────────────────────
# Rule 11b -- the sign another instrument prints, among the ones a note was left open between (ROADMAP 2.762)
# ─────────────────────────────────────────────────────────────────────────────
# Registered BEFORE the other accidental rules: where a partner names the sign, it is asked first and they find the note no longer open.


@rule(
    inference=Inference.CHOOSE_SIGN_ANOTHER_PART_PRINTS,
    switch=SIGN_FROM_ANOTHER_PART_SWITCH,
    target=Q.ACCIDENTAL,
    reads=(Q.ACCIDENTAL, Q.SIGN_PRINTED_BY_ANOTHER_PART),
    scope=Kind.STAFF,
    sideways=True,
    bound=(
        "It collapses a NARROWED alteration of a note `confirm_sign_by_another_part` filed -- a sign stands on the note, and another instrument "
        "prints one plainly on the same sounding letter at the same beat, music before 1900 -- to the partner's sign, which must be one of the "
        "narrowing's own candidates, and nothing else. Never over a DECIDED alteration, never a note with no sign, never a move or a letter."),
    why_witnesses_are_independent=(
        "The witness is another staff's own sign: other ink, another player. It is read by the same readers from the same scan, so it is not "
        "a second source; the choice is labelled a guess, with the other candidates beside it."),
)
def choose_sign_another_part_prints(log: Log, staff: Subject) -> List[Proposal]:
    """ROADMAP 2.762 rule A. Sean 2027-01-01: the same pitch names our sign (EXPORT writes it black), an octave away names it too but it stays
    blue ("Pre 1900 yes in blue")."""
    out: List[Proposal] = []
    for w in log.verdicts(Q.SIGN_PRINTED_BY_ANOTHER_PART, staff, scope=Scope.SELF_AND_DESCENDANTS):
        v = log.verdict(Q.ACCIDENTAL, w.subject)
        if w.outcome is not Outcome.DECIDED or v is None or v.outcome is not Outcome.NARROWED:
            continue
        cands = [str(c.value) for c in (v.candidates or ())]
        if str(w.value) not in cands:
            continue
        same = list((w.detail or {}).get("partners_same_pitch") or ())
        out.append(Proposal(subject=w.subject, value=w.value,
                            reason="named_by_another_part_at_the_same_pitch" if same else "named_by_another_part_an_octave_away",
                            # the open verdict's own basis only: the confirmation was reached THROUGH that verdict, so resting on it would be a loop
                            basis=tuple(v.basis or ()), witnesses=(),
                            detail={**{k: (v.detail or {}).get(k) for k in ("accidental_glyph", "sign_before")},
                                    # EXPORT prints the sign itself only for a row that says it is printed on this note
                                    "printed": bool((v.detail or {}).get("printed")),
                                    "other_alterations": [c for c in cands if c != str(w.value)], "open_reason": v.reason, "confirmation": w.id,
                                    "partners": list((w.detail or {}).get("partners") or ()), "partners_same_pitch": same}))
    return out


# ─────────────────────────────────────────────────────────────────────────────
# Rule 12 -- a note with a sign read before it shows the sign's spelling (ROADMAP 2.669 rule 1)
# ─────────────────────────────────────────────────────────────────────────────


@rule(
    inference=Inference.CHOOSE_SIGNED_SPELLING,
    switch=SIGNED_SPELLING_SWITCH,
    target=Q.ACCIDENTAL,
    reads=(Q.ACCIDENTAL, Q.SIGN_BY_ITS_INK, Q.SIGN_BEFORE_NOTE),
    scope=Kind.STAFF,
    sideways=False,
    # ROADMAP 2.711: its narrowing is also filed by the bounded second EVALUATE -- `respell_accidental` brought back over a staff whose key
    # INFER filled (`fill_part_key`) or whose pitches INFER wrote (2.374 r3) -- after this rule's one pass; it is asked again over those
    # narrowings only (`infer.choose_after_bounded_evaluate`). Before 2.711 they reached EXPORT unchosen and it raised.
    after_bounded_evaluate=True,
    bound=(
        "It collapses a NARROWED alteration -- one `respell_accidental` left open because a sign read by its own ink stands before the note "
        "(or before an earlier note of its bar at the same letter and octave) -- to the sign's alteration, which is one of that verdict's two "
        "OWN candidates (the other is the key's), and nothing else. It never overturns a DECIDED alteration (a printed sign's carry supersedes "
        "the narrowing first), never moves a head, never reads `support`, and never acts on a narrowing of any other reason."),
    why_witnesses_are_independent=(
        "It counts no witnesses: the evidence is the sign's own ink, read before this note (2.638 / 2.653), which the key's spelling does not "
        "contradict -- the key says what holds where no sign stands. It is one signal and is labelled a guess (blue in the file); the key's "
        "spelling is carried beside it."),
)
def choose_signed_spelling(log: Log, staff: Subject) -> List[Proposal]:
    """The sign's spelling, for a note EVALUATE left open between it and the key's.

    ROADMAP 2.669 rule 1 (Sean 2026-12-26: *"With the signs"*). Which stage, and why: a sign stands before the note and its own ink was read, but
    not surely enough to write it plain; the key's spelling no longer follows. That the sign is the note's is the BEST answer, not a forced one,
    so it is INFER's, labelled (blue), bounded to EVALUATE's two candidates (`signed_spelling` for the rule and its nevers)."""
    from . import signed_spelling as _SS
    out: List[Proposal] = []
    for v in log.verdicts(Q.ACCIDENTAL, staff, scope=Scope.SELF_AND_DESCENDANTS):
        if v.outcome is not Outcome.NARROWED or v.decider != "respell_accidental" or v.reason not in _SS.REASONS:
            continue
        cur = log.verdict(Q.ACCIDENTAL, v.subject)
        if cur is None or cur.id != v.id:
            continue                    # a printed sign's carry, or another rule, already settled this note
        d = dict(v.detail or {})
        signed = d.get("signed_alteration")
        if not any(str(c.value) == str(signed) for c in (v.candidates or ())):
            continue
        out.append(Proposal(subject=v.subject, value=signed, reason=_SS.INFER_REASON, basis=tuple(v.basis or ()), witnesses=(),
                            detail={"printed": bool(d.get("printed")), "key_alteration": d.get("key_alteration"), "signed_kind": d.get("signed_kind"),
                                    "sign_before": d.get("sign_before"), "open_reason": v.reason, "read_from": "ink"}))
    return out


# ─────────────────────────────────────────────────────────────────────────────
# Rule 13 -- another staff's plainly printed sign on the same sounding note (ROADMAP 2.669 rule 2)
# ─────────────────────────────────────────────────────────────────────────────


@rule(
    inference=Inference.CHOOSE_OTHER_STAFF_SIGN,
    switch=OTHER_STAFF_SIGN_SWITCH,
    target=Q.ACCIDENTAL,
    reads=(Q.ACCIDENTAL,),
    scope=Kind.STAFF,
    sideways=True,
    bound=(
        "It collapses a NARROWED alteration -- one `narrow_by_another_staffs_sign` filed because another staff plainly prints a sign on the "
        "same sounding note (same beat, or same bar where this note's own ink left its sign open between kinds) -- to that staff's spelling, "
        "which is one of the verdict's two OWN candidates (the other is what this staff's reading gives), and nothing else. It never "
        "overturns a DECIDED alteration (a printed sign of the note's own supersedes the narrowing first), never moves a head, never changes "
        "a letter, and never acts on a narrowing of any other decider."),
    why_witnesses_are_independent=(
        "The witnesses are other staves' signs: other ink, other players, boxed or read by their own readers -- never this note's ink. Two "
        "witnesses of one staff count once (EVALUATE requires every witness to agree, so one is enough to fire and none may dissent). It is "
        "labelled a guess (blue in the file) with this staff's own spelling beside it."),
)
def choose_other_staff_sign(log: Log, staff: Subject) -> List[Proposal]:
    """The other staff's spelling, for a note EVALUATE left open between it and this staff's own.

    ROADMAP 2.669 rule 2. Which stage, and why: nothing on this staff's page says the note is altered, but the other players print the sign
    on the note they sound with it; that the note is played the same is the BEST answer (a missed sign), not a forced one -- INFER's, labelled
    (blue), bounded to EVALUATE's two candidates (`other_staff_sign` for the rule and its nevers)."""
    from . import other_staff_sign as _OS
    out: List[Proposal] = []
    for v in log.verdicts(Q.ACCIDENTAL, staff, scope=Scope.SELF_AND_DESCENDANTS):
        if v.outcome is not Outcome.NARROWED or v.decider != _OS.DECIDER or v.reason not in _OS.REASONS:
            continue
        cur = log.verdict(Q.ACCIDENTAL, v.subject)
        if cur is None or cur.id != v.id:
            continue
        d = dict(v.detail or {})
        want = d.get("other_staff_alteration")
        if not any(str(c.value) == str(want) for c in (v.candidates or ())):
            continue
        wit = tuple(dict.fromkeys(w.get("note") for w in (d.get("witnesses") or ()) if w.get("note")))
        out.append(Proposal(subject=v.subject, value=want, reason=_OS.INFER_REASON, basis=tuple(v.basis or ()), witnesses=(),
                            detail={"printed": False, "written_alteration": d.get("written_alteration"), "case": d.get("case"),
                                    "witness_notes": list(wit), "open_reason": v.reason}))
    return out


# ─────────────────────────────────────────────────────────────────────────────
# Rule 14 -- the sign a boxed sign's whole shape and its class both name, against its strokes (ROADMAP 2.690 rule 1)
# ─────────────────────────────────────────────────────────────────────────────


@rule(
    inference=Inference.CHOOSE_SIGN_TWO_READINGS,
    switch=SIGN_TWO_READINGS_SWITCH,
    target=Q.ACCIDENTAL,
    reads=(Q.ACCIDENTAL, Q.ACCIDENTAL_OWNER, Q.SIGN_BEFORE_NOTE),
    scope=Kind.STAFF,
    sideways=False,
    bound=(
        "It collapses a NARROWED alteration -- one `narrow_sign_two_readings` filed because the one boxed sign tied to a note was read as one "
        "sign by its strokes and as one other sign by BOTH its whole shape on the page and the detector's class -- to that other sign, which "
        "is one of the verdict's two OWN candidates (the other is the strokes'), and nothing else. It never overturns a DECIDED alteration, "
        "never moves a head, never changes a letter, never adds a sign where none was boxed and tied, and never acts on a narrowing of any "
        "other decider."),
    why_witnesses_are_independent=(
        "It counts no independent witnesses and says so: the strokes, the whole shape and the detector's class are three readings of ONE "
        "ink, which count once ([4.7]). That is why nothing here is decided -- the choice is labelled a guess (blue in the file) and the "
        "strokes' spelling is carried beside it. The whole-shape reading is of the page's ink with the staff lines in place; the strokes are "
        "read in the bar's staff-erased image, where a natural loses an upright to a neighbouring sign or the eraser -- a different "
        "preparation of the same raster, not a second source."),
)
def choose_sign_two_readings(log: Log, staff: Subject) -> List[Proposal]:
    """The sign two other readings share, for a note EVALUATE left open between it and the strokes' sign.

    ROADMAP 2.690 rule 1. Which stage, and why: one sign stands before the note and its readers name two signs; which the engraver cut is
    the BEST answer, not a forced one -- INFER's, labelled (blue), bounded to EVALUATE's two candidates (`sign_two_readings` for the rule
    and its nevers)."""
    from . import sign_two_readings as _ST
    return _choose_reopened_sign(log, staff, _ST.DECIDER, _ST.REASONS, _ST.INFER_REASON)


@rule(
    inference=Inference.CHOOSE_SIGN_AT_NOTES_HEIGHT,
    switch=SIGN_AT_NOTES_HEIGHT_SWITCH,
    target=Q.ACCIDENTAL,
    reads=(Q.ACCIDENTAL, Q.SIGN_AT_NOTES_HEIGHT),
    scope=Kind.STAFF,
    sideways=False,
    after_bounded_evaluate=True,        # its narrowing is also filed by the bounded second EVALUATE, over a key or letter INFER filled (as 2.711)
    bound=(
        "It collapses a NARROWED alteration -- one `narrow_sign_at_notes_height` filed because a sign stands level with this note of a chord and the "
        "note was spelled otherwise -- to that sign, one of the verdict's two OWN candidates (the other is the spelling it had), and nothing "
        "else. It never overturns a DECIDED alteration, never moves a head, never changes a letter, and never acts on a narrowing of any "
        "other decider."),
    why_witnesses_are_independent=(
        "It counts no independent witnesses and says so: one ink, read once at the note's own height ([4.7]); its cut-offs were tuned on two "
        "publishers' plates, so the choice is labelled a guess (blue in the file) and the spelling the note had is carried beside it."),
)
def choose_sign_at_notes_height(log: Log, staff: Subject) -> List[Proposal]:
    """ROADMAP 2.751: the sign level with a chord's note, for a note EVALUATE left open between it and the spelling it had. The BEST answer, not a forced
    one -- INFER's, labelled (blue), bounded to EVALUATE's two candidates (`sign_at_notes_height` for the rule and its nevers)."""
    from . import sign_at_notes_height as _SNH
    return _choose_reopened_sign(log, staff, _SNH.DECIDER, _SNH.REASONS, _SNH.INFER_REASON)


def _choose_reopened_sign(log: Log, staff: Subject, decider: str, reasons: Sequence[str], infer_reason: str) -> List[Proposal]:
    """ROADMAP 2.690 rules 1 and 2: for every alteration of `staff` standing NARROWED by `decider`, the proposal of the OTHER reading's sign
    (`others_alteration`), which must be one of the narrowing's own candidates."""
    out: List[Proposal] = []
    for v in log.verdicts(Q.ACCIDENTAL, staff, scope=Scope.SELF_AND_DESCENDANTS):
        if v.outcome is not Outcome.NARROWED or v.decider != decider or v.reason not in reasons:
            continue
        cur = log.verdict(Q.ACCIDENTAL, v.subject)
        if cur is None or cur.id != v.id:
            continue                    # a nearer sign, or another rule, already settled this note
        d = dict(v.detail or {})
        want = d.get("others_alteration")
        if not any(str(c.value) == str(want) for c in (v.candidates or ())):
            continue
        out.append(Proposal(subject=v.subject, value=want, reason=infer_reason, basis=tuple(v.basis or ()), witnesses=(),
                            detail={"printed": bool(d.get("printed")), "strokes_alteration": d.get("strokes_alteration"),
                                    "accidental_glyph": d.get("accidental_glyph"), "sign_before": d.get("sign_before"),
                                    "open_reason": v.reason, "read_from": "ink"}))
    return out


# ─────────────────────────────────────────────────────────────────────────────
# Rule 15 -- the detector's sign where the strokes' flat has a bowl taller than a flat's (ROADMAP 2.690 rule 2)
# ─────────────────────────────────────────────────────────────────────────────


@rule(
    inference=Inference.CHOOSE_FLAT_BOWL_TOO_TALL,
    switch=FLAT_BOWL_TOO_TALL_SWITCH,
    target=Q.ACCIDENTAL,
    reads=(Q.ACCIDENTAL, Q.ACCIDENTAL_OWNER),
    scope=Kind.STAFF,
    sideways=False,
    bound=(
        "It collapses a NARROWED alteration -- one `narrow_flat_bowl_too_tall` filed because the one boxed sign tied to a note was read as a "
        "flat by its strokes on a bowl taller than a flat's, while the detector's class names another sign -- to the detector's sign, which "
        "is one of the verdict's two OWN candidates (the other is the flat), and nothing else. It never overturns a DECIDED alteration, never "
        "moves a head, never changes a letter, never adds a sign where none was boxed and tied, and never acts on a narrowing of any other "
        "decider."),
    why_witnesses_are_independent=(
        "It counts no independent witnesses and says so: the strokes and the detector's class read ONE ink ([4.7]). The strokes' own figure "
        "(the bowl's height) says their flat is not a flat's shape; the class only names what else the box may hold. Nothing is decided -- "
        "the choice is labelled a guess (blue in the file) and the flat is carried beside it."),
)
def choose_flat_bowl_too_tall(log: Log, staff: Subject) -> List[Proposal]:
    """The detector's sign, for a note EVALUATE left open between it and a flat whose bowl is taller than a flat's.

    ROADMAP 2.690 rule 2. Which stage, and why: that the strokes' flat is doubtful is read from the ink; which sign it is instead is the
    BEST answer, not a forced one -- INFER's, labelled (blue), bounded to EVALUATE's two candidates (`sign_two_readings`)."""
    from . import sign_two_readings as _ST
    return _choose_reopened_sign(log, staff, _ST.TALL_DECIDER, _ST.TALL_REASONS, _ST.TALL_INFER_REASON)


# ─────────────────────────────────────────────────────────────────────────────
# Rule 16 -- the detector's sign where the strokes' sharp has uprights shorter than a sharp's (ROADMAP 2.690 rule 3)
# ─────────────────────────────────────────────────────────────────────────────


@rule(
    inference=Inference.CHOOSE_SHARP_UPRIGHTS_TOO_SHORT,
    switch=SHARP_UPRIGHTS_TOO_SHORT_SWITCH,
    target=Q.ACCIDENTAL,
    reads=(Q.ACCIDENTAL, Q.ACCIDENTAL_OWNER),
    scope=Kind.STAFF,
    sideways=False,
    bound=(
        "It collapses a NARROWED alteration -- one `narrow_sharp_uprights_too_short` filed because the one boxed sign tied to a note was read "
        "as a sharp by its strokes on two level uprights shorter than a sharp's, while the detector's class names another sign -- to the "
        "detector's sign, which is one of the verdict's two OWN candidates (the other is the sharp), and nothing else. It never overturns a "
        "DECIDED alteration, never moves a head, never changes a letter, never adds a sign where none was boxed and tied, and never acts on "
        "a narrowing of any other decider."),
    why_witnesses_are_independent=(
        "It counts no independent witnesses and says so: the strokes and the detector's class read ONE ink ([4.7]). The strokes' own figure "
        "(the height of the uprights) says their sharp is not a sharp's shape; the class only names what else the box may hold. Nothing is "
        "decided -- the choice is labelled a guess (blue in the file) and the sharp is carried beside it."),
)
def choose_sharp_uprights_too_short(log: Log, staff: Subject) -> List[Proposal]:
    """The detector's sign, for a note EVALUATE left open between it and a sharp whose uprights are shorter than a sharp's.

    ROADMAP 2.690 rule 3. Which stage, and why: that the strokes' sharp is doubtful is read from the ink; which sign it is instead is the
    BEST answer, not a forced one -- INFER's, labelled (blue), bounded to EVALUATE's two candidates (`sign_two_readings`)."""
    from . import sign_two_readings as _ST
    return _choose_reopened_sign(log, staff, _ST.SHORT_DECIDER, _ST.SHORT_REASONS, _ST.SHORT_INFER_REASON)


# ─────────────────────────────────────────────────────────────────────────────
# Rule 17 -- a head on its chord-mates' stem by a weaker sign takes that stem's length (ROADMAP 2.687 round 4)
# ─────────────────────────────────────────────────────────────────────────────

#: The four parts of a length a stem carries for every head on it (page fact: on a wind staff every note on one stem shares one written value).
_STEM_VALUE_KEYS = ("beats", "written", "dots", "beam_levels")


def _length_of(v: Any) -> Optional[Tuple[Any, ...]]:
    if not isinstance(v, Mapping) or v.get("is_rest"):
        return None
    try:
        return tuple(float(v.get(k) or 0) for k in _STEM_VALUE_KEYS)
    except (TypeError, ValueError):
        return None


@rule(
    inference=Inference.HEAD_TAKES_ITS_CHORD_MATES_STEM_VALUE,
    switch=HEAD_STEM_FROM_THE_NOTE_STEM_SWITCH,
    target=Q.DURATION,
    reads=(Q.HEAD_STEM, Q.DURATION),
    scope=Kind.CELL,
    sideways=False,
    bound=(
        "It collapses a NARROWED length of a head whose `Q.HEAD_STEM` ruling names ONE stem without deciding it (the stem meets the head by "
        "a weaker sign than a full touch, or stands beside a sign's leg that was set aside: `note_stems.one_narrowed_stem`) to the one length "
        "every head of the same bar DECIDED on that same stem carries, and only where that length is one of the head's OWN candidates. It "
        "never acts where no head is decided on that stem, where the heads decided on it disagree or one of their lengths is not decided, "
        "on a rest, or on a head two stems touch; never overturns a DECIDED length; never reads `support`."),
    why_witnesses_are_independent=(
        "It counts no independent witnesses: the chord-mates' length is read off the same stem's ink at its tip, which is the very ink the "
        "head shares. The choice rests on a convention (one stem, one value: Sean 2026-10-09, ROADMAP 2.78) applied to a head whose place "
        "on that stem is only the likelier reading -- which is why it is INFER's, labelled (blue in the file), with the head's own "
        "candidates carried beside it."),
)
def head_takes_its_chord_mates_stem_value(log: Log, cell: Subject) -> List[Proposal]:
    """The stem's length, for a head the stem meets by a weaker sign, as a labelled guess.

    ROADMAP 2.687 round 4. Which stage, and why: where the stem's ink TOUCHES a head, the head is on the stem and its length FOLLOWS from the
    stem (EVALUATE `share_stem_value`). Where the stem meets the head only by a hair, its rim, its end or across a break, the head is on that
    stem only most LIKELY (the cut is measured on two plates and may only narrow until a third confirms it, [4.7]) -- so the length it takes
    from the stem is INFER's, bounded to the head's own candidates; EXPORT writes the head in its chord-mates' chord (round 4 change 3).
    Litolff page 2 Flutes bar 51 (his "D6+F6/4"): D6 meets its chord's stem by a hairline and a nearby dot left its own length open."""
    from . import note_stems as _NS
    heads: Dict[str, Tuple[Verdict, Optional[Verdict]]] = {}
    for h in log.verdicts(Q.HEAD_STEM, cell, scope=Scope.SELF_AND_DESCENDANTS):
        cur = log.verdict(Q.HEAD_STEM, h.subject)
        if cur is None or cur.id != h.id:
            continue
        heads[h.subject.to_key()] = (cur, log.verdict(Q.DURATION, h.subject))
    on_stem: Dict[str, List[Tuple[Verdict, Optional[Verdict]]]] = {}
    for hs, du in heads.values():
        if hs.outcome is Outcome.DECIDED and hs.value:
            on_stem.setdefault(str(hs.value), []).append((hs, du))
    out: List[Proposal] = []
    for key, (hs, du) in sorted(heads.items()):
        if du is None or du.outcome is not Outcome.NARROWED:
            continue
        stem = _NS.one_narrowed_stem(hs.outcome, hs.reason, [c.value for c in (hs.candidates or ())], dict(hs.detail or {}))
        mates = on_stem.get(stem or "") or []
        if not stem or not mates:
            continue
        lengths = {_length_of(m.value) if (m is not None and m.outcome is Outcome.DECIDED) else None for _h, m in mates}
        if len(lengths) != 1 or None in lengths:
            continue
        want = next(iter(lengths))
        own = [c.value for c in (du.candidates or ()) if _length_of(c.value) == want]
        if len(own) != 1:
            continue
        out.append(Proposal(subject=hs.subject, value=own[0], reason=Inference.HEAD_TAKES_ITS_CHORD_MATES_STEM_VALUE.value,
                            basis=(hs.id,) + tuple(m.id for _h, m in mates if m is not None) + tuple(h.id for h, _m in mates),
                            witnesses=(),
                            detail={"stem": stem, "head_stem_reason": hs.reason, "mates": sorted(h.subject.to_key() for h, _m in mates),
                                    "own_candidates": [dict(c.value) if isinstance(c.value, Mapping) else c.value for c in (du.candidates or ())]}))
    return out


# ─────────────────────────────────────────────────────────────────────────────
# Rule -- a gap dynamic to the part coming in below (ROADMAP 2.694, switch OMR_ONE_DYNAMIC_READ_WHOLE)
# ─────────────────────────────────────────────────────────────────────────────


@rule(
    inference=Inference.GAP_DYNAMIC_TO_THE_PART_COMING_IN,
    switch=ONE_DYNAMIC_READ_WHOLE_SWITCH,
    target=Q.DYNAMIC_GAP_OWNER,
    reads=(Q.DYNAMIC_GAP_OWNER, Q.DYNAMIC_PAGE_READ),
    scope=Kind.CELL,
    sideways=True,
    bound=(
        "It collapses a NARROWED gap owner -- one `adjudicate_dynamic_gap_owner` filed because a dynamic printed between two staves fits "
        "both the staff above and the top voice of the bar below (two voices of different rhythm, the top one coming in at the mark after "
        "rests, nothing coming in above, no like mark of its own there, the staff above already carrying that level or, for an accent, "
        "striking no note there) -- to the bar below's top voice, which is one of the verdict's two OWN candidates, and nothing else. It "
        "never overturns a DECIDED owner, never changes a spelling, never adds a dynamic, and never acts on a gap mark ADJUDICATE kept above."),
    why_witnesses_are_independent=(
        "It counts no independent witnesses and says so: the choice rests on Sean's convention (2026-12-26, \"it belongs to the top voice of "
        "the measure below\"; 2026-12-27, an accent follows the same tests), HEDGED by him (\"generally\"), so it is labelled a guess -- "
        "blue in the file, both owners carried -- never a reading."),
)
def gap_dynamic_to_the_part_coming_in(log: Log, cell: Subject) -> List[Proposal]:
    """The bar below's top voice, for every gap dynamic ADJUDICATE left open between it and the staff above (ROADMAP 2.694)."""
    v = log.verdict(Q.DYNAMIC_GAP_OWNER, cell)
    if v is None or v.outcome is not Outcome.NARROWED:
        return []
    want = next((c.value for c in (v.candidates or ()) if isinstance(c.value, (list, tuple)) and c.value), None)
    if not want:
        return []
    return [Proposal(subject=cell, value=list(want), reason="gap_dynamic_to_the_part_coming_in", basis=tuple(v.basis or ()),
                     witnesses=(), detail={"marks": (v.detail or {}).get("marks"), "read_from": "ink and the bar's voices"})]


# ─────────────────────────────────────────────────────────────────────────────
# Rule -- a flag seen and not counted is written with the fewest flags seen (ROADMAP 2.714, switch OMR_FLAGS_COUNTED_FROM_THEIR_OWN_INK)
# ─────────────────────────────────────────────────────────────────────────────


@rule(
    inference=Inference.WRITE_FEWEST_FLAGS_SEEN,
    switch=FLAGS_FROM_INK_SWITCH,
    target=Q.DURATION,
    reads=(Q.DURATION,),
    scope=Kind.CELL,
    sideways=False,
    bound=(
        "It collapses a NARROWED duration whose reason is `flag_seen_not_counted` -- a flag's ink leaves the stem and its strokes could not be "
        "counted -- to the candidate with the fewest flags, which is one of that verdict's OWN candidates, every one of them at least one flag, "
        "and nothing else. It never writes the value without a flag, never reads a box, a class name or the bar's sum, never acts on a length "
        "narrowed for another reason, and never overturns a DECIDED one (a decided note on the same stem has already settled it in EVALUATE)."),
    why_witnesses_are_independent=(
        "It counts no witnesses: the evidence is one reading of one flag's ink, which shows at least this many flags and leaves more open. The "
        "choice is labelled a guess (blue in the file) and the other counts are carried beside it."),
)
def write_fewest_flags_seen(log: Log, cell: Subject) -> List[Proposal]:
    """The fewest flags the ink shows, for every length of the bar left open only on how many flags its stem carries (ROADMAP 2.714)."""
    from .adjudicators.rhythm import FLAG_NOT_COUNTED_REASON
    from .consequences import _standing
    out: List[Proposal] = []
    for v in _standing(log, cell, Q.DURATION):
        if v.outcome is not Outcome.NARROWED or v.reason != FLAG_NOT_COUNTED_REASON:
            continue
        flagged = [c.value for c in (v.candidates or ()) if isinstance(c.value, dict) and (c.value.get("beam_levels") or 0) >= 1]
        if flagged:
            best = min(flagged, key=lambda c: c["beam_levels"])
            out.append(Proposal(subject=v.subject, value=dict(best), reason="fewest_flags_seen", basis=(), witnesses=(),
                                detail={"flags_seen_at_least": best["beam_levels"], "read_from": "the flag's own ink"}))
    return out


# ─────────────────────────────────────────────────────────────────────────────
# ROADMAP 2.745 -- a bar one dot short takes the dot the other parts print, in blue
# ─────────────────────────────────────────────────────────────────────────────

#: the reason on the verdict
OTHERS_PRINT_DOT_REASON = "other_parts_print_the_dot"


@dataclass(frozen=True)
class _Beat:
    """One event of one staff's bar: rest or note, how long, and the verdicts that say so."""

    is_rest: bool
    beats: Any                      # Fraction
    members: Tuple[Verdict, ...]


def _read_rhythm(log: Log, cell: Subject) -> Tuple[Optional[str], List[_Beat]]:
    """This staff's bar as note lengths in beat order, or `(why, [])` where it is not wholly READ: every mark in the bar DECIDED, every note in
    an event, one voice, no tuplet seen, no two events standing in one column. What a DECIDED verdict took out of the bar is not in it."""
    from . import one_note as _one
    from .consequences import _bar_has_tuplet, _is_rest, _left_the_bar, _standing
    standing = [v for v in _standing(log, cell, Q.DURATION) if _left_the_bar(log, v.subject) is None]
    if not standing:
        return "nothing_in_the_bar", []
    if any(v.outcome is not Outcome.DECIDED or not isinstance(v.value, dict) or v.value.get("beats") is None for v in standing):
        return "something_in_the_bar_unread", []
    if bar_has_tuplet(log, cell) or _bar_has_tuplet(log, cell, standing):
        return "tuplet_in_bar", []
    if not _one.one_voice(log, cell):
        return "not_one_voice", []
    grouping = log.verdict(Q.EVENT, cell)
    if grouping is None or grouping.outcome is not Outcome.DECIDED:
        return "no_event_grouping", []
    events = (grouping.value or {}).get("events", ())
    if _simultaneous_heads(log, cell, events):
        return "simultaneous_heads_not_grouped", []
    by_glyph = {v.subject.glyph: v for v in standing}
    beats: List[_Beat] = []
    for ev in events:
        members = tuple(by_glyph[g] for g in ev.get("glyphs", ()) if g in by_glyph)
        if not members:
            continue
        lengths = {_frac(m.value["beats"]) for m in members}
        rests = {bool(_is_rest(m)) for m in members}
        if len(lengths) != 1 or len(rests) != 1:
            return "a_chord_disagrees_about_its_length", []
        beats.append(_Beat(rests.pop(), lengths.pop(), members))
    if sum(len(b.members) for b in beats) != len(standing):
        return "a_note_outside_every_event", []
    return None, beats


#: ROADMAP 2.745 r2 (rules 4.9 / 4.10). The witness's dot and its place are read from INK. The bounds, in the head's own local staff spaces (`sp`):
#: a dot's size relative to the page's own dots and its roundness are the staccato reader's measured bounds (`note_mark_ink.piece_kind`); the reach
#: is OURS and generous (real dots Sean has judged stand 0.07-0.42 head widths off, `dot-belongs-to-its-note-2598`; page facts: distance only raises
#: doubt, and a doubtful dot is not a witness).
DOT_MIN_SPACES = 0.24           # smaller is a speck
DOT_MAX_OF_PAGE_DOT = 1.5       # against the page's own middle dot
DOT_ASPECT = (0.62, 1.6)
DOT_MIN_FILL = 0.55
DOT_REACH_HEAD_WIDTHS = 1.0
STEM_TOUCH_PX = 3               # a stem's ink meets a head's ink: the gap a binarised join may leave (OURS)


def _xyxy_of(e: Sequence[Any]) -> Tuple[float, float, float, float]:
    return float(e[0]), float(e[1]), float(e[2]), float(e[3])


def _last_detail(log: Log, quantity: str, sub: Subject) -> Dict[str, Any]:
    rows = log.rows(quantity, sub)
    return dict(rows[-1].detail or {}) if rows else {}


def _ink_of_mark(log: Log, sub: Subject) -> Optional[Tuple[float, float, float, float]]:
    """The extent of the ink that is mostly this box's: the page strokes (staff lines out) standing mostly inside it, joined. None: none seen."""
    from .ink_owner import LETTER_MOSTLY, stroke_share_in_box
    box = _last_detail(log, Q.GLYPH_BOX, sub).get("bbox_page_px")
    ink = _last_detail(log, Q.GLYPH_STROKES, sub).get("page_ink")
    if not box or not ink:
        return None
    own = [e for e in ink if len(e) >= 7 and not e[2] and stroke_share_in_box(e, box) >= LETTER_MOSTLY]
    if not own:
        return None
    return (min(float(e[3]) for e in own), min(float(e[4]) for e in own), max(float(e[5]) for e in own), max(float(e[6]) for e in own))


def _head_ink(log: Log, sub: Subject) -> Optional[Tuple[Tuple[float, float, float, float], float, int]]:
    """`(head ink extent, local staff space, head's step)` of a notehead, all from its own ink: the extent the head-place reader found (else the
    oval's trimmed ink), the space from the oval's ink (its width in px over its width in spaces), the line or space it stands on (even = line)."""
    oval = _last_detail(log, Q.HEAD_INK, sub)
    trimmed, size = oval.get("trimmed"), oval.get("extent_sp")
    if not trimmed or not size or not size[0]:
        return None
    sp = (float(trimmed[2]) - float(trimmed[0])) / float(size[0])
    rows = log.rows(Q.NOTEHEAD_STAFF_POSITION, sub)
    if not rows or sp <= 0 or not isinstance(rows[-1].value, (int, float)):
        return None
    ext = (rows[-1].detail or {}).get("ink_centre_extent") or trimmed
    return _xyxy_of(ext), sp, int(round(float(rows[-1].value)))


def _dot_alone(log: Log, sub: Subject) -> Optional[Tuple[float, float, float, float]]:
    """The dot's own ink extent where it is one separate piece (`staccato_ink.dot_on_its_own`); None where it runs on into other ink or is unseen."""
    from . import staccato_ink as _SI
    box = _last_detail(log, Q.GLYPH_BOX, sub).get("bbox_page_px")
    state, det = _SI.dot_on_its_own(_last_detail(log, Q.GLYPH_STROKES, sub).get("page_ink"), box)
    return tuple(det["ink"]) if state == "alone" else None


def _page_dot_px(log: Log, page: Subject) -> Optional[float]:
    """The size THIS page prints its dots (px): the middle of its separate round dot pieces. None under five."""
    sizes = []
    for r in log.rows(Q.AUG_DOT, page, scope=Scope.SELF_AND_DESCENDANTS):
        ink = _dot_alone(log, r.subject)
        if ink is not None:
            w, h = ink[2] - ink[0], ink[3] - ink[1]
            if h > 0 and DOT_ASPECT[0] <= w / h <= DOT_ASPECT[1]:
                sizes.append((w + h) / 2.0)
    return float(sorted(sizes)[len(sizes) // 2]) if len(sizes) >= 5 else None


def dot_ink_beside_its_head(log: Log, dot: Subject, head: Subject) -> Optional[str]:
    """Why the boxed dot `dot` is NOT, by ink, `head`'s augmentation dot (None: it is). THE RULE, as a musician says it: a small round mark standing
    clear, just RIGHT of its head, in a SPACE (the head's own, or for a line note the one above or below). Never a dot above or below a head
    (a staccato), never ink running into another mark, never a speck. The boxes only say where to look."""
    seen = _head_ink(log, head)
    if seen is None:
        return "head_ink_not_read"
    (hx0, hy0, hx1, hy1), sp, step = seen
    ink = _dot_alone(log, dot)
    if ink is None:
        return "dot_ink_not_a_separate_piece"
    dx0, dy0, dx1, dy1 = ink
    w, h = dx1 - dx0, dy1 - dy0
    page_dot = _page_dot_px(log, Subject(Kind.PAGE, head.page))
    shape = log.rows(Q.MARK_SHAPE, dot)
    fill = (shape[-1].detail or {}).get("fill") if shape else None
    if page_dot is None or fill is None or h <= 0:
        return "dot_size_or_fill_not_read"
    if min(w, h) < DOT_MIN_SPACES * sp:
        return "a_speck"
    if max(w, h) > DOT_MAX_OF_PAGE_DOT * page_dot or not DOT_ASPECT[0] <= w / h <= DOT_ASPECT[1] or float(fill) < DOT_MIN_FILL:
        return "not_a_round_dot"
    if dx0 <= hx1:
        return "not_to_the_right_of_its_head"
    if dx0 - hx1 > DOT_REACH_HEAD_WIDTHS * (hx1 - hx0):
        return "too_far_from_its_head"
    off = ((dy0 + dy1) - (hy0 + hy1)) / 2.0 / (sp / 2.0)    # half-spaces from the head's own centre
    if not (abs(off) <= 0.75 if step % 2 else 0.5 <= abs(off) <= 1.5):       # a line stands 1 half-space off a space head
        return "not_in_the_heads_dot_space"
    return None


def _dot_read_from_the_page(log: Log, v: Verdict) -> bool:
    """A dot this part PRINTS: a length ADJUDICATE decided, dotted, with a dot mark of its own beside the note (`dots_attached`, never one
    lent by a chord mate, the bar or another part), not itself written as a guess -- AND the dot the reading used is, by its own ink, a round
    mark in this head's dot space (`dot_ink_beside_its_head`)."""
    d = v.detail or {}
    if not (v.decider == "adjudicate_duration" and int(v.value.get("dots") or 0) == 1 and int(d.get("dots_attached") or 0) >= 1
            and not _is_guessed_length(log, v)):
        return False
    used = set(v.used or ())
    return any(r.id in used and dot_ink_beside_its_head(log, r.subject, v.subject) is None
               for r in log.rows(Q.AUG_DOT, v.subject.at(Kind.SYSTEM), scope=Scope.SELF_AND_DESCENDANTS))


def _flag_on_another_staffs_stem(log: Log, cell: Subject, flag: Subject, mine: Set[int]) -> bool:
    """A flag box with no ink of its own in it: is what it names, by ink, the flag of a stem that belongs to ANOTHER staff's head (or to one of
    this bar's READ notes)? A flag joins the stem whose ink it meets, and a stem the head whose ink it touches (rule 4.10): the upright stroke
    under the box, then every notehead of the system whose ink that stroke touches. True only where such a head is found and none of them is an
    unread head of this staff. False -- the bar is NOT dotted -- where the box's strokes were not gathered, no upright stroke stands under it, or
    no head's ink touches it: "cannot tell" is never "not a mark" (rule 2.8)."""
    box = _last_detail(log, Q.GLYPH_BOX, flag).get("bbox_page_px")
    ink = _last_detail(log, Q.GLYPH_STROKES, flag).get("page_ink")
    if not box or not ink:
        return False
    stems = [e for e in ink if len(e) >= 7 and e[2] and e[6] - e[4] > 3 * (e[5] - e[3])
             and e[3] <= box[2] and e[5] >= box[0] and e[4] <= box[3] and e[6] >= box[1]]
    found = False
    for r in log.rows(Q.GLYPH_BOX, cell.at(Kind.SYSTEM), scope=Scope.SELF_AND_DESCENDANTS):
        head = r.subject
        if head.glyph is None or not str(r.value[0]).startswith("notehead"):
            continue
        seen = _head_ink(log, head)
        ours_ink = seen[0] if seen else _ink_of_mark(log, head)
        if ours_ink is None:
            continue
        hx0, hy0, hx1, hy1 = ours_ink
        if not any(hx0 - STEM_TOUCH_PX <= e[5] and e[3] <= hx1 + STEM_TOUCH_PX and hy0 - STEM_TOUCH_PX <= e[6] and e[4] <= hy1 + STEM_TOUCH_PX
                   for e in stems):
            continue
        if head.staff == cell.staff and head.cell == cell.cell and head.glyph not in mine:
            return False        # a head of this bar that nobody read hangs on that stem: the bar may be short by it
        found = True
    return found


def _a_mark_still_unexplained(log: Log, cell: Subject, beats: Sequence[_Beat]) -> Optional[str]:
    """Does a note, rest or flag boxed in this bar stand where no READ note or rest stands? Then the bar may be short by that mark, not by a
    dot (the class of the box, or None). Found on the first replay: two Brahms p19 Violin bars (quarter, eighth, dotted quarter) whose eighth
    was boxed as rests and a bare flag, so the quarter alone looked one dot short. WHERE a mark stands is read from its own ink (the box only
    finds it); a mark whose ink is not seen counts as unexplained. A flag a read note's length was read from is explained. Exempt: a box a
    barline claims, ink DECIDED to be another staff's, and a flag box with no ink of its own whose stem hangs on another staff's head
    (`_flag_on_another_staffs_stem`). NEVER seen here: an eighth the detector drew no box on at all."""
    members = [m for b in beats for m in b.members]
    mine = {m.subject.glyph for m in members}
    read_from = {u for m in members for u in (m.used or ())}
    columns = []
    for m in members:
        seen = _head_ink(log, m.subject)
        ink = seen[0] if seen else _ink_of_mark(log, m.subject)
        if ink is not None:
            columns.append((ink[0], ink[2]))
    from .adjudicate import is_relocated_copy
    for r in log.rows(Q.GLYPH_BOX, cell, scope=Scope.SELF_AND_DESCENDANTS):
        v, sub = r.value, r.subject
        if sub.glyph is None or not isinstance(v, (list, tuple)) or len(v) < 5:
            continue
        cls = str(v[0])
        if sub.glyph in mine or not cls.startswith(("notehead", "rest", "flag")):
            continue
        if cls.startswith("flag") and any(o.id in read_from for o in log.rows(Q.FLAG, sub)):
            continue
        ink = _ink_of_mark(log, sub)
        if ink is None and cls.startswith("flag") and _flag_on_another_staffs_stem(log, cell, sub, mine):
            continue            # the box's ink is the end of a stem that hangs on another staff's head (or a read note's): not a mark of this bar
        if ink is not None and any(ink[0] < c1 and c0 < ink[2] for c0, c1 in columns):
            continue
        refused = log.verdict(Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, sub)
        if refused is not None and refused.outcome is Outcome.DECIDED and refused.value is True and refused.reason == "claimed_by:barline":
            continue
        owner = log.verdict(Q.GLYPH_OWNER, sub)
        if owner is not None and owner.outcome is Outcome.DECIDED and is_relocated_copy(sub, owner.value):
            continue
        return cls
    return None


def dot_other_parts_print(log: Log, cell: Subject) -> Tuple[Optional[str], Optional[Dict[str, Any]]]:
    """ROADMAP 2.745 (`OMR_DOT_ONE_PART_LACKS_AND_OTHERS_PRINT_IS_BLUE`, default ON 2027-01-01). `(None, plan)` where this staff's bar takes the dot,
    else `(why, None)`. THE RULE, as a musician says it: where a bar is short by exactly one dot, and another part of the system prints that
    dot on a note at the same beat, with the same note lengths on the same beats in that bar, the note takes the dot, written blue ("the same
    rhythm" is our wording). NEVER: where no other part prints the dot; where the bar is short by anything else; written plain; a tuplet
    invented; the bar alone (the other part's READ dot is the evidence, the bar only says one is owed); where a note, rest or flag boxed in
    this bar stands in no read note's place (the bar may be short by THAT). CONVENTION CONFIRMED (Sean 2026-12-30,
    "Write it blue", "Yes, as a rule") on one case: Brahms p19 Clarinet bar 352."""
    from .consequences import _bar_beats_at
    meter = log.verdict(Q.METER, cell.at(Kind.SYSTEM))
    if meter is None or meter.outcome is not Outcome.DECIDED:
        return "meter_not_decided", None
    expected = _bar_beats_at(meter, cell)
    if expected is None:
        return "no_meter_in_force", None
    why, ours = _read_rhythm(log, cell)
    if why is not None:
        return why, None
    short = _frac(expected) - sum((b.beats for b in ours), _frac(0))
    if short <= 0:
        return "bar_not_short", None
    #: the notes whose own dot is exactly what the bar lacks, each read plain
    plain = [i for i, b in enumerate(ours)
             if not b.is_rest and b.beats / 2 == short
             and all(m.decider == "adjudicate_duration" and not m.candidates and int(m.value.get("dots") or 0) == 0 for m in b.members)]
    if not plain:
        return "bar_not_short_by_one_dot", None
    if any(_is_guessed_length(log, m) for b in ours for m in b.members):
        return "a_length_in_the_bar_is_already_guessed", None
    if _a_mark_still_unexplained(log, cell, ours) is not None:
        return "a_mark_in_the_bar_is_still_unexplained", None
    roots = _printed_meter_roots(log, meter, cell)
    if not roots:
        return "meter_not_from_the_print", None
    printing: Dict[int, List[Verdict]] = {}          # our event -> the other parts' dots at that beat
    theirs: Dict[int, List[Verdict]] = {}            # our event -> everything those parts' bars read
    system = cell.at(Kind.SYSTEM)
    for other in sorted({v.subject.staff for v in log.verdicts(Q.DURATION, system, scope=Scope.SELF_AND_DESCENDANTS)
                         if v.subject.cell == cell.cell and v.subject.staff != cell.staff}):
        why_not, bar = _read_rhythm(log, Subject(Kind.CELL, system.page, system.system, other, cell.cell))
        if why_not is not None or len(bar) != len(ours):
            continue
        for i in plain:
            want = [(b.is_rest, b.beats + (short if k == i else 0)) for k, b in enumerate(ours)]
            if [(b.is_rest, b.beats) for b in bar] != want:
                continue
            dotted = [m for m in bar[i].members if _dot_read_from_the_page(log, m)]
            if not dotted or any(_is_guessed_length(log, m) for b in bar for m in b.members):
                continue
            printing.setdefault(i, []).extend(dotted)
            theirs.setdefault(i, []).extend(m for b in bar for m in b.members)
    if not printing:
        return "no_other_part_prints_the_dot", None
    if len(printing) > 1:
        return "the_parts_put_the_dot_on_different_notes", None
    (i, dots), = printing.items()
    grouping, voices = log.verdict(Q.EVENT, cell), log.verdict(Q.VOICES, cell)
    targets = ours[i].members
    mine = {m.id for m in targets}
    basis = list(roots) + [grouping.id, voices.id] + [m.id for b in ours for m in b.members if m.id not in mine] + [m.id for m in theirs[i]]
    reach: set = set()
    for rid in basis:
        reach |= log.closure(rid)
    if mine & reach:
        return "a_witness_rests_on_the_note", None
    return None, {"targets": targets, "witnesses": tuple(m.id for m in dots), "basis": tuple(dict.fromkeys(basis)),
                  "expected_beats": float(expected), "short_beats": float(short),
                  "dot_printed_by": sorted({d.subject.staff for d in dots})}


@rule(
    inference=Inference.DOT_THE_OTHER_PARTS_PRINT,
    target=Q.DURATION,
    reads=(Q.METER, Q.EVENT, Q.VOICES, Q.DURATION, Q.GLYPH_BOX, Q.GLYPH_OWNER, Q.HEAD_STEM, Q.TUPLET_MARKER, Q.TUPLET_RATIO,
           Q.AUG_DOT, Q.GLYPH_STROKES, Q.HEAD_INK, Q.NOTEHEAD_STAFF_POSITION, Q.MARK_SHAPE, Q.FLAG,
           Q.TUPLET_MARKER_IS_NOT_A_MARKER, Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, Q.REST_IS_NOT_A_REST),
    scope=Kind.CELL,
    sideways=True,
    switch=OTHERS_PRINT_DOT_SWITCH,
    dots_a_plain_reading=True,
    bound=(
        "It adds ONE augmentation dot to a note ADJUDICATE read plain (every head of its chord), and nothing else: only where this "
        "staff's bar is wholly read, one voice, no tuplet, under a meter that reaches the PRINTED signature, and short by exactly "
        "half that note's length; and only where another staff of the same system, its bar wholly read, has the same rests and notes "
        "of the same lengths in the same order but for that one note, dotted there by a dot mark of its own whose INK is a separate "
        "round piece clear of and right of that head, in the head's dot space (never a staccato above or below). Two parts putting the "
        "dot on different notes refuse it. It never shortens, never writes a note or a tuplet, and reads no value it has written "
        "(a witness is an ADJUDICATE reading)."),
    why_witnesses_are_independent=(
        "Each witness is a DIFFERENT STAFF's dot mark -- different ink -- and `independent_groups` partitions them by shared "
        "provenance. The bar sum is not counted as a witness: it reads the same ink as this staff's notes and only says a dot is "
        "owed."),
)
def dot_the_other_parts_print(log: Log, cell: Subject) -> List[Proposal]:
    """ROADMAP 2.745: each note of the event `dot_other_parts_print` admits, dotted -- GUESSED (blue; the harness carries the plain and the
    dotted length as its candidates)."""
    why, plan = dot_other_parts_print(log, cell)
    if why is not None:
        return []
    out = []
    for m in plan["targets"]:
        dotted = {**m.value, "dots": 1, "beats": float(m.value["beats"]) * 1.5, "written": float(m.value["written"]) * 1.5}
        out.append(Proposal(subject=m.subject, value=dotted, reason=OTHERS_PRINT_DOT_REASON, basis=plan["basis"],
                            witnesses=plan["witnesses"],
                            detail={"expected_beats": plan["expected_beats"], "short_by_beats": plan["short_beats"],
                                    "dot_printed_by_staves": plan["dot_printed_by"], "reads_meter": True}))
    return out
