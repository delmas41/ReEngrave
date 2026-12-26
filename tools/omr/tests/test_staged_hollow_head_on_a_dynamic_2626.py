"""ROADMAP 2.626 (flag `OMR_HOLLOW_HEAD_ON_A_DYNAMIC_KEEPS_ITS_RING`, built OFF, now default ON): A NOTEHEAD THAT TOUCHES A DYNAMIC KEEPS ITS OWN INK.
STAGED ADJUDICATE `notehead_precision._on_a_dynamic_letter_refusal` (+ `closed_ring_of_its_own`, `_hollow_ring_kept`).

Sean 2026-12-02: *"My gut is that it should go to whichever symbol would be harder to read without the ink. Since words are pretty easy
to read, I think they should give up the ink?"* and "Yes" to: where a dynamic's ink runs into a notehead, the touching ink is the
NOTE's. OURS: a head the detector names hollow whose own ink closes a ring round paper keeps it; never a letter's tail or hook (no
closed ring), never a `p`'s bowl (the bulk of the letter's ink), a worn open ring stays as today.

EVERY CONTROL IS BUILT FROM THE REAL MARK'S PIXELS (`fixtures/hollow_head_on_a_dynamic_2626.npz`, page-raster crops; the JSON beside it
says which mark and who judged it): the GATHER measures are recomputed here from those pixels by GATHER's own functions
(`head_letter_ink`, `head_interior_white`), filed as the rows the pipeline files, and the decision is run. The page's own head size is
the value `Q.PAGE_SIZE` filed for that page in the saved record.
"""
from __future__ import annotations

import json
import pathlib

import numpy as np
import pytest

from tools.omr.staged import adjudicate
from tools.omr.staged import adjudicators  # noqa: F401
from tools.omr.staged import gather as G
from tools.omr.staged import record as R
from tools.omr.staged.adjudicators import notehead_precision as NP
from tools.omr.staged.record import Log, Outcome, Q, READERS
from tools.omr.tests.test_staged_notehead_precision import CELL, _cell_geometry, _verdict

FIX = pathlib.Path(__file__).parent / "fixtures"
_Z = np.load(FIX / "hollow_head_on_a_dynamic_2626.npz")
MARKS = {m["key"]: m for m in json.loads((FIX / "hollow_head_on_a_dynamic_2626.json").read_text())}
ENV = NP.HOLLOW_HEAD_ON_A_DYNAMIC_ENV
#: a cell box wide enough that no edge rule reaches the crop (the crops are in their own page-px frame)
BIG_CELL = [-2000.0, -2000.0, 4000.0, 4000.0]


def _pixels(key):
    shp = tuple(int(v) for v in _Z[key + "__shape"])
    return np.unpackbits(_Z[key])[:shp[0] * shp[1]].reshape(shp).astype(bool)


def _measured(key, letter_key=None):
    """GATHER's own measures, recomputed from the real pixels: (disc, letter share, head in letter) off the letter mark's crop, and the
    enclosed hole off the head mark's crop."""
    m = MARKS[key]
    lm = MARKS[letter_key or key]
    disc = share = on = None
    if lm.get("letter_box"):
        ink = _pixels(lm["key"])
        hb, lb = lm["head_box"], lm["letter_box"]
        got = G.head_letter_ink((ink * 255).astype(np.uint8), hb, lb, lm["sp"])
        disc, share = got["disc_spaces"], got["letter_ink_share"]
        ix = max(0.0, min(hb[2], lb[2]) - max(hb[0], lb[0])) * max(0.0, min(hb[3], lb[3]) - max(hb[1], lb[1]))
        on = ix / ((hb[2] - hb[0]) * (hb[3] - hb[1]))
    hp = _pixels(key)
    b = m["head_box"]
    iw = G.head_interior_white(np.where(hp, 0, 255).astype(np.uint8), (b[0], b[1], b[2] - b[0], b[3] - b[1]))
    return disc, share, on, iw


def _decide(key, *, letter_key=None, cls=None, page_size=True, on_switch=None, monkeypatch=None):
    if on_switch is None:
        monkeypatch.setenv(ENV, "0")        # the old reader (LANDED ON 2026-12-24: unset is ON)
    else:
        monkeypatch.setenv(ENV, on_switch)
    m = MARKS[key]
    lm = MARKS[letter_key or key]
    disc, share, on, iw = _measured(key, letter_key)
    cls = cls or m["cls"]
    log = Log()
    _cell_geometry(log, cell_box=BIG_CELL)
    g = R.glyph(CELL.page, CELL.system, CELL.staff, CELL.cell, 0)
    hb = [float(v) for v in lm["head_box"]]
    log.observe(g, Q.GLYPH_BOX, (cls, 200.0, 200.0, 140.0, 100.0), reader=READERS.DETECTOR, frame="cell:0", score=0.4,
                category="notehead", bbox_page_px=hb)
    log.observe(g, Q.NOTEHEAD_CLASS, cls, reader=READERS.DETECTOR, frame="cell:0", score=0.4)
    log.observe(g, Q.GLYPH_CONF, 0.4, reader=READERS.DETECTOR, frame="cell:0", score=0.4)
    log.observe(g, Q.NOTEHEAD_STAFF_POSITION, 4.0, reader=READERS.GEOMETRY, frame="cell:0")
    log.observe(g, Q.NOTEHEAD_LETTER_INK, disc, reader=READERS.CV_NOTEHEAD_LETTER_INK, frame="page", letter_ink_share=share,
                head_in_letter=round(on, 3), letter="glyph/0/0/1/0/0", letter_class=lm["letter_class"],
                letter_w_spaces=lm["letter_w_spaces"], letter_h_spaces=lm["letter_h_spaces"], head_box_page=hb, sp=lm["sp"])
    log.observe(g, Q.NOTEHEAD_INK, 0.6, reader=READERS.CV_NOTEHEAD_INK, frame="cell:0", interior_white=iw)
    ps = m.get("page_half_size")
    if page_size and ps:
        log.observe(R.page(CELL.page), Q.PAGE_SIZE, "half", reader=READERS.PAGE_SIZES, frame="page", kind="half", n=9,
                    width_sp={"median": ps["width_sp"]}, height_sp={"median": ps["height_sp"]})
    log.freeze()
    adjudicate._ensure_decisions()
    adjudicate.run(log, order=(Q.NOTEHEAD_IS_NOT_A_NOTEHEAD,))
    return _verdict(log, g), (disc, share, on, iw)


@pytest.fixture(autouse=True)
def _pin_head_on_another_mark_off(monkeypatch):
    """As the 2026-10-09 tests: these fixtures stand at a system's first cell (ROADMAP 2.176's rule is not the question here)."""
    monkeypatch.setenv("OMR_HEAD_ON_ANOTHER_MARK", "0")


def test_the_fixture_reproduces_what_gather_filed():
    """The pixels are the marks: the measures recomputed here match the rows the pipeline filed (the saved records' values)."""
    for key, m in MARKS.items():
        f = m.get("filed")
        if not f:
            continue
        disc, share, _on, iw = _measured(key)
        assert abs(share - f["letter_ink_share"]) < 0.02, (key, share, f)
        assert abs(iw["hole_share"] - f["hole_share"]) < 0.01, (key, iw, f)
        assert abs(disc - f["disc"]) < 0.11, (key, disc, f)


@pytest.mark.parametrize("key", ["fs_3_0_3_11_5", "fs_9_1_2_8_9", "br_4_0_2_10_5"])
def test_a_hollow_head_touching_an_f_keeps_its_ring(key, monkeypatch):
    """Bassoon bar 94 and Clarinet bar 296 (full-size Litolff), Clarinet bar 69 (Brahms): half notes on his truth pages, lost today as
    the `f`'s stroke (their ring is 0.52-0.65 spaces thick, under the black-head cut). Today refused; with the switch, kept."""
    off, (disc, _s, _o, iw) = _decide(key, monkeypatch=monkeypatch)
    assert disc < NP.stroke_disc_cut(1.0) and iw["hole_share"] > 0
    assert off.value is True and off.reason == "on_a_dynamic_letter" and off.detail["why"] == "stroke_not_a_filled_head"
    on, _ = _decide(key, on_switch="1", monkeypatch=monkeypatch)
    assert on.outcome == Outcome.DECIDED and on.value is False and on.reason == "notehead", on
    sig = on.detail["dynamic_letter_signal"]
    assert sig["spared"] == "a_closed_ring_of_its_own" and sig["closed_ring"]["kept"] is True
    assert sig["closed_ring"]["page_size_from"] == "page"


def test_a_black_head_on_a_dynamic_is_decided_as_today(monkeypatch):
    """Litolff p3 `glyph/3/1/2/4/11`, a black head inside an `f` box (disc 1.26): kept today by the disc rule; the switch changes nothing."""
    off, _ = _decide("fs_3_1_2_4_11", monkeypatch=monkeypatch)
    on, _ = _decide("fs_3_1_2_4_11", on_switch="1", monkeypatch=monkeypatch)
    assert off.value is False and on.value is False and on.reason == off.reason == "notehead"
    assert "closed_ring" not in on.detail["dynamic_letter_signal"]


@pytest.mark.parametrize("key", ["br_4_0_3_10_6", "br_4_0_3_10_10", "fs_3_1_2_4_10"])
def test_a_letters_tail_or_hook_boxed_as_a_head_stays_refused(key, monkeypatch):
    """NEVER ink with no closed ring: the two Brahms half-head boxes on an `f`'s tail and a Litolff box on an `f`'s hook (no note on
    his truth pages there). Their enclosed hole is nothing; refused with the switch as without it."""
    on, (_d, _s, _o, iw) = _decide(key, on_switch="1", monkeypatch=monkeypatch)
    assert iw["hole_share"] == 0.0
    assert on.value is True and on.reason == "on_a_dynamic_letter" and on.detail["why"] == "stroke_not_a_filled_head"


@pytest.mark.parametrize("cls", ["noteheadBlackInSpace", "noteheadHalfInSpace"])
def test_a_p_bowl_stays_refused(cls, monkeypatch):
    """NEVER the bulk of a letter's ink: Sean 2026-10-09 (2.73 tile 10, pocket Litolff pdf p3): *"Not a note - dynamic p"*. As the
    detector named it, and named hollow (a detector can name a bowl either way): refused with the switch on."""
    on, (_d, share, _o, _iw) = _decide("pocket_2_0_2_1_12", cls=cls, on_switch="1", monkeypatch=monkeypatch)
    assert share >= NP.DYNAMIC_LETTER_BODY_SHARE
    assert on.value is True and on.reason == "on_a_dynamic_letter"


def test_the_body_guard_refuses_a_ring_that_holds_the_letters_body():
    """The guard alone, on real measures: the Bassoon 94 head's closed ring with the `p` bowl's letter share (0.61) is not kept; the same
    ring with its own share (0.19) is. Fails if the body guard is taken out of `closed_ring_of_its_own`."""
    m = MARKS["fs_3_0_3_11_5"]
    _disc, own_share, _on, iw = _measured("fs_3_0_3_11_5")
    _d2, bowl_share, _o2, _i2 = _measured("pocket_2_0_2_1_12")
    size = (m["page_half_size"]["width_sp"], m["page_half_size"]["height_sp"])
    kept = NP.closed_ring_of_its_own("half", iw["hole_share"], m["head_box"], m["sp"], own_share, size)
    body = NP.closed_ring_of_its_own("half", iw["hole_share"], m["head_box"], m["sp"], bowl_share, size)
    assert kept["kept"] is True and body["kept"] is False and body["holds_the_letters_body"] is True


def test_a_worn_open_ring_stays_as_today(monkeypatch):
    """Sean 2026-12-16 (a worn hollow head may stay open): Litolff p3 `glyph/3/0/3/4/0`, a half note whose slit runs out to a tie, hole
    0. Its own hole set in the Bassoon 94 head's place on the `ff` (the letter's measures are the Bassoon's): refused exactly as today,
    and the pure reading says not kept."""
    _d, _s, _o, iw = _measured("fs_3_0_3_4_0")
    assert iw["hole_share"] == 0.0 and iw["rows_share"] > 0.5
    m = MARKS["fs_3_0_3_4_0"]
    got = NP.closed_ring_of_its_own("half", iw["hole_share"], m["head_box"], m["sp"], 0.19,
                                    (m["page_half_size"]["width_sp"], m["page_half_size"]["height_sp"]))
    assert got["kept"] is False
    off, _ = _decide("fs_3_0_3_4_0", letter_key="fs_3_0_3_11_5", monkeypatch=monkeypatch)
    on, _ = _decide("fs_3_0_3_4_0", letter_key="fs_3_0_3_11_5", on_switch="1", monkeypatch=monkeypatch)
    assert off.value is True and on.value is True and on.detail["why"] == off.detail["why"] == "stroke_not_a_filled_head"


def test_no_page_size_is_cannot_tell(monkeypatch):
    """A page that filed no size of its own (nor the document): the floor cannot be set, so today's answer stands."""
    on, _ = _decide("fs_3_0_3_11_5", page_size=False, on_switch="1", monkeypatch=monkeypatch)
    assert on.value is True and on.reason == "on_a_dynamic_letter"


@pytest.mark.parametrize("val,want", [("1", True), ("true", True), ("on", True), ("yes", True), ("", True), ("banana", True),
                                      ("0", False), ("false", False), ("FALSE", False), ("no", False), ("off", False)])
def test_the_switch_is_a_deny_list(val, want, monkeypatch):
    """LANDED ON 2026-12-24 (ROADMAP 2.626): unset is ON; 0/false/no/off is the old reader."""
    monkeypatch.setenv(ENV, val)
    assert NP.hollow_head_on_a_dynamic_enabled() is want
    monkeypatch.delenv(ENV)
    assert NP.hollow_head_on_a_dynamic_enabled() is True
