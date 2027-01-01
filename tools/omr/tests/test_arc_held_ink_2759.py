"""ROADMAP 2.759 -- a curve ends only on a note that is written: no curve rule puts one on ink held back as unread (STAGED ADJUDICATE,
`OMR_ARC_NEVER_WRITTEN_ON_INK_HELD_UNREAD`, default OFF).

The REAL case (`fixtures/arc_held_ink_2759.json.gz`: the 12-31 full-size Litolff read of p9, cut to the Flute staff by
`benchmarks/arc-with-its-neighbours-2726/build_fixture.py LOGDIR OUT 2.759`): bar 288's upper note (Eb6) is a found head held back from the arc binder (the
note on its stem has no read place); the binder gave its curve to that other note as a slur, and rule D (the same outer note is a tie) turned it into a tie
on the held head. Sean's bar: `C6+Eb6/2~`,
so the tie the guard takes away is a CONFIRMED one -- the cost, stated in the findings.
"""
import gzip
import json
import pathlib

from tools.omr.staged import arc_whole_curve as W
from tools.omr.staged import arc_with_its_neighbours as N
from tools.omr.staged import chord_tie_pair as CTP
from tools.omr.tests.arc_cut import bind, load_cut

FIX = pathlib.Path(__file__).parent / "fixtures" / "arc_held_ink_2759.json.gz"
HELD = "glyph/9/1/0/0/14"
MATE = "glyph/9/1/0/0/11"
DEFAULTS = {e: "1" for e in (N.ENV_WHOSE_NOTES, N.ENV_PAIR, N.ENV_CHANGED_SIGN, W.ENV_ONE_END, W.ENV_OUTER)}


def _run(on: bool):
    case = json.loads(gzip.decompress(FIX.read_bytes()))["flute_288_p9"]
    env = dict(DEFAULTS, **({CTP.ENV_HELD: "1"} if on else {}))
    runs = bind(load_cut(case["rows"]), case["page"], env)
    return runs, next(e for e in runs if e["ordinal"] == case["runs"][0])


def test_2759_CONTROL_with_the_switch_off_the_outer_note_rule_writes_a_tie_onto_the_held_head():
    _runs, e = _run(False)
    assert e["status"] == "written" and e["kind"] == "tie" and e["rule"] == W.RULE_OUTER
    assert HELD in (e["start"], e["stop"]) and CTP.HELD_KEY not in e
    assert e[W.OUTER_KEY]["was"]["start"] == MATE          # the binder, without the held head, had given the curve to the note on its stem: a slur


def test_2759_with_the_switch_on_the_curve_is_written_neither_on_the_held_head_nor_on_the_note_beside_it():
    off, was = _run(False)
    on, e = _run(True)
    assert e[CTP.HELD_KEY] == {"refused": CTP.HELD_WORD, "candidates": [HELD], "margin": None}
    assert all(HELD not in CTP._named(r) for r in on)
    assert e["status"] == "abstained" and e["why"] == CTP.HELD_WORD and e["kind_unread"] and e["start"] == MATE          # red, seen, not written
    assert "kind" not in e and "rule" not in e
    assert [r for r in on if r["ordinal"] != e["ordinal"]] == [r for r in off if r["ordinal"] != was["ordinal"]]


def test_2759_the_guard_puts_back_only_what_a_rule_newly_put_on_held_ink():
    before = [{"status": "abstained", "why": "unread_ink_at_end"}, {"status": "written", "kind": "tie", "start": "a", "stop": "b"},
              {"status": "written", "kind": "tie", "start": "c", "stop": "d"}]
    out = [dict(before[0]), dict(before[1]), dict(before[2])]
    out[0].update(status="written", kind="slur", start="h", stop="x")
    out[0].pop("why")
    out[1][CTP.PARTNER_KEY] = {"fails": [], "start_keys": ["h"], "stop_keys": ["y"], "written_on": ["obs:1"]}
    assert CTP.keep_off_held_ink(out, before, ["h"]) == [0, 1]
    assert out[0]["status"] == "abstained" and out[0]["why"] == "unread_ink_at_end" and "start" not in out[0]
    assert out[1]["kind"] == "tie" and out[1][CTP.PARTNER_KEY] == {"fails": [CTP.HELD_WORD], "start_keys": ["h"], "stop_keys": ["y"]}
    assert out[2] == before[2] and CTP.HELD_KEY not in out[2]


def test_2759_what_goes_back_onto_the_held_heads_stem_mate_is_not_written():
    before = [{"status": "written", "kind": "slur", "start": "m", "stop": "z", "rule": "r", "left": {"head": "m"}}]
    out = [dict(before[0], kind="tie", start="h")]
    CTP.keep_off_held_ink(out, before, ["h"], {"h": ["m"]})
    assert out[0]["status"] == "abstained" and out[0]["why"] == CTP.HELD_WORD and out[0]["kind_unread"] and "kind" not in out[0]
    assert (out[0]["start"], out[0]["stop"]) == ("m", "z")
