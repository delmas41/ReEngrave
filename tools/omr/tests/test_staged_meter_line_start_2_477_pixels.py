"""ROADMAP 2.477, slow tier: the header reader on the real rasters (library PDFs, machine-local). Fails OFF, passes ON;
the Litolff never-cases do not move."""
from __future__ import annotations

from pathlib import Path

import pytest

from tools.omr import time_signature_locator as T

# ── slow tier: the real rasters (library PDFs, machine-local) ────────────────────────────────────────────────────────
LIB = Path("/Users/seanjohnson/Desktop/ReEngrave/library/editions")
SIMROCK = LIB / "dvorak/symphony-9-op95/dvorak--symphony-9-op95--simrock-1894--imslp405834.pdf"
NOVELLO = LIB / "dvorak/symphony-8-op88/dvorak--symphony-8-op88--novello-1892--imslp405841.pdf"
LITOLFF = LIB / "beethoven/symphony-5-op67/beethoven--symphony-5-op67--henry-litolff-s-verlag-1870--imslp984073.pdf"


def _header_reads(pdf, page, system, on):
    import dataclasses
    from tools.omr.key_signature_template import claimed_header_edge
    from tools.omr.measure_extractor import detect_barlines
    from tools.omr.preprocessing import render_page
    from tools.omr.staff_detector import detect_staves
    from tools.omr.staff_header import header_cells_for_page, header_windows_for_page
    pws = detect_barlines(detect_staves(render_page(pdf, page, dpi=600)))
    cells = header_cells_for_page(pws, windows=header_windows_for_page(pws))
    cfg = dataclasses.replace(T.DEFAULT_LOCATOR_CONFIG, meters=T.LINE_START_METERS) if on else T.DEFAULT_LOCATOR_CONFIG
    out = []
    for st in sorted(pws.staves, key=lambda s: s.staff_index):
        if st.system_index != system or st.staff_index not in cells:
            continue
        c = cells[st.staff_index]
        xm = claimed_header_edge(c, clef_within_spaces=T.LINE_START_CLEF_WITHIN_SPACES if on else None)
        r = T.locate_time_signature(c, x_min_canonical=xm, config=cfg)
        out.append(None if r is None else r.raw)
    return out


@pytest.mark.slow
@pytest.mark.skipif(not SIMROCK.exists(), reason="library is machine-local")
def test_simrock_p4_reads_four_over_eight_on():
    off = _header_reads(SIMROCK, 4, 0, on=False)
    on = _header_reads(SIMROCK, 4, 0, on=True)
    assert off.count("4/8") == 0 and sum(r is not None for r in off) <= 1
    assert on.count("4/8") >= 12 and set(on) <= {"4/8", None}


@pytest.mark.slow
@pytest.mark.skipif(not NOVELLO.exists(), reason="library is machine-local")
def test_novello_p4_reads_common_time_on():
    off = _header_reads(NOVELLO, 4, 0, on=False)
    on = _header_reads(NOVELLO, 4, 0, on=True)
    assert off.count("C") < len(off) / 2
    assert on.count("C") >= 0.7 * len(on)


@pytest.mark.slow
@pytest.mark.skipif(not LITOLFF.exists(), reason="library is machine-local")
@pytest.mark.parametrize("page,system", [(2, 1), (7, 0)])
def test_litolff_headers_that_print_no_meter_stay_unread(page, system):
    """The never-case: Litolff p2/1 and p7/0 print no meter and their clef stands 6.3-7.4 spaces in."""
    assert _header_reads(LITOLFF, page, system, on=True) == _header_reads(LITOLFF, page, system, on=False)
