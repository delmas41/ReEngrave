"""ROADMAP 2.601 round 4 (Probe I) -- the ledger's hairpin and slash rows by the saved read's own verdicts, from REAL rows.

`data_loss_ledger_2_601_r4/brahms1` is cut (`benchmarks/loss-ledger-2601-2026-12/make_fixture_r4.py`) from a one-page proof read of Brahms p1 made with the
lean read that keeps `wedge_anchor` and `tremolo_binding`; `litolff3` is Litolff p3 from the shared baseline 6937ae882, which lacks both.

A hairpin of his is READ only where a wedge of his kind lies in HIS bar's x-range on his staff -- never because a wedge is read somewhere on the staff; its
stage then comes from the wedge's anchoring verdict; a saved read without the verdict says `cannot tell`, `missing: wedge_anchor`. A slash is no longer
"read" because `cv_stem_slash` filed a row. Each control can fail: before this round the Violin bar 12 row (no wedge of his kind in his bar) was named
"a wedge read on its staff" and the Litolff slash rows were named by `cv_stem_slash`."""
import json
import pathlib

import pytest

from tools.omr.staged import loss_ledger as LL

D = pathlib.Path(__file__).parent / "data_loss_ledger_2_601_r4"


def build(case, plate, page, record=None):
    d = D / case
    truth = {(plate, page): json.loads((d / "truth.json").read_text())["bars"]}
    r = LL.complete(LL.Read(plate, [page], d / "fixture.musicxml", record=record or d / "fixture.mini-record.json", source="fixture"))
    return LL.build([r], truth=truth, log=lambda *a: None), truth


def row(led, where, sub):
    hit = [x for x in led["rows"] if x["where"] == where and x["sub"] == sub and x["first_loss"]]
    assert len(hit) == 1, (where, sub, [(x["where"], x["sub"]) for x in led["rows"]])
    return hit[0]


@pytest.fixture(scope="module")
def brahms():
    return build("brahms1", "brahms", 1)


def without(tmp_path, case, drop):
    m = json.loads((D / case / "fixture.mini-record.json").read_text())
    m["lean_reads"] = [v for v in m["lean_reads"] if not drop(v)]
    p = tmp_path / "fixture.mini-record.json"
    p.write_text(json.dumps(m))
    for ext in ("symbols.json", "extra.json"):         # the read's other files stand beside its record
        (tmp_path / ("fixture." + ext)).write_text((D / case / ("fixture." + ext)).read_text())
    return p


def test_totals_agree(brahms):
    led, truth = brahms
    assert LL.check_totals(led, LL.score_counts(led["reads"], truth=truth)) == []


def test_a_wedge_read_in_his_bar_takes_its_stage_from_the_anchoring(brahms):
    led, _ = brahms
    for where, sub in (("Cello bar 8", "hairpin-cresc #0"), ("Flute bar 12", "hairpin-dim #1")):
        x = row(led, where, sub)
        assert (x["stage"], x["reader"]) == (LL.NOT_WRITTEN, "export") and "bound_page_wide" in x["reason"] and not x["missing"], (where, x)
    x = row(led, "Bassoon bar 11", "hairpin-cresc #1")      # his bar holds two crescendos; the file holds one; the second wedge read did not anchor
    assert x["stage"] == LL.OPEN and x["reason"].endswith("tip_unbound")
    x = row(led, "Bassoon bar 12", "hairpin-dim #1")
    assert (x["stage"], x["reader"]) == (LL.OPEN, "adjudicate_wedge_anchor") and x["reason"].endswith("tip_unbound")
    x = row(led, "Violin bar 15", "hairpin-cresc #1")
    assert x["stage"] == LL.OPEN and x["reason"].endswith("inside_a_word")


def test_no_wedge_of_his_kind_in_his_bar_is_never_boxed(brahms):
    led, _ = brahms
    for where, sub in (("Violin bar 12", "hairpin-cresc #0"), ("Viola bar 15", "hairpin-dim #0")):
        x = row(led, where, sub)
        assert x["stage"] == LL.NEVER and x["reader"] == "cv_hairpins" and "in his bar" in x["reason"] and not x["missing"], (where, x)


def test_a_read_without_the_anchoring_verdict_cannot_tell(brahms, tmp_path):
    old, truth = build("brahms1", "brahms", 1, without(tmp_path, "brahms1", lambda v: v["quantity"] == "wedge_anchor"))
    assert LL.check_totals(old, LL.score_counts(old["reads"], truth=truth)) == []
    for where, sub in (("Cello bar 8", "hairpin-cresc #0"), ("Bassoon bar 12", "hairpin-dim #1"), ("Violin bar 15", "hairpin-cresc #1")):
        x = row(old, where, sub)
        assert (x["stage"], x["missing"]) == (LL.CANNOT, ["wedge_anchor"]), (where, x)
    assert row(old, "Violin bar 12", "hairpin-cresc #0")["stage"] == LL.NEVER       # what no verdict could change


# NOTE: the branch of `slash_loss` that READS `detail["stems"]` is UNTESTED: the one-page proof was made before `LEAN_DETAIL_WHOLE` kept the list, so no real row holds it.
def test_slash_with_a_binding_verdict_whose_stems_were_not_kept_cannot_tell(brahms):
    led, _ = brahms
    x = row(led, "Timpani bar 21", "beat 0 G2")
    assert (x["stage"], x["missing"]) == (LL.CANNOT, ["tremolo_binding"]) and "too long" in x["reason"]


def test_slash_cv_stem_slash_is_no_proof_of_a_read():
    """Litolff p3 from the baseline (no tremolo_binding): the rows used to be named by `cv_stem_slash`."""
    led, truth = build("litolff3", "litolff", 3)
    assert LL.check_totals(led, LL.score_counts(led["reads"], truth=truth)) == []
    firsts = [x for x in led["rows"] if x["bt_kind"] == "slash" and x["first_loss"]]
    assert firsts and all((x["stage"], x["missing"]) == (LL.CANNOT, ["tremolo_binding"]) and x["reader"] != "cv_stem_slash" for x in firsts)


def test_lean_reads_keeps_the_binders_stem_list_whole():
    from tools.omr.staged import lane_report as LR
    rec = {"verdicts": [{"quantity": "tremolo_binding", "subject": "page/1", "detail": {"stems": [{"status": "bound", "heads": ["x" * 60] * 12}], "other": "y" * 500}}]}
    d = LR.lean_reads(rec, [1])[0]["detail"]
    assert "stems" in d and d["_dropped"] == ["other"]
