"""ROADMAP 2.595 way 2: two arcs from one note are two arcs (`OMR_ARC_TWO_AT_ONE_NOTE`, built OFF, now default ON). Sean 2026-12-16: "it is very common for there to be ties and slurs
together"; page-facts: of two stacked arcs the nearer is the tie (ROADMAP 2.75).

Controls are REAL traced points (page px, 600 dpi) of the 20261214 gathered records re-adjudicated on this tree (benchmarks/ties-and-slurs-2595-2026-12):

  Brahms p1 Bassoon bar 11 beat 2.5 -> bar 12 beat 0.5: Sean's bar truth prints a tie AND a slur over the same two notes. The page pass traced two runs,
  `obs:098160` (the lower cap) and `obs:098166` (the higher cap), and bound BOTH to the same two notes; both read "tie" (one pitch), and the file wrote one tie.
  Brahms p0 `obs:098004` / `obs:098028`: ONE printed curve traced twice (their points coincide over their common stretch) -- the NEVER: one curve is one arc.
"""
from tools.omr.staged import page_arc_bind as PB
from tools.omr.staged.adjudicators import ownership as OW

SP = 27.5
LOW_CAP = [[3504.5, 1304.5], [3511.4, 1302.0], [3528.6, 1295.9], [3535.5, 1293.4], [3544.1, 1291.6], [3552.7, 1289.9], [3561.2, 1290.8], [3568.1, 1289.9],
           [3585.3, 1290.8], [3592.2, 1292.5], [3599.1, 1292.5], [3607.7, 1295.9], [3616.2, 1298.5], [3623.1, 1302.0], [3630.0, 1304.5], [3636.9, 1308.8],
           [3643.8, 1311.4], [3671.2, 1331.2], [3678.1, 1331.2], [3679.8, 1332.9]]
HIGH_CAP = [[3487.3, 1248.7], [3494.2, 1245.2], [3501.1, 1241.8], [3508.0, 1238.4], [3516.6, 1234.9], [3525.2, 1232.3], [3533.8, 1228.9], [3542.3, 1228.0],
            [3549.2, 1225.5], [3556.1, 1224.6], [3563.0, 1222.9], [3585.3, 1221.2], [3592.2, 1220.3], [3599.1, 1220.3], [3607.7, 1220.3], [3616.2, 1220.3],
            [3623.1, 1220.3], [3630.0, 1220.3], [3636.9, 1221.2], [3643.8, 1222.0], [3652.3, 1222.9], [3659.2, 1224.6], [3666.1, 1224.6], [3673.0, 1226.3],
            [3681.6, 1228.9], [3690.2, 1230.6], [3698.8, 1234.1], [3707.3, 1237.5], [3714.2, 1240.9], [3721.1, 1243.5], [3728.0, 1247.8], [3736.6, 1252.1],
            [3740.0, 1254.7]]
TWICE_A = [[1175.6, 573.2], [1204.8, 532.8], [1244.4, 478.7], [1275.3, 465.8], [1282.2, 466.6], [1289.1, 466.6], [1297.7, 466.6], [1306.2, 467.5], [1313.1, 470.1],
           [1320.0, 472.7], [1326.9, 478.7], [1350.9, 505.3], [1357.8, 507.0], [1371.6, 531.1], [1381.9, 534.5], [1388.8, 551.7], [1405.9, 578.4]]
TWICE_B = [[1210.0, 503.6], [1244.4, 478.7], [1253.0, 474.4], [1261.6, 469.2], [1270.2, 466.6], [1278.8, 466.6], [1287.3, 466.6], [1294.2, 466.6], [1301.1, 466.6],
           [1308.0, 468.4], [1316.6, 471.8], [1326.9, 478.7], [1350.9, 505.3], [1357.8, 507.0], [1381.9, 534.5], [1395.6, 547.4], [1397.3, 549.1]]


def _c(row, pts, side, start="glyph/1/0/3/3/15", stop="glyph/1/0/3/4/9", kind="tie", thick=0.312):
    class Row:
        id = row
    return {"entry": {"row": row, "status": PB.WRITTEN, "kind": kind, "start": start, "stop": stop}, "side": side, "row": Row,
            "d": {"points": pts, "space_page_px": SP, "thickness_spaces": thick}}


def test_flag_on_by_default(monkeypatch):
    monkeypatch.delenv(PB.ENV_TWO_AT_ONE_NOTE, raising=False)
    assert PB.two_at_one_note_enabled()
    monkeypatch.setenv(PB.ENV_TWO_AT_ONE_NOTE, "0")
    assert not PB.two_at_one_note_enabled()


def test_the_two_caps_run_apart_by_their_ink():          # Bassoon bar 11: blank paper all along between the two curves
    got = PB.stacked_apart(LOW_CAP, HIGH_CAP, SP * 0.312)
    assert got is not None and got[0] > 2 * SP * 0.312 and got[1] < 0          # the high cap stands above (smaller y)


def test_bassoon_bar_11_the_farther_arc_ends_past_the_tie_so_it_is_marked_unread():
    # Sean's slur runs one note further than the tie (bar 12 beat 0.5, the tie stops at beat 0); the high cap's ink ends 2.2 sp past the tie's, its left end 0.6 sp:
    # bound short to the tie's notes. Before: merged silently into the one tie. Now: the tie stays, the farther arc is MARKED unread, never a slur on the wrong notes.
    low, high = _c("obs:098160", LOW_CAP, "above"), _c("obs:098166", HIGH_CAP, "above")
    OW._stacked_tie_and_slur({0: low, 1: high})
    assert low["entry"]["kind"] == "tie" and low["entry"]["status"] == PB.WRITTEN
    he = high["entry"]
    assert he["status"] == PB.ABSTAINED and he["kind_unread"] and he["why"] == "stacked_outer_ends_past_the_tie"
    assert 2.0 < he["stacked_past_spaces"] < 2.5


def test_order_does_not_matter():
    low, high = _c("obs:098160", LOW_CAP, "above"), _c("obs:098166", HIGH_CAP, "above")
    OW._stacked_tie_and_slur({0: high, 1: low})
    assert low["entry"]["kind"] == "tie" and high["entry"]["status"] == PB.ABSTAINED


def test_mechanism_the_farther_over_the_same_notes_is_a_slur():
    # MECHANISM ONLY (no real case on the three judged pages yet: the one real pair ends past the tie): the high cap cut to the tie's own stretch of x
    hi = [p for p in HIGH_CAP if LOW_CAP[0][0] - 10 <= p[0] <= LOW_CAP[-1][0] + 10]
    low, high = _c("obs:098160", LOW_CAP, "above"), _c("cut", hi, "above")
    OW._stacked_tie_and_slur({0: low, 1: high})
    assert (low["entry"]["kind"], high["entry"]["kind"], high["entry"]["rule"]) == ("tie", "slur", "stacked_outer_is_slur")
    flip = lambda pts: [[x, 3000.0 - y] for x, y in pts]          # under the notes the UPPER curve is the nearer
    a, b = _c("a", flip(LOW_CAP), "below"), _c("b", flip(hi), "below")
    OW._stacked_tie_and_slur({0: a, 1: b})
    assert (a["entry"]["kind"], b["entry"]["kind"]) == ("tie", "slur")


def test_never_one_curve_traced_twice():                   # Brahms p0 obs:098004 / obs:098028: their ink coincides -- one arc, left as it is
    assert PB.stacked_apart(TWICE_A, TWICE_B, SP * 0.25) is None
    a, b = _c("obs:098004", TWICE_A, "above", "x", "y", thick=0.25), _c("obs:098028", TWICE_B, "above", "x", "y", thick=0.25)
    OW._stacked_tie_and_slur({0: a, 1: b})
    assert (a["entry"]["kind"], b["entry"]["kind"]) == ("tie", "tie")


def test_never_two_curves_that_cross():                    # ink that touches anywhere along the common stretch tells nothing apart
    crossing = [[x, 2 * 1290.0 - y + (x - 3504.5) * 0.9] for x, y in LOW_CAP]
    assert PB.stacked_apart(LOW_CAP, crossing, SP * 0.312) is None


def test_never_two_sides_or_two_note_pairs():              # a cap and a cup are the chord's two ties (rule a), and other notes are other arcs
    low, cup = _c("a", LOW_CAP, "above"), _c("b", HIGH_CAP, "below")
    OW._stacked_tie_and_slur({0: low, 1: cup})
    assert (low["entry"]["kind"], cup["entry"]["kind"]) == ("tie", "tie") and cup["entry"]["status"] == PB.WRITTEN
    low, other = _c("a", LOW_CAP, "above"), _c("b", HIGH_CAP, "above", stop="glyph/1/0/3/4/3")
    OW._stacked_tie_and_slur({0: low, 1: other})
    assert other["entry"]["kind"] == "tie"


def test_never_three_on_one_pair():
    cs = {i: _c(str(i), pts, "above") for i, pts in enumerate((LOW_CAP, HIGH_CAP, [[x, y - 80.0] for x, y in HIGH_CAP]))}
    OW._stacked_tie_and_slur(cs)
    assert all(c["entry"]["kind"] == "tie" for c in cs.values())
