"""ROADMAP 2.544 (`OMR_TIED_NOTES_ONE_VOICE`, default OFF): two tied notes are one voice. A note (or a chord on one stem) in a bar written as
ONE voice, tied across the barline to the same pitch in the LOWER voice of the next or previous bar, is written in the lower voice in its own
bar too; the rest of the bar stays in the upper voice, placed in time.

Controls are the exporter's own saved events of a real bar pair (12-13 night record, Brahms 317803 p22, Flute, bars 409 -> 410; print checked:
two flutes, a dotted dyad Ab5 / D6 on one stem down, tied above and below into the same dyad, which bar 410 writes in voice 2 because an up
stem stands beside it): `glyph/22/0/0/3/0` D6 and `glyph/22/0/0/3/5` Ab5 (bar 409, a quarter rest, an eighth rest, the dyad) tied to
`glyph/22/0/0/4/4` D6 and `glyph/22/0/0/4/7` Ab5 (bar 410, voice 2). Today `_record_tie_spans` refuses both ties `tie_ends_in_two_voices`.
Each never is a control that can fail: a stem read UP, a bar that would stop adding up, a tie that leads into another voice.
"""
import collections
import types

from tools.omr.staged import export as E

D6_409, AB5_409, D6_410, AB5_410 = "glyph/22/0/0/3/0", "glyph/22/0/0/3/5", "glyph/22/0/0/4/4", "glyph/22/0/0/4/7"
METER = {"numerator": 6, "denominator": 8}


def _head(x, y, glyph, pitch, beats, typ, dots, stem="down", read="down", sid="s"):
    return {"category": "notehead", "pitch": pitch, "duration_beats": beats, "duration_type": typ, "dots": dots,
            "bbox": [x, y, 30, 24], "glyph": glyph, "stem_direction": stem, "stem_direction_read": read, "stem_id": sid}


def _rest(x, glyph, beats, typ):
    return {"category": "rest", "duration_beats": beats, "duration_type": typ, "dots": 0, "bbox": [x, 400, 30, 40], "glyph": glyph}


def _bar_409(read="down"):
    return [_rest(300, "glyph/22/0/0/3/90", 1.0, "quarter"), _rest(400, "glyph/22/0/0/3/91", 0.5, "eighth"),
            _head(520, 300, D6_409, "D6", 1.5, "quarter", 1, read=read, sid="s409"),
            _head(520, 324, AB5_409, "Ab5", 1.5, "quarter", 1, read=read, sid="s409")]


def _bar_410():
    return [_head(300, 300, D6_410, "D6", 1.5, "quarter", 1, sid="s410"), _head(300, 324, AB5_410, "Ab5", 1.5, "quarter", 1, sid="s410"),
            _head(520, 360, "glyph/22/0/0/4/9", "Eb5", 1.0, "quarter", 0, stem="up", read="up", sid="s410b"),
            _rest(600, "glyph/22/0/0/4/92", 0.5, "eighth")]


class _Rec:
    """A record with no voice verdict (the bar's own `Q.VOICES` plays no part in this rule)."""
    def verdict(self, q, sub):
        return None

    def verdicts_of(self, q):
        return []

    def obs(self, q, sub):
        return []


REC = _Rec()


def _setup(monkeypatch, bar409, ties, lower_410=(D6_410, AB5_410)):
    run = types.SimpleNamespace(name="Flute", page=22, system=0, staff=0, key="staff/22/0/0", n_measures=5, meter=METER,
                                cells={3: types.SimpleNamespace(detections=bar409, unplaced=[]),
                                       4: types.SimpleNamespace(detections=_bar_410(), unplaced=[])})
    monkeypatch.setattr(E, "meter_at", lambda value, idx: value)
    monkeypatch.setattr(E, "_meter_dict", lambda m: m)
    monkeypatch.setattr(E, "_arc_reading", lambda rec: {"ties": {"pairs": {k: ["arc"] for k in ties}}})

    def voices(rec, part):          # bar 410 is two voices (the dyad lower); a bar the rule parted is numbered as `_voice_split` parts it
        out = {}
        for r in part:
            for idx, cell in r.cells.items():
                if any(d.get("tie_voice") for d in cell.detections):
                    for n, st in enumerate(E._voice_split(REC, r, idx, E._events(cell)), start=1):
                        for ev in st:
                            for h in ev.get("noteheads") or ():
                                out[id(h)] = n
                elif idx == 4:
                    for d in cell.detections:
                        if d.get("category") == "notehead":
                            out[id(d)] = 2 if d["glyph"] in lower_410 else 1
        return out
    monkeypatch.setattr(E, "_voice_of_notehead", voices)
    monkeypatch.setattr(E, "_divisions", lambda parts: 4)
    return run


def _moved(run):
    return sorted(d["glyph"] for d in run.cells[3].detections if d.get("tie_voice") == 2)


def test_the_dyad_takes_the_voice_it_is_tied_into(monkeypatch):
    run = _setup(monkeypatch, _bar_409(), [(D6_409, D6_410), (AB5_409, AB5_410)])
    stats = collections.Counter()
    E._tied_notes_take_their_voice(REC, {"k": run}, stats)
    assert _moved(run) == sorted([D6_409, AB5_409]) and stats["tied_voice_bar_parted"] == 1
    v1, v2 = E._voice_split(REC, run, 3, E._events(run.cells[3]), [])
    assert [len(e["noteheads"]) for e in v2 if e["kind"] == "chord"] == [2]          # the chord moves whole, never split
    assert not any(e["kind"] == "chord" for e in v1)


def test_never_against_a_stem_read_up(monkeypatch):
    run = _setup(monkeypatch, _bar_409(read="up"), [(D6_409, D6_410), (AB5_409, AB5_410)])
    stats = collections.Counter()
    E._tied_notes_take_their_voice(REC, {"k": run}, stats)
    assert _moved(run) == [] and stats["tied_voice_left_stem_read_up"] >= 1


def test_never_a_tie_the_record_does_not_hold(monkeypatch):
    run = _setup(monkeypatch, _bar_409(), [])
    stats = collections.Counter()
    E._tied_notes_take_their_voice(REC, {"k": run}, stats)
    assert _moved(run) == []


def test_never_between_two_pitches(monkeypatch):
    run = _setup(monkeypatch, _bar_409(), [(D6_409, AB5_410)])
    E._tied_notes_take_their_voice(REC, {"k": run}, collections.Counter())
    assert _moved(run) == []


def test_never_a_note_whose_other_tie_leads_into_voice_one(monkeypatch):
    """The D6 is tied into the LOWER voice and the Ab5 into the UPPER one of bar 410: moving the chord would break the Ab5's tie."""
    run = _setup(monkeypatch, _bar_409(), [(D6_409, D6_410), (AB5_409, AB5_410)], lower_410=(D6_410,))
    stats = collections.Counter()
    E._tied_notes_take_their_voice(REC, {"k": run}, stats)
    assert _moved(run) == [] and stats["tied_voice_left_a_tie_leads_elsewhere"] >= 1


def test_never_a_bar_that_would_stop_adding_up(monkeypatch):
    """The same bar with its eighth rest unread: today it is one voice and already short, so ... the placer cannot place the voices: left as today."""
    bar = [d for d in _bar_409() if d["glyph"] != "glyph/22/0/0/3/91"]
    run = _setup(monkeypatch, bar, [(D6_409, D6_410), (AB5_409, AB5_410)])
    run.cells[3].unplaced = [{"sub": "glyph/22/0/0/3/91", "reason": "not_a_rest:rest_stroke_into_a_head"}]
    stats = collections.Counter()
    E._tied_notes_take_their_voice(REC, {"k": run}, stats)
    assert _moved(run) == [] and stats["tied_voice_left_voices_not_placeable_in_time"] == 1


def test_flag_is_off_by_default(monkeypatch):
    monkeypatch.delenv(E.TIED_NOTES_ONE_VOICE_ENV, raising=False)
    assert not E.tied_notes_one_voice_enabled()
    monkeypatch.setenv(E.TIED_NOTES_ONE_VOICE_ENV, "1")
    assert E.tied_notes_one_voice_enabled()


def _bar_409_tied_within(read_first="down"):
    """The same bar with its eighth rest replaced by the dyad struck first and tied over (the Brahms p1 Contrabassoon bar 447 shape: a note
    tied within its bar AND across the barline). Moving the tied-over dyad alone would part the tie inside the bar."""
    return [_rest(300, "glyph/22/0/0/3/90", 1.0, "quarter"),
            _head(420, 300, "glyph/22/0/0/3/10", "D6", 0.5, "eighth", 0, read=read_first, sid="s409a"),
            _head(420, 324, "glyph/22/0/0/3/11", "Ab5", 0.5, "eighth", 0, read=read_first, sid="s409a"),
            _head(520, 300, D6_409, "D6", 1.5, "quarter", 1, sid="s409"), _head(520, 324, AB5_409, "Ab5", 1.5, "quarter", 1, sid="s409")]


WITHIN = [("glyph/22/0/0/3/10", D6_409), ("glyph/22/0/0/3/11", AB5_409), (D6_409, D6_410), (AB5_409, AB5_410)]


def test_a_note_tied_within_its_bar_is_taken_along(monkeypatch):
    run = _setup(monkeypatch, _bar_409_tied_within(), WITHIN)
    E._tied_notes_take_their_voice(REC, {"k": run}, collections.Counter())
    assert _moved(run) == sorted([D6_409, AB5_409, "glyph/22/0/0/3/10", "glyph/22/0/0/3/11"])


def test_never_parts_a_tie_inside_the_bar(monkeypatch):
    """The first dyad's stem was read UP: it may not move, so the tied-over dyad may not move either."""
    run = _setup(monkeypatch, _bar_409_tied_within(read_first="up"), WITHIN)
    E._tied_notes_take_their_voice(REC, {"k": run}, collections.Counter())
    assert _moved(run) == []
