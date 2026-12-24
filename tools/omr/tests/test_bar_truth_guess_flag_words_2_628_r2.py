"""ROADMAP 2.628 round 2 (Job B) -- our blue "clef" / "key" words are FLAGS of a guessed header fact, not words of his: the bar-truth scorer
counts neither as a right, wrong or extra word, and counts them on their own line (`guess_flags`). The two direction blocks below are copied
verbatim from what the exporter writes (`export.py`, 2.481 / 2.628 / 2.628 r2); round 1 scored two of them as "mark:word right -> wrong, blue"
(full-size Litolff p7 Viola 206, p9 Cello 288)."""
import xml.etree.ElementTree as ET

from tools.omr.staged import bar_truth as BT

DIR = '''<direction placement="above"><direction-type><words color="%s">%s</words></direction-type></direction>'''


def _part(*dirs):
    body = "".join(dirs)
    return ET.fromstring('<part id="P1"><measure number="1"><attributes><divisions>1</divisions></attributes>%s'
                         '<note><pitch><step>C</step><octave>4</octave></pitch><duration>4</duration></note></measure></part>' % body)


def test_blue_clef_and_key_words_are_not_marks():
    p = _part(DIR % (BT.BLUE, "clef"), DIR % (BT.BLUE, "key"))
    assert BT.part_marks(p) == [[]]
    assert BT.part_mark_flags(p) == [{}]


def test_a_printed_word_and_a_non_blue_key_word_are_still_marks():
    p = _part(DIR % (BT.BLUE, "clef"), DIR % ("#000000", "dolce"))
    assert [BT.mark_kind(k) for k in BT.part_marks(p)[0]] == ["word"]
    # a word that merely reads "key" in another colour is a word of the page, not our flag
    q = _part(DIR % ("#000000", "key"))
    assert BT.part_marks(q) == [["key"]]


def test_the_flags_are_counted_on_their_own_line():
    xml = ('<score-partwise><part-list/><part id="P1"><measure number="1">%s%s</measure><measure number="2">%s</measure></part></score-partwise>'
           % (DIR % (BT.BLUE, "clef"), DIR % (BT.BLUE, "key"), DIR % (BT.BLUE, "key")))
    assert BT.guess_flags_in(xml) == {"clef": 1, "key": 2}
