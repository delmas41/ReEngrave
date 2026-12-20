"""ROADMAP 2.593 round 8 (tooling, `bar_truth`): the scorer reads what the file wrote on the arc ELEMENT. A tie or slur the file wrote GUESSED
(`color` on the `<tied>`/`<slur>` element, the guess on its note) is seen blue, never hidden; our blue reason words are our own flag, never a
word of the page. Real cases: Litolff p2 Viola bar 36 (Eb4 tied; the file wrote a blue slur) and p3 Horns bar 54 (C5 tied, same)."""
from tools.omr.staged import bar_truth as BT

BLUE = BT.BLUE


def _file(notations, words=""):
    return ('<?xml version="1.0"?><score-partwise><part-list/><part id="P1">'
            '<measure number="36"><attributes><divisions>4</divisions></attributes>' + words +
            '<note rg="glyph/2/1/9/2/3"><pitch><step>E</step><alter>-1</alter><octave>4</octave></pitch><duration>16</duration><voice>1</voice>'
            '<type>whole</type><notations>' + notations + '</notations></note></measure>'
            '<measure number="37"><note rg="glyph/2/1/9/3/1"><pitch><step>E</step><alter>-1</alter><octave>4</octave></pitch><duration>16</duration>'
            '<voice>1</voice><type>whole</type></note></measure></part></score-partwise>')


def _truth(marks=""):
    p = lambda cell, bar: dict(system=1, staff=9, cell=cell, bar=bar, staff_name="Viola", cell_box_page_px=[0, 0, 1, 1])  # noqa: E731
    return {("litolff", 2): [dict(place=p(2, "36"), events="Eb4/1~", marks=marks, kinds_complete=["notes", "marks"]),
                             dict(place=p(3, "37"), events="Eb4/1", marks="", kinds_complete=["notes", "marks"])]}


def _kind(its, k):
    return [(i["verdict"], i["seen"]) for i in its if i["kind"] == k]


def test_a_tie_written_as_a_blue_slur_is_seen_blue():
    its = BT.score_file(_file('<slur color="%s" id="rg-arc-guess-obs1-start" number="1" type="start"/>' % BLUE), "litolff", truth=_truth())["items"]
    assert _kind(its, "tie") == [("wrong", "blue")]


def test_a_tie_written_as_a_plain_slur_stays_hidden():
    its = BT.score_file(_file('<slur number="1" type="start"/>'), "litolff", truth=_truth())["items"]
    assert _kind(its, "tie") == [("wrong", "hidden")]


def test_a_blue_slur_the_page_does_not_print_is_seen_blue():
    x = _file('<slur color="%s" number="1" type="start"/>' % BLUE).replace(
        "<type>whole</type></note></measure></part>", '<type>whole</type><notations><slur color="%s" number="1" type="stop"/></notations></note>'
        '</measure></part>' % BLUE)
    its = BT.score_file(x, "litolff", truth=_truth())["items"]
    assert ("wrong", "blue") in _kind(its, "slur")


def test_our_blue_reason_words_are_no_word_of_the_page():
    w = '<direction><direction-type><words color="%s">tie or slur: follows a guessed note</words></direction-type></direction>' % BLUE
    its = BT.score_file(_file('<tied type="start"/>', words=w).replace("<duration>16</duration><voice>1</voice>\n", ""), "litolff",
                        truth=_truth())["items"]
    assert not [i for i in its if i["kind"] == "mark:word"]


def test_a_blue_word_of_the_page_is_still_scored():
    w = '<direction><direction-type><words color="%s">pizz.</words></direction-type></direction>' % BLUE
    its = BT.score_file(_file("", words=w), "litolff", truth=_truth())["items"]
    assert [(i["verdict"], i["seen"]) for i in its if i["kind"] == "mark:word"] == [("wrong", "blue")]
