"""ROADMAP 2.595 r5: two rules on real cases.

1. `page_arc_bind.ink_ends_in_one_column` (inside `OMR_ARC_END_WHERE_ITS_INK_ENDS`): an end the binder left `two_columns_at_end` whose ink ends in ONE
   note's column, within a stem's length on the notes' side, ends at that note. Cases: Brahms p1 (Breitkopf) runs from the saved r3 probe, page px.
2. `export._mark_slur_over_its_own_tie` (inside `OMR_ARC_UNREAD_KIND_DRAWN`): a slur ending where a tie from a later note of one held pitch ends is
   drawn unread. Case: Litolff p3 Horns 62-64 (his ties 62~63~64; the file wrote a slur 62->64)."""
from tools.omr.staged import page_arc_bind as PB
from tools.omr.staged import export as E

SP = 27.5


def _h(key, cx, cy, w, h, ink=None):
    d = {"key": key, "cx": cx, "cy": cy, "w": w, "h": h}
    if ink:
        d["ink_cx"], d["ink_cy"] = ink
    return d


def _end(x, y):
    return {"x_right_page": x, "y_right_page": y}


def test_flute_11_slur_ends_at_the_beamed_chord_under_its_stem():
    # obs:098140: his slur 11/0.5 -> 11/2.0 under the tie Cb6~Cb6; the ink ends below the 2.0 chord (3/6, 3/26), its stem's end
    heads = [_h("3/6", 3409.2, 519.0, 39.5, 33.0, (3411.0, 521.4)), _h("3/11", 3320.9, 504.7, 40.6, 33.2), _h("3/12", 3321.4, 535.5, 41.1, 31.6),
             _h("3/15", 3478.1, 506.2, 46.6, 31.9, (3477.5, 508.4)), _h("3/16", 3478.5, 536.3, 40.9, 33.2, (3477.0, 536.6)),
             _h("3/26", 3410.1, 548.3, 39.2, 30.5, (3409.6, 548.0))]
    got = PB.ink_ends_in_one_column(_end(3384.2, 648.0), "right", "below", heads, SP)
    assert got is not None and got["key"] == "3/26"          # the chord's member nearest the end (the stem end's), his 11/2.0


def test_bassoon_11_and_viola_17():
    bsn = [_h("3/9", 3415.0, 1343.5, 38.7, 34.3, (3416.5, 1345.9)), _h("3/11", 3321.8, 1385.1, 39.2, 34.1, (3326.4, 1384.9)),
           _h("3/12", 3322.0, 1327.8, 39.0, 34.6, (3320.8, 1327.5)), _h("3/14", 3484.1, 1386.8, 39.0, 36.5, (3487.1, 1385.6)),
           _h("3/15", 3482.5, 1330.2, 37.3, 34.9, (3485.1, 1329.9)), _h("3/17", 3415.7, 1372.8, 41.1, 30.2, (3415.7, 1372.6))]
    assert PB.ink_ends_in_one_column(_end(3392.8, 1484.1), "right", "below", bsn, SP)["key"] == "3/17"
    vla = [_h("3/4", 3028.3, 6563.6, 39.0, 32.6, (3030.0, 6563.8)), _h("3/7", 2952.0, 6549.3, 39.9, 31.7, (2949.0, 6550.0)),
           _h("3/8", 2878.3, 6618.8, 39.9, 32.9, (2876.9, 6620.6))]
    assert PB.ink_ends_in_one_column(_end(2935.6, 6611.2), "right", "below", vla, SP)["key"] == "3/7"


def test_never_a_second_side_by_side_nor_the_far_side_nor_beyond_a_stem():
    # Brahms p1 Bassoon 11/2.5 (obs:098167): the end stands under a chord with a second (4/0, 4/7 side by side) -- two columns, refused
    sec = [_h("4/0", 3727.2, 1344.4, 39.4, 33.6, (3724.1, 1345.9)), _h("4/3", 3652.8, 1386.3, 38.7, 33.6, (3655.8, 1386.1)),
           _h("4/7", 3761.3, 1359.5, 36.3, 34.3, (3763.8, 1359.0)), _h("4/9", 3648.3, 1330.9, 41.5, 33.2, (3648.0, 1330.7))]
    assert PB.ink_ends_in_one_column(_end(3746.9, 1466.1), "right", "below", sec, SP) is None
    one = [_h("3/7", 2952.0, 6549.3, 39.9, 31.7, (2949.0, 6550.0))]
    assert PB.ink_ends_in_one_column(_end(2935.6, 6611.2), "right", "above", one, SP) is None          # the head on the arc's far side
    assert PB.ink_ends_in_one_column(_end(2935.6, 6549.3 + 5.0 * SP), "right", "below", one, SP) is None  # farther than a stem is long


def test_slur_over_its_own_tie_drawn_unread():
    # Litolff p3 Horns: 13/2 G4 (bar 62), 14/2 G4 (63), 15/1 G4 (64); written tie 14/2 -> 15/1; written slur 13/2 -> 15/1 (one traced curve over both ties)
    a, b, c = {"pitch": "G4"}, {"pitch": "G4"}, {"pitch": "G4"}
    counters = {}
    E._mark_slur_over_its_own_tie([(1, a, c, (0, 0.0))], [(b, c)], counters)
    assert a["unread_slur_numbers"] == [1] and c["unread_slur_stop_numbers"] == [1] and counters["slur_over_its_own_tie_drawn_unread"] == 1
    assert E.ARC_KIND_UNREAD_WORD in a["unread_arc_words"]


def test_never_a_slur_that_starts_with_its_tie_nor_two_pitches():
    a, c = {"pitch": "Cb6"}, {"pitch": "Cb6"}
    E._mark_slur_over_its_own_tie([(1, a, c, (0, 0.0))], [(a, c)], {})            # his slur over a tie starts WITH the tie: plain
    assert "unread_slur_numbers" not in a
    a, b, c = {"pitch": "Bb3"}, {"pitch": "Ab3"}, {"pitch": "Ab3"}
    E._mark_slur_over_its_own_tie([(1, a, c, (0, 0.0))], [(b, c)], {})            # a slur from another pitch: plain
    assert "unread_slur_numbers" not in a


def test_the_tie_under_a_column_bound_slur_stays(monkeypatch):
    # Brahms p1 Viola 17-18: run obs:098112 (slur F3 2/1 -> D4 3/7, its right end `ink_ends_in_column`) witnesses box 2/12, the record's tie F3 2/1 -> F3 3/8
    monkeypatch.setenv("OMR_ARC_END_WHERE_ITS_INK_ENDS", "1")
    run = {"row": "obs:098112", "status": "written", "kind": "slur", "start": "g/2/1", "stop": "g/3/7", "witnesses": ["g/2/12", "g/3/25"],
           "left": {"head": "g/2/1"}, "right": {"head": "g/3/7", "ink_ends_in_column": True}}
    plan = {"runs": [run]}
    assert E._slur_over_this_tie_only(plan, ("g/2/1", "g/3/8"), ["g/2/12"])
    assert not E._slur_over_this_tie_only(plan, ("g/2/1", "g/3/7"), ["g/2/12"])            # the same two notes: one curve
    plain = dict(run, right={"head": "g/3/7"})
    assert not E._slur_over_this_tie_only({"runs": [plain]}, ("g/2/1", "g/3/8"), ["g/2/12"])  # bound another way: 2.305 r3 stands
    monkeypatch.setenv("OMR_ARC_END_WHERE_ITS_INK_ENDS", "0")
    assert not E._slur_over_this_tie_only(plan, ("g/2/1", "g/3/8"), ["g/2/12"])
