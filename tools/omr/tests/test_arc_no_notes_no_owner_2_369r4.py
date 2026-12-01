"""ROADMAP 2.369 r4 (C) -- a staff with no notes along the arc cannot own it (flag `OMR_ARC_NO_NOTES_NO_OWNER`, default OFF). STAGED ADJUDICATE.

Control from a REAL judged mark (CLAUDE rule 7): Sean's Brahms tile 7 (2026-11-29, a slur), p21 run with ends (1204.8, 1850.2) -> (1693.0, 1925.9), placed
on staff 21/0/5, which holds only whole rests there. The notehead boxes filed under that staff along the arc (`glyph/21/0/5/0/2`, `1/1`, `1/2`, `1/4`)
are the staff ABOVE's notes, which ADJUDICATE relocated or refused as this staff's -- the binder's own "a note of this staff" test leaves none, so both
ends read "system edge". The never: one read note of the staff anywhere along the arc keeps it on its staff.
"""
from __future__ import annotations

import os
from unittest import mock

from tools.omr.staged import page_arc_bind as PB

RUN = {"ends": [[1204.8, 1850.2, 31.0], [1693.0, 1925.9, -7.2]], "core_ends": [[1204.8, 1850.2], [1693.0, 1925.9]], "space_page_px": 27.5,
       "thickness_spaces": 0.375, "staff": [0, 5], "points": [[1204.8, 1850.2], [1450.0, 1905.0], [1693.0, 1925.9]]}
#: real boxes of the staff's own read notes nearest the arc on Brahms p21 staff 21/0/5 -- none along it (the next note stands past its right end)
D = PB.curve_detail(RUN, 27.5)


def test_flag_default_off():
    with mock.patch.dict(os.environ, {}, clear=False):
        os.environ.pop(PB.ENV_NO_NOTES_NO_OWNER, None)
        assert not PB.no_notes_no_owner_enabled()


def test_no_note_along_brahms_7():
    assert PB.no_notes_along([], D)
    # the staff's whole rests are no notes; a note well past the ends (more than a head's width) is not along it
    assert PB.no_notes_along([[1900.0, 1960.0, 1935.0, 1990.0], [1000.0, 1960.0, 1035.0, 1990.0]], D)


def test_a_note_along_the_arc_keeps_it_home():
    # the staff ABOVE's note glyph/21/0/5/1/4 (box as filed) -- were it this staff's read note, the arc would stay
    assert not PB.no_notes_along([[1424.6675, 1788.0, 1458.245, 1815.195]], D)
    # a note just past the right end, within a head's look-behind (1.6 spaces), counts as along it
    assert not PB.no_notes_along([[1710.0, 1900.0, 1740.0, 1930.0]], D)
