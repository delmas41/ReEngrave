"""ROADMAP 2.542: a staff's name printed above its left end (STAGED GATHER, flag OMR_NAME_ABOVE_STAFF, default ON, deny-list).

Controls are built from REAL readings: the texts Surya and Tesseract returned on the Tchaikovsky 4 / Jurgenson crops of the printed words
(2026-12-15 Step 0), and the ink geometry of a real print is exercised by a drawn strip only for the shape gates (a stated limit)."""
import numpy as np
import pytest

from tools.omr.staged import name_above as NA


def test_flag_default_on(monkeypatch):
    monkeypatch.delenv(NA.ENV, raising=False)
    assert NA.enabled()
    monkeypatch.setenv(NA.ENV, "1")
    assert NA.enabled()
    for off in ("0", "", "false", "no", "off"):
        monkeypatch.setenv(NA.ENV, off)
        assert not NA.enabled()


# (Surya read, Tesseract read, printed word, instrument by the print or None where the word is not a name by the lexicon)
REAL = [
    ("V. I.", "V. 1.", "V.I.", "Violin"),
    ("Celli", "Celli", "Celli", "Cello"),
    ("Fag.", "Fag.", "Fag.", "Bassoon"),
    ("FI.I.", "Vee", "Fl.I.", "Flute"),
    ("Picc.", "Pice,", "Picc.", "Piccolo"),
    ("Cor. 1. 2.", "Cor. 4.2.", "Cor.1.2.", "Horn"),
    ("Tr. basso", "Tr. basso.", "Tr.basso", "Trombone"),
    ("", "Ob.", "Ob.", "Oboe"),
    ("2. Triten.", "2.Tr, ten,", "2.Tr.ten.", "Trombone"),
]


@pytest.mark.parametrize("s,t,printed,inst", REAL)
def test_real_reads_name_the_instrument_by_the_print(s, t, printed, inst):
    d = NA.decide(s, t)
    assert d["instrument"] == inst, (printed, d)


def test_control_that_can_fail_a_part_numeral_that_disagrees_is_not_a_name():
    # real: staff 1 of Tchaikovsky pdf 137 prints V. II.; Tesseract read V. I., Surya V. II. (the lexicon holds no V. II.): the lane's gate
    # must REFUSE, never name 'V. I.'. Fails if the numeral check is removed.
    d = NA.decide("V. II.", "V. I.")
    assert d["instrument"] is None and d["why"] == "ambiguous"


def test_not_a_name_words_are_never_a_name():
    # real readings of words printed in the same zone: tempo, dynamic, playing instruction
    for s, t in (("Meno", "Meno"), ("PP", "PP"), ("pizz.", "pizz"), ("a 2", "a2"), ("Tempo I.", "Tempo f.")):
        assert NA.decide(s, t)["instrument"] is None


def test_two_readers_resolving_to_different_instruments_abstain():
    d = NA.decide("Tr.", "Cl.")
    assert d["instrument"] is None and sorted(d["candidates"]) == ["Clarinet", "Trumpet"]


def _strip(sp=34):
    """a drawn strip, 5 staff lines at y=300..; a text-sized block above the left end"""
    g = np.full((500, 900), 255, np.uint8)
    for k in range(5):
        g[300 + k * sp: 303 + k * sp, 60:880] = 0
    return g


def test_a_block_on_the_staff_or_far_right_or_tall_is_no_word():
    g = _strip()
    top, sp = 300.0, 34.0
    g[240:280, 130:230] = 0                  # text-sized, 1.2 sp tall, just above
    w = NA.words_above(g, top, None, sp, 60.0)
    assert len(w) == 1
    g2 = _strip(); g2[240:280, 60 + int(12 * sp):60 + int(14 * sp)] = 0     # beyond the reach: out in the bar
    assert NA.words_above(g2, top, None, sp, 60.0) == []
    g3 = _strip(); g3[160:280, 130:150] = 0  # a stem: taller than text
    assert NA.words_above(g3, top, None, sp, 60.0) == []
    g4 = _strip(); g4[240:300, 130:230] = 0  # touches the staff (a clef, a note): the staff's ink
    assert NA.words_above(g4, top, None, sp, 60.0) == []


def test_a_word_nearer_the_staff_above_is_not_this_staffs():
    g = _strip()
    g[100:103, 60:880] = 0                   # the staff above's bottom line
    g[130:170, 130:230] = 0                  # a word 0.3 sp under it, 3 sp above this staff's top line
    assert NA.nearer_the_staff_above(g, [130, 130, 230, 170], 300.0, 103.0)
    g2 = _strip(); g2[100:103, 60:880] = 0; g2[240:280, 130:230] = 0
    assert not NA.nearer_the_staff_above(g2, [130, 240, 230, 280], 300.0, 103.0)


def test_a_voice_is_never_a_name_above_an_orchestral_staff():
    """REAL pair: Litolff p4 system 0 staff 10 prints `Basso` over the lowest staff (Tesseract read `Bass`, Surya nothing).
    The lexicon answers `Bass voice`; an orchestral page never names a staff for a singer: refused, counted."""
    from tools.omr.staged import name_above as NA
    for surya, tess in (("", "Bass"), ("Basso", "Basso"), ("Basso", "")):
        d = NA.decide(surya, tess)
        assert d["name"] is None and d["why"] == "voice_refused" and "Bass voice" in d["candidates"]


def test_the_new_spellings_resolve_and_keep_their_numerals():
    from tools.omr.instruments import lookup
    from tools.omr import instruments
    assert lookup("Pic.").instrument.name == "Piccolo" and lookup("Cel.").instrument.name == "Cello"
    assert lookup("V. II.").instrument.name == "Violin" and lookup("V. I.").instrument.name == "Violin"
    from tools.omr.staged import name_above as NA
    assert NA.decide("V. II.", "V. I.")["why"] == "ambiguous"          # two parts stay two parts
    assert lookup("V.") is None and lookup("Picture") is None and lookup("Pickup") is None
    assert lookup("Celesta").instrument.name == "Piano" and lookup("Cello").instrument.name == "Cello"
