"""ROADMAP 2.594 round 3 (tooling): a dynamic the file wrote BLUE as `dyn.` with its candidates (a narrowed dynamic, `export._dynamic_guess`) is
SEEN blue by the bar-truth scorer, never hidden. The real case: Litolff p2 Violin II bar 26, a printed `p` the exporter wrote as a blue `dyn.`
(f/p) and the scorer counted as an unwritten, hidden dynamic."""
from tools.omr.staged import bar_truth as BT


def _bar(words):
    return ('<?xml version="1.0"?><score-partwise><part-list/><part id="P1"><measure number="26"><attributes><divisions>4</divisions></attributes>'
            '<note rg="glyph/2/0/8/9/1"><pitch><step>C</step><octave>5</octave></pitch><duration>2</duration><voice>1</voice><type>eighth</type></note>'
            + words + "</measure></part></score-partwise>")


def _truth(marks):
    return {("litolff", 2): [dict(place=dict(system=0, staff=8, cell=9, bar="26", staff_name="Violin II", cell_box_page_px=[0, 0, 1, 1]),
                                   events="C5/8", marks=marks, kinds_complete=["notes", "marks"])]}


def _dyn(its):
    return [(i["verdict"], i["flag"], i["seen"]) for i in its if i["kind"] == "mark:dynamic"]


def test_a_printed_p_written_as_a_blue_dyn_is_seen_blue_not_hidden():
    blue = '<direction><direction-type><words color="#1F6FEB">dyn.</words></direction-type></direction>'
    its = BT.score_file(_bar(blue), "litolff", truth=_truth("p"))["items"]
    assert _dyn(its) == [("unread", "blue", "blue")]


def test_with_no_dyn_written_the_printed_p_is_still_hidden():
    its = BT.score_file(_bar(""), "litolff", truth=_truth("p"))["items"]
    assert _dyn(its) == [("unread", None, "hidden")]


def test_a_plain_dyn_word_is_not_blue():
    plain = '<direction><direction-type><words>dyn.</words></direction-type></direction>'
    its = BT.score_file(_bar(plain), "litolff", truth=_truth("p"))["items"]
    assert [i["seen"] for i in its if i["kind"] == "mark:dynamic"] == ["hidden"]
