"""ROADMAP 2.603 -- a hollow head the detector never boxes, read by its likeness to the page's own half-note heads
(STAGED GATHER, `OMR_HOLLOW_HEAD_LIKE_THE_PAGES_OWN`, ON by default since 2026-12-20).

Controls are REAL pixels (`fixtures/page_own_hollow_heads_2603.npz`): slices of the Litolff plate (Beethoven 5/i) and of Mozart 40
(Baerenreiter) cut round marks, with the page's own pictures learned on the whole page by `learn_page` from the detector's half-note
boxes, the staff's five lines, the head boxes the record held there and the other marks' boxes:

* (a) six of Sean's tiles he named hollow heads ("1-11 hollow heads", 2026-12-19; tiles 1, 3, 5, 7, 9, 11) -- no head box holds any of
  them, so with the switch OFF nothing reads them; ON each is found on its line or space;
* (b) his tile 12, "an 8th note and a slur" -- refused (as thick as the page's filled heads);
* (c) a G clef's lower loop (refused: the clef's box) and a tremolo slash across a stem (refused: below the likeness cut-off);
* (d) a half-note head the detector boxed -- nothing is added.
Each guard is shown able to fail: the thickness cut, the clef's box, the likeness cut-off and the head box taken away.

Round 2 (2026-12-20): the nevers a box held are read on the ink -- (e) round 1's invention, a half rest sitting on a line (Brahms p4 Timpani
bar 72), refused by its one rim (`rims`); (f) a flat's bowl (Breitkopf p1) refused by what a flat is (`flat_upright`), no longer by its
accidental box, so (g) the real head inside a sharp's box (Litolff p4 Clarinet bar 88) is found; and (h) at EXPORT, in a bar no meter
judges, the notes after a head whose existence is a guess are GUESSED too (`export._mark_onsets_after_a_guessed_note`), never plain.
Each shown failing with its rule taken away.
"""
import collections
import json
import pathlib

import numpy as np
import pytest

from tools.omr.staged import page_own_hollow_heads as POH
from tools.omr.staged import stem_end_heads as SEH

FIX = pathlib.Path(__file__).parent / "fixtures" / "page_own_hollow_heads_2603.npz"


def _load():
    z = np.load(FIX)
    meta = json.loads(str(z["meta"]))
    taught = {}
    for k, t in meta["taught"].items():
        pics = {par: z["pic_%s_%d" % (k, par)] for par in (0, 1) if ("pic_%s_%d" % (k, par)) in z.files}
        taught[k] = dict(pictures=pics, thick_cut=t["thick_cut"], sp=t["sp"], lt=t["lt"])
    cases = {}
    for m in meta["cases"]:
        h, w = m["shape"]
        ink = np.unpackbits(z["ink_" + m["name"]])[: h * w].reshape(h, w).astype(bool)
        cases[m["name"]] = (m, ink)
    return cases, taught


CASES, TAUGHT = _load()


def _read(name, accept=POH.ACCEPT, thick_cut=None, heads=None, others=None):
    m, ink = CASES[name]
    t = dict(TAUGHT[m["taught"]])
    if thick_cut is not None:
        t["thick_cut"] = thick_cut
    # the gather hands the reader only the boxes of `OTHER_MARK_PREFIXES` (round 2: no accidental's, no rest's box)
    return POH.read_page(ink, t, m["staves"], m["heads"] if heads is None else heads,
                         [(tuple(b), c) for b, c in m["others"] if c.startswith(POH.OTHER_MARK_PREFIXES)] if others is None else others,
                         t["sp"], lt=t["lt"], accept=accept)


def _at(name, got):
    m, _ink = CASES[name]
    sp = TAUGHT[m["taught"]]["sp"]
    tx, ty = m["target"]
    return [f for f in got if abs(f["cx"] - tx) <= 0.6 * sp and abs(f["cy"] - ty) <= 0.5 * sp]


FOUND = ["tile1", "tile3", "tile5", "tile7", "tile9", "tile11"]


def test_switch_default_on(monkeypatch):
    monkeypatch.delenv(POH.ENV, raising=False)
    assert POH.enabled()
    for off in ("0", "", "false", "no", "off"):
        monkeypatch.setenv(POH.ENV, off)
        assert not POH.enabled()
    monkeypatch.setenv(POH.ENV, "1")
    assert POH.enabled()


@pytest.mark.parametrize("name", FOUND)
def test_a_his_hollow_heads_off_nothing_on_found(name):
    m, _ink = CASES[name]
    sp = TAUGHT[m["taught"]]["sp"]
    tx, ty = m["target"]
    # OFF: no head box of any reader stands on it, so nothing in the record reads it
    assert not [b for b in m["heads"] if b[0] - 0.2 * sp <= tx <= b[2] + 0.2 * sp and b[1] - 0.2 * sp <= ty <= b[3] + 0.2 * sp]
    found, _ref = _read(name)
    at = _at(name, found)
    assert len(at) == 1, (name, [(round(f["cx"]), round(f["cy"]), f["score"]) for f in found])
    f = at[0]
    assert f["score"] >= POH.ACCEPT and abs(f["step_float"] - f["step"]) <= POH.STEP_TOL
    assert POH.head_class(f["step"]).startswith("noteheadHalf")


def test_b_tile12_eighth_with_slur_refused():
    found, ref = _read("tile12")
    assert not _at("tile12", found)
    assert any(r["why"] == POH.WHY_FILLED for r in _at("tile12", ref))


def test_b_can_fail_with_the_thickness_cut_loosened():
    found, _ref = _read("tile12", thick_cut=10.0)
    assert _at("tile12", found)


def test_c_clef_loop_refused_by_the_clef():
    found, ref = _read("clef_loop")
    assert not _at("clef_loop", found)
    assert any(r["why"] == POH.WHY_OTHER_MARK and str(r.get("other", "")).startswith("clef") for r in _at("clef_loop", ref))


def test_c_clef_loop_can_fail_without_the_clef():
    found, _ref = _read("clef_loop", others=[])
    assert _at("clef_loop", found)


def test_c_tremolo_slash_refused_below_the_cut():
    found, ref = _read("tremolo")
    assert not _at("tremolo", found)
    assert any(r["why"] == POH.WHY_BELOW and r["score"] < POH.ACCEPT for r in _at("tremolo", ref))


def test_c_tremolo_can_fail_with_the_cut_loosened(monkeypatch):
    # round 2: at 0.55 the slash is refused by a second never as well (a stroke across a stem leaves one side of its place empty) ...
    found, ref = _read("tremolo", accept=0.55)
    assert not _at("tremolo", found)
    assert any(r["why"] == POH.WHY_ONE_RIM for r in _at("tremolo", ref))
    # ... so the cut is shown failing with that never taken away too
    monkeypatch.setattr(POH, "RIM_MIN", 0.0)
    found, _ref = _read("tremolo", accept=0.55)
    assert _at("tremolo", found)


def test_d_a_boxed_head_adds_nothing():
    found, _ref = _read("boxed")
    assert not _at("boxed", found)


def test_d_can_fail_without_the_head_box():
    found, _ref = _read("boxed", heads=[])
    assert _at("boxed", found)


def test_found_head_is_ink_only_so_written_guessed():
    """ADJUDICATE holds an ink-only head NARROWED (written blue) and refuses it where a claim holds its ink."""
    assert SEH.PAGE_OWN_HOLLOW_SOURCE == POH.SOURCE
    assert SEH.is_ink_only({"source": POH.SOURCE})


def test_too_few_plain_heads_reads_nothing():
    m, ink = CASES["tile1"]
    t = POH.learn_page(ink, m["staves"], [], [], TAUGHT[m["taught"]]["sp"])
    assert t["why"] == POH.WHY_TOO_FEW and not t["pictures"]
    assert POH.read_page(ink, t, m["staves"], [], [], TAUGHT[m["taught"]]["sp"]) == ([], [])


def test_c_flat_bowl_refused_by_what_a_flat_is():
    """Breitkopf p1: a flat's bowl looks like a half note's head (the page's picture takes it at 0.70). Round 2: refused by the ink -- its
    upright rises on its left (2.07 sp) and stops at its foot (0.70), nothing on its right (0.59) -- never by the accidental's box."""
    found, ref = _read("flat")
    assert not _at("flat", found)
    got = [r for r in _at("flat", ref) if r["why"] == POH.WHY_FLAT]
    assert got and got[0]["uprights"]["left"][0] >= POH.FLAT_RISE_MIN_SP


def test_c_flat_bowl_can_fail_without_the_flat_rule(monkeypatch):
    monkeypatch.setattr(POH, "FLAT_RISE_MIN_SP", 99.0)
    found, _ref = _read("flat")
    assert _at("flat", found)


def test_a_head_inside_a_sharps_box_is_found():
    """Litolff p4 Clarinet bar 88: a real hollow head inside a sharp's detector box. Round 1 refused it by the box; read on the ink it is
    no flat (the sharp's upright on its left falls 2.9 sp below it) and it is found."""
    m, _ink = CASES["sharp_box_head"]
    assert any(c.startswith("accidentalSharp") for _b, c in m["others"])
    found, _ref = _read("sharp_box_head")
    at = _at("sharp_box_head", found)
    assert len(at) == 1 and not POH.flat_upright(_ink, at[0]["cx"], at[0]["cy"], TAUGHT[m["taught"]]["sp"])["is_flat"]


def test_a_sharp_box_head_can_fail_with_the_box_refusal_back():
    m, _ink = CASES["sharp_box_head"]
    found, ref = _read("sharp_box_head", others=[(tuple(b), c) for b, c in m["others"]])
    assert not _at("sharp_box_head", found)
    assert any(r["why"] == POH.WHY_OTHER_MARK for r in _at("sharp_box_head", ref))


#: the half rest is found by the pipeline's own picture at 0.656 (round 1); this slice's picture (Study Z's page setup) gives it 0.636, so its
#: controls read at 0.60 -- the cut is not what refuses it
REST_ACCEPT = 0.60


def test_b_half_rest_on_a_line_refused_by_its_one_rim():
    """Brahms p4 Timpani bar 72 (round 1's invention): a half rest sitting on the middle line, ink below its place's middle only."""
    found, ref = _read("half_rest", accept=REST_ACCEPT)
    assert not _at("half_rest", found)
    got = [r for r in _at("half_rest", ref) if r["why"] == POH.WHY_ONE_RIM]
    assert got and min(got[0]["rims"]) < POH.RIM_MIN and max(got[0]["rims"]) > POH.RIM_MIN


def test_b_half_rest_can_fail_without_the_rim_rule(monkeypatch):
    monkeypatch.setattr(POH, "RIM_MIN", 0.0)
    found, _ref = _read("half_rest", accept=REST_ACCEPT)
    assert _at("half_rest", found)


@pytest.mark.parametrize("name", FOUND)
def test_a_his_heads_have_both_rims_and_are_no_flat(name):
    m, ink = CASES[name]
    found, _ref = _read(name)
    f = _at(name, found)[0]
    assert min(f["rims"]) >= POH.RIM_MIN and not POH.flat_upright(ink, f["cx"], f["cy"], TAUGHT[m["taught"]]["sp"])["is_flat"]


# ── round 2: a guessed head never makes its neighbours plain (EXPORT, `export._mark_onsets_after_a_guessed_note`) ─────────────────────────
# The real rows of Brahms p4 Timpani bar 72 (round 1's ON record, `glyph/4/1/8/2/*`): a quarter rest, the half rest found as a half note
# (its existence a guess, `stem_end_ink_only`), then four eighths on G2. No meter judges the bar (`_bar_holds_out`: no verdict), so round 1
# wrote the four eighths PLAIN two beats late.
def _bar72():
    from tools.omr.staged import export as E
    from tools.omr.staged.record import Q
    guess = {"stage": "ADJUDICATE", "rule": E.STEM_END_INK_ONLY_REASON, "quantity": Q.NOTEHEAD_IS_NOT_A_NOTEHEAD,
             "candidates": [{"value": "symbol", "support": 1.0}, {"value": "not_a_head", "support": 1.0}], "chosen": {"value": "symbol"}}
    evs = [{"kind": "rest", "x_position": 175, "duration_beats": 1.0, "rest": {"glyph": "glyph/4/1/8/2/4"}},
           {"kind": "chord", "x_position": 389, "duration_beats": 2.0, "noteheads": [{"glyph": "glyph/4/1/8/2/9", "guess": dict(guess)}]}]
    for x, g in ((710, 1), (998, 3), (1214, 0), (1428, 2)):
        evs.append({"kind": "chord", "x_position": x, "duration_beats": 0.5, "noteheads": [{"glyph": "glyph/4/1/8/2/%d" % g}]})
    return E, evs


def test_export_notes_after_a_lone_guessed_head_are_guessed(monkeypatch):
    E, evs = _bar72()
    monkeypatch.setenv(POH.ENV, "1")
    assert E._mark_onsets_after_a_guessed_note(evs, None) == 4
    assert all(e["noteheads"][0]["guess"]["rule"] == "onset_after_a_guessed_note" for e in evs[2:])
    assert "guess" not in evs[0]["rest"]                       # before the guessed note: its onset rests on nothing guessed


def test_export_notes_after_a_lone_guessed_head_can_fail_with_the_switch_off(monkeypatch):
    E, evs = _bar72()
    monkeypatch.setenv(POH.ENV, "0")
    assert E._mark_onsets_after_a_guessed_note(evs, None) == 0
    assert not any("guess" in e["noteheads"][0] for e in evs[2:])


def test_export_a_guessed_head_in_a_chord_with_a_read_head_moves_nothing(monkeypatch):
    E, evs = _bar72()
    monkeypatch.setenv(POH.ENV, "1")
    evs[1]["noteheads"].append({"glyph": "glyph/4/1/8/2/99"})        # a read head on the same stem: the event's time is read
    assert E._mark_onsets_after_a_guessed_note(evs, None) == 0


def test_export_only_after_a_head_this_switch_found(monkeypatch):
    """The same fault after 2.438's stem-end heads is the loss ledger's: with the record's own page-own heads named, a guessed head this
    switch did not find moves nothing (an old record reads the same ON and OFF)."""
    E, evs = _bar72()
    monkeypatch.setenv(POH.ENV, "1")
    assert E._mark_onsets_after_a_guessed_note(evs, None, frozenset()) == 0
    assert E._mark_onsets_after_a_guessed_note(evs, None, frozenset({"glyph/4/1/8/2/9"})) == 4


# ── round 3: a time signature's numeral is the meter's ink, never a head (`numeral_partner`, `stem_run`) ─────────────────────────────────────
#: the `9` of Brahms p1's 9/8 is found by the pipeline's own picture at 0.67 (round 2); this slice's picture (Study Z's page setup) gives it 0.44,
#: so its controls read at 0.42 -- the cut is not what refuses it
METER_ACCEPT = 0.42


def test_r3_a_meter_numeral_refused_no_stem_and_its_partner_below():
    """Brahms p1, a system start (no meter claim stands there: the column has no detector witness): the 9's lower bowl on the second line."""
    found, ref = _read("meter_nine", accept=METER_ACCEPT)
    assert not _at("meter_nine", found)
    got = [r for r in _at("meter_nine", ref) if r["why"] == POH.WHY_METER]
    assert got and got[0]["stem_sp"] < POH.METER_STEM_MIN_SP and got[0]["meter_partner"] >= POH.METER_PARTNER_MIN


@pytest.mark.parametrize("attr,val", [("METER_PARTNER_MIN", 1.01), ("METER_STEM_MIN_SP", 0.0)])
def test_r3_a_meter_numeral_can_fail_without_the_meter_rule(monkeypatch, attr, val):
    monkeypatch.setattr(POH, attr, val)
    found, _ref = _read("meter_nine", accept=METER_ACCEPT)
    assert _at("meter_nine", found)


@pytest.mark.parametrize("name", FOUND + ["sharp_box_head"])
def test_r3_his_heads_are_no_numeral(name):
    """Every real head of the fixture is still found with the meter rule in place (its stem runs, or no numeral stands above or below it)."""
    found, _ref = _read(name)
    assert _at(name, found)


# ── round 3: a found head a second from its read stem mate is no arc end (`second_on_one_stem`, `ownership._found_heads_withheld_from_arcs`) ───
CELLS = pathlib.Path(__file__).parent / "fixtures" / "page_own_hollow_heads_2603_cells.json"
#: the real stroke maps and head boxes of three Litolff p10 bars (re-adjudicated round-2 ON record): Oboe 294 (found F under the read G, one
#: down stem), Horn 292 (found E over the read D, one down stem), Horn 294 (found D under the read E)


def _cell(key):
    from tools.omr.staged import beam_strokes as BS
    c = json.loads(CELLS.read_text())[key]
    views = []
    for v in c["views"]:
        v = dict(v)
        for k in ("box", "ends", "end_steps", "touches", "tip_columns", "profile"):
            if isinstance(v.get(k), list):
                v[k] = tuple(tuple(x) if isinstance(x, list) else x for x in v[k])
        views.append(BS.StrokeView(**v))
    heads = {h["key"]: h for h in c["heads"]}
    return views, heads


@pytest.mark.parametrize("cell,found,mate,stroke", [
    ("cell/10/1/1/6", "glyph/10/1/1/6/12", "glyph/10/1/1/6/3", 13),     # Oboe bar 294
    ("cell/10/1/4/4", "glyph/10/1/4/4/5", "glyph/10/1/4/4/2", 7),       # Horn bar 292
    ("cell/10/1/4/6", "glyph/10/1/4/6/5", "glyph/10/1/4/6/3", 9),       # Horn bar 294
])
def test_r3_a_found_head_and_its_mate_touch_one_stem(cell, found, mate, stroke):
    views, heads = _cell(cell)
    st = POH.second_on_one_stem(views, heads[found]["box"], heads[mate]["box"])
    assert st is not None and st.ordinal == stroke


def test_r3_one_stem_can_fail_where_the_stem_is_gone():
    """The control fails where the stem's ink is not there: the same two heads with the stem stroke taken off the map share no stem."""
    views, heads = _cell("cell/10/1/1/6")
    views = [v for v in views if v.ordinal != 13]
    assert POH.second_on_one_stem(views, heads["glyph/10/1/1/6/12"]["box"], heads["glyph/10/1/1/6/3"]["box"]) is None


def test_r3_a_found_head_is_placed_by_its_own_reading():
    """Horn bar 294: the found D was read at 1.9 on its own ink; the joined ink of the second gave both heads the E's place (1), which is no
    second and left the D an arc end (the round-2 slur 294->295, right->wrong). Its own reading puts it a step from the E."""
    detail = {"source": POH.SOURCE, "page_own": {"step_read": 1.898}}
    assert POH.found_head_step(detail) == 2
    assert POH.found_head_step({"source": "detector", "page_own": {"step_read": 1.898}}) is None
    assert abs(POH.found_head_step(detail) - 1) == 1          # the read E's step: a second


# ── round 3: a found head on a read head's stem takes that stem's beat (`export._found_head_joins_its_stem_mate`) ────────────────────────────
def _oboe_294(mate=True):
    """Litolff p10 Oboe bar 294 as EXPORT holds it (the re-adjudicated round-2 ON record's two detections): the read G right of the down stem,
    the found F left of it, a second below; both on stem obs:197216, both halves."""
    from tools.omr.staged import export as E
    g = dict(category="notehead", class_name="noteheadHalf", glyph="glyph/10/1/1/6/3", bbox=[228, 260, 159, 99], pitch="G5",
             duration_beats=2.0, duration_type="half", dots=0, stem_id="obs:197216", stem_direction="down")
    f = dict(category="notehead", class_name="noteheadHalf", glyph="glyph/10/1/1/6/12", bbox=[94, 350, 130, 100], pitch="F5",
             duration_beats=2.0, duration_type="half", dots=0, stem_id="obs:197216", stem_direction=None)
    if mate:
        f[E.FOUND_STEM_MATE] = "glyph/10/1/1/6/3"
    return [g, f]


def _heads(events):
    return [sorted(h["glyph"] for h in e["noteheads"]) for e in events]


def test_r3_a_found_head_takes_its_stem_mates_beat():
    from tools.omr.staged import export as E
    assert _heads(E._group_chords(_oboe_294())) == [["glyph/10/1/1/6/12", "glyph/10/1/1/6/3"]]


def test_r3_a_found_head_beat_can_fail_without_the_join(monkeypatch):
    """Without the join the two heads are two events (the F at beat 0, the G pushed to beat 2: round 2's right->wrong)."""
    from tools.omr.staged import export as E
    monkeypatch.setattr(E, "_found_head_joins_its_stem_mate", lambda ev: ev)
    assert len(E._group_chords(_oboe_294())) == 2


def test_r3_a_found_head_with_no_stem_mate_is_not_moved():
    from tools.omr.staged import export as E
    assert len(E._group_chords(_oboe_294(mate=False))) == 2
    lone = _oboe_294()[1:]                                   # its mate is not in the bar: nothing to join
    assert _heads(E._group_chords(lone)) == [["glyph/10/1/1/6/12"]]


# ── round 3: every arc on a found head's note is written blue (`export._with_found_head_arcs`) ───────────────────────────────────────────────
_EXISTENCE_GUESS = {"stage": "ADJUDICATE", "rule": "stem_end_ink_only", "quantity": "notehead_is_not_a_notehead",
                    "candidates": [{"value": "symbol", "support": 1.0}, {"value": "not_a_head", "support": 1.0}], "chosen": {"value": "symbol"}}


def _clarinet_298_note(found=True):
    """Litolff p10 Clarinet bar 298 as the round-3 file wrote it: the found G4 (glyph/10/1/2/10/7), the chord's lowest note, carrying a tie
    start and the chord's slur start -- both plain before this rule."""
    from tools.omr.staged import export as E
    head = {"glyph": "glyph/10/1/2/10/7", "pitch": "G4", "tied_to_next": True, "guess": dict(_EXISTENCE_GUESS)}
    if found:
        head[E.FOUND_BY_THE_PAGE] = True
    ev = {"slur_states": [(1, "start")], "noteheads": [head]}
    return head, ev


def _note_xml(head, ev):
    from tools.omr.staged import export as E
    xml = E._legacy._mxl_note(head["pitch"], "", "half", 0, 2.0, 4, is_chord=False, is_rest=False, indent="      ", voice=1,
                              slur_states=ev["slur_states"], tied_to_next=True, tied_from_prev=False)
    return E.mark_guessed_note_xml(xml, E._with_found_head_arcs(head, ev))


def test_r3_every_arc_on_a_found_head_is_blue():
    head, ev = _clarinet_298_note()
    xml = _note_xml(head, ev)
    assert '<tied color="#1F6FEB"' in xml and '<slur color="#1F6FEB"' in xml


def test_r3_arcs_on_a_found_head_can_fail_without_the_rule():
    """The same note with the head not marked found: its tie and slur are plain (what round 3's first file wrote)."""
    head, ev = _clarinet_298_note(found=False)
    xml = _note_xml(head, ev)
    assert "<tied " in xml and "<slur " in xml and 'color="#1F6FEB" id=' not in xml


def test_r3_found_head_arcs_named_once():
    from tools.omr.staged import export as E
    head, ev = _clarinet_298_note()
    once = E._with_found_head_arcs(head, ev)
    head["guess"] = once
    assert E._with_found_head_arcs(head, ev) is once          # a second write adds nothing


def test_r3_an_unread_slur_on_a_found_head_stays_red():
    """Litolff p10 Horn bar 294: the found D's slur has its kind unread (dashed red, 2.595 r3); it is never made blue."""
    from tools.omr.staged import export as E
    head, ev = _clarinet_298_note()
    head["unread_slur_numbers"] = [1]
    g = E._with_found_head_arcs(head, ev)
    assert ("slur", "start") not in [(k, r) for k, r, _ in E.arc_guess_ends(g)]
    xml = E._dashed_unread_slurs(ev, _note_xml(head, ev))
    assert 'line-type="dashed"' in xml and '<tied color="#1F6FEB"' in xml


# ── round 4: "cannot tell" is not "not a second" (`page_own_hollow_heads.arcs_withheld_why`, `WHY_STEM_MATE_STEP_UNREAD`) ──────────────────────
#: Litolff p10 Clarinet bar 299 (cell/10/1/2/11, the round-2 ON record re-adjudicated in round 4): the found G (glyph 3, step 6) shares its stem,
#: by ink, with a far head below the staff read at the stem's end (glyph 2, `stem_end_head`) whose place is unread. Round 3 skipped that mate as
#: "not a second" and the slur 298 -> 299 bound the found G (written blue where the switch off wrote none).
_CL299 = ("cell/10/1/2/11", "glyph/10/1/2/11/3", "glyph/10/1/2/11/2")


def test_r4_a_found_head_on_the_stem_of_an_unread_place_is_withheld():
    views, heads = _cell(_CL299[0])
    f, m = heads[_CL299[1]], heads[_CL299[2]]
    assert f["step"] == 6 and m["step"] is None and m["read"]
    why, st = POH.arcs_withheld_why(views, f["box"], f["step"], m["box"], m["step"])
    assert why == POH.WHY_STEM_MATE_STEP_UNREAD and st is not None and st.ordinal == 6


def test_r4_the_round_3_rule_lets_the_real_case_through():
    """The control fails where the fault was: round 3's rule (an unread mate step is no second) withholds nothing on the same real cell."""
    views, heads = _cell(_CL299[0])
    f, m = heads[_CL299[1]], heads[_CL299[2]]
    round3 = m["step"] is not None and abs(f["step"] - m["step"]) == 1 and POH.second_on_one_stem(views, f["box"], m["box"]) is not None
    assert not round3


def test_r4_unread_place_with_no_shared_stem_is_not_withheld():
    """The same two heads with the shared stem's stroke taken off the map: nothing ties them, the found head stays an arc end."""
    views, heads = _cell(_CL299[0])
    f, m = heads[_CL299[1]], heads[_CL299[2]]
    views = [v for v in views if v.ordinal != 6]
    assert POH.arcs_withheld_why(views, f["box"], f["step"], m["box"], m["step"]) == (None, None)


def test_r4_a_read_place_a_third_away_stays_an_arc_end():
    """A read mate whose place IS read and is not a step away (a third) leaves the found head an arc end, as before."""
    views, heads = _cell(_CL299[0])
    f, m = heads[_CL299[1]], heads[_CL299[2]]
    assert POH.arcs_withheld_why(views, f["box"], f["step"], m["box"], f["step"] + 2) == (None, None)
    assert POH.may_be_a_second(6, None) and POH.may_be_a_second(6, 5) and not POH.may_be_a_second(6, 8)


def test_r4_the_second_rule_is_unchanged_on_the_round_3_cells():
    for cell, found, mate in (("cell/10/1/1/6", "glyph/10/1/1/6/12", "glyph/10/1/1/6/3"), ("cell/10/1/4/4", "glyph/10/1/4/4/5", "glyph/10/1/4/4/2"),
                              ("cell/10/1/4/6", "glyph/10/1/4/6/5", "glyph/10/1/4/6/3")):
        views, heads = _cell(cell)
        f, m = heads[found], heads[mate]
        why, st = POH.arcs_withheld_why(views, f["box"], POH.found_head_step({"source": POH.SOURCE, "page_own": {"step_read": m["step"] + 1}}),
                                        m["box"], m["step"])
        assert why == POH.WHY_SECOND_ARCS_AS_READ and st is not None


# ── round 4: the LilyPond file draws a found head's arcs blue too (`lilypond._lily_event_marked`) ──────────────────────────────────────────────
def _ly_event(found=True):
    head, ev = _clarinet_298_note(found)
    head.update(duration_type="half", class_name="noteheadHalf")
    ev.update(kind="note", duration_beats=2.0, duration_type="half", dots=0, x_position=100.0, tied_to_next=True)
    return ev


def test_r4_lilypond_draws_a_found_heads_tie_and_slur_blue():
    from tools.omr.staged import lilypond as LY
    text = LY._lily_event_marked(_ly_event(), {}, None, collections.Counter())
    assert "-\\tweak color #guessedColor ~" in text and "-\\tweak color #guessedColor (" in text


def test_r4_lilypond_found_head_arcs_can_fail_without_the_rule(monkeypatch):
    """Without the rule (what the LilyPond side did through round 3: `_with_found_head_arcs` was called by the MusicXML writer only) the same
    found head's tie and slur are drawn plain; the note itself stays blue (a guess)."""
    from tools.omr.staged import export as SX
    from tools.omr.staged import lilypond as LY
    monkeypatch.setattr(SX, "_with_found_head_arcs", lambda head, ev, counters=None: head.get("guess"))
    text = LY._lily_event_marked(_ly_event(), {}, None, collections.Counter())
    assert "~" in text and "(" in text
    assert "-\\tweak color #guessedColor ~" not in text and "-\\tweak color #guessedColor (" not in text
