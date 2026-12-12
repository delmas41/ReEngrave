"""ROADMAP 2.378 stage 3 -- the bench (`claim_order_bench.py`): replay one saved page under two claim orders and say what changed, by place.

PATH: STAGED ADJUDICATE -> EXPORT tooling; reading only.

THE CONTROLS THAT CAN FAIL (CLAUDE rule 7), on REAL files:
  `data/claim_order_bench_2378_brahms_p8_{default,barline_first}.{musicxml,boxes}.gz` are the files the bench's own replay wrote for Brahms page 8 (from the
  20261127-night slice) under the default order and under `order_barline_above_meter_box.json`; the settle's inputs are stage 2's real-rows fixture.
  * the same order twice reports ZERO changes, and a planted difference in one of the two files IS reported (so "zero" can fail);
  * stage 2's swap reproduces the known result: page stroke 4151 changes owner (contested -> barline) and EXACTLY ONE written mark changes -- the quarter rest
    `glyph/8/1/5/9/3` is no longer written;
  * the diff is by place: the same music under other glyph ids reports zero, and the same music moved to another staff does not;
  * an order naming an unknown claimant is refused in plain words, before anything runs.
Anything that needs the saved slices (a replay of a page) is NOT here: it is `benchmarks/claim-order-2026-12/stage3_controls.py`, run by hand (a replay is ~40 s).
"""
from __future__ import annotations

import gzip
import importlib.util
import json
import os
import pathlib
import re

import pytest

from tools.omr.staged import claim_order as CO
from tools.omr.staged import claim_order_bench as B
from tools.omr.staged.adjudicators import ink_consult as IC


@pytest.fixture(autouse=True)
def _bracket_own_ink_off(monkeypatch):
    """ROADMAP 2.378 stage 6c went default ON 2026-12-06; this file pins the written-list (OFF) world its saved baseline was made under."""
    monkeypatch.setenv("OMR_BRACKET_OWN_INK", "0")
    monkeypatch.setenv("OMR_BARLINE_CLAIM_FIRST", "0")      # stage 6l went default ON 2026-12-06; the old order is pinned explicitly

HERE = pathlib.Path(__file__).resolve().parent
DATA = HERE / "data"
BENCH = HERE.parents[2] / "benchmarks" / "claim-order-2026-12"
REST = "glyph/8/1/5/9/3"
UNIT = 32.0                      # Brahms (Breitkopf): the staff space in page pixels, `lane_report.PLATES`


def _gz(name):
    with gzip.open(DATA / name, "rt") as fh:
        return fh.read()


@pytest.fixture(scope="module")
def default_file():
    return _gz("claim_order_bench_2378_brahms_p8_default.musicxml.gz"), json.loads(_gz("claim_order_bench_2378_brahms_p8_default.boxes.json.gz"))


@pytest.fixture(scope="module")
def barline_first_file():
    return _gz("claim_order_bench_2378_brahms_p8_barline_first.musicxml.gz"), json.loads(_gz("claim_order_bench_2378_brahms_p8_barline_first.boxes.json.gz"))


# ── an order that is moved, and an order that is refused ───────────────────────────────────────────────────────────────────────────────

def test_move_makes_stage_2s_bench_order_from_the_default_in_one_line():
    names = B.move(CO.NAMES, "barline", before="meter_box")
    assert names == json.loads((BENCH / "order_barline_above_meter_box.json").read_text())
    # 2.433 S1: the staff line's own claim stands first in the order (OFF; the settle does not read it)
    assert B.move(CO.NAMES, "hairpin", before="arc")[:5] == ["staff_line", "meter_box", "barline", "hairpin", "arc"]
    after = B.move(CO.NAMES, "meter_box", after="barline")
    assert after[:3] == ["staff_line", "barline", "meter_box"] and sorted(after) == sorted(CO.NAMES)
    with pytest.raises(B.BenchError):
        B.move(CO.NAMES, "barline")                                   # neither --before nor --after
    with pytest.raises(B.BenchError):
        B.move(CO.NAMES, "barline", before="barline")


def test_an_order_naming_an_unknown_claimant_is_refused_in_plain_words(tmp_path, capsys):
    bad = list(CO.NAMES)
    bad[3] = "a_claimant_nobody_wrote"
    with pytest.raises(B.BenchError) as e:
        B.check_names(bad, "order file x.json")
    msg = str(e.value)
    assert "'a_claimant_nobody_wrote'" in msg and "not a claimant" in msg and "barline" in msg and "Traceback" not in msg
    f = tmp_path / "bad.json"
    f.write_text(json.dumps(bad))
    assert B.main(["brahms", "8", "--order", str(f)]) == 2                    # refused by the command, before any replay (the run would take ~40 s and a process)
    assert "bench refused" in capsys.readouterr().err
    assert B.main(["brahms", "8", "--move", "no_such_claimant", "--before", "barline"]) == 2
    for short in (list(CO.NAMES)[:-1], list(CO.NAMES) + ["barline"]):
        with pytest.raises(B.BenchError):
            B.check_names(short, "order")
    assert B.main(["brahms", "8", "--order", "default"]) == 2                 # one order, the default: nothing to compare


def test_a_bench_run_names_every_order_and_the_first_is_the_one_the_rest_are_compared_with():
    orders = B.build_orders([], [("barline", "before", "meter_box")])
    assert [n for n, _ in orders][0] == "default" and orders[0][1] == list(CO.NAMES)
    assert orders[1][1] == B.move(CO.NAMES, "barline", before="meter_box")
    assert B.describe(orders[1][1]).startswith("barline now stands just after staff_line, before meter_box") and B.describe(CO.NAMES) == "the default"


# ── what changed in the written file, by place ────────────────────────────────────────────────────────────────────────────────────────

def test_the_same_order_twice_reports_zero_changes_and_a_planted_difference_is_reported(default_file):
    xml, boxes = default_file
    same = B.written_changes(xml, boxes, xml, boxes, UNIT)
    assert same["n_changes"] == 0 and same["counts"] == {} and same["paired"] > 100 and "NOTHING CHANGED" in same["line"]
    # the control can fail: one real written quarter note, written as an eighth in one of the two files
    i = xml.index("<type>quarter</type>")
    planted = xml[:i] + "<type>eighth</type>" + xml[i + len("<type>quarter</type>"):]
    d = B.written_changes(xml, boxes, planted, boxes, UNIT)
    assert d["n_changes"] >= 1 and any(c["kind"] == "value" and c["side"] == "changed" for c in d["changes"]), d["line"]
    # and a note dropped from one file
    j = xml.index("<note ")
    k = xml.index("</note>", j) + len("</note>")
    d2 = B.written_changes(xml, boxes, xml[:j] + xml[k:], boxes, UNIT)
    assert d2["n_changes"] >= 1 and any(c["side"] == "lost" for c in d2["changes"]), d2["line"]


def test_the_diff_is_by_place_two_files_identical_but_for_glyph_ids_report_zero(default_file):
    xml, boxes = default_file
    renumber = lambda m: "glyph/%s/%s/%s/%s/%d" % (m.group(1), m.group(2), m.group(3), m.group(4), int(m.group(5)) + 100000)   # noqa: E731
    pat = re.compile(r"glyph/(\d+)/(\d+)/(\d+)/(\d+)/(\d+)")
    xml2 = pat.sub(renumber, xml)
    boxes2 = {pat.sub(renumber, k): v for k, v in boxes.items()}
    assert xml2 != xml and set(boxes2) != set(boxes)
    d = B.written_changes(xml, boxes, xml2, boxes2, UNIT)
    assert d["n_changes"] == 0, d["line"]
    # ... and it is the PLACE that counts: the same rest written at another place (another staff of the system, 500 px lower on the page) is a change
    moved = dict(boxes[REST], box=[boxes[REST]["box"][0], boxes[REST]["box"][1] + 500, boxes[REST]["box"][2], boxes[REST]["box"][3] + 500])
    d3 = B.written_changes(xml, boxes, xml.replace(REST, "glyph/8/1/6/9/3"), {**boxes, "glyph/8/1/6/9/3": moved}, UNIT)
    assert d3["n_changes"] >= 1, d3["line"]


def test_stage_2s_swap_changes_exactly_one_written_mark_the_quarter_rest(default_file, barline_first_file):
    d = B.written_changes(*default_file, *barline_first_file, UNIT)
    assert d["n_changes"] == 1, d["line"]
    c = d["changes"][0]
    assert (c["kind"], c["side"], c["value"], c["rg"]) == ("rest", "lost", "quarter", REST)
    assert c["place"] == "page 8, system 1, staff 5, bar 9"
    assert d["counts"] == {"rest": {"gained": 0, "lost": 1, "changed": 0}}
    back = B.written_changes(*barline_first_file, *default_file, UNIT)         # and the other way round it is gained
    assert [(c["kind"], c["side"], c["rg"]) for c in back["changes"]] == [("rest", "gained", REST)]


# ── what changed owner, from the settle ───────────────────────────────────────────────────────────────────────────────────────────────

@pytest.fixture(scope="module")
def settles():
    os.environ["OMR_BRACKET_OWN_INK"] = "0"          # the written-list (OFF) world the saved inputs were made under; restored below
    os.environ["OMR_BARLINE_CLAIM_FIRST"] = "0"
    spec = importlib.util.spec_from_file_location("stage2_make_fixture", BENCH / "stage2_make_fixture.py")
    fx = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(fx)
    with gzip.open(DATA / "claim_order_settle_2378_inputs.json.gz", "rt") as fh:
        inputs = json.loads(fh.read())
    default = json.loads(json.dumps(fx.settle(inputs)))
    swapped = json.loads(json.dumps(fx.settle(inputs, order=B.move(CO.NAMES, "barline", before="meter_box"))))
    os.environ.pop("OMR_BRACKET_OWN_INK", None)
    os.environ.pop("OMR_BARLINE_CLAIM_FIRST", None)
    return default, swapped


def test_stage_2s_swap_gives_page_stroke_4151_to_the_barline_and_nothing_else(settles):
    default, swapped = settles
    one = B.owner_changes(default["brahms:8"]["page"], swapped["brahms:8"]["page"])
    assert one["n"] == 1 and one["strokes"][0]["stroke"] == "4151", one
    assert one["pairs"] == {"contested -> barline": 1}
    same = B.owner_changes(default["brahms:8"]["page"], default["brahms:8"]["page"])      # the control can fail: the same order twice
    assert same["n"] == 0 and same["pairs"] == {}
    other = B.owner_changes(default["litolff:2"]["page"], swapped["litolff:2"]["page"])
    assert other["n"] == 0                                                                  # the swap touches no stroke of the other page


# ── Sean's claim tiles: what counts as right -> wrong ─────────────────────────────────────────────────────────────────────────────────

def test_claim_moves_counts_agrees_to_contradicts_as_right_to_wrong_and_cannot_tell_as_nothing():
    base = [dict(id="a", verdict="agrees"), dict(id="b", verdict="agrees"), dict(id="c", verdict="unclaimed"), dict(id="d", verdict="cannot_tell"),
            dict(id="e", verdict="agrees")]
    other = [dict(id="a", verdict="contradicts"), dict(id="b", verdict="unclaimed"), dict(id="c", verdict="agrees"), dict(id="d", verdict="cannot_tell"),
             dict(id="e", verdict="agrees")]
    m = B.claim_moves(base, other)
    assert [r["id"] for r in m["right_wrong"]] == ["a"] and [r["id"] for r in m["right_lost"]] == ["b"] and [r["id"] for r in m["wrong_right"]] == ["c"]
    assert m["scored"] == 4                                                                  # the cannot-tell pair is not scored: never agreement
    assert B.claim_moves(base, base)["right_wrong"] == []


# ── the one consult that read `TIERS` follows the order (plumbing: the measure is pure) ───────────────────────────────────────────────

def _stroke(ordinal, owner_family, owner_key):
    return (ordinal, 1.0, 100.0, "decided", owner_family, (owner_key,))


def test_the_consult_s_earlier_follows_the_order_and_keeps_the_tiers_by_default():
    from tools.omr.staged import stroke_owner as SO
    boxes = [("glyph/dyn", "dynamic", [_stroke(1, "head", "glyph/head")])]          # a dynamic box standing on ink the owner gave to a head
    held = IC.held_by_earlier(boxes, SO.TIERS)
    assert "glyph/dyn" in held and held["glyph/dyn"]["by"] == "head"                # default: the head's tier is earlier than the dynamic's
    # the default order's family ranks say the same without the tiers ...
    fr = CO.ranking().family_rank()
    assert IC.held_by_earlier(boxes, SO.TIERS, order_rank=fr).keys() == held.keys()
    for a, b in (("whole_rest", "head"), ("head", "accidental"), ("accidental", "arc"), ("arc", "dynamic"), ("dynamic", "rest")):
        assert fr[0][a] < fr[0][b], (a, b)
    # ... and an order that lists the dynamic box before the head no longer holds it: the consult follows the order (it could not before stage 3)
    moved = CO.ranking(CO.order_from_names(B.move(CO.NAMES, "dynamic_text_box", before="head_ledger")))
    assert not moved.is_default and CO.ranking().is_default
    assert IC.held_by_earlier(boxes, SO.TIERS, order_rank=moved.family_rank()) == {}
