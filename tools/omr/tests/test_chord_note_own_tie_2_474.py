"""ROADMAP 2.474: each note of a two-note chord carries its own tie -- the arc above is the upper note's, the arc below the lower note's (`OMR_ARC_CHORD_NOTE_OWN_TIE`,
built OFF, now default ON). Controls from REAL numbers (page px, 600 dpi) of the 20261213-night record re-adjudicated on this tree; Sean's bar truth says every one of these chords is
tied note by note (Litolff p2 bars 44-47: Flutes C6+Eb6, Bassoons C3+Eb3, each a half note tied on, 2.448 answers).

  Flutes bar 46 (p2 s1 st0 cells 12-13): the cap `obs:061181` is written 12/8 -> 13/5 (upper notes); the cup `obs:061125` under the chord was refused
  (left `continues_in_another_curve`, right `end_far_beyond_head` by 0.1 sp) -- the lower note's tie, lost.
"""
from tools.omr.staged import page_arc_bind as PB


def H(key, x0, y0, x1, y1, cell):
    return {"key": key, "cx": (x0 + x1) / 2.0, "cy": (y0 + y1) / 2.0, "w": x1 - x0, "h": y1 - y0, "cell": cell}


# Flutes p2 bar 46: the two chords and the next-bar chord's neighbours (boxes as the binder sees them)
FL = [H("g/12/8", 2222, 2075, 2254, 2092, 12), H("g/12/10", 2221, 2088, 2250, 2111, 12),
      H("g/13/5", 2342, 2076, 2371, 2095, 13), H("g/13/3", 2344, 2100, 2370, 2117, 13),
      H("g/11/4", 2099, 2076, 2127, 2094, 11), H("g/11/6", 2100, 2095, 2126, 2114, 11)]
CAP = {"side": "above", "ends": [(2220.0, 2088.0), (2371.0, 2087.5)], "start": "g/12/8", "stop": "g/13/5", "heads": FL, "usable": None}
CUP = {"side": "below", "ends": [(2224.0, 2143.0), (2332.0, 2141.5)], "start": None, "stop": None, "heads": FL, "usable": None}


def test_flag_on_by_default(monkeypatch):
    monkeypatch.delenv(PB.ENV_CHORD_NOTE_OWN_TIE, raising=False)
    assert PB.chord_note_own_tie_enabled()
    for off in ("0", "false", "no", "off", ""):
        monkeypatch.setenv(PB.ENV_CHORD_NOTE_OWN_TIE, off)
        assert not PB.chord_note_own_tie_enabled()


def test_the_lower_arc_is_the_lower_notes():          # Flutes bar 46: refused OFF, bound to the lower notes ON
    assert PB.chord_twin(CUP, CAP) == {"left": "g/12/10", "right": "g/13/3"}


def test_the_chord_is_read_by_ink_centre_and_cell():
    assert [h["key"] for h in PB.chord_at(2224.0, FL, None)] == ["g/12/8", "g/12/10"]
    assert [h["key"] for h in PB.chord_at(2332.0, FL, None)] == ["g/13/5", "g/13/3"]


def test_never_two_arcs_on_one_side():                 # two arcs above one chord are not this case
    assert PB.chord_twin(dict(CUP, side="above"), CAP) is None


def test_never_a_slur_over_two_different_chords():     # the twin must span the same two chords at both ends
    other = dict(CAP, ends=[(2100.0, 2088.0), (2230.0, 2087.5)], start="g/11/4", stop="g/12/8")
    assert PB.chord_twin(CUP, other) is None


def test_never_three_notes():                           # a chord of three notes is not named by this rule
    three = FL + [H("g/12/11", 2221, 2110, 2250, 2131, 12)]
    assert PB.chord_twin(dict(CUP, heads=three), dict(CAP, heads=three)) is None


def test_never_when_the_twin_is_not_on_its_own_sides_note():
    assert PB.chord_twin(CUP, dict(CAP, start="g/12/10", stop="g/13/3")) is None


def test_never_an_arc_that_does_not_stand_on_its_own_side():   # an arc is OVER its notes: a "cup" whose ends stand above the chord's top note is not the lower tie
    assert PB.chord_twin(dict(CUP, ends=[(2224.0, 2060.0), (2332.0, 2060.0)]), CAP) is None


def test_one_note_read_where_the_twin_stands_is_unread_never_its_note():
    one = [h for h in FL if h["key"] != "g/13/3"]          # the lower note of the second chord not read
    got = PB.chord_twin(dict(CUP, heads=one), dict(CAP, heads=one))
    assert got == {"unread": "right", "why": "chord_twin_note_unread"}


def test_never_single_notes_at_both_ends():            # a tie and a slur between two single notes is not a chord's pair
    one = [h for h in FL if h["key"] not in ("g/13/3", "g/12/10")]
    assert PB.chord_twin(dict(CUP, heads=one), dict(CAP, heads=one)) is None


# Bassoons p2 bar 45 (s1 st3 cells 11-12, Sean: C3+Eb3 tied on): the cap `obs:061175` is written 11/7 -> 12/8; the cup `obs:061118` (its first piece, x 2117-2197)
# was refused at its right end (`end_far_beyond_head` by 0.03 sp). ON it binds the lower notes and reads a tie (the page read: Bassoons bar 45 C3 tie_missing -> tie_right).
BN = [H("g/11/7", 2102, 2570, 2129, 2589, 11), H("g/11/5", 2104, 2593, 2129, 2609, 11),
      H("g/12/8", 2216, 2570, 2242, 2594, 12), H("g/12/6", 2219, 2589, 2243, 2609, 12)]


def test_bassoons_bar_45_lower_tie():
    cap = {"side": "above", "ends": [(2119.0, 2560.0), (2242.0, 2577.5)], "start": "g/11/7", "stop": "g/12/8", "heads": BN, "usable": None}
    cup = {"side": "below", "ends": [(2117.0, 2617.0), (2197.0, 2620.0)], "start": None, "stop": None, "heads": BN, "usable": None}
    assert PB.chord_twin(cup, cap) == {"left": "g/11/5", "right": "g/12/6"}


# Clarinets p3 bars 50-51 (s0 st2 cells 1-2, Sean: both notes tied, no slur): the cup `obs:092709` was WRITTEN as a slur 1/3 -> 2/0 -- at cell 1 only one note is read
# (1/3, the upper, which the cap `obs:092673` binds); the cup read its "different pitch" off the twin's note. ON the slur is held: kind unread (the extra goes).
CL = [H("g/1/3", 665, 759, 685, 776, 1), H("g/2/7", 836, 763, 861, 785, 2), H("g/2/0", 836, 780, 861, 801, 2)]


def test_clarinets_bar_50_slur_across_the_two_pitches_is_held():
    cap = {"side": "above", "ends": [(675.0, 781.0), (834.0, 768.5)], "start": "g/1/3", "stop": "g/2/7", "heads": CL, "usable": None}
    cup = {"side": "below", "ends": [(663.0, 792.0), (830.0, 811.0)], "start": "g/1/3", "stop": "g/2/0", "heads": CL, "usable": None}
    assert PB.chord_twin(cup, cap) == {"unread": "left", "why": "chord_twin_note_unread"}
