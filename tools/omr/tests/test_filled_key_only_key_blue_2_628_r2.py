"""ROADMAP 2.628 round 2 -- under a key INFER filled in for the part only the key is blue (flag `OMR_FILLED_KEY_ONLY_KEY_BLUE`, a DENY-list, ON by default since 2026-12-23: unset and empty = ON; 0 / false / no / off = the old behaviour).
STAGED EXPORT `guess_of` / `key_filled` / `header_key_filled_at`. Sean 2026-12-23 (page-facts section 2, DECISIONS): *"Yes, just the key in blue"*.

CONTROLS ARE REAL ROWS (CLAUDE rule 7): the verdict rows (one level of basis) of real notes of full-size Litolff page 7 re-adjudicated on the 2.628 r2 tree
from the saved gather -- a plainly read note and a far head under a key filled by `fill_part_key`, a note with a doubt of its own under a READ key and a
plain note under a READ key. Never invented data.
"""
from __future__ import annotations

import gzip
import json
import pathlib

import pytest

from tools.omr.staged import export
from tools.omr.staged.record import Q

HERE = pathlib.Path(__file__).parent
FLAG = export.FILLED_KEY_ONLY_KEY_BLUE_ENV
CLEF_FLAG = export.FILLED_CLEF_ONLY_CLEF_BLUE_ENV


def _load(name):
    d = json.load(gzip.open(HERE / name, "rt"))
    subs = d.pop("subs")
    return export.Record({"record": d}), subs


@pytest.fixture(scope="module")
def p7():
    return _load("data_key_filled_2_628_p7.json.gz")


def test_flag_is_a_deny_list(monkeypatch):
    monkeypatch.delenv(FLAG, raising=False)
    assert export.filled_key_only_key_blue_enabled()          # unset = ON
    for v in ("0", "off", "false", "no", " OFF ", "False"):
        monkeypatch.setenv(FLAG, v)
        assert not export.filled_key_only_key_blue_enabled()
    for v in ("", "1", "true", "yes", "on", "ON"):
        monkeypatch.setenv(FLAG, v)
        assert export.filled_key_only_key_blue_enabled()


def test_plain_note_under_a_filled_key_unset_is_plain_zero_is_blue(p7, monkeypatch):
    rec, s = p7
    monkeypatch.setenv(FLAG, "0")
    g = export.guess_of(rec, s["plain"])
    assert g and g["rule"] == "fill_part_key"          # switch "0": the old behaviour, unchanged
    assert export._guess_fields(rec, s["plain"])["guess"]["rule"] == "fill_part_key"
    monkeypatch.delenv(FLAG, raising=False)
    assert export.guess_of(rec, s["plain"]) is None    # unset = ON
    assert export._guess_fields(rec, s["plain"]) == {}
    monkeypatch.setenv(FLAG, "1")
    assert export.guess_of(rec, s["plain"]) is None


def test_the_filled_key_itself_is_flagged(p7, monkeypatch):
    rec, s = p7
    monkeypatch.setenv(FLAG, "0")
    assert not export.key_filled(rec, s["staff_filled"])        # "0": the filled key is written unmarked
    monkeypatch.delenv(FLAG, raising=False)
    assert export.key_filled(rec, s["staff_filled"])            # unset = ON: the key carries the guess (blue `<key>` and "key" over the line's first bar)


def test_a_key_that_was_read_is_not_flagged_and_its_notes_are_untouched(p7, monkeypatch):
    rec, s = p7
    monkeypatch.setenv(FLAG, "0")
    off = (export._guess_fields(rec, s["read_guess"]), export._guess_fields(rec, s["read_plain"]))
    monkeypatch.setenv(FLAG, "1")
    assert not export.key_filled(rec, s["staff_read"])
    assert (export._guess_fields(rec, s["read_guess"]), export._guess_fields(rec, s["read_plain"])) == off
    assert off[1] == {} and off[0]["guess"]["rule"].startswith("its ink and its box disagree")


def test_a_note_with_a_doubt_of_its_own_stays_blue_for_it(p7, monkeypatch):
    rec, s = p7
    monkeypatch.setenv(FLAG, "1")
    far = export._guess_fields(rec, s["far"])["guess"]
    assert far["rule"] == "far_head_ledger_unread"        # only the filled-key reason is lifted
    assert "fill_part_key" not in [far["rule"]] + [a["rule"] for a in far.get("also", [])]
    monkeypatch.setenv(FLAG, "0")
    off = export._guess_fields(rec, s["far"])["guess"]
    assert off["rule"] == "fill_part_key" and [a["rule"] for a in off["also"]] == ["far_head_ledger_unread"]


def test_only_the_filled_key_decider_is_lifted(p7, monkeypatch):
    rec, s = p7
    monkeypatch.setenv(FLAG, "1")
    assert export.FILLED_KEY_INFER_DECIDER == "infer:fill_part_key"
    kv = rec.verdict(Q.KEY_SIGNATURE, s["staff_filled"])
    assert kv["decider"] == export.FILLED_KEY_INFER_DECIDER and kv["outcome"] == "decided"
    # a key verdict of ANY OTHER decider (here the READ key's own) is never lifted, whatever its reason word
    kr = rec.verdict(Q.KEY_SIGNATURE, s["staff_read"])
    assert kr["decider"] != export.FILLED_KEY_INFER_DECIDER


@pytest.mark.parametrize("key_on", [False, True])
@pytest.mark.parametrize("clef_on", [False, True])
def test_round_one_clef_controls_hold_with_both_switches(monkeypatch, key_on, clef_on):
    """The filled-CLEF controls of round 1 (real rows) give the same answers whatever the key switch says."""
    d = json.load(gzip.open(HERE / "data_clef_filled_2_628_p7.json.gz", "rt"))
    s = d.pop("subs")
    rec = export.Record({"record": d})
    monkeypatch.setenv(FLAG, "1" if key_on else "0")
    monkeypatch.setenv(CLEF_FLAG, "1" if clef_on else "0")
    g = export.guess_of(rec, s["plain"])
    assert (g is None) if clef_on else (g and g["rule"] == "fill_clef_gap")
    far = export._guess_fields(rec, s["far"])["guess"]
    assert far["rule"] == ("far_head_ledger_unread" if clef_on else "fill_clef_gap")
