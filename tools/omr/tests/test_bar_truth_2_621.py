"""ROADMAP 2.621 (tooling, `bar_truth`): an arc seen and not joined -- a slur drawn DASHED in the guess blue, its kind open, its words "arc: ends not
joined" (`OMR_ARC_SEEN_NOT_JOINED_DRAWN`) -- is scored apart: `seen`, never right and never a plain wrong. His arc it lands on is "seen" with how
(both ends his notes / one note off / further); a curve where he prints no slur is "seen" (beside his arc already given to a plain slur / his tie at
its first note / he has none), never a plain extra; his tie a seen curve starts on is "seen", not wrong; our words are no word of the page. A plain
slur is paired with his first, so a seen curve never moves a plain slur's verdict; a file with no such curve scores exactly as before.

The controls are the REAL Brahms p1 + p4 export of the 2.620 saved record, re-exported unset (byte-identical to main) and with the switch on
(`data_bar_truth_2_621/`), against Sean's answered bars."""
import gzip
import pathlib
from unittest import mock

from tools.omr.staged import bar_truth as BT

D = pathlib.Path(__file__).parent / "data_bar_truth_2_621"
UNSET = gzip.decompress((D / "br014.unset.musicxml.gz").read_bytes()).decode()
ON = gzip.decompress((D / "br014.on.musicxml.gz").read_bytes()).decode()


def _seen(res):
    return [i for i in res["items"] if i["verdict"] == "seen"]


def test_a_file_without_seen_curves_has_no_seen_item():
    assert _seen(BT.score_file(UNSET, "brahms", [1, 4])) == []


def test_unset_to_on_moves_nothing_right_to_wrong():
    c = BT.compare_files(UNSET, ON, "brahms", [1, 4])["counts"]
    for k, v in c.items():
        for m in ("right->wrong", "unwritten->wrong", "right->gone", "wrong->gone"):
            assert not v.get(m), (k, m, v.get(m))
    assert c["slur"].get("unwritten->seen") and c["slur"].get("right->seen")


def test_his_arc_seen_on_both_his_notes_and_one_note_off():
    s = _seen(BT.score_file(ON, "brahms", [1]))
    how = {(i["kind"], i["page"], i["staff"], i["sub"]): i.get("seen_how") for i in s}
    assert how[("slur", 1, 8, "slur beat 0 -> bar 22 beat 2.5")] == "both ends his notes"          # p1 Violin bar 22
    assert how[("slur", 1, 10, "slur beat 1 -> bar 12 beat 2.5")] == "one note off"                # p1 Violin bar 12: drawn from beat 1.5
    assert how[("tie", 1, 11, "beat 2.5 Ab3")] == "on his note"                                    # p1 Viola bar 11: his tie, our curve


def test_a_seen_curve_where_he_prints_none_is_apart_from_extras():
    s = _seen(BT.score_file(ON, "brahms", [4]))
    assert [i["seen_how"] for i in s if i["staff"] == 13 and i["sub"].startswith("seen arc beat 1.5")] == ["he has none"]   # p4 Contrabass bar 64
    ex = [i for i in BT.score_file(ON, "brahms", [1, 4])["items"] if i["kind"] == "slur" and i["sub"].startswith("extra") and "seen arc" in i["got"]]
    assert ex == []


def test_a_seen_curve_is_never_right():
    for i in BT.score_file(ON, "brahms", [1, 4])["items"]:
        assert not (i["verdict"] == "right" and "seen arc" in (i.get("got") or "")), i


def test_our_words_are_no_word_of_the_page():
    w = lambda x: sorted((i["page"], i["staff"], i["sub"], i["verdict"]) for i in BT.score_file(x, "brahms", [1, 4])["items"] if i["kind"] == "mark:word")  # noqa: E731
    assert w(UNSET) == w(ON)


def test_the_control_fails_where_the_curve_is_read_as_a_plain_slur():
    """Run where it fails: the dashed blue read as any blue slur (main before this change) -- his arcs come out right, ours as extras."""
    with mock.patch.object(BT, "_seen_arc_drawn", lambda sl: False), mock.patch.object(BT, "OUR_BLUE_REASON_WORDS",
                                                                                     BT.OUR_BLUE_REASON_WORDS - {"arc: ends not joined"}):
        c = BT.compare_files(UNSET, ON, "brahms", [1, 4])["counts"]
    assert c["slur"].get("right->wrong") and c["mark:word"].get("right->wrong")
