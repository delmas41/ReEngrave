"""ROADMAP 2.744 -- the tie order (2.734, switch `OMR_ARC_BOUND_FIRST_THEN_NAMED`, default ON 2027-01-01) calls two heads one place only where BOTH heads' ink says so. STAGED.

Sean 2026-12-30: "Build the tie order repair". The case: Litolff p5 Flute bars 168-169, top note. Bar 168's head is misread F6 and its ink reads no line or space; the tie order took
"same place" from the boxes and renamed the correctly read E flat (his E flat 6) to F sharp, plain. NEVER a name copied across a curve on a box's word.

`CASE` is that real case, cut from the saved 12-30 gather of Litolff p4-5 (`benchmarks/arc-with-its-neighbours-2726/build_fixture.py ... 2.744`): the page arc pass's rows for the
Flute staff, and the inputs `export._record_tie_spans` was given there.
"""
import collections
import copy
import gzip
import json
import pathlib

import pytest

from tools.omr.staged import arc_named_after as N
from tools.omr.staged import export as SX
from tools.omr.tests.arc_cut import bind, load_cut

FIX = pathlib.Path(__file__).parent / "fixtures"
CASE = json.load(gzip.open(FIX / "arc_ties_named_by_ink_2_744.json.gz", "rt"))
F168, E169 = "glyph/5/1/0/10/14", "glyph/5/1/0/11/8"
E_WRITTEN = "glyph/5/1/0/11/1"          # the box the file writes for that head (one head, two boxes)


def _flute_run():
    c = CASE["binder"]
    return next(e for e in bind(load_cut(copy.deepcopy(c["rows"])), c["page"], {N.ENV: "1"}) if e.get("start") == F168 and e.get("stop") == E169)


def test_the_misread_head_reads_no_place_so_the_tie_is_left_open_and_blue():
    run = _flute_run()
    assert run["places_by_ink"][0] is None and "one_place_by_ink" not in run
    assert run["kind"] == "tie"          # the rule changes no curve's kind
    assert run["ink_judged_guessed"]["candidates"] == ["tie", "slur"] and run["ink_judged_guessed"]["why"] == N.RULE_PLACE_NOT_READ


def test_the_e_flat_keeps_its_name(monkeypatch):
    """Fails before the repair: EXPORT renamed the second note from the first on the boxes' word."""
    monkeypatch.setenv(N.ENV, "1")
    c = copy.deepcopy(CASE["export"])
    rec = SX.Record({"record": {"observations": c["observations"], "verdicts": c["verdicts"], "abstentions": []}})
    ties = {"pairs": {tuple(k): v for k, v in c["pairs"]}, "contradictions": [], "linked": [], "consumed": set(), "reasons": {}, "refused": collections.Counter()}
    measures = [{"detections": m["dets"]} for m in c["measures"]]
    dropped = collections.Counter()
    heads = {d["glyph"]: d for m in measures for d in m["detections"]}
    assert heads[F168]["pitch"] == "F#6" and heads[E_WRITTEN]["pitch"] == "Eb6"
    spans = SX._record_tie_spans(measures, ties, {}, dropped, rec=rec, counters=collections.Counter())
    assert heads[E_WRITTEN]["pitch"] == "Eb6" and "pitch_before_tie_carry" not in heads[E_WRITTEN]
    assert not {(s[2]["glyph"], s[3]["glyph"]) for s in spans} and not dropped["tie_pitch_contradiction"]
    (_sm, _tm, first, last, orig), = ties["unsettled"]          # Sean 2026-12-30: drawn red, never dropped
    assert orig == (F168, E169) and first["pitch"] == "F#6" and last["pitch"] == "Eb6"


# ───────────────────────────── the rule itself (pure) ─────────────────────────────

@pytest.mark.parametrize("written_a,written_b,ink_a,ink_b,shown", [
    (-7, -8, -7, -7, True),          # one place by ink, the first written there: it may name the second
    (-7, -7, -7, -7, True),
    (-8, -8, -7, -7, True),          # both written at one place already: nothing is renamed
    (-7, -6, None, -6, False),       # the case: the first head reads nothing
    (-6, -7, -6, None, False),
    (-8, -7, -7, -7, False),         # the first note's name is its box's: never copied
    (10, 11, 10, 11, False),         # two places
    (-7, -7, None, None, False),     # written alike, but by the boxes: never plain
])
def test_one_place_is_shown_only_by_both_heads_ink(written_a, written_b, ink_a, ink_b, shown):
    assert N.one_place_shown(written_a, written_b, ink_a, ink_b) is shown


def test_a_chain_is_read_from_the_first_note_on_and_no_kind_changes():
    out = [{"status": "written", "kind": "tie", "start": "b", "stop": "c"}, {"status": "written", "kind": "tie", "start": "a", "stop": "b"},
           {"status": "written", "kind": "slur", "start": "c", "stop": "d"}]
    ink, written = {"a": -7, "b": -7, "c": -7}, {"a": -7, "b": -8, "c": -7}
    N.name_ties_by_ink(out, written.get, ink.get)
    assert [e.get("one_place_by_ink") for e in out] == [-7, -7, None] and [e["kind"] for e in out] == ["tie", "tie", "slur"]
    assert not any(e.get("ink_judged_guessed") for e in out)
    ink["b"] = None
    out = [{"status": "written", "kind": "tie", "start": "a", "stop": "b"}, {"status": "written", "kind": "tie", "start": "b", "stop": "c"}]
    N.name_ties_by_ink(out, written.get, ink.get)
    assert not any("one_place_by_ink" in e for e in out) and all(e["ink_judged_guessed"]["chosen"] == "tie" for e in out)


def test_a_box_of_the_same_mark_reading_another_place_is_listed_so_export_never_renames_from_it():
    """Brahms p13 Clarinet: E5 and the C5 a third under it grouped as ONE mark. The run's box reads E5 as the first note does, the box the file writes reads C5."""
    out = [{"status": "written", "kind": "tie", "start": "e", "stop": "e_box"}]
    N.name_ties_by_ink(out, {"e": 1, "e_box": 1}.get, {"e": 1, "e_box": 1}.get, lambda k: [("c_box", 3)] if k == "e_box" else [])
    assert out[0]["one_place_by_ink"] == 1 and out[0]["boxes_at_another_place"] == ["c_box"]


@pytest.mark.parametrize("voices,drawn", [((0, 1), True), ((1, 0), True), ((1, 2), False)])
def test_a_bar_not_split_into_voices_is_voice_one_so_the_curve_is_drawn(voices, drawn):
    """Litolff p4 Clarinet D4 -> C4: a bar never split reads voice 0 and is written `<voice>1`; two real voices keep the red words alone."""
    a, b = {"glyph": "a"}, {"glyph": "b"}
    counters = collections.Counter()
    SX._draw_unsettled_curves([(0, 1, a, b, ("a", "b"))], [{"detections": [a]}, {"detections": [b]}], {id(a): voices[0], id(b): voices[1]}, [], counters)
    assert bool(a.get("slur_states")) is drawn and SX.ARC_PLACE_NOT_READ_WORD in a["unread_arc_words"]


def test_litolff_p5_horn_bars_168_169_the_two_inks_read_two_places_so_the_curve_is_red(monkeypatch):
    """One of the three gains the repair withdraws: the ink reads two places, so no name is copied and Sean's red curve stands."""
    monkeypatch.setenv(N.ENV, "1")
    c = copy.deepcopy(json.load(gzip.open(FIX / "arc_ties_red_horn_168_2_744.json.gz", "rt"))["export"])
    rec = SX.Record({"record": {"observations": c["observations"], "verdicts": c["verdicts"], "abstentions": []}})
    ties = {"pairs": {tuple(k): v for k, v in c["pairs"]}, "contradictions": [], "linked": [], "consumed": set(), "reasons": {}, "refused": collections.Counter()}
    measures = [{"detections": m["dets"]} for m in c["measures"]]
    SX._record_tie_spans(measures, ties, {}, collections.Counter(), rec=rec, counters=collections.Counter())
    (sm, tm, first, last, orig), = [u for u in ties["unsettled"] if u[4] == ("glyph/5/1/4/10/12", "glyph/5/1/4/11/4")]
    assert (first["pitch"], last["pitch"]) == ("C4", "B3")
    counters = collections.Counter()
    SX._draw_unsettled_curves([(sm, tm, first, last, orig)], measures, {}, [], counters)
    assert counters["unsettled_curve_drawn_red"] == 1 and first["unread_slur_numbers"] and last["unread_slur_stop_numbers"] and not first.get("tied_to_next")
