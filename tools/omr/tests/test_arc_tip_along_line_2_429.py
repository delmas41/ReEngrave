"""ROADMAP 2.429 (STAGED GATHER `page_arcs.follow_tip`, `OMR_ARC_TIP_ALONG_LINE`): an arc's tip that the staff-line eraser took with a line is followed on
the unerased page to the stem or head it meets; never over blank paper, never past a barline, never on a staff line alone.

Every control is REAL pixels: a crop of Litolff (20261210-night record) around one arc end the page reader filed, the unerased page, the ink the eraser
kept, and what claims before an arc -- with the binder's own inputs for that end (2.424's capture of `closest_binder`). The gains fail with the flag OFF
(the binder's ink reach stays past one space) and pass ON; the refusals are unchanged."""
import gzip
import json
import os

import numpy as np
import pytest

from tools.omr.staged import page_arcs as PA
from tools.omr.staged import page_arc_bind as PAB

D = os.path.join(os.path.dirname(__file__), "data")


def _load():
    with gzip.open(os.path.join(D, "arc_tip_along_line_2_429.json.gz"), "rt") as fh:
        cases = {c["name"]: c for c in json.load(fh)["cases"]}
    z = np.load(os.path.join(D, "arc_tip_along_line_2_429.npz"))
    for name, c in cases.items():
        h, w = (int(v) for v in z[name + "_shape"])
        for k in ("raw", "kept", "blank"):
            c[k] = np.unpackbits(z["%s_%s" % (name, k)], axis=1)[:, :w].astype(bool)
        c["model"] = PA.line_model(c["raw"].astype(np.float32), c["line_ys"], c["sp"], 1.0)
    return cases


CASES = _load()


def _follow(c):
    return PA.follow_tip(c["pts"], c["side"], c["raw"], c["kept"], c["model"], c["sp"], c["blank"])


def _reach(c, pts_crop):
    b = c["binder"]
    x0, y0 = c["origin"]
    end = pts_crop[0] if c["side"] == "left" else pts_crop[-1]
    u = b["usable"]
    usable = (lambda k: bool(u.get(k, True))) if isinstance(u, dict) else ((lambda k: k in set(u)) if isinstance(u, list) else None)
    return PAB.ink_reach(b["cand"], b["heads"], [(end[0] + x0, end[1] + y0)], b["sp"], usable)[0]


@pytest.mark.parametrize("name", ["crossing_to_stem_witnessed", "crossing_to_stem_unwitnessed", "crossing_twice_to_stem"])
def test_tip_through_a_line_reaches_its_note(name):
    c = CASES[name]
    off = _reach(c, c["pts"])
    assert off > PAB.INK_REACH_SPACES, (name, off)          # OFF: the binder refuses this end, the ink stops short
    new, why = _follow(c)
    assert why in ("mark", "mark_area", "stops_short") and new, (name, why)
    on_pts = new[::-1] + c["pts"] if c["side"] == "left" else c["pts"] + new
    on = _reach(c, on_pts)
    assert on <= PAB.INK_REACH_SPACES, (name, off, on)          # ON: the tip reaches its note's ink


@pytest.mark.parametrize("name,why", [("bare_line_to_stem", "line_alone"), ("barline_between", "barline"), ("open_paper", "not_at_line"),
                                      ("end_already_in_a_head", "end_in_a_mark"), ("staccato_dot_over_the_line", "line_alone")])
def test_never_a_line_alone_a_barline_or_blank_paper(name, why):
    new, got = _follow(CASES[name])
    assert (new, got) == ([], why)


def test_flag_default_off(monkeypatch):
    monkeypatch.delenv(PA.ENV_TIP_ALONG_LINE, raising=False)
    assert not PA.tip_along_line_enabled()
    monkeypatch.setenv(PA.ENV_TIP_ALONG_LINE, "1")
    assert PA.tip_along_line_enabled()
