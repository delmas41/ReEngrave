"""ROADMAP 2.595 r4: an arc that runs off a system ends at the first note of its staff on the next system (`OMR_ARC_EDGE_TO_NEXT_FIRST_NOTE`, built OFF, now default ON;
`page_arc_bind.edge_to_first_note`), and the round-3 rule `OMR_ARC_END_WHERE_ITS_INK_ENDS` never binds where the other end is itself unsure.
Real notes (box keys, written pitch, the place reader's rounded staff place) from the 20261214 gathered records re-adjudicated on this tree
(benchmarks/ties-and-slurs-2595-2026-12, r4):

  Litolff p3 Horns bar 64 -> 65 (Sean: tied G4): leaving glyph/3/0/4/15/1 G4 place 6, next system's first glyph/3/1/3/0/7 G4 place 6 -> a tie.
  Litolff p2 -> p3 Horns bar 48 -> 49, across the page turn (Sean: D5+E5 tied): chord D5 (2) + E5 (1) -> D5 (2) + E5 (1) -> each member its own tie.
  Brahms p1 Flute bar 14 -> 15 (Sean: tied Db5): glyph/1/0/0/6/5 Db5 -> glyph/1/1/0/0/6 Db5, place 2 both -> a tie.
  Brahms p1 Clarinet bar 14 -> 15 (Sean: tied Eb4): glyph/1/0/2/6/20 read 'E4' under the key -> glyph/1/1/2/0/18 'Eb4', its flat printed again; place 8.
  Litolff p2 -> p3 Clarinets bar 48 (Sean: E4+G4 tied; the file reads A4+E4 / A4+F4): E4 -> F4, two pitches -> drawn with its kind unread, never a slur.
  Litolff p2 -> p3 Bassoons bar 48 (Sean: B2+D3 tied; the file reads one C3): one leaving note, two first notes, neither its pitch -> refused.
  Litolff p3 Oboes 49 run obs:098933: the right end bound glyph/3/0/1/1/3 with glyph/3/0/1/1/6 0.076 space nearer than it (margin -0.076), not by height
  -> the other end is unsure; Litolff p2 Horns 44 run obs:064915 right end by height (margin 0.11) -> sure.
"""
from tools.omr.staged import page_arc_bind as PB
import os


# ROADMAP 2.703: these scenes test the join from the record's places and boxes; with `OMR_ARC_SYSTEM_END_JOIN_BY_INK` ON the join reads the page's
# note ink, which they do not carry (its own tests: test_arc_system_end_join_by_ink_2_703.py) -- pinned to the box join, switch 0.
_PIN_2703 = {}


def setUpModule():
    _PIN_2703["v"] = os.environ.get("OMR_ARC_SYSTEM_END_JOIN_BY_INK")
    os.environ["OMR_ARC_SYSTEM_END_JOIN_BY_INK"] = "0"


def tearDownModule():
    os.environ.pop("OMR_ARC_SYSTEM_END_JOIN_BY_INK", None)
    if _PIN_2703.get("v") is not None:
        os.environ["OMR_ARC_SYSTEM_END_JOIN_BY_INK"] = _PIN_2703["v"]


setup_module, teardown_module = setUpModule, tearDownModule


def N(key, pos, pitch):
    return {"key": key, "pos": pos, "pitch": pitch}


def test_switch_on_by_default(monkeypatch):
    monkeypatch.delenv(PB.ENV_EDGE_TO_NEXT_FIRST_NOTE, raising=False)
    assert PB.edge_to_next_first_note_enabled()
    monkeypatch.setenv(PB.ENV_EDGE_TO_NEXT_FIRST_NOTE, "0")
    assert not PB.edge_to_next_first_note_enabled()


def test_horns_64_one_pitch_is_a_tie():
    a = N("glyph/3/0/4/15/1", 6, "G4")
    assert PB.edge_to_first_note(a, [a], [N("glyph/3/1/3/0/7", 6, "G4")]) == {"to": "glyph/3/1/3/0/7", "kind": "tie"}


def test_horns_48_chord_across_the_page_turn_each_member_its_own():
    d5, e5 = N("glyph/2/1/4/14/6", 2, "D5"), N("glyph/2/1/4/14/8", 1, "E5")
    nxt = [N("glyph/3/0/4/0/8", 2, "D5"), N("glyph/3/0/4/0/7", 1, "E5")]
    assert PB.edge_to_first_note(d5, [d5, e5], nxt) == {"to": "glyph/3/0/4/0/8", "kind": "tie"}
    assert PB.edge_to_first_note(e5, [d5, e5], nxt) == {"to": "glyph/3/0/4/0/7", "kind": "tie"}


def test_brahms_flute_14_one_pitch_is_a_tie():
    a = N("glyph/1/0/0/6/5", 2, "Db5")
    assert PB.edge_to_first_note(a, [a], [N("glyph/1/1/0/0/6", 2, "Db5")]) == {"to": "glyph/1/1/0/0/6", "kind": "tie"}


def test_brahms_clarinet_10_the_flat_printed_again_at_the_new_system_is_one_pitch():
    a = N("glyph/1/0/2/6/20", 8, "E4")          # read under the key
    assert PB.edge_to_first_note(a, [a], [N("glyph/1/1/2/0/18", 8, "Eb4")]) == {"to": "glyph/1/1/2/0/18", "kind": "tie"}
    assert PB.edge_to_first_note(a, [a], [N("x", 8, "En4")])["kind"] == "unread"          # a natural is never this
    assert PB.edge_to_first_note(a, [a], [N("x", 7, "Eb4")])["kind"] == "unread"          # another place is never this


def test_never_a_slur_from_two_pitches_drawn_unread_instead():
    e4, a4 = N("glyph/2/1/2/14/3", 8, "E4"), N("glyph/2/1/2/14/13", 5, "A4")
    got = PB.edge_to_first_note(e4, [e4, a4], [N("glyph/3/0/2/0/7", 5, "A4"), N("glyph/3/0/2/0/9", 7, "F4")])
    assert got == {"to": "glyph/3/0/2/0/9", "kind": "unread"}


def test_never_a_chord_member_the_heights_do_not_name():
    c3 = N("glyph/2/1/3/14/6", 5, "C3")
    got = PB.edge_to_first_note(c3, [c3], [N("glyph/3/0/3/0/17", 3, "Eb3"), N("glyph/3/0/3/0/11", 6, "B2")])
    assert got == {"refused": "chord_member_by_height_unclear"}


def test_never_without_a_first_note_or_a_place():
    a = N("glyph/3/0/4/15/1", 6, "G4")
    assert PB.edge_to_first_note(a, [a], []) == {"refused": "no_first_note"}
    assert PB.edge_to_first_note(a, [a], [N("glyph/3/1/3/0/7", None, "G4")]) == {"refused": "place_unread"}


def test_oboes_49_other_end_unsure_horns_44_sure():
    oboes = {"head": "glyph/3/0/1/1/3", "column": 2, "by_rule": True, "second": {"next": ["glyph/3/0/1/1/6"], "margin_spaces": -0.076}}
    horns = {"head": "glyph/2/1/4/11/1", "by_height": True, "second": {"margin_spaces": 0.11}}
    viola = {"head": "glyph/3/1/6/12/1", "by_height": True, "second": {"margin_spaces": 5.013}}
    assert PB.other_end_unsure(oboes)
    assert not PB.other_end_unsure(horns)
    assert not PB.other_end_unsure(viola)
    assert not PB.other_end_unsure({"unbound": "unread_ink_at_end"})
