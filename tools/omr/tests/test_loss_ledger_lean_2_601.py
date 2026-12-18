"""ROADMAP 2.601 round 2 -- the loss ledger over a cut-down REAL saved read made the new way (its mini-record keeps `lean_reads`):
Litolff p6, Oboe / Clarinet / Bassoon, bars 149-153, cut by `benchmarks/loss-ledger-2601-2026-12/make_fixture_lean.py` from the
one-page proof read, with Sean's bars for those cells.

The lost accidentals split as 2.599's groups do (a sign box never placed / a sign box whose owner was left open / no sign read / the
sign's place boxed as a head). Each control can fail: the same file without `lean_reads` falls back to "cannot tell" naming the
missing field, and taking out the one verdict a row rests on moves that row."""
import json
import pathlib

import pytest

from tools.omr.staged import loss_ledger as LL

D = pathlib.Path(__file__).parent / "data_loss_ledger_2_601_lean"
ACC = "written %s for his %s (the accidental only)"


@pytest.fixture(scope="module")
def truth():
    return {("litolff", 6): json.loads((D / "truth.json").read_text())["bars"]}


def build(truth, record):
    r = LL.complete(LL.Read("litolff", [6], D / "fixture.musicxml", record=record, source="fixture"))
    return LL.build([r], truth=truth, log=lambda *a: None)


def row(led, where, sub):
    hit = [x for x in led["rows"] if x["where"] == where and x["sub"] == sub and x["first_loss"]]
    assert len(hit) == 1, (where, sub, hit)
    return hit[0]


@pytest.fixture(scope="module")
def led(truth):
    return build(truth, D / "fixture.mini-record.json")


def without(tmp_path, drop=None):
    """The fixture's mini-record without `lean_reads` (drop None), or without the lean rows `drop` names."""
    m = json.loads((D / "fixture.mini-record.json").read_text())
    if drop is None:
        del m["lean_reads"]
    else:
        m["lean_reads"] = [v for v in m["lean_reads"] if not drop(v)]
    p = tmp_path / "fixture.mini-record.json"
    p.write_text(json.dumps(m))
    for ext in ("symbols.json", "extra.json"):         # the read's other files stand beside its record
        (tmp_path / ("fixture." + ext)).write_text((D / ("fixture." + ext)).read_text())
    return p


def test_totals_agree_with_the_scorer(led, truth):
    assert LL.check_totals(led, LL.score_counts(led["reads"], truth=truth)) == []
    assert (len(led["rows"]), len(led["right"]), sum(1 for x in led["rows"] if x["first_loss"])) == (11, 67, 8)


def test_lost_accidentals_split_by_the_sign_reads(led):
    got = {(x["where"], x["sub"]): (x["stage"], x["reader"], x["reason"]) for x in led["rows"] if x["first_loss"] and x["bt_kind"] == "pitch"
           and x["how"].startswith("written") and "(the accidental only)" in x["how"]}
    assert got == {
        ("Oboe bar 153", "beat 1.5 A5"): (LL.BOXED_LATER, "detector", "sign box, its height never read"),
        ("Bassoon bar 149", "beat 0 B3"): (LL.OPEN, "adjudicate_accidental_owner", "sign box, owner left open: no_candidate"),
        ("Clarinet bar 153", "beat 1.5 B4"): (LL.NEVER, "detector + page_accidental_ink", "no sign read before the note"),
        ("Bassoon bar 153", "beat 0.5 F#3"): (LL.NEVER, "detector + page_accidental_ink", "no sign read before the note"),
        ("Bassoon bar 153", "beat 0 A3"): (LL.OTHER_KIND, "detector", "no sign read; its place boxed as a head (noteheadBlackOnLine)"),
    }
    assert all(not x["missing"] for x in led["rows"] if x["first_loss"])


def test_an_old_read_falls_back_to_cannot_tell(truth, tmp_path):
    old = build(truth, without(tmp_path))
    assert LL.check_totals(old, LL.score_counts(old["reads"], truth=truth)) == []
    x = row(old, "Clarinet bar 153", "beat 1.5 B4")
    assert (x["stage"], x["missing"]) == (LL.CANNOT, ["accidental"])
    assert row(old, "Bassoon bar 149", "beat 0 B3")["stage"] == LL.BOXED_LATER


def test_taking_out_the_owner_verdict_moves_its_row(truth, led, tmp_path):
    sign = row(led, "Bassoon bar 149", "beat 0 B3")["evidence"]["sign"]
    cut = build(truth, without(tmp_path, lambda v: v["subject"] == sign and v["quantity"] == "accidental_owner"))
    x = row(cut, "Bassoon bar 149", "beat 0 B3")
    assert (x["stage"], x["reason"]) == (LL.BOXED_LATER, "sign box read, no owner verdict")
