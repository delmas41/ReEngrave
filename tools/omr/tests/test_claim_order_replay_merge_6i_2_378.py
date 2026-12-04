"""ROADMAP 2.378 stage 6i: the replay's merge never takes back a saved row that names a saved row it did not take back (Litolff p2: DanglingRowId). Tiny fixtures, no library."""
from tools.omr.staged import claim_order_replay as RP
from tools.omr.staged.review import rerun as RR


def _row(i, value, detail=None):
    return {"id": i, "subject": "staff/0/0/0", "quantity": "claimed_area", "value": value, "reader": "cv_claimed_register", "frame": None, "score": None,
            "detail": detail or {"owner": "clef"}, "reason": None, "note": None, "basis": []}


def _merge(old_rows, fresh_rows, id_map_b=None):
    old = {"observations": old_rows, "abstentions": []}
    rec = {"observations": list(old_rows), "abstentions": [], "verdicts": []}
    fresh = {"observations": fresh_rows, "abstentions": []}
    return RP._merge(rec, {"observations": [], "abstentions": []}, old, fresh, id_map_b or {}, RR)


def test_a_saved_row_naming_a_changed_row_is_re_pointed_not_taken_back():
    a = _row("obs:000001", [1, 2, 3, 4])
    b = _row("obs:000002", [5], {"owner": "clef", "replaces": "obs:000001"})
    a2 = _row("obs:000010", [1, 2, 3, 5])                                        # the re-read clef differs
    b2 = _row("obs:000011", [5], {"owner": "clef", "replaces": "obs:000010"})    # its READ area equals the saved one but for the id it names
    out, rep = _merge([a, b], [a2, b2])
    ids = {r["id"] for r in out["observations"]}
    assert "obs:000001" not in ids and "obs:000002" not in ids, ids               # neither is the saved row
    new_b = [r for r in out["observations"] if r["value"] == [5]][0]
    new_a = [r for r in out["observations"] if r["value"] == [1, 2, 3, 5]][0]
    assert new_b["detail"]["replaces"] == new_a["id"]                            # points at the row the record holds
    assert rep["verbatim"] == 0 and rep["new_ids"] == 2


def test_run_time_stamps_are_not_content_but_a_real_field_is():
    a = _row("obs:000001", "census", {"owner": "", "seconds": 6.58, "peak_rss_gb": 10.8, "runs": 3})
    b = _row("obs:000002", "census", {"owner": "", "seconds": 6.42, "peak_rss_gb": 4.1, "runs": 3})
    c = _row("obs:000003", "census", {"owner": "", "seconds": 6.42, "peak_rss_gb": 4.1, "runs": 4})
    assert RP._norm(a) == RP._norm(b)
    assert RP._norm(a) != RP._norm(c)


def test_CONTROL_rows_that_equal_the_saved_ones_are_still_taken_back_as_they_were():
    a = _row("obs:000001", [1, 2, 3, 4])
    b = _row("obs:000002", [5], {"owner": "clef", "replaces": "obs:000001"})
    a2 = _row("obs:000010", [1, 2, 3, 4])
    b2 = _row("obs:000011", [5], {"owner": "clef", "replaces": "obs:000010"})
    out, rep = _merge([a, b], [a2, b2])
    assert sorted(r["id"] for r in out["observations"]) == ["obs:000001", "obs:000002"]
    assert rep["verbatim"] == 2 and rep["new_ids"] == 0
