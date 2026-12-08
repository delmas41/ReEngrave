"""ROADMAP 2.378 stage 6b -- ONE READER OF RECORD PER MARK: `claim_order.Claimant.mark` / `.of_record`, `claim_order_marks` and the bench / readout lines.

PATH: STAGED test tooling; reading only. No settle change: the last test pins that nothing in the pipeline reads the new data.

CONTROLS THAT CAN FAIL (CLAUDE rule 7), on the bench's own saved settle dumps (`out/claim-order-bench/gap-sweep`, read-only; skipped where the machine has none):
  * the stage-6 design's section 2 reproduced: ONE mark read twice / TWO different marks, by page stroke, Brahms 16,863 / 5,243 (contested 30 / 484), Litolff 11,071 / 2,560
    (contested 6 / 530); a grouping that is wrong in one claimant breaks the number (checked below);
  * PLANTED: grouping `rest_box` with `mark_dot_box` makes the Litolff strokes only those two stand on (224 of the 239 contested) vanish from "different marks"; the 15 with a
    third mark on them stay; planting an UNRELATED pair moves none of them, so the control is able to fail.
"""
from __future__ import annotations

import os
import pathlib

import pytest

from tools.omr.staged import claim_order as CO
from tools.omr.staged import claim_order_bench as B
from tools.omr.staged import claim_order_marks as MK

ROOT = pathlib.Path(__file__).resolve().parents[3]
BENCH = os.environ.get("STAGE6_BENCH", MK.DEFAULT_BENCH)
needs_dumps = pytest.mark.skipif(not os.path.isdir(BENCH) or not MK.page_dirs(BENCH), reason="the bench's saved settle dumps are not on this machine")


# ── the data ──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────

def test_every_claimant_has_a_mark_and_the_table_names_no_stranger():
    assert all(c.mark for c in CO.CLAIM_ORDER)
    assert set(CO.MARKS) == set(CO.NAMES)
    assert [c.mark for c in CO.CLAIM_ORDER] == [CO.MARKS[n][0] for n in CO.NAMES]


def test_every_mark_has_a_reader_of_record_and_the_design_names_the_witnesses():
    by = {}
    for c in CO.CLAIM_ORDER:
        by.setdefault(c.mark, []).append(c)
    for mark, cs in by.items():
        if mark == "slur/tie or hairpin":           # the detector's one box that reads two marks: only ever a witness (of the slur readers or of the hairpin)
            assert not any(c.of_record for c in cs)
            continue
        assert any(c.of_record for c in cs), "the mark %r has no reader of record" % mark
    witnesses = {c.name for c in CO.CLAIM_ORDER if not c.of_record}
    # FINDINGS "Stage 6 design" section 3: the detector's boxes of the time signature, notehead, slur, dynamic and rest, and the per-staff key claim
    assert {"meter_box", "head_ledger", "arc_hairpin_box", "dynamic_text_box", "rest_box", "key_claim"} <= witnesses
    assert {"page_heads", "meter_object", "key_object", "word", "page_rests", "hairpin"} <= {c.name for c in CO.CLAIM_ORDER if c.of_record}


def test_one_mark_is_never_two_different_marks_merged():
    assert CO.same_mark("head_ledger", "page_heads") and CO.same_mark("page_heads", "head_ledger")
    assert CO.same_mark("accidental", "key_claim") and CO.same_mark("accidental", "key_object")
    assert CO.same_mark("arc_hairpin_box", "arc") and CO.same_mark("arc_hairpin_box", "hairpin")
    assert not CO.same_mark("arc", "hairpin")                              # the slur box reads both; a slur and a hairpin are two marks
    assert not CO.same_mark("rest_box", "mark_dot_box")                    # a rest and its dot: two marks (Litolff: 316 strokes, 239 contested)
    assert not CO.same_mark("accidental_ink", "key_claim")                 # the key rule is by name: only the detector's accidental box is the key's ink
    assert not CO.same_mark("barline", "meter_box") and not CO.same_mark("clef", "key_object")


def test_claim_order_list_prints_the_marks():
    txt = CO.render_list()
    assert "reads the mark notehead (a second reading: a witness)" in txt
    assert "reads the mark notehead (reader of record)" in txt
    assert txt.count("reads the mark") == len(CO.CLAIM_ORDER)


def _load_stage6_count():
    import importlib.util
    spec = importlib.util.spec_from_file_location("stage6_count", ROOT / "benchmarks" / "claim-order-2026-12" / "stage6_count.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def test_the_stage6_count_derives_its_grouping_from_the_one_table():
    from unittest import mock
    m = _load_stage6_count()
    assert all(m.MARK[n] == CO.mark_of(n) for n in CO.MARKS)
    assert m.MARK["head"] == "notehead" and m.MARK["dynamic"] == "letters" and m.MARK["rest"] == "rest"
    assert "head_ledger" in m.MARK
    # derived, not typed (the control that can fail): with the one table's answer changed, the counting module's grouping follows it
    with mock.patch.object(CO, "mark_of", lambda name, marks=None: "planted"):
        assert set(_load_stage6_count().MARK.values()) == {"planted"}


def test_nothing_in_the_pipeline_imports_the_counting_module():
    """No settle change (the lane's rule), half one: a fresh process that imports the files that decide and export has not loaded the counting module. (Half two, that the settle
    does not read the mark table or which claimant is of record, runs the real rows: `test_claim_order_settle_2_378`.)"""
    import subprocess
    import sys
    code = ("import sys; import tools.omr.staged.gather, tools.omr.staged.export, tools.omr.staged.stroke_owner, tools.omr.staged.page_ledger; "
            "print('tools.omr.staged.claim_order_marks' in sys.modules)")
    out = subprocess.run([sys.executable, "-c", code], cwd=str(ROOT), capture_output=True, text=True, timeout=300)
    assert out.returncode == 0, out.stderr[-500:]
    assert out.stdout.strip().splitlines()[-1] == "False"
    ctl = subprocess.run([sys.executable, "-c", "import sys; import tools.omr.staged.claim_order_marks; print('tools.omr.staged.claim_order_marks' in sys.modules)"],
                         cwd=str(ROOT), capture_output=True, text=True, timeout=300)
    assert ctl.stdout.strip().splitlines()[-1] == "True"                      # the control: the same question answers True where the module is imported


# ── the counting, on small dumps ──────────────────────────────────────────────────────────────────────────────────────────────────────────

def _entry(state, *claimants):
    return [state, "x", ["k"], "by", [], [{"key": "k%d" % i, "claimant": c} for i, c in enumerate(claimants)]]


def test_meetings_tell_a_reading_and_its_witness_from_two_marks():
    page = {"1": _entry("decided", "head_ledger", "page_heads"),
            "2": _entry("contested", "rest_box", "mark_dot_box"),
            "3": _entry("decided", "arc"),                                  # one claimant: nobody meets
            "4": _entry("refused_claims", "word", "dynamic_text_box"),
            "5": _entry("contested", "head_ledger", "page_heads", "rest_box")}   # a third mark among them: different
    m = MK.meetings(page)
    assert (m[MK.ONE]["strokes"], m[MK.ONE]["agree"], m[MK.ONE]["disagree"], m[MK.ONE]["refused"]) == (2, 1, 1, 1)
    assert (m[MK.TWO]["strokes"], m[MK.TWO]["contested"]) == (2, 2)
    p = MK.meetings(page, {"rest_box": "articulation/dot"})
    assert (p[MK.TWO]["strokes"], p[MK.TWO]["contested"]) == (1, 1) and p[MK.ONE]["contested"] == 1


def test_a_candidate_with_no_claimant_stands_as_its_family():
    e = ["decided", "head", ["k"], "by", [], [{"key": "k", "family": "head"}, {"key": "j", "claimant": "page_heads"}]]
    assert MK.kind_of(MK.claimants_of(e)) == MK.ONE


def test_owner_changes_split_between_one_marks_readings_and_two_marks():
    own = {"pairs": {"head_ledger -> page_heads": 4, "barline -> meter_box": 2, "contested -> barline": 1, "word (2 owners) -> word (1 owners)": 3}}
    c = MK.summarize_owner_changes(own)
    assert c == {MK.ONE: 7, MK.TWO: 2, "state": 1}


def test_the_bench_prints_both_lines_and_the_split_of_changed_owners():
    cmp_ = dict(base="default", other="barline first",
                written=dict(line="no change", changes=[]),
                ink_owner=dict(n=3, of=10, pairs={"head_ledger -> page_heads": 2, "barline -> meter_box": 1}, strokes=[],
                               by_marks={MK.ONE: 2, MK.TWO: 1, "state": 0}),
                judged=dict(scored=0, right_wrong=[], right_lost=[], wrong_right=[], unwritten_wrong=[], unwritten_right=[]),
                claims=dict(ran=False, why="test"),
                meetings=dict(base=MK.meetings({"1": _entry("decided", "head_ledger", "page_heads"), "2": _entry("contested", "barline", "meter_box")}),
                              other=MK.meetings({})))
    runs = [dict(label="default", names=list(CO.NAMES), seconds_wall=1.0), dict(label="barline first", names=list(CO.NAMES), seconds_wall=1.0)]
    txt = "\n".join(B.render("brahms", 8, runs, [cmp_]))
    assert "one mark read twice: 1 page strokes (contested 0" in txt
    assert "two different marks: 1 page strokes (contested 1" in txt
    assert "between two readings of ONE mark 2, between two DIFFERENT marks 1" in txt


def test_the_readout_can_tell_a_key_accidental_read_twice_from_two_marks():
    from tools.omr.staged import claim_readout as R
    assert R.label_reads_one_mark("accidental+key")
    assert not R.label_reads_one_mark("notehead+ledger_line")              # one claimant (the box) files both: never one mark here
    assert not R.label_reads_one_mark("notehead+rest") and not R.label_reads_one_mark("arc+hairpin")
    assert not R.label_reads_one_mark("accidental")


# ── the count of the design, from the saved dumps ──────────────────────────────────────────────────────────────────────────────────────────

@needs_dumps
def test_section_2_of_the_design_is_reproduced_from_the_saved_dumps():
    t = MK.count_dumps(BENCH)
    b, l = t["brahms"], t["litolff"]
    assert (b[MK.ONE]["strokes"], b[MK.TWO]["strokes"], b[MK.ONE]["contested"], b[MK.TWO]["contested"]) == (16863, 5243, 30, 484)
    assert (l[MK.ONE]["strokes"], l[MK.TWO]["strokes"], l[MK.ONE]["contested"], l[MK.TWO]["contested"]) == (11071, 2560, 6, 530)


@needs_dumps
def test_the_count_can_fail_a_wrong_grouping_changes_it():
    """A control that can fail: put the notehead's witness in its own mark and the one-mark number falls."""
    t = MK.count_dumps(BENCH, {"head_ledger": "NOT-A-NOTEHEAD"})
    assert t["brahms"][MK.ONE]["strokes"] < 16863 and t["brahms"][MK.TWO]["strokes"] > 5243


@needs_dumps
def test_planted_rest_with_dot_removes_litolffs_contested_strokes_from_different_marks():
    import json
    base = MK.count_dumps(BENCH)["litolff"]
    plant = MK.count_dumps(BENCH, {"rest_box": "articulation/dot"})["litolff"]
    both = contested_both = only_two = 0
    for plate, _p, path in MK.page_dirs(BENCH):
        if plate != "litolff":
            continue
        for e in json.load(open(path))["page_strokes"].values():
            cs = set(MK.claimants_of(e))
            if {"rest_box", "mark_dot_box"} <= cs:
                both += 1
                contested_both += e[0] == "contested"
                only_two += e[0] == "contested" and cs == {"rest_box", "mark_dot_box"}
    assert (both, contested_both) == (316, 239)                            # FINDINGS "Stage 6 design" section 3, row 26
    assert base[MK.TWO]["contested"] - plant[MK.TWO]["contested"] == only_two == 224
    assert plant[MK.TWO]["contested_by_pair"]["mark_dot_box|rest_box"] == 0
    assert base[MK.TWO]["contested_by_pair"]["mark_dot_box|rest_box"] == 224
    assert contested_both - only_two == 15                                 # a third mark stands on these: they stay different marks


@needs_dumps
def test_planting_an_unrelated_pair_removes_nothing_the_control_can_fail():
    base = MK.count_dumps(BENCH)["litolff"]
    plant = MK.count_dumps(BENCH, {"barline": "articulation/dot"})["litolff"]
    assert plant[MK.TWO]["contested_by_pair"]["mark_dot_box|rest_box"] == base[MK.TWO]["contested_by_pair"]["mark_dot_box|rest_box"] == 224
