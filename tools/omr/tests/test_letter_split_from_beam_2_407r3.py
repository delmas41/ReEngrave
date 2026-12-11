"""ROADMAP 2.407 r3 (STAGED GATHER `word_ink.beam_bands` / `letter_parts` / `spare_marks`, filed by `gather._file_sparing` on a spelled dynamic's claim under
`OMR_DYNAMIC_HOLDS_ITS_LETTERS_BY_INK`; read by `beam_ink` under `OMR_BEAMS_READ_ON_THE_PAGE`). A DYNAMIC'S LETTERS ARE SPLIT FROM THE BEAM THEY TOUCH, BY INK.

The rule (Sean 2026-11-18, join and separate by ink; Sean 2026-12-10, a beam's unique thickness with stems at its edge): where a letter touches a beam, the beam's
straight band, carried through at its own thickness and slope, is the beam's; what stands outside it is the letter's.

Controls are REAL (CLAUDE rule 7), `fixtures/letter_split_2_407r3/` (`benchmarks/beams-on-the-page-2026-12/dev/make_fixture_2407r3.py`): crops of the Litolff page render and
canvas round four beamed stems a dynamic touches, with the dynamic's claim box, the claim areas the record held, the note-mark boxes the claim spares, and the stem:
  * 16/1/1/2 and 2/1/9/5 -- two of 2.402 r8's lost eighths 2.419 left narrowed (an "ff" fused under the beam; an "sf" area holding a sloped beam's top rows);
  * 16/1/7/2 -- the eighth 2.419 still wrote a 16th: OFF files no claim for the "ff" (every raw ink piece touches a head through the beam), its letters read as a second beam;
  * 13/1/8/8 stem of glyph/13/1/8/8/2 -- Sean's tile L11 (2.317), an eighth: 2.407 r2's claim saved a beam's bottom rows as its letters and the beam reader read them as claimed
    ink of no known kind at the tip (narrowed).
Each control fails with the change off (the claim the record holds) and passes with it on. No record, no gather, no PDF."""
from __future__ import annotations

import json
import pathlib

import numpy as np
import pytest

from tools.omr.staged import beam_ink as BI
from tools.omr.staged import word_ink as WI

HERE = pathlib.Path(__file__).parent / "fixtures" / "letter_split_2_407r3"
DOC = json.loads((HERE / "controls.json").read_text())
CROPS = np.load(HERE / "crops.npz")
CASES = {c["name"]: c for c in DOC["cases"]}
R8_LOST = ["ff_under_beam_16_1_1_2", "sf_cuts_sloped_beam_2_1_9_5", "ff_spared_whole_16_1_7_2"]


def arrays(c):
    h, w = c["shape"]
    canvas = np.unpackbits(CROPS[c["name"] + "_ink"], axis=1)[:, :w].astype(bool)
    raw = np.unpackbits(CROPS[c["name"] + "_raw"], axis=1)[:, :w].astype(bool)
    return canvas, raw


def off_letters(c):
    """The claim as the record holds it, read the way `beam_ink.gather_beam_ink` reads it with 2.407 off: the areas' (and word boxes') row runs wholly inside."""
    canvas, _raw = arrays(c)
    areas = [a["area"] for a in c["off_claims"]] + [a["word_box"] for a in c["off_claims"] if a["word_box"]]
    return BI.letters_in_areas(canvas, areas) if areas else np.zeros(canvas.shape, dtype=bool)


def on_letters(c):
    canvas, raw = arrays(c)
    m, stems = WI.letter_parts(raw, c["run_box"], c["sp"], canvas=canvas)
    kept, _took = WI.spare_marks(m, [(b, n) for b, n in c["spares"]], c["sp"], stems=stems)
    return kept


def read(c, held, letters=True):
    canvas, raw = arrays(c)
    pm = c["page_measure"]
    page = BI.prepare(canvas, c["sp"], claimed=held, raw=raw, t=pm["t"], letters=held if letters else None)
    page.t, page.p = pm["t"], pm["p"]
    r = BI.read_end(page, c["stem_x"][0], c["stem_x"][1], c["end_y"], c["end"], length_px=c["length_px"])
    return r["state"], r["certain"], r["possible"]


@pytest.mark.parametrize("name", R8_LOST)
def test_off_the_eighth_is_not_read_one_beam(name):
    """The control can fail: with the claim the record holds, the beam under (or cut by) the dynamic is not read as the one beam the print shows."""
    c = CASES[name]
    assert read(c, off_letters(c)) != ("read", 1, 1)


def test_off_the_ff_fused_under_the_beam_reads_two_beams():
    c = CASES["ff_spared_whole_16_1_7_2"]
    assert c["off_claims"] == [] and read(c, off_letters(c)) == ("read", 2, 2)          # the letters stand as a second level: an eighth written a 16th


def test_seans_eighth_l13_is_a_guard_not_a_control():
    """Sean's L11 eighth (13/1/8/8/2). NOT a control of this change: on this tree 2.419's reader already reads its one beam with the box claim (OFF) and with the 2.407 r2 claim
    the record saved (its beam's bottom rows among the letters): the r2 record's narrowing (`claimed_ink_at_tip`) came from the reader before 2.419. Kept as a guard: the split
    must not lose it."""
    c = CASES["L13_13_1_8_8"]
    canvas, _raw = arrays(c)
    held = np.zeros(canvas.shape, dtype=bool)
    for y, a, b in c["off_claims"][0]["r2_runs"]:
        if 0 <= y < held.shape[0]:
            held[y, max(0, a):max(0, b)] = True
    assert read(c, off_letters(c)) == ("read", 1, 1)
    assert read(c, held & canvas, letters=False) == ("read", 1, 1)


@pytest.mark.parametrize("name", sorted(CASES))
def test_on_the_eighth_reads_its_one_beam(name):
    c = CASES[name]
    assert read(c, on_letters(c)) == ("read", c["truth"], c["truth"]), name


@pytest.mark.parametrize("name", sorted(CASES))
def test_the_beam_keeps_its_band(name):
    """The beam's straight band, carried through at its own thickness and slope, is the beam's: none of it is held as letters, and it is found on the box."""
    c = CASES[name]
    canvas, raw = arrays(c)
    band = WI.beam_bands(raw, c["run_box"], c["sp"], canvas=canvas)
    assert band.any()
    assert not (band & on_letters(c)).any()


@pytest.mark.parametrize("name", [n for n in sorted(CASES) if CASES[n]["off_claims"]])
def test_the_dynamic_keeps_its_own_letters(name):
    """Never fewer letters than the box claim held, less the beam's band (and the stems the box cut: a column running on a space past the box)."""
    c = CASES[name]
    canvas, raw = arrays(c)
    band = WI.beam_bands(raw, c["run_box"], c["sp"], canvas=canvas)
    _m, stems = WI.letter_parts(raw, c["run_box"], c["sp"], canvas=canvas)
    off = off_letters(c) & ~band & ~stems
    lost = off & ~on_letters(c)
    assert lost.sum() <= 0.02 * max(1, off.sum()), (int(lost.sum()), int(off.sum()))


def test_the_f_hook_past_the_box_under_the_beam_is_the_letters():
    """16/1/1/2: the second f's top hook stands under the beam, past the OCR box's right edge: OFF left it as band ink (a bump under the beam, read as a second level); ON it is
    the letter's."""
    c = CASES["ff_under_beam_16_1_1_2"]
    canvas, raw = arrays(c)
    band = WI.beam_bands(raw, c["run_box"], c["sp"], canvas=canvas)
    bot = int(np.flatnonzero(band.any(axis=1)).max())
    x_box = int(round(c["run_box"][2]))
    hook = np.zeros(canvas.shape, dtype=bool)
    hook[bot + 1:bot + 9, x_box:x_box + 10] = True
    hook &= canvas
    assert hook.sum() > 20
    assert not (off_letters(c) & hook).any()
    assert (on_letters(c) & hook).sum() >= 0.9 * hook.sum()
