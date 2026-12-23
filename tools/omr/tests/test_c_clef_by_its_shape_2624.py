"""ROADMAP 2.624 (`OMR_C_CLEF_READ_BY_ITS_SHAPE`, STAGED GATHER `clef_pagewide.c_bars` / `read_header_ink`): a C clef is read by its
shape -- one or two uprights and, against them, a shape moving away from a dip at its centre (Sean 2026-12-22, page-facts section 2).

Every case is the real pixels of a printed mark (crops of the page raster, `data_c_clef_by_its_shape_2624.npz`; the source page and
place of each is in its `meta`): the C clefs from Sean's 12-22 sheet the reader lost (Novello tenor and alto, full-size Litolff alto) and
ones read today (Novello, Litolff, Breitkopf); the never side: Novello and Breitkopf bass and treble clefs with the opening rule
beside them, and a Novello stem with a beam below and a head above, which an earlier round of this lane took for a C clef."""
import json
import os

import numpy as np
import pytest

from tools.omr.staged import clef_pagewide as CP

_DATA = os.path.join(os.path.dirname(__file__), "data_c_clef_by_its_shape_2624.npz")


def _cases():
    z = np.load(_DATA)
    meta = json.loads(str(z["meta"]))
    out = {}
    for name, m in meta.items():
        h, w = (int(v) for v in z[name + "_shape"])
        ink = np.unpackbits(z[name], axis=1)[:, :w].astype(bool)
        out[name] = (ink, m)
    return out


CASES = _cases()


def _read(name, on, monkeypatch):
    ink, m = CASES[name]
    if on:
        monkeypatch.setenv(CP.ENV_C_SHAPE, "1")
    else:
        monkeypatch.delenv(CP.ENV_C_SHAPE, raising=False)
    L = [float(v) for v in m["lines"]]
    sp = (L[4] - L[0]) / 4
    ll = CP.local_lines(ink, L, sp, 3 * sp)
    head = CP.read_header_ink(ink, [0.0, ll[0] - 2.5 * sp, float(ink.shape[1]), ll[4] + 2.5 * sp], ll, sp)
    bars = []
    for pin in (False, True):
        for c in CP.c_bars(ink, ll, sp, 0, ink.shape[1], pinholed=pin):
            if c.get("passed"):
                bars.append(CP.name_c_bar(c, ll)[0])
    return head, bars, m["expect"]


C_CLEFS = [n for n, (_, m) in CASES.items() if m["expect"]]
NEVERS = [n for n, (_, m) in CASES.items() if not m["expect"]]


@pytest.mark.parametrize("name", C_CLEFS)
def test_a_c_clef_is_read_by_its_shape_and_named_by_its_dip(name, monkeypatch):
    head, bars, expect = _read(name, True, monkeypatch)
    assert head["passed"] and head.get("plain") and head["family"] == "C" and head["kind"] == expect, (name, head.get("why"))
    assert bars and set(bars) == {expect}, (name, bars)


@pytest.mark.parametrize("name", NEVERS)
def test_never_a_c_clef_from_a_bass_treble_rule_or_stem(name, monkeypatch):
    head, bars, _ = _read(name, True, monkeypatch)
    assert not (head.get("passed") and head.get("family") == "C"), (name, head)   # never READ as C (today's 2.539 abstention may stand)
    assert not bars, (name, bars)


@pytest.mark.parametrize("name", NEVERS + ["nov_alto_read_p4_s8", "litw_tenor_read_p5_s3", "brw_alto_read_p0_s11"])
def test_switch_on_changes_nothing_read_today(name, monkeypatch):
    off, _, _ = _read(name, False, monkeypatch)
    on, _, _ = _read(name, True, monkeypatch)
    assert (off.get("passed"), off.get("family"), off.get("kind")) == (on.get("passed"), on.get("family"), on.get("kind")), name


def test_switch_unset_leaves_the_lost_clefs_lost(monkeypatch):
    """The control can fail: with the switch unset, the lost Novello tenor is not read as a C clef (today's reader)."""
    head, bars, _ = _read("nov_tenor_lost_p4_s4", False, monkeypatch)
    assert not (head.get("passed") and head.get("family") == "C") and not bars


def test_switch_is_an_allow_list(monkeypatch):
    monkeypatch.delenv(CP.ENV_C_SHAPE, raising=False)
    assert not CP.c_shape_enabled()
    for v in ("0", "off", "", "no"):
        monkeypatch.setenv(CP.ENV_C_SHAPE, v)
        assert not CP.c_shape_enabled()
    monkeypatch.setenv(CP.ENV_C_SHAPE, "1")
    assert CP.c_shape_enabled()
