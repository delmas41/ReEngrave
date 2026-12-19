"""ROADMAP 2.589 round 2: on the REACH passes a hairpin's isolation is judged with the detector's point marks set aside
(`OMR_HAIRPIN_REACH_ISOLATED_WITHOUT_POINT_MARKS`, default ON). Fixtures are the REAL page ink (raw, and blanked as `gather_wedge_boxes`
searches it), cut by `benchmarks/hairpins-joined-2589-2026-12/make_fixtures_r2.py`: four hairpins the rule gains (Brahms p1 Flute 18, Litolff
p3 Horns 62, Brahms p5, Brahms p19) and two marks that are NOT hairpins (the 'res' of 'cresc.' on Brahms p5, an accent glued to a slur on
Brahms p19), which the same change reads when it is put on the PLAIN pass -- the control that fails if the rule moves to the wrong pass."""
import json
import pathlib

import numpy as np
import pytest
from PIL import Image

from tools.omr import hairpin_detection as H
from tools.omr.staged import hairpin_reach as HR

D = pathlib.Path(__file__).parent / "data" / "hairpin_2589"
GAINS = ["gain_brahms_p1_flute18_dim", "gain_litolff_p3_horns62_dim", "gain_brahms_p5_cresc", "gain_brahms_p19_dim"]
FALSE = ["false_brahms_p5_res_of_cresc", "false_brahms_p19_accent_slur"]


def _load(name):
    meta = json.loads((D / (name + ".json")).read_text())
    ink = np.array(Image.open(D / (name + "_ink.png")))
    bl = np.array(Image.open(D / (name + "_blanked.png")))
    return ink, bl, meta


def _read(ink, bl, rows, on, everywhere=False):
    kw = dict(reach=True, no_beams=True, refused=[], two_arms=True, one_stroke=[], straight_arms=True)
    if everywhere:   # the WRONG place: every pass, the plain one included, judges isolation on the blanked ink
        return H.detect_hairpins(bl, rows, bl, **kw)
    return H.detect_hairpins(ink, rows, bl, reach_iso_without_points=on, **kw)


def _hit(found, box):
    x0, _y0, x1, _y1 = box
    return [h for h in found if min(h.x + h.width, x1) - max(h.x, x0) > 0.8 * min(h.width, x1 - x0)]


def test_flag_default_on_and_env_0_turns_it_off(monkeypatch):
    monkeypatch.delenv(HR.REACH_ISOLATED_WITHOUT_POINT_MARKS_ENV, raising=False)
    assert HR.reach_isolated_without_point_marks_enabled()
    monkeypatch.setenv(HR.REACH_ISOLATED_WITHOUT_POINT_MARKS_ENV, "0")
    assert not HR.reach_isolated_without_point_marks_enabled()


@pytest.mark.parametrize("name", GAINS)
def test_hairpin_against_a_letter_is_read_only_with_the_rule(name):
    ink, bl, meta = _load(name)
    assert not _hit(_read(ink, bl, meta["rows"], on=False), meta["find"])
    assert _hit(_read(ink, bl, meta["rows"], on=True), meta["find"])


@pytest.mark.parametrize("name", FALSE)
def test_word_piece_and_accent_stay_unread(name):
    ink, bl, meta = _load(name)
    assert not _hit(_read(ink, bl, meta["rows"], on=False), meta["find"])
    assert not _hit(_read(ink, bl, meta["rows"], on=True), meta["find"])


@pytest.mark.parametrize("name", FALSE)
def test_control_the_rule_on_the_plain_pass_reads_them(name):
    ink, bl, meta = _load(name)
    assert _hit(_read(ink, bl, meta["rows"], on=False, everywhere=True), meta["find"])
