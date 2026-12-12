"""ROADMAP 2.433 (STAGED GATHER): S1 the staff line claims its own ink first (`staff_line_claim`, flag `OMR_STAFF_LINE_CLAIM`, built OFF); S2 the beams
are read from the raw page less that claim (`beam_ink.from_raw` / `prepare(line_rows=...)`, flag `OMR_BEAMS_FROM_THE_RAW_PAGE`, built OFF, needs S1).

Controls are REAL pixels (CLAUDE rule 7): 2.430's boundary crops bc1-5 (`fixtures/staff_line_claim_2_433/`, made by
`benchmarks/staff-line-as-a-mark-2026-12/dev/make_fixture_2433.py` from the pages, lines measured on the whole page from the cells' own fits), and the
2.402 / 2.419 / 2.423 beam controls read again with S1+S2 (their crops carry no cell fits: a crop's lines are seeded where the eraser took ink across
the crop, then measured on the render by S1). The rule (Sean 2026-12-11): where a beam lies along a staff line the overlapping ink is the line's AND
the beam's; r2 (Sean 2026-12-11 *"Whichever gets us more right answers"*): it counts in the beam's thickness only where the beam needs it
(`OMR_BEAM_LINE_ONLY_WHERE_NEEDED`, ON under S2; 0 reads r1's "always"). No record, no gather, no PDF."""
from __future__ import annotations

import json
import pathlib

import numpy as np
import pytest

from tools.omr.staged import beam_ink as BI
from tools.omr.staged import staff_line_claim as SLC

FX = pathlib.Path(__file__).parent / "fixtures"
DOC = json.loads((FX / "staff_line_claim_2_433" / "controls.json").read_text())
CROPS = np.load(FX / "staff_line_claim_2_433" / "crops.npz")


def _u(a, w):
    return np.unpackbits(a, axis=1)[:, :w].astype(bool)


def _bc(name):
    c = DOC["crops"][name]
    h, w = c["shape"]
    return c, {k: _u(CROPS[name + "_" + k], w) for k in ("raw", "ink", "rows", "claim")}


def _crossing(raw, rows):
    """Render runs that hold some of a line's rows (and slack) but run past them: a mark crossing or lying along the line."""
    zone = BI._grow_rows(rows, SLC.SLACK_PX)
    out = np.zeros_like(raw)
    for x in range(raw.shape[1]):
        for a, b in BI._runs(raw[:, x]):
            z = zone[a:b, x]
            if z.any() and not z.all():
                out[a:b, x] = True
    return out


# ───────────────────────────── the flags ─────────────────────────────

def test_both_flags_are_built_off_and_s2_needs_s1(monkeypatch):
    monkeypatch.delenv(SLC.ENV, raising=False)
    monkeypatch.delenv(BI.RAW_ENV, raising=False)
    assert not SLC.enabled() and not BI.from_raw_enabled()
    monkeypatch.setenv(BI.RAW_ENV, "1")
    assert not BI.from_raw_enabled()                      # S2 alone reads nothing new
    monkeypatch.setenv(SLC.ENV, "1")
    assert SLC.enabled() and BI.from_raw_enabled()


def test_off_the_gather_files_nothing(monkeypatch):
    monkeypatch.delenv(SLC.ENV, raising=False)
    assert SLC.gather_staff_line_claim(None, None, (), {}) is None


# ───────────────────────────── S1: the line's own claim ─────────────────────────────

@pytest.mark.parametrize("name", sorted(DOC["crops"]))
def test_the_line_never_claims_a_crossing_marks_ink(name):
    """NEVER a mark's ink given to the line: the claim holds (almost) nothing of a run that is more than the line (<= 2 px of a crop: scan edge pixels).
    The control can fail: the cell eraser takes hundreds of such pixels in every crop."""
    c, a = _bc(name)
    cross = _crossing(a["raw"], a["rows"])
    assert (a["claim"] & cross).sum() <= 2, name
    assert (a["raw"] & ~a["ink"] & cross).sum() > 500, name


@pytest.mark.parametrize("name", sorted(DOC["crops"]))
def test_the_bare_line_is_claimed_at_its_own_thickness(name):
    """The line runs the whole width at its own thickness: the claim is only ever render ink in the line's rows and a pixel either side, and it holds
    most of the line's own rows (where nothing crosses)."""
    c, a = _bc(name)
    assert not (a["claim"] & ~a["raw"]).any()
    assert not (a["claim"] & ~BI._grow_rows(a["rows"], SLC.SLACK_PX)).any()
    bare = a["rows"] & a["raw"] & ~_crossing(a["raw"], a["rows"])
    assert (a["claim"] & bare).sum() >= 0.9 * bare.sum(), name


def test_the_row_carries_the_line_exactly():
    """encode / decode: the row's path and claimed columns give back the measured line, column for column."""
    rng = np.random.default_rng(0)
    raw = np.zeros((40, 300), dtype=bool)
    raw[18:21, :] = True                                   # a line, 3 px
    raw[19:22, 150:] = True                                # it steps down one pixel
    raw[8:30, 60:64] = True                                # a stem crosses it
    raw[10:24, 200:240] = True                             # a beam lies along it
    raw[18:21, rng.choice(300, 5)] = False                 # a few breaks in the scan
    m = SLC.model_line(raw, np.full(300, 19.0), 0, 10.0)
    assert m is not None
    ln = SLC.encode(m, 0)
    x0, top, bot = SLC.decode_path(ln)
    assert x0 == 0 and (top == m["top"]).all() and (bot == m["bot"]).all()
    rows, claim = SLC.masks([ln], raw)
    cols = claim.any(axis=0)
    assert (cols == m["claimed"]).all()
    assert not cols[60:64].any() and not cols[200:240].any()          # the stem's and the beam's columns stay theirs
    assert rows[:, 200:240].any(axis=0).all()                          # the line's rows run on under the beam


# ───────────────────────────── S2: the beams from the raw page ─────────────────────────────

def _s2(ink, raw, sp, t, rows=None, claim=None, claimed=None, letters=None, slashes=None):
    if rows is None:
        lines = crop_lines(ink, raw, sp)
        rows, claim = SLC.masks(lines, raw)
        lpx = SLC.thickness_px(lines)
    else:
        lpx = None
    ink2, (cl, le, sl) = BI.from_raw(ink, raw, rows, claim, lpx, (claimed, letters, slashes))
    return BI.prepare(ink2, sp, cl, raw=raw, t=t, letters=le, slashes=sl, line_rows=rows, line_px=lpx)


def crop_lines(ink, raw, sp):
    """A crop carries no cell fits: its lines are seeded where the eraser took ink across a quarter of the crop, then measured on the render by S1."""
    share = (raw & ~ink).mean(axis=1)
    groups = []
    for y in np.flatnonzero(share >= 0.25).tolist():
        if groups and y - groups[-1][-1] <= 1:
            groups[-1].append(y)
        else:
            groups.append([y])
    out = []
    for g in groups:
        m = SLC.model_line(raw, np.full(raw.shape[1], float(np.mean(g))), 0, sp)
        if m is not None:
            out.append(SLC.encode(m, 0))
    return out


def test_a_beam_along_a_line_holds_the_overlapping_rows():
    """Sean 2026-12-11 (bc3, Litolff p4, the tile he answered): the beam lies on top of the line; the overlapping ink is both marks' and counts in the
    beam's own thickness. S2: at the beam the band is one run with the line's rows inside it. Today (the eraser's rows, `restore_on_lines`) the line is
    taken out of the band there and the beam reads as two slivers -- the control fails on today's path."""
    c, a = _bc("bc3")
    sp = c["sp"]
    on = _s2(a["ink"], a["raw"], sp, None, a["rows"], a["claim"])
    today = BI.prepare(a["ink"], sp, raw=a["raw"])
    mx = c["mark_page_px"][0] - c["crop_page_px"][0]
    split = 0
    for x in range(mx - 6, mx + 7):
        line = np.flatnonzero(a["rows"][:, x] & a["raw"][:, x])
        line = line[np.abs(line - (c["mark_page_px"][1] - c["crop_page_px"][1])) < 0.6 * sp]
        held = on.band if on.band_whole is None else on.band_whole       # r2: the beam's CLAIM holds the overlap (its thickness may not)
        assert line.size and held[line, x].all(), x
        runs = [r for r in BI._runs(held[:, x]) if r[0] <= line.min() and r[1] > line.max()]
        assert len(runs) == 1 and runs[0][1] - runs[0][0] > line.size, x
        split += int(not today.band[line, x].all())
    assert split > 0


@pytest.mark.parametrize("name", sorted(DOC["crops"]))
def test_s2_never_drops_a_line_row_a_mark_shares(name):
    """Every render pixel in a line's rows that the line does not claim alone stays the page's ink for the beams; nothing in the band is taken out."""
    c, a = _bc(name)
    on = _s2(a["ink"], a["raw"], c["sp"], None, a["rows"], a["claim"])
    shared = a["raw"] & BI._grow_rows(a["rows"], SLC.SLACK_PX) & ~a["claim"]
    assert not (shared & ~on.ink).any()
    assert not (on.ink & a["claim"]).any()
    run = max(2, int(round(BI.ROW_RUN_MIN_SPACES * c["sp"])))
    held = on.band if on.band_whole is None else on.band_whole
    assert (held == BI._row_runs_at_least(on.ink & ~on.claimed, run)).all()
    assert not (on.band & ~held).any()                                   # r2 takes line rows out of the thickness only, never adds


def test_r1_always_reads_the_same_band_as_built(monkeypatch):
    """`OMR_BEAM_LINE_ONLY_WHERE_NEEDED=0` reads r1 ("always"): the band is the claim, nothing taken out."""
    monkeypatch.setenv(BI.NEEDED_ENV, "0")
    c, a = _bc("bc3")
    on = _s2(a["ink"], a["raw"], c["sp"], None, a["rows"], a["claim"])
    run = max(2, int(round(BI.ROW_RUN_MIN_SPACES * c["sp"])))
    assert on.band_whole is None and (on.band == BI._row_runs_at_least(on.ink & ~on.claimed, run)).all()


# the 2.419 and 2.423 controls, read again with S1+S2: each reads as it does today
F419 = json.loads((FX / "beam_ink_2_419" / "controls.json").read_text())
C419 = np.load(FX / "beam_ink_2_419" / "crops.npz")
F423 = json.loads((FX / "beam_joins_stems_2_423" / "controls.json").read_text())
C423 = np.load(FX / "beam_joins_stems_2_423" / "crops.npz")


def _key(r):
    return r["state"], r["certain"], r["possible"]


@pytest.mark.parametrize("cell", sorted(t["cell"] for t in F419["r8_quarters"]))
def test_the_2419_controls_read_the_same_with_s2(cell):
    t = next(t for t in F419["r8_quarters"] if t["cell"] == cell)
    h, w = t["shape"]
    ink, raw, let = (_u(C419[t["crop"] + s], w) for s in ("", "_raw", "_letters"))
    pm = t["page_measure"]
    pages = [BI.prepare(ink, t["sp"], claimed=let, raw=raw, t=pm["t"], letters=let), _s2(ink, raw, t["sp"], pm["t"], claimed=let, letters=let)]
    got = []
    for pg in pages:
        pg.t, pg.p = pm["t"], pm["p"]
        got.append(_key(BI.read_end(pg, t["stem_x"][0], t["stem_x"][1], t["end_y"], t["end"], length_px=t["length_px"])))
    assert got[0] == got[1], (cell, got)


@pytest.mark.parametrize("name", sorted(c["name"] for c in F423["cases"]))
def test_the_2423_controls_read_the_same_with_s2(name, monkeypatch):
    monkeypatch.setenv(BI.JOINS_ENV, "1")
    c = next(c for c in F423["cases"] if c["name"] == name)
    h, w = c["shape"]
    A = {k: _u(C423[name + "_" + k], w) for k in ("ink", "raw", "claimed", "letters", "slashes")}
    pm = F423["pages"]["%s_%d" % (c["plate"], c["page_index"])]
    pages = [BI.prepare(A["ink"], pm["sp"], claimed=A["claimed"], raw=A["raw"], t=pm["t0"], letters=A["letters"], slashes=A["slashes"]),
             _s2(A["ink"], A["raw"], pm["sp"], pm["t0"], claimed=A["claimed"], letters=A["letters"], slashes=A["slashes"])]
    got = []
    for pg in pages:
        pg.t, pg.p = pm["t"], pm["p"]
        pg.head_boxes = c["head_boxes"]
        got.append(_key(BI.read_end(pg, c["stem_x"][0], c["stem_x"][1], c["end_y"], c["end"], length_px=c["length_px"])))
    assert got[0] == got[1], (name, got)


# Sean's judged counts (2.402), with S1+S2: never read wrong
J = json.loads((FX / "beam_ink_2_402" / "controls.json").read_text())["controls"]
JC = np.load(FX / "beam_ink_2_402" / "crops.npz")
NO_BEAM_AT_THIS_TIP = {"glyph/13/0/0/8/12"}
#: a beam that only TOUCHES a line (hung under it, or between two lines; Sean judged both "8th": one beam): r1 ("always", the overlapping rows counted in
#: its thickness) reads the run between one beam and two, never seen apart -- open 1-2 (2.393); r2 ("only where the beam needs it") takes the line out
#: of the thickness, as today's path did, and reads one. The control fails on r1 and passes on r2.
TOUCHES = {"glyph/6/0/8/0/3", "stem/6/1/9/9/375009"}


def _judged_s2(c, length_sp):
    h, w = c["shape"]
    ink, raw = _u(JC[c["crop"]], w), _u(JC[c["crop"] + "_raw"], w)
    let = _u(JC[c["crop"] + "_letters"], w) if c["crop"] + "_letters" in JC.files else None
    pg = _s2(ink, raw, c["sp"], c["page_measure"]["t"], claimed=let, letters=let)
    pg.t, pg.p = c["page_measure"]["t"], c["page_measure"]["p"]
    return BI.read_end(pg, c["stem_x"][0], c["stem_x"][1], c["end_y"], c["end"], length_px=None if length_sp is None else length_sp * c["sp"])


@pytest.mark.parametrize("key", sorted(c["key"] for c in J if c["truth"] is not None))
def test_no_judged_count_is_read_wrong_with_s2(key):
    c = next(c for c in J if c["key"] == key)
    truth = 0 if key in NO_BEAM_AT_THIS_TIP else c["truth"]
    for length in (None, 8.0):
        r = _judged_s2(c, length)
        if r["state"] == "read":
            assert r["certain"] == truth, (key, r)
        else:
            assert r["certain"] <= truth <= r["possible"], (key, r)
        if key in TOUCHES:
            assert _key(r) == ("read", 1, 1), (key, r)


@pytest.mark.parametrize("key", sorted(TOUCHES))
def test_r1_always_leaves_the_touching_beams_open(key, monkeypatch):
    monkeypatch.setenv(BI.NEEDED_ENV, "0")
    c = next(c for c in J if c["key"] == key)
    assert _key(_judged_s2(c, None)) == ("narrowed", 1, 2)
