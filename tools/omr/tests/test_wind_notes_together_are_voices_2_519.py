"""ROADMAP 2.519 (`OMR_WIND_NOTES_TOGETHER_ARE_VOICES`, Sean 2026-12-14): on a KNOWN woodwind or brass staff heads at one beat are two voices.

Controls are built from the exporter's own saved events of real bars (x, head box, head count as logged from the 12-13 night records):
Brahms 317803 p1 Flute 9 (a two-note chord on one stem, then rests), Bassoon 13 (two stems, one up one down), a Litolff Cello and Bass bar
(its staff name is not in the record: instrument not known), a Brahms string chord, a three-note column.
"""
import types

from tools.omr.staged import export as E


def _head(x, y, glyph, dur=0.5, stem="up", owner=None):
    return {"category": "notehead", "pitch": "C5", "duration_beats": dur, "duration_type": "eighth", "dots": 0, "bbox": [x, y, 140, 90],
            "glyph": glyph, "stem_direction": stem, "stem_id": "obs:" + glyph[-3:]}


def _rest(x):
    return {"category": "rest", "duration_beats": 0.5, "duration_type": "eighth", "dots": 0, "bbox": [x, 400, 100, 100], "glyph": "glyph/1/0/0/1/99"}


def _run(name, dets):
    cell = types.SimpleNamespace(detections=dets, unplaced=[])
    return types.SimpleNamespace(name=name, page=1, system=0, staff=0, cells={0: cell}, key="1/0/0")


class _Rec:
    def __init__(self, owners=None):
        self.owners = owners or {}

    def verdict(self, q, sub):
        o = self.owners.get(sub)
        return {"outcome": "decided", "value": o} if o else None


def _tagged(run):
    return any(d.get("wind_split") for d in run.cells[0].detections)


def test_brahms_flute_9_two_note_chord_on_one_stem_is_two_voices(monkeypatch):
    monkeypatch.setenv(E.WIND_VOICES_ENV, "1")
    dets = [_head(519, 300, "glyph/1/0/0/1/0"), _head(519, 420, "glyph/1/0/0/1/1"), _rest(843)]
    run = _run("Flute", dets)
    stats = {}
    E._tag_wind_voice_cells({"a": run}, _Rec(), stats)
    assert _tagged(run) and stats["wind_voices_bar_tagged"] == 1
    ev = E._group_chords(dets)
    assert [len(e["noteheads"]) for e in ev if e["kind"] == "chord"] == [1, 1]              # one head, one event
    v1, v2 = E._wind_column_streams(ev)
    upper = [e for e in ev if e["kind"] == "chord" and e["noteheads"][0]["glyph"].endswith("/0")][0]
    lower = [e for e in ev if e["kind"] == "chord" and e["noteheads"][0]["glyph"].endswith("/1")][0]
    assert upper in v1 and upper not in v2 and lower in v2 and lower not in v1
    assert any(e["kind"] == "rest" for e in v2)                                             # a rest stands in both for the placer


def test_brahms_bassoon_13_two_stems_is_two_voices(monkeypatch):
    monkeypatch.setenv(E.WIND_VOICES_ENV, "1")
    dets = [_head(247, 300, "glyph/1/0/3/5/14", stem="up"), _head(251, 450, "glyph/1/0/3/5/10", stem="down")]
    run = _run("Bassoon", dets)
    E._tag_wind_voice_cells({"a": run}, _Rec(), {})
    assert _tagged(run)


def test_a_string_staff_chord_stays_one_chord(monkeypatch):
    monkeypatch.setenv(E.WIND_VOICES_ENV, "1")
    run = _run("Violoncello", [_head(300, 300, "glyph/1/0/0/1/0"), _head(300, 420, "glyph/1/0/0/1/1")])
    E._tag_wind_voice_cells({"a": run}, _Rec(), {})
    assert not _tagged(run)
    assert len(E._group_chords(run.cells[0].detections)) == 1


def test_litolff_cello_and_bass_has_no_instrument_in_the_record_and_is_left_alone(monkeypatch):
    monkeypatch.setenv(E.WIND_VOICES_ENV, "1")
    assert E.staff_unison_family(None) == E.FAMILY_UNKNOWN
    run = _run(None, [_head(432, 290, "glyph/2/0/10/1/7"), _head(434, 645, "glyph/2/0/10/1/5", stem="down")])
    E._tag_wind_voice_cells({"a": run}, _Rec(), {})
    assert not _tagged(run)


def test_a_column_of_three_heads_is_left_as_written_today(monkeypatch):
    monkeypatch.setenv(E.WIND_VOICES_ENV, "1")
    dets = [_head(300, 300, "glyph/1/0/0/1/0"), _head(300, 360, "glyph/1/0/0/1/1"), _head(300, 420, "glyph/1/0/0/1/2")]
    run = _run("Flute", dets)
    stats = {}
    E._tag_wind_voice_cells({"a": run}, _Rec(), stats)
    assert not _tagged(run) and stats["wind_voices_bar_left_three_heads_in_a_column"] == 1
    assert E._wind_column_streams(E._group_chords(dets)) is None


def test_a_head_that_is_another_staffs_is_refused(monkeypatch):
    monkeypatch.setenv(E.WIND_VOICES_ENV, "1")
    dets = [_head(300, 300, "glyph/1/0/0/1/0"), _head(300, 420, "glyph/1/0/0/1/1")]
    run = _run("Oboe", dets)
    stats = {}
    E._tag_wind_voice_cells({"a": run}, _Rec({"glyph/1/0/0/1/1": "staff/1/0/1"}), stats)       # Q.GLYPH_OWNER decided to the staff below
    assert not _tagged(run) and stats["wind_voices_bar_left_a_head_is_another_staffs"] == 1


def test_a_single_note_bar_is_untouched(monkeypatch):
    monkeypatch.setenv(E.WIND_VOICES_ENV, "1")
    run = _run("Flute", [_head(300, 300, "glyph/1/0/0/1/0"), _rest(600)])
    E._tag_wind_voice_cells({"a": run}, _Rec(), {})
    assert not _tagged(run)


def test_on_by_default(monkeypatch):
    monkeypatch.delenv(E.WIND_VOICES_ENV, raising=False)
    assert E.wind_notes_together_are_voices_enabled()
    for off in ("0", "false", "no", "off", ""):
        monkeypatch.setenv(E.WIND_VOICES_ENV, off)
        assert not E.wind_notes_together_are_voices_enabled(), off
    monkeypatch.setenv(E.WIND_VOICES_ENV, "1")
    assert E.wind_notes_together_are_voices_enabled()
    monkeypatch.delenv(E.WIND_VOICES_ENV, raising=False)
    dets = [_head(300, 300, "glyph/1/0/0/1/0"), _head(300, 420, "glyph/1/0/0/1/1")]
    assert len(E._group_chords(dets)) == 1                  # untagged: one chord, as today


def test_litolff_clarinets_53_head_without_a_stem_and_a_different_value_is_left_as_today(monkeypatch):
    # Litolff p3 0/2/4: upper head 4 read black quarter G5 with no stem joined (truth F5 half, slur end merged into it); lower head 6 a half on stem 083862.
    monkeypatch.setenv(E.WIND_VOICES_ENV, "1")
    up = _head(1188, 713, "glyph/3/0/2/4/4", dur=1.0, stem="down")
    up["stem_id"] = None
    low = _head(1190, 754, "glyph/3/0/2/4/6", dur=2.0, stem="down")
    run = _run("Clarinets", [up, low])
    stats = {}
    E._tag_wind_voice_cells({"a": run}, _Rec(), stats)
    assert not _tagged(run)          # as 2.375 already holds the stemless head (or the tag step leaves the bar), it is never two voices


def test_two_heads_of_one_stem_with_different_values_are_left_as_today(monkeypatch):
    monkeypatch.setenv(E.WIND_VOICES_ENV, "1")
    a = _head(300, 300, "glyph/1/0/0/1/0", dur=1.0)
    b = _head(300, 420, "glyph/1/0/0/1/1", dur=2.0)
    b["stem_id"] = a["stem_id"]
    run = _run("Flute", [a, b])
    E._tag_wind_voice_cells({"a": run}, _Rec(), {})
    assert not _tagged(run)


def test_two_heads_on_two_stems_with_different_values_are_still_two_voices(monkeypatch):
    monkeypatch.setenv(E.WIND_VOICES_ENV, "1")
    run = _run("Flute", [_head(300, 300, "glyph/1/0/0/1/0", dur=1.0), _head(300, 420, "glyph/1/0/0/1/1", dur=2.0)])
    E._tag_wind_voice_cells({"a": run}, _Rec(), {})
    assert _tagged(run)
