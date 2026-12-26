"""ROADMAP 2.640 -- every mark we saw is written, or a red word stands at its spot (switch OMR_SEEN_AND_NOT_WRITTEN_GETS_A_RED_WORD, built
OFF, now default ON). STAGED EXPORT.

Controls from REAL cases: `data/seen_not_written_2_640.json` holds, per case, every row of the re-adjudicated record (2.640 round 1 base
arms, tree f208b4783: Litolff full-size f013/f0259/f078 gathers, Brahms br014) inside a window round the named marks -- the boxes, the mark
rows, the owner verdicts, the exporter's fates and the written notes and rests of that window. Nothing is drawn. Each never's control is a
mark whose ONLY never is that one, so switching that never off (`_DISABLED`) gives it a word and the test fails:
  * Brahms p4 Cello/Contrabass 59-62 + 1. Violin 68: eight accents whose owner found no note (`artic_no_notehead`) -> "accent unread", in
    the bar of the note under each; the ninth (Violin 67) stands on an accent that IS written -> nothing (`written_same_kind_on_its_ink`).
  * Litolff full-size p8 Clarinet 252: a fermata decided onto a glyph never written -> "fermata unread"; its copy boxed in the Bassoon strip
    over a WRITTEN fermata -> nothing (`written_same_kind_on_its_ink`).
  * Litolff full-size p9 Flute 284: a rest refused for its value (`rest_duration_abstained`), printed beside an `sf` -> "rest unread".
  * Litolff full-size p7 Viola 249: a trill box on the letters of "dimin." -> nothing (`inside_another_marks_ink`).
  * Litolff full-size p1: a tenuto box its reader named a ledger stroke -> nothing (`reader_named_other_ink`).
  * Brahms p0 Oboe bar 1: a head box in the key-signature slot, claimed by the key signature -> nothing (`claimant_written`).
  * Litolff full-size p0: a head box claimed by a rest -- the rest is written -> nothing (`written_note_or_rest_on_its_ink`); the SAME real
    boxes with that rest not written -> "note unread" (the guard is "its claimant was written", never "it was claimed").
  * Brahms p4 Viola 77: a rest box refused as the second box of one printed mark (`mark_group_duplicate`) -> nothing (`other_box_written`).
"""
import json
import pathlib

import pytest

from tools.omr.staged import export as E
from tools.omr.staged import seen_not_written as N

FIX = json.loads((pathlib.Path(__file__).parent / "data" / "seen_not_written_2_640.json").read_text())


class _Run:
    def __init__(self, page, system, staff):
        self.page, self.system, self.staff = page, system, staff
        self.cells = {}
        self.condensed_from = None


def _setup(name, drop_written=()):
    case = FIX[name]
    rec = E.Record({"record": {"observations": case["observations"], "verdicts": case["verdicts"], "abstentions": []}})
    rec.__dict__["_nd_fermata_on_its_mark"] = list(case["nd_fermata_on_its_mark"])
    rec.__dict__["_nd_fermata_on_the_bar_rest"] = list(case["nd_fermata_on_the_bar_rest"])
    fates = dict(case["fates"])
    runs = {}
    for d in case["written"]:
        p, s, st, c = d["cell"]
        run = runs.setdefault(E._staff_key(p, s, st), _Run(p, s, st))
        cell = run.cells.setdefault(c, E.Cell(p, s, st, c))
        if d["glyph"] in drop_written:
            fates[d["glyph"]] = "rest_duration_abstained"
            continue
        cell.detections.append({"glyph": d["glyph"], "category": d["category"], "bbox_page": d["bbox_page"],
                                "x_position": d["x_position"]})
    return rec, runs, fates


def _file(name, drop_written=()):
    rec, runs, fates = _setup(name, drop_written)
    rep = N.file_marks(rec, [list(runs.values())], fates)
    return rep, {r["sub"]: r for r in rep["rows"]}


@pytest.fixture(autouse=True)
def _clean():
    N._DISABLED.clear()
    yield
    N._DISABLED.clear()


def test_the_switch_is_on_unless_set_off(monkeypatch):
    """LANDED ON 2026-12-24 (deny-list): unset, empty and 1 are ON; 0/false/no/off are OFF."""
    monkeypatch.delenv(N.ENV, raising=False)
    assert N.enabled()
    for v in ("", "1", "true", "yes", "on"):
        monkeypatch.setenv(N.ENV, v)
        assert N.enabled(), v
    for v in ("0", "false", "no", "off", " OFF "):
        monkeypatch.setenv(N.ENV, v)
        assert not N.enabled(), v


def test_brahms_hidden_accents_get_their_word_in_the_bar_of_the_note_under_them():
    rep, rows = _file("brahms_hidden_accents")
    lost = [s for s in FIX["brahms_hidden_accents"]["marks"] if s != "glyph/4/0/8/8/6"]
    for s in lost:
        assert s in rows, s
        assert rows[s]["word"] == "accent unread"
        assert rows[s]["reason"] == "artic_no_notehead"
    # the accent printed over the Cello (boxed in the Viola strip) goes to the Cello's bar; the Contrabass's to the Contrabass
    assert rows["glyph/4/0/11/1/7"]["spot"] == [4, 0, 12, 1]
    assert rows["glyph/4/0/12/1/13"]["spot"] == [4, 0, 13, 1]


def test_an_accent_on_a_written_accent_gets_nothing():
    _rep, rows = _file("brahms_hidden_accents")
    assert "glyph/4/0/8/8/6" not in rows
    N._DISABLED.add("written_same_kind_on_its_ink")
    _rep, rows = _file("brahms_hidden_accents")
    assert "glyph/4/0/8/8/6" in rows          # the control can fail: without its guard the copy gets a word


def test_litolff_fermata_decided_not_written_gets_its_word_and_its_copy_none():
    _rep, rows = _file("litolff_fermata_p8")
    assert rows["glyph/8/0/2/5/0"]["word"] == "fermata unread"
    assert "glyph/8/0/2/5/1" not in rows
    N._DISABLED.add("written_same_kind_on_its_ink")
    _rep, rows = _file("litolff_fermata_p8")
    assert "glyph/8/0/2/5/1" in rows


def test_a_refused_rest_beside_a_dynamic_gets_its_word():
    _rep, rows = _file("litolff_rest_beside_sf")
    assert rows["glyph/9/0/0/10/8"]["word"] == "rest unread"
    assert rows["glyph/9/0/0/10/8"]["reason"] == "rest_duration_abstained"


@pytest.mark.parametrize("name,sub,guard", [
    ("litolff_trill_on_dimin", "glyph/7/0/6/4/2", "inside_another_marks_ink"),
    ("litolff_tenuto_on_a_ledger", "glyph/1/1/0/5/4", "reader_named_other_ink"),
    ("brahms_key_signature_slot", "glyph/0/0/1/0/24", "claimant_written"),
    ("litolff_head_inside_a_rest", "glyph/0/0/8/5/5", "written_note_or_rest_on_its_ink"),
    ("brahms_rest_second_box", "glyph/4/1/8/7/11", "other_box_written"),
])
def test_a_never_gives_nothing_and_its_control_can_fail(name, sub, guard):
    _rep, rows = _file(name)
    assert sub not in rows
    N._DISABLED.add(guard)
    _rep, rows = _file(name)
    assert sub in rows, "%s: with %s off the mark should get a word" % (sub, guard)


def test_a_head_claimed_by_a_rest_no_one_wrote_gets_its_word():
    case = FIX["litolff_head_inside_a_rest"]
    head = next(o for o in case["observations"] if o["subject"] == "glyph/0/0/8/5/5" and o["quantity"] == "glyph_box")
    hb = head["detail"]["bbox_page_px"]
    claimants = [d["glyph"] for d in case["written"] if d["category"] == "rest"
                 and _overlaps(hb, d["bbox_page"])]
    assert claimants, "the real rest on the head's ink"
    _rep, rows = _file("litolff_head_inside_a_rest", drop_written=claimants)
    assert rows["glyph/0/0/8/5/5"]["word"] == "note unread"


def _overlaps(b, xywh):
    from tools.omr.staged.judged import boxes_overlap
    return boxes_overlap(b, [xywh[0], xywh[1], xywh[0] + xywh[2], xywh[1] + xywh[3]])[0]


@pytest.mark.parametrize("name", sorted(FIX))
def test_the_per_mark_reading_sums_to_the_place_functions_counts(name):
    rec, runs, fates = _setup(name)
    counts = {"articulation": E._place_articulations(rec, runs), "ornament": E._place_ornaments(rec, runs)}
    rep = N.file_marks(rec, [list(runs.values())], fates)
    assert N.check_tallies(rep, counts) == []
    counts["articulation"] = dict(counts["articulation"], artic_invented_reason=1)
    assert N.check_tallies(rep, counts)          # a reason the per-mark reading does not know is caught


def test_balance_raises_when_a_filed_mark_has_neither_word_nor_marked_bar():
    rep, _rows = _file("litolff_fermata_p8")
    rep["balance"] = N.balance(rep, rep["filed_total"], [])
    N.assert_balanced(rep)
    rep["balance"] = N.balance(rep, rep["filed_total"] - 1, [])
    with pytest.raises(E.Unbalanced):
        N.assert_balanced(rep)
    spot = tuple(rep["rows"][0]["spot"])
    rep["balance"] = N.balance(rep, rep["filed_total"] - 1, [spot])
    N.assert_balanced(rep)          # a mark in a bar already written red is accounted for


def test_the_word_is_a_red_direction_with_no_time():
    x = N.spot_xml("fermata unread", 6, E.UNREAD_BAR_MARK_COLOR)
    assert '<words color="#D00000">fermata unread</words>' in x and "<offset>6</offset>" in x
    assert "<note" not in x and "<duration" not in x and "<rest" not in x


def test_words_name_what_was_seen():
    assert N.word_of("articulation", "articAccentAbove") == "accent unread"
    assert N.word_of("ornament", "ornamentTrill") == "trill unread"
    assert N.word_of("hairpin", None) == "hairpin unread"
    assert N.word_of("something", "x") == N.UNKNOWN_WORD
