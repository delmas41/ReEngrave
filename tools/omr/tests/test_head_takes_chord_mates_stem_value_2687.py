"""ROADMAP 2.687 round 4, STAGED (INFER `head_takes_its_chord_mates_stem_value`), switch `OMR_HEAD_STEM_FROM_THE_NOTE_STEM`, built OFF.

THE RULE, as a musician says it: a head the stem meets only by a hairline (its rim, its end, across a break) is most likely on that stem; when
the other heads on that stem are read, it takes their length -- written blue, its own lengths carried.  Never where nobody is read on that
stem, never where they disagree, never a length the head did not already offer, never a decided head moved.

Control: the REAL rows of Litolff page 2 Flutes bar 51 (his "D6+F6/4"), as the round-4 dry run (arm c4) filed them: F6 (head 1) decided
on stem obs:031100 by touch, a quarter; D6 (head 5) met by a hairline (`stem_meets_the_head_by_a_weaker_sign`, kept as an abstention naming
obs:031100), its length left open between a quarter and a dotted quarter by an unplaced dot -- so it was not written (right -> gone).
"""
import os
from unittest import mock

from tools.omr.staged import consequences  # noqa: F401 -- registers EVALUATE
from tools.omr.staged import evaluate, infer
from tools.omr.staged.record import Candidate, Log, Outcome, Q, Subject, Verdict

CELL = "cell/2/0/0/2"
F6, D6, C6, EB6 = "glyph/2/0/0/2/1", "glyph/2/0/0/2/5", "glyph/2/0/0/2/2", "glyph/2/0/0/2/0"
STEM, STEM2 = "obs:031100", "obs:031101"
Q1 = {"beats": 1.0, "written": 1.0, "dots": 0, "beam_levels": 0}
Q15 = {"beats": 1.5, "written": 1.5, "dots": 1, "beam_levels": 0}
H2 = {"beats": 2.0, "written": 2.0, "dots": 0, "beam_levels": 0}
ON = {"OMR_HEAD_STEM_FROM_THE_NOTE_STEM": "1"}


def _v(log, sub, q, outcome, value=None, reason="r", cands=(), detail=None, decider="d"):
    log.record(Verdict(id=log._next_id("vrd"), subject=Subject.from_key(sub), quantity=q, outcome=outcome, value=value, decider=decider,
                       reason=reason, candidates=tuple(Candidate(value=c, support=1.0) for c in cands), basis=(), detail=detail or {}))


def _log(*, mate_len=Q1, d6_cands=(Q1, Q15), d6_reason="stem_meets_the_head_by_a_weaker_sign", second_mate=None):
    log = Log()
    _v(log, F6, Q.HEAD_STEM, Outcome.DECIDED, STEM, "stem_ink_touches_the_head", detail={"stem": STEM, "by": "touch"}, decider="adjudicate_head_stem")
    _v(log, D6, Q.HEAD_STEM, Outcome.ABSTAINED, None, d6_reason, detail={"stem": STEM, "by": "hair"}, decider="adjudicate_head_stem")
    _v(log, EB6, Q.HEAD_STEM, Outcome.DECIDED, STEM2, "stem_ink_touches_the_head", detail={"stem": STEM2}, decider="adjudicate_head_stem")
    _v(log, F6, Q.DURATION, Outcome.DECIDED, mate_len, "head_and_marks", decider="adjudicate_duration")
    _v(log, EB6, Q.DURATION, Outcome.DECIDED, H2, "head_and_marks", decider="adjudicate_duration")
    _v(log, D6, Q.DURATION, Outcome.NARROWED, None, "dot_seen_beside_a_plain_note", cands=d6_cands, decider="reconcile_unjoined_dots")
    if second_mate is not None:
        _v(log, C6, Q.HEAD_STEM, Outcome.DECIDED, STEM, "stem_ink_touches_the_head", detail={"stem": STEM}, decider="adjudicate_head_stem")
        _v(log, C6, Q.DURATION, Outcome.DECIDED, second_mate, "head_and_marks", decider="adjudicate_duration")
    log.freeze()
    return log


def _run(log, env):
    with mock.patch.dict(os.environ, env):
        if not env:
            os.environ.pop("OMR_HEAD_STEM_FROM_THE_NOTE_STEM", None)
        infer.run(log, evaluate.Report([], [], []))
    return log.verdict(Q.DURATION, Subject.from_key(D6))


def test_control_switch_unset_the_head_stays_open():
    """The control must be able to fail: unset, D6's length stays open (the round-4 file: not written)."""
    v = _run(_log(), {})
    assert v.outcome is Outcome.NARROWED


def test_on_the_head_takes_its_chord_mates_length_labelled_with_its_own_candidates():
    v = _run(_log(), ON)
    assert v.outcome is Outcome.DECIDED and v.value == Q1
    assert infer.is_inferred(v) and v.decider == "infer:head_takes_its_chord_mates_stem_value"
    assert v.detail["stem"] == STEM and v.detail["mates"] == [F6]
    assert len(v.candidates) == 2                      # both of its own lengths travel with the guess


def test_never_a_length_the_head_did_not_offer():
    v = _run(_log(mate_len=H2), ON)
    assert v.outcome is Outcome.NARROWED


def test_never_where_the_heads_on_the_stem_disagree():
    v = _run(_log(second_mate=Q15), ON)
    assert v.outcome is Outcome.NARROWED
    v = _run(_log(second_mate=Q1), ON)                 # two mates who agree: it follows them
    assert v.outcome is Outcome.DECIDED and v.value == Q1


def test_never_a_head_two_stems_touch():
    v = _run(_log(d6_reason="two_stems_touch_the_head"), ON)
    assert v.outcome is Outcome.NARROWED
