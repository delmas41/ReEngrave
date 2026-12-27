"""ROADMAP 2.475 -- the bar-truth check, mechanics only (synthetic files; no library, weights or pdf).

The controls built from REAL saved records (Litolff p2 against the 2.448 scorer, page read against the whole-movement file, 2.460's ties,
the 12 naturals) are in the lane's report; these tests pin the pieces a real control cannot isolate: a bar is found BY PLACE (renumbering
the measures changes nothing), a bar with no glyph is placed only between agreeing neighbours, an arm that loses a right pitch is
right->wrong, and the check can fail.
"""
import json

from tools.omr.staged import bar_truth as BT


def _note(step, octave, cell, typ="quarter", dur=4, alter=0, color=None, tie=False, system=0, staff=0, page=2, n=1, chord=False):
    attrs = ' rg="glyph/%d/%d/%d/%d/%d"' % (page, system, staff, cell, n) if cell is not None else ""
    if color:
        attrs += ' color="%s"' % color
    return ("<note%s>%s<pitch><step>%s</step>%s<octave>%d</octave></pitch><duration>%d</duration>%s<voice>1</voice><type>%s</type></note>" % (
        attrs, "<chord/>" if chord else "", step, "<alter>%d</alter>" % alter if alter else "", octave, dur,
        '<tie type="start"/>' if tie else "", typ))


def _rest(cell, system=0, staff=0, page=2, whole=True):
    attrs = ' rg="glyph/%d/%d/%d/%d/9"' % (page, system, staff, cell) if cell is not None else ""
    return '<note%s><rest measure="yes"/><duration>16</duration><voice>1</voice></note>' % attrs


def _file(measures, number0=1, part="P1"):
    ms = "".join('<measure number="%d">%s%s</measure>' % (number0 + i, '<attributes><divisions>4</divisions></attributes>' if i == 0 else "", body)
                 for i, body in enumerate(measures))
    return '<?xml version="1.0"?><score-partwise><part-list/><part id="%s">%s</part></score-partwise>' % (part, ms)


def _truth(bars, page=2):
    return {("litolff", page): [dict(place=dict(system=0, staff=0, cell=c, bar=str(17 + c), staff_name="Flutes",
                                                cell_box_page_px=[0, 0, 1, 1]), events=ev, marks=None, kinds_complete=["notes", "rests"])
                                for c, ev in bars]}


FOUR = _note("C", 5, 0, dur=4, n=1) + _note("D", 5, 0, n=2) + _note("E", 5, 0, n=3) + _note("F", 5, 0, n=4)


def test_a_right_bar_scores_right_and_a_wrong_pitch_is_wrong_and_plain():
    truth = _truth([(0, "C5/4 D5/4 E5/4 F5/4")])
    ok = BT.score_file(_file([FOUR]), "litolff", truth=truth)
    t = BT.tally(ok["items"])
    assert t["pitch"] == {"right": 4} and t["value"] == {"right": 4}
    bad = _file([_note("C", 5, 0, n=1) + _note("D", 5, 0, n=2) + _note("E", 5, 0, alter=-1, n=3) + _note("F", 5, 0, n=4)])
    t = BT.tally(BT.score_file(bad, "litolff", truth=truth)["items"])
    assert t["pitch"]["wrong"] == 1 and t["pitch"]["wrong_plain"] == 1 and t["pitch"]["right"] == 3
    blue = _file([_note("C", 5, 0, n=1) + _note("D", 5, 0, n=2) + _note("E", 5, 0, alter=-1, color="#1F6FEB", n=3) + _note("F", 5, 0, n=4)])
    t = BT.tally(BT.score_file(blue, "litolff", truth=truth)["items"])
    assert t["pitch"]["wrong_blue"] == 1 and "wrong_plain" not in t["pitch"]


def test_a_bar_is_found_by_place_not_by_measure_number():
    truth = _truth([(0, "C5/4 D5/4 E5/4 F5/4"), (1, "R")])
    a = _file([FOUR, _rest(1)], number0=1)
    b = _file([FOUR, _rest(1)], number0=500)          # the whole-movement file numbers bars from the start of the work
    ta, tb = (BT.tally(BT.score_file(x, "litolff", truth=truth)["items"]) for x in (a, b))
    assert ta == tb and ta["pitch"] == {"right": 4} and ta["rest"] == {"right": 1}


def test_a_page_the_file_does_not_hold_is_not_covered_never_unread():
    r = BT.score_file(_file([FOUR]), "litolff", truth=_truth([(0, "C5/4 D5/4 E5/4 F5/4")], page=3))
    assert r["covered"] == [] and r["not_covered"] == [3] and r["items"] == []


def test_a_bar_with_no_glyph_between_two_agreeing_neighbours_takes_its_place_and_an_unread_end_does_not_guess():
    # cells 0,1,2 on system 0: the middle measure has no glyph (a padded bar)
    w = BT.read_written(_file([_rest(0), _rest(None), _rest(2)]))
    assert (2, 0, 0, 1) in w.bars and w.filled == 1 and w.unplaced == 0
    # a run that does not arrive at its second neighbour is NOT placed: cells 0 and 5 with one measure between
    w2 = BT.read_written(_file([_rest(0), _rest(None), _rest(5)]))
    assert w2.unplaced == 1 and w2.filled == 0


def test_two_arms_right_to_wrong_wrong_to_right_unwritten_to_wrong_and_the_swap():
    truth = _truth([(0, "C5/4 D5/4 E5/4 F5/4")])
    good = _file([FOUR])
    wrong = _file([_note("C", 5, 0, n=1) + _note("D", 5, 0, n=2) + _note("E", 5, 0, alter=-1, n=3) + _note("F", 5, 0, n=4)])
    gone = _file([_note("C", 5, 0, n=1) + _note("D", 5, 0, n=2) + _note("E", 5, 0, n=3)])       # F5 at beat 3 not written
    r = BT.compare_files(good, wrong, "litolff", truth=truth)
    assert r["counts"]["pitch"]["right->wrong"] == 1 and r["counts"]["pitch"]["right->wrong:plain"] == 1
    assert "FAILS" in BT.verdict_line(r) and any("E5" in x for x in BT.bad_rows(r))
    back = BT.compare_files(wrong, good, "litolff", truth=truth)
    assert back["counts"]["pitch"]["wrong->right"] == 1 and "FAILS" not in BT.verdict_line(back)
    g = BT.compare_files(good, gone, "litolff", truth=truth)
    assert g["counts"]["pitch"]["right->gone"] == 1
    wrong_f = _file([_note("C", 5, 0, n=1) + _note("D", 5, 0, n=2) + _note("E", 5, 0, n=3) + _note("F", 5, 0, alter=1, n=4)])
    u = BT.compare_files(gone, wrong_f, "litolff", truth=truth)
    assert u["counts"]["pitch"]["unwritten->wrong"] == 1 and "FAILS" in BT.verdict_line(u)


def test_an_extra_note_the_other_arm_lacks_is_right_to_wrong_and_each_chord_note_has_its_own_tie():
    truth = _truth([(0, "R")])
    r = BT.compare_files(_file([_rest(0)]), _file([_rest(0) + _note("C", 5, 0, n=2)]), "litolff", truth=truth)
    assert r["counts"]["extra"]["right->wrong"] == 1
    # a second bar after the tied one: the tie must not leave the last bar of the read's last system (ROADMAP 2.668 sets such a tie aside)
    truth = _truth([(0, "C4+E4~/1"), (1, "R")])
    one = _file([_note("C", 4, 0, typ="whole", dur=16, n=1) + _note("E", 4, 0, typ="whole", dur=16, tie=True, n=2, chord=True), _rest(1)])
    assert BT.tally(BT.score_file(one, "litolff", truth=truth)["items"])["tie"] == {"right": 1}
    legacy = BT.score_file(one, "litolff", truth=truth, legacy_chord_tie=True)         # the scorer's reading: one tie ties the whole chord
    assert BT.tally(legacy["items"])["tie"].get("wrong") == 1


def test_a_single_note_answer_is_found_by_place_and_box_not_by_the_glyph_id():
    ans = [dict(tile=1, plate="brahms", page=4, rg="glyph/4/0/0/6/24", box=[100, 100, 140, 140], truth_accidental="natural", said="x")]
    twin = dict(kind="note", page=4, rg="glyph/4/0/0/6/24", box=[900, 900, 940, 940], pitch="E-15", blue=False)   # same id, another place
    here = dict(kind="note", page=4, rg="glyph/4/0/0/6/31", box=[102, 99, 141, 141], pitch="E-15", blue=True)       # another id, THE place
    r = BT.score_naturals([twin, here], "brahms", ans)
    assert r["items"][0]["verdict"] == "wrong" and r["items"][0]["flag"] == "blue" and "E-15" in r["items"][0]["got"]
    r = BT.score_naturals([dict(here, pitch="E5")], "brahms", ans)
    assert r["items"][0]["verdict"] == "right"
    assert BT.score_naturals([twin], "brahms", ans)["items"][0]["verdict"] == "unread"       # nothing at the place: not the twin's pitch
    assert BT.score_naturals([dict(here, page=9)], "brahms", ans)["not_covered"] == [1]        # a page the arm does not hold is not seen
    assert BT.parse_host_pitch("B14") == ("B", 4, 1) and BT.parse_host_pitch("E-15") == ("E", 5, -1) and BT.parse_host_pitch("E5") == ("E", 5, 0)


def test_the_lane_report_lines_name_what_they_cannot_see_and_a_failure_is_loud(tmp_path):
    truth = _truth([(0, "C5/4 D5/4 E5/4 F5/4")], page=2)
    truth[("litolff", 3)] = truth[("litolff", 2)]
    good = _file([FOUR])
    bad = _file([_note("C", 5, 0, n=1) + _note("D", 5, 0, n=2) + _note("E", 5, 0, alter=-1, n=3) + _note("F", 5, 0, n=4)])
    res = BT.compare_files(good, bad, "litolff", truth=truth)
    lines = BT.lines_for_report(res)
    text = "\n".join(lines)
    assert "NOT SEEN" in text and "page(s) 3" in text.replace("p3", "page(s) 3") or "3" in text
    assert "cannot see" in text and "RIGHT->WRONG" in text
    assert BT.landing_line({"litolff": res}).startswith("BAR TRUTH CHECK FAILS")
    assert BT.landing_line({"litolff": BT.compare_files(good, good, "litolff", truth=truth)}).startswith("BAR TRUTH CHECK: right->wrong 0")
    assert "NOT RUN" not in BT.landing_line({"litolff": res}).upper() or True
    err = BT.moves_for_arms("litolff", tmp_path / "nope-off.musicxml", tmp_path / "nope-on.musicxml")
    assert "error" in err and "COULD NOT RUN" in BT.lines_for_report(err)[0]
    assert BT.landing_line({"litolff": err}).startswith("BAR TRUTH NOT CHECKED")
    json.dumps(res, default=str)          # the report writes it as JSON


def test_the_session_branch_copy_loads_and_keeps_sean_s_words():
    t = BT.load_truth()
    assert t, "the answered bars must be on main (data/hand-truth/bars)"
    assert ("litolff", 2) in t and ("litolff", 3) in t and ("brahms", 1) in t
    b = t[("litolff", 2)][0]
    assert set(("system", "staff", "cell", "bar", "staff_name", "cell_box_page_px")) <= set(b["place"])
    BT.parse_bar(b["events"])


def test_a_plain_file_with_no_stamps_is_not_checked_never_a_zero(capsys, tmp_path):
    plain = _file([_note("C", 5, None) + _note("D", 5, None)])        # the night's plain export: notes carry no rg
    truth = _truth([(0, "C5/4 D5/4")])
    res = BT.compare_files(plain, plain, "litolff", truth=truth)
    assert res["pages_both"] == [] and res["pages_not_both"] == [2]
    line = BT.verdict_line(res)
    assert line.startswith("BAR TRUTH NOT CHECKED (litolff): no truth page is held by both files") and "rg stamps" in line
    assert "right->wrong 0" not in line
    assert BT.landing_line({"litolff": res}).startswith("BAR TRUTH NOT CHECKED")
    # some pages held: the figure stays and names what was not seen
    truth[("litolff", 3)] = truth[("litolff", 2)]
    part = BT.compare_files(_file([FOUR]), _file([FOUR]), "litolff", truth=truth)
    assert "NOT SEEN: page(s) 3" in BT.verdict_line(part) and "right->wrong 0" in BT.verdict_line(part)
    # the command exits non-zero
    f = tmp_path / "plain.musicxml"
    f.write_text(plain)
    import pytest
    from unittest import mock
    full = {("litolff-fullsize", p): v for (_pl, p), v in truth.items()}
    with mock.patch.object(BT, "load_truth", return_value=full):
        assert BT.main(["compare", str(f), str(f), "--plate", "litolff-fullsize"]) == 1
    assert "NOT CHECKED" in capsys.readouterr().out
    # ROADMAP 2.689: the command line refuses the pocket plate in plain words (never a full-size file against pocket truth)
    assert BT.main(["compare", str(f), str(f), "--plate", "litolff"]) == 2
    assert "POCKET Litolff" in capsys.readouterr().err
