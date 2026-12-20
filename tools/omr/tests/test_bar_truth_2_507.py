"""ROADMAP 2.507 -- the score against Sean's bars names each error's FIRST LOSS, so one wrong note is counted once.

Four faults of `bar_truth` (2.475/2.485), found by five overnight traces (2.486, 2.489/2.501, 2.491, 2.498):
  CHORD PAIRING  a chord with one member unwritten paired the truth note with the chord's OTHER written member (7 of Litolff's 42 hidden
                 wrong pitches), so one missing member scored as a wrong note plus an unwritten one.
  DEPENDS ON     a tie, slash, slur end, dynamic or later accidental was counted as its own error when the note it hangs on was wrong or
                 unwritten (32 of 40 hidden ties; 9 of 15 slashes).
  SHIFTED        one early wrong event (a rest boxed over a head) moved every later note of its voice, and each note written RIGHT at the
                 shifted time scored as unwritten plus an extra (18 of Brahms p1's 26 unwritten pitches).
The CONTROLS are REAL bars of the 12-13 night export (`benchmarks/bar-truth-first-loss-2026-12/real_cases/` and 2.485's
`real_cases/`), scored against Sean's answered bars. `benchmarks/bar-truth-first-loss-2026-12/controls_2507.py` runs the same checks against
`origin/main`'s module to show each control FAILS there.
"""
import pathlib

import pytest

from tools.omr.staged import bar_truth as BT

ROOT = pathlib.Path(__file__).resolve().parents[3] / "benchmarks"
NEW, OLD = ROOT / "bar-truth-first-loss-2026-12" / "real_cases", ROOT / "bar-truth-check-2026-12" / "real_cases"

#: name -> (directory, plate, page, the bars' places (system, staff, cell))
CASES = {
    "litolff_oboes_44_45_chord_and_tie_end": (NEW, "litolff", 2, [(1, 1, 10), (1, 1, 11)]),
    "litolff_flutes_45_46_tie_start": (NEW, "litolff", 2, [(1, 0, 11), (1, 0, 12)]),
    "litolff_flutes_46_47_tie_own": (NEW, "litolff", 2, [(1, 0, 12), (1, 0, 13)]),
    "litolff_cello_bass_18_accidental_carry": (NEW, "litolff", 2, [(0, 10, 1)]),
    "litolff_viola_46_slash_note_unwritten": (OLD, "litolff", 2, [(1, 9, 12)]),
    "brahms_bassoon_11": (OLD, "brahms", 1, [(0, 3, 3)]),
    "brahms_flute_9_blue_word": (OLD, "brahms", 1, [(0, 0, 1)]),
}


def items_of(mod, name):
    d, plate, page, places = CASES[name]
    r = mod.score_file((d / (name + ".xml")).read_text(), plate, [page])
    return [i for i in r["items"] if (i["system"], i["staff"], i["cell"]) in places]


def one(items, kind, sub, cell=None):
    got = [i for i in items if i["kind"] == kind and i["sub"] == sub and (cell is None or i["cell"] == cell)]
    assert len(got) == 1, (kind, sub, cell, [(i["kind"], i["sub"], i["cell"]) for i in items if i["kind"] == kind])
    return got[0]


def key(i):
    return list(BT._ikey(i))


def check_case(mod, name):
    """The failures of one control against `mod` ([] = it holds). Shared with controls_2507.py, which runs it against the old module."""
    its = items_of(mod, name)
    bad = []
    try:
        if name == "litolff_oboes_44_45_chord_and_tie_end":
            eb = one(its, "pitch", "beat 0 Eb5", 11)
            g = one(its, "pitch", "beat 0 G5", 11)
            tie = one(its, "tie", "beat 0 Eb5", 10)
            if eb["verdict"] != "unread":
                bad.append("the missing chord member must be unwritten, not a wrong note: %s" % eb["verdict"])
            if g["verdict"] != "right":
                bad.append("the written member keeps its own pitch: %s" % g["verdict"])
            if eb.get("loss") != "chord member missing":
                bad.append("first loss of the missing member: %s" % eb.get("loss"))
            if tie.get("root") != key(eb):
                bad.append("the tie that ends on the missing member hangs on it: %s" % tie.get("root"))
        elif name == "litolff_flutes_45_46_tie_start":
            p = one(its, "pitch", "beat 0 C6", 11)
            tie = one(its, "tie", "beat 0 C6", 11)
            if tie.get("root") != key(p) or tie.get("loss") != "note one step off":
                bad.append("the tie leaving a wrong note hangs on it: %s %s" % (tie.get("root"), tie.get("loss")))
        elif name == "litolff_flutes_46_47_tie_own":
            tie = one(its, "tie", "beat 0 C6", 12)
            if tie["verdict"] == "right" or tie.get("root") != key(tie) or tie.get("loss") != "tie's own":
                bad.append("never: a tie between two right notes is its own loss: %s %s" % (tie["verdict"], tie.get("root")))
        elif name == "litolff_cello_bass_18_accidental_carry":
            first = one(its, "pitch", "beat 0.5 B2", 1)
            for sub in ("beat 1 B2", "beat 1.5 B2"):
                later = one(its, "pitch", sub, 1)
                if later.get("root") != key(first):
                    bad.append("%s repeats the unbound flat of beat 0.5: root %s" % (sub, later.get("root")))
        elif name == "litolff_viola_46_slash_note_unwritten":
            sl = [i for i in its if i["kind"] == "slash" and i["verdict"] != "right"]
            n_hang = [i for i in sl if i["root"] != key(i)]
            n_own = [i for i in sl if i["root"] == key(i)]
            if not n_hang or n_own:
                bad.append("a slash on an unwritten chord member hangs on the member: hang %d own %d" % (len(n_hang), len(n_own)))
        elif name == "brahms_bassoon_11":
            un = [i for i in its if i["kind"] == "pitch" and i["verdict"] == "unread"]
            roots = {tuple(i["root"]) for i in its if i["kind"] in ("pitch", "value") and i["verdict"] != "right"}
            if sum(1 for i in un if i.get("via") == "shifted") != 5 or len(un) != 5:
                bad.append("the 5 notes written right one beat late are shifted, not unwritten: %d of %d" % (
                    sum(1 for i in un if i.get("via") == "shifted"), len(un)))
            if len(roots) != 1:
                bad.append("one early event (the rest boxed over the first head) is the one first loss of the bar's notes: %d roots" % len(roots))
            else:
                r = BT._ikey(one(its, "pitch", "beat 0 B3"))
                if next(iter(roots)) != r or one(its, "pitch", "beat 0 B3")["loss"] != "note written as a rest":
                    bad.append("the root is the head written as a rest")
        elif name == "brahms_flute_9_blue_word":
            dyn = [i for i in its if i["kind"] == "mark:dynamic" and i["verdict"] != "right" and i["sub"].startswith("p #")]
            if not dyn:
                bad.append("the bar's lost p is not in the items")
            for i in dyn:
                ev = [j for j in its if j["kind"] in ("pitch", "rest") and j.get("t") == i["t"]]
                if not ev or any(j["verdict"] == "right" for j in ev) or i["root"] == key(i):
                    bad.append("a dynamic on a wrong or unwritten event hangs on it: %s" % i["sub"])
    except (AssertionError, KeyError) as e:      # the old module has no `root`, `loss` or `t`: a control that cannot hold fails here
        bad.append("%s: %s" % (type(e).__name__, e))
    return bad


@pytest.mark.parametrize("name", sorted(CASES))
def test_real_case(name):
    assert check_case(BT, name) == []


def test_the_chord_member_pairs_by_pitch_first():
    its = items_of(BT, "litolff_oboes_44_45_chord_and_tie_end")
    assert one(its, "pitch", "beat 0 G5", 11)["verdict"] == "right"
    assert one(its, "value", "beat 0 G5", 11)["verdict"] == "right"


def test_pitch_distance_reads_steps_and_accidentals():
    assert BT.pitch_distance("Bb3", "B3") == (0, 1)       # an accidental only
    assert BT.pitch_distance("C4", "B3") == (1, 1)
    assert BT.pitch_distance("Eb5", "G5")[0] == 2
    assert BT.pitch_distance("a rest", "G5") == (99, 99)


def test_first_losses_count_each_root_once():
    its = items_of(BT, "brahms_bassoon_11")
    fl = BT.first_losses(its)
    bad = [i for i in its if i["verdict"] != "right"]
    assert sum(v["hidden"] + v["marked"] for v in fl.values()) < len(bad) / 2
    assert fl["note written as a rest"]["marked"] == 1        # this bar's red mark: nothing hidden
    assert fl["note written as a rest"]["hangs"] >= 8


def test_a_file_the_scorer_cannot_pair_still_ranks():
    r = BT.score_file((OLD / "brahms_bassoon_11.xml").read_text(), "brahms", [1])
    assert BT.ranking_lines(r["items"])[0].startswith("  FIRST LOSSES")


def test_compare_rows_survive_an_item_with_no_where():
    a = [dict(kind="natural", page=1, system=0, staff=0, cell=0, sub="tile 1", verdict="right", flag="plain")]
    b = [dict(kind="natural", page=1, system=0, staff=0, cell=0, sub="tile 1", verdict="wrong", flag="plain")]
    rows = BT.compare_items(a, b)["rows"]
    assert rows[0]["move"] == "right->wrong"
