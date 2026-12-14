"""ROADMAP 2.461 -- a chord's half-seen second note is read at its staff step, on the stem of a note already read (STAGED GATHER,
`OMR_CHORD_HEAD_AT_ITS_STEP`, default ON).

Controls are REAL pixels of the Litolff plate (Beethoven 5/i, pp. 2-3, the 600 dpi page raster GATHER reads), cut around the mark
(`fixtures/chord_head_at_step_2461.npz`, crop px): `cands` = the detector's own head candidates scored under the 0.25 cut there,
`heads` = the head boxes the 20261210-night GATHER filed in that bar before this rescue, `target` = the mark.

* 15 chord notes Sean's 2.454 never-boxed sheets name (out/print/2454-never-boxed/, key.json) -- each FAILS with the flag off (no head
  box holds it, and the dyad rescue's own read of the detector's box refuses it) and PASSES on (one head read at the mark);
* 18 NEVER cases beside a read head's stem that the step read must not take (our look at the print): a beam, a tremolo slash, a staff
  line, blank paper between stems and heads, a C clef's bars, the flats of a key change; and two Brahms sharps (pp. 6, 11) beside a
  head, the detector boxing a sharp's lower half as a head (the 2.461 census); and one half note on Litolff p1 that Sean judged
  right, boxed by the detector over its upper half (the 2.461 lane read moved it right->narrowed before the a-third rule).
"""
import json
import os
import pathlib

import numpy as np
import pytest

from tools.omr.staged import dyad_head_rescue as DHR
from tools.omr.staged.gather import head_interior_white, notehead_ink_under

FIX = pathlib.Path(__file__).parent / "fixtures" / "chord_head_at_step_2461.npz"


def _cases():
    z = np.load(FIX)
    meta = json.loads(str(z["meta"]))
    return [(m, z[m["name"]]) for m in meta]


CASES = _cases()
REAL = [c for c in CASES if c[0]["kind"] == "real"]
NEVER = [c for c in CASES if c[0]["kind"] == "never"]


def _reads(m, b):
    """As `gather_chord_heads_at_step` does in one bar: every candidate read, then one head per place."""
    seen = [list(h) for h in m["seen"]]
    out = []
    for cb in m["cands"]:
        reads, _ref = DHR.chord_heads_at_step(b, cb, m["heads"], seen, m["foreign"], m["space"], m["line_ys"],
                                              head_interior_white, notehead_ink_under)
        out.extend(reads)
    return DHR.one_head_per_place(out, [])[0]


def _at(m, reads):
    tx, ty = m["target"]
    sp = m["space"]
    return [r for r in reads if r["box"][0] - 0.3 * sp <= tx <= r["box"][2] + 0.3 * sp and r["box"][1] - 0.2 * sp <= ty <= r["box"][3] + 0.2 * sp]


def test_fixture_counts():
    assert len(REAL) == 15 and len(NEVER) == 24


def test_sharp_control_can_fail(monkeypatch):
    """The Brahms sharps ARE read as a chord head without the upright rule (the never-cases above can fail)."""
    monkeypatch.setattr(DHR, "_upright_through", lambda *a, **k: False)
    monkeypatch.setattr(DHR, "STEP_THIN_STROKE_SPACES", 0.0)      # 2.469 r3: a sharp's thin strokes are not a head's free edge either
    for name in ("bra_sharp_p6_1_7_3", "bra_sharp_p11_1_1_7"):
        m, b = next(c for c in NEVER if c[0]["name"] == name)
        assert _at(m, _reads(m, b)), name


@pytest.mark.parametrize("m,b", REAL, ids=[c[0]["name"] for c in REAL])
def test_chord_note_fails_off_passes_on(m, b):
    tx, ty = m["target"]
    # OFF: no head box holds the mark (the dyad rescue's own read of the detector's box refused it on the night record)
    assert not [h for h in m["heads"] if h[0] <= tx <= h[2] and h[1] <= ty <= h[3]], m["words"]
    # ON: exactly one head read at the mark, at a staff step, filled or hollow by its own ink
    at = _at(m, _reads(m, b))
    assert len(at) == 1, (m["words"], [(r["step"], r["value"]) for r in at])
    assert at[0]["value"] in ("filled", "hollow")


KNOWN_OPEN: set = set()  # 2.469: the Brahms p11 sharp is refused now (its upright runs from the "head's" free edge through its "mate")


@pytest.mark.parametrize("m,b", [pytest.param(*c, marks=pytest.mark.xfail(strict=True, reason="2.461: Brahms sharp still read"))
                                 if c[0]["name"] in KNOWN_OPEN else c for c in NEVER], ids=[c[0]["name"] for c in NEVER])
def test_never_a_head(m, b):
    assert not _at(m, _reads(m, b)), m["words"]


def test_hollow_and_black_read_by_their_own_ink():
    vals = {m["name"]: [r["value"] for r in _at(m, _reads(m, b))] for m, b in REAL}
    assert vals["n0"] == ["filled"] and vals["n2"] == ["filled"] and vals["n1b"] == ["filled"]
    assert vals["n6"] == ["hollow"] and vals["n12a"] == ["hollow"] and vals["n5"] == ["hollow"]


def test_flag_default_on(monkeypatch):
    monkeypatch.delenv(DHR.STEP_ENV, raising=False)
    assert DHR.step_enabled()
    for off in ("0", "false", "no", "off", ""):
        monkeypatch.setenv(DHR.STEP_ENV, off)
        assert not DHR.step_enabled()
    monkeypatch.setenv(DHR.STEP_ENV, "1")
    assert DHR.step_enabled()


def test_far_head_needs_its_ledger_lines():
    """n4 (Flutes bar 48, lower D above two ledger lines) is read, at the step its ledgers give (Litolff's ledgers stand wider than its
    staff spaces); with those two ledger rows erased beside the head it is refused, never placed by the staff's spacing alone."""
    m, b = next(c for c in REAL if c[0]["name"] == "n4")
    sp = m["space"]
    tx = m["target"][0]
    ladder = DHR.step_ladder(b, m["line_ys"], tx - 0.5 * sp, tx + 0.5 * sp, sp)
    assert -2 in ladder and -4 in ladder
    at = _at(m, _reads(m, b))
    assert len(at) == 1 and at[0]["step"] == -5
    b2 = b.copy()
    for k in (-2, -4):
        y = ladder[k]
        for yy in range(int(round(y - 0.2 * sp)), int(round(y + 0.2 * sp)) + 1):
            for xx in list(range(int(tx - 2.5 * sp), int(tx - 0.7 * sp))) + list(range(int(tx + 0.9 * sp), int(tx + 2.5 * sp))):
                if 0 <= xx < b2.shape[1]:
                    b2[yy, xx] = 255
    assert not _at(m, _reads(m, b2))


def test_never_on_the_barline_or_before_the_header():
    """The same real chord note (n6, Oboes bar 36) is refused where its stem is the bar's own barline, and where, in a system's first
    bar, it would stand left of the clef / key / meter."""
    m, b = next(c for c in REAL if c[0]["name"] == "n6")
    seen = [list(h) for h in m["seen"]]

    def reads(**kw):
        out = []
        for cb in m["cands"]:
            r, _f = DHR.chord_heads_at_step(b, cb, m["heads"], seen, m["foreign"], m["space"], m["line_ys"],
                                            head_interior_white, notehead_ink_under, **kw)
            out.extend(r)
        return _at(m, DHR.one_head_per_place(out, [])[0])

    got = reads()
    assert len(got) == 1
    sx = float(got[0]["stem"]["x"])
    assert len(reads(bar_span=(sx - 3 * m["space"], sx + 3 * m["space"]))) == 1
    assert not reads(bar_span=(sx - 0.2 * m["space"], sx + 6 * m["space"]))
    assert not reads(header_right=m["target"][0] + 2 * m["space"])
    assert len(reads(header_right=m["target"][0] - 3 * m["space"])) == 1


def test_one_half_note_oboes_refused_by_its_own_step():
    """ROADMAP 2.469: the Litolff p2 Oboes half note's lower edge (Sean's bar truth: one note) -- the place a step below is refused
    because its own ink is centred on the read head's step (the far-half rule of round 1 is no longer the only guard)."""
    m, b = next(c for c in NEVER if c[0]["name"] == "lit_p2_one_half_note_oboes")
    whys = []
    for cb in m["cands"]:
        _r, f = DHR.chord_heads_at_step(b, cb, m["heads"], [list(h) for h in m["seen"]], m["foreign"], m["space"], m["line_ys"],
                                        head_interior_white, notehead_ink_under)
        whys += [(x["step"], x["why"], x.get("own_step")) for x in f]
    assert (2, "ink_centred_on_another_step", 1) in whys


# ROADMAP 2.469 -- the step each real chord note stands at, from the print: Sean's 2.448 bar truth (Litolff p2/p3) and the 2.454
# never-boxed sheets (`words`). Round 1 read n8 (p2 Cl 47), n10 (p3 Cl 50) and n13 (p3 Va 49) a step off (Sean's bar truth).
EXPECT_STEP = {"n0": 5, "n1b": 1, "n1c": 1, "n2": 5, "n4": -5, "n6": 1, "n7": 1, "n8": 5, "n12a": 9, "n12b": 9, "n5": 3, "n9": 2,
               "n10": 8, "n13": 8, "n14": 7}


@pytest.mark.parametrize("m,b", REAL, ids=[c[0]["name"] for c in REAL])
def test_chord_note_at_its_own_step(m, b):
    at = _at(m, _reads(m, b))
    assert [r["step"] for r in at] == [EXPECT_STEP[m["name"]]], m["words"]


def test_step_from_own_ink_control_can_fail(monkeypatch):
    """Control (real pixels, Sean's bar truth): with the step taken where the detector's place puts it (round 1 trusted its centre
    test; here the own-ink middle is replaced by the step itself), p3 Cl 50 and Va 49 ARE read a step off -- the free-edge rule is
    what puts them right."""
    monkeypatch.setattr(DHR, "own_centre", lambda b, x0, x1, ys, d, sp, rungs: (ys, "trusted"))
    got = {m["name"]: [r["step"] for r in _at(m, _reads(m, b))] for m, b in REAL if m["name"] in ("n10", "n13")}
    assert got == {"n10": [7], "n13": [7]}
    m, b = next(c for c in NEVER if c[0]["name"] == "lit_p2_vn2_47_extra")
    assert _at(m, _reads(m, b))      # p2 Vn II 47: the lower head's top read again as a third note (Sean: no such note)


def test_one_head_on_a_line_control_can_fail(monkeypatch):
    """The Litolff p1 half note on the top line (Sean judged it one note), boxed over its upper half: its own ink (its white, cut in
    two by the line) puts the place below its box on the line, the read head's own step. With the step trusted and the mate's-own-
    step rule off, it IS read twice."""
    m, b = next(c for c in NEVER if c[0]["name"] == "lit_p1_one_half_note")
    whys = []
    for cb in m["cands"]:
        _r, f = DHR.chord_heads_at_step(b, cb, m["heads"], [list(h) for h in m["seen"]], m["foreign"], m["space"], m["line_ys"],
                                        head_interior_white, notehead_ink_under)
        whys += [(x["why"], x.get("own_step"), x.get("how")) for x in f]
    assert ("ink_centred_on_another_step", 0, "its_white_split_by_a_line") in whys
    monkeypatch.setattr(DHR, "own_centre", lambda b, x0, x1, ys, d, sp, rungs: (ys, "trusted"))
    monkeypatch.setattr(DHR, "_mate_too_near", lambda *a, **k: False)
    assert _at(m, _reads(m, b))


def test_half_white_control_can_fail(monkeypatch):
    """ROADMAP 2.469 (real pixels, Sean's bar truth: Litolff p2 Hn 23 is one half note on the D line): a line cuts the head's white in
    two, and the small half white says the head stands ON the line. Without that rule its upper half IS read as a second head, an E."""
    m, b = next(c for c in NEVER if c[0]["name"] == "lit_p2_hn23_one_head")
    assert not _at(m, _reads(m, b))
    monkeypatch.setattr(DHR, "STEP_HALF_WHITE_FROM_LINE_SPACES", 0.0)
    assert [r["step"] for r in _at(m, _reads(m, b))] == [1]


def test_tie_end_and_stem_are_not_a_head_control_can_fail(monkeypatch):
    """ROADMAP 2.469 r3 (real pixels, Sean's bar truth: Litolff p2 Hn 24 is one half note on the D line, unison, with ties above and
    below): a tie's end touching the head's upper right and the up stem stand above the head; read as the free edge of a head, they
    made an F a third above it (round 2's extra blue F5, then a slur written plain beside it). A head begins in ink as wide as half a
    head; a stem, a slur's end or a line is thinner. With that width at nothing, the F IS read."""
    m, b = next(c for c in NEVER if c[0]["name"] == "lit_p2_hn24_arc_end_and_stem")
    assert not _at(m, _reads(m, b))
    monkeypatch.setattr(DHR, "STEP_THIN_STROKE_SPACES", 0.0)
    assert [r["step"] for r in _at(m, _reads(m, b))] == [0]
