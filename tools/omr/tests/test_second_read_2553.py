"""ROADMAP 2.553 -- the second read (STAGED; `OMR_SECOND_READ`, default OFF).

What the two reads write differently in the same place is written as the FIRST read has it, blue, both readings as candidates;
never a value changed, never a mark turned plain, never a note added, never matched by id; a bar that does not line up is marked once.
"""
import json
import pathlib

import pytest

from tools.omr.staged import export as E
from tools.omr.staged import second_read as SR

DATA = pathlib.Path(__file__).with_name("data_second_read_2553.json")


def host(rg, pitch="C4", typ="quarter", kind="note", onset="0", cx=100.0, cy=50.0, part="P1", measure="3", sub=None, blue=False):
    return dict(kind=kind, part=part, measure=measure, rg=rg, page=2, cx=cx, cy=cy, box=[cx - 8, cy - 8, cx + 8, cy + 8], type=typ,
                pitch=None if kind == "rest" else pitch, blue=blue, sub=sub or {}, chord=False, onset=onset, voice="1")


def syms(*hosts, loose=()):
    return dict(hosts=list(hosts), loose=list(loose))


def test_off_by_default(monkeypatch):
    monkeypatch.delenv(SR.ENV, raising=False)
    assert not SR.enabled()
    monkeypatch.setenv(SR.ENV, "1")
    assert SR.enabled()
    monkeypatch.setenv(SR.ENV, "0")
    assert not SR.enabled()


def test_the_same_both_times_is_not_marked():
    a = syms(host("glyph/2/0/1/4/7"), host("glyph/2/0/1/4/9", pitch="E4", onset="1", cx=140))
    d = SR.compare(a, json.loads(json.dumps(a)))
    assert d["marks"] == {} and d["bars"] == []


def test_matched_by_place_never_by_id():
    """Twins: the second read wrote the same notes from boxes with other ids -- nothing differs."""
    a = syms(host("glyph/2/0/1/4/7"), host("glyph/2/0/1/4/9", pitch="E4", onset="1", cx=140))
    b = syms(host("glyph/2/0/1/4/31", cx=101), host("glyph/2/0/1/4/2", pitch="E4", onset="1", cx=139))
    assert SR.compare(a, b)["marks"] == {}


def test_a_pitch_that_differs_is_written_as_the_first_read_has_it_with_both_candidates():
    a = syms(host("glyph/2/0/1/4/7", pitch="B3"))
    b = syms(host("glyph/2/0/1/4/8", pitch="B-13"))
    m = SR.compare(a, b)["marks"]["glyph/2/0/1/4/7"]
    assert m["rule"] == SR.RULE and m["quantity"] == "pitch"
    assert [c["read"] for c in m["candidates"]] == ["first", "second"]
    assert m["candidates"][0]["value"]["pitch"] == "B3" and m["candidates"][1]["value"]["pitch"] == "B-13"
    assert m["chosen"] == {"read": "first"}


def test_a_slur_that_differs_is_counted_not_marked():
    a = syms(host("glyph/2/0/1/4/7", sub={"slur": ["start"]}))
    b = syms(host("glyph/2/0/1/4/7"))
    d = SR.compare(a, b)
    assert d["marks"] == {} and d["counts"]["counted_only:slur"] == 1


def test_a_tie_or_articulation_that_differs_is_marked():
    a = syms(host("glyph/2/0/1/4/7", sub={"tie": ["start"]}), host("glyph/2/0/1/4/9", onset="1", cx=140, sub={"articulation": ["staccato"]}))
    b = syms(host("glyph/2/0/1/4/7"), host("glyph/2/0/1/4/9", onset="1", cx=140))
    marks = SR.compare(a, b)["marks"]
    assert marks["glyph/2/0/1/4/7"]["differs"] == ["tie"] and marks["glyph/2/0/1/4/9"]["differs"] == ["articulation"]


def test_only_in_the_first_read_is_marked_only_in_the_second_is_never_added():
    a = syms(host("glyph/2/0/1/4/7"), host("glyph/2/0/1/4/9", pitch="E4", onset="1", cx=140))
    b = syms(host("glyph/2/0/1/4/7"), host("glyph/2/0/1/4/12", pitch="G4", onset="2", cx=190))
    d = SR.compare(a, b)
    assert list(d["marks"]) == ["glyph/2/0/1/4/9"]
    assert d["marks"]["glyph/2/0/1/4/9"]["quantity"] == "written_only_in_first_read"
    assert d["counts"]["second_read_only_hosts"] == 1


def test_a_bar_that_does_not_line_up_is_marked_once():
    a = syms(host("glyph/2/0/1/4/7", measure="3"), host("glyph/2/0/1/4/9", pitch="E4", onset="1", cx=140, measure="3"))
    b = syms(host("glyph/2/0/1/4/7", measure="4"), host("glyph/2/0/1/4/9", pitch="F4", onset="1", cx=140, measure="4"))
    d = SR.compare(a, b)
    assert len(d["bars"]) == 1 and d["bars"][0]["reason"] == "written_into_another_bar_in_second_read"
    assert list(d["marks"]) == ["glyph/2/0/1/4/7"] and d["marks"]["glyph/2/0/1/4/7"]["rule"] == SR.BAR_RULE


def test_real_rows_from_sean_page():
    """Control from REAL rows (2.535's saved reads, Litolff p2-3): one written note that differs between the two reads and one that
    does not, as the two files wrote them. The control can fail: swapping the second read's row for the first's marks nothing."""
    d = json.loads(DATA.read_text())
    first, second = syms(*d["first"]), syms(*d["second"])
    marks = SR.compare(first, second)["marks"]
    assert set(marks) == set(d["expect_marked"])
    assert SR.compare(first, syms(*d["first"]))["marks"] == {}


def test_shown_guess_keeps_the_first_guess_and_adds_the_doubt_beside_it():
    own = {"rule": "reconcile_duration", "stage": "EVALUATE", "quantity": "duration"}
    sr = {"rule": SR.RULE, "stage": SR.STAGE, "quantity": "pitch"}
    assert E.shown_guess({}) is None
    assert E.shown_guess({"guess": own}) is own
    assert E.shown_guess({"second_read": sr}) is sr
    both = E.shown_guess({"guess": own, "second_read": sr})
    assert both["rule"] == "reconcile_duration" and both["also"][-1]["rule"] == SR.RULE


def test_doubt_is_shown_only_with_the_flag_on(monkeypatch):
    result = {"second_read": {"marks": {"glyph/2/0/1/4/7": {"rule": SR.RULE}}}}
    monkeypatch.delenv(SR.ENV, raising=False)
    assert SR.doubt_of(result, "glyph/2/0/1/4/7") is None
    monkeypatch.setenv(SR.ENV, "1")
    assert SR.doubt_of(result, "glyph/2/0/1/4/7") == {"rule": SR.RULE}
    assert SR.doubt_of(result, "glyph/2/0/1/4/8") is None


def test_a_rest_with_a_doubt_is_written_blue_and_the_same_otherwise():
    ev = {"kind": "rest", "duration_beats": 1.0, "duration_type": "quarter", "dots": 0, "rest": {"glyph": "glyph/2/0/1/4/7"}}
    import collections
    plain = E._rest_xml(ev, 4, collections.Counter())
    ev2 = json.loads(json.dumps(ev))
    ev2["rest"]["second_read"] = {"rule": SR.RULE, "stage": SR.STAGE, "quantity": "value", "candidates": []}
    blue = E._rest_xml(ev2, 4, collections.Counter())
    assert 'color="%s"' % E.GUESS_COLOR in blue[0] and SR.RULE in blue[0]
    assert 'color=' not in plain[0]
    stripped = blue[0].replace(' color="%s"' % E.GUESS_COLOR, "")
    assert "<rest" in stripped and "<type>quarter</type>" in stripped and "<duration>4</duration>" in stripped


def test_the_nudge_moves_interior_edges_only(monkeypatch):
    from tools.omr import measure_extractor as ME
    monkeypatch.setattr(ME, "_measure_x_boundaries", lambda barlines, staves, counts=None: [(10, 100), (100, 200), (200, 300)])
    with SR.nudged_cell_grid(-1) as n:
        got = ME._measure_x_boundaries([], [])
    assert got == [(10, 99), (99, 199), (199, 300)] and n["edges_moved"] == 4
    assert ME._measure_x_boundaries([], []) == [(10, 100), (100, 200), (200, 300)]
