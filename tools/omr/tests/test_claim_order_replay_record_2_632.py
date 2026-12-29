"""ROADMAP 2.632: the replay of the page-wide pass from one step on a saved gathered record -- the parts that need no page and no record.

Each control here is built to FAIL where its rule breaks: a changed switch that is not named refuses; a named one that did not change refuses;
a code change before the step refuses and one after it does not; the box rebuild keeps every in-memory fact the detector pass set; a step that
reads a box field the record does not hold is counted; gather()'s page loop has the shape the replay mirrors."""
from __future__ import annotations

import ast

import pytest

from tools.omr.staged import claim_order_replay as C


def test_list_steps_names_every_pass_step_in_order():
    from tools.omr.staged import page_pass as PP
    text = C.list_steps()
    at = [text.index(" %s " % s) for s in PP.plan()]
    assert at == sorted(at)
    for s in C.from_steps():
        assert s in text


def test_from_steps_exclude_the_opening_finds_early_and_outside_steps():
    from tools.omr.staged import page_pass as PP
    starts = set(C.from_steps())
    assert not starts & set(PP.EARLY)
    assert not starts & set(C.opening_finds())
    assert not starts & set(C.outside_source_steps())
    assert {"gather_clef_pagewide", "gather_page_tremolo", "gather_page_arcs"} <= starts
    assert C.from_steps()[-len(C.POST_PASS):] == list(C.POST_PASS)


def test_outside_source_steps_are_the_ocr_and_roster_readers():
    assert set(C.outside_source_steps()) == {"gather_clef_seed", "gather_margin_labels", "gather_direction_words"}     # the clef seed reads the dossier


def test_gather_shape_matches_the_page_loop():
    shape = C.gather_shape()
    import builtins
    # landing run 11: a builtin in a call's arguments (2.685's staff rows) is no reader, as `gather_shape` itself reads it
    assert [c for c in C._calls_in(shape["post"]) if c not in ("enabled",) + C.POST_PASS_ARGUMENTS and not hasattr(builtins, c)] == list(C.POST_PASS)


def test_gather_shape_refuses_a_new_reader_after_the_pass(monkeypatch):
    real = C._gather_ast

    def planted():
        fn = real()
        loop = next(n for n in fn.body if isinstance(n, ast.For))
        call = ast.Call(func=ast.Name(id="gather_something_new", ctx=ast.Load()), args=[], keywords=[])
        loop.body.append(ast.fix_missing_locations(ast.copy_location(ast.Expr(call), loop.body[-1])))
        ast.copy_location(call, loop.body[-2])
        return fn
    monkeypatch.setattr(C, "_gather_ast", planted)
    with pytest.raises(C.Refused, match="after the page-wide pass"):
        C.gather_shape()


def test_env_check_refuses_an_undeclared_switch_and_a_declared_one_that_did_not_change(monkeypatch):
    for k in [k for k in list(__import__("os").environ) if k.startswith("OMR_")]:
        monkeypatch.delenv(k)
    prov = {"settings": {"env_overrides": {"OMR_C_CLEF_READ_BY_ITS_SHAPE": "1"}}}
    monkeypatch.setenv("OMR_C_CLEF_READ_BY_ITS_SHAPE", "1")
    assert C.env_check(prov, [])["problems"] == []
    monkeypatch.setenv("OMR_PAGE_TREMOLO", "0")
    p = C.env_check(prov, [])["problems"]
    assert len(p) == 1 and "OMR_PAGE_TREMOLO" in p[0] and "--changed-switch" in p[0]
    got = C.env_check(prov, ["OMR_PAGE_TREMOLO"])
    assert got["problems"] == [] and got["changed"] == {"OMR_PAGE_TREMOLO": [None, "0"]}
    monkeypatch.delenv("OMR_PAGE_TREMOLO")
    assert "nothing changed" in C.env_check(prov, ["OMR_PAGE_TREMOLO"])["problems"][0]
    monkeypatch.delenv("OMR_C_CLEF_READ_BY_ITS_SHAPE")
    assert "OMR_C_CLEF_READ_BY_ITS_SHAPE" in C.env_check(prov, [])["problems"][0]


def test_code_graph_reaches_a_step_from_the_code_before_it_and_not_after():
    g = C.CodeGraph()
    roots, extra = C.roots_before("gather_page_tremolo")
    before = g.reach(roots, extra)
    assert ("tools.omr.staged.page_claim_names", "gather_page_claim_boxes") in before          # a pass step before
    assert ("tools.omr.staged.gather", "gather_detections") in before                           # the pre-pass
    assert ("tools.omr.staged.page_tremolo", "gather_page_tremolo") not in before               # the step itself
    assert ("tools.omr.staged.page_arcs", "gather_page_arcs") not in before                     # a step after
    # the accidental reader is run (file=False) by the rest claim, before the tremolo step: a change to it must refuse --from tremolo
    assert ("tools.omr.staged.page_accidental_ink", "gather_page_accidental_ink") in before


def test_code_check_refuses_a_change_before_the_step_and_passes_one_after(monkeypatch):
    g = C.CodeGraph()
    changed = {"definitions": [], "other_files": [], "same_switch": []}
    monkeypatch.setattr(C, "changed_definitions", lambda commit: changed)
    monkeypatch.setattr(C, "_git", lambda *a: "commit\n")
    changed["definitions"] = [("tools.omr.staged.page_arcs", "gather_page_arcs")]
    assert C.code_check("abc", "gather_page_tremolo", g)["problems"] == []
    changed["definitions"] = [("tools.omr.staged.gather", "gather_detections")]
    p = C.code_check("abc", "gather_page_tremolo", g)["problems"]
    assert p and "gather_detections" in p[0] and "BEFORE" in p[0]
    changed["definitions"] = [("tools.omr.staged.page_tremolo", "<module>")]
    assert C.code_check("abc", "gather_page_arcs", g)["problems"]
    changed["definitions"], changed["other_files"] = [], ["tools/omr/staged/some_table.json"]
    assert "non-python" in C.code_check("abc", "gather_page_arcs", g)["problems"][0]


def test_switch_whose_old_body_gives_this_runs_answer_is_not_a_change(monkeypatch):
    from tools.omr.staged import page_tremolo as PT
    old = "def enabled():\n    return os.environ.get('OMR_PAGE_TREMOLO', '0') not in ('0',)\n"
    monkeypatch.setenv("OMR_PAGE_TREMOLO", "1")
    assert C._switch_equal("tools.omr.staged.page_tremolo", old, PT.enabled)
    monkeypatch.delenv("OMR_PAGE_TREMOLO")
    assert not C._switch_equal("tools.omr.staged.page_tremolo", old, PT.enabled)       # default ON now, OFF then: a change


class _Cell:
    def __init__(self, page, staff, cell):
        self.page_index, self.staff_index, self.measure_index = page, staff, cell


def _box_row(rid, glyph, name, detail=None, score=0.9):
    return ({"id": rid, "subject": "glyph/0/0/1/2/%d" % glyph, "quantity": "glyph_box", "reader": "detector", "frame": "cell:2",
             "value": [name, 10 * glyph, 5, 8, 9], "score": score, "detail": dict({"category": "notehead"}, **(detail or {}))}, "obs")


def test_box_rebuild_keeps_the_facts_the_detector_pass_set_in_memory():
    from tools.omr.staged import box_kind as BK
    from tools.omr.staged import page_own_hollow_heads as POH
    cells = [_Cell(0, 7, 2)]
    local = {7: (0, 1)}
    rows = [_box_row("obs:1", 0, "noteheadBlack", {"one_ink": {"rivals": [{"class": "noteheadHalf", "conf": 0.3}], "margin": 0.4}}),
            _box_row("obs:2", 1, "noteheadHalf", {"one_ink_absorbed_by": "glyph/0/0/1/2/0"}),
            _box_row("obs:3", 2, "noteheadHalf", {"tall_split": {"read": True, "holes": 2}}),
            _box_row("obs:4", 3, "noteheadHalf", {"tall_split": {"read": False, "holes": 1}}),
            _box_row("obs:5", 4, "noteheadHalf", {"source": POH.SOURCE})]
    got = C.detections_from_record(rows, cells, local)
    [(key, dets)] = got.items()
    assert [d.x_canonical for d in dets] == [0, 10, 20, 30, 40]
    assert dets[0].one_ink_rivals == (("noteheadHalf", 0.3),) and dets[0].one_ink_margin == 0.4
    assert dets[1].one_ink_absorbed_by == 0
    assert getattr(dets[2], BK.TALL_READ_ATTR, False) is True
    assert getattr(dets[3], BK.TALL_READ_ATTR, False) is False          # read: false is not a read tall box (the slash lane's 2-head loss was the reverse)
    assert POH.is_found(dets[4]) if hasattr(POH, "is_found") else getattr(dets[4], POH.FOUND_ATTR, False)


def test_box_rebuild_refuses_a_gap_or_a_repeat():
    cells = [_Cell(0, 7, 2)]
    with pytest.raises(C.Refused, match="not 0"):
        C.detections_from_record([_box_row("obs:1", 0, "a"), _box_row("obs:2", 2, "b")], cells, {7: (0, 1)})
    with pytest.raises(C.Refused, match="two glyph_box"):
        C.detections_from_record([_box_row("obs:1", 0, "a"), _box_row("obs:2", 0, "b")], cells, {7: (0, 1)})


def test_a_read_of_a_field_the_record_does_not_hold_is_counted():
    cells = [_Cell(0, 7, 2)]
    [dets] = C.detections_from_record([_box_row("obs:1", 0, "accidentalSharp")], cells, {7: (0, 1)}).values()
    d = dets[0]
    n = len(C.UNREBUILT_READS)
    assert d == d and repr(d)                                          # the dataclass's own compare / repr are not reads
    assert len(C.UNREBUILT_READS) == n
    assert getattr(d, "natural_score", None) is None
    assert len(C.UNREBUILT_READS) == n + 1 and "natural_score" in C.UNREBUILT_READS[-1]


def test_compare_records_sets_aside_only_the_machine_measures():
    a = {"observations": [{"id": "obs:000001", "subject": "page/0", "quantity": "q", "reader": "r", "frame": "f", "value": 1,
                           "detail": {"seconds": 1.0, "peak_rss_gb": 3.0, "x": 1}}], "abstentions": []}
    b = {"observations": [dict(a["observations"][0], detail={"seconds": 2.0, "peak_rss_gb": 4.0, "x": 1})], "abstentions": []}
    got = C.compare_records(a, b)
    assert got["identical"] and got["equal_but_timing"] == 1
    b["observations"][0]["detail"]["x"] = 2
    assert not C.compare_records(a, b)["identical"]
    b["observations"][0]["detail"]["x"] = 1
    b["observations"][0]["id"] = "obs:000002"
    assert not C.compare_records(a, b)["identical"]                    # an id is compared too


def test_page_region_finds_the_pass_between_the_opening_finds_and_the_next_page(monkeypatch):
    monkeypatch.setattr(C, "filed_quantities", lambda targets, graph: {"keysig_marker"} if any("key_signature" in t[1] for t in targets)
                        else ({"page_size"} if any(t[1] == "file_document" for t in targets) else {"margin_label"}))
    monkeypatch.setattr(C, "opening_finds", lambda: ["gather_key_signature"])
    monkeypatch.setattr(C, "outside_source_steps", lambda: ["gather_margin_labels"])

    class G:
        def edges_of(self, mod, nodes):
            return {("x", "file_document")}

    def row(i, subj, q):
        return ({"id": "obs:%06d" % i, "subject": subj, "quantity": q, "reader": "r"}, "obs")
    rows = [row(1, "staff/0/0/0", "staff_lines"), row(2, "staff/0/0/0", "keysig_marker"), row(3, "staff/0/0/0", "claimed_area"),
            row(4, "staff/0/0/0", "margin_label"), row(5, "staff/0/0/0", "claimed_area"), row(6, "document", "dossier_fact"),
            row(7, "staff/2/0/0", "staff_lines"), row(8, "staff/0/0/0", "far_head_ledger_position"), row(9, "staff/2/0/0", "keysig_marker"),
            row(10, "staff/2/0/0", "claimed_area"), row(11, "document", "page_size")]
    g = G()
    r0 = C.page_region(rows, 0, g, {"after_loop": []})
    assert (r0["start"], r0["end"], r0["outside"]) == (2, 5, (3, 4))
    r2 = C.page_region(rows, 2, g, {"after_loop": []})
    assert (r2["start"], r2["end"]) == (9, 10)
    rows2 = rows[:6] + [row(99, "staff/0/0/0", "claimed_area")] + rows[6:]     # a page-0 row after the page's own block: refused, not guessed
    with pytest.raises(C.Refused, match="stands after"):
        C.page_region(rows2, 0, g, {"after_loop": []})
