"""ROADMAP 2.730: two notes a step apart on one side of a stem are never both written; a staccato wedge is never a rest.

Every fixture row is the record's own row of a printed case (`data_same_side_2730.json`, `data_wedge_2730.json`, cut from the decided records of
Litolff p2/p7/p8/p9 and Brahms p4/p5/p19): the judged bars Viola 50, Horn 236, Flute 230, two real seconds, the four wedges and an eighth rest
boxed only at its knob. Nothing is drawn."""
import json
import os
from pathlib import Path

import pytest

from tools.omr.staged import same_side as SS
from tools.omr.staged import wedge_not_a_rest as WR

HERE = Path(__file__).parent
SAME = json.loads((HERE / "data_same_side_2730.json").read_text())
WEDGE = json.loads((HERE / "data_wedge_2730.json").read_text())


class _Rec:
    def __init__(self, rows):
        self.v = {(r["quantity"], r["subject"]): r for r in rows}

    def verdict(self, q, sub):
        return self.v.get((str(q), str(sub)))


def _plan(name):
    """The bar's heads as EXPORT holds them: every decided pitch a refusal did not take out, and no second box of one printed head (in Viola 49-50
    and Horn 236 the fixture holds one box per head at the three steps)."""
    refused = {r["subject"] for r in SAME[name] if r["quantity"] == "notehead_is_not_a_notehead" and r["value"] is True}
    dets = [{"category": "notehead", "glyph": r["subject"], "pitch": r["value"]} for r in SAME[name]
            if r["quantity"] == "pitch" and r["subject"] not in refused]
    return SS.read_heads(SS.heads_of(_Rec(SAME[name]), "bar", dets))


def _pitches(name, subs):
    by = {r["subject"]: r["value"] for r in SAME[name] if r["quantity"] == "pitch"}
    return sorted(SS.diatonic(by[s]) for s in subs)


class TestSameSide:
    def test_viola_50_the_e_between_two_hollow_heads_is_not_written(self):
        folded, blue, _f = _plan("viola_50")
        assert len(folded) == 1 and _pitches("viola_50", folded) == [SS.diatonic("E3")] and not blue
        assert _pitches("viola_50", folded.values()) == [SS.diatonic("F3")]          # folded into the head above it

    def test_horn_236_the_e_between_d_and_f_is_not_written(self):
        folded, blue, _f = _plan("horn_236")
        assert len(folded) == 1 and _pitches("horn_236", folded) == [SS.diatonic("E5")] and not blue

    @pytest.mark.parametrize("name", ["flute_230", "oboe_250_second", "horn_292_second"])
    def test_never_a_printed_second_on_opposite_sides(self, name):
        folded, blue, _f = _plan(name)
        assert not folded and not blue

    def test_the_real_seconds_in_the_fixture_are_really_a_step_apart(self):
        for name in ("oboe_250_second", "horn_292_second"):
            rows = SAME[name]
            steps = {SS.diatonic(r["value"]) for r in rows if r["quantity"] == "pitch"}
            assert any(s + 1 in steps for s in steps)

    def test_two_heads_on_one_side_are_both_blue_and_a_third_apart_never_asked(self):
        rows = [dict(key=k, group=("c", 1, "left"), step=s, pitch=p) for k, s, p in (("a", 3, "F4"), ("b", 4, "G4"), ("c", 6, "B4"))]
        folded, blue, _f = SS.read_heads(rows)
        assert not folded and blue == {"a": "b", "b": "a"}

    def test_off_unless_switched_on(self, monkeypatch):
        monkeypatch.delenv(SS.ENV, raising=False)
        assert not SS.enabled()
        monkeypatch.setenv(SS.ENV, "1")
        assert SS.enabled()


def _wedge_read(name):
    w = WEDGE[name]
    box = w["box"]["detail"]["bbox_page_px"]
    sp = float(w["space"]) * (box[3] - box[1]) / float(w["box"]["value"][4])
    mark = WR.ink_box(w["page_ink"])
    heads = []
    for h in w["heads"]:
        mg = h["mark_group"]
        if not mg.get("ink_centre") or not mg.get("head_ink_px"):
            continue
        ends = []
        for j in h["note_stem_at"]:
            r, up, down = j.get("head_rows"), j.get("past_up"), j.get("past_down")
            if r and up is not None and down is not None:
                ends.append(("up", r[0] - up) if up > down else ("down", r[1] + down))
        heads.append(dict(key=h["subject"], cx=mg["ink_centre"][0], cy=mg["ink_centre"][1], ends=ends))
    return WR.has_no_tail(mark, sp), WR.note_at(mark, heads, sp)


class TestWedge:
    @pytest.mark.parametrize("name", ["cello_92", "contrabass_88", "horn_357", "oboe_358"])
    def test_a_wedge_has_no_tail_and_stands_at_a_note(self, name):
        no_tail, at = _wedge_read(name)
        assert no_tail and at

    def test_never_an_eighth_rest_boxed_at_its_knob(self):
        no_tail, _at = _wedge_read("rest_boxed_at_its_knob")
        assert not no_tail                                    # the box is under a space tall; its ink is not

    def test_off_unless_switched_on(self, monkeypatch):
        monkeypatch.delenv(WR.ENV, raising=False)
        assert not WR.enabled()
        monkeypatch.setenv(WR.ENV, "1")
        assert WR.enabled()
