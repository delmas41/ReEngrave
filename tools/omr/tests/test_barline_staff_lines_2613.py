"""ROADMAP 2.613 -- a barline's staff lines are the staff's own five lines where the barline stands, never the staff's one page-wide height
(STAGED GATHER, `barline_ink`, switch `OMR_BARLINE_STAFF_LINES_WHERE_IT_STANDS`, default OFF).

Every case is cut from the pipeline's own page binary: a strip one staff tall (four spaces past its lines each way) and twelve spaces wide
round one barline, with that staff's page-wide heights (`PageStaff.line_ys`), the lines of the bar the barline stands in (the cell's own grid),
and the lines printed there (read off the crop sheet by eye, Probe AZ's `slips_sheet` and this lane's `contact_sheet`). Four are barlines whose
re-measure slipped a space (Brahms p1 staves 26 and 24; full-size Litolff p5 staves 16 and 15), two are barlines that were right and must not
move (the two closest to the bound: Brahms p4 staff 21, full-size Litolff p1 staff 1). Full-size truth is CARRIED from his pocket answers and
PROVISIONAL; these are the print's lines, not a score.

Each rule is shown to FAIL where it should: with the switch off the four slipped cases land a space off the printed lines (that is the control
failing on today's reader), with it on they land on them; the two right cases are the same answer with the switch on or off.
"""
from __future__ import annotations

import json
import pathlib
from types import SimpleNamespace

import numpy as np
import pytest

from tools.omr.staged import barline_ink as BI

DATA = pathlib.Path(__file__).with_name("data_barline_staff_lines_2613.npz")
SLIPPED = ["br_p1_s26_x4975", "br_p1_s24_x5508", "fs_p5_s16_x4993", "fs_p5_s15_x4737"]
RIGHT = ["br_p4_s21_x671", "fs_p1_s1_x1101"]


def _case(name):
    z = np.load(DATA)
    meta = json.loads(str(z["meta"]))[name]
    h, w = meta["shape"]
    ink = np.unpackbits(z[name])[: h * w].reshape(h, w).astype(bool)
    return ink, meta


def _page(ink, meta):
    """The page `page_pieces` is called on: one staff at its page-wide heights, one barline, one cell holding the bar's own lines."""
    h, w = ink.shape
    st = SimpleNamespace(staff_index=meta["staff"], system_index=0, line_ys=list(meta["page_wide"]), line_spacing_px=meta["sp"],
                         top_y=meta["page_wide"][0], bottom_y=meta["page_wide"][4])
    pws = SimpleNamespace(page=SimpleNamespace(binary=np.where(ink, 0, 255).astype(np.uint8)), staves=[st],
                          barlines=[SimpleNamespace(system_index=0, x=meta["x"])])
    cell = SimpleNamespace(staff_index=meta["staff"], bbox_page_px=(0, 0, w, h), upscale_factor=1.0, staff_line_ys_canonical=list(meta["own"]))
    return pws, {meta["staff"]: (0, 0)}, [cell]


def _pieces(name, on, monkeypatch):
    ink, meta = _case(name)
    pws, local, cells = _page(ink, meta)
    if on:
        monkeypatch.setenv(BI.ENV_WHERE_IT_STANDS, "1")
    else:
        monkeypatch.delenv(BI.ENV_WHERE_IT_STANDS, raising=False)
    got = BI.page_pieces(pws, local, None, cells).get(meta["staff"], [])
    return got, meta


def _dev(lines, meta):
    return max(abs(a - b) for a, b in zip(lines, meta["printed"]))


class TestTheSwitch:
    def test_default_off(self, monkeypatch):
        monkeypatch.delenv(BI.ENV_WHERE_IT_STANDS, raising=False)
        assert not BI.where_it_stands_enabled()

    @pytest.mark.parametrize("v", ["1", "true", "yes", "on"])
    def test_on_values(self, monkeypatch, v):
        monkeypatch.setenv(BI.ENV_WHERE_IT_STANDS, v)
        assert BI.where_it_stands_enabled()

    @pytest.mark.parametrize("v", ["", "0", "false", "no", "off"])
    def test_other_values_stay_off(self, monkeypatch, v):
        monkeypatch.setenv(BI.ENV_WHERE_IT_STANDS, v)
        assert not BI.where_it_stands_enabled()


class TestTheSlippedBarlines:
    @pytest.mark.parametrize("name", SLIPPED)
    def test_today_the_staff_lines_land_a_space_off_the_printed_lines_the_control_can_fail(self, name, monkeypatch):
        ink, meta = _case(name)
        from tools.omr.staged import clef_pagewide as CP
        today = CP.local_lines(ink, meta["page_wide"], meta["sp"], meta["x"])
        assert _dev(today, meta) > 0.75 * meta["sp"]          # one space off (0.9-1.0 in the real cases)

    @pytest.mark.parametrize("name", SLIPPED)
    def test_started_from_the_bars_own_lines_they_land_on_the_printed_lines(self, name, monkeypatch):
        ink, meta = _case(name)
        monkeypatch.setenv(BI.ENV_WHERE_IT_STANDS, "1")
        own = BI.bar_own_lines(_page(ink, meta)[2], meta["staff"], meta["x"])
        got = BI.lines_where_it_stands(ink, meta["page_wide"], meta["sp"], meta["x"], own)
        assert _dev(got, meta) <= 0.1 * meta["sp"]
        # the five lines move together from the bar's own lines (one shift for all), never a line moved alone
        assert np.ptp(np.array(got) - np.array(own)) < 1e-9

    @pytest.mark.parametrize("name", SLIPPED)
    def test_the_switch_off_files_today_the_switch_on_files_the_mended_barline(self, name, monkeypatch):
        off, meta = _pieces(name, False, monkeypatch)
        on, _ = _pieces(name, True, monkeypatch)
        assert on, "the mended call must see the barline cross the staff"
        printed_top = meta["printed"][0]
        # the mended rule's ends stand on the staff, not a space beside it
        top_on, bot_on = on[0]["rules"][0][2], on[0]["rules"][0][3]
        assert top_on <= printed_top and bot_on >= meta["printed"][4]
        if off:
            assert abs(off[0]["rules"][0][2] - top_on) > 0.5 * meta["sp"] or abs(off[0]["rules"][0][3] - bot_on) > 0.5 * meta["sp"]
        assert [round(v, 1) for v in on[0]["lines"]] != [round(v, 1) for v in off[0]["lines"]] if off else True

    def test_brahms_p1_staff_26_is_not_seen_crossing_the_staff_today(self, monkeypatch):
        off, _ = _pieces("br_p1_s26_x4975", False, monkeypatch)
        assert off == []
        on, _ = _pieces("br_p1_s26_x4975", True, monkeypatch)
        assert len(on) == 1 and len(on[0]["rules"]) == 1


class TestTheBarlinesThatWereRight:
    @pytest.mark.parametrize("name", RIGHT)
    def test_the_same_pieces_with_the_switch_on_or_off(self, name, monkeypatch):
        off, meta = _pieces(name, False, monkeypatch)
        on, _ = _pieces(name, True, monkeypatch)
        assert off and on == off

    @pytest.mark.parametrize("name", RIGHT)
    def test_their_lines_stand_on_the_printed_lines_today_and_are_not_moved(self, name, monkeypatch):
        ink, meta = _case(name)
        monkeypatch.setenv(BI.ENV_WHERE_IT_STANDS, "1")
        from tools.omr.staged import clef_pagewide as CP
        today = CP.local_lines(ink, meta["page_wide"], meta["sp"], meta["x"])
        own = BI.bar_own_lines(_page(ink, meta)[2], meta["staff"], meta["x"])
        got = BI.lines_where_it_stands(ink, meta["page_wide"], meta["sp"], meta["x"], own)
        assert got == today
        assert _dev(today, meta) <= 0.1 * meta["sp"]
        # the bound sits well clear: these are the right calls nearest the bar's own lines, the slipped ones stand 0.8 and more from them
        assert max(abs(a - b) for a, b in zip(today, own)) <= 0.25 * meta["sp"]


class TestNoBarsOwnLines:
    def test_with_no_cells_the_answer_is_todays_even_with_the_switch_on(self, monkeypatch):
        ink, meta = _case("br_p1_s24_x5508")
        pws, local, _ = _page(ink, meta)
        monkeypatch.delenv(BI.ENV_WHERE_IT_STANDS, raising=False)
        off = BI.page_pieces(pws, local, None, None)
        monkeypatch.setenv(BI.ENV_WHERE_IT_STANDS, "1")
        assert BI.page_pieces(pws, local, None, None) == off
        assert BI.page_pieces(pws, local, None, []) == off

    def test_a_cell_with_no_five_line_grid_is_no_bars_own_lines(self):
        c = SimpleNamespace(staff_index=3, bbox_page_px=(0, 0, 100, 100), upscale_factor=1.0, staff_line_ys_canonical=[1, 2, 3])
        assert BI.bar_own_lines([c], 3, 50.0) is None

    def test_the_cell_holding_x_else_the_nearest_of_that_staff(self):
        a = SimpleNamespace(staff_index=3, bbox_page_px=(0, 10, 100, 90), upscale_factor=2.0, staff_line_ys_canonical=[0, 10, 20, 30, 40])
        b = SimpleNamespace(staff_index=3, bbox_page_px=(100, 10, 200, 90), upscale_factor=2.0, staff_line_ys_canonical=[2, 12, 22, 32, 42])
        o = SimpleNamespace(staff_index=4, bbox_page_px=(100, 10, 200, 90), upscale_factor=2.0, staff_line_ys_canonical=[8, 18, 28, 38, 48])
        assert BI.bar_own_lines([a, b, o], 3, 60.0) == [10.0, 15.0, 20.0, 25.0, 30.0]
        assert BI.bar_own_lines([a, b, o], 3, 150.0) == [11.0, 16.0, 21.0, 26.0, 31.0]
        assert BI.bar_own_lines([a, b, o], 3, 230.0) == [11.0, 16.0, 21.0, 26.0, 31.0]
        assert BI.bar_own_lines([a, b, o], 9, 60.0) is None
