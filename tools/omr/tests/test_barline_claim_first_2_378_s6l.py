"""ROADMAP 2.378 stage 6l -- THE BARLINE CLAIM IS READ FIRST (STAGED GATHER order data; flag `OMR_BARLINE_CLAIM_FIRST`, default ON since 2026-12-06).

The rule, as a musician says it: a barline is structure, and structure claims first; a time-signature box the detector drew on a barline's ink never takes the barline's stroke.
NEVER: a second call path; a bracket read before the barline.

The control is REAL: `fixtures/barline_first_brahms_p8.json`, cut by `benchmarks/claim-order-2026-12/stage6l_fixture.py` from the saved Brahms p8 page -- page stroke 4151 (system 1,
staff 5, bar 9), on which the detector drew a `timeSig4` box and beside which a quarter rest was written; Sean: "Part of a barline - not a rest". It FAILS with the switch explicitly 0.
"""
from __future__ import annotations

import json
import pathlib

import pytest

from tools.omr.staged import claim_order as CO
from tools.omr.staged import page_pass as PP

FIX = json.loads(pathlib.Path(__file__).with_name("fixtures").joinpath("barline_first_brahms_p8.json").read_text())
STROKE = str(FIX["page_stroke"])


@pytest.fixture(autouse=True)
def _clean(monkeypatch):
    monkeypatch.delenv(CO.ENV_BARLINE_FIRST, raising=False)      # unset = the default state (both switches ON)
    monkeypatch.delenv(CO.ENV_ORDER, raising=False)
    monkeypatch.delenv("OMR_BRACKET_OWN_INK", raising=False)
    CO._RANKINGS.clear()
    yield
    CO._RANKINGS.clear()


def test_default_on_and_only_an_explicit_off_disables(monkeypatch):
    assert CO.barline_first_on() is True
    for v, want in (("1", True), ("true", True), ("on", True), ("0", False), ("", False), ("off", False), ("no", False), ("false", False)):
        monkeypatch.setenv(CO.ENV_BARLINE_FIRST, v)
        assert CO.barline_first_on() is want


def test_off_the_order_is_unchanged(monkeypatch):
    monkeypatch.setenv(CO.ENV_BARLINE_FIRST, "0")
    monkeypatch.setenv("OMR_BRACKET_OWN_INK", "0")
    assert CO.NAMES.index("meter_box") < CO.NAMES.index("barline") and PP.written_names().index("meter_box") < PP.written_names().index("barline")
    assert CO.ranking().names == CO.NAMES and CO.ranking().is_default
    assert [v for v in PP.violations(PP.plan()) if v[2] == "hard"] == []     # the written list's accepted `ask` gaps stay as they are (page_pass._check); no hard need is run early


def test_on_the_barline_stands_before_the_meter_box_and_nothing_else_moves(monkeypatch):
    monkeypatch.setenv(CO.ENV_BARLINE_FIRST, "0")
    monkeypatch.setenv("OMR_BRACKET_OWN_INK", "0")
    off = PP.written_names()
    off_gaps = PP.violations(PP.plan())
    monkeypatch.setenv(CO.ENV_BARLINE_FIRST, "1")
    names = [n for n in PP.written_names() if n != "staff_line"]       # 2.433 S1: the staff line's own claim stands first of all (OFF; the settle does not read it)
    off = [n for n in off if n != "staff_line"]
    assert names[0] == "barline" and names[1] == "meter_box"
    assert [n for n in names if n != "barline"] == [n for n in off if n != "barline"]
    assert tuple(n for n in CO.ranking().names if n != "staff_line")[:2] == ("barline", "meter_box") and set(CO.ranking().names) == set(CO.NAMES)
    seq = PP.plan()
    assert PP.violations(seq) == off_gaps and seq == PP.plan(check=False)       # `plan` did not refuse; no gap added, none hard


@pytest.mark.parametrize("barline_first", ["0", "1"])
def test_the_bracket_still_follows_the_barline_with_brackets_on(monkeypatch, barline_first):
    monkeypatch.setenv("OMR_BRACKET_OWN_INK", "1")
    monkeypatch.setenv(CO.ENV_BARLINE_FIRST, barline_first)
    CO._RANKINGS.clear()
    names = PP.written_names()
    assert names[names.index("barline") + 1] == "bracket"
    assert CO.ranking().names[CO.ranking().names.index("barline") + 1] == "bracket"
    seq = PP.plan()
    assert seq[seq.index("gather_barline_claim") + 1] == "gather_bracket_claim"
    assert [v for v in PP.violations(seq) if v[2] == "hard"] == []
    if barline_first == "1":
        assert names.index("barline") < names.index("meter_box")


def test_unset_environment_is_both_on_the_bracket_follows_the_barline_and_plan_refuses_nothing():
    """The new default state: neither variable set."""
    assert CO.barline_first_on() and CO.bracket_first_on()
    names = [n for n in PP.written_names() if n != "staff_line"]       # 2.433 S1: the staff line's own claim stands first of all (OFF)
    assert names[0] == "barline" and names[1] == "bracket" and names.index("barline") < names.index("meter_box")
    r = [n for n in CO.ranking().names if n != "staff_line"]
    assert r[0] == "barline" and r[1] == "bracket"
    seq = PP.plan()                                           # raises on a hard gap
    assert seq[seq.index("gather_barline_claim") + 1] == "gather_bracket_claim"
    assert [v for v in PP.violations(seq) if v[2] == "hard"] == []


def _owner_of_stroke():
    from tools.omr.staged import claim_order_bench as B
    from tools.omr.staged.review import rerun as RR
    CO._RANKINGS.clear()
    log, _ = RR.rebuild_gather({"observations": FIX["observations"], "abstentions": FIX["abstentions"], "verdicts": []})
    return B.settle_dump(log, FIX["page"])["page_strokes"][STROKE]


def test_real_case_stroke_4151_is_the_barlines_with_the_switch_on(monkeypatch):
    monkeypatch.setenv(CO.ENV_BARLINE_FIRST, "1")
    state, family, owners = _owner_of_stroke()[:3]
    assert (state, family) == ("decided", "barline") and owners


def test_real_case_control_fails_with_the_switch_off(monkeypatch):
    """The same check on the same pixels with the switch explicitly 0: contested, nobody's -- so the claim above can fail, and the page's rest was written from barline ink before the switch went ON."""
    monkeypatch.setenv(CO.ENV_BARLINE_FIRST, "0")
    state, family, owners = _owner_of_stroke()[:3]
    assert state == "contested" and family is None and owners == []
    assert (state, family) != ("decided", "barline")
