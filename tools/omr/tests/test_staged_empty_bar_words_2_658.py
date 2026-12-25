"""ROADMAP 2.658 -- a guessed or unread word in a bar with NO notes is written as the word, not as code text.

STAGED EXPORT `_marked_empty_measure` used to hand the cell's directions unchanged to LEGACY `_mxl_empty_measure`, whose `_mxl_direction` writes every
kind but `words` as `<other-dynamics>` holding the RAW payload: the staged kinds `marking`, `dynamics_guess`, `words_guess`, `words_unread` came out as
an internal payload. Built from REAL cases: `fixtures/empty_bar_words_2_658.json.gz` holds the four directions lists that reached the function on the
Novello saved read (imslp405841), cut from the function's own arguments. The one kind with no instance there, `words_unread`, is shaped from the
`words_guess` text and says so. The byte-identical proof on four truth reads is the lane's page reads, not this file."""
import collections
import gzip
import json
import pathlib
import xml.etree.ElementTree as ET

import pytest

from tools.omr import export as LEG
from tools.omr.staged import export as E

FIX = pathlib.Path(__file__).parent / "fixtures" / "empty_bar_words_2_658.json.gz"


@pytest.fixture(scope="module")
def bars():
    with gzip.open(FIX, "rt") as fh:
        doc = json.load(fh)
    return doc["bars"]


def _write(bar, directions=None):
    counters = collections.Counter()
    d = [tuple(x) for x in (bar["directions"] if directions is None else directions)]
    before = list(d)
    lines = E._marked_empty_measure(bar["reason"], bar["time_sig"], bar["divisions"], d, bar["indent"], counters=counters)
    assert d == before                       # the cell's own list is never touched
    return "\n".join(lines), counters, lines


def _by_kind(bars, kind):
    return [b for b in bars if any(k == kind for _x, k, _t in b["directions"])]


def _parses(xml_lines):
    ET.fromstring("<measure>" + "\n".join(xml_lines) + "</measure>")


def test_the_real_bars_are_the_four_kinds_that_broke(bars):
    kinds = sorted(k for b in bars for _x, k, _t in b["directions"] if k not in ("dynamics", "words"))
    assert kinds == ["dynamics_guess", "marking", "marking", "words_guess"]


def test_no_internal_payload_is_written_as_the_text_of_a_dynamic(bars):
    for b in bars:
        xml, _c, lines = _write(b)
        assert "<other-dynamics>{" not in xml
        assert "&quot;guess&quot;" not in xml and "&quot;word_first&quot;" not in xml
        _parses(lines)


def test_a_guessed_word_is_blue_and_carries_its_candidates(bars):
    (b,) = _by_kind(bars, "words_guess")
    xml, _c, _l = _write(b)
    assert '<words color="#1F6FEB">scena / scene</words>' in xml
    assert "reengrave:guessed" in xml and '"value":"scena"' in xml and '"value":"scene"' in xml
    assert "<dynamics><ff/></dynamics>" in xml          # the plain dynamic of the same bar stays plain


def test_a_guessed_dynamic_is_blue_with_its_candidates(bars):
    (b,) = _by_kind(bars, "dynamics_guess")
    xml, _c, _l = _write(b)
    assert f'<words color="{E.GUESS_COLOR}">dyn.</words>' in xml
    assert "reengrave:guessed" in xml and '"value":"mf"' in xml and '"value":"mp"' in xml


def test_a_word_with_its_dynamic_is_written_as_both(bars):
    legato, dim = sorted(_by_kind(bars, "marking"), key=lambda b: json.loads(b["directions"][0][2])["word"])[::-1]
    for b, word in ((legato, "legato"), (dim, "dim.")):
        xml, _c, _l = _write(b)
        assert f"<words>{word}</words>" in xml and "<dynamics><pp/></dynamics>" in xml
        assert xml.index("<pp/>") < xml.index(f"<words>{word}</words>")     # `word_first` false: the dynamic is printed first


def test_an_unread_word_is_red(bars):
    # no real instance on the Novello read: shaped from the real guessed word's own text
    b = dict(_by_kind(bars, "words_guess")[0])
    b["directions"] = [[10.0, "words_unread", "unread text"]]
    xml, _c, lines = _write(b)
    assert f'<words color="{E.UNREAD_BAR_MARK_COLOR}">unread text</words>' in xml
    _parses(lines)


def test_the_marks_stand_before_the_forward_and_the_bar_keeps_its_length(bars):
    for b in bars:
        _xml, _c, lines = _write(b)
        plain = E._marked_empty_measure(b["reason"], b["time_sig"], b["divisions"], None, b["indent"], counters=collections.Counter())
        fwd = [i for i, ln in enumerate(lines) if "<forward>" in ln]
        assert len(fwd) == 1
        before = "\n".join(lines[:fwd[0]])
        assert ("reengrave:guessed" not in "\n".join(lines[fwd[0]:]))           # the cell's marks all precede the placeholder
        assert any(w in before for w in ("<words", "<dynamics"))
        assert [ln for ln in lines if "<duration>" in ln] == [ln for ln in plain if "<duration>" in ln]   # the bar's length is unchanged
        assert lines[-3:] == plain[-3:]                                    # the placeholder and the red marker are LEGACY-sized as before


def test_plain_dynamics_and_words_are_written_exactly_as_before(bars):
    b = _by_kind(bars, "words_guess")[0]
    only = [[5.0, "dynamics", "ff"], [9.0, "words", "cresc."], [2.0, "dynamics", "sfz"]]
    _xml, _c, lines = _write(b, only)
    old = LEG._mxl_empty_measure(b["time_sig"], b["divisions"], [tuple(x) for x in only], b["indent"])
    beats = LEG._mxl_measure_rest(b["time_sig"])[0]
    expect = old[:-1] + E._gap_xml(int(round(beats * b["divisions"])), 1, b["indent"], E.UNREAD_BAR_MARK_WORDS.get(b["reason"], b["reason"]))
    assert lines == expect


def test_the_counters_count_what_they_counted(bars):
    for b in bars:
        _xml, c, _l = _write(b)
        assert dict(c) == {"unread_bar_marks_written": 1}        # the red bar marker is counted apart, never as a direction
        assert "direction_words" not in c and "dynamics" not in c
