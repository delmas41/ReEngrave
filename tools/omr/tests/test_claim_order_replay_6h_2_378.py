"""ROADMAP 2.378 stage 6h: the one-page replay says WHICH slices it read and REFUSES ("cannot tell") where the slice lacks a fact the rule under test needs.

Tiny fixtures written to a temp directory, no saved page: the real case (Litolff p4's old slice holds `page_ink` on 0 of 3,180 boxes) is measured by the lane's
control in benchmarks/claim-order-2026-12/FINDINGS.md "Stage 6h".
"""
import json
import pathlib

import pytest

from tools.omr.staged import claim_order_replay as RP


def _slice(root: pathlib.Path, plate: str, page: int, ink_on: int, ink_off: int, stamp: dict) -> None:
    d = root / plate / ("p%d" % page)
    d.mkdir(parents=True)
    rows = []
    for i in range(ink_on):
        rows.append({"id": "obs:%d" % i, "subject": "glyph/%d/0/0/0/%d" % (page, i), "quantity": "glyph_strokes", "value": [i], "detail": {"page_ink": [[i, 3, 0]]}})
    for i in range(ink_off):
        rows.append({"id": "obs:%d" % (100 + i), "subject": "glyph/%d/0/0/1/%d" % (page, i), "quantity": "glyph_strokes", "value": [i], "detail": {"shares": [1.0]}})
    rows.append({"id": "obs:999", "subject": "glyph/%d/0/0/0/0" % page, "quantity": "glyph_box", "value": ["x", 1, 2, 3, 4]})   # not counted
    (d / "observations.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    (d / "stamp.json").write_text(json.dumps(stamp))


def test_pick_prefers_the_new_set_where_it_holds_the_page_else_the_old(tmp_path):
    new, old = tmp_path / "new", tmp_path / "old"
    _slice(new, "litolff", 4, 2, 0, {"saved": "20261203"})
    _slice(old, "litolff", 4, 0, 2, {})
    _slice(old, "litolff", 7, 0, 2, {})
    assert RP.pick_slices("litolff", 4, None, new, old) == new
    assert RP.pick_slices("litolff", 7, None, new, old) == old          # the new set has no p7: the old is the fallback
    assert RP.pick_slices("litolff", 7, str(old), new, old) == old     # --slices names it


def test_a_named_slice_root_is_never_replaced_by_another_and_a_missing_page_refuses(tmp_path):
    new, old = tmp_path / "new", tmp_path / "old"
    _slice(new, "litolff", 4, 2, 0, {})
    with pytest.raises(SystemExit) as e:
        RP.pick_slices("litolff", 4, str(old), new, old)                # old does not hold p4; the new one must NOT be used instead
    assert str(old) in str(e.value)
    with pytest.raises(SystemExit):
        RP.pick_slices("brahms", 5, None, new, old)


def test_slice_facts_count_the_boxes_that_carry_page_ink_and_the_header_says_which_set(tmp_path):
    root = tmp_path / "s"
    _slice(root, "brahms", 5, 3, 1, {"saved": "20261203", "commit": "abc1234"})
    f = RP.slice_facts(root, "brahms", 5)
    assert (f["glyph_strokes"], f["with_page_ink"], f["saved"], f["commit"], f["set"]) == (4, 3, "20261203", "abc1234", "NAMED")
    h = RP.header_line(f)
    assert "20261203" in h and "abc1234" in h and "3 of 4" in h and "NONE" not in h


def test_an_old_slice_with_no_page_ink_is_flagged_in_its_header_and_dates_from_its_stamp_file(tmp_path):
    root = tmp_path / "s"
    _slice(root, "litolff", 4, 0, 5, {})                                 # no `saved` in the stamp: the old layout
    f = RP.slice_facts(root, "litolff", 4)
    assert f["with_page_ink"] == 0 and not f["saved_from_stamp"]
    assert "NONE" in RP.header_line(f) and "not recorded" in RP.header_line(f)


def test_the_replay_cannot_tell_where_the_gate_answered_missing():
    facts = dict(glyph_strokes=10, with_page_ink=10)
    ok = {"asks": 7, "missing": 0, "answered": 7, "not_asked": 0, "missing_by_family": {}}
    bad = {"asks": 7, "missing": 4, "answered": 3, "not_asked": 0, "missing_by_family": {"head": 4}}
    assert not RP.verdict(facts, {"saved": ok, "env": ok})["cannot_tell"]
    v = RP.verdict(facts, {"saved": ok, "env": bad})                      # ONE arm that could not see is enough: "nothing lost" would be no answer
    assert v["cannot_tell"] and "4 of 7" in " ".join(v["why"])
    text = "\n".join(RP.verdict_lines(v))
    assert "CANNOT TELL" in text and "NOT an answer" in text


def test_a_missing_count_is_cannot_tell_never_none_missing():
    facts = dict(glyph_strokes=10, with_page_ink=10)
    assert RP.verdict(facts, {"saved": None})["cannot_tell"]            # rule 8: a count that was not written is not "zero missing"


def test_a_slice_with_no_page_ink_at_all_cannot_tell_even_if_nothing_asked():
    v = RP.verdict(dict(glyph_strokes=3180, with_page_ink=0), {"saved": {"asks": 0, "missing": 0, "answered": 0, "not_asked": 0, "missing_by_family": {}}})
    assert v["cannot_tell"] and "0 of 3180" in " ".join(v["why"])


def test_the_gate_counter_counts_missing_and_passes_the_answer_through(monkeypatch):
    from tools.omr.staged import ink_owner as IO
    answers = iter([{"missing": "page_ink", "refuse": False}, None, {"owner": "x", "refuse": False}])
    monkeypatch.setattr(IO, "ask", lambda ev, box, family="head", *a, **k: next(answers))     # restored by monkeypatch after the test
    c = RP.install_gate_counter()
    assert IO.ask(None, "b", "rest") == {"missing": "page_ink", "refuse": False}
    assert IO.ask(None, "b") is None
    assert IO.ask(None, "b", "head")["owner"] == "x"
    assert c.counts() == dict(asks=3, missing=1, answered=1, not_asked=1, missing_by_family={"rest": 1})
