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


# ───────────── ROADMAP 2.601 round 3: four label fixes, each over a REAL row of the saved read 6937ae882 ─────────────
R3 = pathlib.Path(__file__).parent / "data_loss_ledger_2_601_r3"


def r3(name, plate):
    t = {(plate, 4): json.loads((R3 / name / "truth.json").read_text())["bars"]}
    r = LL.complete(LL.Read(plate, [4], R3 / name / "fixture.musicxml", record=R3 / name / "fixture.mini-record.json", source="fixture"))
    return LL.build([r], truth=t, log=lambda *a: None), t


@pytest.fixture(scope="module")
def litolff4():
    return r3("litolff4", "litolff")


@pytest.fixture(scope="module")
def brahms4():
    return r3("brahms4", "brahms")


def pick(led, where, sub, staff=None, first=None, bt_kind=None):
    hit = [x for x in led["rows"] if x["where"] == where and x["sub"] == sub and (staff is None or x["staff"] == staff)
           and (first is None or x["first_loss"] == first) and (bt_kind is None or x["bt_kind"] == bt_kind)]
    assert len(hit) == 1, (where, sub, hit)
    return hit[0]


def test_r3_totals_agree(litolff4, brahms4):
    for led, t in (litolff4, brahms4):
        assert LL.check_totals(led, LL.score_counts(led["reads"], truth=t)) == []


def test_r3_a_dot_verdict_of_another_note_is_not_his(litolff4):
    """Litolff p4 Violin bar 99, his staccato of beat 1: the nearest decided dot verdict is the other violin's (its owner stands on the
    next staff, written with its staccato). It was labelled 'EXPORT: decided, not written'; no dot box stands at his head."""
    led, _ = litolff4
    x = pick(led, "Violin bar 99", "staccato #0", first=True)
    assert (x["stage"], x["reason"]) == ("GATHER: never boxed", "no dot box at its head")
    assert not [y for y in led["rows"] if y["stage"] == "EXPORT: decided, not written" and y["bt_kind"] == "mark:staccato"]


def test_r3_a_bar_whose_beats_and_lengths_are_his_did_not_slide(litolff4):
    """Litolff p4 Violin (staff 7) bar 99: his F4 of beat 1.5 was 'its pitch written at another beat'; the written beats and lengths of the bar
    are his (a lost note is a hole, not a slide)."""
    led, _ = litolff4
    x = pick(led, "Violin bar 99", "beat 1.5 F4", staff=7, first=True, bt_kind="pitch")
    assert x["stage"] != "EXPORT: written at another beat or place"
    assert "slid" not in x["reason"]
    assert not [y for y in led["rows"] if y["staff"] == 7 and y["stage"] == "EXPORT: written at another beat or place"]


def test_r3_a_slid_bar_hangs_on_its_first_wrong_thing_here_our_extra(brahms4):
    """Brahms p4 Clarinet bar 73: our extra F#4 of beat 0 is the bar's first wrong thing; his three later notes were each a first loss."""
    led, _ = brahms4
    extra = pick(led, "Clarinet bar 73", "beat 0 F#4", first=True, bt_kind="extra")
    for sub in ("beat 1 F#4", "beat 1.5 A3", "beat 2.5 F#4"):
        hung = [x for x in led["rows"] if x["where"] == "Clarinet bar 73" and x["sub"] == sub and x["bt_kind"] == "pitch"]
        assert len(hung) == 1 and not hung[0]["first_loss"], sub
        assert hung[0]["reason"] == "the bar's time slid after our extra note at beat 0"
        assert hung[0]["root"] == extra["key"]
    assert extra["hanging"] >= 3
    assert "it is our own EXTRA mark" in LL.summary(led, [])


def test_r3_a_tied_in_note_hangs_on_the_note_it_is_tied_from(brahms4):
    """Brahms p4 Contrabass bar 60 beat 0 Fb4 prints no flat: the tie carries it from bar 59's Fb4, which is itself lost."""
    led, _ = brahms4
    x = pick(led, "Contrabass bar 60", "beat 0 Fb4", bt_kind="pitch")
    assert not x["first_loss"] and x["reason"].startswith("hangs on the tied-from note Contrabass bar 59 beat 1.5 Fb4")
    origin = pick(led, "Contrabass bar 59", "beat 1.5 Fb4", first=True, bt_kind="pitch")
    assert x["root"] == origin["key"]


def test_r3_a_tied_in_note_whose_origin_is_right_keeps_its_own_reason(brahms4):
    """Brahms p4 Violin bar 69 beat 1.5 B4: tied from bar 68's B4 (written right), the stop was not given its sign."""
    led, _ = brahms4
    x = pick(led, "Violin bar 69", "beat 1.5 B4", bt_kind="pitch")
    assert x["first_loss"] and x["reason"] == "accidental carried by a tie, not carried in our file"
    assert x["stage"].startswith("EXPORT") and x["reader"] == "export"


def test_r3_our_extra_marks_are_split_from_his_lost_ones(brahms4):
    """Brahms p4 Clarinet bar 73: a slur of ours his truth has not (`extra slur`) is OUR extra, not a mark of his lost; Violin bar 68 his accent is his.
    (ROADMAP 2.617: the old example, Bassoon bar 63 `extra f` + `piu-f`, was the check counting one `piu f` marking twice; it is now one right dynamic.)"""
    led, _ = brahms4
    x = pick(led, "Clarinet bar 73", "extra slur beat 1", first=True)
    assert x["who"] == "ours-extra"
    assert pick(led, "Violin bar 68", "accent #0", first=True)["who"] == "his"
    assert not [y for y in led["rows"] if y["where"] == "Bassoon bar 63"]
    text = LL.summary(led, [])
    assert "OUR extra marks" in text and "| extra " in text
    assert "who" in LL.CSV_COLS
