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
