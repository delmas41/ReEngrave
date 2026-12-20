"""ROADMAP 2.465: in a bar of two voices the other voice's head is not a note a tie passes (`OMR_ARC_OTHER_VOICE_IS_NOT_BETWEEN`, default ON since 2026-12-12).
Controls from REAL numbers: Litolff p4 s0 st1 cells 1-2 (Sean's tie, 2026-12-12): ends `glyph/4/0/1/1/7` and `2/3` (stems up, arc above), the head between
`1/9` (the lower voice, no stem read, 5.4 sp under the arc). Page px of the 20261210-night record; sp = 15.75 px."""
from tools.omr.staged import page_arc_bind as PB

SP = 15.75
D = {"x_left_page": 646.0, "y_left_page": 546.5, "x_right_page": 791.0, "y_right_page": 546.0}
BY = {"L": {"cx": 629.9, "cy": 551.4}, "R": {"cx": 803.6, "cy": 545.2}, "LOW": {"cx": 671.5, "cy": 631.6}}


def test_flag_on_by_default_and_deny_list(monkeypatch):
    monkeypatch.delenv(PB.ENV_OTHER_VOICE_NOT_BETWEEN, raising=False)
    assert PB.other_voice_not_between_enabled()
    monkeypatch.setenv(PB.ENV_OTHER_VOICE_NOT_BETWEEN, "0")
    assert not PB.other_voice_not_between_enabled()


def test_lower_voice_head_far_under_the_arc_is_not_between():          # case A: fails OFF (it counted), passes ON
    assert PB.drop_other_voice(["LOW"], "L", "R", "above", {"L": 1, "R": 1}, BY, D, SP) == []


def test_down_stem_head_is_the_other_voice():
    by = dict(BY, LOW={"cx": 671.5, "cy": 600.0})
    assert PB.drop_other_voice(["LOW"], "L", "R", "above", {"L": 1, "R": 1, "LOW": -1}, by, D, SP) == []


def test_never_a_slur_over_its_own_notes():                              # same-direction stem, or a head hugging the arc, stays between
    by = dict(BY, MID={"cx": 700.0, "cy": 560.0})
    assert PB.drop_other_voice(["MID"], "L", "R", "above", {"L": 1, "R": 1, "MID": 1}, by, D, SP) == ["MID"]
    assert PB.drop_other_voice(["MID"], "L", "R", "above", {"L": 1, "R": 1}, by, D, SP) == ["MID"]     # unread stem but near the arc


def test_never_when_ends_differ_unread_or_arc_on_the_far_side():
    assert PB.drop_other_voice(["LOW"], "L", "R", "above", {"L": 1, "R": -1}, BY, D, SP) == ["LOW"]
    assert PB.drop_other_voice(["LOW"], "L", "R", "above", {"L": 1}, BY, D, SP) == ["LOW"]
    assert PB.drop_other_voice(["LOW"], "L", "R", "below", {"L": 1, "R": 1}, BY, D, SP) == ["LOW"]
