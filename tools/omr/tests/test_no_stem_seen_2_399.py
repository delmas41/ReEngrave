"""ROADMAP 2.399 -- a black head whose stem the stem reader could not find is not written a plain quarter (flag `OMR_NO_STEM_SEEN_IS_NOT_READ`, default ON).
STAGED: the pure rule is `rhythm.no_stem_found_guess`; EXPORT draws it (`export.no_stem_guess_of`, last of `_guess_fields`' readers).

Controls from REAL rows (CLAUDE rule 7): `fixtures/no_stem_seen_2_399.json.gz`, the standing duration and head_stem verdicts (read from the Litolff
20261202-night record, by glyph id) of
  * Sean's tile glyph/8/1/1/0/5 ("an eighth note from a lower staff"), written a plain READ quarter on a head whose stem was not found: FAILS before
    (the flag off: nothing marks it), PASSES after (GUESSED, the eighth among its candidates);
  * 50 more black quarters of the same path (the stem reader abstained, 2.381's stemless guess did not apply);
  * 31 quarters Sean judged right ("4" / "quarter"): every one has a stem the readers found; they stay READ -- among them glyph/15/1/7/8/4, whose
    duration join attached no stem but whose stem reader DID find one (`stem_by_head_ink`): the rule asks the stem reader, so it stays READ;
  * 9 hollow heads with no stem: untouched.
"""
from __future__ import annotations

import gzip
import json
import pathlib

import pytest

from tools.omr.staged import export
from tools.omr.staged.adjudicators import rhythm as R
from tools.omr.staged.record import Q

FX = pathlib.Path(__file__).parent / "fixtures" / "no_stem_seen_2_399.json.gz"
FLAG = R.NO_STEM_SEEN_ENV
TARGET = "glyph/8/1/1/0/5"


def _fx():
    with gzip.open(FX, "rt") as f:
        return json.load(f)


def _group(name):
    return sorted(k for k, v in _fx().items() if v["group"] == name)


def _dur(g):
    row = _fx()[g]
    return {"outcome": "decided", "value": json.loads(json.dumps(row["value"])), "detail": json.loads(json.dumps(row["detail"])),
            "decider": "adjudicate_duration", "supersedes": None}


def _hs(g):
    return dict(_fx()[g]["head_stem"])


class _Rec:
    """The two standing verdicts of one head, as EXPORT's `rec.verdict(quantity, sub)` returns them."""

    def __init__(self, dur, hs):
        self._v = {Q.DURATION: dur, Q.HEAD_STEM: hs}

    def verdict(self, q, sub):
        return self._v.get(q)


def _rec(g):
    return _Rec(_dur(g), _hs(g))


def test_flag_default_on(monkeypatch):
    """Landed ON 2026-12-08 (Sean: "On"): unset = ON; 0/false/no/off/empty disables."""
    monkeypatch.delenv(FLAG, raising=False)
    assert R.no_stem_seen_enabled()
    for on in ("1", "true", "yes", "on"):
        monkeypatch.setenv(FLAG, on)
        assert R.no_stem_seen_enabled()
    for off in ("0", "", "false", "no", "off"):
        monkeypatch.setenv(FLAG, off)
        assert not R.no_stem_seen_enabled()


def test_off_sean_s_tile_is_a_plain_quarter(monkeypatch):
    """Fails first: with the flag off the real note (stem reader abstained, no stem attached) is written with no guess at all -- a plain READ quarter."""
    monkeypatch.setenv(FLAG, "0")
    assert export.no_stem_guess_of(_rec(TARGET), TARGET) is None


def test_on_sean_s_tile_is_a_guess_with_the_eighth_beside_it(monkeypatch):
    monkeypatch.setenv(FLAG, "1")
    g = export.no_stem_guess_of(_rec(TARGET), TARGET)
    assert g["rule"] == R.NO_STEM_SEEN_RULE and g["quantity"] == Q.DURATION
    assert g["chosen"]["written"] == _dur(TARGET)["value"]["written"] == 1.0            # the value never moves
    assert sorted(c["written"] for c in g["candidates"]) == [0.5, 1.0]


@pytest.mark.parametrize("glyph", _group("no_stem_black_quarter"))
def test_the_same_path_is_marked_with_the_flag_and_plain_without(glyph, monkeypatch):
    monkeypatch.setenv(FLAG, "0")
    assert export.no_stem_guess_of(_rec(glyph), glyph) is None
    monkeypatch.setenv(FLAG, "1")
    assert export.no_stem_guess_of(_rec(glyph), glyph)["rule"] == R.NO_STEM_SEEN_RULE


@pytest.mark.parametrize("glyph", _group("judged_quarter_right"))
def test_never_a_quarter_sean_judged_with_a_stem_the_readers_found(glyph, monkeypatch):
    """Sean's judged quarters stay READ with the flag on (right -> wrong must be 0): this rule adds nothing to them."""
    monkeypatch.setenv(FLAG, "1")
    assert export.no_stem_guess_of(_rec(glyph), glyph) is None


@pytest.mark.parametrize("glyph", _group("hollow_no_stem"))
def test_never_a_hollow_head(glyph, monkeypatch):
    monkeypatch.setenv(FLAG, "1")
    assert export.no_stem_guess_of(_rec(glyph), glyph) is None


def test_the_judged_quarter_whose_duration_join_attached_no_stem_is_kept_by_the_stem_reader(monkeypatch):
    """glyph/15/1/7/8/4 (Sean: "4", right): the duration join attached no stem, the stem reader found one (`stem_by_head_ink`). With the stem verdict
    taken away the same duration WOULD be marked: the stem reader is what keeps it READ."""
    g = "glyph/15/1/7/8/4"
    monkeypatch.setenv(FLAG, "1")
    assert _dur(g)["detail"]["stems_attached"] == 0 and _hs(g)["outcome"] == "decided"
    assert R.no_stem_found_guess(_dur(g), _hs(g)) is None
    assert R.no_stem_found_guess(_dur(g), {"outcome": "abstained", "reason": "no_stem"}) is not None


def test_never_without_the_stem_reader_abstaining(monkeypatch):
    """A stem found by the stem reader, or a reader that was not asked / said something else, is never this rule's."""
    monkeypatch.setenv(FLAG, "1")
    d = _dur(TARGET)
    assert R.no_stem_found_guess(d, None) is None
    assert R.no_stem_found_guess(d, {"outcome": "decided", "value": "obs:1", "reason": "one_stem"}) is None
    assert R.no_stem_found_guess(d, {"outcome": "narrowed", "reason": "two_stems"}) is None
    assert R.no_stem_found_guess(d, {"outcome": "abstained", "reason": "no_evidence"}) is None


def test_never_a_value_read_off_a_flag_a_beam_a_rest_or_another_value(monkeypatch):
    monkeypatch.setenv(FLAG, "1")
    nf = {"outcome": "abstained", "reason": "no_stem"}

    def with_detail(**extra):
        d = _dur(TARGET)
        d["detail"].update(extra)
        return d

    assert R.no_stem_found_guess(_dur(TARGET), nf) is not None
    for extra in ({"flags_attached": 1, "flag_levels": 1}, {"stems_attached": 1}, {"head": "noteheadHalf"}, {"head": "noteheadWhole"},
                  {"head_is_open": True}, {"head_ink": {"value": "hollow"}}, {"head_fill_first": {"fill": "hollow"}}):
        assert R.no_stem_found_guess(with_detail(**extra), nf) is None, extra
    d = _dur(TARGET)
    d["value"].update({"beats": 0.5, "written": 0.5, "beam_levels": 1})                 # an eighth read off a flag / beam
    assert R.no_stem_found_guess(d, nf) is None
    d = _dur(TARGET)
    d["value"] = {"beats": 2.0, "written": 2.0, "dots": 0, "beam_levels": 0}            # a half
    assert R.no_stem_found_guess(d, nf) is None
    d = _dur(TARGET)
    d["value"] = {"is_rest": True, "beats": 1.0}
    assert R.no_stem_found_guess(d, nf) is None
    d = _dur(TARGET)
    d["supersedes"] = "vrd:1"                                                           # a later EVALUATE / INFER move is its own guess
    assert R.no_stem_found_guess(d, nf) is None
    d = _dur(TARGET)
    d["value"] = {"beats": 1.5, "written": 1.5, "dots": 1, "beam_levels": 0}            # a dotted quarter is still a quarter's family
    assert R.no_stem_found_guess(d, nf) is not None


def test_a_guess_that_already_marks_blue_is_not_doubled_and_one_that_marks_nothing_does_not_hide_this_one(monkeypatch):
    monkeypatch.setenv(FLAG, "1")
    nf = {"outcome": "abstained", "reason": "no_stem"}
    d = _dur(TARGET)
    d["detail"][R.HEAD_INK_GUESS_KEY] = {"rule": R.UNSEEN_STEM_RULE, "marks_blue": True, "chosen": {"written": 1.0}, "candidates": []}
    assert R.no_stem_found_guess(d, nf) is None
    d = _dur(TARGET)
    d["detail"][R.HEAD_INK_GUESS_KEY] = {"rule": R.HEAD_INK_RULE_NOT_ONE_HEAD, "marks_blue": False, "chosen": {"written": 1.0}, "candidates": []}
    assert R.no_stem_found_guess(d, nf) is not None
    d["detail"][R.HEAD_INK_GUESS_KEY].pop("marks_blue")                                 # the default for that rule is "marks nothing"
    assert R.no_stem_found_guess(d, nf) is not None


def test_export_draws_it_the_last_of_the_guess_readers():
    """The wiring: `_guess_fields` ends with this reader, so a note carrying no other guess is the one it flags."""
    import inspect
    src = inspect.getsource(export._guess_fields)
    assert "no_stem_guess_of(rec, sub)" in src and src.index("unread_carry_guess_of") < src.index("no_stem_guess_of")
