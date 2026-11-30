"""ROADMAP 2.371 -- small marks claim their own ink. STAGED ADJUDICATE (parts 1, 3) + census tooling (part 4).

Pure-rule controls here; the controls from Sean's REAL judged tiles (the 48 "too narrow" boxes, out/print/ledger-sheets/answers_too_narrow_*.json) are
`test_small_marks_claim_real_2_371.py` (the record rows of their cells, `data/small_marks_2_371.json.gz`)."""
from __future__ import annotations

from tools.omr.staged.adjudicators import ink_consult as IC


def _s(o, fam, owners=("k",), state="decided", kind="blob", ink=1.0, share=1.0):
    return (o, share, ink, state, fam, owners, kind)


def test_a_head_box_on_a_dots_settled_ink_is_held_by_the_dot():
    e = IC.held_by_a_later_mark([_s(1, "dot", ("dotbox",))], "k")
    assert e is not None and e["by"] == "dot" and e["share"] == 1.0


def test_CONTROL_a_head_box_that_owns_its_oval_is_never_held():
    # a real head under a box drawn too small owns its oval (Litolff tiles 15, 22): whatever else stands on it, it is not held
    assert IC.held_by_a_later_mark([_s(1, "head", ("k",)), _s(2, "dot", ("dotbox",), ink=5.0)], "k") is None


def test_CONTROL_a_contested_stroke_is_no_witness():
    assert IC.held_by_a_later_mark([_s(1, None, (), state="contested")], "k") is None


def test_the_notes_own_stem_beside_the_box_is_not_the_boxs_ink():
    e = IC.held_by_a_later_mark([_s(1, "dot", ("d",), ink=1.0), _s(2, None, (), state="unclaimed", kind="vertical", ink=9.0)], "k")
    assert e["share"] == 1.0


def test_an_area_claim_alone_is_not_this_rule_but_the_census_reads_any_mark():
    st = [_s(1, "barline", ("b",))]
    assert IC.held_by_a_later_mark(st, "k") is None
    assert IC.held_by_a_later_mark(st, "k", later=())["by"] == "barline"


def test_a_tremolo_claim_of_four_strokes_is_not_a_rectangle(monkeypatch):
    """Part 3: a slash claim's value is its page strokes; four of them were read as x0, y0, x1, y1 (flag OFF, kept)."""
    from tools.omr.staged.adjudicators import stroke_owner as SOA
    row = type("R", (), {"value": [3786, 3794, 3856, 3857], "detail": {"owner": "tremolo", "unit": "page_ink", "page_strokes": [3786, 3794, 3856, 3857],
                                                                       "area": [10.0, 10.0, 20.0, 20.0]}})()
    assert SOA._rects(row) == [(3786.0, 3794.0, 3856.0, 3857.0)]        # the OFF arm's reading (the cause)
    monkeypatch.setenv(SOA.ENV_PAGE_CLAIM_TAKES, "1")
    assert SOA.page_claim_takes_its_strokes()


def test_census_a_claimed_too_narrow_box_is_not_a_lost_note():
    from tools.omr.staged import counted_marks as CM
    heads = {"g/a": {"page": 1, "box": [0, 0, 10, 10], "fate": "not_a_notehead:too_narrow"},
             "g/b": {"page": 1, "box": [100, 0, 110, 10], "fate": "not_a_notehead:too_narrow"}}
    off = CM.note_census(heads, [])
    on = CM.note_census(heads, [], claimed={"g/a": "dot"})
    assert off["notes"]["candidate_lost"] == 2 and on["notes"]["candidate_lost"] == 1
    assert on["boxes"]["non_note_ink_by_kind"] == {"ink_of:dot": 1}


def test_r2_the_barline_claims_its_column_first_in_the_page_settle():
    """Round 2, Brahms tile 17 (Sean "part of a barline"): the REAL candidates of the carved barline column on Brahms p8 (20261127-night, cell 8/1/7/9
    stroke 24, page stroke 4151): a neighbouring staff's time-signature box (`glyph/8/1/5/9/1`) drawn over a sliver of the column sorts before the
    barline claims and the whole column stood CONTESTED; with the barline first (claim order: barline, then clef / key / meter) it is the barline's."""
    from tools.omr.staged import page_ledger as PL
    from tools.omr.staged import stroke_owner as SO
    cands = [("glyph/8/1/5/9/1", "meter", "timeSig4", "clear", "cover"), ("obs:029761", "barline", "barline", "clear", "area"),
             ("obs:029762", "barline", "barline", "clear", "area"), ("obs:069506", "word", "word", "clear", "area"),
             ("glyph/8/1/6/9/12", "dynamic", "dynamicF", "clear", "cover")]
    w = SO.Ownership(24, "contested", candidates=tuple({"key": k, "family": f, "cls": c, "fit": fit, "why": "", "how": how, "row": k}
                                                        for k, f, c, fit, how in cands))
    views, links = {"cell/8/1/7/9": {24: w}}, {"cell/8/1/7/9": {24: (4151, 1.0, 0.036, 1.0)}}
    off, _ = PL.pool(views, links, SO.TIERS)
    on, _ = PL.pool(views, links, SO.TIERS, barline_first=True)
    assert off[4151].state == "contested"                       # the control fails without the rule
    assert on[4151].state == "decided" and on[4151].family == "barline"
