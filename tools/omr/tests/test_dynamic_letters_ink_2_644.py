"""ROADMAP 2.644 -- a dynamic is spelled from the letters its own ink shows (STAGED; switch OMR_DYNAMIC_SPELLED_FROM_ITS_LETTERS_INK, built OFF, now default ON).

Every control is cut from a REAL page (`data_dynamic_letters_ink_2_644.npz`, built by the lane's `build_fixture.py`): the grey crop around a
real dynamic, its detector letter boxes (where to look), its staff lines, the read words beside it and the page's own clear-letter heights.
Each never is run where it must fail: with the never removed, the control's answer changes."""
from __future__ import annotations

import json
import os
from types import SimpleNamespace

import numpy as np
import pytest

from tools.omr.staged import dynamic_letters_ink as DI

DATA = os.path.join(os.path.dirname(__file__), "data_dynamic_letters_ink_2_644.npz")


@pytest.fixture(scope="module")
def cases():
    z = np.load(DATA)
    meta = {m["name"]: m for m in json.loads(str(z["meta"]))}
    return {k: (z[k], meta[k]) for k in meta}


def _read(case):
    gray, m = case
    ink = gray < DI.INK_BELOW
    rd = DI.read_dynamic_ink(ink, m["run"], m["lines"], m["th"], m["refs"], m["words"])
    return rd, DI.ink_spelling(m["written"], rd, m["run"], m["words"])


def test_switch_truth_table(monkeypatch):
    """LANDED ON 2026-12-25: deny-list. Unset, empty, 1, on are ON; 0, off, false, no are OFF."""
    monkeypatch.delenv(DI.SWITCH, raising=False)
    assert DI.enabled() is True
    for v in ("", "1", "on", "true", "yes", "ON"):
        monkeypatch.setenv(DI.SWITCH, v)
        assert DI.enabled() is True, v
    for v in ("0", "off", "false", "no", "OFF"):
        monkeypatch.setenv(DI.SWITCH, v)
        assert DI.enabled() is False, v


def test_a_real_sf_is_read(cases):
    """Litolff p9 Oboe bar 285: his sf; the s was never boxed (one f box), so the boxes spell f. The ink shows the s."""
    rd, (spelled, moved) = _read(cases["sf_read"])
    assert rd["s_seen"] is True and rd["n_f"] == 1
    assert spelled == "sf" and moved


def test_a_real_barline_beside_an_f_is_refused(cases, monkeypatch):
    """Brahms p4 Violin bar 63 ('piu f', his answer right): a barline and stems stand beside the f. Never a stroke running past the
    letter's height -- with that never removed the barline counts as a second f."""
    rd, (spelled, _m) = _read(cases["barline_and_word"])
    assert rd["n_f"] == 1 and spelled == "f"
    monkeypatch.setattr(DI, "THROUGH_SPACES", 99.0)
    rd2, _ = _read(cases["barline_and_word"])
    assert rd2["n_f"] == 2


def test_a_read_words_ink_is_never_an_s(cases, monkeypatch):
    """The same f: the read word 'piu' stands left of it. Never ink inside a word the word reader read -- with the word's ink left in, its
    letters read as an s."""
    rd, _ = _read(cases["barline_and_word"])
    assert rd["s_seen"] is False
    # the run-on never (the u of piu) guards this f too; turned off, the word cut alone still refuses ...
    monkeypatch.setattr(DI, "S_WORD_SPACE_SPACES", 0.0)
    assert _read(cases["barline_and_word"])[0]["s_seen"] is False
    # ... and with the word cut removed as well, the word's letters read as an s
    monkeypatch.setattr(DI, "_cut_words", lambda *a, **k: 0)
    rd2, _ = _read(cases["barline_and_word"])
    assert rd2["s_seen"] is True


def test_f_legato_is_not_counted_twice(cases, monkeypatch):
    """Brahms p0 'f legato': the l of legato is boxed as a p beside the f. The word's ink is cut out before the letters are counted --
    with the cut removed the l is a second f stroke."""
    rd, (spelled, moved) = _read(cases["f_legato"])
    assert rd["n_f"] == 1 and not moved
    monkeypatch.setattr(DI, "_cut_words", lambda *a, **k: 0)
    rd2, _ = _read(cases["f_legato"])
    assert rd2["n_f"] == 2


def test_a_real_mf_is_not_given_an_s(cases, monkeypatch):
    """Brahms p1 Bassoon bar 17: his mf. Never an s where an m is boxed in the dynamic -- with that never removed the m's ink reads as
    an s."""
    rd, (spelled, moved) = _read(cases["mf_no_s"])
    assert rd["s_seen"] is False and spelled == "mf" and not moved
    monkeypatch.setattr(DI, "S_NEVER_LETTERS", ())
    rd2, _ = _read(cases["mf_no_s"])
    assert rd2["s_seen"] is True


def test_a_letter_boxed_three_times_is_two_where_the_ink_shows_two(cases):
    """Litolff p3 Flute bar 94: his ff, written fff (an f boxed twice)."""
    rd, (spelled, moved) = _read(cases["duplicate"])
    assert rd["n_f"] == 2 and spelled == "ff" and moved == ["duplicate_f"]


def test_a_dropped_twin_is_kept(cases):
    """Brahms p4 Viola bar 69: his ff, written f (a twin box dropped); the ink shows two strokes."""
    rd, (spelled, moved) = _read(cases["twin"])
    assert rd["n_f"] == 2 and spelled == "ff" and moved == ["twin_f"]


def test_novello_ff_on_the_third_publisher(cases):
    """Novello p8 staff 16: a printed ff written f."""
    rd, (spelled, _m) = _read(cases["novello_ff"])
    assert spelled == "ff"


def test_novello_pp_is_never_turned_into_ff(cases, monkeypatch):
    """Novello p5: a printed pp whose boxes say fffpp (the p boxed as f) and whose ink may show two f-like strokes. A tripled letter is
    reduced only where the written spelling already holds that letter -- without that, pp is rewritten."""
    gray, m = cases["novello_pp"]
    rd = DI.read_dynamic_ink(gray < DI.INK_BELOW, m["run"], m["lines"], m["th"], m["refs"], m["words"])
    rd = dict(rd, n_f=2)             # the worst case the round-3 probe met: the ink count says 2 f
    assert DI.ink_spelling("pp", rd, m["run"], m["words"])[0] == "pp"
    monkeypatch.setattr(DI, "DUPLICATE_NEEDS_THE_LETTER", False)
    assert DI.ink_spelling("pp", rd, m["run"], m["words"])[0] != "pp"


def test_never_reduced_to_one_and_silent_ink_changes_nothing():
    run = [{"letter": "f", "bbox": [0, 0, 10, 10]}] * 3
    assert DI.ink_spelling("fff", {"n_f": 1}, run, [])[0] == "fff"
    assert DI.ink_spelling("fff", {"n_f": None}, run, [])[0] == "fff"
    assert DI.ink_spelling("f", {"n_f": 1, "s_seen": None}, run[:1], [])[0] == "f"


def test_the_guess_carries_both_candidates_and_only_its_own_run():
    row = SimpleNamespace(id="obs:1", detail={"letters": ["glyph/1/0/0/1/0", "glyph/1/0/0/1/1", "glyph/1/0/0/1/2"],
                                             "letter_boxes": [{"key": "glyph/1/0/0/1/%d" % i, "letter": "f", "bbox": [0, 0, 10, 10]}
                                                              for i in range(3)],
                                             "reading": {"n_f": 2}, "word_boxes_near": []})
    word = {"text": "fff", "spelled": True, "letters": ["a", "b", "c"]}
    key_of = {"a": "glyph/1/0/0/1/0", "b": "glyph/1/0/0/1/1", "c": "glyph/1/0/0/1/2"}
    g = DI.ink_guess_for_word([row], word, key_of, [])
    assert g["chosen"]["value"] == "ff" and [c["value"] for c in g["candidates"]] == ["ff", "fff"]
    assert g["rule"] == DI.GUESS_RULE
    # a run that also holds a letter of another word of the bar is not this word's: silent
    assert DI.ink_guess_for_word([row], word, key_of, ["glyph/1/0/0/1/2"]) is None
    # the ink agreeing with the boxes: nothing
    assert DI.ink_guess_for_word([row], dict(word, text="ff"), key_of, []) is None


def test_a_letter_boxed_under_two_staves_is_one_ink():
    """A letter between two staves is boxed under each staff's cell (two runs, one box each); the word joins both boxes. The word is
    matched to the runs by the boxes' own places on the page, never by which staff filed them; two runs reading one ink must agree."""
    def row(i, key, s_seen):
        return SimpleNamespace(id=i, detail={"letters": [key], "letter_boxes": [{"key": key, "letter": "f", "bbox": [100, 100, 160, 170]}],
                                             "reading": {"n_f": 1, "s_seen": s_seen}, "word_boxes_near": []})
    a, b = "glyph/4/1/1/4/14", "glyph/4/1/2/4/23"
    word = {"text": "f", "spelled": True, "letters": ["x", "y"]}
    key_of = {"x": a, "y": b}
    g = DI.ink_guess_for_word([row("o1", a, True), row("o2", b, True)], word, key_of, [])
    assert g is not None and g["chosen"]["value"] == "sf"
    # the two readings of one ink disagree: silent, today's answer stands
    assert DI.ink_guess_for_word([row("o1", a, True), row("o2", b, False)], word, key_of, []) is None
    # boxes that are not the same ink (no overlap) never join
    far = SimpleNamespace(id="o3", detail={"letters": [b], "letter_boxes": [{"key": b, "letter": "f", "bbox": [400, 100, 460, 170]}],
                                           "reading": {"n_f": 1, "s_seen": True}, "word_boxes_near": []})
    assert DI.ink_guess_for_word([row("o1", a, True), far], word, key_of, []) is None


def test_the_u_of_piu_is_never_an_s(cases, monkeypatch):
    """Brahms p4 Cello bar 63: his "piu f". The u stands beside the f, three curves high; the letters p-i-u run into it with only letter
    spacing, no word space of blank paper left of it -- so it is the word's ink. With the never removed the u reads as an s."""
    rd, (spelled, moved) = _read(cases["piu_f"])
    assert "run_on_from_another_word" in rd["s_nevers"] and rd["s_seen"] is False and not moved
    assert rd["s_blank_left_spaces"] < DI.S_WORD_SPACE_SPACES
    monkeypatch.setattr(DI, "S_WORD_SPACE_SPACES", 0.0)
    rd2, (spelled2, _m) = _read(cases["piu_f"])
    assert rd2["s_seen"] is True and spelled2 == "sf"


def test_the_c_of_cresc_is_never_an_s(cases, monkeypatch):
    """Litolff full-size p1: the print reads "cresc. f" (our look; the carried truth names no dynamic here). The c. runs into the f's
    s-place with no word space; the word reader's box does not reach it and no letter is boxed, so only the ink can refuse it."""
    rd, (spelled, moved) = _read(cases["cresc_f"])
    assert "run_on_from_another_word" in rd["s_nevers"] and spelled == "f" and not moved
    monkeypatch.setattr(DI, "S_WORD_SPACE_SPACES", 0.0)
    assert _read(cases["cresc_f"])[1][0] == "sf"


def test_an_sf_after_another_dynamic_is_still_read(cases, monkeypatch):
    """Litolff p2 Horns bar 61: his sf, written f; another sf stands a note before it. Blank paper of a word space stands between, so the
    s is this dynamic's -- a word-space test asking for more would refuse it."""
    rd, (spelled, moved) = _read(cases["sf_after_a_dynamic"])
    assert rd["s_blank_left_spaces"] >= DI.S_WORD_SPACE_SPACES and spelled == "sf"
    monkeypatch.setattr(DI, "S_WORD_SPACE_SPACES", 99.0)
    rd2, (spelled2, _m) = _read(cases["sf_after_a_dynamic"])
    assert spelled2 == "f"
