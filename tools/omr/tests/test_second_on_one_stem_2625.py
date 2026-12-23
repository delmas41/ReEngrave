"""ROADMAP 2.625 controls (STAGED; flag `OMR_SECOND_ON_ONE_STEM_SOUNDS_TOGETHER`, built OFF): the two heads of a second found along ONE
stem's ink, on opposite sides of it with the higher on the right, sound together.

Every control is built from the RECORD ROWS of real seconds on Sean's full-size Litolff truth pages (`fixtures/second_on_one_stem_2625.json`:
GATHER's own `glyph_box`, `notehead_class` and `half_note_heads_along_stem` rows, copied from the saved gathered records -- nothing drawn),
and each is run where it FAILS (the switch off) so it can fail:

  (b) ADJUDICATE `adjudicate_half_note_head_place`: each box of the second takes the place the walk read -- p2 Horns 49, p2 Oboes 49,
      p9 Horn 292 (his D5+E5 / F5+G5; the left head boxed two or three times);
  (a) ADJUDICATE `rhythm.adjudicate_event`: the boxes of both heads are ONE event, whatever their boxes' centres -- p2 Horns 49;
  (c) EXPORT `_group_chords` / `_wind_columns` / `_wind_lower_events`: one chord at that stem (a bar not parted into players), on a wind or
      brass staff the two heads at one onset, the lower by the walk's step in the second voice -- p2 Horns 49;
  NEVERS from real rows: p3 Trumpet 102 (the higher head on the LEFT, reached from two stems -- two notes, left as they are); p1 Horns 48
  rows with the sides made the same / the walk split over two stems (the clause each never guards).
"""
from __future__ import annotations

import copy
import json
import pathlib

import pytest

from tools.omr.staged import export as E
from tools.omr.staged import second_on_one_stem as S1
from tools.omr.staged.adjudicate import REGISTRY, adjudicate_one
from tools.omr.staged.adjudicators import position as P
from tools.omr.staged.record import Kind, Log, Outcome, Q, Subject

FIX = json.loads((pathlib.Path(__file__).parent / "fixtures" / "second_on_one_stem_2625.json").read_text())["cells"]


@pytest.fixture
def on(monkeypatch):
    monkeypatch.setenv(S1.ENV, "1")


@pytest.fixture
def off(monkeypatch):
    monkeypatch.setenv(S1.ENV, "0")


def _hn_rows(cell):
    return [r for r in FIX[cell]["rows"] if r["quantity"] == "half_note_heads_along_stem"]


def _log(cell):
    log = Log()
    for r in FIX[cell]["rows"]:
        log.observe(Subject.from_key(r["subject"]), r["quantity"], r["value"], reader="geometry", frame="page" if r["quantity"] ==
                    "half_note_heads_along_stem" else "cell:0", **(r["detail"] or {}))
    return log


def _places(cell):
    log = _log(cell)
    out = {r["subject"]: adjudicate_one(log, REGISTRY[Q.HALF_NOTE_HEAD_PLACE], Subject.from_key(r["subject"])) for r in _hn_rows(cell)}
    return log, out


def test_switch_is_an_allow_list(monkeypatch):
    for v in ("1", "true", "yes", "on", "ON"):
        monkeypatch.setenv(S1.ENV, v)
        assert S1.enabled()
    for v in ("", "0", "false", "no", "off", "2"):
        monkeypatch.setenv(S1.ENV, v)
        assert not S1.enabled()
    monkeypatch.delenv(S1.ENV, raising=False)
    assert not S1.enabled()


# ── the ink unit, read from the real rows ─────────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("cell,steps", [("cell/2/0/4/0", (1, 2)), ("cell/2/0/1/0", (-1, 0)), ("cell/9/1/4/4", (1, 2)),
                                        ("cell/1/1/4/14", (1, 2)), ("cell/1/1/1/14", (-1, 0)), ("cell/9/1/1/6", (-1, 0))])
def test_his_seconds_are_read_as_one_stem_seconds(cell, steps):
    for r in _hn_rows(cell):
        sec = S1.read_second(r["detail"])
        assert sec is not None and tuple(sec["steps"]) == steps


def test_never_the_higher_on_the_left_or_two_stems_trumpet_102():
    """p3 Trumpet 102: heads -5 (left) / -4 (right) / 0, reached from two stems -- the walk was silent on it; with its silence taken away
    the higher-on-the-left and two-stems nevers still refuse it"""
    for r in _hn_rows("cell/3/1/5/4"):
        d = r["detail"]
        assert S1.read_second(d) is None
        assert S1.read_second(dict(d, why=None)) is None
        two = dict(d, why=None, heads=[h for h in d["heads"] if h["step"] in (-5, -4)])
        assert S1.read_second(two) is None                                  # higher (-5) on the left, contested, two stems


def test_each_never_alone_on_a_real_row():
    d = _hn_rows("cell/1/1/4/14")[0]["detail"]
    assert S1.read_second(d) is not None
    same = copy.deepcopy(d); same["heads"][1]["side"] = same["heads"][0]["side"]
    assert S1.read_second(same) is None                                     # never the same side (one head seen twice)
    swapped = copy.deepcopy(d)
    for h in swapped["heads"]:
        h["side"] = "L" if h["side"] == "R" else "R"
    assert S1.read_second(swapped) is None                                  # never the higher on the left
    two = copy.deepcopy(d)
    w = two["walks"][0]
    two["walks"] = [dict(w, got=[w["got"][0]]), dict(w, stem=(w["stem"] or 0) + 1, got=[w["got"][1]])]
    assert S1.read_second(two) is None                                      # never from two stems
    nostem = copy.deepcopy(d); nostem["walks"] = [dict(nostem["walks"][0], stem=None)]
    assert S1.read_second(nostem) is None                                   # never from no stem
    far = copy.deepcopy(d)
    for h in far["heads"]:
        h["step"] -= 3
    assert S1.read_second(far) is None                                      # never beyond the staff
    cont = copy.deepcopy(d); cont["heads"][0]["contested"] = [0]
    assert S1.read_second(cont) is None
    assert S1.read_second(dict(d, why="more_heads_read_than_boxes")) is None


# ── (b) each box takes the place the walk read ─────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("cell", ["cell/2/0/4/0", "cell/2/0/1/0", "cell/9/1/4/4"])
def test_b_each_box_of_his_second_takes_the_place_read(on, cell):
    _log_, v = _places(cell)
    for r in _hn_rows(cell):
        got = v[r["subject"]]
        assert got.outcome == Outcome.DECIDED, (r["subject"], got.reason)
        assert got.value == r["value"]                                       # the step of the head its ink lies in
        assert (got.detail or {}).get("second_on_one_stem")
    assert len({(x.detail or {})["second_on_one_stem"] for x in v.values()}) == 1


@pytest.mark.parametrize("cell", ["cell/2/0/4/0", "cell/2/0/1/0", "cell/9/1/4/4"])
def test_b_the_control_fails_with_the_switch_off(off, cell):
    _log_, v = _places(cell)
    assert all(x.outcome == Outcome.ABSTAINED and x.reason == P.HALF_NOTE_SECOND for x in v.values())


# ── (a) the boxes of both heads are one event ──────────────────────────────────────────────────────────────────────────────────────────
def _events(cell):
    log, _v = _places(cell)
    p = cell.split("/")
    sub = Subject(Kind.CELL, page=int(p[1]), system=int(p[2]), staff=int(p[3]), cell=int(p[4]))
    return adjudicate_one(log, REGISTRY[Q.EVENT], sub)


def _head_glyphs(cell):
    return sorted(int(r["subject"].rsplit("/", 1)[1]) for r in _hn_rows(cell))


def test_a_horns_49_both_heads_one_event(on):
    v = _events("cell/2/0/4/0")
    chords = [e for e in v.value["events"] if e["kind"] == "chord"]
    assert [e["glyphs"] for e in chords] == [_head_glyphs("cell/2/0/4/0")]
    assert v.detail.get("ink_seconds_joined")


def test_a_the_control_fails_with_the_switch_off(off):
    """switch off: the box centres split his second -- the right head is an event of its own (written a beat late)"""
    v = _events("cell/2/0/4/0")
    chords = [e for e in v.value["events"] if e["kind"] == "chord"]
    assert len(chords) == 2


# ── (c) export: one onset (a wind staff: two voices there), the lower by the walk ───────────────────────────────────────────────────────
def _detections(cell):
    _log_, v = _places(cell)
    out = []
    for r in FIX[cell]["rows"]:
        if r["quantity"] != "glyph_box" or not str(r["value"][0]).startswith("notehead"):
            continue
        x = v.get(r["subject"])
        if x is None or x.reason == P.HALF_NOTE_SEEN_AGAIN:
            continue                                                         # a head seen again is written once (`_place_noteheads`)
        d = {"category": "notehead", "glyph": r["subject"], "pitch": "X%d" % (x.value if x.value is not None else 99),
             "bbox": [float(c) for c in r["value"][1:5]], "duration_beats": 2.0, "duration_type": "half", "dots": 0,
             "stem_direction": None, "stem_id": None}
        if x.outcome == Outcome.DECIDED and (x.detail or {}).get("second_on_one_stem"):      # what `_stem_facts_of` carries
            d[S1.INK_SECOND] = x.detail["second_on_one_stem"]
            d[E.INK_SECOND_LOWER] = x.detail["second_lower"]
        out.append(d)
    return out


def test_c_one_chord_at_the_stem_where_the_bar_is_not_parted(on):
    dets = _detections("cell/2/0/4/0")
    assert len(dets) == 2
    ev = E._group_chords(dets)
    assert len(ev) == 1 and len(ev[0]["noteheads"]) == 2 and ev[0].get(E.INK_SECOND_JOINED)


def test_c_wind_two_voices_at_one_onset_lower_by_the_walk(on):
    dets = _detections("cell/2/0/4/0")
    for d in dets:
        d["wind_split"] = True
    ev = E._group_chords(dets)
    assert len(ev) == 2                                                      # one head, one event (2.519)
    cols = E._wind_columns(ev)
    assert len(cols) == 1 and len(cols[0]) == 2                              # at one onset
    v1, v2 = E._wind_column_streams(ev)
    lower = [h for e in v2 for h in e.get("noteheads") or ()]
    assert len(lower) == 1 and lower[0][E.INK_SECOND_LOWER] is True and lower[0]["pitch"] == "X2"   # his D5, the step below


def test_c_the_control_fails_with_the_switch_off(off):
    """switch off: the left head's two boxes both stand (no place decided, so none is "seen again"); the column holds three heads, so the
    wind bar is never parted (`bar_left_three_heads_in_a_column`), and the box centres write the right head as the next note"""
    dets = _detections("cell/2/0/4/0")
    assert len(dets) == 3
    ev = E._group_chords(dets)
    assert len(ev) == 2 and sorted(len(e["noteheads"]) for e in ev) == [1, 2]
    cols = E._wind_columns(ev)
    assert any(sum(len(e["noteheads"]) for e in c) >= 3 for c in cols)


def test_c_never_where_the_values_differ(on):
    dets = _detections("cell/2/0/4/0")
    dets[0]["duration_beats"], dets[0]["duration_type"] = 1.0, "quarter"
    ev = E._group_chords(dets)
    assert len(ev) == 2 and all(e.get("ink_second_values_differ") for e in ev)


# ── (d) the arc binder: an end's second mate is never a note the arc passes ─────────────────────────────────────────────────────────────
def _two_bar_log():
    """p2 Horns 49 + 50: both cells' real rows, each box's place adjudicated as the pipeline does"""
    log = Log()
    for cell in ("cell/2/0/4/0", "cell/2/0/4/1"):
        for r in FIX[cell]["rows"]:
            log.observe(Subject.from_key(r["subject"]), r["quantity"], r["value"], reader="geometry", frame="page" if r["quantity"] ==
                        "half_note_heads_along_stem" else "cell:0", **(r["detail"] or {}))
    for cell in ("cell/2/0/4/0", "cell/2/0/4/1"):
        for r in _hn_rows(cell):
            adjudicate_one(log, REGISTRY[Q.HALF_NOTE_HEAD_PLACE], Subject.from_key(r["subject"]))
    return log


def _mates(log, ends):
    from tools.omr.staged.adjudicate import Evidence
    from tools.omr.staged.adjudicators import ownership as OW
    pool = [r["subject"] for c in ("cell/2/0/4/0", "cell/2/0/4/1") for r in _hn_rows(c)]
    ev = Evidence(log, Subject.from_key("page/2"), REGISTRY[Q.PAGE_ARC_BINDING])
    return OW._ink_second_mates(ev, ends, pool)


def test_d_his_d5_tie_49_to_50_passes_no_note(on):
    """the binder's run 9 on the replay: start 2/0/4/0/5 (his D5, bar 49), stop 2/0/4/1/10 (his D5, bar 50); the note 'between' it found
    was 2/0/4/0/7 -- the E5 of the same stem's second -- so his tie was written as a slur"""
    m = _mates(_two_bar_log(), ("glyph/2/0/4/0/5", "glyph/2/0/4/1/10"))
    assert "glyph/2/0/4/0/7" in m and "glyph/2/0/4/1/4" in m                 # each end's E5 mate
    assert "glyph/2/0/4/0/5" not in m and "glyph/2/0/4/1/10" not in m


def test_d_the_control_fails_with_the_switch_off(off):
    assert not _mates(_two_bar_log(), ("glyph/2/0/4/0/5", "glyph/2/0/4/1/10"))
