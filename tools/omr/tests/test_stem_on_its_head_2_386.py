"""ROADMAP 2.386 -- AN ACCIDENTAL'S BOX DOES NOT TAKE A NOTE'S STEM. STAGED ADJUDICATE `stroke_owner.stem_on_its_head`, flag
`OMR_STEM_ON_ITS_HEAD_IS_NOT_AN_ACCIDENTAL` (default OFF).

Controls are REAL rows of the 20261127-night gather, nothing drawn (cut by `out/print/flat-stem-2382/make_fixture.py`):
  * Litolff p15 cell 15/1/2/1 -- Sean's 2.384 tile 21 (glyph/15/1/2/1/5, "a quarter note"): its down stem (cell stroke 18) stands under a natural's
    3.5-sp-wide box (glyph/15/1/2/1/14). OFF the natural owns the stem (the control fails OFF); ON it is the note's.
  * The natural's own two uprights (strokes 14, 16) stay the natural's.
  * Brahms p6 6/1/6/2 (2.382's control: a natural standing against its head) and the free flat 10/1/2/3: nothing released.
"""
import json
import pathlib

from tools.omr.staged import stroke_owner as SO
from tools.omr.tests import test_flat_on_a_head_2_382 as T382

FIX = json.loads((pathlib.Path(__file__).parent / "fixtures" / "stem_on_its_head_2386.json").read_text())
CELL = "15/1/2/1"
WIDE_NATURAL = "glyph/15/1/2/1/14"


def _cell():
    saved = T382.FIX
    T382.FIX = FIX
    try:
        return T382._cell(CELL)
    finally:
        T382.FIX = saved


def _owners(monkeypatch, on, cell=None):
    monkeypatch.setenv(SO.ENV_STEM_ON_HEAD, "1" if on else "0")
    inks, claims = _cell() if cell is None else T382._cell(cell)
    return SO.own_strokes(inks, claims)


def test_the_rule_names_the_stem_under_the_natural_and_nothing_else():
    inks, claims = _cell()
    r = SO.stem_on_its_head(inks, claims)
    assert {o for (_k, o) in r} == {18}
    assert all(k == WIDE_NATURAL for (k, _o) in r)


def test_off_the_natural_owns_the_stem_on_it_is_free(monkeypatch):
    off = _owners(monkeypatch, on=False)
    assert off[18].family == "accidental"                 # the cause; the control fails OFF
    on = _owners(monkeypatch, on=True)
    assert on[18].family != "accidental"
    assert on[17].family == "head"


def test_the_naturals_own_uprights_stay_the_naturals(monkeypatch):
    on = _owners(monkeypatch, on=True)
    assert on[14].family == "accidental" and on[16].family == "accidental"


def test_a_natural_against_its_head_and_a_free_flat_are_not_released():
    for cell in (T382.NAT, T382.FREE, T382.TILE):
        inks, claims = T382._cell(cell)
        assert SO.stem_on_its_head(inks, claims) == {}


def test_the_upright_must_stand_on_the_head_not_beside_it(monkeypatch):
    inks, claims = _cell()
    # move the stem a stem's width left of the head body: beside the head, as an accidental's upright stands -- never released
    moved = [SO.Ink(s.ordinal, s.kind, (s.box[0] - 40.0, s.box[1], s.box[2], s.box[3]), s.length, s.thickness, s.area, s.space_px, s.touches,
                    s.row_id, s.angle, s.cut) if s.ordinal == 18 else s for s in inks]
    assert SO.stem_on_its_head(moved, claims) == {}


def test_the_flag_is_off_by_default(monkeypatch):
    monkeypatch.delenv(SO.ENV_STEM_ON_HEAD, raising=False)
    assert not SO.stem_on_its_head_enabled()
    monkeypatch.setenv(SO.ENV_STEM_ON_HEAD, "1")
    assert SO.stem_on_its_head_enabled()
