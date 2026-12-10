"""ROADMAP 2.412 -- every step that writes a note keeps every guess on it (flag `OMR_GUESSES_KEPT_AT_EVERY_WRITE`, default ON). STAGED EXPORT.

Wiring tests of `export._add_guess` and of the guards that call it. The control on real marks is the page read (Litolff 13, Brahms 18,
flag off vs on), not a drawing: see the ROADMAP 2.412 row.
"""
from __future__ import annotations

from tools.omr.staged import export, export_unison

FLAG = export.KEEP_GUESSES_ENV


def _g(rule, quantity="duration"):
    return {"stage": "EXPORT", "rule": rule, "quantity": quantity, "candidates": [{"value": "a"}, {"value": "b"}], "chosen": {"value": "a"}}


def test_default_on_and_deny_list(monkeypatch):
    monkeypatch.delenv(FLAG, raising=False)
    assert export.guesses_kept_at_every_write_enabled()
    for v in ("0", "", "false", "no", "off"):
        monkeypatch.setenv(FLAG, v)
        assert not export.guesses_kept_at_every_write_enabled()
    monkeypatch.setenv(FLAG, "1")
    assert export.guesses_kept_at_every_write_enabled()


def test_a_note_with_no_guess_takes_the_guess_flag_or_not(monkeypatch):
    for v in ("0", "1"):
        monkeypatch.setenv(FLAG, v)
        d = {}
        assert export._add_guess(d, _g("new"), "t")
        assert d["guess"]["rule"] == "new" and "also" not in d["guess"]


def test_off_a_later_guess_is_hidden_as_always_and_counted(monkeypatch):
    monkeypatch.setenv(FLAG, "0")
    export.GUARD_HITS.clear()
    d = {"guess": _g("first")}
    assert not export._add_guess(d, _g("late"), "t")
    assert d["guess"]["rule"] == "first" and "also" not in d["guess"]
    assert export.GUARD_HITS["t"] == 1                        # the OFF arm says how many notes the guard touches


def test_off_replace_overwrites_as_the_old_assignment_did(monkeypatch):
    monkeypatch.setenv(FLAG, "0")
    d = {"guess": _g("first")}
    export._add_guess(d, _g("second"), "t", replace=True)
    assert d["guess"]["rule"] == "second"


def test_on_both_guesses_survive_first_stays_the_rule(monkeypatch):
    monkeypatch.setenv(FLAG, "1")
    shared = _g("first")
    a, b = {"guess": shared}, {"guess": shared}
    export._add_guess(a, _g("late", "pitch"), "t")
    assert a["guess"]["rule"] == "first" and [x["rule"] for x in a["guess"]["also"]] == ["late"]
    assert "also" not in b["guess"]                            # the dict another note shares is never changed
    export._add_guess(a, _g("late"), "t")                       # never twice for one rule
    assert len(a["guess"]["also"]) == 1


def test_on_a_duration_guess_found_later_keeps_the_length_uncertain(monkeypatch):
    first = _g("pitch_rule", "pitch")
    first["also"] = [_g("len_rule", export.Q.DURATION)]
    ev = {"kind": "note", "noteheads": [{"guess": first}]}
    monkeypatch.setenv(FLAG, "0")
    assert export._event_duration_certain(ev)                  # the old reading: certain (the hidden doubt)
    monkeypatch.setenv(FLAG, "1")
    assert not export._event_duration_certain(ev)


def test_on_a_read_note_stays_read(monkeypatch):
    monkeypatch.setenv(FLAG, "1")
    ev = {"kind": "note", "noteheads": [{}]}
    assert export._event_duration_certain(ev)


def test_unison_voice_doubt_rides_beside_the_colour_it_keeps(monkeypatch):
    class Cell:
        detections = [{"category": "notehead", "guess": _g("first")}]
    monkeypatch.setenv(FLAG, "1")
    stats = {}
    export_unison._guess_voices(Cell, stats)
    g = Cell.detections[0]["guess"]
    assert g["rule"] == "first" and [x["rule"] for x in g["also"]] == [export_unison.VOICE_GUESSED]
    assert stats["unison_voice_guess_in_a_coloured_note"] == 1
