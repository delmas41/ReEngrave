"""ROADMAP 2.628 -- under a clef INFER filled in from the other systems only the clef is blue (flag `OMR_FILLED_CLEF_ONLY_CLEF_BLUE`, default ON; "0" = the old behaviour).
STAGED EXPORT `guess_of` / `clef_unseen`. Sean 2026-12-22 (DECISIONS): *"Just the clef in blue ..."* (said of a clef from the instrument's name); the
extension to a clef filled from the other systems is OURS.

CONTROLS ARE REAL ROWS (CLAUDE rule 7): the verdict rows and their basis closure of real notes of full-size Litolff page 7 (the filled-clef staff-lines,
re-adjudicated on the 2.628 tree from the saved gather) and of one real note of page 3 standing after an unread clef-like mark. Never invented data.
"""
from __future__ import annotations

import gzip
import json
import pathlib

import pytest

from tools.omr.staged import export
from tools.omr.staged.record import Q

HERE = pathlib.Path(__file__).parent
FLAG = export.FILLED_CLEF_ONLY_CLEF_BLUE_ENV


def _load(name):
    d = json.load(gzip.open(HERE / name, "rt"))
    subs = d.pop("subs")
    return export.Record({"record": d}), subs


@pytest.fixture(scope="module")
def p7():
    return _load("data_clef_filled_2_628_p7.json.gz")


@pytest.fixture(scope="module")
def p3():
    return _load("data_clef_filled_2_628_p3.json.gz")


def _clef_staff(rec, sub):
    pv = rec.verdict(Q.PITCH, sub)
    for bid in pv["basis"]:
        b = rec.verdict_by_id(bid)
        if b is not None and b["quantity"] == Q.CLEF:
            return b["subject"]
    raise AssertionError("no clef in the pitch's basis")


def test_flag_is_a_deny_list(monkeypatch):
    monkeypatch.delenv(FLAG, raising=False)
    assert export.filled_clef_only_clef_blue_enabled()
    for v in ("0", "", "off", "false", "no"):
        monkeypatch.setenv(FLAG, v)
        assert not export.filled_clef_only_clef_blue_enabled()
    for v in ("1", "true", "yes", "on", "maybe"):
        monkeypatch.setenv(FLAG, v)
        assert export.filled_clef_only_clef_blue_enabled()


def test_plain_note_under_a_filled_clef_off_is_blue_on_is_plain(p7, monkeypatch):
    rec, s = p7
    monkeypatch.setenv(FLAG, "0")
    g = export.guess_of(rec, s["plain"])
    assert g and g["rule"] == "fill_clef_gap"          # switch off: the old behaviour, unchanged
    monkeypatch.delenv(FLAG, raising=False)            # unset = ON
    assert export.guess_of(rec, s["plain"]) is None
    assert export._guess_fields(rec, s["plain"]) == {}


def test_the_filled_clef_itself_is_flagged(p7, monkeypatch):
    rec, s = p7
    staff = _clef_staff(rec, s["plain"])
    monkeypatch.setenv(FLAG, "0")
    assert not export.clef_unseen(rec, staff)           # off: the filled clef is written unmarked
    monkeypatch.delenv(FLAG, raising=False)
    assert export.clef_unseen(rec, staff)               # ON (unset): the clef carries the guess ("clef" in blue over the line's first bar)


def test_a_note_with_a_doubt_of_its_own_stays_blue_for_it(p7, monkeypatch):
    rec, s = p7
    monkeypatch.delenv(FLAG, raising=False)
    far = export._guess_fields(rec, s["far"])["guess"]
    assert far["rule"] == "far_head_ledger_unread"       # only the filled-clef reason is lifted
    assert "fill_clef_gap" not in [far["rule"]] + [a["rule"] for a in far.get("also", [])]
    sec = export._guess_fields(rec, s["second"])["guess"]
    assert sec["rule"].startswith("head_place_second_look")
    monkeypatch.setenv(FLAG, "0")
    assert export._guess_fields(rec, s["far"])["guess"]["rule"] == "fill_clef_gap"   # OFF: the same notes, first reason as before


def test_a_note_after_an_unread_clef_like_mark_stays_blue(p3, monkeypatch):
    rec, s = p3
    for v in ("0", None):
        if v is None:
            monkeypatch.delenv(FLAG, raising=False)
        else:
            monkeypatch.setenv(FLAG, v)
        g = export._guess_fields(rec, s["carry"])["guess"]
        assert g["rule"] == "carry_clef_past_unread_mark"


def test_a_clef_read_or_unfilled_is_not_touched(p3, monkeypatch):
    rec, s = p3
    monkeypatch.delenv(FLAG, raising=False)
    for v in rec.verdicts_of(Q.CLEF):
        if v.get("decider") != export.FILLED_CLEF_INFER_DECIDER and v.get("reason") != "no_clef_mark_read":
            assert not export.clef_unseen(rec, v["subject"])
