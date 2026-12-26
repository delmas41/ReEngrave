"""ROADMAP 2.678 -- a detector box a hairline tall must be refused, never crash the page-wide ink reader.

The case is real: Brahms 1 (Breitkopf), page index 10, `glyph/10/1/4/4/6`, a detector `tie` box 378 px wide and 0.275 px tall lying along the
chord of the long slur over the held chord before the barline. Last night's full re-gather died on it (`zero-size array to reduction operation
minimum which has no identity`, `ink_shape_layer._free_reading`, STAGED GATHER, 2.653). The fixture is that page's own raw ink and its staff-line
ink, cut 580 x 240 px around the box (`data_ink_hairline_box_2_678.npz`). Nothing is drawn.
"""
import json
import os

import numpy as np

from tools.omr.staged import ink_shape_layer as L

_Z = np.load(os.path.join(os.path.dirname(__file__), "data_ink_hairline_box_2_678.npz"))
_META = json.loads(str(_Z["meta"]))


def _bits(key):
    h, w = _META["shape"]
    return np.unpackbits(_Z[key])[: h * w].reshape(h, w).astype(bool)


def _page():
    return L.PageInk(_bits("ink"), _bits("staff"), _META["sp"])


def test_the_real_hairline_tie_box_is_refused_not_a_crash():
    page = _page()
    r = L._free_reading(page, L.kind_of(_META["cls"]), _META["box"])
    assert r["verdict"] != L.READ and r["mask"] is None
    assert r["reason"] == L.NO_ROOM


def test_read_page_files_the_refusal_with_its_reason():
    page = _page()
    reading = L.read_page(page, [(_META["subject"], _META["cls"], _META["box"])], {})
    (m,) = reading.marks
    assert m.verdict != L.READ and m.reason == L.NO_ROOM


def test_the_same_box_given_a_normal_height_is_still_read_as_before():
    """The guard refuses only a box with no room: the same slur, boxed as the detector draws a real one, is read by its ink."""
    page = _page()
    x0, _, x1, _ = _META["box"]
    r = L._free_reading(page, L.kind_of(_META["cls"]), [x0, 100.0, x1, 120.0])
    assert r["reason"] != L.NO_ROOM


def test_a_hairline_beam_box_is_refused_not_given_the_first_bar_in_view():
    page = _page()
    r = L._free_reading(page, L.kind_of("beam"), _META["box"])
    assert r["verdict"] != L.READ and r["reason"] in (L.NO_ROOM, "no ink", "no thick bar here") and r["mask"] is None
