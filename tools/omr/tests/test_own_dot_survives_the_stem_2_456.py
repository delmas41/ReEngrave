"""ROADMAP 2.456 -- A DOT PRINTED BESIDE A NOTE'S OWN HEAD STAYS WITH IT (flag `OMR_OWN_DOT_SURVIVES_THE_STEM`, default OFF).
STAGED EVALUATE `consequences.share_stem_value` / `_own_dot_survives_the_stem`.

THE RULE, as a musician says it: a dot printed beside a note's own head stays with that head; a plain value for the stem does not take it
away. Where the head's dot and the stem's plain value disagree, the disagreement is held (the note stays narrowed, plain or dotted), never
written plain unmarked. NEVER where the stem differs from the head in length or beams (another disagreement), never where the head is decided,
never gives a dot to a head that has none (Sean 2026-11-30, "Not necessarily").

Controls are REAL record rows (`fixtures/own_dot_survives_the_stem_2_456.json`, cut by `benchmarks/note-keeps-its-dot-2026-12/cut_fixture.py` from the
20261210-night Brahms slices re-adjudicated on main bac955929): the head's duration as it stood when the stem's value reached it, and the stem's
value. The cases are the 2.456 census's, checked on the print (ours; NOT CHECKED by Sean): eight printed dotted notes written plain.
"""
from __future__ import annotations

import json
import os

import pytest

from tools.omr.staged import consequences as C
from tools.omr.staged.record import Candidate, Log, Outcome, Q, Subject, Verdict

HERE = os.path.dirname(__file__)
FX = os.path.join(HERE, "fixtures", "own_dot_survives_the_stem_2_456.json")
FX447 = os.path.join(HERE, "fixtures", "decided_value_kept_2_447.json")

#: printed dotted notes the stem's plain value wrote plain: (bassoon / oboe / clarinet, violin staves)
REAL = ["glyph/3/1/3/1/3", "glyph/6/1/3/6/17", "glyph/7/1/3/10/11", "glyph/10/1/3/5/11",
        "glyph/11/1/9/4/4", "glyph/12/0/9/6/6", "glyph/14/0/3/4/5", "glyph/22/1/6/5/4"]
#: narrowed the same way, but the print shows NO dot (a staccato above, a letter, a stem): held ON, a cost, written marked not plain
COST = ["glyph/4/0/10/8/16", "glyph/13/1/5/0/4", "glyph/18/1/10/4/1", "glyph/23/0/3/6/4"]


def _fx():
    with open(FX) as f:
        return json.load(f)["cases"]


def _rec(log, v):
    return log.record(Verdict(id=log._next_id("vrd"), subject=Subject.from_key(v["subject"]), quantity=v["quantity"],
                              outcome=Outcome(v["outcome"]), value=v["value"], decider=v["decider"], reason=v["reason"],
                              candidates=tuple(Candidate(value=c["value"], support=c["support"]) for c in v.get("candidates") or ()),
                              detail=v.get("detail") or {}))


def _share(glyph, mutate=None):
    case = _fx()[glyph]
    dur = dict(case["duration"])
    sv = dict(case["stem_value"])
    if mutate:
        dur, sv = mutate(dur, sv)
    log = Log()
    _rec(log, dur)
    _rec(log, sv)
    sub = Subject.from_key(glyph)
    out = C.share_stem_value(log, sub, log.verdict(Q.STEM_VALUE, sub))
    return out, log.verdict(Q.DURATION, sub), case


@pytest.fixture
def on(monkeypatch):
    monkeypatch.setenv(C.OWN_DOT_SURVIVES_THE_STEM_ENV, "1")


@pytest.fixture
def off(monkeypatch):
    monkeypatch.delenv(C.OWN_DOT_SURVIVES_THE_STEM_ENV, raising=False)


@pytest.mark.parametrize("glyph", REAL)
def test_OFF_the_stems_plain_value_takes_the_printed_dot_away(glyph, off):
    out, v, case = _share(glyph)
    assert out and v.outcome is Outcome.DECIDED and v.value["dots"] == 0       # main: written plain, unmarked
    assert case["moved_to_on_main"]["dots"] == 0                                 # what the real run did


@pytest.mark.parametrize("glyph", REAL)
def test_ON_the_dot_stays_with_its_head_held_not_written_plain(glyph, on):
    out, v, _ = _share(glyph)
    assert out == [] and v.outcome is Outcome.NARROWED
    assert sorted(int(c.value["dots"]) for c in v.candidates) == [0, 1]         # plain or dotted: the disagreement is kept


@pytest.mark.parametrize("glyph", COST)
def test_COST_a_narrowing_with_no_printed_dot_is_held_too(glyph, on):
    """The census found 4 of 12 such narrowings with no dot printed (staccato, a letter, a stem). They are held and marked, not written plain."""
    out, v, _ = _share(glyph)
    assert out == [] and v.outcome is Outcome.NARROWED


def test_NEVER_where_the_stem_differs_in_length_the_stem_value_still_applies(on):
    """Brahms 8/0/2/7/0: the head is a black quarter with a dot; the stem says half. Not a dot-only disagreement: left as before."""
    out, v, _ = _share("glyph/8/0/2/7/0")
    assert out and v.outcome is Outcome.DECIDED and v.value["written"] == 2.0


def test_NEVER_a_decided_head_is_not_moved_by_this_rule(on):
    """Brahms 16/0/11/4/0: the head's own reading is DECIDED (a dotted 16th) against a half stem: another disagreement, unchanged."""
    out, v, _ = _share("glyph/16/0/11/4/0")
    assert out and v.value["written"] == 2.0 and v.value["dots"] == 0


def test_the_control_can_fail_the_same_case_by_a_decider_that_is_not_a_dot_seen_beside_the_head(on):
    def rename(dur, sv):
        dur = dict(dur)
        dur["reason"] = "head_and_marks"
        return dur, sv
    out, v, _ = _share(REAL[1], rename)
    assert out and v.outcome is Outcome.DECIDED


def test_NEVER_a_dotted_stem_is_shared_as_before(on):
    """The stem's value HAS the dot (the dotted candidate is what the stem says): the head takes it, ON as OFF."""
    def dotted_stem(dur, sv):
        sv = json.loads(json.dumps(sv))
        sv["value"].update(dots=1, written=3.0, beats=3.0)
        return dur, sv
    out, v, _ = _share(REAL[1], dotted_stem)
    assert out and v.outcome is Outcome.DECIDED and v.value["dots"] == 1


@pytest.mark.parametrize("glyph", ["glyph/6/0/2/8/2", "glyph/7/0/5/7/6"])
def test_NEVER_sean_2026_11_30_chords_where_one_printed_dot_serves_two_heads_are_shared_ON_as_OFF(glyph, on):
    """Brahms clarinets 6/0/2/8/2 and horns 7/0/5/7/6 (2.447's real rows): two heads on one stem, one dot printed between: both dotted. Decided heads, untouched."""
    with open(FX447) as f:
        fx = json.load(f)["plates"]["brahms"]["cases"][glyph]
    log = Log()
    _rec(log, fx["duration"])
    _rec(log, fx["stem_value"])
    sub = Subject.from_key(glyph)
    out = C.share_stem_value(log, sub, log.verdict(Q.STEM_VALUE, sub))
    assert out and log.verdict(Q.DURATION, sub).value["dots"] == 1
