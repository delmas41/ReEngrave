"""ROADMAP 2.593 r15: the second look at a two-step head. Every control is a REAL row of Sean's truth pages (Litolff), its candidates as
the first look filed them and its two witnesses as measured on the page raster (round 15 FINDINGS, `r15b/facts_litolff.json`)."""
from tools.omr.staged import head_place_second as HPS


def test_violin_289_is_written_at_the_step_both_witnesses_name():
    # glyph/10/1/8/1/1, p10 Violin 289: ink step 9 first, box step 8; his E-flat is step 8
    cs, c = HPS.order([9, 8], {"candidates": [8, 9], "line_entry": 8, "page_heads": 8})
    assert (cs, c) == ([8, 9], 8)


def test_horn_94_one_witness_silent_stays_as_today():
    # glyph/4/0/4/11/7, p4 Horn 94: line entry names 2, the page's heads are silent -> no reorder
    assert HPS.order([2, 1], {"candidates": [1, 2], "line_entry": 2, "page_heads": None}) == ([2, 1], None)


def test_violin_106_witnesses_agree_with_the_written_step():
    # glyph/4/1/8/8/10 (Sean's answer UNSETTLED): both witnesses read the top space, already written first
    assert HPS.order([1, 2], {"candidates": [1, 2], "line_entry": 1, "page_heads": 1}) == ([1, 2], 1)


def test_box_over_two_printed_heads_moves_and_stays_blue():
    # glyph/2/1/1/14/3: one box over two heads a second apart; both witnesses read 0; its near steps [-1, 0], box -1
    d = {"head_place_refused": "no reading of this head's ink fits", "head_place_ink_steps": [-1, 0]}
    near = HPS.near_steps(d, -1)
    assert near == [-1, 0]
    assert HPS.order(near, {"candidates": [-1, 0], "line_entry": 0, "page_heads": 0}) == ([0, -1], 0)


def test_three_right_heads_are_left_alone():
    # glyph/2/1/7/2/0 (A, written 2), glyph/2/0/7/5/10 (near steps, written 5), glyph/4/0/2/2/4 (A, written 2): his = written
    assert HPS.order([2, 1], {"line_entry": 2, "page_heads": 2}) == ([2, 1], 2)
    assert HPS.order([5, 4], {"line_entry": 5, "page_heads": 5}) == ([5, 4], 5)
    assert HPS.order([2, 3], {"line_entry": 2, "page_heads": 2}) == ([2, 3], 2)


def test_never_a_step_that_is_no_candidate_and_never_on_disagreement():
    assert HPS.order([4, 5], {"line_entry": 6, "page_heads": 6}) == ([4, 5], None)
    assert HPS.order([4, 5], {"line_entry": 4, "page_heads": 5}) == ([4, 5], None)
    assert HPS.order([4, 5], None) == ([4, 5], None)


def test_never_beyond_the_staff_the_ledger_lines_decide():
    # Mozart 40 (Baerenreiter) p6: far heads on ledger lines where both witnesses went against the plain read
    assert HPS.order([-7, -8], {"line_entry": -8, "page_heads": -8}) == ([-7, -8], None)
    assert HPS.order([9, 10], {"line_entry": 10, "page_heads": 10}) == ([9, 10], None)


def test_near_steps_only_where_written_as_today_with_two_steps():
    assert HPS.near_steps({"head_place_refused": "x", "head_place_ink_steps": [3]}, 3) is None
    assert HPS.near_steps({"head_place_refused": "x", "head_place_ink_steps": [3, 4], "head_place_candidates": [3, 4]}, 3) is None
    assert HPS.near_steps({"head_place_from_ink": 3}, 3) is None
    assert HPS.near_steps({"head_place_refused": "x", "head_place_ink_steps": [0, -1, 1]}, 0) == [0, -1, 1]


def test_the_pass_rides_the_place_flag_and_its_own_switch(monkeypatch):
    monkeypatch.setenv("OMR_HEAD_PLACE_FROM_INK", "1")
    assert HPS.enabled()
    monkeypatch.setattr(HPS, "SECOND_LOOK", False)
    assert not HPS.enabled()
    monkeypatch.setattr(HPS, "SECOND_LOOK", True)
    monkeypatch.delenv("OMR_HEAD_PLACE_FROM_INK")
    assert HPS.enabled()                      # ON when unset since the 2026-12-19 landing
    monkeypatch.setenv("OMR_HEAD_PLACE_FROM_INK", "0")
    assert not HPS.enabled()


def test_r16_the_gathered_row_carries_the_facts_adjudicate_reads():
    # r16: the facts are a gathered row (`Q.HEAD_PLACE_SECOND_LOOK`, value = the steps looked at); p10 Violin 289's as the page read files it
    class Row:
        value, detail = [8, 9], {"line_entry": 8, "page_heads": 8, "silent": None}
    f = HPS.facts_of([Row()])
    assert f["candidates"] == [8, 9] and HPS.order([9, 8], f) == ([8, 9], 8)
    assert HPS.facts_of([]) is None


def test_r16_which_heads_are_looked_at_and_which_make_the_page_pictures():
    # a two-step head (two readings fit) is looked at; one written as today with two near steps too; a plain head (ink = box) makes the
    # pictures; a head whose ink and box disagree does neither
    assert HPS.candidates_of({"head_place_candidates": [9, 8]}) == [8, 9]
    assert HPS.candidates_of({"head_place_refused": "x", "head_place_ink_steps": [-1, 0]}) == [-1, 0]
    assert HPS.candidates_of({"head_place_from_ink": 4}) is None
    assert HPS.plain_step_of({"head_place_from_ink": 4}) == 4
    assert HPS.plain_step_of({"head_place_from_ink": 4, "head_place_box_disagrees": 5, "head_place_candidates": [4, 5]}) is None
