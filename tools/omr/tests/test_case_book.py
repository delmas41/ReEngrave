"""ROADMAP 2.676 -- the case book, version 1 (`tools/omr/staged/case_book.py`). CLAUDE.md rule 2.7: a control counts only after it has been
seen to FAIL, and it is built from REAL judged cases -- the rows here are cut from the 2026-12-25 saved gathers (`fresh-1225`, tree 9cf6723b0):

  * `fixtures/case_book_2676_litolff_p1.json.gz`: full-size Litolff (imslp575951) page 1, the union of two cases' slices --
      Clarinets bar 18 (page 1, system 0, staff 2, cell 1): the sharp lost on the page to the barline's claim. ALONE the bar "reads" it
      (the admission control must FAIL on the bar alone) and with its proper slice it reproduces the page (it must PASS).
      Oboes bar 47 (page 1, system 1, staff 1, cell 13), his G5, a right hollow head: moving the field the decider reads (the half-note
      reader's own row) must change the written pitch and the comparison must catch it; moving a field nothing reads must come out as
      "no effect", never as a pass.
  * `fixtures/case_book_2676_brahms_p1.json.gz`: Brahms (imslp317803) page 1, Oboe bar 8 (system 0, staff 1, cell 0): without the page's
      other headers it writes D as D-flat -- admission must refuse that short slice and admit the proper one.

Each fixture keeps the whole-read expectation it was cut with (`expectation_tree`). If the tree has moved what the whole read writes for one
of these bars, the expectation is stale, not the tool wrong: re-cut it with
`python3 -m tools.omr.staged.case_book build` then `... fixture --case ID --out FILE` (the failure message says so).
"""
from __future__ import annotations

import gzip
import json
import os
import pathlib
from unittest import mock

import pytest

from tools.omr.staged import case_book as CB

FIX = pathlib.Path(__file__).resolve().parent / "fixtures"
LIT = FIX / "case_book_2676_litolff_p1.json.gz"
BRA = FIX / "case_book_2676_brahms_p1.json.gz"
CLARINETS_18 = "f013.p1.s0.st2.c1"
OBOES_47 = "f013.p1.s1.st1.c13"
OBOE_8 = "br014.p1.s0.st1.c0"


def _load(p: pathlib.Path) -> dict:
    with gzip.open(p, "rt") as fh:
        return json.load(fh)


_CACHE: dict = {}


#: the switches landing run 11 (2026-12-27) turned ON by default; the fixtures' expectations were cut with them OFF (unset then)
LANDED_RUN_11 = ("OMR_KEY_ON_INFERRED_PITCH", "OMR_REFUSED_HEAD_LEAVES_A_MARK", "OMR_FAR_CHORD_STEM_WALK", "OMR_REFUSAL_MEASURES_ONE_HEADS_INK",
                 "OMR_BAR_FILLS_WITH_EITHER", "OMR_ONE_FLAG_ONE_STROKE", "OMR_DOT_TAIL_IS_NOT_A_DOT", "OMR_SIGNED_SPELLING_FIRST",
                 "OMR_OTHER_STAFF_SIGN", "OMR_SIGN_TWO_READINGS", "OMR_FLAT_BOWL_TOO_TALL", "OMR_SHARP_UPRIGHTS_TOO_SHORT",
                 "OMR_CHORD_TWO_TIES_READ_AS_A_PAIR")
OFF_RUN_11 = {k: "0" for k in LANDED_RUN_11}


def _outcome(fx: dict, cid: str, level: str = "book", plant=None, env=None) -> dict:
    """The bar's outcome when its slice at `level` (cut from the fixture's real rows) is re-decided by the real stages (`env`: switches set
    for the decision, e.g. `OFF_RUN_11`)."""
    k = (fx["read"], cid, level, json.dumps(plant), json.dumps(env, sort_keys=True))
    if k not in _CACHE:
        key = tuple(fx["cases"][cid]["key"])
        sl, _info = CB.slice_rows(fx["record"], key, level)
        moved = None
        if plant:
            sl, moved = CB.plant(sl, *plant)
        with mock.patch.dict(os.environ, env or {}):
            j, xml, _ = CB.decide(sl)
        _CACHE[k] = (CB.bar_outcome(j, xml, key), moved)
    return _CACHE[k]


def _stale(fx: dict, cid: str, d) -> str:
    return ("the proper slice of %s no longer reproduces the expectation cut on tree %s (%d differences, first: %s). If the whole read's own "
            "bar moved on this tree, re-cut the fixture (`case_book build` + `case_book fixture`)." % (cid, fx["expectation_tree"][:10], len(d), d[:3]))


@pytest.fixture(scope="module")
def lit():
    return _load(LIT)


@pytest.fixture(scope="module")
def bra():
    return _load(BRA)


# ───────────── the admission control: FAILS on a bar alone, PASSES on the proper slice ─────────────

def test_clarinets_18_alone_tells_a_false_story(lit):
    exp = lit["cases"][CLARINETS_18]
    alone, _ = _outcome(lit, CLARINETS_18, "bar")
    d = CB.compare(exp["page_decided"], alone)
    assert d, "the bar alone must NOT reproduce the page (the sharp lost to the barline's claim is 'read' alone)"
    assert any("accidental" in x for x in d), d


def test_clarinets_18_proper_slice_reproduces_the_page(lit):
    """With landing run 11's switches OFF (the tree the expectation was cut on), the slice reproduces the page exactly."""
    exp = lit["cases"][CLARINETS_18]
    got, _ = _outcome(lit, CLARINETS_18, "book", env=OFF_RUN_11)
    d = CB.compare(exp["page_decided"], got)
    assert not d, _stale(lit, CLARINETS_18, d)
    assert got["header"] == exp["expected_header"]


def test_clarinets_18_with_the_landed_defaults_only_2669_rule_2_moves(lit):
    """Landing run 11: with the defaults as landed the bar moves only where 2.669 rule 2 (`OMR_OTHER_STAFF_SIGN`) borrows the bassoons'
    sign: his two C-sharp 4s (proof run 12-27: Clarinets bar 18 beats 0.5 and 1, wrong -> right, blue)."""
    exp = lit["cases"][CLARINETS_18]
    got, _ = _outcome(lit, CLARINETS_18, "book")
    d = CB.compare(exp["page_decided"], got)
    assert d, "the landed defaults must move this bar (2.669 rule 2 reads it)"
    for x in d:
        assert ("'C4'" in x and "'C14'" in x) or "choose_other_staff_sign" in x or "narrow_by_another_staffs_sign" in x, x


# ───────────── the planted fault: the field the decider reads changes the written pitch; a field nothing reads is "no effect" ─────────────

def _head_of(fx: dict, cid: str) -> str:
    w = fx["cases"][cid]["page_decided"]["written"]
    heads = sorted(rg for rg, v in w.items() if v[0] == "note")
    assert heads, "no written note in %s" % cid
    return heads[0]


def test_oboes_47_plant_on_the_half_note_reader_row_is_caught(lit):
    head = _head_of(lit, OBOES_47)
    base, _ = _outcome(lit, OBOES_47, "book")
    # one step UP (G5 -> A5): one step down would put the head a second from the E5 on its stem, which the reader leaves as it is
    # (`half_note_second_left_as_it_is`) -- the plant then changes nothing, rightly, and proves nothing
    moved, n = _outcome(lit, OBOES_47, "book", plant=(head, CB.HALF_NOTE_READER_ROW, -1))
    assert n == 1, "the plant must move exactly the half-note reader's row of %s" % head
    d = CB.compare(base, moved)
    assert any(x.startswith("written %s" % head) for x in d), "moving the field the decider reads must change the written note: %s" % d


def test_oboes_47_plant_on_a_field_nothing_reads_is_no_effect(lit):
    head = _head_of(lit, OBOES_47)
    base, _ = _outcome(lit, OBOES_47, "book")
    moved, n = _outcome(lit, OBOES_47, "book", plant=(head, "notehead_staff_position", 1))
    assert n == 1
    assert not [x for x in CB.compare(base, moved) if x.startswith("written")], \
        "the detector-box place of this head is read by nothing that writes it: the plant must change nothing written (NO EFFECT, not a pass)"


def test_oboes_47_proper_slice_reproduces_the_page(lit):
    exp = lit["cases"][OBOES_47]
    got, _ = _outcome(lit, OBOES_47, "book")
    d = CB.compare(exp["page_decided"], got)
    assert not d, _stale(lit, OBOES_47, d)


# ───────────── the Brahms key: a short slice writes D as D-flat; admission refuses it ─────────────

def test_brahms_oboe_8_short_slice_is_refused(bra):
    exp = bra["cases"][OBOE_8]
    short, _ = _outcome(bra, OBOE_8, "cross")
    d = CB.compare(exp["page_decided"], short)
    assert d, "without the page's other headers the bar must differ from the page"
    assert any(x.startswith("written") for x in d), d


def test_brahms_oboe_8_proper_slice_is_admitted(bra):
    exp = bra["cases"][OBOE_8]
    got, _ = _outcome(bra, OBOE_8, "book")
    d = CB.compare(exp["page_decided"], got)
    assert not d, _stale(bra, OBOE_8, d)
    assert got["header"] == exp["expected_header"]


# ───────────── an empty comparison must FAIL ─────────────

def test_empty_on_both_sides_fails():
    with pytest.raises(CB.EmptyComparison):
        CB.compare(dict(written={}, verdicts={}, header=[]), dict(written={}, verdicts={}, header=[]))
    with pytest.raises(CB.EmptyComparison):
        CB.three_numbers([dict(case="x", where="w", a=[], b=[], targets=[])])
    with pytest.raises(CB.EmptyComparison):
        CB.three_numbers([])


def test_one_side_empty_is_a_difference_not_a_failure():
    a = dict(written={"glyph/1/0/0/0/1": ["note", "G5", "half", False, "0"]}, verdicts={}, header=[])
    assert CB.compare(a, dict(written={}, verdicts={}, header=[]))


# ───────────── the three numbers ─────────────

def test_three_numbers_count_reads_changes_and_invents():
    it = lambda k, s, v, g: dict(kind=k, sub=s, verdict=v, got=g)
    rows = [dict(case="c1", where="Oboe bar 1", targets=["beat 0 C#5"],
                 a=[it("pitch", "beat 0 C#5", "wrong", "C5"), it("pitch", "beat 1 D5", "right", "D5"), it("pitch", "beat 2 E5", "unread", "")],
                 b=[it("pitch", "beat 0 C#5", "right", "C#5"), it("pitch", "beat 1 D5", "wrong", "D#5"), it("pitch", "beat 2 E5", "wrong", "F5"),
                    it("extra", "beat 3 G5", "wrong", "G5")])]
    n = CB.three_numbers(rows)
    assert (n["reads"], n["changes_right"], n["invents"]) == (1, 1, 2)
    assert n["lists"]["changes_right"] == ["c1 Oboe bar 1 beat 1 D5: right -> wrong (D#5)"]
    same = CB.three_numbers([dict(rows[0], b=rows[0]["a"])])
    assert (same["reads"], same["changes_right"], same["invents"], same["other_moved"]) == (0, 0, 0, 0)


# ───────────── the cause of the two drawers ─────────────

def test_cause_of_the_two_drawers():
    row = lambda **k: dict(dict(first_loss=True, kind="note", loss=None, stage="", reader=""), **k)
    assert CB.cause_of(row(loss="note one step off")) == "C01"
    assert CB.cause_of(row(loss="note two or more steps off")) == "C01"
    assert CB.cause_of(row(loss="note: accidental only", stage="EXPORT: decided, not written")) == "C02d"
    assert CB.cause_of(row(loss="note: accidental only", stage="ADJUDICATE: decided to another value", reader="apply_printed_accidental")) == "C02b"
    assert CB.cause_of(row(loss="note: accidental only", stage="ADJUDICATE: refused", reader="adjudicate_accidental_is_not_an_accidental")) == "C02c"
    assert CB.cause_of(row(loss="note: accidental only", stage="GATHER: never boxed", reader="detector + page_accidental_ink")) == "C02a"
    assert CB.cause_of(row(loss="rest or value")) is None
    assert CB.cause_of(row(loss="note one step off", first_loss=False)) is None
    assert CB.cause_of(row(loss="note one step off", kind="clef")) is None
    assert {CB.drawer_of(c) for c in CB.CAUSES} == set(CB.DRAWERS)


# ───────────── the slice levels and the plant are honest about what they hold ─────────────

def test_slice_levels_nest_and_close(lit):
    key = tuple(lit["cases"][CLARINETS_18]["key"])
    sizes = {}
    for lv in CB.LEVELS:
        sl, info = CB.slice_rows(lit["record"], key, lv)
        ids = {r["id"] for r in sl["observations"]} | {r["id"] for r in sl["abstentions"]}
        sizes[lv] = ids
        assert info["rows"] == len(ids)
    assert sizes["bar"] <= sizes["cross"] <= sizes["book"]
    from tools.omr.staged.review import rerun as RR
    with pytest.raises(RR.DanglingRowId):     # without the closure the rebuild cannot re-point every row a kept row names
        keep = CB.keeps(key, "bar")
        RR.rebuild_gather(CB.as_record([r for r in lit["record"]["observations"] + lit["record"]["abstentions"] if keep(r["subject"])]))


def test_a_plant_that_moves_no_row_says_so(lit):
    _rec, n = CB.plant(lit["record"], "glyph/9/9/9/9/9", CB.HALF_NOTE_READER_ROW, 1)
    assert n == 0


# ───────────── stale: a gather older than a landed GATHER reader is reported, and a fresh one is not ─────────────

def test_stale_fails_on_a_gather_older_than_a_landed_gather_reader(lit):
    """The fixture's gather commit (the 12-25 fresh gathers, 9cf6723b0) is older than landing run 10 (d3f5ec0df, which flipped
    GATHER readers ON): `stale_lines` must name it. HEAD itself has no GATHER commit after it: nothing is named."""
    import subprocess
    if subprocess.run(["git", "cat-file", "-t", lit["gather_commit"]], cwd=str(CB.ROOT), capture_output=True).returncode != 0:
        pytest.skip("the fixture's gather commit is not in this clone")
    st = CB.stale_lines(lit["gather_commit"])
    assert st, "a gather older than landed GATHER readers must be reported stale"
    assert any(l.startswith("d3f5ec0df") for l in st), st[:5]
    assert CB.stale_lines("HEAD") == []
    assert CB.stale_lines(None) and CB.stale_lines("0" * 40)[0].endswith("is not in this repository")


# ───────────── 2.676 extension: several bars side by side (--jobs), several arms in one run (--arm), the book's lock ─────────────
#
# The scheduler tests replace the CHILD (`run_child`) with a stand-in that answers after a random wait, so the workers finish in a
# scrambled order: what is tested is that `run` assembles the same summary whatever the number of workers and whatever finished first,
# that the unset arm is decided once, that each named arm gets its own block in the order given, and that the plant goes where it went
# before (every arm but the unset one). The real children are run by the controls (ROADMAP 2.676 extension, the lane's report).

import os
import random
import threading
import time as _time

_STAMPS = ("stamp", "seconds", "peak_rss_mb", "jobs", "wall_seconds")


def _fake_book(tmp_path, monkeypatch, n_cases=7):
    monkeypatch.setenv("CASE_BOOK_ROOT", str(tmp_path))
    bd = tmp_path / "fake"
    (bd / "slices").mkdir(parents=True)
    reads = {"rA": "Litolff", "rB": "Breitkopf"}
    man = dict(name="fake", tree="t", reads={}, cases=[], refused_at_build=[])
    for rd, pub in reads.items():
        man["reads"][rd] = dict(gathered=str(tmp_path / (rd + ".gathered.json")), plate="none", publisher=pub, pdf=str(tmp_path / "no-print-here"),
                                dpi=600.0, gather_commit=None, pages=[1])
        for i in range(n_cases):
            cid = "%s.p1.s0.st%d.c%d" % (rd, i % 3, i)
            man["cases"].append(dict(id=cid, read=rd, key=[1, 0, i % 3, i], publisher=pub, where="Staff %d bar %d" % (i % 3, i), role="wrong",
                                     drawers=["accidentals"], causes=[], targets=["beat 0 C#5"], plate="none",
                                     slice=dict(rows=100 + i, file="slices/%s.ids.json.gz" % cid), admission=dict(status="admitted")))
    (bd / "manifest.json").write_text(json.dumps(man))
    return bd, man


def _fake_child(calls):
    """A child that answers by the case and the arm's switches: OMR_FAKE=1 rights the C#5 of every even cell and loses the D5 of cell 3;
    a plant moves the written note. Waits a random moment first, so finishing order is scrambled."""
    lock = threading.Lock()

    def run_child(job, env=None, log=print):
        env = dict(env or {})
        _time.sleep(random.uniform(0, 0.03))
        with lock:
            calls.append((job["read"], tuple(c["id"] for c in job["cases"]), tuple(sorted(env.items())),
                          tuple(c["id"] for c in job["cases"] if c.get("plant"))))
        out = []
        for c in job["cases"]:
            cell = c["key"][3]
            on = env.get("OMR_FAKE") == "1"
            fix = on and cell % 2 == 0
            lose = on and cell == 3
            items = [dict(kind="pitch", sub="beat 0 C#5", verdict="right" if fix else "wrong", got="C#5" if fix else "C5", truth="C#5", flag=None),
                     dict(kind="pitch", sub="beat 1 D5", verdict="wrong" if lose else "right", got="Db5" if lose else "D5", truth="D5", flag=None)]
            pitch = ("C#5" if fix else "C5") if not c.get("plant") else "E5"
            rg = "glyph/1/0/%d/%d/1" % (c["key"][2], cell)
            out.append(dict(id=c["id"], slice={}, items=items, boxes={rg: [0, 0, 1, 1]},
                            outcome=dict(written={rg: ["note", pitch, "quarter", False, "0"]}, verdicts={}, header=[]), seconds=0.1, rss_mb=1))
        return dict(read=job["read"], cases=out, seconds=0.5, peak_rss_mb=100 + len(out))
    return run_child


def _strip(s):
    return {k: v for k, v in s.items() if k not in _STAMPS}


def test_jobs_give_the_same_summary_as_one_after_another(tmp_path, monkeypatch):
    bd, man = _fake_book(tmp_path, monkeypatch)
    calls = []
    monkeypatch.setattr(CB, "run_child", _fake_child(calls))
    monkeypatch.setattr(CB, "available_mb", lambda: 10 ** 6)
    cases = CB.choose(CB.load_manifest("fake"), ids=[c["id"] for c in man["cases"]])
    quiet = lambda *a: None
    serial = CB.run("fake", cases, {"OMR_FAKE": "1"}, log=quiet)
    assert "jobs" not in serial and "arms" not in serial, "with no new option the summary is today's"
    assert serial["by_publisher"]["Litolff"]["reads"] == 4 and serial["by_publisher"]["Litolff"]["changes_right"] == 1
    random.seed(1)
    for jobs in (2, 3, 4):
        par = CB.run("fake", cases, {"OMR_FAKE": "1"}, log=quiet, jobs=jobs)
        assert par["jobs"] == jobs
        assert _strip(par) == _strip(serial), "jobs=%d: the summary must not depend on the workers or on which finished first" % jobs
        on_disk = json.loads((bd / "runs" / par["stamp"] / "summary.json").read_text())
        assert _strip(on_disk) == json.loads(json.dumps(_strip(serial)))


def test_the_comparison_can_fail(tmp_path, monkeypatch):
    """The control above must be able to fail: a worker that answers one case differently is caught."""
    bd, man = _fake_book(tmp_path, monkeypatch)
    calls = []
    good = _fake_child(calls)
    monkeypatch.setattr(CB, "available_mb", lambda: 10 ** 6)
    cases = CB.choose(CB.load_manifest("fake"), ids=[c["id"] for c in man["cases"]])
    monkeypatch.setattr(CB, "run_child", good)
    serial = CB.run("fake", cases, {"OMR_FAKE": "1"}, log=lambda *a: None)

    def bad(job, env=None, log=print):
        r = good(job, env, log)
        if len(job["cases"]) and job["cases"][0]["id"].startswith("rB") and dict(env or {}).get("OMR_FAKE"):
            r["cases"][0]["items"][1]["verdict"] = "wrong"
        return r
    monkeypatch.setattr(CB, "run_child", bad)
    par = CB.run("fake", cases, {"OMR_FAKE": "1"}, log=lambda *a: None, jobs=3)
    assert _strip(par) != _strip(serial)


def test_several_arms_one_unset_one_block_each_in_order(tmp_path, monkeypatch):
    bd, man = _fake_book(tmp_path, monkeypatch, n_cases=4)
    calls = []
    monkeypatch.setattr(CB, "run_child", _fake_child(calls))
    monkeypatch.setattr(CB, "available_mb", lambda: 10 ** 6)
    cases = CB.choose(CB.load_manifest("fake"), ids=[c["id"] for c in man["cases"]])
    arms = CB.parse_arms(["fake:OMR_FAKE=1", "none:", "both:OMR_FAKE=1,OMR_OTHER=1"])
    assert arms == [("fake", {"OMR_FAKE": "1"}), ("none", {}), ("both", {"OMR_FAKE": "1", "OMR_OTHER": "1"})]
    for jobs in (None, 4):
        calls.clear()
        s = CB.run("fake", cases, {}, log=lambda *a: None, arms=arms, jobs=jobs)
        assert [b["arm"] for b in s["arms"]] == ["fake", "none", "both"]
        fake, none, both = s["arms"]
        assert fake["by_publisher"]["Litolff"]["reads"] == 2 and not fake["no_effect"]
        assert none["no_effect"] and none["all"]["reads"] == none["all"]["changes_right"] == none["all"]["other_moved"] == 0
        assert both["env"] == {"OMR_FAKE": "1", "OMR_OTHER": "1"}
        unset = [c for c in calls if c[2] == ()]
        # the unset arm decided ONCE per bar ("none" is a named arm of its own, decided again: the control that must say NO EFFECT)
        assert sorted(i for c in unset for i in c[1]) == sorted([c["id"] for c in cases] * 2)
        assert sum(len(c[1]) for c in calls) == len(cases) * 4


def test_the_plant_goes_into_every_arm_but_the_unset_one(tmp_path, monkeypatch):
    bd, man = _fake_book(tmp_path, monkeypatch, n_cases=3)
    calls = []
    monkeypatch.setattr(CB, "run_child", _fake_child(calls))
    monkeypatch.setattr(CB, "available_mb", lambda: 10 ** 6)
    cid = "rA.p1.s0.st1.c1"
    cases = CB.choose(CB.load_manifest("fake"), ids=[cid])
    ps = dict(subject="glyph/1/0/1/1/1", quantity="q", delta=1)
    s = CB.run("fake", cases, {}, ps, log=lambda *a: None, arms=CB.parse_arms(["a:OMR_A=1", "b:OMR_FAKE=1"]), jobs=2)
    assert all(not b["no_effect"] for b in s["arms"]), "the planted note moved in both named arms"
    planted = {c[2]: c[3] for c in calls}
    assert planted == {(): (), (("OMR_A", "1"),): (cid,), (("OMR_FAKE", "1"),): (cid,)}, planted
    # and the meaning of today's one-arm run is kept: the plant in the ON arm only
    calls.clear()
    one = CB.run("fake", cases, {}, ps, log=lambda *a: None)
    assert sorted(c[3] for c in calls) == [(), (cid,)] and not one["no_effect"]


def test_parse_arms_refuses_what_it_cannot_mean():
    for bad in (["nocolon"], ["a b:OMR_X=1"], ["a:PATH=1"], ["a:OMR_X"]):
        with pytest.raises(SystemExit):
            CB.parse_arms(bad)


def test_memory_guard_lowers_the_number_and_says_so():
    said = []
    assert CB.fit_jobs(8, 4000, "a test", log=said.append, avail=10000) == 1
    assert any("LOWERED to 1" in x for x in said), said
    said.clear()
    assert CB.fit_jobs(2, 1000, "a test", log=said.append, avail=10000) == 2
    assert not any("LOWERED" in x for x in said)
    assert CB.fit_jobs(3, 1000, "a test", log=said.append, avail=-1) == 3


def test_memory_guard_reads_the_books_own_peaks(tmp_path, monkeypatch):
    bd, man = _fake_book(tmp_path, monkeypatch)
    assert CB.measured_job_mb(bd, man, ["rA"])[0] == CB.JOB_MB_DEFAULT
    (bd / "runs" / "20261226-000000").mkdir(parents=True)
    (bd / "runs" / "20261226-000000" / "summary.json").write_text(json.dumps(dict(peak_rss_mb={"unset/rA": 1500, "on/rB": 3500})))
    assert CB.measured_job_mb(bd, man, ["rA"])[0] == 1500
    assert CB.measured_job_mb(bd, man, ["rA", "rB"])[0] == 3500


def test_two_runs_in_one_second_never_share_a_folder(tmp_path):
    a, pa = CB.new_run_dir(tmp_path)
    b, pb = CB.new_run_dir(tmp_path)
    assert a != b and pa.is_dir() and pb.is_dir()
    assert a.endswith("-p%d" % os.getpid()) and sorted([a, b]) == [a, b]


def test_the_books_lock_stops_a_second_writer_and_reports_a_stale_one(tmp_path):
    with CB.book_lock(tmp_path, "admit"):
        with pytest.raises(CB.BookLocked) as e:
            with CB.book_lock(tmp_path, "build"):
                pass
        assert "RUNNING" in str(e.value) and str(os.getpid()) in str(e.value)
    assert not (tmp_path / CB.LOCK_NAME).exists(), "the owner releases its own lock"
    # a lock left by a process that is gone: reported with its owner and age, never removed
    import subprocess
    import sys
    dead = subprocess.run([sys.executable, "-c", "import os; print(os.getpid())"], capture_output=True, text=True).stdout.strip()
    (tmp_path / CB.LOCK_NAME).mkdir()
    (tmp_path / CB.LOCK_NAME / "owner.json").write_text(json.dumps(dict(pid=int(dead), what="admit", since=_time.time() - 3700, since_text="then")))
    with pytest.raises(CB.BookLocked) as e:
        with CB.book_lock(tmp_path, "admit"):
            pass
    assert "STALE" in str(e.value) and "NOT RUNNING" in str(e.value) and "1h01m" in str(e.value)
    assert (tmp_path / CB.LOCK_NAME / "owner.json").exists(), "a stale lock is never removed by the tool"


def test_admit_takes_the_lock(tmp_path, monkeypatch):
    bd, man = _fake_book(tmp_path, monkeypatch)
    with CB.book_lock(bd, "admit"):
        with pytest.raises(CB.BookLocked):
            CB.admit("fake", log=lambda *a: None)
    assert json.loads((bd / "manifest.json").read_text()) == man, "the manifest is untouched"


@pytest.mark.slow     # about 100 s (four real decides beside a busy machine): the fast tier keeps the stand-in tests above
def test_real_children_on_the_fixture_jobs_equal_serial_and_an_empty_arm_says_no_effect(tmp_path, monkeypatch):
    """The real children (`_child` op arm: slice re-decided, his items scored) on the Litolff fixture's Clarinets 18, made into a book of
    one case: one after another and with two workers, an arm with no switch against the unset arm. The two summaries are the same apart
    from stamps and times, and the empty arm reads 0 / 0 / 0, NO EFFECT. About a minute (two decides, then two at once)."""
    fx = _load(LIT)
    monkeypatch.setenv("CASE_BOOK_ROOT", str(tmp_path))
    bd = tmp_path / "fx"
    (bd / "slices").mkdir(parents=True)
    gathered = tmp_path / "f013.gathered.json"
    gathered.write_text(json.dumps({"record": fx["record"]}))
    exp = fx["cases"][CLARINETS_18]
    sl, info = CB.slice_rows(fx["record"], tuple(exp["key"]), "book")
    CB._wjson(bd / "slices" / (CLARINETS_18 + ".ids.json.gz"), sorted([r["id"] for r in sl["observations"] + sl["abstentions"]], key=CB._row_no))
    case = dict(id=CLARINETS_18, read=fx["read"], key=exp["key"], publisher="Litolff", where=exp["where"], role="wrong", drawers=["accidentals"],
                causes=[], targets=[], plate=fx["plate"], slice=dict(rows=info["rows"], file="slices/%s.ids.json.gz" % CLARINETS_18),
                admission=dict(status="admitted"))
    man = dict(name="fx", tree=fx["expectation_tree"], cases=[case], refused_at_build=[],
               reads={fx["read"]: dict(gathered=str(gathered), plate=fx["plate"], publisher="Litolff", pdf=str(tmp_path / "no-print-here"), dpi=600.0,
                                       gather_commit=None, pages=[exp["key"][0]])})
    (bd / "manifest.json").write_text(json.dumps(man))
    arms = CB.parse_arms(["none:"])
    quiet = lambda *a: None
    serial = CB.run("fx", [case], {}, log=quiet, arms=arms)
    par = CB.run("fx", [case], {}, log=quiet, arms=arms, jobs=2)
    assert _strip(par) == _strip(serial)
    blk = serial["arms"][0]
    assert blk["no_effect"] and blk["all"]["items_unset"] > 0
    assert (blk["all"]["reads"], blk["all"]["changes_right"], blk["all"]["invents"], blk["all"]["other_moved"]) == (0, 0, 0, 0)
