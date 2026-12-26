"""ROADMAP 2.668 (scorers only): a tie or slur of his whose OTHER END WAS NOT LOADED is counted neither right nor lost -- and is printed.

CAUSE. The daytime reads load chosen pages, never a whole movement. A tie that leaves the last bar of the last system of a loaded page for a page
the read never loaded can never be joined by the reader, and the scorers counted it as a lost tie (the fresh ledger of 2026-12-25: 22 of the 23
end-of-system ties). THE RULE (ours; Sean 2026-12-25 "any arc leaving the last system of a test is not counted in the test"): an arc of his that leaves
the last bar of a system whose FOLLOWING system (this page's next, else the next page's first) is not in the read -- or enters the first bar of a system
whose PRECEDING system is not -- is set aside and printed as `other end not loaded`. NEVER where that system IS in the read; NEVER silently.

Every control is cut from the REAL reads of 2026-12-25 (full-size Litolff `f013` pp 1,3 and `f0259` pp 2,5,9; Brahms `br014` pp 1,4: parts and pages
dropped, nothing drawn; `data_bar_truth_2_668/`, built by `make_fixture.py` of the lane's scratch) and Sean's bars of those staves (the full-size
Litolff truth is CARRIED from the pocket edition, not approved by him; the Brahms truth is his). Which systems a read holds is read from the written
file itself. Each never is run where it fails first: against the scorer before 2.668 these fail (a tie item at Flutes bar 48; no
`other_end_not_loaded` at all).
"""
import pathlib

import pytest

from tools.omr.staged import bar_truth as BT

D = pathlib.Path(__file__).parent / "data_bar_truth_2_668"
LIT = "litolff-fullsize"


@pytest.fixture(autouse=True)
def _plate(monkeypatch):
    monkeypatch.setitem(BT.EDITION_OF, LIT, "imslp575951")
    monkeypatch.setitem(BT.PLATE_OF_EDITION, "imslp575951", LIT)


def score(fn, plate, pages):
    return BT.score_file((D / fn).read_text(), plate, pages, BT.load_truth(plate, D / "truth"))


def ties(res, where):
    return sorted((i["sub"], i["verdict"]) for i in res["items"] if i["kind"] == "tie" and i["where"] == where)


def aside(res, where):
    return sorted((t["sub"], t["verdict"]) for t in res["other_end_not_loaded"]["ties"] if t["where"] == where)


# ───────────────────────────── a tie that leaves the last system of a page whose next page is not in the read ─────────────────────────────

def test_a_tie_leaving_the_last_system_of_the_read_is_set_aside_and_counted():
    """Litolff p1 Flutes bar 48 (last bar of the last system of p1) ties D6 and F6 into p2; the read holds p1 only: no item, a count."""
    r = score("litolff-p1-flutes.musicxml", LIT, [1])
    assert ties(r, "Flutes bar 48") == []
    assert aside(r, "Flutes bar 48") == [("beat 0 D6", "wrong"), ("beat 0 F6", "wrong")]
    assert r["other_end_not_loaded"]["n"] == 2
    # the ties of the bars before it, whose other end is in the read, are counted as before
    assert ties(r, "Flutes bar 44") == [("beat 0 C6", "wrong"), ("beat 0 Eb6", "right")]
    assert ties(r, "Flutes bar 46") == [("beat 0 C6", "unread"), ("beat 0 Eb6", "seen")]


def test_the_same_tie_is_counted_when_the_next_page_is_in_the_read():
    """The same Flutes bar 48 with p2's real Flute bars added to the file (p2 held): the following system IS in the read, so both ties are counted."""
    r = score("litolff-p1p2-flutes.musicxml", LIT, [1, 2])
    assert ties(r, "Flutes bar 48") == [("beat 0 D6", "wrong"), ("beat 0 F6", "wrong")]
    assert r["other_end_not_loaded"] == dict(ties=[], slurs=[], n=0)


def test_a_second_staff_of_the_same_page_is_set_aside_the_same_way():
    """Litolff p3 Violin bar 112 (last bar of the last system of p3; p4 not held): set aside, with the verdict it would have had."""
    r = score("litolff-p3-violin.musicxml", LIT, [3])
    assert ties(r, "Violin bar 112") == []
    assert aside(r, "Violin bar 112") == [("beat 0 Eb4", "wrong"), ("beat 0 Eb5", "unread")]


def test_a_tie_to_the_next_system_of_the_same_page_stays_counted():
    """Litolff p5 Violin bar 157 ends system 0 of p5; system 1 of p5 IS in the read: its ties are counted (right, wrong or unread), none set aside."""
    r = score("litolff-p2p5-violin.musicxml", LIT, [5])
    got = ties(r, "Violin bar 157")
    assert got == [("beat 0 D5", "wrong"), ("beat 0 D6", "unread"), ("beat 1 D5", "unread")]
    assert r["other_end_not_loaded"]["ties"] == []


def test_the_rule_reads_the_read_not_a_list():
    """Hold p5 but take system 1 of p5 out of the file: system 0's last bar now leaves for a system the read does not hold -> set aside. The
    same bar was counted with system 1 in the read (the test above): the rule follows the file."""
    xml = (D / "litolff-p2p5-violin.musicxml").read_text()
    root = BT.ET.fromstring(xml)
    for m in list(root.find("part")):
        if any((BT.cell_of_rg(n.get("rg")) or (None, None))[:2] == (5, 1) for n in m.iter("note")):
            root.find("part").remove(m)
    r = BT.score_file(BT.ET.tostring(root, encoding="unicode"), LIT, [5], BT.load_truth(LIT, D / "truth"))
    assert ties(r, "Violin bar 157") == []
    assert [t["sub"] for t in r["other_end_not_loaded"]["ties"] if t["where"] == "Violin bar 157"] == ["beat 0 D5", "beat 0 D6", "beat 1 D5"]


def test_a_truth_cut_short_inside_a_system_does_not_make_its_last_answered_bar_the_systems_last():
    """His bars of p1 Flutes stop at bar 46 while the file holds bars 47 and 48 of that system: the ties of bar 46 go into bar 47, which is in the
    read, so they stay counted (before the file's own last bar was weighed, they were set aside)."""
    truth = BT.load_truth(LIT, D / "truth")
    cut = {k: [b for b in v if not (b["place"]["system"] == 1 and b["place"]["cell"] > 12)] for k, v in truth.items()}
    r = BT.score_file((D / "litolff-p1-flutes.musicxml").read_text(), LIT, [1], cut)
    assert max(b["place"]["bar"] for b in cut[(LIT, 1)] if b["place"]["system"] == 1) == "46"
    assert ties(r, "Flutes bar 46") == [("beat 0 C6", "unread"), ("beat 0 Eb6", "seen")]
    assert r["other_end_not_loaded"]["ties"] == []


def test_a_tie_that_stays_inside_the_bar_is_not_an_arc_leaving_it():
    """`_leaving_ties`: a tied note with a later note of its pitch in the same bar ties to that note, not out of the bar."""
    bar = dict(events="A4/2~ A4/2~", marks="")
    assert BT._leaving_ties(bar) == {"beat 2 A4"}          # the first A4 ties to the second, which ties out
    assert BT._leaving_ties(dict(events="A4/4~ A4/4 B4/2~", marks="")) == {"beat 2 B4"}


# ───────────────────────────── slurs ─────────────────────────────

def test_a_slur_start_at_the_end_of_the_read_and_a_stop_at_its_start_are_set_aside_and_counted():
    """Brahms p4 Flute bar 78 (last bar of the last system of p4) starts a slur that stops on p5, which is not held: not an item, not an extra,
    counted. Violin bar 59 (first bar of p4) stops a slur begun on p3, not held: counted as entering."""
    r = score("brahms-p4-flute-violin.musicxml", "brahms", [4])
    sl = r["other_end_not_loaded"]["slurs"]
    assert sorted((u["staff"], u["bar"], u["edge"]) for u in sl) == [("Flute", "78", "leaves"), ("Violin", "59", "enters"), ("Violin", "59", "enters")]
    assert not [i for i in r["items"] if i["kind"] == "slur" and i["where"].startswith("Flute bar 78")]
    assert r["other_end_not_loaded"]["n"] == len(r["other_end_not_loaded"]["ties"]) + 3
    # and it is still listed among the unpaired, marked: the unpaired line of the report leaves these out
    assert [u for u in r["unpaired_slurs"] if u["edge"]] == sl


def test_a_slur_that_crosses_to_the_next_system_of_the_read_is_counted():
    """Litolff p2 Violin I bar 63 starts a slur that stops in bar 65 = system 1 of p2, held: an item (seen, drawn blue), never set aside."""
    r = score("litolff-p2p5-violin.musicxml", LIT, [2])
    xs = [i for i in r["items"] if i["kind"] == "slur" and i["where"] == "Violin I bar 63" and i["sub"] == "slur beat 0 -> bar 65 beat 1"]
    assert len(xs) == 1 and xs[0]["verdict"] == "seen"
    assert r["other_end_not_loaded"]["slurs"] == []


# ───────────────────────────── the count is printed, never hidden ─────────────────────────────

def test_the_report_prints_the_set_aside_count_even_at_zero():
    a = score("litolff-p1-flutes.musicxml", LIT, [1])
    b = score("litolff-p1p2-flutes.musicxml", LIT, [1, 2])
    for res, n in ((a, 2), (b, 0)):
        c = BT._aside_counts(res)
        assert c["n"] == n
        text = "\n".join(BT.lines_for_report(dict(plate=LIT, pages_truth=[1], answered_bars={"1": 1}, pages_both=[1], pages_not_both=[], counts={},
                                                     off=dict(other_end_not_loaded=c), on=dict(other_end_not_loaded=c), rows=[])))
        assert "other end not loaded: %d" % n in text


def test_compare_carries_the_count_for_both_arms():
    x = (D / "litolff-p1-flutes.musicxml").read_text()
    res = BT.compare_files(x, x, LIT, [1], BT.load_truth(LIT, D / "truth"))
    assert res["off"]["other_end_not_loaded"] == res["on"]["other_end_not_loaded"] == dict(ties=2, slurs=0, n=2)
    assert not [r for r in res["rows"] if r["kind"] == "tie" and r["where"] == "Flutes bar 48"]
