"""ROADMAP 2.601 -- a lost curve is judged by its notes first (Sean, 2026-12-27: "you say it is an arc issue, we track those down and then it
ends up being a lost note issue"). A TIE needs its two notes' pitch: a tie whose start or stop note is wrong or never written hangs on that
note. A SLUR needs only its beats ("just landing on the correct beat is enough"): it hangs on an end only where NO note is written there.
The rows and items here are the ledger's and the scorer's own shapes (Litolff full size: Flutes bar 50, Bassoons bars 48-49)."""
from tools.omr.staged import bar_truth as BT
from tools.omr.staged import loss_ledger as LL


def item(kind, sub, verdict, got="", truth="", cell=0, t=0.0, q=4.0, **kw):
    return dict(kind=kind, page=2, system=0, staff=0, cell=cell, sub=sub, verdict=verdict, got=got, truth=truth, t=t, q=q, **kw)


def hung(items, it):
    BT.name_first_losses(items)
    return tuple(it["root"])


def test_a_tie_whose_start_note_is_written_a_line_off_hangs_on_the_pitch():
    p = item("pitch", "beat 0 F6", "wrong", got="G6", truth="F6")
    tie = item("tie", "beat 0 F6", "unread", truth="tied")
    assert hung([p, tie], tie) == BT._ikey(p)


def test_a_tie_whose_start_note_was_never_written_hangs_on_it():
    p = item("pitch", "beat 0 F6", "unread", truth="F6")
    tie = item("tie", "beat 0 F6", "unread", truth="tied")
    assert hung([p, tie], tie) == BT._ikey(p)


def test_a_tie_between_two_right_notes_stays_a_curve_loss():
    a = item("pitch", "beat 0 B2", "right", got="B2", truth="B2")
    b = item("pitch", "beat 0 B2", "right", got="B2", truth="B2", cell=1)
    tie = item("tie", "beat 0 B2", "unread", truth="tied")
    assert hung([a, b, tie], tie) == BT._ikey(tie)


def row(bt_kind, where, sub, verdict, page=1, cell=0, his="", ours="", first=True):
    r = dict(plate="litolff-fullsize", page=page, system=0, staff=3, cell=cell, where=where, bt_kind=bt_kind, sub=sub, t=0.0, his=his,
             ours=ours, verdict=verdict, first_loss=first, key=[bt_kind, page, 0, 3, cell, sub])
    r.update(root=None, hanging=0, stage=LL.ARC_OPEN) if first else None
    return r


def tie_over_the_page(stop_verdict, stop_ours):
    start = row("pitch", "Bassoons bar 48", "beat 0 B2", "right", cell=4, his="B2", ours="B2")
    tie = row("tie", "Bassoons bar 48", "beat 0 B2", "wrong", cell=4, his="tied", ours="not tied")
    stop = row("pitch", "Bassoons bar 49", "beat 0 B2", stop_verdict, page=2, his="B2", ours=stop_ours)
    rows = [tie] + ([stop] if stop_verdict != "right" else [])
    LL.hang_ties_on_stop_notes(rows, [start] + ([stop] if stop_verdict == "right" else []))
    return tie, stop


def test_a_tie_whose_stop_note_in_the_next_read_is_wrong_hangs_on_it():
    tie, stop = tie_over_the_page("wrong", "B#2")
    assert (tie["first_loss"], tie["stage"], tie["root"], tie["hangs_on"]) == (False, LL.HANGS, stop["key"], stop["key"])
    assert tie["how"] == "hangs on beat 0 B2 written B#2" and stop["hanging"] == 1


def test_a_tie_whose_stop_note_in_the_next_read_is_right_stays():
    tie, _ = tie_over_the_page("right", "B2")
    assert tie["first_loss"] and tie["stage"] == LL.ARC_OPEN


def slur(verdict="unread"):
    return item("slur", "slur beat 0 -> bar 2 beat 0", verdict, truth="slur",
                ends=[dict(cell=(2, 0, 0, 0), t=0.0, end="start"), dict(cell=(2, 0, 0, 1), t=0.0, end="stop")])


def test_a_slur_whose_end_note_is_not_written_hangs_on_it():
    a = item("pitch", "beat 0 C5", "right", got="C5", truth="C5")
    b = item("pitch", "beat 0 D5", "unread", truth="D5", cell=1)
    s = slur()
    assert hung([a, b, s], s) == BT._ikey(b)


def test_a_slur_over_wrong_pitches_on_the_right_beats_is_its_own_loss():
    a = item("pitch", "beat 0 C5", "wrong", got="D5", truth="C5")
    b = item("pitch", "beat 0 D5", "wrong", got="E5", truth="D5", cell=1)
    s = slur()
    assert hung([a, b, s], s) == BT._ikey(s)
