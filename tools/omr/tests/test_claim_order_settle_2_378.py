"""ROADMAP 2.378 stage 2 -- the stroke owner's settle TAKES ITS RANK FROM `claim_order.CLAIM_ORDER`, and the default rank is today's order exactly.

PATH: STAGED ADJUDICATE (`stroke_owner.own_strokes(rank=)`, `page_ledger.pool(rank=)`, `adjudicators/stroke_owner._settle_view` / `_page_ledger`).

THE CONTROLS RUN ON REAL ROWS (CLAUDE rule 7). `data/claim_order_settle_2378_inputs.json.gz` is the INPUT of the settle on two saved pages -- Brahms p8 (the page of
Sean's tile 17, lane 2.371 r2, "part of a barline") and Litolff p2, from the 20261127-night record -- cut by `benchmarks/claim-order-2026-12/stage2_make_fixture.py
inputs`: the strokes, the claims (box and register claims with the reader of their rows), the box vetoes, the cells' links to the page strokes. The golden file is what
origin/main's OWN settle said of them (`stage2_make_fixture.py golden` run on a `git archive` of origin/main ce15631ae): per stroke the state, family, owners and every
candidate in the order it was tried. Nothing here is a drawing of a case.

* identity: the default order gives exactly the golden, cell by cell and page stroke by page stroke;
* it can fail: the same run with two first-tier claimants swapped in the default list does not;
* tile 17: the real column (Brahms page stroke 4151) is CONTESTED by default (the detector's time-signature box of the neighbouring staff stands first by key string)
  and, with the barline listed above that box, is the barline's -- the only page stroke of the 34 cells that changes.
"""
from __future__ import annotations

import gzip
import importlib.util
import json
import os
import pathlib
import tempfile
from unittest import mock

import pytest

from tools.omr.staged import claim_order as CO
from tools.omr.staged import stroke_owner as SO


@pytest.fixture(autouse=True)
def _bracket_own_ink_off(monkeypatch):
    """ROADMAP 2.378 stage 6c went default ON 2026-12-06; this file pins the written-list (OFF) world its saved baseline was made under."""
    monkeypatch.setenv("OMR_BRACKET_OWN_INK", "0")
    monkeypatch.setenv("OMR_BARLINE_CLAIM_FIRST", "0")      # stage 6l went default ON 2026-12-06; the old order is pinned explicitly

HERE = pathlib.Path(__file__).resolve().parent
DATA = HERE / "data"
INPUTS = DATA / "claim_order_settle_2378_inputs.json.gz"
GOLDEN = DATA / "claim_order_settle_2378_golden.json.gz"
BENCH = HERE.parents[2] / "benchmarks" / "claim-order-2026-12"
TILE_17 = ("brahms:8", "4151")


def _load(path):
    with gzip.open(path, "rt") as fh:
        return json.loads(fh.read())


@pytest.fixture(scope="module")
def fx():
    spec = importlib.util.spec_from_file_location("stage2_make_fixture", BENCH / "stage2_make_fixture.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture(scope="module")
def inputs():
    return _load(INPUTS)


@pytest.fixture(scope="module")
def golden():
    return _load(GOLDEN)["settle"]


def _norm(x):
    return json.loads(json.dumps(x, sort_keys=True))


def _first_diff(a, b):
    for pg in sorted(a):
        for where in ("cells", "page"):
            xa, xb = a[pg][where], b[pg][where]
            for k in sorted(set(xa) | set(xb)):
                if xa.get(k) != xb.get(k):
                    return "%s %s %s" % (pg, where, k)
    return None


def _names_with(first_swapped_pair=None, move=None):
    n = list(CO.NAMES)
    if first_swapped_pair:
        i, j = n.index(first_swapped_pair[0]), n.index(first_swapped_pair[1])
        n[i], n[j] = n[j], n[i]
    return n


# ── the fixture is real and has something to decide ────────────────────────────────────────────────────────────────────

def test_the_fixture_is_the_two_saved_pages_and_holds_contested_ink(inputs, golden):
    assert [(p["plate"], p["page"]) for p in inputs["pages"]] == [("brahms", 8), ("litolff", 2)]
    assert "rebuild_gather" in inputs["source"] and "20261127-night" in inputs["source"]
    n_claims = n_contended = 0
    first_tier = {}
    rk = CO.ranking()
    for pg in inputs["pages"]:
        for k in pg["cells"]:
            who = {}
            fam = {f for t in k["tiers"] for f in t}
            for c in k["claims"]:
                if c["family"] in fam:
                    n_claims += 1
                    for o in c["covers"]:
                        who.setdefault(o, set()).add(CO.claimant_of(c["family"], c["key"], c["reader"]))
            n_contended += sum(1 for s in who.values() if len(s) >= 2)
            for s in who.values():
                tier0 = tuple(sorted(n for n in s if n in rk.rank and rk.rank[n] <= rk.last_area))
                if len(tier0) >= 2:
                    first_tier[tier0] = first_tier.get(tier0, 0) + 1
    assert n_claims > 500 and n_contended > 300, (n_claims, n_contended)         # the order has something to decide: strokes more than one claimant stands on
    # ... and the first tier, where the order lived only in the key string, is contended on these pages by claimants of ONE owner (the key claim and the key object
    # share the owner `key_signature`: told apart by the reader of their rows) and of different owners (the header column and the bracket)
    assert first_tier.get(("key_claim", "key_object"), 0) > 20 and first_tier.get(("bracket", "column"), 0) > 20, first_tier
    assert golden["brahms:8"]["page"][TILE_17[1]][0] == "contested"                 # origin/main's own verdict on Sean's tile 17 column


# ── identity: the default list orders the claims exactly as (tier, key) did ────────────────────────────────────────────

def test_the_default_rank_sorts_every_real_stroke_s_claims_as_tier_then_key_did(inputs):
    tiers = SO.TIERS
    rk = CO.ranking()
    checked = 0
    for pg in inputs["pages"]:
        for k in pg["cells"]:
            ktiers = tuple(tuple(t) for t in k["tiers"])
            fam = {f for t in ktiers for f in t}
            by_stroke = {}
            for c in k["claims"]:
                if c["family"] in fam:
                    for o in c["covers"]:
                        by_stroke.setdefault(o, []).append(c)
            for o, cs in by_stroke.items():
                old = sorted(cs, key=lambda c: CO.legacy_sort_key(ktiers, c["family"], c["key"], c["area"]))
                new = sorted(cs, key=lambda c: (rk.of(c["family"], c["key"], c["area"], CO.claimant_of(c["family"], c["key"], c["reader"])), c["key"]))
                assert [c["key"] for c in old] == [c["key"] for c in new], (k["cell"], o)
                checked += 1
    assert checked > 1000
    assert tiers == SO.TIERS


def test_the_default_order_reproduces_origin_main_on_the_real_rows(fx, inputs, golden):
    got = _norm(fx.settle(inputs))
    assert _first_diff(got, golden) is None, _first_diff(got, golden)
    assert got == golden


def test_the_settle_does_not_read_the_marks_or_which_claimant_is_of_record(fx, inputs, golden):
    """ROADMAP 2.378 stage 6b, 'no settle change', by behaviour: with every claimant's mark scrambled, every `of_record` flipped and the two mark functions made to raise, the settle
    of the real rows is still the golden. CONTROL: the patch is in force (the functions raise inside it, and a claimant's mark is the scrambled one)."""
    import dataclasses

    def boom(*a, **k):
        raise AssertionError("the settle read the mark table")
    scrambled = tuple(dataclasses.replace(c, mark="m%d" % i, of_record=not c.of_record) for i, c in enumerate(CO.CLAIM_ORDER))
    with mock.patch.object(CO, "CLAIM_ORDER", scrambled), mock.patch.object(CO, "mark_of", boom), mock.patch.object(CO, "same_mark", boom), \
            mock.patch.dict(CO._RANKINGS, clear=True):
        with pytest.raises(AssertionError):
            CO.mark_of("barline")
        assert CO.CLAIM_ORDER[0].mark == "m0"
        got = _norm(fx.settle(inputs))
    assert got == golden


def test_a_planted_swap_of_two_first_tier_claimants_changes_the_verdicts(fx, inputs, golden):
    swapped = tuple(CO.order_from_names(_names_with(("meter_box", "barline"))))
    with mock.patch.object(CO, "CLAIM_ORDER", swapped), mock.patch.dict(CO._RANKINGS, clear=True):
        got = _norm(fx.settle(inputs))
    assert got != golden                                                            # the identity test above can fail
    assert _first_diff(got, golden) is not None


def test_planting_any_other_first_tier_swap_is_not_silently_the_same_rank():
    base = CO.ranking()
    for a, b in (("barline", "arc"), ("word", "clef"), ("meter_object", "clef"), ("key_claim", "key_object")):
        r = CO.ranking(CO.order_from_names(_names_with((a, b))))
        assert (r.rank[a] < r.rank[b]) != (base.rank[a] < base.rank[b]), (a, b)


# ── tile 17 ────────────────────────────────────────────────────────────────────────────────────────────────────────────

def test_tile_17_the_detector_meter_box_beats_the_barline_by_default_and_the_barline_when_listed_first(fx, inputs, golden):
    d = golden["brahms:8"]["page"][TILE_17[1]]
    assert d[0] == "contested" and d[1] is None
    assert d[5][0]["key"].startswith("glyph/") and d[5][0]["family"] == "meter"        # the box of the neighbouring staff stands first, by key string
    assert any(c["family"] == "barline" and c["how"] == "area" for c in d[5])           # and the barline's claims are on the same stroke
    names = list(CO.NAMES)
    names.remove("barline")
    names.insert(names.index("meter_box"), "barline")
    assert json.loads((BENCH / "order_barline_above_meter_box.json").read_text()) == names
    got = _norm(fx.settle(inputs, order=names))
    w = got["brahms:8"]["page"][TILE_17[1]]
    assert w[0] == "decided" and w[1] == "barline" and w[3] == "area", w[:4]
    assert w[5][0]["family"] == "barline"
    changed = [(pg, k) for pg in golden for k in golden[pg]["page"] if got[pg]["page"][k][:4] != golden[pg]["page"][k][:4]]
    assert changed == [("brahms:8", TILE_17[1])], changed                               # the one stroke of the 34 + 12 cells, nothing else
    assert all(got[pg]["cells"] == golden[pg]["cells"] for pg in golden)                # each cell's own settle never saw both claimants


def test_tile_17_the_barline_first_rule_that_exists_gives_the_same_stroke_to_the_barline(fx, inputs):
    # `OMR_PAGE_CLAIM_TAKES_ITS_STROKES` (2.371 r2, OFF) puts the barline first in the page's pool; the order list now says the same without the flag
    pg = inputs["pages"][0]
    on = json.loads(json.dumps(inputs))
    on["pages"][0]["barline_first"] = True
    got = _norm(fx.settle(on))
    assert got["brahms:8"]["page"][TILE_17[1]][:2] == ["decided", "barline"]


# ── the bench's override: a function argument and one file ────────────────────────────────────────────────────────────

def test_an_order_naming_a_claimant_twice_dropping_or_inventing_one_is_refused():
    names = list(CO.NAMES)
    for bad in (names[:-1], names + ["barline"], names[:-1] + ["a_claimant_nobody_wrote"]):
        with pytest.raises(ValueError):
            CO.order_from_names(bad)
    assert [c.name for c in CO.order_from_names(names)] == names


def test_the_environment_file_is_the_default_when_unset_and_the_list_it_names_when_set():
    names = _names_with(("meter_box", "barline"))
    default = CO.ranking()
    assert default.names == CO.NAMES
    with tempfile.TemporaryDirectory() as td:
        f = pathlib.Path(td) / "order.json"
        f.write_text(json.dumps(names))
        with mock.patch.dict(os.environ, {CO.ENV_ORDER: str(f)}):
            r = CO.ranking()
            assert r.names == tuple(names) and r.rank["barline"] < r.rank["meter_box"]
            f.write_text(json.dumps({"order": list(CO.NAMES)}))                          # the file changed on disk: read again, not the stale one
            assert CO.ranking().names == CO.NAMES
        f.write_text(json.dumps(names[:-2]))
        with mock.patch.dict(os.environ, {CO.ENV_ORDER: str(f)}):
            with pytest.raises(ValueError):
                CO.ranking()
    with mock.patch.dict(os.environ, {CO.ENV_ORDER: ""}):
        assert CO.ranking().names == CO.NAMES
    assert CO.ENV_ORDER == "OMR_CLAIM_ORDER_FILE"


def test_the_ranking_of_an_order_is_grouped_where_the_settle_never_ordered_two_claimants():
    r = CO.ranking()
    assert r.rank["word"] == r.rank["bracket"]                                           # one reader files both, interleaved: today's key order between them
    assert r.rank["dynamic_text_box"] == r.rank["mark_dot_box"]                          # one tier's boxes are tried together
    assert r.rank["head_ledger"] == r.rank["page_heads"]
    assert len({r.rank[n] for n in ("meter_box", "barline", "arc", "hairpin", "meter_object", "clef", "column", "key_claim", "key_object", "clef_slot", "word",
                                    "tremolo", "accidental_ink")}) == 13                  # the first tier is ordered claimant by claimant
    assert r.rank["whole_rest"] > r.rank["accidental_ink"] and r.rank["rest_box"] > r.rank["accidental"] and r.rank["stem"] > r.rank["rest_box"]


def test_the_claimant_of_a_candidate_is_told_by_its_key_and_its_rows_reader():
    f = CO.claimant_of
    assert f("meter", "glyph/8/1/5/9/1") == "meter_box" and f("meter", "obs:000001") == "meter_object"
    assert f("clef", "obs:000001", "cv_claimed_register") == "clef" and f("clef", "obs:000002", "cv_clef_slot_claim") == "clef_slot"
    assert f("key_signature", "obs:000003", "cv_key_object") == "key_object" and f("key_signature", "obs:000004", "cv_key_signature_claim") == "key_claim"
    assert f("head", "page_head/obs:000005") == "page_heads" and f("head", "glyph/0/0/0/0/1") == "head_ledger" and f("ledger", "glyph/0/0/0/0/2") == "head_ledger"
    assert f("whole_rest", "found_whole_rest/obs:000006") == "whole_rest" and f("whole_rest", "obs:000007") == "whole_rest"      # a page rest's claim: the family's place
    assert f("arc_trace", "obs:000008") == "arc" and f("hairpin_trace", "obs:000009") == "hairpin" and f("beam", "beam_ink") is None
    assert f("dot", "glyph/0/0/0/0/3") == "mark_dot_box" and f("text", "glyph/0/0/0/0/4") == "dynamic_text_box"


# ── the check knows the settle is derived from the list ──────────────────────────────────────────────────────────────

def test_the_default_list_and_the_shipped_settle_are_green():
    assert CO.check() == []
    assert all(CO.settle_reads_rank().values())


def test_s_a_settle_that_stops_taking_the_rank_is_red(tmp_path):
    root = tmp_path / "staged"
    (root / "adjudicators").mkdir(parents=True)
    staged = pathlib.Path(CO.__file__).resolve().parent
    for rel in ("adjudicators/stroke_owner.py", "stroke_owner.py"):
        text = (staged / rel).read_text()
        if rel.startswith("adjudicators"):
            assert "rank=_rank(order)" in text
            text = text.replace("rank=_rank(order)", "tiers=view[\"tiers\"]", 1)          # the call that settles one cell no longer hands the rank down
        (root / rel).write_text(text)
    wired = CO.settle_reads_rank(root)
    assert wired["adjudicators/stroke_owner.py:_settle_view>own_strokes"] is False
    assert wired["adjudicators/stroke_owner.py:_page_ledger>pool"] is True
    bad = CO.check(settle_wiring=wired, derive_flags=False)
    assert any("s:wired:adjudicators/stroke_owner.py:_settle_view>own_strokes" in p for p in bad), bad


def test_s_a_list_that_ranks_the_tiers_the_other_way_is_red():
    n = _names_with(("whole_rest", "rest_box"))
    bad = CO.check(CO.order_from_names(n), derive_flags=False)
    assert any(" s:rank:order:" in p for p in bad), bad


def test_s_a_list_that_ranks_two_boxes_of_one_tier_apart_is_red():
    n = list(CO.NAMES)
    n.remove("page_heads")
    n.insert(n.index("accidental"), "page_heads")        # head_ledger ... accidental: the two tier-2 claimants no longer stand together
    bad = CO.check(CO.order_from_names(n), derive_flags=False)
    assert any(" s:rank:tie:" in p for p in bad), bad


def test_x_two_claimants_of_one_owner_must_each_have_their_own_row_reader():
    import dataclasses
    order = tuple(dataclasses.replace(c, row_reader="") if c.name == "clef_slot" else c for c in CO.CLAIM_ORDER)
    bad = CO.check(order, derive_flags=False)
    assert any("x:row_reader:clef" in p for p in bad), bad
    order = tuple(dataclasses.replace(c, row_reader="cv_no_such_reader") if c.name == "key_object" else c for c in CO.CLAIM_ORDER)
    assert any("x:row_reader:key_object" in p for p in CO.check(order)), CO.check(order)
