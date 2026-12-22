"""ROADMAP 2.618 (scorer and ledger only): the bar-truth check and the loss ledger find his bar by its PLACE on the page, not by counting bars.

Every control is cut from a REAL read -- the full-size Litolff (imslp575951) reads of 2026-12-21 (`fs2608/out/fs.p7.off`, `fs.p8.off`), the
Oboe and Clarinet parts only, the record's glyph boxes of their written notes only, and Sean's CARRIED full-size bars of those staves
(truth session f50b01f4e, PROVISIONAL; `data_bar_truth_2_618/truth`) -- never a drawing:
  * p7 system 0: our read cut it into 21 bars where the print has 22 -- his bars 218 and 219 are ONE bar of ours (cell 12): a barline missed;
  * p8 system 1: 13 bars where the print has 12 -- his bar 268 is TWO of ours (cells 6, 7): a barline invented;
  * p7 system 1 and p8 system 0 are cut as the print is: they must score exactly as before.
Each never is run where it fails first: the same file scored by cell number (no record, the scorer before 2.618) gets it wrong.
"""
import copy
import json
import pathlib

import pytest

from tools.omr.staged import bar_truth as BT
from tools.omr.staged import loss_ledger as LL

D = pathlib.Path(__file__).parent / "data_bar_truth_2_618"
PLATE = "litolff-fullsize"


@pytest.fixture(autouse=True)
def _plate(monkeypatch):
    monkeypatch.setitem(BT.EDITION_OF, PLATE, "imslp575951")
    monkeypatch.setitem(BT.PLATE_OF_EDITION, "imslp575951", PLATE)


def truth():
    return BT.load_truth(PLATE, D / "truth")


def xml(p):
    return (D / ("fs-p%d.musicxml" % p)).read_text()


def rec(p):
    return D / ("fs-p%d.mini-record.json" % p)


def by_place(p, t=None, record=True):
    return BT.score_file(xml(p), PLATE, [p], t or truth(), record=rec(p) if record else None)


def item(res, where, kind, sub):
    hits = [i for i in res["items"] if i["where"] == where and i["kind"] == kind and i["sub"] == sub]
    assert len(hits) <= 1, hits
    return hits[0] if hits else None


# ───────────────────────────── a barline missed: two of his bars written as one of ours ─────────────────────────────

def test_a_note_of_the_second_merged_bar_is_right_where_it_stands():
    """Oboe bar 219 (his cell 13) prints A5 at beat 0; we wrote it inside our cell 12, which also holds his 218. By place it is right."""
    a = by_place(7)
    assert item(a, "Oboe bar 219", "pitch", "beat 0 A5")["verdict"] == "right"
    assert item(a, "Clarinet bar 219", "pitch", "beat 0 Eb5")["verdict"] == "right"
    # the control fails without the place: by cell number his 219 is our cell 13 (his 220), where a rest stands
    b = by_place(7, record=False)
    assert item(b, "Oboe bar 219", "pitch", "beat 0 A5")["verdict"] != "right"
    assert item(b, "Clarinet bar 219", "pitch", "beat 0 Eb5")["verdict"] != "right"


def test_a_note_is_never_counted_in_his_bar_it_does_not_stand_in():
    """By cell number his 218 was scored against the whole of our cell 12: 219's A5 counted as an extra note in 218. By place it is not."""
    b = by_place(7, record=False)
    assert item(b, "Oboe bar 218", "extra", "beat 4 A5") is not None
    a = by_place(7)
    assert item(a, "Oboe bar 218", "extra", "beat 4 A5") is None
    assert not [i for i in a["items"] if i["where"] == "Oboe bar 218" and i["kind"] in ("pitch", "extra") and "A5" in i["sub"]]


def test_a_note_moved_into_the_other_box_is_counted_there_and_never_right_in_219(tmp_path):
    """The real A5's glyph box moved left into his 218's box (the record edited, nothing else): it is no longer right in 219; it is 218's."""
    a = by_place(7)
    j = json.loads(rec(7).read_text())
    t = truth()
    box218 = next(b["place"]["cell_box_page_px"] for b in t[(PLATE, 7)] if b["place"]["bar"] == "218" and b["place"]["staff_name"] == "Oboe")
    w = BT.read_written(xml(7))
    a5 = [rg for rg, c in w.glyphs.items() if c[1:] == (0, 1, 12)]
    # the A5 is the glyph of our cell 12 that stands in his 219 box on the Oboe staff
    P = BT.build_pairing(w, BT.glyph_boxes(rec(7), [7], w.glyphs), {7: t[(PLATE, 7)]})
    in219 = [rg for rg in a5 if P.loc.get(rg) == 13]
    assert in219
    for o in j["observations"]:
        if o["subject"] in in219:
            bb = o["detail"]["bbox_page_px"]
            wdt = bb[2] - bb[0]
            o["detail"]["bbox_page_px"] = [box218[0] + 5, bb[1], box218[0] + 5 + wdt, bb[3]]
    moved = tmp_path / "moved.mini-record.json"
    moved.write_text(json.dumps(j))
    m = BT.score_file(xml(7), PLATE, [7], t, record=moved)
    assert item(a, "Oboe bar 219", "pitch", "beat 0 A5")["verdict"] == "right"
    assert item(m, "Oboe bar 219", "pitch", "beat 0 A5")["verdict"] != "right"
    assert [i for i in m["items"] if i["where"] == "Oboe bar 218" and "A5" in i["sub"]]


def test_the_merged_bar_is_reported_by_name_and_its_losses_hang_on_one_barline():
    a = by_place(7)
    (c,) = a["cuts"]
    assert (c["page"], c["system"], c["ours"], c["his"]) == (7, 0, 21, 22)
    assert [(k["kind"], k["his_bars"], k["ours"]) for k in c["cuts"]] == [("merged", ["218", "219"], [12])]
    assert "his bars 218 and 219 written as ONE bar of ours (a barline missed)" in BT.cut_line(c)
    cut = [i for i in a["items"] if i.get("cut")]
    assert {i["where"].split(" bar ")[1] for i in cut} == {"218", "219"} and {i["cut"] for i in cut} == {"merged"}
    lost = [i for i in cut if i["verdict"] != "right"]
    roots = {tuple(i["root"]) for i in lost}
    # ONE first loss per staff, named the barline; every other lost item of the two bars hangs on it
    assert len(roots) == 2
    assert {i["loss"] for i in lost} == {"barline missed"}
    assert sum(1 for i in lost if i.get("cut_root")) == 2


def test_later_bars_are_paired_with_the_bar_standing_in_their_box():
    a, b = by_place(7), by_place(7, record=False)
    assert a["our_to_his"]["7/0/13"] == [14] and a["our_to_his"]["7/0/20"] == [21]
    later = lambda r: [i for i in r["items"] if i["system"] == 0 and i["cell"] >= 14 and i["kind"] in ("pitch", "rest")]   # noqa: E731
    assert all(i["our_cells"] == [i["cell"] - 1] for i in later(a))
    right = lambda r: sum(1 for i in later(r) if i["verdict"] == "right")   # noqa: E731
    assert right(a) > right(b)


# ───────────────────────────── a barline invented: his one bar written as two of ours ─────────────────────────────

def test_a_split_bar_is_joined_reported_by_name_and_scored_by_place():
    a, b = by_place(8), by_place(8, record=False)
    (c,) = a["cuts"]
    assert [(k["kind"], k["his_bars"], k["ours"]) for k in c["cuts"]] == [("split", ["268"], [6, 7])]
    assert "his bar 268 written as 2 bars of ours (a barline invented)" in BT.cut_line(c)
    g5 = item(a, "Oboe bar 268", "pitch", "beat 0 G5")
    assert g5["verdict"] == "right" and g5["cut"] == "split" and g5["our_cells"] == [6, 7]
    # every later bar moves one bar of ours along: his 269 is our 8
    assert a["our_to_his"]["8/1/8"] == [7] and a["our_to_his"]["8/1/12"] == [11]
    lost = [i for i in a["items"] if i.get("cut") and i["verdict"] != "right"]
    assert lost and {i["loss"] for i in lost} == {"barline invented"}
    assert sum(1 for i in a["items"] if i["verdict"] == "right") > sum(1 for i in b["items"] if i["verdict"] == "right")


def test_a_bar_of_ours_is_never_matched_to_two_of_his_unless_reported_merged():
    for p in (7, 8):
        a = by_place(p)
        per_our = {}
        for k, hs in a["our_to_his"].items():
            per_our[k] = hs
        merged = {(c["page"], c["system"], o) for s in a["cuts"] for c in s["cuts"] if c["kind"] == "merged" for o in c["ours"]}
        for k, hs in per_our.items():
            pg, sy, o = (int(x) for x in k.split("/"))
            assert len(hs) == 1 or (pg, sy, o) in merged


# ───────────────────────────── never across staves or systems; agreeing systems unchanged ─────────────────────────────

def test_a_note_is_placed_on_its_own_staff_box_never_another_staffs():
    """Clarinet's bar boxes moved a whole bar to the right: the Oboe's notes are placed exactly as before."""
    t = truth()
    w = BT.read_written(xml(7))
    boxes = BT.glyph_boxes(rec(7), [7], w.glyphs)
    P0 = BT.build_pairing(w, boxes, {7: t[(PLATE, 7)]})
    t2 = copy.deepcopy(t)
    for b in t2[(PLATE, 7)]:
        if b["place"]["staff_name"] == "Clarinet" and b["place"]["system"] == 0:
            x = b["place"]["cell_box_page_px"]
            wdt = x[2] - x[0]
            b["place"]["cell_box_page_px"] = [x[0] + wdt, x[1], x[2] + wdt, x[3]]
    P1 = BT.build_pairing(w, boxes, {7: t2[(PLATE, 7)]})
    oboe = [rg for rg, c in w.glyphs.items() if c[1:3] == (0, 1)]
    assert oboe and all(P0.loc.get(rg) == P1.loc.get(rg) for rg in oboe)
    clar = [rg for rg, c in w.glyphs.items() if c[1:3] == (0, 2)]
    assert any(P0.loc.get(rg) != P1.loc.get(rg) for rg in clar)


def test_a_system_cut_as_the_print_is_scores_byte_identical_with_or_without_the_record():
    for p, agreeing in ((7, 1), (8, 0)):
        a, b = by_place(p), by_place(p, record=False)
        da = sorted(json.dumps(i, sort_keys=True) for i in a["items"] if i["system"] == agreeing)
        db = sorted(json.dumps(i, sort_keys=True) for i in b["items"] if i["system"] == agreeing)
        assert da and da == db
        assert not [k for k in a["our_to_his"] if k.split("/")[1] == str(agreeing)]


def test_no_record_pairs_by_cell_number_and_says_so():
    b = by_place(7, record=False)
    assert b["paired_by"].startswith("cell number") and b["cuts"] == [] and not any("our_cells" in i for i in b["items"])
    assert by_place(7)["paired_by"] == "place"


def test_the_record_beside_the_file_is_found():
    assert BT.sibling_record(D / "fs-p7.musicxml") == rec(7)
    assert BT.sibling_record(D / "nothing.musicxml") is None


# ───────────────────────────── the loss ledger ─────────────────────────────

def _ledger(p):
    t = truth()
    r = LL.complete(LL.Read(PLATE, [p], D / ("fs-p%d.musicxml" % p)))
    led = LL.build([r], truth=t, log=lambda *a: None)
    return led, t


def test_the_ledger_names_the_barline_as_the_first_loss_and_agrees_with_the_scorer():
    for p, stage, word in ((7, LL.BAR_MISSED, "his bars 218 and 219 are one bar of ours"), (8, LL.BAR_INVENTED, "his bar 268 is 2 bars of ours")):
        led, t = _ledger(p)
        assert LL.check_totals(led, LL.score_counts(led["reads"], truth=t)) == []
        cut = [x for x in led["rows"] if x["bt_kind"] and (x["system"], x["page"]) == ((0, 7) if p == 7 else (1, 8))
               and x.get("loss") in ("barline missed", "barline invented")]
        first = [x for x in cut if x["first_loss"]]
        assert first and {x["stage"] for x in first} == {stage} and all(word in x["reason"] for x in first)
        assert all(x["stage"] == LL.HANGS for x in cut if not x["first_loss"])


def test_the_ledger_reads_the_record_in_his_bars_on_a_cut_system():
    led, _t = _ledger(7)
    m = LL.his_cell_map({"7/0/13": [14], "7/0/12": [12, 13], "7/0/30": []})
    assert m == {(7, 0, 13): 14, (7, 0, 12): 12, (7, 0, 30): 1030}
    LL._HIS_CELL = m
    try:
        assert LL.place_of("glyph/7/0/1/13/4") == (7, 0, 1, 14)
        assert LL.place_of("glyph/7/1/1/13/4") == (7, 1, 1, 13)        # another system is untouched
    finally:
        LL._HIS_CELL = {}
    assert LL.place_of("glyph/7/0/1/13/4") == (7, 0, 1, 13)
