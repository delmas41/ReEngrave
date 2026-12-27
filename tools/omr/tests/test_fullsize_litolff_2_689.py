"""ROADMAP 2.689 -- the measuring tools read the FULL-SIZE Litolff scan (imslp575951); the pocket scan (imslp984073) is dropped.

Sean, 2026-12-26: "Did we regather the pocket size again today? I only want the larger version"; on the landing checks: "Drop it
entirely". Full-size pdf page N = pocket page N+1 (the same engraving). These tests hold, on committed data only:
  * lane_report's litolff plate names the full-size night, cells, unit and judged/truth names; a pocket slice, arm or baseline is
    REFUSED in plain words, never compared with a full-size reading (the control fails if the refusal is taken out);
  * the frozen sample's litolff pages are the pocket pages carried by place (P -> P-1), not re-drawn;
  * his pocket judged tiles carried by place keep where they came from; a stale carried file, a refused map or a place on a
    barline is caught, never guessed;
  * bar_truth / loss_ledger refuse the pocket plate by name.
"""
from __future__ import annotations

import copy
import json
import pathlib

import pytest

from tools.omr.staged import bar_truth as BT
from tools.omr.staged import judged as J
from tools.omr.staged import judged_claims as JC
from tools.omr.staged import lane_report as L
from tools.omr.staged import loss_ledger as LL
from tools.omr.staged import plate_map as PM


def _ident(ed):
    return {"quantity": "document_identity", "subject": "document", "detail": {"edition_path": "x/beethoven--%s" % ed}}


# ── lane_report ──

def test_the_litolff_plate_is_the_full_size_scan():
    p = L.PLATES["litolff"]
    assert p["edition"] == "imslp575951" and "imslp575951" in p["pdf"]
    assert p["truth_plate"] == "litolff-fullsize" == L.truth_plate("litolff") and L.judged_doc("litolff") == J.FULLSIZE_DOC
    assert 29.0 < p["unit"] < 32.0                                     # measured: median staff space 30.75 px (pocket 15.75)
    assert L.night_of("litolff", L.DEFAULT_TAG) == p["default_tag"] == "20261226-night"
    assert L.night_of("brahms", L.DEFAULT_TAG) == L.DEFAULT_TAG       # Brahms keeps its night
    assert L.night_of("litolff", "20270101-night") == "20270101-night"
    assert "litolff-fullsize" in L.record_path("litolff", L.DEFAULT_TAG).name
    assert L.slice_dir("litolff", L.DEFAULT_TAG).name == "litolff-fullsize"


def test_a_pocket_reading_is_refused_and_the_refusal_can_fail():
    L.check_edition("litolff", [_ident("imslp575951")], "x")            # its own scan passes
    L.check_edition("litolff", [], "x")                                 # no identity row: nothing to compare
    with pytest.raises(SystemExit, match="POCKET Litolff"):
        L.check_edition("litolff", [_ident("imslp984073")], "the slice")
    with pytest.raises(SystemExit, match="imslp317803"):
        L.check_edition("litolff", [_ident("imslp317803")], "the slice")
    # planted fault: a plate with no edition would let the pocket reading through -- the check names the scan it compares to
    saved = copy.deepcopy(L.PLATES["litolff"])
    try:
        L.PLATES["litolff"].pop("edition")
        L.check_edition("litolff", [_ident("imslp984073")], "x")        # passes silently: the refusal rests on the edition
    finally:
        L.PLATES["litolff"].clear()
        L.PLATES["litolff"].update(saved)


def test_an_old_baseline_of_the_pocket_scan_is_refused_by_name():
    old = {"plate": "litolff"}                                          # manifest from before 2.689: no edition, pocket by then
    assert "POCKET Litolff" in L.edition_refusal(old, "litolff")
    assert L.edition_refusal({"plate": "litolff", "edition": "imslp575951"}, "litolff") is None
    assert L.edition_refusal({"plate": "brahms"}, "brahms") is None    # Brahms's old baselines stand


def test_the_sample_pages_were_carried_by_place_not_redrawn():
    s = L.load_sample()
    lit = s["plates"]["litolff"]
    c = lit["carried"]
    assert lit["edition"] == "imslp575951" and lit["record_tag"] == L.PLATES["litolff"]["default_tag"]
    assert lit["pages"] == [p - 1 for p in c["pocket_pages"]] and lit["context_pages"] == [p - 1 for p in c["pocket_context_pages"]]
    assert "Drop it entirely" in c["what"]
    for pocket, full in c["pocket_to_fullsize"].items():
        m = PM.PlateMap.load(int(pocket))
        assert m.rec["ok"] and m.dst_page == full                       # the saved place map agrees with every carried page
        rm = c["raster_match"][pocket]
        assert rm["best"] == full and rm["best_r"] > rm["runner_up_r"] + 0.3
    assert L.DEFAULT_CHECK_PAGES["litolff"] == 1                        # pocket p2, carried


# ── judged: his answers carried by place ──

def _carried():
    return json.loads(J.CARRIED_PATH.read_text())


def test_carried_answers_keep_their_source_and_the_file_is_current():
    c = _carried()
    assert c["n_carried"] + c["n_not_carried"] == c["n_pocket"] and c["n_carried"] > 0
    for r in c["tiles"]:
        f = r["carried_from"]
        assert r["doc"] == J.FULLSIZE_DOC and f["edition"] == J.POCKET_EDITION
        assert f["tile"] is not None and f["item"] and "answer" in f and "date" in f
        assert r["position"]["page"] == f["page"] - 1                     # the same engraving, one page earlier
    for x in c["not_carried"]:
        assert x["why"]                                                 # every answer not carried says why
    assert c["tiles"] == J.carry_index(json.loads(J.INDEX_PATH.read_text()))["tiles"]


def test_the_merged_index_holds_the_carried_rows_and_a_given_index_stands_alone(tmp_path):
    idx = J.load_index()
    docs = {r.get("doc") for r in idx["tiles"]}
    assert J.FULLSIZE_DOC in docs and "litolff" in docs
    p = tmp_path / "i.json"
    p.write_text(json.dumps({"tiles": []}))
    assert J.load_index(p) == {"tiles": []}


class _FakeMap:
    def __init__(self, dst, shift=(0.0, 0.0), ok=True):
        self.dst, self.shift, self.ok = dst, shift, ok

    def map_box(self, b):
        if not self.ok:
            raise PM.MapRefused("planted")
        return self.dst, [b[0] * 1.94 + self.shift[0], b[1] * 1.94 + self.shift[1], b[2] * 1.94 + self.shift[0], b[3] * 1.94 + self.shift[1]]


def test_carry_row_refuses_rather_than_guesses():
    c = _carried()
    r = next(x for x in c["tiles"] if x["answer_kind"] == "duration")
    f = r["carried_from"]
    src = dict(r, doc="litolff", position=dict(page=f["page"], system=f["system"], staff=f["staff"], cell=f["cell"],
                                                page_box=f["page_box"]), page_box=f["page_box"], subject=f["subject"])
    cells = json.loads(J.CARRY_CELLS.read_text())
    out, why = J.carry_row(src, cells)                                   # the real map carries it to the same place again
    assert why is None and out["position"] == r["position"]
    out, why = J.carry_row(src, cells, load_map=lambda p: _FakeMap(0, ok=False))
    assert out is None and "refuses" in why
    # planted wrong map: the place lands far off its staff -> refused, not written into a cell
    out, why = J.carry_row(src, cells, load_map=lambda p: (lambda m: _FakeMap(m.dst_page, (0.0, 3000.0)))(PM.PlateMap.load(p)))
    assert out is None and ("spaces from its staff" in why or "no full-size cell" in why)
    assert J.carry_row(dict(src, subjects=["a", "b"]), cells)[1].startswith("names several boxes")
    assert J.carry_row(dict(src, position=None, page_box=None, subject=None, subject_kind="glyph"), cells)[0] is None


def test_carry_check_fails_on_a_stale_file(tmp_path, monkeypatch):
    bad = _carried()
    bad["tiles"] = bad["tiles"][1:]
    p = tmp_path / "carried.json"
    p.write_text(json.dumps(bad))
    monkeypatch.setattr(J, "CARRIED_PATH", p)
    assert J.main(["carry", "--check"]) != 0


def _record(tmp_path, ed):
    p = tmp_path / ("%s.record.json" % ed)
    p.write_text(json.dumps({"observations": [_ident(ed)], "abstentions": [], "verdicts": []}))
    return p


def test_resolve_doc_scores_a_full_size_record_with_the_carried_answers(tmp_path):
    assert J.resolve_doc("litolff", _record(tmp_path, "imslp575951")) == J.FULLSIZE_DOC
    with pytest.raises(J.ScanMismatch, match="POCKET Litolff"):
        J.resolve_doc("litolff", _record(tmp_path, "imslp984073"))
    with pytest.raises(J.ScanMismatch):
        J.resolve_doc("brahms", _record(tmp_path, "imslp575951"))
    assert J.resolve_doc("brahms", _record(tmp_path, "imslp317803")) == "brahms"


# ── judged_claims, bar_truth, loss_ledger ──

def test_claim_tiles_carried_and_current():
    assert JC.check_registry() == []
    car = json.loads(JC.REGISTRY_FULLSIZE.read_text())
    assert car["counts"]["carried"] + car["counts"]["not_carried"] == car["counts"]["pocket"] > 0
    for t in car["tiles"]:
        assert t["plate"] == JC.FULLSIZE_PLATE and t["page"] == t["carried_from"]["page"] - 1
    assert JC.doc_of(pathlib.Path("x"), {"edition_path": "a/b--imslp575951"}) == JC.FULLSIZE_PLATE


def test_bar_truth_and_the_loss_ledger_refuse_the_pocket_plate():
    assert BT.EDITION_OF["litolff-fullsize"] == "imslp575951" and BT.PLATE_OF_EDITION["imslp575951"] == "litolff-fullsize"
    assert BT.refuse_dropped("litolff") and BT.refuse_dropped("litolff-fullsize") is None and BT.refuse_dropped("brahms") is None
    with pytest.raises(SystemExit, match="POCKET Litolff"):
        LL.parse_read("litolff:1:x.musicxml")
    assert LL.TRUTH_PLATE_OF_EDITION["imslp575951"] == "litolff-fullsize"
