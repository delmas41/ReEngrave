"""ROADMAP 2.648 (STAGED EXPORT, `lilypond.py`; switch `OMR_LILYPOND_KEY_ONLY_AS_READ`, LANDED ON 2026-12-24): the PDF shows a key only as the record read it.

CAUSE: `_staff_block` wrote `\\key {bar.key or {}} \\major` -- C major, plain -- where the key reader abstained and nothing filled it (Novello Horn 1
at its first bar, Horn 2 and Trumpet at bar 8), and never read `run.key_from_bar`, so a key change printed inside a line (2.380) was missing from
the PDF though the MusicXML writes it or marks it red "key?".

The rule: a staff whose key nobody read has no signature and a red "key?"; a change read at a bar is written at that bar; an unread one is marked
red on every bar after it; a guessed one is written and marked blue. A clef change inside a bar, where the key is left out, is CORRECT and carries no mark.
NEVER C major for a key nobody read; never a key change the record does not hold.
"""
import re

import pytest

from tools.omr.staged import export as SX
from tools.omr.staged import lilypond as LY
from tools.omr.staged.record import Q
from tools.omr.tests.test_staged_export import QUARTER, _log_json, _obs, _one_staff_page, _vrd

ON = "OMR_LILYPOND_KEY_ONLY_AS_READ"
RED_KEY = '\\with-color #red "key?"'


def _page(fifths="absent", n_measures=1, change=None):
    page = _one_staff_page(notes=[("C4", QUARTER)], n_measures=n_measures)
    v = page["record"]["verdicts"]
    if fifths != "absent":
        v.append(_vrd(950, "staff/0/0/0", Q.KEY_SIGNATURE, fifths))
    if change is not None:
        v.append(_vrd(951, "system/0/0", Q.KEY_CHANGE, {"changes": [change]}))
    return page


def _change(cell, state, fifths=None):
    st = {"state": state}
    if fifths is not None:
        st["fifths"] = fifths
    return {"cell": cell, "x": 10.0, "staves": {"0": st}}


def _ly(page, monkeypatch, on):
    monkeypatch.setenv(ON, "1" if on else "0")
    return LY.to_lilypond(page)[0]


def test_switch_is_on_unless_an_off_word(monkeypatch):
    monkeypatch.delenv(ON, raising=False)
    assert LY.key_only_as_read_enabled() is True
    for w in ("", "1", "true", "yes", "on"):
        monkeypatch.setenv(ON, w)
        assert LY.key_only_as_read_enabled() is True
    for w in ("0", "false", "no", "off", " OFF "):
        monkeypatch.setenv(ON, w)
        assert LY.key_only_as_read_enabled() is False


def test_key_never_read_is_marked_red_and_no_key_is_written(monkeypatch):
    off = _ly(_page(), monkeypatch, False)
    on = _ly(_page(), monkeypatch, True)
    assert "\\key c \\major" in off and RED_KEY not in off            # the fault, as main writes it
    assert "\\key" not in on                                            # never C major for a key nobody read
    assert on.count(RED_KEY) == 1


def test_key_read_is_byte_identical_both_arms(monkeypatch):
    for f in (0, -3, 2):
        assert _ly(_page(f), monkeypatch, False) == _ly(_page(f), monkeypatch, True)
    assert "\\key ees \\major" in _ly(_page(-3), monkeypatch, True)


def test_change_read_is_written_at_its_bar(monkeypatch):
    page = _page(-3, n_measures=3, change=_change(2, "read", 0))
    off, on = _ly(page, monkeypatch, False), _ly(_page(-3, n_measures=3, change=_change(2, "read", 0)), monkeypatch, True)
    assert off.count("\\key") == 1                                       # the PDF ignored it on main
    assert on.count("\\key") == 2 and on.index("\\key ees") < on.index("\\key c \\major")
    assert RED_KEY not in on


def test_change_unread_is_red_on_every_bar_after_and_drops_the_old_signs(monkeypatch):
    on = _ly(_page(-3, n_measures=4, change=_change(1, "unread")), monkeypatch, True)
    assert "printKeyCancellation = ##f" in on                           # no cancelling naturals claimed in its place
    assert on.count(RED_KEY) == 3                                       # bars 1, 2, 3 -- as the MusicXML marks them
    assert on.index("\\key ees") < on.index(RED_KEY)


def test_change_guessed_is_written_and_marked_blue_once(monkeypatch):
    on = _ly(_page(-3, n_measures=3, change=_change(1, "guessed", 2)), monkeypatch, True)
    assert "\\key d \\major" in on and '\\with-color #guessedColor "key"' in on
    assert "guessedColor = " in on                                      # the colour is defined where it is used
    assert on.count('#guessedColor "key"') == 1 and RED_KEY not in on


def test_unread_header_then_a_read_change(monkeypatch):
    on = _ly(_page(n_measures=3, change=_change(2, "read", -1)), monkeypatch, True)
    assert on.count(RED_KEY) == 1 and "\\key f \\major" in on and "\\key c" not in on


def test_clef_change_inside_a_bar_gets_no_key_mark(monkeypatch):
    """The keyless attribute block of a clef change inside a bar is correct (the probe counted 22 Litolff, 48 Brahms): nothing is added there."""
    for f in (-3, 2):
        a = _ly(_page(f), monkeypatch, False)
        b = _ly(_page(f), monkeypatch, True)
        assert a == b and RED_KEY not in b


def test_control_the_check_can_fail(monkeypatch):
    """The unread arm must differ from the read arm; a writer that wrote C major plain would pass `\\key` absent only by luck."""
    assert _ly(_page(), monkeypatch, True) != _ly(_page(0), monkeypatch, True)


def test_a_key_filled_in_by_infer_stays_blue_with_the_switch_on(monkeypatch):
    """A header key INFER filled in (2.628 r2) is written blue; the switch must not turn it plain (found on the Novello page: the first read dropped
    five blue `\\key` overrides). The page's own key verdict is `decided` by `FILLED_KEY_INFER_DECIDER`."""
    monkeypatch.setenv("OMR_FILLED_KEY_ONLY_KEY_BLUE", "1")
    def page():
        p = _page(-3)
        for v in p["record"]["verdicts"]:
            if v["quantity"] == Q.KEY_SIGNATURE:
                v["decider"] = SX.FILLED_KEY_INFER_DECIDER
        return p
    off, on = _ly(page(), monkeypatch, False), _ly(page(), monkeypatch, True)
    assert "KeySignature.color = #guessedColor" in off
    assert off == on
