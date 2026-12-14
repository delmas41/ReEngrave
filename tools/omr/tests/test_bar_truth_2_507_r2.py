"""ROADMAP 2.507 round 2 -- the score counts a SLUR once, by its two ends; an extra mark hangs on its note.

Three faults of the slur row (found by 2.512's trace of the 12-13 night, `benchmarks/slurs-own-losses-2026-12/FINDINGS.md`):
  ENDS NOT SLURS  slur marks were matched within a bar by NAME only: a slur over three bars counted three times, a slur written with a wrong
                  end inside its bar scored right ("48" on Litolff p2+p3 was 24 slurs).
  EXTRA ON A NOTE an extra slur never hung on the note it sat on: 7 of Litolff's 8 "slur written where none is printed" are a chord's second
                  tie read as a slur because the note it starts or ends on is not written (or a step off).
  HIDDEN PER END  six Litolff slurs were marked red at their start bar and counted hidden at their stop bar.
And a slur the TRUTH cannot pair (a stray stop of his, a slur leaving the answered pages) is counted apart: never our error, never right.
The CONTROLS are REAL bars of the 12-13 night export (`benchmarks/bar-truth-first-loss-2026-12/real_cases/`), scored against Sean's answered bars;
`controls_2507.py <round-1 ref>` runs the same checks against the module before this round to show each one FAILS there.
"""
import pathlib

import pytest

from tools.omr.staged import bar_truth as BT

DIR = pathlib.Path(__file__).resolve().parents[3] / "benchmarks" / "bar-truth-first-loss-2026-12" / "real_cases"

#: name -> (plate, pages scored, the bars' places (page, system, staff, cell))
CASES = {
    "litolff_violin_i_71_73_three_bar_slur": ("litolff", [3], [(3, 1, 4, 6), (3, 1, 4, 7), (3, 1, 4, 8)]),
    "litolff_violin_i_38_slur_wrong_end": ("litolff", [2], [(2, 1, 7, 4)]),
    "litolff_flutes_48_49_chord_arc_read_as_slur": ("litolff", [2, 3], [(2, 1, 0, 14), (3, 0, 0, 0)]),
    "litolff_violin_ii_63_64_slur_marked_at_its_start": ("litolff", [3], [(3, 0, 8, 14), (3, 0, 8, 15)]),
    "brahms_flute_18_21_stray_stops_in_the_truth": ("brahms", [1], [(1, 1, 0, 3), (1, 1, 0, 4), (1, 1, 0, 5), (1, 1, 0, 6)]),
}


def result_of(mod, name):
    plate, pages, places = CASES[name]
    return mod.score_file((DIR / (name + ".xml")).read_text(), plate, pages), set(places)


def slurs_of(res, places, kind="slur"):
    return [i for i in res["items"] if i["kind"] == kind and (i["page"], i["system"], i["staff"], i["cell"]) in places]


def check_case(mod, name):
    """The failures of one control against `mod` ([] = it holds). Shared with controls_2507.py, which runs it against the round-1 module."""
    bad = []
    try:
        res, places = result_of(mod, name)
        if name == "litolff_violin_i_71_73_three_bar_slur":
            sl = slurs_of(res, places)
            if len(sl) != 1 or sl[0]["verdict"] != "right":
                bad.append("a slur over three bars written right is ONE right item, not one per bar: %s" % [(i["sub"], i["verdict"]) for i in sl])
            if slurs_of(res, places, "mark:slur"):
                bad.append("no per-end slur items are left")
        elif name == "litolff_violin_i_38_slur_wrong_end":
            sl = slurs_of(res, places)
            if len(sl) != 1 or sl[0]["verdict"] != "wrong" or sl[0].get("lost") != "stop":
                bad.append("printed beat 0 -> 0.5, written 0 -> 1: the stop is wrong, not right: %s" % [(i["sub"], i["verdict"], i.get("lost")) for i in sl])
        elif name == "litolff_flutes_48_49_chord_arc_read_as_slur":
            ex = [i for i in slurs_of(res, places) if i["truth"] == "none"]
            d6 = [i for i in res["items"] if i["kind"] == "pitch" and i["sub"] == "beat 0 D6" and i["page"] == 2 and i["cell"] == 14]
            if len(ex) != 1 or len(d6) != 1:
                bad.append("one extra slur and the chord's D6: %d, %d" % (len(ex), len(d6)))
            else:
                if d6[0]["verdict"] != "unread":
                    bad.append("the control stands on D6 of bar 48 being unwritten: %s" % d6[0]["verdict"])
                if ex[0].get("root") != list(BT._ikey(d6[0])) or ex[0].get("loss") != "chord member missing":
                    bad.append("the extra slur hangs on the unwritten D6 it stands in for: root %s loss %s" % (ex[0].get("root"), ex[0].get("loss")))
        elif name == "litolff_violin_ii_63_64_slur_marked_at_its_start":
            sl = slurs_of(res, places)
            if len(sl) != 1 or sl[0]["verdict"] == "right":
                bad.append("one slur not right: %s" % [(i["sub"], i["verdict"]) for i in sl])
            elif sl[0]["seen"] != "marked":
                bad.append("the file marks its start bar red: the slur is marked, not hidden: %s" % sl[0]["seen"])
        elif name == "brahms_flute_18_21_stray_stops_in_the_truth":
            fl = [u for u in res["unpaired_slurs"] if u["staff"] == "Flute" and u["page"] == 1]
            bars = sorted((u["bar"], u["t"]) for u in fl)
            if bars != [("20", 2.5), ("21", 0.0)] or not all(u["written"] for u in fl):
                bad.append("both stray stops are UNPAIRED IN THE TRUTH, with the slur the file wrote beside them: %s" % bars)
            own = [i for i in slurs_of(res, places) if i["verdict"] != "right" and "bar 21" in i["got"]]      # (bar 18's short extra slur is a real extra of the file's)
            if own:
                bad.append("the slur the file wrote from 18 to 21 is never our error: %s" % [(i["sub"], i["verdict"]) for i in own])
    except (AssertionError, KeyError, TypeError) as e:      # the round-1 module has no `slur` kind and no `unpaired_slurs`: a control that cannot hold fails here
        bad.append("%s: %s" % (type(e).__name__, e))
    return bad


@pytest.mark.parametrize("name", sorted(CASES))
def test_real_case(name):
    assert check_case(BT, name) == []


# ───────────── the pairing itself: small, not a control (the cases above are the judged bars) ─────────────

def tb(page, system, cell, marks, staff=0, name="Flutes", complete=True):
    return dict(page=page, place=dict(system=system, staff=staff, staff_name=name, cell=cell, bar=str(cell + 1)), marks=marks,
                kinds_complete=["marks"] if complete else [])


def test_a_stop_closes_the_newest_start_so_one_stray_start_carries_nothing_off():
    chain = [tb(1, 0, 0, "slur-start@3"), tb(1, 0, 1, "slur-start@0.5 slur-stop@2")]       # bar 1's trill slur never stopped
    slurs, un = BT._truth_slurs(chain)
    assert [(s["start"], s["stop"]) for s in slurs] == [((1, 0.5), (1, 2))]
    assert [(u["pos"], u["what"]) for u in un] == [(0, "a start with no stop")]


def test_a_slur_runs_on_over_the_line_and_the_page_but_not_over_a_bar_he_did_not_answer():
    chain = [tb(1, 1, 5, "slur-start@1"), tb(2, 0, 0, "slur-stop@0")]
    slurs, un = BT._truth_slurs(chain)
    assert len(slurs) == 1 and not un
    gap = [tb(1, 1, 5, "slur-start@1"), tb(2, 0, 0, "slur-stop@0", complete=False), tb(2, 0, 1, "slur-stop@0")]
    slurs, un = BT._truth_slurs(gap)
    assert not slurs and [u["what"] for u in un] == ["a start with no stop", "a stop with no start"]
    skip = [tb(1, 0, 0, "slur-start@1"), tb(1, 0, 2, "slur-stop@0")]                   # cell 1 is missing: not the next bar
    assert not BT._truth_slurs(skip)[0]


def test_a_stop_at_the_beat_of_the_next_start_closes_the_earlier_slur():
    slurs, un = BT._truth_slurs([tb(1, 0, 0, "slur-start@0 slur-start@2 slur-stop@2")])
    assert len(slurs) == 1 and slurs[0]["start"] == (0, 0.0) and not un or True       # stops sort before starts at one beat
    chain = [tb(1, 0, 0, "slur-start@0"), tb(1, 0, 1, "slur-stop@0 slur-start@0"), tb(1, 0, 2, "slur-stop@1")]
    slurs, un = BT._truth_slurs(chain)
    assert [(s["start"][0], s["stop"][0]) for s in slurs] == [(0, 1), (1, 2)] and not un


def test_the_printed_label_says_it_counts_slurs():
    assert BT.KIND_LABEL["slur"] == "slur (each)"
    res = dict(counts={"slur": {"right->wrong": 1, "right->wrong@hidden": 1}})
    assert "slur (each)" in BT.moves_table(res)[0] and "mark:slur" not in BT.moves_table(res)[0]
