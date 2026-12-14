"""ROADMAP 2.480: a clean head's ceiling from the page's own heads (flag OMR_FARHEAD_CLEAN_HEAD_BY_PAGE, default ON).
Controls are REAL pixels (benchmarks/far-head-short-read-2480/real_heads.npz): three Litolff p2 heads Sean's bar truth confirms as one note
(areas 1.47 / 1.54 / 1.64 sp2, above the old constant 1.45) and two fused blobs from p16 (1.86 / 2.10 sp2; NOT judged by Sean)."""
import pathlib
import numpy as np
import pytest
from tools.omr.annotate import far_head_reader as FH

Z = np.load(pathlib.Path(__file__).resolve().parents[3] / "benchmarks" / "far-head-short-read-2480" / "real_heads.npz")
#: the areas of every p2 head that passes each other test (Litolff p2, this tree)
P2_AREAS = [1.5, 1.49, 1.64, 1.57, 1.61, 1.56, 1.65, 1.59, 1.58, 1.6, 1.47, 1.54, 1.52, 1.53, 1.47]


def _measure(name, area_max=None):
    m = Z[name + "__meta"]
    box, sp, lines = tuple(m[:4]), float(m[4]), list(m[6:])
    return FH.measure_clean_head(Z[name + "__gray"], box, lines, sp, float(Z["p2_thickness"][0]), area_max=area_max)


SINGLES = sorted({k.split("__")[0] for k in Z.files if k.startswith("p2single")})
FUSED = sorted({k.split("__")[0] for k in Z.files if k.startswith("p16fused")})


@pytest.mark.parametrize("name", SINGLES)
def test_single_head_refused_by_constant_kept_by_page_ceiling(name):
    assert _measure(name)["reason"] == "area"                      # the control FAILS with the flag off
    ceil = FH.page_clean_ceiling(P2_AREAS)
    assert _measure(name, ceil)["ok"]


@pytest.mark.parametrize("name", FUSED)
def test_fused_blob_stays_refused(name):
    ceil = FH.page_clean_ceiling(P2_AREAS)
    assert not _measure(name, ceil)["ok"]


def test_ceiling_needs_the_minimum_and_flag_is_on_by_default(monkeypatch):
    assert FH.page_clean_ceiling(P2_AREAS[:FH.MIN_PAGE_SHAPE_HEADS - 1]) is None
    monkeypatch.delenv(FH.CLEAN_HEAD_BY_PAGE_ENV, raising=False)
    assert FH.clean_head_by_page_enabled()
    for off in ("0", "false", "no", "off", ""):
        monkeypatch.setenv(FH.CLEAN_HEAD_BY_PAGE_ENV, off)
        assert not FH.clean_head_by_page_enabled()
    monkeypatch.delenv(FH.CLEAN_HEAD_BY_PAGE_ENV, raising=False)
    assert 1.7 < FH.page_clean_ceiling(P2_AREAS) < 1.9
