"""ROADMAP 2.714 (`OMR_FLAGS_COUNTED_FROM_THEIR_OWN_INK`, LANDED ON 2026-12-29, default ON): how many flags a stem carries is counted from the flag's own ink and nothing else.

Sean 2026-12-28: "Don't let the box and the ink interfere, and make sure you're just counting the ink."

THE CONTROLS ARE REAL PIXELS (CLAUDE.md rule 7): `data_flag_strokes_2714.json` holds the raw and the staff-erased ink round the stems of fifty-odd printed notes
(Litolff, Breitkopf, Simrock, the Berlioz edition), with the stem reader's own edges. Each case's `who` says whose eyes the answer is: Sean's (his bar truth, or
Cello 491 by name) or OURS -- his truth pages hold no unbeamed stem with two or more flags, so every two-, three- and four-flag case is our look at the crop.

A CONTROL MUST BE ABLE TO FAIL: each refusing cut is loosened in turn and the case it guards then reads otherwise."""

import base64
import json
import os
import pathlib
import types
import zlib
from unittest import mock

import numpy as np
import pytest

from tools.omr.staged import adjudicate, adjudicators, consequences, evaluate, infer  # noqa: F401
from tools.omr.staged import flag_strokes as FS
from tools.omr.staged import gather as G
from tools.omr.staged import record as R
from tools.omr.staged.record import ABSTAIN, Log, Outcome, Q
from tools.omr.tests.test_staged_duration import X, _flag, _note, _staff_space, _stem, _stem_tip_ink

DATA = {d["name"]: d for d in json.loads((pathlib.Path(__file__).resolve().parent / "data_flag_strokes_2714.json").read_text())}


def _ink(name, key):
    h, w = DATA[name]["shape"]
    return np.unpackbits(np.frombuffer(zlib.decompress(base64.b64decode(DATA[name][key])), np.uint8))[:h * w].reshape(h, w).astype(bool)


def _count(name):
    d = DATA[name]
    return FS.count(_ink(name, "erased"), _ink(name, "raw"), d["x0"], d["x1"], d["tip"], d["into"], d["space"], d["length"])


COUNTED = {"cello_491": 1, "quarter_oboes_42": 0, "flag_on_a_line": 1, "flag_and_a_late_stroke": 1, "flag_with_a_line_at_its_root": 1,
           "rough_stem": 0, "slur_meets_a_line": 0, "slur_on_the_second_look": 0, "ink_above_the_tip": 0, "slash": 0, "letters_ff_at_the_stem": 0,
           "slur_carried_through_a_line": 0, "slur_falling_away": 0, "slur_end": 0, "letters_past_a_sound_tip": 0,
           # round 2: a flag already seen, with white paper above and below it on its way out, is one flag
           "root_too_tall": 1, "flag_torn_on_a_line": 1, "flag_parted_by_a_line": 1, "slur_touches_the_stem": 1, "flag_swollen_on_a_line": 1,
           "letter_touches_a_flagged_stem": 1,
           # ... and the stem's own end: past a hairline break, and short of the head it has run into
           "flag_past_a_hairline_break": 1, "head_of_the_staff_below": 1,
           "two_flags": 2, "two_flags_at_a_sound_tip": 2, "three_flags": 3, "three_flags_thin": 3, "three_flags_near_the_head": 3, "four_flags": 4}
#: name -> (reason, fewest, most); the flags in the print (our look) lie between
SEEN = {"middle_flag_not_read": ("spacing", 2, 3), "slur_under_a_flag": ("spacing", 1, 2), "thick_root": ("unresolved", 2, 3), "stroke_that_thickens": ("unresolved", 1, 2),
        "letters_and_one_flag": ("unresolved", 1, 3), "flag_with_its_lower_side_hidden": ("runs_into_other_ink", 1, 2),
        # no flag is printed at these four; the first look takes them for one, and the white-paper rule must not make a number of it
        "slur_from_a_dotted_half": ("torn_at_a_staff_line", 1, 2), "slash_and_white_paper": ("runs_into_other_ink", 1, 2),
        "upright_of_a_natural": ("torn_at_a_staff_line", 1, 2), "upright_of_a_sharp": ("runs_into_other_ink", 1, 2)}


@pytest.mark.parametrize("name,flags", sorted(COUNTED.items()))
def test_the_strokes_are_counted(name, flags):
    got = _count(name)
    assert (got["count"], got["lo"], got["hi"]) == (flags, flags, flags), got


@pytest.mark.parametrize("name", sorted(SEEN))
def test_a_flag_seen_and_not_counted_says_so_with_at_least_one_flag(name):
    got = _count(name)
    assert got["count"] is None and (got["why"], got["lo"], got["hi"]) == SEEN[name] and got["why"] in FS.FLAG_SEEN, got


@pytest.mark.parametrize("name,why", [("no_room", "no_room"), ("slur_through_the_tip", "crosses_both_sides"), ("starts_too_far_down", "starts_past_the_tip"),
                                      ("stroke_far_down", "starts_past_the_tip"), ("letter_on_the_tip", "crosses_both_sides"),
                                      ("letters_past_the_tip", "crosses_both_sides"), ("letter_p_on_the_stem", "crosses_both_sides"),
                                      ("letters_sf_on_the_stem", "crosses_both_sides"), ("tall_ink_on_the_left", "crosses_both_sides"),
                                      ("slash_through_a_stem", "crosses_both_sides"), ("halves_and_a_line_near_the_tip", "starts_past_the_tip"),
                                      ("stem_to_the_edge", "tip_at_the_edge_of_the_picture"), ("slur_end_at_a_quarter", "tip_at_the_edge_of_the_picture"),
                                      ("ledger_line_and_a_dot", "tip_at_the_edge_of_the_picture")])
def test_ink_that_says_nothing_about_a_flag_is_an_abstention(name, why):
    got = _count(name)
    assert got["count"] is None and got["why"] == why and why not in FS.FLAG_SEEN


@pytest.mark.parametrize("cut,loose,name,then", [
    ("FALL", 0.45, "slash", 1),                                  # a tremolo slash would be a flag
    ("GOES_OUT", 0.15, "slur_end", 1),                           # so would a slur's end
    ("GOES_OUT", 0.15, "letter_p_on_the_stem", 1),               # ... and a letter p on Sean's quarter
    ("PAST_TIP", -9.0, "letters_sf_on_the_stem", 1),
    ("UNDERSIDE", -9.0, "slur_meets_a_line", 1),                 # ... a slur leaving the stem on a staff line
    ("WELL_OUT", 0.15, "letters_ff_at_the_stem", "torn_at_a_staff_line"),        # on the second look: letters
    ("STEEP", 0.55, "slur_carried_through_a_line", "torn_at_a_staff_line"),      # ... and a slur carried through a line
    ("UPPER_FALL", 0.6, "slur_falling_away", "runs_into_other_ink"),
    ("UPPER_OUT", 9.0, "flag_with_its_lower_side_hidden", 0),    # his eighth, a slur run into its flag, would be a plain quarter
    ("THROUGH", 0.0, "flag_parted_by_a_line", 0),                # his eighth, its flag parted by a staff line, too
    ("LINE_KEEP", 99.0, "flag_on_a_line", "torn_at_a_staff_line"),               # the eraser would take his eighth's flag with the line
    ("LINE_SHARE", 1.1, "flag_with_a_line_at_its_root", "unresolved"),
    ("AT_THE_EDGE", -9.0, "stem_to_the_edge", 0),                # "no flag" said where the picture ends before the stem does
    ("TOUCH_TALL", 9.0, "tall_ink_on_the_left", "a_mark_touches_the_stem"),
    ("TOUCH_ABOVE", -9.0, "letters_past_the_tip", "a_mark_touches_the_stem"),
    ("BORN_BY", 0.80, "flag_and_a_late_stroke", 2),              # ink met later on would be a second flag on his eighth
    ("ROOM", 0.2, "no_room", 0),                                 # "nothing hangs here" said where there was no room to look
    ("HEAD_SOLID_SHARE", 1.1, "no_room", 0),                     # the head's own ink not seen
    ("CLEAR_MAX", 9.0, "middle_flag_not_read", 2),               # three printed flags counted two
    ("ROOT_MAX", 9.0, "slur_under_a_flag", 1),
    ("THICK_ROOT", 9.0, "thick_root", 2),                        # three printed flags counted two
    ("JUMP", 9.0, "stroke_that_thickens", 2),
    ("FIRST", 9.0, "stroke_far_down", 1),
    ("LONG_ENOUGH", 0.03, "slur_through_the_tip", 2),
    ("REACH", 9.0, "four_flags", "unresolved"),
    ("THIN", 0.02, "three_flags_thin", "unresolved"),
    ("HEAD_SOLID_TALL", 0.1, "three_flags_near_the_head", "no_room"),
    ("ALONE_TWO", 9.0, "middle_flag_not_read", 1),               # three printed flags counted one
    ("ALONE_STACK", 0.0, "middle_flag_not_read", 1),
    ("ALONE_TALL", 9.0, "upright_of_a_sharp", 1),                # an accidental's side would be a flag
    ("ALONE_TORN", 9.0, "upright_of_a_natural", 1),
    ("ALONE_DROP", 0.0, "slash_through_a_stem", 1),              # ... and a repeat stroke
    ("THICK_ROOT", 0.05, "slur_from_a_dotted_half", 1),          # ... and a slur's start on his dotted half
    ("HEAD_DEEP", 0.1, "halves_and_a_line_near_the_tip", 1),     # ... and his half note's own head, a staff line taken for a head at the tip
    ("HEAD_WIDE", 9.0, "head_of_the_staff_below", "starts_past_the_tip"),        # his eighth, Clarinet 110, would stay unread
    ("GOES_ON_STRAIGHT", 0.0, "flag_past_a_hairline_break", 0),  # his eighth would be a plain quarter
    ("TIP_STRAIGHT", 9.0, "two_flags_at_a_sound_tip", "crosses_both_sides")])
def test_each_refusing_cut_holds_a_real_case(cut, loose, name, then):
    def reads():
        with mock.patch.object(FS, "ALONE_TWO", FS.ALONE_TWO if cut.startswith("ALONE") or cut in ("THICK_ROOT", "HEAD_DEEP") and then == 1 else -1.0):
            got = _count(name)                                   # the first look's own cuts are tried without the white-paper rule behind them
        return got["why"] if got["count"] is None else got["count"]
    before = reads()
    with mock.patch.object(FS, cut, loose):
        after = reads()
    assert after == then and after != before


@pytest.mark.parametrize("name", ["two_flags", "two_flags_at_a_sound_tip", "three_flags", "three_flags_thin", "three_flags_near_the_head", "four_flags",
                                  "middle_flag_not_read", "thick_root"])
def test_two_or_more_printed_flags_never_have_white_paper_between_the_tip_and_the_head(name):
    """The rule asked straight of real stacks, as if the first look had refused each of them: it says "one" of none."""
    d = DATA[name]
    ink, s0, s1 = FS._stem_frame(_ink(name, "erased"), d["x0"], d["x1"], d["tip"], d["into"], d["space"], d["length"])
    whole, _a, _b = FS._stem_frame(_ink(name, "raw"), d["x0"], d["x1"], d["tip"], d["into"], d["space"], d["length"])
    seen = {"why": "unresolved", "strokes": [(.2, 1., .7, 1.)], "left": []}
    assert not FS._stands_alone(ink, whole, *FS._own_edges(ink, s0, s1, d["space"], d["length"]), d["space"], d["length"], seen)
    with mock.patch.object(FS, "ALONE_TWO", 9.0):
        assert FS._stands_alone(ink, whole, *FS._own_edges(ink, s0, s1, d["space"], d["length"]), d["space"], d["length"], seen)


def test_letters_past_the_tip_are_refused_by_the_ink_they_have_on_the_stems_left():
    d = DATA["letters_past_a_sound_tip"]
    ink, raw = _ink("letters_past_a_sound_tip", "erased"), _ink("letters_past_a_sound_tip", "raw")
    on, further = FS._real_tip(raw, d["x0"], d["x1"], d["tip"], d["into"], d["space"], FS.GOES_ON_STRAIGHT)
    got = FS._count_from(ink, raw, d["x0"], d["x1"], on, d["into"], d["space"], d["length"] + further)
    assert further and got["count"] == 1 and got["left"]        # without that ink the f of `ff` would be a flag on his dotted quarter


def test_without_the_first_flag_cut_a_stroke_far_down_would_be_a_flag_seen():
    with mock.patch.object(FS, "FIRST", 9.0):
        assert _count("starts_too_far_down")["why"] in FS.FLAG_SEEN


# --- GATHER ---------------------------------------------------------------------------------------------------------------------------------------------


def _observed(name, on=True, heads=(), blockers=()):
    d, log = DATA[name], Log()
    cell = types.SimpleNamespace(image_no_staff=np.where(_ink(name, "erased"), 0, 255).astype(np.uint8), binary=np.where(_ink(name, "raw"), 0, 255).astype(np.uint8))
    h = d["length"] * d["space"]
    box = (d["x0"], d["tip"] if d["into"] > 0 else d["tip"] - h, d["x1"] - d["x0"], h)
    sub = R.cell(0, 0, 0, 0)
    with mock.patch.dict(os.environ, {FS.FLAG_STROKES_ENV: "1" if on else "0"}):
        G._observe_stem_tip_ink(log, sub, "cell:0", cell, "obs:stem", box, list(blockers), d["space"], heads=list(heads))
    end = "top" if d["into"] > 0 else "bottom"
    return ([r for r in log.rows(Q.STEM_TIP_INK, sub) if r.detail["end"] == end], [r for r in log.refusals(Q.STEM_TIP_INK, sub) if r.detail["end"] == end])


def test_gather_files_the_count_the_range_the_no_and_the_abstention():
    rows, _ = _observed("cello_491")
    assert [(r.value, r.detail["hooks"]) for r in rows] == [(True, 1)]
    rows, _ = _observed("middle_flag_not_read")
    assert [(r.value, r.detail["hooks"], r.detail["hooks_min"], r.detail["hooks_max"], r.detail["why"]) for r in rows] == [(True, None, 2, 3, "spacing")]
    rows, _ = _observed("quarter_oboes_42")
    assert [r.value for r in rows] == [False]
    rows, refusals = _observed("stem_to_the_edge")
    assert not rows and [r.detail["why"] for r in refusals] == ["tip_at_the_edge_of_the_picture"]
    rows, refusals = _observed("no_room")
    assert not rows and [r.reason for r in refusals] == [ABSTAIN.OCCUPIED]


def test_no_box_reaches_the_count_in_gather():
    """A head box or any other box laid right over the flag: the switch ON reads the same; the control, the old reader, does not (it can fail)."""
    d = DATA["cello_491"]
    over = [(d["x0"], d["tip"] - 3.0 * d["space"], 1.5 * d["space"], 3.0 * d["space"])]
    want = _observed("cello_491")[0][0].detail["hooks"]
    assert want == 1 and _observed("cello_491", heads=over, blockers=over)[0][0].detail["hooks"] == want
    clear, covered = _observed("cello_491", on=False), _observed("cello_491", on=False, heads=over, blockers=over)
    assert [(r.value, r.detail.get("hooks")) for r in clear[0]] != [(r.value, r.detail.get("hooks")) for r in covered[0]]


def _beside(name, mark="flag8thDown", stems=()):
    """The tip rows filed for a mark called a flag that has no `Q.STEM` row beside it."""
    d, log, sub = DATA[name], Log(), R.cell(0, 0, 0, 0)
    cell = types.SimpleNamespace(image_no_staff=np.where(_ink(name, "erased"), 0, 255).astype(np.uint8), binary=np.where(_ink(name, "raw"), 0, 255).astype(np.uint8))
    log.observe(R.glyph(0, 0, 0, 0, 9), Q.GLYPH_BOX, (mark, *d["box"]), reader=R.READERS.DETECTOR, frame="cell:0")
    with mock.patch.dict(os.environ, {FS.FLAG_STROKES_ENV: "1"}):
        G._observe_flags_without_a_stem_row(log, sub, "cell:0", cell, list(stems), d["space"])
    return log.rows(Q.STEM_TIP_INK, sub)


@pytest.mark.parametrize("name", ["mark_with_no_stem_filed", "mark_on_a_long_stem"])
def test_where_no_stem_was_filed_the_mark_says_where_to_look_and_the_ink_is_counted(name):
    for mark in ("flag8thDown", "flag32ndUp"):                                  # whatever the mark is called
        rows = [r for r in _beside(name, mark) if r.value]
        assert [(r.detail["hooks"], r.detail["flag_glyph"], r.detail["stem_row_id"]) for r in rows] == [(1, "glyph/0/0/0/0/9", "")]
    assert not _beside(name, "accidentalFlat")
    d = DATA[name]
    stem = FS.stem_beside(_ink(name, "raw"), tuple(d["box"]), d["space"])
    assert not _beside(name, stems=[stem])                                      # a stem already filed there is read once
    with mock.patch.object(FS, "BESIDE", 0.0):                                  # the control: looking only under the mark's own edge
        assert FS.stem_beside(_ink(name, "raw"), tuple(d["box"]), d["space"]) != stem


# --- ADJUDICATE, INFER ----------------------------------------------------------------------------------------------------------------------------------


def _run(on, boxes, hooks="none", lo=1, hi=2):
    """A black head on its own down stem; `boxes`: the class names of the flag boxes at its tip; `hooks`: the ink's count, None = seen and not counted."""
    log = Log()
    _staff_space(log)
    g = _note(log, 0, "noteheadBlack", x=X, ink=True)
    stem = _stem(log, x=X - 10, y=8, h=60)
    if hooks != "none":
        _stem_tip_ink(log, stem_row_id=stem.id, end="bottom", found=hooks != 0, hooks=hooks, hooks_min=hooks if hooks is not None else lo,
                      hooks_max=hooks if hooks is not None else hi, why="counted" if hooks else "spacing")
    for i, cls in enumerate(boxes):
        _flag(log, gi=50 + i, cls=cls, x=X - 7, y=40)
    with mock.patch.dict(os.environ, {FS.FLAG_STROKES_ENV: "1" if on else "0"}):
        adjudicate.run(log)
        v = log.verdict(Q.DURATION, g)
        infer.run(log, evaluate.Report([], [], []))
        return v, log.verdict(Q.DURATION, g)


@pytest.mark.parametrize("hooks", [1, 2, 3])
@pytest.mark.parametrize("boxes", [("flag8thDown",), ("flag16thDown",), ("flag32ndDown",), ("flag8thDown", "flag16thDown")])
def test_the_box_name_never_changes_the_count(hooks, boxes):
    v, _ = _run(True, boxes, hooks)
    assert v.outcome is Outcome.DECIDED and v.value["beam_levels"] == hooks and v.value["beats"] == 0.5 ** hooks


def test_the_control_unset_the_box_name_does_change_it():
    assert _run(False, ("flag8thDown",))[0].value["beam_levels"] == 1
    assert _run(False, ("flag16thDown",))[0].value["beam_levels"] == 2


@pytest.mark.parametrize("boxes", [("flag8thDown",), ("flag16thDown",), ("flag8thDown", "flag16thDown")])
def test_a_flag_seen_and_not_counted_is_written_blue_with_the_fewest_flags_and_never_a_quarter(boxes):
    for hooks, lo, hi in ((None, 1, 2), (None, 2, 3), (0, 1, 2), ("none", 1, 2)):          # 0 / no row: a box says look, and the ink counted nothing there
        v, w = _run(True, boxes, hooks, lo, hi)
        assert v.outcome is Outcome.NARROWED and v.reason == "flag_seen_not_counted"
        assert sorted(c.value["beam_levels"] for c in v.candidates) == list(range(lo, hi + 1))
        assert w.outcome is Outcome.DECIDED and infer.is_inferred(w) and w.decider == "infer:write_fewest_flags_seen" and w.value["beam_levels"] == lo


def test_of_two_stems_filed_on_one_head_only_the_end_that_runs_furthest_is_the_free_tip():
    """Litolff p9 0/0/13, a quarter chord (Sean's bar truth): one stem row runs through the two stacked heads and ends inside the lower one, where the head's
    own ink reads as a flag; the real stem goes on below and carries none."""
    def run(length):
        log = Log()
        _staff_space(log)
        g = _note(log, 0, "noteheadBlack", x=X, ink=True)
        real, false = _stem(log, x=X - 10, y=8, h=60), _stem(log, x=X - 9, y=8, h=length)
        _stem_tip_ink(log, stem_row_id=real.id, end="bottom", found=False, hooks=0, hooks_min=0, hooks_max=0, why="nothing_leaves_the_stem")
        _stem_tip_ink(log, stem_row_id=false.id, end="bottom", found=True, hooks=None, hooks_min=1, hooks_max=2, why="runs_into_other_ink")
        with mock.patch.dict(os.environ, {FS.FLAG_STROKES_ENV: "1"}):
            adjudicate.run(log)
        return log.verdict(Q.DURATION, g)
    v = run(25)
    assert v.outcome is Outcome.DECIDED and v.value["beam_levels"] == 0
    assert run(60).reason == "flag_seen_not_counted"             # the control: the same reading at the same free tip is a flag seen


def test_a_head_with_no_stem_filed_is_given_the_count_read_beside_its_own_flag_mark_and_no_other():
    from tools.omr.staged.adjudicators import rhythm
    row = lambda i, mark, hooks: types.SimpleNamespace(id="obs:%d" % i, value=hooks != 0, reader=R.READERS.CV_STEM_TIP,
                                                       detail=dict(stem_row_id="", flag_glyph=mark, end="bottom", hooks=hooks, hooks_min=hooks, hooks_max=hooks, why="counted"))
    rows = [row(1, "glyph/0/0/0/0/50", 1), row(2, "glyph/0/0/0/0/51", 2)]
    ev = types.SimpleNamespace(rows=lambda *a, **k: rows, refusals=lambda *a, **k: [])
    mark = lambda g: types.SimpleNamespace(subject=R.glyph(0, 0, 0, 0, g))
    got = [rhythm.flags_by_ink(ev, R.cell(0, 0, 0, 0), [], [], None, [mark(g)], (None, [])) for g in (50, 51, 52)]   # no page stem has a say
    assert [(g["counted"], g["why"]) for g in got] == [(1, "counted"), (2, "counted"), (None, "no_stem_row_to_count_at")]
    assert rhythm.flags_by_ink(ev, R.cell(0, 0, 0, 0), [], [], "down", [], (None, [])) is None      # no mark and no stem: nothing to say


def test_infer_leaves_a_length_narrowed_for_another_reason_alone():
    log = Log()
    g = R.glyph(0, 0, 0, 0, 0)
    q = {"beats": 1.0, "written": 1.0, "dots": 0, "beam_levels": 0}
    e = {"beats": 0.5, "written": 0.5, "dots": 0, "beam_levels": 1}
    from tools.omr.staged import inferences as I
    for reason, n in (("beams_ambiguous", 0), ("flag_seen_not_counted", 1)):
        v = types.SimpleNamespace(outcome=Outcome.NARROWED, reason=reason, subject=g, candidates=[R.Candidate(value=q, support=9.0), R.Candidate(value=e, support=1.0)])
        with mock.patch.object(consequences, "_standing", return_value=[v]):
            got = I.write_fewest_flags_seen(log, g.at(R.Kind.CELL))
        assert len(got) == n and all(p.value["beam_levels"] == 1 for p in got)             # never the value without a flag, whatever its support


def test_the_switch_is_on_unless_turned_off():
    for value, want in (("", True), ("0", False), ("off", False), ("false", False), ("no", False), ("maybe", True), ("1", True), ("TRUE", True)):
        with mock.patch.dict(os.environ, {FS.FLAG_STROKES_ENV: value}):
            assert FS.enabled() is want
