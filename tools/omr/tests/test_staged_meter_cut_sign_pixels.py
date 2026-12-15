"""ROADMAP 2.528 controls from REAL pixels (slow: reads the library PDF). Mozart 40 / Baerenreiter p0 system 0: the nine cut-time signs.

The control that can fail: the same nine header crops with the stroke ERASED from a copy must measure as a plain C, never as cut.
"""
from __future__ import annotations

import copy
import pathlib

import numpy as np
import pytest

PDF = pathlib.Path("/Users/seanjohnson/Desktop/ReEngrave/library/editions/mozart/symphony-40-in-g-minor-k550/"
                   "mozart--symphony-40-in-g-minor-k550--barenreiter-neue-mozart-1957--imslp273434.pdf")
pytestmark = pytest.mark.skipif(not PDF.exists(), reason="library PDF not on this machine")


@pytest.fixture(scope="module")
def cells():
    from tools.omr.measure_extractor import detect_barlines
    from tools.omr.preprocessing import render_page
    from tools.omr.staff_detector import detect_staves
    from tools.omr.staff_header import header_cells_for_page, header_windows_for_page
    pws = detect_barlines(detect_staves(render_page(str(PDF), 0, dpi=600)))
    pws.staged_page_wide = True
    allc = header_cells_for_page(pws, windows=header_windows_for_page(pws))
    return [allc[st.staff_index] for st in pws.staves if st.system_index == 0]


def _x_min(cell):
    from tools.omr import key_signature_template as K
    from tools.omr import time_signature_locator as T
    return K.claimed_header_edge(cell, clef_within_spaces=T.LINE_START_CLEF_WITHIN_SPACES)


def test_the_nine_signs_all_show_the_stroke(cells):
    from tools.omr import time_signature_locator as T
    assert len(cells) == 9
    for c in cells:
        got = T.measure_cut_sign(c, x_min_canonical=_x_min(c))
        assert got is not None and got["fill"] >= T.DEFAULT_LOCATOR_CONFIG.cut_stroke_min_fill, got
        assert got["score"] >= T.CUT_SIGN_NEAR_SCORE


def test_the_control_fails_with_the_stroke_erased(cells):
    from tools.omr import time_signature_locator as T
    from tools.omr.header_ink import staff_metrics
    for c in cells:
        x_min = _x_min(c)
        got = T.measure_cut_sign(c, x_min_canonical=x_min)
        sp = staff_metrics(c)[0]
        mid = got["x_canonical"] + got["width_canonical"] / 2.0
        band = (int(mid - 0.2 * got["width_canonical"]), int(mid + 0.2 * got["width_canonical"]))
        ys = sorted(float(y) for y in c.staff_line_ys_canonical)
        y0, y1 = int(ys[0] - sp), int(ys[-1] + sp)
        erased = copy.copy(c)
        for name in ("image", "image_no_staff"):
            img = getattr(c, name)
            if img is not None:
                img = np.array(img, copy=True)
                img[max(y0, 0):y1, band[0]:band[1]] = 255        # paper
                setattr(erased, name, img)
        again = T.measure_cut_sign(erased, x_min_canonical=x_min)
        assert again is None or again["fill"] < T.DEFAULT_LOCATOR_CONFIG.cut_stroke_min_fill, again


BRAHMS_PDF = pathlib.Path("/Users/seanjohnson/Desktop/ReEngrave/library/editions/brahms/symphony-1-op68/"
                          "brahms--symphony-1-op68--breitkopf-hartel-brahms--imslp317803.pdf")


def _first_system_cells(pdf, page):
    from tools.omr.measure_extractor import detect_barlines
    from tools.omr.preprocessing import render_page
    from tools.omr.staff_detector import detect_staves
    from tools.omr.staff_header import header_cells_for_page, header_windows_for_page
    pws = detect_barlines(detect_staves(render_page(str(pdf), page, dpi=600)))
    pws.staged_page_wide = True
    allc = header_cells_for_page(pws, windows=header_windows_for_page(pws))
    return [allc[st.staff_index] for st in pws.staves if st.system_index == 0 and st.staff_index in allc]


@pytest.mark.skipif(not BRAHMS_PDF.exists(), reason="library PDF not on this machine")
def test_a_plain_C_from_another_score_measures_plain():
    """Real: Brahms 1 / Breitkopf pdf page 45, system 0 prints a plain C (common time). Fewer than half its staves may show a stroke."""
    from tools.omr import time_signature_locator as T
    cells = _first_system_cells(BRAHMS_PDF, 45)
    got = [T.measure_cut_sign(c, x_min_canonical=_x_min(c)) for c in cells]
    cut = [g for g in got if g is not None and g["fill"] >= T.DEFAULT_LOCATOR_CONFIG.cut_stroke_min_fill]
    assert len(cells) >= 10 and len(cut) * 2 < len(cells), (len(cut), len(cells))


@pytest.mark.skipif(not BRAHMS_PDF.exists(), reason="library PDF not on this machine")
def test_a_cut_C_from_another_score_measures_cut():
    from tools.omr import time_signature_locator as T
    cells = _first_system_cells(BRAHMS_PDF, 79)
    got = [T.measure_cut_sign(c, x_min_canonical=_x_min(c)) for c in cells]
    cut = [g for g in got if g is not None and g["fill"] >= T.DEFAULT_LOCATOR_CONFIG.cut_stroke_min_fill]
    assert len(cut) * 2 > len(cells), (len(cut), len(cells))
