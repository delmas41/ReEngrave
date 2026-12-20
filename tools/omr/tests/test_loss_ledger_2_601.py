"""ROADMAP 2.601 -- the loss ledger over a cut-down REAL saved read (Litolff p2, Flutes and Oboes, bars 17-22; cut by
`benchmarks/loss-ledger-2601-2026-12/make_fixture.py` from the e05e3d7a6 baseline, with Sean's bars for those cells).

Each control can fail: the totals check is shown to catch a dropped or a moved row, a stage claim is shown to fall to
"cannot tell" when the verdict it rests on is taken out of the record, and a read with no record is never traced."""
import copy
import json
import pathlib

import pytest

from tools.omr.staged import loss_ledger as LL

D = pathlib.Path(__file__).parent / "data_loss_ledger_2_601"


@pytest.fixture(scope="module")
def truth():
    t = json.loads((D / "truth.json").read_text())
    return {("litolff", 2): t["bars"]}


def read(record=True):
    return LL.complete(LL.Read("litolff", [2], D / "fixture.musicxml", record=(D / "fixture.mini-record.json") if record else None,
                               source="fixture"))


@pytest.fixture(scope="module")
def led(truth):
    return LL.build([read()], truth=truth, log=lambda *a: None)


def row(led, where, sub, kind=None):
    hit = [x for x in led["rows"] if x["where"] == where and x["sub"] == sub and (kind is None or x["bt_kind"] == kind)]
    assert len(hit) == 1, (where, sub, hit)
    return hit[0]


def test_totals_agree_with_the_scorer(led, truth):
    assert LL.check_totals(led, LL.score_counts(led["reads"], truth=truth)) == []
    assert len(led["rows"]) == 23 and len(led["right"]) == 53


def test_totals_check_fails_on_a_dropped_or_moved_row(led, truth):
    counts = LL.score_counts(led["reads"], truth=truth)
    dropped = dict(led, rows=led["rows"][1:])
    assert LL.check_totals(dropped, counts)
    moved = dict(led, rows=led["rows"] + [dict(led["right"][0])], right=led["right"][1:])
    assert LL.check_totals(moved, counts)


def test_every_first_loss_has_a_stage_and_hangers_name_their_root(led):
    for x in led["rows"]:
        if x["first_loss"]:
            assert x["stage"] in LL.STAGES, x
        else:
            assert x["stage"] == LL.HANGS and x["root"] != x["key"]
    assert sum(1 for x in led["rows"] if x["first_loss"]) == 9      # r3: 17 before the later rows of a slid bar hung on its first wrong thing


def test_the_known_rows(led):
    # an eighth rest never read, so the bar's notes slid an eighth earlier (Flutes bar 18: r/8 D6+G6/8 D6+G6/8 D6+F6/8)
    assert row(led, "Flutes bar 18", "beat 0 rest")["stage"] == LL.NEVER
    # r3: those notes are not first losses; they hang on the bar's first wrong thing, the rest never read at its start
    g = [x for x in led["rows"] if x["where"] == "Flutes bar 18" and x["sub"] == "beat 1 G6"]
    assert len(g) == 1 and not g[0]["first_loss"] and g[0]["root"] == row(led, "Flutes bar 18", "beat 0 rest")["key"]
    assert all(not x["first_loss"] for x in led["rows"] if x["where"] == "Flutes bar 18" and x["sub"] == "beat 1.5 D6")
    # his B natural written B flat: the sign's own read is not saved -> cannot tell, naming the field
    b = row(led, "Oboes bar 21", "beat 0 B4", "pitch")
    assert b["stage"] == LL.CANNOT and "accidental" in b["missing"]
    # his quarter written a half: the stem's shared value (EVALUATE), the decider's own reason word
    v = row(led, "Oboes bar 21", "beat 0 G5", "value")
    assert (v["stage"], v["reader"], v["reason"]) == (LL.EVAL, "share_stem_value", "stem_value_follows")
    # a head written where his bar has none: kept by the head adjudicator
    e = row(led, "Oboes bar 21", "beat 0 F4", "extra")
    assert e["stage"] == LL.KEPT and e["reader"] == "adjudicate_notehead_is_not_a_notehead"


def test_a_claim_falls_to_cannot_tell_when_its_verdict_is_taken_out(truth, tmp_path):
    rec = json.loads((D / "fixture.mini-record.json").read_text())
    box = row(LL.build([read()], truth=truth, log=lambda *a: None), "Oboes bar 21", "beat 0 G5", "value")["evidence"]["box"]
    rec["verdicts"] = [v for v in rec["verdicts"] if not (v["subject"] == box and v["quantity"] == "duration")]
    for f in ("fixture.musicxml", "fixture.symbols.json", "fixture.extra.json"):
        (tmp_path / f).write_text((D / f).read_text())
    (tmp_path / "fixture.mini-record.json").write_text(json.dumps(rec))
    r = LL.complete(LL.Read("litolff", [2], tmp_path / "fixture.musicxml", record=tmp_path / "fixture.mini-record.json", source="cut"))
    v = row(LL.build([r], truth=truth, log=lambda *a: None), "Oboes bar 21", "beat 0 G5", "value")
    assert v["stage"] == LL.CANNOT


def test_a_read_with_no_record_is_never_traced(truth, tmp_path):
    (tmp_path / "only.musicxml").write_text((D / "fixture.musicxml").read_text())
    r = LL.complete(LL.Read("litolff", [2], tmp_path / "only.musicxml", source="no record"))
    assert r.record is None
    led = LL.build([r], truth=truth, log=lambda *a: None)
    firsts = [x for x in led["rows"] if x["first_loss"]]
    assert firsts and all(x["stage"] == LL.NO_RECORD for x in firsts)
    assert "NO RECORD" in LL.summary(led, [])


def test_an_explicit_read_wins_its_page(truth):
    a, b = read(), read()
    b.pages, b.source = None, "baseline"
    led = LL.build([b, a], truth=truth, log=lambda *a: None)
    assert {x["source"] for x in led["rows"]} == {"fixture"}
    assert [i["pages"] for i in led["reads"]] == [[2], []]


def test_host_pitch_spelling():
    assert LL.host_pitch("B-14") == "Bb4" and LL.host_pitch("F16") == "F#6" and LL.host_pitch("G6") == "G6"
