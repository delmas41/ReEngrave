"""ROADMAP 2.616 (STAGED GATHER, `page_sizes.gather_page_sizes` right after the page head read, flag `OMR_PAGE_FILES_ITS_OWN_SIZES`, default ON since 2026-12-22).
THIS PAGE'S OWN SIZES, MEASURED ONCE AND FILED FOR EVERY READER.

The rule (Sean 2026-12-21: *"a notehead of a particular type, any particular symbol, generally Should have a relatively predictable [size]"*; *"I was not
saying that hollow and black no hands [noteheads] were the same size"*): each page prints its own sizes; a black head's, a half note's head's and a whole
note's head's width and height are read off this page's own clean lone heads of that kind, in its own staff spaces, with their count and spread. Never a
size from another publisher, never a ratio carried between kinds, never a box's size; too few clean heads of a kind is "cannot tell".

Controls are REAL (CLAUDE rule 7), `fixtures/page_sizes_2_616/` (`make_fixture.py` there, run on the lane's page-wide rebuilds of the saved gathered
records): crops of the page ink round every notehead the page head read holds inside the staff on the Litolff full-size page 7, the Breitkopf page 4 and
the pocket Litolff page 1, each head's row moved into its crop, and the whole page's own result. No record, no gather, no PDF."""
from __future__ import annotations

import json
import pathlib

import numpy as np
import pytest

from tools.omr.staged import page_sizes as SZ

HERE = pathlib.Path(__file__).parent / "fixtures" / "page_sizes_2_616"
DOC = json.loads((HERE / "controls.json").read_text())
CROPS = np.load(HERE / "crops.npz")


def _ink(h):
    rows, w = h["shape"]
    return np.unpackbits(CROPS[h["name"]], axis=1)[:, :w].astype(bool)


def _rows(page, keep=None):
    out = []
    for h in DOC["pages"][page]["heads"]:
        if keep is not None and not keep(h):
            continue
        r = SZ.measure_page(_ink(h), [h])[0]
        out.append(r)
    return out


def test_each_crop_reads_what_the_whole_page_read():
    """The crop holds everything the measure looks at: every head's reading off its crop is its reading off the whole page."""
    for page, P in DOC["pages"].items():
        for h in P["heads"]:
            r = SZ.measure_page(_ink(h), [h])[0]
            want = h["page_row"]
            assert bool(r.get("ok")) == bool(want["ok"]) and r.get("why") == want["why"], (page, h["name"], r.get("why"), want)
            if want["ok"]:
                assert r["w_sp"] == pytest.approx(want["w_sp"], abs=1e-6) and r["h_sp"] == pytest.approx(want["h_sp"], abs=1e-6)


def test_full_size_litolff_a_half_notes_head_is_bigger_than_a_black_head():
    """Litolff full size p7: half note heads TALLER and WIDER than black heads, each on enough clean heads to say so."""
    s = SZ.summarize(_rows("fs_7"))
    b, h = s["black"], s["half"]
    assert b["width_state"] == "read" and h["width_state"] == "read" and h["height_state"] == "read"
    assert h["height_sp"]["median"] > 1.05 * b["height_sp"]["median"]
    assert h["width_sp"]["median"] > 1.03 * b["width_sp"]["median"]


def test_breitkopf_a_half_notes_head_is_wider_not_taller():
    """Breitkopf p4: the half note's head is WIDER than the black head, and about as tall -- the two publishers differ, so no ratio travels."""
    s = SZ.summarize(_rows("br_4"))
    b, h = s["black"], s["half"]
    assert h["width_state"] == "read" and h["height_state"] == "read"
    assert h["width_sp"]["median"] > 1.08 * b["width_sp"]["median"]
    assert abs(h["height_sp"]["median"] / b["height_sp"]["median"] - 1.0) < 0.05


def test_too_few_hollow_heads_is_cannot_tell():
    """The pocket page 1 has no clean half note head: cannot tell. Breitkopf p4's nine clean half note heads cut to five: cannot tell."""
    s = SZ.summarize(_rows("pk_1"))
    assert s["half"]["width_state"] == "cannot_tell" and s["half"]["n"] < SZ.MIN_MARKS
    assert s["black"]["width_state"] == "read"
    half = [h for h in DOC["pages"]["br_4"]["heads"] if h["kind"] == "half" and h["page_row"]["ok"]]
    assert len(half) >= SZ.MIN_MARKS
    five = {h["name"] for h in half[:5]}
    s5 = SZ.summarize(_rows("br_4", keep=lambda h: h["kind"] != "half" or h["name"] in five))
    assert s5["half"]["n"] == 5 and s5["half"]["width_state"] == "cannot_tell" and s5["half"]["height_state"] == "cannot_tell"


def _ok_heads(page, kind):
    return [h for h in DOC["pages"][page]["heads"] if h["kind"] == kind and h["page_row"]["ok"]]


def test_the_size_is_the_inks_never_the_boxs():
    """A box says where to look; the size is read from the ink. Paper where the ink was (the box kept) gives no size; the head's ink drawn bigger
    (the box kept) reads bigger. Each fails if the size were taken from the box."""
    for page in ("fs_7", "br_4"):
        for h in _ok_heads(page, "black")[:10] + _ok_heads(page, "half")[:5]:
            ink = _ink(h).copy()
            x0, y0, x1, y1 = (int(round(v)) for v in h["box"])
            ink[max(0, y0):y1 + 1, max(0, x0):x1 + 1] = False
            r = SZ.measure_page(ink, [h])[0]
            assert not r.get("ok"), (page, h["name"], r)
    grown = 0
    for h in _ok_heads("fs_7", "half")[:8]:
        ink = _ink(h)
        cy, cx = h["cy"], h["cx"]
        yy, xx = np.mgrid[0:ink.shape[0], 0:ink.shape[1]]
        f = 1.12
        src = ink[np.clip(np.round(cy + (yy - cy) / f).astype(int), 0, ink.shape[0] - 1), np.clip(np.round(cx + (xx - cx) / f).astype(int), 0, ink.shape[1] - 1)]
        lines = [cy + (y - cy) * f for y in h["lines"]]
        h2 = dict(h, lines=lines, thick_px=(h["thick_px"] or 0) * f)
        r0 = SZ.measure_page(ink, [h])[0]
        r1 = SZ.measure_page(src, [h2])[0]
        if r1.get("ok"):
            # the page drawn 12% bigger, staff with it: the head is the same size in staff spaces; its px width grew though its box did not
            assert r1["w_px"] > r0["w_px"] * 1.06
            assert r1["w_sp"] == pytest.approx(r0["w_sp"], rel=0.06)
            grown += 1
    assert grown >= 4


def test_flag_is_on_by_default(monkeypatch):
    monkeypatch.delenv(SZ.ENV, raising=False)
    assert SZ.enabled()
    for off in ("0", "false", "no", "off", ""):
        monkeypatch.setenv(SZ.ENV, off)
        assert not SZ.enabled()
    monkeypatch.setenv(SZ.ENV, "0")
    assert SZ.gather_page_sizes(None, None, (), {}, None) is None
    SZ.file_document(None)          # OFF: never touches the log
    monkeypatch.setenv(SZ.ENV, "1")
    assert SZ.enabled()
    monkeypatch.delenv(SZ.HOLLOW_BOUND_ENV, raising=False)
    assert SZ.hollow_bound_enabled()
    monkeypatch.setenv(SZ.HOLLOW_BOUND_ENV, "0")
    assert not SZ.hollow_bound_enabled()


class _Page:
    page_index = 7
    binary = np.ones((4, 4), np.uint8)


class _Pws:
    page = _Page()
    staves = ()


def test_filed_once_per_kind_with_count_and_spread_and_pooled_on_the_document(monkeypatch):
    """With the flag on, the page files one `Q.PAGE_SIZE` row per kind: an observation where the page holds enough clean heads, an abstention with its
    count where not; the document pools every page's heads of a kind. `size_of` reads the page first, the document second."""
    from tools.omr.staged import record as R
    monkeypatch.setenv(SZ.ENV, "1")
    pages = {7: _rows("fs_7"), 4: _rows("br_4", keep=lambda h: h["kind"] != "half" or h["name"] in
                                          {x["name"] for x in _ok_heads("br_4", "half")[:3]})}
    log = R.Log()
    for p, rows in pages.items():
        pg = type("P", (), dict(page_index=p, binary=np.ones((4, 4), np.uint8)))()
        pws = type("W", (), dict(page=pg, staves=()))()
        monkeypatch.setattr(SZ, "head_list", lambda *a, **k: [])
        monkeypatch.setattr(SZ, "measure_page", lambda ink, heads, thick_of=None, _r=rows: _r)
        SZ.gather_page_sizes(log, pws, (), {}, object())
    SZ.file_document(log)
    obs7 = {r.value: r.detail for r in log.rows(R.Q.PAGE_SIZE, R.page(7))}
    ref7 = {r.detail["kind"] for r in log.refusals(R.Q.PAGE_SIZE, R.page(7))}
    assert set(obs7) == {"black", "half"} and ref7 == {"whole"}
    assert obs7["half"]["n"] >= SZ.MIN_MARKS and obs7["half"]["height_sp"]["n"] == obs7["half"]["n"]
    ref4 = {r.detail["kind"]: r.detail for r in log.refusals(R.Q.PAGE_SIZE, R.page(4))}
    assert ref4["half"]["n"] == 3 and len(ref4["half"]["values"]) == 3
    doc = {r.value: r.detail for r in log.rows(R.Q.PAGE_SIZE, R.DOCUMENT)}
    assert doc["half"]["n"] == obs7["half"]["n"] + 3 and doc["half"]["pages"] == [4, 7]
    got, src = SZ.size_of(log, 4, "half")
    assert src == "document" and got["n"] == doc["half"]["n"]
    got, src = SZ.size_of(log, 7, "half")
    assert src == "page"
    assert SZ.size_of(log, 7, "whole") == (None, "cannot_tell")


# ── r3, the first reader: beyond the staff a half note's head is one head while no taller than this page's own half-note heads ──────────────────
# REAL pixels (`fixtures/page_sizes_2_616/far_heads.*`, made by `mk_far_fixture.py` in the lane's scratch from the 600 dpi page render the far-head
# reader reads): full-size Litolff pp 3 and 7. FIXED: six half notes on ledger lines his (carried, provisional) full-size bar truth places where the
# page's bound reads them (Probe BA pass 2: three a step off today, three abstaining) -- each refused "too tall" today at 1.37-1.44 sp. KEPT REFUSED:
# three heads whose ink grows past the page's bound into a neighbour (two heads' ink). KEPT RIGHT: 7/0/1/2/2, right today on its box and read on its ink.
FAR = json.loads((HERE / "far_heads.json").read_text())
FARZ = np.load(HERE / "far_heads.npz")
FIXED = ["glyph/3/0/1/2/2", "glyph/3/0/4/8/1", "glyph/7/0/5/10/2", "glyph/3/0/1/5/9", "glyph/7/1/1/11/1", "glyph/7/1/7/10/1"]
STAY = ["glyph/3/1/2/4/14", "glyph/7/0/2/2/6", "glyph/7/0/3/2/1"]


def _far(key, height=None):
    from tools.omr.annotate import ledger_grid as lg
    from tools.omr.staged import head_extent as HE
    m = next(m for m in FAR if m["key"] == key)
    with HE.page_head_height(height):
        return lg.head_ink_box(FARZ[m["name"]], m["box"], m["sp"]), m


@pytest.mark.parametrize("key", FIXED)
def test_a_half_note_head_as_tall_as_the_page_prints_is_one_head(key):
    today, m = _far(key)
    assert not today["ok"] and today["why"] == "too_tall"                 # the control FAILS today: the black-head bound refuses it
    assert today == {**today, **{k: v for k, v in m["whole_page_today"].items() if k != "height_sp"}}   # the crop reads as the whole page did
    got, _ = _far(key, m["page_height"])
    assert got["ok"] and got["height_sp"] <= m["page_height"]


@pytest.mark.parametrize("key", STAY)
def test_two_heads_ink_stays_refused_under_the_pages_bound(key):
    got, m = _far(key, m_h := next(m["page_height"] for m in FAR if m["key"] == key))
    assert not got["ok"] and "too_tall" in got["why"] and got["height_sp"] > m_h * 0.98


def test_the_bound_is_in_force_only_for_the_read_and_never_below_today():
    from tools.omr.staged import head_extent as HE
    assert HE.max_ink_height_spaces() == HE.MAX_INK_HEIGHT_SPACES and HE.trim_height_slack_spaces() is None
    with HE.page_head_height(1.7):
        assert HE.max_ink_height_spaces() == 1.7 and HE.trim_height_slack_spaces() == pytest.approx(1.85)
    assert HE.max_ink_height_spaces() == HE.MAX_INK_HEIGHT_SPACES


def test_the_page_height_comes_from_its_own_row_only(monkeypatch):
    """`far_hollow_height`: reader off -> None; ON (unset) -> the page's half row p95 + its staff line; a page whose half row is an abstention -> None (today's)."""
    from tools.omr.staged import record as R
    monkeypatch.setenv(SZ.ENV, "1")
    log = R.Log()
    for p, keep in ((7, None), (4, lambda h: h["kind"] != "half" or h["name"] in {x["name"] for x in _ok_heads("br_4", "half")[:3]})):
        rows = _rows("fs_7" if p == 7 else "br_4", keep=keep)
        pg = type("P", (), dict(page_index=p, binary=np.ones((4, 4), np.uint8)))()
        st = type("St", (), dict(line_thickness_px=7.0, line_ys=[0.0, 31.0, 62.0, 93.0, 124.0]))()
        pws = type("W", (), dict(page=pg, staves=(st,)))()
        monkeypatch.setattr(SZ, "head_list", lambda *a, **k: [])
        monkeypatch.setattr(SZ, "measure_page", lambda ink, heads, thick_of=None, _r=rows: _r)
        SZ.gather_page_sizes(log, pws, (), {}, object())
    monkeypatch.setenv(SZ.HOLLOW_BOUND_ENV, "0")
    assert SZ.far_hollow_height(log, 7) is None
    monkeypatch.delenv(SZ.HOLLOW_BOUND_ENV, raising=False)
    half = {r.value: r.detail for r in log.rows(R.Q.PAGE_SIZE, R.page(7))}["half"]
    assert SZ.far_hollow_height(log, 7) == pytest.approx(half["height_sp"]["p95"] + 7.0 / 31.0, abs=1e-3)
    assert SZ.far_hollow_height(log, 4) is None
    assert SZ.far_hollow_height(log, 9) is None
