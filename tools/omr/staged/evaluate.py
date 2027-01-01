"""EVALUATE — the consequences of a settled decision, with one owner.

⚠️ WHY THIS IS A STAGE, against my own design document's conclusion.

The design argued that evaluation is the TAIL of adjudication, because nothing
in the existing pipeline iterates -- all three of its propagations are
single-pass `for` loops with no `while` and no repeat-until-stable. Sean and
the coordinator overruled that, and the ruling is right for a reason the
argument missed: **that was a description of the pipeline we have, and we are
not building the pipeline we have.**

The observable fault it fixes is on the record. Consequences today are
scattered inline at the sites that CAUSE them -- a clef settles and pitches
are restated inside `clef_correction`; a key settles and notes are respelled
inside `key_signature_corroboration`; a meter settles and durations are
re-read inside `transcribe`. Because each cause owns its own consequences,
the SUMMARY of the result -- `clef_final`, `key_signature_final`,
`time_signature_final` -- has to be re-maintained by every one of them, and
it was not: 9 of 20, 19 of 26, and one field with no keeper at all. Two
keepers were bolted on after two fields went stale, which is a shape failing
rather than three oversights.

Giving consequences one owner is what removes the need for a keeper. Nothing
in here writes a `*_final` value; a consequence is an EVENT appended to the
log, and "the current pitch" is a query.

⚠️ THE CONSTRAINT THAT SURVIVES, and it is not negotiable: consequences flow
DOWNHILL ONLY, one pass, no fixpoint. `Log.record` refuses a verdict that
supersedes something in its own basis. If a consequence seems to need to flow
uphill -- a restated pitch wanting to re-open the clef that restated it -- DO
NOT BUILD A FIXPOINT. Record the tension and escalate. This project has twice
declined to build a convergence argument and both declines were right.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import (Callable, List, Optional, Sequence, Tuple)

from .record import (Kind, Log, Outcome, Q, Subject,
                     Verdict)


class Consequence(str, Enum):
    """What a settled fact forces to be restated."""

    RESTATE_PITCH = "restate_pitch"          # clef settled
    RESPELL_ACCIDENTAL = "respell_accidental"  # key settled
    #: ROADMAP 2.7. A PRINTED accidental's owner settled, so that note and
    #: every later note of the same letter and octave in the same bar carries
    #: what the engraver drew, in place of what the key would have given them.
    APPLY_PRINTED_ACCIDENTAL = "apply_printed_accidental"
    #: ROADMAP 2.653 (switch OMR_EVERY_BOXED_MARK_READ_BY_ITS_INK, LANDED ON 2026-12-25: its cause is never filed with the switch off). A sign read PLAIN from the page's
    #: own ink before a note that had none: that note and every later note of the same letter and octave in the bar carries it, as a boxed
    #: sign's does.
    APPLY_SIGN_READ_BEFORE_ITS_NOTE = "apply_sign_read_before_its_note"
    NARROW_BY_ANOTHER_STAFFS_SIGN = "narrow_by_another_staffs_sign"   # ROADMAP 2.669 rule 2 (OMR_OTHER_STAFF_SIGN, ON since landing run 11, 2026-12-27)
    CONFIRM_SIGN_BY_ANOTHER_PART = "confirm_sign_by_another_part"     # ROADMAP 2.762 (OMR_SIGN_FROM_ANOTHER_PART, default ON 2027-01-01)
    NARROW_SIGN_TWO_READINGS = "narrow_sign_two_readings"             # ROADMAP 2.690 rule 1 (OMR_SIGN_TWO_READINGS, ON since landing run 11, 2026-12-27)
    NARROW_SIGN_AT_NOTES_HEIGHT = "narrow_sign_at_notes_height"       # ROADMAP 2.751 (OMR_SIGN_READ_AT_ITS_OWN_NOTES_HEIGHT, default ON 2027-01-01)
    NARROW_FLAT_BOWL_TOO_TALL = "narrow_flat_bowl_too_tall"           # ROADMAP 2.690 rule 2 (OMR_FLAT_BOWL_TOO_TALL, ON since landing run 11, 2026-12-27)
    NARROW_SHARP_UPRIGHTS_TOO_SHORT = "narrow_sharp_uprights_too_short"  # ROADMAP 2.690 rule 3 (OMR_SHARP_UPRIGHTS_TOO_SHORT, ON since landing run 11, 2026-12-27)
    #: ROADMAP 2.671 (switch OMR_PART_TRANSPOSITION_FROM_ITS_NAME, default ON, landed 2026-12-26: its cause is never filed with the switch at 0). The pitch a staff's own name
    #: prints, or the one last printed for its part, gives the staff its transposition; a woodwind's key signature must agree.
    CARRY_PART_TRANSPOSITION = "carry_part_transposition"
    RECONCILE_DURATION = "reconcile_duration"  # meter settled
    #: ROADMAP 2.36. A chord's members share one stem and one duration, so a
    #: NARROWED note settles to a DECIDED stem-mate's own beam count -- a
    #: different cause in substance (a sibling glyph's verdict, not the
    #: meter) from `RECONCILE_DURATION` even though both sit under `Q.METER`
    #: in `DOWNHILL`, so it is its own tag rather than a second rule hiding
    #: under the first's name (`test_the_rule_is_downhill_and_carries_a_bound`
    #: picks `RULES` by consequence and expects exactly one).
    RECONCILE_CHORD_DURATION = "reconcile_chord_duration"
    #: ROADMAP 2.78 (Sean, DECISIONS 2026-10-09: *"one stem, one value, no
    #: exceptions"*). A stem's value is DECIDED (`Q.STEM_VALUE`, ADJUDICATE), so
    #: every head on it is restated to that value. Cause is the STEM VALUE, not
    #: the meter, so it runs BEFORE every meter-caused rule: the bar sums
    #: `reconcile_duration` and the held-out-bar test read chords whose heads
    #: already agree, and EXPORT's mode vote over a chord's heads has nothing
    #: left to vote on.
    SHARE_STEM_VALUE = "share_stem_value"
    MOVE_GLYPH = "move_glyph"                # ownership settled
    JOIN_PARTS = "join_parts"                # part boundaries settled
    NAME_PART = "name_part"                  # instrument settled
    SIZE_MEASURE_REST = "size_measure_rest"  # meter settled, over a silent bar
    #: ROADMAP 2.713 (switch `OMR_NOTE_THAT_FILLS_THE_BAR_TAKES_NO_DOT`, default ON). Sean 2026-12-28: a note that fills the bar by itself takes no
    #: augmentation dot. Cause is the METER, which is decided after the durations it reads, so the dot is refused here and not where it was joined.
    NO_DOT_ON_A_NOTE_THAT_FILLS_THE_BAR = "no_dot_on_a_note_that_fills_the_bar"
    #: ROADMAP 2.45. A rest refused on BOTH staves it was detected on
    #: (`rest_outside_its_staff`) is reinstated on the ONE staff whose bar is
    #: short exactly its own length, once every currently-refused glyph is
    #: excluded -- provided every other contested staff's bar is already
    #: complete without it (Sean, DECISIONS 2026-09-30). Cause is the METER,
    #: exactly as `reconcile_duration`'s own bar-sum reading is -- this asks
    #: no new question about "is a bar complete", only WHICH staff a doubly
    #: refused box's ink belongs to.
    REINSTATE_REST_BETWEEN_STAVES = "reinstate_rest_between_staves"
    #: ROADMAP 2.68. A bar's direction words settled, so the word and the
    #: dynamic printed beside it on its line are ONE marking (`più f`).
    PAIR_WORD_AND_DYNAMIC = "pair_word_and_dynamic"
    #: ROADMAP 2.80b. A narrow box ADJUDICATE refused as a head was read, on its
    #: OWN ink, as an eighth rest (`Q.NOTEHEAD_IS_AN_EIGHTH_REST`), so it takes
    #: an eighth's length. Cause is that verdict and nothing about the bar, so
    #: it runs BEFORE every meter-caused rule: the bar sums see the rest.
    SIZE_REINSTATED_REST = "size_reinstated_rest"
    #: ROADMAP 2.99. Rest-sized ink the detector never boxed, ADJUDICATE read as
    #: an eighth or a quarter rest on its OWN shape and place
    #: (`Q.UNBOXED_INK_IS_A_REST`), takes that value's length. Cause is that
    #: verdict and nothing about the bar.
    SIZE_UNBOXED_REST = "size_unboxed_rest"
    #: ROADMAP 2.145. The ink a stemless notehead box stood on, read as an eighth or
    #: a quarter rest (`Q.HEAD_INK_IS_A_REST`), takes that value's length. Cause is
    #: that verdict and nothing about the bar.
    SIZE_HEAD_INK_REST = "size_head_ink_rest"
    #: ROADMAP 2.344 r2 (Sean 2026-11-24: an arc between the same notes is a tie). ADJUDICATE bound an arc to two heads at ONE staff position, the stop printing an
    #: accidental the start does not, and said the kind waits for what each note SOUNDS (`arc_kind` reason `same_pitch_awaits_sounding`). Each head's pitch and
    #: alteration are filed here (`restate_pitch`, `respell_accidental`, `apply_printed_accidental`): the same sounding pitch is a tie, a different one a slur.
    SETTLE_ARC_BY_SOUNDING = "settle_arc_by_sounding"
    #: ROADMAP 2.344 r2: the same, at the unit EXPORT writes with the page pass ON -- a page-ink RUN the page pass bound at both ends and left `same_pitch_awaits_sounding`.
    SETTLE_PAGE_ARC_BY_SOUNDING = "settle_page_arc_by_sounding"


@dataclass(frozen=True)
class Rule:
    """One consequence rule.

    `cause` must be strictly ABOVE `effect` in the dependency order, and
    `check_downhill` asserts it. That is the fixpoint refused structurally
    rather than by discipline.
    """

    consequence: Consequence
    cause: str                     # the quantity whose settling triggers this
    effect: str                    # the quantity that gets restated
    scope: Kind
    fn: Callable[[Log, Subject, Verdict], List[Verdict]]
    bound: str                     # ⚠️ REQUIRED. What stops it running away.
    stub: bool = False
    #: ⚠️ Declares that this rule's cause depends on what it revises, and
    #: that the loop is single-pass. See `Verdict.single_pass_revision`.
    single_pass: bool = False
    #: ⚠️⚠️ THE VERDICTS THIS RULE READS BESIDES ITS CAUSE, as a function of
    #: `(log, subject, cause)` returning their ids. Declared, not inferred,
    #: and read by `run_over` alone.
    #:
    #: `run` does not need it: a first pass fires everywhere. `run_over` does,
    #: because it must decide whether a rule at a subject is downstream of a
    #: verdict INFER just wrote, and the cause alone cannot say so.
    #: `move_glyph`'s cause is the OWNERSHIP, but the pitch it writes comes
    #: from the WINNING STAFF'S CLEF -- so a glyph whose winner's clef was
    #: just inferred has a new consequence and its ownership has not moved.
    #: Without this declaration that glyph is silently missed, which is the
    #: `_cause_for` failure (*"a rule reported `cause_absent` and did nothing,
    #: silently, and identically to a page with no meter"*) one stage over.
    #:
    #: Default None means *"this rule reads its cause and gathered rows"* --
    #: true of every rule but `move_glyph`, and a rule that starts reading
    #: another verdict must say so here or `run_over` will under-fire it.
    reads_beyond_cause: Optional[
        Callable[[Log, Subject, Verdict], Sequence[str]]] = None
    #: ⚠️ ROADMAP 2.324 downstream (CLAUDE.md §3: EVALUATE writes what FOLLOWS). True for a rule part of whose effect follows from
    #: OTHER read facts even where its cause did not settle: it still runs on an ABSTAINED or NARROWED cause and must itself write
    #: nothing that rests on the unsettled value. `restate_pitch` alone: a clef change READ inside the line pitches the notes after it
    #: whatever the header clef; the notes before the change stay unread. Where such a rule writes nothing, the skip is reported as before.
    fires_unsettled: bool = False
    #: ROADMAP 2.751. True for a `fires_unsettled` rule that must also be asked in the bounded second pass (`run_over`), and there only where
    #: a verdict it declares it reads (`reads_beyond_cause`) is one INFER wrote. `narrow_sign_at_notes_height` alone: a key INFER filled gives
    #: a note its flat only in that pass, over a sign already read level with it. No other rule changes: False keeps the skip as it was.
    unsettled_in_bounded_pass: bool = False


#: The assumed downhill order. A rule may only write an `effect` that sits
#: LATER in this list than its `cause`.
#:
#: ⚠️ ASSUMPTION (A-EVAL-1). This is the order we believe consequences flow
#: in. It is not measured. It is the single place to change it.
DOWNHILL: Tuple[str, ...] = (
    Q.SYSTEM_MEMBERSHIP,
    Q.STAFF_GROUP,
    Q.MEASURE_PARTITION,
    Q.INSTRUMENT,
    Q.SLOT_INDEX,
    Q.PART_PARTITION,
    Q.PART_NAME,
    Q.CLEF,
    Q.KEY_SIGNATURE,
    # ROADMAP 2.671, AFTER `Q.KEY_SIGNATURE` AND `Q.PART_NAME` ON PURPOSE: the carry reads the staff's part name (EVALUATE `name_part`) and
    # the decided keys (Sean's check). It writes only the staff's transposition, which no rule below reads. Never filed with its switch unset.
    Q.TRANSPOSITION_NAMED,
    Q.PART_TRANSPOSITION,
    Q.GLYPH_OWNER,
    Q.PITCH,
    # ⚠️ AFTER `Q.PITCH` AND BEFORE `Q.ACCIDENTAL`, and both halves are
    # load-bearing. The rule that reads it needs the LETTER AND OCTAVE of the
    # head it owns to know which later notes in the bar it also governs (C21
    # is keyed on `(letter, octave)`, exactly as `transcribe.py:2211` keys
    # `explicit_in_measure`), so the pitch must already be restated; and what
    # it WRITES is the alteration, so it must sit above it. A reader tempted
    # to move it above `Q.PITCH` should note that the resulting rule would
    # have to re-derive the letter from position and clef, which is
    # `restate_pitch`'s job and would be a second spelling of it.
    Q.ACCIDENTAL_OWNER,
    # ROADMAP 2.653, AFTER `Q.ACCIDENTAL_OWNER` ON PURPOSE: the sign read from the page's ink is ADD-ONLY, so its rule runs after every boxed
    # sign's and supersedes only what a boxed sign carried onto a note standing after it. Never filed with its switch unset.
    Q.SIGN_BEFORE_NOTE,
    Q.SIGN_AT_NOTES_HEIGHT,          # ROADMAP 2.751, after every other sign and its carry: it opens the spelling they left standing
    # ROADMAP 2.669 rule 2 (OMR_OTHER_STAFF_SIGN, ON since landing run 11, 2026-12-27), AFTER EVERY SIGN ON PURPOSE: `narrow_by_another_staffs_sign`'s cause is the
    # system's onset columns (ADJUDICATE; the beat at which another staff's sign is a witness), and it may narrow a note only once every
    # boxed sign, its carry and every sign read from the ink have been applied, so a sign of the note's own always governs first.
    Q.ONSET_COLUMN,
    Q.ACCIDENTAL,
    Q.SIGN_PRINTED_BY_ANOTHER_PART,  # ROADMAP 2.762, the effect of `confirm_sign_by_another_part` (cause: the onset columns, after every sign)
    # ⚠️ ROADMAP 2.344 r2, AFTER `Q.ACCIDENTAL` ON PURPOSE: `settle_arc_by_sounding`'s cause is an arc's kind (waiting for what its two notes sound) and what it reads is each
    # head's PITCH and ALTERATION, which the rules above file -- it must run after all of them. It writes the arc's kind and the tie's pair.
    Q.PAGE_ARC_BINDING,
    Q.ARC_KIND,
    Q.TIE_PAIR,
    # ⚠️ ROADMAP 2.78, ABOVE `Q.METER` ON PURPOSE. `share_stem_value`'s cause
    # is a stem's value (an ADJUDICATE verdict), its effect is `Q.DURATION`,
    # and `execution_order` sorts by the cause's rank: placed above the meter
    # it runs BEFORE `size_measure_rest`, `reconcile_chord_duration` and
    # `reconcile_duration`, so none of them sums or re-reads a chord whose
    # heads still disagree.
    Q.STEM_VALUE,
    # ⚠️ ROADMAP 2.80b, ABOVE `Q.METER` FOR THE REASON `Q.STEM_VALUE` IS: the
    # rule's cause is an ADJUDICATE verdict about one mark, its effect is
    # `Q.DURATION`, and `execution_order` sorts by the cause's rank -- so it
    # runs before `size_measure_rest`, `reconcile_duration` and the rest, none
    # of which then sums a bar missing a rest ADJUDICATE already read.
    Q.NOTEHEAD_IS_AN_EIGHTH_REST,
    # ⚠️ ROADMAP 2.99, BESIDE IT FOR THE SAME REASON: a rest read off its own
    # ink is in the bar before any meter-caused rule sums it.
    Q.UNBOXED_INK_IS_A_REST,
    # ⚠️ ROADMAP 2.145, BESIDE ITS SIBLING FOR THE SAME REASON.
    Q.HEAD_INK_IS_A_REST,
    Q.METER,
    Q.DURATION,
    # ⚠️ ROADMAP 2.45. Downhill of `Q.DURATION` on purpose: the rule that
    # writes here reads the bar's OWN completeness, which is exactly what
    # `reconcile_duration`'s pass over `Q.DURATION` may just have settled
    # (a beam level re-read by +/-1 can be what makes a bar's total land, or
    # not). ⚠️ ROADMAP 2.63: until 2026-10-07 this position governed NOTHING
    # about when the rule ran -- `_pass` sorted by the CAUSE's rank only, and
    # all four meter-caused rules share one, so what put
    # `reinstate_rest_between_staves` after `reconcile_duration` was its
    # line number in `consequences.py`. `execution_order` now keys on
    # (cause rank, effect rank), so this placement is the reason, as the
    # sentence above always claimed.
    Q.REST_IS_NOT_A_REST,
    # ⚠️ ROADMAP 2.68. Text sits apart from the music: no rule above writes a
    # direction or a dynamic, and pairing them changes no note, so they go
    # last. `Q.DIRECTION` is the cause; `Q.DYNAMIC` is read beside it
    # (`reads_beyond_cause`) and needs no rank of its own.
    Q.DIRECTION,
    Q.MARKING,
)


RULES: List[Rule] = []


def rule(*, consequence: Consequence, cause: str, effect: str, scope: Kind,
         bound: str, stub: bool = False, single_pass: bool = False,
         reads_beyond_cause: Optional[
             Callable[[Log, Subject, Verdict], Sequence[str]]] = None,
         fires_unsettled: bool = False,
         unsettled_in_bounded_pass: bool = False):
    """Register a consequence rule.

    ⚠️ `bound` is REQUIRED and is prose, deliberately. Every propagation in
    the tree that works is bounded, and the boundedness is what makes it
    safe: `_reconcile_measure_to_meter` may re-read a beam level by +/-1 ONLY,
    the bar must land EXACTLY on the meter, the answer must be UNIQUE, and it
    is single-voice measures only -- it never adds, deletes or re-pitches a
    note. A rule that cannot state its bound in one sentence has not been
    thought through, and this parameter is here to make that obvious at the
    point of writing rather than after a run.
    """
    check_downhill(cause, effect)

    def wrap(fn: Callable[[Log, Subject, Verdict], List[Verdict]]) -> Callable:
        RULES.append(Rule(consequence, cause, effect, scope, fn, bound, stub,
                          single_pass, reads_beyond_cause, fires_unsettled, unsettled_in_bounded_pass))
        return fn

    return wrap


def check_downhill(cause: str, effect: str) -> None:
    if cause not in DOWNHILL or effect not in DOWNHILL:
        raise ValueError(
            f"{cause} -> {effect}: both must appear in DOWNHILL so the "
            f"direction can be checked. Add them deliberately.")
    if DOWNHILL.index(effect) <= DOWNHILL.index(cause):
        raise UphillRule(
            f"{cause} -> {effect} runs UPHILL. Do not build a fixpoint. "
            f"Record the tension and escalate -- this is exactly the case "
            f"the design says to bring back rather than resolve silently.")


class UphillRule(RuntimeError):
    """A consequence rule that would close a loop."""


@dataclass
class Report:
    """What EVALUATE did. Event-shaped, like everything else here."""

    fired: List[Tuple[str, str, str]]      # (consequence, subject, effect)
    skipped: List[Tuple[str, str, str]]    # (consequence, subject, why)
    stubs: List[str]

    def to_json(self) -> dict:
        return {"fired": [list(f) for f in self.fired],
                "skipped": [list(s) for s in self.skipped],
                "stubs": sorted(set(self.stubs)),
                "counts": {"fired": len(self.fired),
                           "skipped": len(self.skipped)}}


class NoRulesRegistered(RuntimeError):
    """EVALUATE was asked to run with no consequence rules loaded.

    ⚠️ THIS IS AN ERROR, NOT AN EMPTY RESULT, and the distinction is the same
    one the whole record layer is about. A stage that runs with zero rules
    produces `fired: []` and `skipped: []` -- which is indistinguishable from
    a stage that ran and found nothing to do. The tree already has that fault
    twice over: `OMR_CONTEST_DUMP` and `locate_clef(trace=)` are complete
    recorders that recorded NOTHING because they were off, and nothing about
    their output said so.

    Found during the build by exactly this route: a test imported
    `adjudicators` but not `consequences`, EVALUATE reported an empty run, and
    the empty run read as a pass.
    """


def _ensure_rules() -> None:
    """Load the consequence rules. Idempotent, and a lazy import so
    `consequences` can import this module."""
    if not RULES:
        from . import consequences  # noqa: F401
    if not RULES:
        raise NoRulesRegistered(
            "EVALUATE has no rules. An empty stage is not an empty result.")


def _cause_for(log: Log, quantity: str, subject: Subject):
    """The causing verdict, looked up at the subject OR any ancestor.

    ⚠️ FIX-NOW, FOUND BY A TEST REFUSING TO FIRE. A rule's `scope` is the
    scope of its EFFECT, and the cause can legitimately be coarser: the meter
    is decided at SYSTEM scope while `reconcile_duration` acts on a CELL. An
    exact-subject lookup found nothing, so the rule reported `cause_absent`
    and did nothing -- **silently, and identically to a page with no meter.**

    Every consequence whose cause sits at a coarser scope than its effect was
    dead the same way, which is why this is a substrate fix rather than a
    one-rule patch: a rule wired after it would have inherited the same
    silence.
    """
    found = log.verdict(quantity, subject)
    if found is not None:
        return found
    for ancestor in subject.ancestors():
        found = log.verdict(quantity, ancestor)
        if found is not None:
            return found
    return None


def execution_order(rules: Sequence[Rule] = None) -> List[Rule]:
    """The rules in the order `_pass` runs them: by the DOWNHILL rank of the
    CAUSE, then of the EFFECT, then registration order (the sort is stable).

    ⚠️ ROADMAP 2.63. The second key is new. With the cause alone, the four
    `meter`-caused rules ran in the order they were typed in
    `consequences.py`, and the one edge among them that nothing pinned --
    `reinstate_rest_between_staves` (effect `rest_is_not_a_rest`) after
    `reconcile_duration` (effect `duration`) -- was credited by DOWNHILL's
    own comment to the effect's position, which did not enter the sort at
    all. Now it does. ⚠️ Registration order STILL decides a pair sharing
    both cause and effect (`reconcile_chord_duration` before
    `reconcile_duration`, both `meter -> duration`), and
    `test_staged_chord_duration` pins that pair by file order on purpose.
    Exposed as a function so a test can read the order rather than infer
    it from a report.
    """
    rules = RULES if rules is None else rules
    return sorted(rules, key=lambda r: (DOWNHILL.index(r.cause),
                                        DOWNHILL.index(r.effect)))


def _pass(log: Log, report: Report, *, progress: bool,
          only_downstream_of: Optional[frozenset] = None) -> Report:
    """The rules, once, in DOWNHILL order.

    ⚠️ ONE BODY FOR BOTH PASSES, so the asserted rule ORDER -- `move_glyph`
    after `respell_accidental`, which `test_staged_evaluate` pins -- cannot
    be right in one and wrong in the other. A second copy of this loop is the
    shape that lets two orders exist.

    `only_downstream_of` is a set of verdict ids. None means *"everywhere"*
    (the first pass). A set means *"only where this rule's cause, or a
    verdict it declares it also reads, is one of these"* -- see `run_over`.
    """
    ordered = execution_order()

    for r in ordered:
        if r.stub:
            report.stubs.append(f"{r.consequence.value}({r.cause}->{r.effect})")
            continue
        for subject in log.subjects(r.scope):
            cause = _cause_for(log, r.cause, subject)
            if cause is None:
                report.skipped.append(
                    (r.consequence.value, subject.to_key(), "cause_absent"))
                continue
            unsettled = None
            if cause.outcome is Outcome.ABSTAINED:
                unsettled = "cause_abstained"
            elif cause.outcome is Outcome.NARROWED:
                unsettled = "cause_narrowed"
            again = r.unsettled_in_bounded_pass and only_downstream_of is not None and r.reads_beyond_cause is not None and unsettled is not None \
                and bool({i for i in r.reads_beyond_cause(log, subject, cause) if i} & only_downstream_of)
            if unsettled is not None and r.fires_unsettled and (only_downstream_of is None or again):
                # ROADMAP 2.324 downstream: the rule writes only what follows from other READ facts (`Rule.fires_unsettled`); the
                # unsettled value itself is never used. Nothing written -> the skip is reported exactly as below.
                produced = r.fn(log, subject, cause)
                for v in produced:
                    report.fired.append((r.consequence.value, subject.to_key(), v.quantity))
                if not produced:
                    report.skipped.append((r.consequence.value, subject.to_key(), unsettled))
                continue
            if cause.outcome is Outcome.ABSTAINED:
                # ⚠️ An abstention is a RESULT, not a failure. A consequence
                # of a fact nobody settled must not fire on a default.
                report.skipped.append(
                    (r.consequence.value, subject.to_key(), "cause_abstained"))
                continue
            if cause.outcome is Outcome.NARROWED:
                # ⚠️ REPORTED APART FROM AN ABSTENTION, deliberately. "It is
                # one of these two" and "I have nothing" are different states,
                # and a rule that could choose among the survivors on its own
                # evidence is exactly what `reconcile_duration` is -- so a
                # narrowed cause is an opportunity a future rule may take, not
                # a dead end. Collapsing the two would hide the opportunity.
                report.skipped.append(
                    (r.consequence.value, subject.to_key(), "cause_narrowed"))
                continue
            if only_downstream_of is not None:
                reads = {cause.id}
                if r.reads_beyond_cause is not None:
                    reads |= {i for i in r.reads_beyond_cause(log, subject,
                                                              cause) if i}
                if not (reads & only_downstream_of):
                    # ⚠️ NAMED, NOT SILENT, for the reason the whole stage is
                    # event-shaped: a bounded pass that reports nothing looks
                    # exactly like an inert one.
                    report.skipped.append(
                        (r.consequence.value, subject.to_key(),
                         "not_downstream_of_an_inference"))
                    continue
            produced = r.fn(log, subject, cause)
            for v in produced:
                report.fired.append(
                    (r.consequence.value, subject.to_key(), v.quantity))
        if progress:
            print(f"  evaluate {r.consequence.value}: "
                  f"{len(report.fired)} fired so far")
    return report


def run(log: Log, *, progress: bool = False) -> Report:
    """One pass, downhill, in DOWNHILL order.

    ⚠️ There is deliberately no `while` in this function and there must never
    be one. If you find yourself wanting to re-run it until stable, that is
    the escalation signal.
    """
    _ensure_rules()
    return _pass(log, Report(fired=[], skipped=[], stubs=[]),
                 progress=progress)


def run_over(log: Log, causes: Sequence[Verdict], *,
             progress: bool = False) -> Report:
    """A SECOND pass, bounded to the consequences of `causes` and nothing else.

    ⚠️⚠️ WHAT THIS IS FOR, AND WHY IT IS NOT A SECOND FULL `run`. INFER runs
    AFTER EVALUATE (`infer.run` takes EVALUATE's report so the ordering is
    structural), and the pitch of a notehead is an EVALUATE consequence of
    the clef. So an inference that fills a clef the reader abstained on
    changes NOTHING unless something restates the pitches beneath it: the
    staff keeps its 48 detected heads and its 48 `no_pitch` refusals, and the
    inference is inert in exactly the way that looks like a clean zero
    (`benchmarks/omr-notehead-funnel-2026-09/FINDINGS.md`).

    ⚠️ The three repairs that were considered and REJECTED, recorded here
    because the next person will reach for one of them:

      * **Move the clef guess into ADJUDICATE.** Then `restate_pitch` sees it
        in the first pass and nothing here is needed -- and the guarantee the
        INFER stage exists to keep (*everything before EXPORT was READ or
        ENTAILED*) is gone, with a guess indistinguishable from a reading in
        the record that the cleanup count is adjudicated against. Refused by
        the roadmap item itself.
      * **Let EXPORT derive the pitch.** The exporter already refuses to
        argmax a narrowing for the same reason; deriving a pitch there would
        put an interpretation in the writer, where no stage can see it and
        no `basis` records it.
      * **Call `run` a second time.** It fires every rule at every subject,
        so `size_measure_rest`, `reconcile_duration`, `name_part` and
        `join_parts` all re-fire over the whole document and append a second
        copy of everything they already concluded. That is not a bounded
        pass, it is a doubled record.

    ⚠️ THE BOUND, stated as `evaluate.Rule.bound` states every other one:
    a rule fires here only at a subject where its own cause verdict, or a
    verdict it DECLARES it also reads (`reads_beyond_cause`), is one of
    `causes`. Since `causes` is what INFER wrote this run, and INFER writes
    only where the record had no answer, every rule that fires here is one
    the first pass SKIPPED -- `cause_abstained` for `restate_pitch`, or an
    empty return for `move_glyph`, which refuses a glyph whose winning staff
    has no clef. Nothing is restated twice and no verdict is superseded by a
    copy of itself.

    ⚠️ AND IT IS STILL ONE PASS. There is no `while` here either. A
    consequence of a consequence of an inference is not reached, deliberately:
    the second pass is the consequences of the INFERRED VALUES, not a fixpoint
    over them.
    """
    _ensure_rules()
    ids = frozenset(v.id for v in causes)
    report = Report(fired=[], skipped=[], stubs=[])
    if not ids:
        # ⚠️ AN EMPTY SET IS NOT A REASON TO SKIP THE LOOP QUIETLY. It is the
        # normal case (no rule inferred anything) and the report must be able
        # to say so, so it still runs and still reports -- every subject
        # lands in `not_downstream_of_an_inference` and `fired` is empty.
        pass
    return _pass(log, report, progress=progress, only_downstream_of=ids)
