"""ROADMAP 2.518 r2: `_rest_beside_note_streams`, controls built from the exporter's own events of real saved bars (x, stem, head count
as logged from the 12-13 night record, Brahms 317803 p1 and Litolff 984073 p2/p3; head width 140 as the export scales it)."""
from tools.omr.staged import export as E


def _chord(x, d=None, n=1):
    return {"kind": "chord", "x_position": x, "stem_direction": d, "noteheads": [{"bbox": [x, 0, 140, 90], "stem_direction_read": d} for _ in range(n)]}


def _rest(x):
    return {"kind": "rest", "x_position": x, "noteheads": []}


def test_brahms_clarinet_10_rest_under_the_dotted_half_is_voice_two():      # 1/0/2/2: rest 265 beside the note at 267; down-stem singles after
    ev = [_rest(265), _chord(267, "up"), _chord(566, "down"), _chord(1055, "down")]
    v1, v2 = E._rest_beside_note_streams(ev)
    assert [e["x_position"] for e in v1] == [267] and [e["x_position"] for e in v2] == [265, 566, 1055]


def test_brahms_flute_9_rests_in_the_column_of_the_high_notes():            # 1/0/0/1; the two-head first chord is never split
    ev = [_chord(519, "down", 2), _rest(843), _chord(846), _rest(1050), _rest(1242), _chord(1265), _chord(1571, "up"), _rest(1806)]
    v1, v2 = E._rest_beside_note_streams(ev)
    assert ev[0] in v1 and len(ev[0]["noteheads"]) == 2 and ev[0] not in v2
    assert all(r in v2 for r in ev if r["kind"] == "rest")


def test_litolff_rest_first_in_the_bar_is_one_voice():                     # 2/0/2/15 and 2/0/2/1: the rest stands a head's width before the note
    assert E._rest_beside_note_streams([_rest(188), _chord(313, "up"), _chord(640, "up", 2), _chord(819, "up", 2)]) is None


def test_brahms_oboe_11_rests_apart_from_the_chord_stay_one_voice():       # 1/0/1/3: the lost case that must not change
    assert E._rest_beside_note_streams([_chord(192, "up"), _rest(328), _rest(620), _rest(840), _rest(987)]) is None


def test_a_rest_with_no_note_is_not_two_voices():
    assert E._rest_beside_note_streams([_rest(100), _rest(300)]) is None


def test_off_by_default(monkeypatch):
    monkeypatch.delenv(E.REST_BESIDE_NOTE_ENV, raising=False)
    assert not E.rest_beside_note_is_voice_two_enabled()
