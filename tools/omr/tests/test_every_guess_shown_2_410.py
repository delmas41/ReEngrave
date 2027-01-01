"""ROADMAP 2.410 -- a written note shows EVERY guess on it, not only the first (flag `OMR_EVERY_GUESS_SHOWN`, default ON). STAGED EXPORT.

The readers are pure functions of the record; this file tests the WIRING of `export._guess_fields` (first guess keeps winning, the rest ride
on `guess["also"]`, a note with no guess gets no field, a READ note is never blue). The control on real marks is the page read (Litolff 13,
Brahms 18, flag off vs on), not a drawing: see the ROADMAP 2.410 row.
"""
from __future__ import annotations

import pytest

from tools.omr.staged import export

FLAG = export.EVERY_GUESS_ENV
_NAMES = ("guess_of", "claim_guess_of", "one_ink_guess_of", "head_ink_guess_of", "far_unread_guess_of", "stacked_upper_guess_of", "unread_carry_guess_of", "no_stem_guess_of",
          "far_chord_walk_guess_of",   # 2.685's reader (ON since landing run 11, 2026-12-27), in `_guess_fields`' own order: stubbed the same way
          "same_print_guess_of",   # 2.752's reader (built OFF; files nothing unset): stubbed the same way
          "arc_follows_guess_of",   # 2.593 r7's reader (ON since 2026-12-19): stubbed like the others, so the stub record is never read
          "another_part_sign_guess_of",   # 2.762's reader (ON since 2027-01-01; reads the record): stubbed the same way
          "other_staff_sign_guess_of", "signed_spelling_guess_of", "sign_two_readings_guess_of",   # 2.669 rules 1-2 and 2.690 rule 1 readers (built OFF; file nothing unset): stubbed the same way
          "sign_at_notes_height_guess_of",   # 2.751's reader (built OFF; files nothing unset): stubbed the same way
          "sign_by_its_ink_guess_of",   # 2.638's reader (built OFF; files nothing unset): stubbed the same way
          "sign_before_note_guess_of")  # 2.653's reader (built OFF; files nothing unset): stubbed the same way


def _g(rule, quantity="duration"):
    return {"stage": "ADJUDICATE", "rule": rule, "quantity": quantity, "candidates": [{"value": "a"}, {"value": "b"}], "chosen": {"value": "a"}}


def _patch(monkeypatch, answers):
    for n in _NAMES:
        monkeypatch.setattr(export, n, lambda rec, sub, _n=n: answers.get(_n))
    monkeypatch.setattr(export, "_doubts_another_part_answers", lambda rec, sub: ())   # 2.762 reads the record; these are stubs, rec is None


def test_unset_is_on_and_zero_is_off(monkeypatch):
    _patch(monkeypatch, {"head_ink_guess_of": _g("h"), "no_stem_guess_of": _g("n")})
    monkeypatch.delenv(FLAG, raising=False)
    assert export.every_guess_shown_enabled()
    for v in ("0", "", "false", "no", "off"):
        monkeypatch.setenv(FLAG, v)
        assert not export.every_guess_shown_enabled()


def test_off_first_guess_wins_and_nothing_else(monkeypatch):
    monkeypatch.setenv(FLAG, "0")
    _patch(monkeypatch, {"head_ink_guess_of": _g("h"), "no_stem_guess_of": _g("n")})
    f = export._guess_fields(None, "x")
    assert f["guess"]["rule"] == "h" and "also" not in f["guess"]


def test_on_every_guess_is_carried_first_unchanged(monkeypatch):
    monkeypatch.setenv(FLAG, "1")
    _patch(monkeypatch, {"head_ink_guess_of": _g("h"), "far_unread_guess_of": _g("f", "pitch"), "no_stem_guess_of": _g("n")})
    f = export._guess_fields(None, "x")
    assert f["guess"]["rule"] == "h"
    assert [a["rule"] for a in f["guess"]["also"]] == ["f", "n"]
    assert f["guess"]["also"][0]["quantity"] == "pitch" and len(f["guess"]["also"][0]["candidates"]) == 2


def test_on_one_guess_has_no_also_and_none_has_no_field(monkeypatch):
    monkeypatch.setenv(FLAG, "1")
    _patch(monkeypatch, {"no_stem_guess_of": _g("n")})
    assert "also" not in export._guess_fields(None, "x")["guess"]
    _patch(monkeypatch, {})
    assert export._guess_fields(None, "x") == {}          # a READ note is never made blue


def test_on_off_same_first_guess_for_every_combination(monkeypatch):
    import itertools
    for k in range(1, 4):
        for combo in itertools.combinations(_NAMES, k):
            ans = {n: _g(n) for n in combo}
            _patch(monkeypatch, ans)
            monkeypatch.setenv(FLAG, "0")
            off = export._guess_fields(None, "x")["guess"]
            monkeypatch.setenv(FLAG, "1")
            on = export._guess_fields(None, "x")["guess"]
            assert {k2: v for k2, v in on.items() if k2 != "also"} == off
            assert [a["rule"] for a in on.get("also", [])] == [n for n in _NAMES if n in combo][1:]


def test_counted_once_per_note_every_rule_by_rule(monkeypatch):
    import collections
    c = collections.Counter()
    g = _g("h")
    g["also"] = [_g("n")]
    export._count_guess(c, g, False)
    assert c["guessed_notes"] == 1 and c["guessed_by_rule:h"] == 1 and c["guessed_by_rule:n"] == 1


def test_xml_carries_every_candidate_set_in_one_blue_mark():
    g = _g("h")
    g["also"] = [_g("n", "pitch")]
    xml = export.mark_guessed_note_xml("  <note>\n    <pitch/>\n  </note>", g)
    assert xml.count('color="%s"' % export.GUESS_COLOR) == 1
    assert '"also":[' in xml and "n" in xml


def test_retag_reaches_the_second_guess():
    g = {"candidates": [{"value": "C4"}], "chosen": {"value": "C4"}, "also": [{"candidates": [{"value": "C4"}], "chosen": {"value": "C4"}}]}
    export._retag_guess_pitch(g, "C4", "C#4")
    assert g["also"][0]["chosen"]["value"] == "C#4" and g["candidates"][0]["value"] == "C#4"
