"""2.529: a staff on a page that bends is still found (OMR_STAFF_COURSE, OFF).

Synthetic bent staves pin the BEHAVIOUR and the nevers. They are mechanism
tests, not the control: the control is Mozart 40 pdf page 5 (a real scan, run by
the lane, not here).
"""

from __future__ import annotations

import numpy as np

from tools.omr.staff_detector import _course_match_staves, _staff_course_on


def _page(w=2000, h=700, staves=((100, 0), (300, 30), (500, 0)), sp=16, thick=3):
    """White page, a 5-line staff at each (top_y, drift_px_across_the_page)."""
    b = np.full((h, w), 255, dtype=np.uint8)
    for top, drift in staves:
        for k in range(5):
            for x in range(60, w - 60):
                y = int(round(top + k * sp + drift * (x / w)))
                b[y:y + thick, x] = 0
    return b


def test_flag_is_off_unless_set(monkeypatch):
    monkeypatch.delenv("OMR_STAFF_COURSE", raising=False)
    assert not _staff_course_on()
    monkeypatch.setenv("OMR_STAFF_COURSE", "1")
    assert _staff_course_on()
    monkeypatch.setenv("OMR_STAFF_COURSE", "0")
    assert not _staff_course_on()


def test_a_bent_staff_is_followed():
    b = _page()
    got = _course_match_staves(b, 16.0, [])
    assert len(got) == 3
    assert all(len(g) == 5 for g in got)


def test_never_a_second_staff_where_one_is_found():
    b = _page(staves=((100, 20),))
    found = [[100, 116, 132, 148, 164]]
    assert _course_match_staves(b, 16.0, found) == []


def test_never_from_fewer_than_five_lines():
    b = np.full((400, 2000), 255, dtype=np.uint8)
    for k in range(4):
        b[100 + 16 * k:103 + 16 * k, 60:1940] = 0
    assert _course_match_staves(b, 16.0, []) == []


def test_never_from_lines_that_stop_short():
    # a staff only a fifth of the page wide is not a staff by the strict pass's own length rule
    b = np.full((400, 2000), 255, dtype=np.uint8)
    for k in range(5):
        b[100 + 16 * k:103 + 16 * k, 60:400] = 0
    assert _course_match_staves(b, 16.0, []) == []


# ── the control: a REAL page (Mozart 40, Baerenreiter, pdf page 5) ───────────
# The fixture is the binarised page exactly as the finder sees it (600 dpi,
# deskewed; pixel-identical to the render: checked when it was cut). It is the
# WHOLE page, not the lower system: the finder calibrates on the page's dense
# staves (the comb floor is 0.30 x their median ink), and a crop of the lower
# system alone gets a lower floor and finds the ninth staff WITHOUT the flag --
# a different result from the page's, so it would not be a control.

import os
from pathlib import Path

from PIL import Image

from tools.omr.staff_detector import detect_staves
from tools.omr.types import PageImage

_FIXTURE = Path(__file__).parent / "fixtures" / "mozart40_p5_binary_page_2_529.png"


def _detect(flag: str, ends: str = ""):
    binary = np.array(Image.open(_FIXTURE).convert("L"))
    rgb = np.stack([binary] * 3, -1)
    old = os.environ.get("OMR_STAFF_COURSE")
    old_e = os.environ.get("OMR_STAFF_END_COURSE")
    os.environ["OMR_STAFF_COURSE"] = flag
    os.environ["OMR_STAFF_END_COURSE"] = ends
    try:
        return detect_staves(PageImage(Path("page.pdf"), 5, 600, rgb, binary)).staves
    finally:
        for name, val in (("OMR_STAFF_COURSE", old), ("OMR_STAFF_END_COURSE", old_e)):
            if val is None:
                os.environ.pop(name, None)
            else:
                os.environ[name] = val


def test_real_page_off_eight_on_nine_the_eight_unchanged():
    off = _detect("")
    on = _detect("1")
    lower_off = [s for s in off if s.system_index == 1]
    lower_on = [s for s in on if s.system_index == 1]
    assert len(off) == 17 and len(lower_off) == 8
    assert len(on) == 18 and len(lower_on) == 9
    # every staff found without the flag is found with it, within a pixel
    for s in off:
        assert any(len(t.line_ys) == 5 and max(abs(a - b) for a, b in zip(s.line_ys, t.line_ys)) <= 1
                   and t.system_index == s.system_index for t in on)
    # the ninth is where the print has it: the lowest staff, rows measured on the
    # page's own ink peaks (4713 4735 4756 4778 4799)
    ninth = max(lower_on, key=lambda s: s.line_ys[0])
    assert all(abs(a - b) <= 2 for a, b in zip(ninth.line_ys, [4713, 4735, 4756, 4778, 4799]))


def test_real_page_ends_follow_the_lines_to_the_barline():
    """Round 2 (OMR_STAFF_END_COURSE): the lower system's seven late staves start
    at the system's left stroke (x about 279-283 like the two that were right),
    the ninth ends at the right edge, and no staff that was right moves."""
    r1 = _detect("1")
    r2 = _detect("1", "1")
    assert len(r1) == len(r2) == 18
    moved = 0
    for a, b in zip(r1, r2):
        assert a.line_ys == b.line_ys and a.system_index == b.system_index
        if (a.x_start, a.x_end) != (b.x_start, b.x_end):
            moved += 1
            assert b.system_index == 1
        # an end already at the system's edge never moves
        if a.x_start <= 290:
            assert b.x_start == a.x_start
        if a.x_end >= 3640:
            assert b.x_end == a.x_end
    assert moved == 7
    lower = [s for s in r2 if s.system_index == 1]
    assert all(275 <= s.x_start <= 285 for s in lower)
    assert all(s.x_end >= 3640 for s in lower)


def test_end_flag_is_off_unless_set(monkeypatch):
    from tools.omr.staff_detector import _staff_end_course_on
    monkeypatch.delenv("OMR_STAFF_END_COURSE", raising=False)
    assert not _staff_end_course_on()
    monkeypatch.setenv("OMR_STAFF_END_COURSE", "1")
    assert _staff_end_course_on()
