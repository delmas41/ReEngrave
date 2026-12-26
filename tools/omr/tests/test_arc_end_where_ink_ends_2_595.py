"""ROADMAP 2.595 r3: an arc ends at the note its own ink runs into (`OMR_ARC_END_WHERE_ITS_INK_ENDS`, built OFF), and an arc with its kind unread is drawn
dashed in the unread red (`OMR_ARC_UNREAD_KIND_DRAWN`, built OFF, now default ON). Real numbers (page px, 600 dpi) from the 20261214 gathered records re-adjudicated on this
tree (benchmarks/ties-and-slurs-2595-2026-12, r3):

  Litolff p2 Horns bar 44 run obs:064915 (Sean's bar truth: tied): its left end was refused `unread_ink_at_end`; the traced ink, followed on through the claimed
  head (ext end 1975.0, 2737.5), ends inside head glyph/2/1/4/10/3 and no other -- bound there ON, and the tie is written (right).
  Litolff p3 run obs:098942 left end (`end_far_beyond_head`): the ink stops on blank paper 2 spaces from the chord -- stays open (the NEVER).
"""
import xml.etree.ElementTree as ET

from tools.omr.staged import page_arc_bind as PB
from tools.omr.staged import bar_truth as BT
from tools.omr.staged import export as SX


def H(key, cx, cy, w, h):
    return {"key": key, "cx": cx, "cy": cy, "w": w, "h": h}


HORNS_44 = [H("glyph/2/1/4/10/3", 1976.7, 2731.9, 24.7, 18.1), H("glyph/2/1/4/10/4", 1975.2, 2710.5, 26.3, 20.0)]
P3_CHORD = [H("glyph/3/0/0/1/2", 673.4, 390.2, 21.7, 22.9), H("glyph/3/0/0/1/8", 674.8, 416.7, 22.8, 15.8), H("glyph/3/0/0/1/11", 672.3, 403.8, 17.7, 14.0)]


def test_switches_by_default(monkeypatch):
    monkeypatch.delenv(PB.ENV_WHERE_INK_ENDS, raising=False)
    assert not PB.where_ink_ends_enabled()          # the ink-end switch stays OFF
    monkeypatch.setenv(PB.ENV_WHERE_INK_ENDS, "1")
    assert PB.where_ink_ends_enabled()
    for env, fn in ((PB.ENV_UNREAD_KIND_DRAWN, PB.unread_kind_drawn_enabled), (PB.ENV_TWO_RUNS_ONE_PAIR_MARKED, PB.two_runs_one_pair_marked_enabled)):
        monkeypatch.delenv(env, raising=False)
        assert fn()                                  # ON when unset (landed 2026-12-20)
        monkeypatch.setenv(env, "0")
        assert not fn()


def test_horns_44_the_ink_runs_into_its_own_head():
    d = {"x_left_ext": 1975.0, "y_left_ext": 2737.5}
    assert PB.ink_ends_on(d, "left", HORNS_44)["key"] == "glyph/2/1/4/10/3"


def test_never_an_end_on_blank_paper():
    d = {"x_left_ext": 709.0, "y_left_ext": 361.0}
    assert PB.ink_ends_on(d, "left", P3_CHORD) is None


def test_never_inside_two_heads():
    twin = [H("a", 1976.7, 2731.9, 24.7, 18.1), H("b", 1976.0, 2736.0, 24.7, 18.1)]
    assert PB.ink_ends_on({"x_left_ext": 1975.0, "y_left_ext": 2737.5}, "left", twin) is None


def test_the_asked_refusals_are_the_ones_about_other_marks():
    assert set(PB.WHERE_INK_ENDS_ASKS) == {"continues_in_another_curve", "unread_ink_at_end", "two_columns_at_end", "end_far_beyond_head"}
    assert "edge" not in PB.WHERE_INK_ENDS_ASKS


def test_the_drawn_unread_arc_is_dashed_red_start_and_stop():
    ev = {"noteheads": [{"unread_slur_numbers": [2]}]}
    xml = '<note><notations><slur number="2" type="start"/><slur number="1" type="start"/></notations></note>'
    out = SX._dashed_unread_slurs(ev, xml)
    assert '<slur number="2" type="start" line-type="dashed" color="%s"/>' % SX.UNREAD_BAR_MARK_COLOR in out
    assert '<slur number="1" type="start"/>' in out
    stop = SX._dashed_unread_slurs({"noteheads": [{"unread_slur_stop_numbers": [2]}]}, '<slur number="2" type="stop"/>')
    assert 'line-type="dashed"' in stop
    assert SX._dashed_unread_slurs(None, xml) == xml          # nothing drawn: the note's text is unchanged


def test_bar_truth_scores_the_drawn_arc_as_a_mark_not_a_slur():
    note = ET.fromstring('<note><pitch><step>C</step><octave>5</octave></pitch><notations>'
                         '<slur number="1" type="start" line-type="dashed" color="%s"/><slur number="2" type="start"/></notations></note>' % SX.UNREAD_BAR_MARK_COLOR)
    sls = note.findall("notations/slur")
    assert BT._drawn_unread_arc(note, sls[0]) and not BT._drawn_unread_arc(note, sls[1])
