"""ROADMAP 2.507 round 3 -- two things the score against Sean's bars could not see (tooling only; no exported byte).

  TRILL         `part_marks` never read `<trill-mark/>`, so a trill the file DID write scored as unread (2.513: Brahms p1 Violin I and II, bar 8).
  UNWRITTEN->RIGHT  `compare_items` counts a note the OFF arm left out and the ON arm wrote right, but the printed OFF -> ON table left the column out
                (2.511 round 1 read "0" from it when 2 notes had come right).
The CONTROLS are REAL bars cut from saved exports (`benchmarks/bar-truth-first-loss-2026-12/real_cases/`, cutter `real_cases.py`): the 12-13 night's
Brahms bars, and one bar of a REAL pair of arms (2.511's one-third arm, OFF and ON). `controls_2507_r3.py` shows each FAILS on the module before this round.
"""
import pathlib
import xml.etree.ElementTree as ET

import pytest

from tools.omr.staged import bar_truth as BT

DIR = pathlib.Path(__file__).resolve().parents[3] / "benchmarks" / "bar-truth-first-loss-2026-12" / "real_cases"


def trill_items(mod, name, staves):
    """The trill items of the cut bars only (the truth page holds his other bars; the cut file holds none of them)."""
    res = mod.score_file((DIR / (name + ".xml")).read_text(), "brahms", [1])
    return [i for i in res["items"] if i["kind"] == "mark:trill" and i["staff"] in staves and i["cell"] in (0, 5)]


def check_trill(mod):
    """Failures ([] = holds). Shared with controls_2507_r3.py, which runs it against the module before this round."""
    bad = []
    its = trill_items(mod, "brahms_violin_i_ii_8_trill_written", (9, 10))
    if len(its) != 2 or any(i["verdict"] != "right" for i in its):
        bad.append("Violin I and II bar 8 each write a trill and the truth has one: %s" % [(i["staff"], i["verdict"]) for i in its])
    ex = trill_items(mod, "brahms_oboe_13_trill_written_none_printed", (1,))
    if len(ex) != 1 or ex[0]["verdict"] != "wrong" or ex[0]["truth"] != "none":
        bad.append("the never: a trill written where the truth has none is an extra, not a free pass: %s" % [(i["verdict"], i["truth"]) for i in ex])
    return bad


def test_a_written_trill_mark_is_the_truths_tr():
    assert check_trill(BT) == []


PAIR = "litolff_trumpets_52_unwritten_to_right"


def pair_table(mod):
    off, on = [(DIR / ("%s.%s.xml" % (PAIR, a))).read_text() for a in ("off", "on")]
    res = mod.compare_files(off, on, "litolff", [3])
    return res, mod.moves_table(res)


def check_table(mod):
    bad = []
    res, lines = pair_table(mod)
    got = {k: res["counts"].get(k, {}).get("unwritten->right", 0) for k in ("pitch", "value", "tie")}
    if got != {"pitch": 1, "value": 1, "tie": 1}:
        bad.append("the pair (Litolff Trumpets bar 52: C5, its value, its tie unwritten OFF, right ON) moves one of each: %s" % got)
    pitch = [x for x in lines if x.split()[0] == "pitch"]
    if not pitch or "unwritten->right   1 (HIDDEN 1)" not in pitch[0]:
        bad.append("the printed table carries unwritten->right with the HIDDEN split: %s" % pitch)
    return bad


def test_the_table_prints_unwritten_to_right_with_the_split():
    assert check_table(BT) == []


def test_no_other_column_changes_meaning():
    res, lines = pair_table(BT)
    row = [x for x in lines if x.split()[0] == "pitch"][0]
    assert row.index("right->wrong") < row.index("wrong->right") < row.index("unwritten->wrong") < row.index("right->gone") < row.index("unwritten->right")
    assert "right->wrong   0 | wrong->right   0 | unwritten->wrong   0 | right->gone   0" in row


def test_lane_report_lines_carry_the_column():
    res, _ = pair_table(BT)
    res["naturals"] = None
    assert any("unwritten->right   1 (HIDDEN 1)" in x for x in BT.lines_for_report(res))


def test_other_ornaments_stay_unread_because_the_truth_has_no_kind_for_them():
    # ROADMAP 2.617: the accent IS read now (his `accent@beat`); the tenuto, turn and mordent still are not
    xml = '<part id="P1"><measure number="1"><attributes><divisions>1</divisions></attributes><note><pitch><step>C</step><octave>5</octave></pitch><duration>4</duration><type>whole</type><notations><articulations><accent/><tenuto/></articulations><ornaments><turn/><mordent/></ornaments></notations></note></measure></part>'
    assert BT.part_marks(ET.fromstring(xml)) == [["accent"]]
