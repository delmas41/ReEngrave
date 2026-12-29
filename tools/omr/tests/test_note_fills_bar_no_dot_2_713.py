"""ROADMAP 2.713 -- a note that fills the bar by itself takes no augmentation dot (`OMR_NOTE_THAT_FILLS_THE_BAR_TAKES_NO_DOT`, default ON;
Sean 2026-12-28). STAGED, EVALUATE `consequences.no_dot_on_a_note_that_fills_the_bar`.

Real ink: one-bar slices of the 2026-12-26 night GATHER (Litolff Cello bar 292 `glyph/9/1/10/4`, Litolff `glyph/14/0/3/9`, Brahms p25
`glyph/25/1/0/9`), decided by the real stages. A bar alone reads no meter, so the meter the page reads is filed by hand before the rule is asked
(the full-page replay is the proof that the page reads it).
"""
import gzip
import json
import os
import pathlib
from unittest import mock

import pytest

from tools.omr.staged import consequences as C
from tools.omr.staged.record import Outcome, Q, Subject, Verdict
from tools.omr.staged.review import rerun as RR

HERE = pathlib.Path(__file__).parent
ENV = C.NO_DOT_ON_A_FULL_BAR_NOTE_ENV


def _bar(name, num, den, on=True, outcome=Outcome.DECIDED):
    """(the rule's new verdicts, the log, the standing durations before it) for one saved bar under `num/den`."""
    rec = json.loads(gzip.decompress((HERE / ("data_no_dot_full_bar_2_713_%s.json.gz" % name)).read_bytes()))
    # the saved bars were gathered before ROADMAP 2.687's page stem reader, so they hold no note-stem rows: a head's stem is read the way their gather
    # filed it, whatever 2.687's join switch says (with it ON and no rows every head abstains `no_note_stem_row`, and no stem-mate shares a dot)
    with mock.patch.dict(os.environ, {ENV: "", "OMR_HEAD_STEM_FROM_THE_NOTE_STEM": "0"}):
        log, _ = RR.rebuild_gather(rec)
        RR.run_stages(log)
    cell = Subject.from_key({"cello292": "cell/9/1/10/4", "litolff_14_0_3_9": "cell/14/0/3/9", "brahms_25_1_0_9": "cell/25/1/0/9"}[name])
    system = Subject.from_key("system/%d/%d" % (cell.page, cell.system))
    before = {v.subject.to_key(): v for v in C._standing(log, cell, Q.DURATION)}
    old = log.verdict(Q.METER, system)
    meter = log.record(Verdict(id=log._next_id("vrd"), subject=system, quantity=Q.METER, outcome=outcome,
                               value={"numerator": num, "denominator": den} if outcome is Outcome.DECIDED else None,
                               decider="test", reason="the_page_reads_it", supersedes=old.id if old else None))
    with mock.patch.dict(os.environ, {ENV: "1" if on else "0"}):
        out = C.no_dot_on_a_note_that_fills_the_bar(log, cell, meter)
    return {v.subject.to_key(): v for v in out}, log, before


@pytest.mark.parametrize("name,dotted", [("cello292", ["glyph/9/1/10/4/0"]),
                                         ("litolff_14_0_3_9", ["glyph/14/0/3/9/3", "glyph/14/0/3/9/4", "glyph/14/0/3/9/5"])])
def test_a_half_that_fills_a_two_four_bar_loses_its_dot_and_its_stem_mates_with_it(name, dotted):
    got, _log, before = _bar(name, 2, 4)
    assert sorted(got) == dotted
    for key, v in got.items():
        assert before[key].value["dots"] == 1 and before[key].value["written"] == 3.0
        assert (v.value["written"], v.value["beats"], v.value["dots"]) == (2.0, 2.0, 0)
        assert v.reason == C.NO_DOT_ON_A_FULL_BAR_NOTE_REASON and v.supersedes == before[key].id
    # the refused dot rows are named, and the new verdict rests on none of them
    refused = sorted({i for v in got.values() for i in v.detail["dot_refused"]})
    assert refused and not any(set(refused) & set(v.used) for v in got.values())


@pytest.mark.parametrize("num,den", [(3, 4), (6, 8), (4, 4)])
def test_never_a_note_whose_plain_value_does_not_fill_the_bar_NEGATIVE_CONTROL(num, den):
    got, _log, before = _bar("cello292", num, den)
    assert not got and before["glyph/9/1/10/4/0"].value["dots"] == 1


def test_never_where_the_plain_value_is_longer_than_the_bar_NEGATIVE_CONTROL():
    got, _log, before = _bar("brahms_25_1_0_9", 6, 8)     # two printed dots on a half chord read as a dotted whole: the head is wrong
    assert not got and before["glyph/25/1/0/9/10"].value["written"] == 6.0 and before["glyph/25/1/0/9/10"].value["dots"] == 1


def test_abstains_without_a_decided_meter_and_has_an_off():
    assert not _bar("cello292", 2, 4, outcome=Outcome.ABSTAINED)[0]
    assert not _bar("cello292", 2, 4, on=False)[0]
    with mock.patch.dict(os.environ, {ENV: ""}):
        assert C.no_dot_on_a_full_bar_note_enabled()
    with mock.patch.dict(os.environ, {ENV: "0"}):
        assert not C.no_dot_on_a_full_bar_note_enabled()
