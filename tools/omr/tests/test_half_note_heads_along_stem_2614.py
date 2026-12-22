"""ROADMAP 2.614 (STAGED; flag `OMR_HALF_NOTE_HEAD_READ_ALONG_ITS_STEM`, landed ON 2026-12-22): a half note's head is read along its stem.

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


# Round 6: the reader's own rows on two real units (copied from its read of the pages, nothing drawn): full-size Litolff p2 Horns 49
# (a second on one down-stem: D5 right of it, E5 left) and Brahms p1 staff 5 cell 1/0/5/0 (a head with an unbound accidental beside it).
_HORNS_49 = ["glyph/2/0/4/0/5", "glyph/2/0/4/0/6", "glyph/2/0/4/0/7"]
_HORNS_49_HEADS = [dict(step=1, side="R", x=909.0, y=1604.0, margin=0.286, contested=[]),
                   dict(step=2, side="L", x=868.0, y=1621.3, margin=0.283, contested=[])]


def test_adjudicate_leaves_a_second_as_it_is():
    """a second on one stem is two notes, but the file writes the one beside the stem as a later note: never move its boxes (p2 E5 was
    lost when they moved). The control: the same unit with the heads a third apart is read."""
    def run(heads):
        log = Log()
        for k, j, keep in zip(_HORNS_49, (1, 1, 0), (_HORNS_49[1], _HORNS_49[1], _HORNS_49[2])):
            log.observe(Subject.from_key(k), Q.HALF_NOTE_HEADS_ALONG_STEM, heads[j]["step"], reader="geometry", frame="page",
                        unit=list(_HORNS_49), staff=4, heads=heads, head=j, keeper=keep, why=None, merged=[], refused=[])
        return [adjudicate_one(log, REGISTRY[Q.HALF_NOTE_HEAD_PLACE], Subject.from_key(k)) for k in _HORNS_49]
    for v in run(_HORNS_49_HEADS):
        assert v.outcome == Outcome.ABSTAINED and v.reason == P.HALF_NOTE_SECOND
    third = [dict(_HORNS_49_HEADS[0]), dict(_HORNS_49_HEADS[1], step=3)]
    assert all(v.outcome == Outcome.DECIDED for v in run(third))


def test_adjudicate_leaves_a_head_with_an_unbound_accidental_beside_it():
    """an accidental in the bar whose owner nobody decided: the head is left as it is (marked as today), never written plain"""
    k, acc = "glyph/1/0/5/0/32", "glyph/1/0/5/0/360000"
    def run(acc_outcome):
        log = Log()
        log.observe(Subject.from_key(k), Q.HALF_NOTE_HEADS_ALONG_STEM, 2, reader="geometry", frame="page", unit=[k], staff=5,
                    heads=[dict(step=2, side="c", x=899.4, y=1784.1, margin=0.044, contested=[])], head=0, keeper=k, why=None,
                    merged=[], refused=[])
        log.record(Verdict(id=log._next_id("vrd"), subject=Subject.from_key(acc), quantity=Q.ACCIDENTAL_OWNER, outcome=acc_outcome,
                           value=k if acc_outcome == Outcome.DECIDED else None, decider="test", reason="test", considered=(), basis=()))
        return adjudicate_one(log, REGISTRY[Q.HALF_NOTE_HEAD_PLACE], Subject.from_key(k))
    v = run(Outcome.ABSTAINED)
    assert v.outcome == Outcome.ABSTAINED and v.reason == P.HALF_NOTE_ACCIDENTAL_UNBOUND
    assert run(Outcome.DECIDED).outcome == Outcome.DECIDED


def test_adjudicate_leaves_a_far_heads_unit_to_its_ledgers():
    """full-size p8 Trumpet 252 (the reader's own rows): the far-head reader took the upper box (its ledger count unread): the unit is left
    as it is, never moved to the staff's edge; the control: with no far-head verdict the same unit is read"""
    unit = ["glyph/8/0/5/5/2", "glyph/8/0/5/5/4"]
    heads = [dict(step=-1, side="R", x=2239.5, y=1805.8, margin=0.246, contested=[]),
             dict(step=6, side="R", x=2234.5, y=1909.7, margin=0.101, contested=[])]
    def run(far):
        log = Log()
        for j, k in enumerate(unit):
            log.observe(Subject.from_key(k), Q.HALF_NOTE_HEADS_ALONG_STEM, heads[j]["step"], reader="geometry", frame="page", unit=list(unit),
                        staff=5, heads=heads, head=j, keeper=k, why=None, merged=[], refused=[])
        if far:
            log.record(Verdict(id=log._next_id("vrd"), subject=Subject.from_key(unit[0]), quantity=Q.NOTEHEAD_POSITION, outcome=Outcome.ABSTAINED,
                               value=None, decider="test", reason="test", considered=(), basis=()))
        return [adjudicate_one(log, REGISTRY[Q.HALF_NOTE_HEAD_PLACE], Subject.from_key(k)) for k in unit]
    assert all(v.outcome == Outcome.ABSTAINED and v.reason == P.HALF_NOTE_FAR_HEAD for v in run(True))
    assert all(v.outcome == Outcome.DECIDED for v in run(False))


def test_switch_default_is_on_and_deny_list(monkeypatch):
    """landed 2026-12-22: unset = ON; 0/false/no/off and the empty string turn it off."""
    monkeypatch.delenv(H.ENV, raising=False)
    assert H.enabled()
    for v in ("0", "", "false", "no", "off", " OFF "):
        monkeypatch.setenv(H.ENV, v)
        assert not H.enabled(), v
    for v in ("1", "true", "yes", "on"):
        monkeypatch.setenv(H.ENV, v)
        assert H.enabled(), v
