"""ROADMAP 2.644 -- a dynamic is spelled from the letters its own ink shows (STAGED; switch OMR_DYNAMIC_SPELLED_FROM_ITS_LETTERS_INK, built OFF).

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


def test_switch_is_built_off(monkeypatch):
    monkeypatch.delenv(DI.SWITCH, raising=False)
    assert DI.enabled() is False
    monkeypatch.setenv(DI.SWITCH, "1")
    assert DI.enabled() is True
    monkeypatch.setenv(DI.SWITCH, "0")
    assert DI.enabled() is False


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
                                             "letter_boxes": [{"letter": "f", "bbox": [0, 0, 10, 10]}] * 3,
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
