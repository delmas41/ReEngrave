"""ROADMAP 2.765, THE PROOF on the real answered pages (slow: needs the kept gather under library/ and minutes of re-deciding). Each case
has an answer known before the command existed, and two of them are cases it must FAIL."""
import os

import pytest

from tools.omr.staged import does_it_work as D

pytestmark = [pytest.mark.slow,
              pytest.mark.skipif(not (D.KEEP_ROOT / "CURRENT").exists(), reason="no kept gather under library/"),
              pytest.mark.skipif(os.getloadavg()[0] > D.LOAD_LIMIT, reason="the machine is busy")]


def _run(on=(), off=(), pages="all"):
    return D.run(list(on), list(off), pages, jobs=1, say=lambda m: None)


SAME_PRINT = "OMR_NOTE_PRINTED_LIKE_ITS_NEIGHBOURS"
CHORD_TIE = "OMR_CHORD_TIE_WHERE_A_HAIRLINE_HID_THE_STEM_AND_THE_CURVE_IS_IN_THE_INK"
HALF = "OMR_HEAD_WITH_WHITE_INSIDE_IS_MEASURED_AS_A_HALF_NOTE"


def test_without_the_same_print_rule_and_its_tie_the_flute_tie_is_gone():
    out = _run(off=[SAME_PRINT, CHORD_TIE], pages="litolff:1")
    gone = out["plates"]["litolff-fullsize"]["drawn_gone"]
    assert any(r["kind"] == "tie" and "45" in r["where"] and "Flute" in r["where"] for r in gone), gone
    assert D.exit_code(out) == 1


def test_the_words_switch_needs_a_real_read():
    out = _run(off=["OMR_WORDS_READ_OFF_THE_UNTOUCHED_PAGE", "OMR_COPIED_WORD_NEVER_ON_A_BARLINE"], pages="brahms:1")
    assert out["cannot"] and D.exit_code(out) != 0


def _wrong(out):
    return [(r["page"], r["where"]) for r in out["plates"]["litolff-fullsize"]["broken"] if r["move"] == "right->wrong"]


def test_measuring_a_white_head_as_a_half_note_is_what_holds_the_horn():
    wrong = _wrong(_run(off=[HALF], pages="litolff:5"))
    assert any(p == 5 and "Horn" in w and "169" in w for p, w in wrong), wrong


def test_violin_224_is_held_by_either_of_two_rules():
    # with the half-note measure off alone the same-print rule still places it (2.752, ON since 2027-01-01)
    wrong = _wrong(_run(off=[HALF, SAME_PRINT], pages="litolff:7"))
    assert any(p == 7 and "224" in w for p, w in wrong), wrong
