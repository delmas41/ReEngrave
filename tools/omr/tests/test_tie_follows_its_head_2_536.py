"""ROADMAP 2.536 -- one EXPORT reader of 'tie or slur, and between which heads' (`export._arc_reading`), and step 2's flag
`OMR_TIE_FOLLOWS_ITS_HEAD` (default ON since 2026-12-29): a tie the record decides between two notes of one pitch is written on both notes whichever voice
each is written in.

Rows are the saved records' own (`library/_shared-records/*-20261213-night.record.json`, re-exported on main 2026-12-15):
  * Brahms p1 Flute bar 11 (Sean's bar truth: Ab5 at beat 0.5 TIED): the record's page run ties `glyph/1/0/0/3/10` (Ab5, written in voice 2)
    to `glyph/1/0/0/3/12` (Ab5, voice 1); with the flag at 0 `_record_tie_spans` refuses it as `tie_ends_in_two_voices` and the file shows nothing.
  * Litolff p3 Oboes bars 66-69 (`glyph/3/0/1/3/8` Gb5 -> `glyph/3/0/1/4/13` Ab5): the record ties two heads written at two pitches -- a pitch
    misread upstream. NEVER a tie between two pitches: it stays unwritten with the flag on.
"""
import collections

import pytest

from tools.omr.staged import export as SX


def _det(glyph, pitch):
    return {"glyph": glyph, "category": "notehead", "pitch": pitch}


def _ties(pairs):
    return {"pairs": {k: ["arc"] for k in pairs}, "reasons": {k: {"paired_by_page_binding"} for k in pairs},
            "refused": collections.Counter(), "consumed": set(), "contradictions": [], "linked": []}


FLUTE_11 = ("glyph/1/0/0/3/10", "glyph/1/0/0/3/12")
OBOES_66 = ("glyph/3/0/1/3/8", "glyph/3/0/1/4/13")


def _flute_case():
    a, b = _det(FLUTE_11[0], "Ab5"), _det(FLUTE_11[1], "Ab5")
    return [{"detections": [a, b]}], {id(a): 2, id(b): 1}, a, b


@pytest.fixture
def flag(monkeypatch):
    def set_(on):
        if on:
            monkeypatch.setenv(SX.TIE_FOLLOWS_HEAD_ENV, "1")
        else:
            monkeypatch.setenv(SX.TIE_FOLLOWS_HEAD_ENV, "0")
    return set_


def test_off_a_tie_into_another_voice_is_refused(flag):
    flag(False)
    measures, voice_of, _a, _b = _flute_case()
    dropped = collections.Counter()
    spans = SX._record_tie_spans(measures, _ties([FLUTE_11]), voice_of, dropped)
    assert spans == [] and dropped["tie_ends_in_two_voices"] == 1


def test_on_the_tie_follows_each_head_into_its_voice(flag):
    flag(True)
    measures, voice_of, a, b = _flute_case()
    dropped, counters = collections.Counter(), collections.Counter()
    spans = SX._record_tie_spans(measures, _ties([FLUTE_11]), voice_of, dropped, counters=counters)
    assert [(s[2] is a, s[3] is b) for s in spans] == [(True, True)]          # both heads, never one end alone
    assert dropped["tie_ends_in_two_voices"] == 0 and counters["tie_written_across_two_voices"] == 1


def test_on_never_a_tie_between_two_pitches(flag):
    flag(True)
    a, b = _det(OBOES_66[0], "Gb5"), _det(OBOES_66[1], "Ab5")
    ties = _ties([OBOES_66])
    dropped = collections.Counter()
    spans = SX._record_tie_spans([{"detections": [a, b]}], ties, {id(a): 1, id(b): 2}, dropped)
    assert spans == [] and dropped["tie_pitch_contradiction"] == 1


def test_on_never_a_tie_the_record_does_not_hold(flag):
    flag(True)
    measures, voice_of, _a, _b = _flute_case()
    assert SX._record_tie_spans(measures, _ties([]), voice_of, collections.Counter()) == []


def test_on_never_a_tie_with_a_bar_between(flag):
    """Mozart 40 p13 (Bärenreiter third re-export) staff 5: the record ties D5 `glyph/13/0/5/4/1` (bar 177, voice 1) to D5 `glyph/13/0/5/6/5`
    (bar 179, voice 2) -- a whole bar between. A tie joins two ADJACENT notes (page-facts): refused with the flag on too."""
    flag(True)
    a, b = _det("glyph/13/0/5/4/1", "D5"), _det("glyph/13/0/5/6/5", "D5")
    dropped = collections.Counter()
    spans = SX._record_tie_spans([{"detections": [a]}, {"detections": []}, {"detections": [b]}], _ties([("glyph/13/0/5/4/1", "glyph/13/0/5/6/5")]),
                                 {id(a): 0, id(b): 2}, dropped)
    assert spans == [] and dropped["tie_ends_in_two_voices"] == 1


def test_the_flag_reads_on_by_default_and_off_only_by_name(monkeypatch):
    monkeypatch.delenv(SX.TIE_FOLLOWS_HEAD_ENV, raising=False)
    assert SX.tie_follows_its_head_enabled() is True
    monkeypatch.setenv(SX.TIE_FOLLOWS_HEAD_ENV, "")
    assert SX.tie_follows_its_head_enabled() is True
    for off in ("0", "false", "no", "off"):
        monkeypatch.setenv(SX.TIE_FOLLOWS_HEAD_ENV, off)
        assert SX.tie_follows_its_head_enabled() is False


class _Rec:
    def __init__(self, obs, verdicts):
        self._obs, self._vs = obs, verdicts

    def obs_of(self, q):
        return [o for o in self._obs if o["quantity"] == q]

    def verdicts_of(self, q):
        return [v for v in self._vs if v["quantity"] == q]

    def verdict(self, q, sub):
        for v in self._vs:
            if v["quantity"] == q and v["subject"] == sub:
                return v
        return None


def test_one_reader_a_pair_whose_box_another_heads_run_replaced_is_dropped_there_and_only_there(monkeypatch):
    """Litolff p3 Horns bar 68 (2.529 round 2's control, ON arm): the old pair `3/1/3/3/1 -> 3/1/3/4/3` (reason includes
    `paired_by_page_binding`) names box `3/1/3/4/4`, which a WRITTEN page run on two OTHER heads (`4/3 -> 5/3`) also names; the reader drops
    the pair (`page_arc_tie_pairs_replaced`) -- the loss the control met -- while the raw view keeps it. Pinned so a change to that rule is seen."""
    monkeypatch.setenv("OMR_PAGE_ARC_WRITE", "1")
    monkeypatch.setenv(SX.TIE_UNDER_ANOTHER_CURVE_ENV, "0")          # ROADMAP 2.544 r2 (OFF): with it on this very pair stays
    Q = SX.Q
    pair = {"id": "v1", "subject": "glyph/3/1/3/3/0", "quantity": Q.TIE_PAIR, "outcome": "decided", "reason": "paired_by_page_binding",
            "value": {"start": "glyph/3/1/3/3/1", "stop": "glyph/3/1/3/4/3"}}
    pair2 = dict(pair, id="v2", subject="glyph/3/1/3/4/4")
    run = {"id": "v3", "subject": "page/3", "quantity": Q.PAGE_ARC_BINDING, "outcome": "decided", "value": {},
           "detail": {"runs": [dict(row="r1", status="written", kind="tie", start="glyph/3/1/3/4/3", stop="glyph/3/1/3/5/3",
                                    witnesses=["glyph/3/1/3/4/0", "glyph/3/1/3/4/4", "glyph/3/1/3/5/6"])]}}
    r = SX._arc_reading(_Rec([], [pair, pair2, run]))
    assert ("glyph/3/1/3/3/1", "glyph/3/1/3/4/3") in r["record_ties"]["pairs"]
    assert ("glyph/3/1/3/3/1", "glyph/3/1/3/4/3") not in r["ties"]["pairs"]
    assert ("glyph/3/1/3/4/3", "glyph/3/1/3/5/3") in r["ties"]["pairs"]
    assert dict(r["counts"])["page_arc_tie_pairs_replaced"] == 1
