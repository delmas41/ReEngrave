"""ROADMAP 2.614 (STAGED; flag `OMR_HALF_NOTE_HEAD_READ_ALONG_ITS_STEM`, built OFF): a half note's head is read along its stem.

Rule (ours, in a musician's words): at each line and space the stem passes, a head is there where the ink beside the stem looks like
this page's own half-note heads; two heads a second apart on opposite sides of the stem are two notes, on the same side one head seen
twice (Sean, 2026-12-22). Never beyond the staff (a far head is placed by its ledger lines), never where the page shows no ink like its
own heads, never a black head, never more heads than boxes.

Controls from REAL pixels (`fixtures/half_note_heads_along_stem_2614.npz`: crops of the full-size Litolff plate's ink and page stroke
map around named units, the page's rows in them, the staff at x, and the whole page's own half-note pictures), each against Sean's
bar truth (litolff-fullsize, pages 5 and 7): one head boxed twice, a chord, an edge head, and three that must not change. The
`today` steps (each box's own centre) fail the same check on the first three -- the control can fail.
"""
from __future__ import annotations

import io
import json
import pathlib
import pickle

import numpy as np
import pytest

from tools.omr.staged import half_note_heads_along_stem as H
from tools.omr.staged.adjudicate import REGISTRY, adjudicate_one
from tools.omr.staged.adjudicators import position as P
from tools.omr.staged.record import Kind, Log, Outcome, Q, Subject, Verdict

FX = pathlib.Path(__file__).parent / "fixtures" / "half_note_heads_along_stem_2614.npz"


@pytest.fixture(scope="module")
def fx():
    z = np.load(FX)
    meta = json.loads(bytes(z["meta"]).decode())
    return z, meta


def _read(z, m, ui):
    X0, Y0, X1, Y1 = m["crop"]
    ink = np.zeros((Y1 + 1, X1 + 1), bool)
    ink[Y0:Y1, X0:X1] = np.unpackbits(z["ink_%d" % ui], count=(Y1 - Y0) * (X1 - X0)).reshape(Y1 - Y0, X1 - X0).astype(bool)
    sub = z["lab_%d" % ui]
    lx0, ly0 = m["lab_origin"]
    lab = np.full((ly0 + sub.shape[0], lx0 + sub.shape[1]), -1, np.int32)
    lab[ly0:, lx0:] = sub
    frames = {i: (z["fxs_%d_%d" % (ui, i)], z["fln_%d_%d" % (ui, i)]) for i in m["staff_idx"]}
    staff_of = {tuple(k): v for k, v in m["staff_of"]}
    page = H.PageInk(ink, lab, m["scale"], m["rows"], frames, staff_of, tot=z["tot_%d" % ui])
    model = pickle.load(io.BytesIO(bytes(z["model_%d" % ui])))
    rows, _ = H.read_page(page, m["staves"], m["sp"], model=model)
    return rows


def _units(meta):
    return [(i, m["label"]) for i, m in enumerate(meta)]


@pytest.mark.parametrize("ui", range(7))
def test_reads_the_heads_sean_reads(fx, ui):
    z, meta = fx
    m = meta[ui]
    rows = _read(z, m, ui)
    r = rows[m["first"]]
    assert r["why"] is None, m["label"]
    assert sorted(h["step"] for h in r["heads"]) == sorted(m["truth"]), m["label"]
    # the crop reads as the whole page read it
    assert {k: rows[k]["head"] for k in m["unit"]} == m["full_read"]["head_of"], m["label"]


@pytest.mark.parametrize("ui", [0, 1, 2])
def test_the_control_can_fail(fx, ui):
    """today's box-centre steps fail the same check on the three cases the reader corrects"""
    _z, meta = fx
    m = meta[ui]
    assert sorted(set(m["today"].values())) != sorted(m["truth"]), m["label"]


def _log_with(rows, unit, refuse=()):
    log = Log()
    for k in unit:
        r = rows[k]
        val = r["heads"][r["head"]]["step"] if r["head"] is not None and not r["why"] else H.NO_HEAD
        log.observe(Subject.from_key(k), Q.HALF_NOTE_HEADS_ALONG_STEM, val, reader="geometry", frame="page", **r)
    for k in refuse:
        log.record(Verdict(id=log._next_id("vrd"), subject=Subject.from_key(k), quantity=Q.NOTEHEAD_IS_NOT_A_NOTEHEAD,
                           outcome=Outcome.DECIDED, value=True, decider="test", reason="stacked_head_duplicate", considered=(), basis=()))
    return log


def test_adjudicate_writes_each_head_once(fx):
    """head boxed twice: the first box writes the head, the other is it seen again (EXPORT writes it once)"""
    z, meta = fx
    m = meta[0]
    rows = _read(z, m, 0)
    log = _log_with(rows, m["unit"])
    spec = REGISTRY[Q.HALF_NOTE_HEAD_PLACE]
    vs = {k: adjudicate_one(log, spec, Subject.from_key(k)) for k in m["unit"]}
    assert [v.value for v in vs.values()] == [8, 8]
    assert sorted(v.reason for v in vs.values()) == [P.HALF_NOTE_READ, P.HALF_NOTE_SEEN_AGAIN]


def test_adjudicate_stands_down_where_a_read_head_has_no_box_left(fx):
    """another reader refused the only box of a head this reader read: every box of the unit is left as it is (never a head lost)"""
    z, meta = fx
    m = meta[1]
    rows = _read(z, m, 1)
    lone = [k for k in m["unit"] if rows[k]["head"] is not None and sum(1 for kk in m["unit"] if rows[kk]["head"] == rows[k]["head"]) == 1]
    assert lone
    log = _log_with(rows, m["unit"], refuse=lone[:1])
    spec = REGISTRY[Q.HALF_NOTE_HEAD_PLACE]
    for k in m["unit"]:
        v = adjudicate_one(log, spec, Subject.from_key(k))
        assert v.outcome == Outcome.ABSTAINED and v.reason == P.HALF_NOTE_HEAD_UNWRITTEN


def test_adjudicate_contested_place_is_never_chosen():
    """a neighbouring line or space on the same side also fits: abstain, the box is left as it is"""
    log = Log()
    k = "glyph/1/0/0/0/0"
    log.observe(Subject.from_key(k), Q.HALF_NOTE_HEADS_ALONG_STEM, 4, reader="geometry", frame="page",
                unit=[k], heads=[dict(step=4, side="R", margin=0.1, contested=[5])], head=0, keeper=k, why=None)
    v = adjudicate_one(log, REGISTRY[Q.HALF_NOTE_HEAD_PLACE], Subject.from_key(k))
    assert v.outcome == Outcome.ABSTAINED and v.reason == P.HALF_NOTE_CONTESTED


def test_switch_is_off_unless_set(monkeypatch):
    monkeypatch.delenv(H.ENV, raising=False)
    assert not H.enabled()
    for v in ("1", "true", "yes", "on"):
        monkeypatch.setenv(H.ENV, v)
        assert H.enabled()
    monkeypatch.setenv(H.ENV, "0")
    assert not H.enabled()
