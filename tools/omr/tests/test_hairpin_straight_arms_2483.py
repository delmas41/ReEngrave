"""ROADMAP 2.483: OMR_HAIRPIN_STRAIGHT_ARMS controls, from REAL page pixels (Brahms p1 / p5, 20261213-night blanked ink; benchmarks/hairpins-not-written-2026-12/make_fixtures.py)."""
import pathlib
import numpy as np
from PIL import Image
from tools.omr import hairpin_detection as H

D = pathlib.Path(__file__).parent / "data" / "hairpin_2483"
SP = 27.5


def _read(name, straight):
    crop = 255 - np.array(Image.open(D / (name + ".png")).convert("L"))      # ink 255
    pad = 60
    page = np.zeros((crop.shape[0] + 2 * pad + 80, crop.shape[1] + 2 * pad), np.uint8)
    page[pad + 70: pad + 70 + crop.shape[0], pad: pad + crop.shape[1]] = crop
    staves = [{"index": 0, "top": 0.0, "bottom": 60.0, "spacing": SP}]
    # reach=False: the plain pass, where the flag acts
    return H.detect_hairpins(page, staves, None, reach=False, straight_arms=straight)


def test_clean_hairpin_refused_off_read_on():
    assert _read("clean_cresc_brahms_p1", False) == []
    got = _read("clean_cresc_brahms_p1", True)
    assert len(got) == 1 and got[0].kind == "crescendo"


def test_accent_never_a_hairpin():
    assert _read("accent_brahms_p5", True) == []


def test_slur_glued_wedge_stays_refused():
    assert _read("slur_cresc_brahms_p1", True) == []
