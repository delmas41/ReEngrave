"""ROADMAP 2.556 round 5: RULE B (`OMR_KEY_TEMPLATE_AT_CLEF`) is STAGED-only.

The frozen LEGACY reader (`transcribe.py`) calls `read_key_signature(cell, clef)` with no keyword; its output must not change with the
environment. Only a STAGED caller passes `at_clef=True`. The cell is the template test file's own drawn header (no real-pixel fixture exists for
this reader): a clef, one real flat hard against it, and a second flat printed three spaces further out, as an accidental before the first note is.
"""
from __future__ import annotations

from tools.omr.key_signature_template import AT_CLEF_ENV, read_key_signature
from tools.omr.tests.test_key_signature_template import SPACING, TREBLE_FLATS, _blank, _cell, _paste


def _header_with_a_far_sign():
    img = _blank()
    _paste(img, "gClef", 40, 4.0, height_spaces=7.0)
    _paste(img, "accidentalFlat", 150, TREBLE_FLATS[0])
    _paste(img, "accidentalFlat", 150 + 6 * SPACING, TREBLE_FLATS[1])
    return _cell(img)


def _key(read):
    return None if read is None else (read.fifths, read.accidental)


def test_legacy_style_call_ignores_the_flag(monkeypatch):
    monkeypatch.delenv(AT_CLEF_ENV, raising=False)
    off = _key(read_key_signature(_header_with_a_far_sign(), "treble"))
    monkeypatch.setenv(AT_CLEF_ENV, "1")
    on = _key(read_key_signature(_header_with_a_far_sign(), "treble"))
    assert on == off


def test_staged_style_call_takes_the_at_clef_reading(monkeypatch):
    monkeypatch.delenv(AT_CLEF_ENV, raising=False)
    legacy = _key(read_key_signature(_header_with_a_far_sign(), "treble"))
    staged = _key(read_key_signature(_header_with_a_far_sign(), "treble", at_clef=True))
    assert staged == (-1, "flat") or staged[0] == -1
    assert staged != legacy, "the drawn far sign must change the reading, or this control cannot fail"
