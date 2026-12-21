"""ROADMAP 2.606: the place map between two scans of one engraving (`tools/omr/staged/plate_map.py`).

Synthetic pages with a KNOWN transform (scale, turn, bow) must be recovered from the ink alone; a wrong page pair
must be refused (by structure, and -- where the structure agrees -- by its residual); the real fixture is pocket
Litolff p4 against its true partner full-size p3 and against a wrong page with the same staves per system (full p6).
No PDF, no library: the real case is the anchors measured on the pipeline's render, saved as a small fixture.
"""
import gzip
import json
from pathlib import Path

import numpy as np
import pytest

from tools.omr.staged import plate_map as pm

FIX = Path(__file__).parent / "fixtures" / "plate_map_2606_litolff_p4.json.gz"


# ─── synthetic pages ───

def _layout(n_systems=2, staves=4, sp=10.0, top=60.0, gap=70.0, sys_gap=120.0, x0=40.0, x1=1160.0,
            bars=(40.0, 300.0, 520.0, 800.0, 1000.0, 1160.0)):
    staves_, barlines = [], []
    y = top
    for s in range(n_systems):
        for _ in range(staves):
            staves_.append({"system": s, "line_ys": [y + i * sp for i in range(5)], "x_start": x0, "x_end": x1})
            y += 4 * sp + gap
        y += sys_gap
        barlines += [{"system": s, "x": bx} for bx in bars]
    return staves_, barlines


def _draw(staves, barlines, f, shape, thick):
    """Draw the staves' lines and the barlines through the point map `f`, sampling densely (so a bow is drawn)."""
    img = np.full(shape, 255, np.uint8)
    h, w = shape

    def dot(x, y, r):
        xi, yi = int(round(x)), int(round(y))
        img[max(0, yi - r):min(h, yi + r + 1), max(0, xi - r):min(w, xi + r + 1)] = 0

    for st in staves:
        for ly in st["line_ys"]:
            for x in np.arange(st["x_start"], st["x_end"], 0.25):
                dot(*f(x, ly), thick)
    for b in barlines:
        sys_staves = [st for st in staves if st["system"] == b["system"]]
        y0, y1 = sys_staves[0]["line_ys"][0], sys_staves[-1]["line_ys"][-1]
        for y in np.arange(y0, y1, 0.25):
            dot(*f(b["x"], y), thick)
    return img


def _guess(staves, barlines, f):
    """Where to look on the target page: the detector's job, approximated from the true map (only a guess -- the
    fit re-measures everything from the ink)."""
    st2 = [{"system": s["system"], "line_ys": [f(600, ly)[1] for ly in s["line_ys"]],
            "x_start": f(s["x_start"], s["line_ys"][0])[0], "x_end": f(s["x_end"], s["line_ys"][0])[0]} for s in staves]
    b2 = []
    for b in barlines:
        ys = [s["line_ys"][2] for s in staves if s["system"] == b["system"]]
        b2.append({"system": b["system"], "x": f(b["x"], float(np.mean(ys)))[0]})
    return st2, b2


def _truth(x, y):
    """Scale 1.9, a small turn (0.2 degree), a bow along x, and a shift."""
    t = np.deg2rad(0.2)
    xs, ys = 1.9 * x, 1.9 * y
    xr = xs * np.cos(t) - ys * np.sin(t) + 30 + 4e-6 * (xs - 1100) ** 2
    yr = xs * np.sin(t) + ys * np.cos(t) + 12 + 2e-6 * (xs - 1100) ** 2
    return float(xr), float(yr)


@pytest.fixture(scope="module")
def synth():
    staves, bars = _layout()
    a_img = _draw(staves, bars, lambda x, y: (x, y), (1300, 1200), 0)
    a = pm.measure_anchors(a_img, staves, bars)
    st2, b2 = _guess(staves, bars, _truth)
    b_img = _draw(staves, bars, _truth, (2500, 2400), 1)
    b = pm.measure_anchors(b_img, st2, b2)
    return staves, bars, a, b


def test_synthetic_pair_recovers_the_known_map(synth):
    staves, bars, a, b = synth
    rec = pm.fit_pair(a, b)
    assert rec["ok"], rec["refused"]
    m = pm.PlateMap(dict(rec, src_page=1, dst_page=0))
    sp_dst = 19.0
    errs = []
    for st in staves:
        for x in (100.0, 450.0, 900.0, 1100.0):
            for y in (st["line_ys"][0], st["line_ys"][4]):
                _, xp, yp = m.map_point(x, y)
                tx, ty = _truth(x, y)
                errs.append(max(abs(xp - tx), abs(yp - ty)) / sp_dst)
    assert max(errs) < 0.1, max(errs)


def test_round_trip_box(synth):
    _, _, a, b = synth
    m = pm.PlateMap(dict(pm.fit_pair(a, b), src_page=1, dst_page=0))
    box = [300.0, 80.0, 520.0, 140.0]
    pg, mb = m.map_box(box)
    assert pg == 0
    sp, back = m.inverse_box(mb)
    assert sp == 1
    # a box carried there and back holds the original (the bounding box of four mapped corners can only grow)
    assert back[0] <= box[0] + 0.5 and back[1] <= box[1] + 0.5 and back[2] >= box[2] - 0.5 and back[3] >= box[3] - 0.5
    assert max(abs(u - v) for u, v in zip(back, box)) < 2.0


def test_synthetic_wrong_pair_with_same_structure_is_refused():
    """Same staves per system, different bars and spacing: the residual must refuse it -- a control that can fail."""
    staves, bars = _layout()
    a = pm.measure_anchors(_draw(staves, bars, lambda x, y: (x, y), (1300, 1200), 0), staves, bars)
    staves2, bars2 = _layout(gap=85.0, bars=(40.0, 220.0, 610.0, 760.0, 1050.0, 1160.0))
    st2, b2 = _guess(staves2, bars2, _truth)
    b = pm.measure_anchors(_draw(staves2, bars2, _truth, (2700, 2400), 1), st2, b2)
    rec = pm.fit_pair(a, b)
    assert not rec["ok"]
    m = pm.PlateMap(dict(rec, src_page=1, dst_page=0))
    with pytest.raises(pm.MapRefused):
        m.map_point(100, 100)


def test_structure_mismatch_is_refused(synth):
    _, _, a, _ = synth
    staves3, bars3 = _layout(staves=3)
    b = pm.measure_anchors(_draw(staves3, bars3, lambda x, y: (x, y), (1300, 1200), 0), staves3, bars3)
    rec = pm.fit_pair(a, b)
    assert not rec["ok"] and rec["refused"].startswith("structure differs")


def test_a_ledger_line_does_not_pull_the_staff_one_line_off():
    """The comb that finds the five lines needs ink across four spaces: a short ledger line above cannot win."""
    sp = 10.0
    img = np.full((200, 400), 255, np.uint8)
    for i in range(5):
        img[60 + i * 10, 20:380] = 0
    img[50, 190:205] = 0          # a ledger line one space above, as short as a head
    # the detector's heights half a space too high: the comb at -1 px (ledger + top four lines) is the trap
    off = pm._comb_offset(img, [52.0, 62.0, 72.0, 82.0, 92.0], 200.0, sp)
    assert abs(off - 8.0) <= 1.0, off


# ─── the real pair (pocket Litolff p4 = full-size p3), from anchors measured on the pipeline's render ───

@pytest.fixture(scope="module")
def real():
    return json.loads(gzip.open(FIX).read())


def test_real_pair_fits_within_a_tenth_of_a_space(real):
    rec = pm.fit_pair(real["pocket_4"], real["full_3"])
    assert rec["ok"], rec["refused"]
    assert rec["residual"]["lines"]["p95_sp"] < 0.1
    assert rec["residual"]["barlines"]["p95_sp"] < 0.15
    assert 1.90 < rec["page_scale_shift"]["scale"] < 1.98


def test_real_wrong_page_with_same_structure_is_refused(real):
    assert pm._structure(real["pocket_4"]) == pm._structure(real["full_6"])
    rec = pm.fit_pair(real["pocket_4"], real["full_6"])
    assert not rec["ok"] and "residual" in rec["refused"]


def test_saved_first_movement_maps_are_ok_and_one_page_behind():
    d = pm.MAP_DIR / f"{pm.POCKET}-to-{pm.FULL}"
    for src, dst in pm.FIRST_MOVEMENT_PAIRS:
        rec = json.loads((d / f"p{src}.json").read_text())
        assert rec["ok"] and rec["dst_page"] == dst == src - 1
        assert rec["residual"]["all"]["worst_sp"] <= pm.LIMIT_WORST_SP
