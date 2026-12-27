"""ROADMAP 2.685, switch `OMR_FAR_CHORD_STEM_WALK` (built OFF; allow-list). STAGED GATHER + ADJUDICATE + EVALUATE.

THE RULE (in a musician's words): where two written heads on one stem stand beyond the staff, follow the stem from the staff's edge line,
count the lines it crosses to each head and read whether a line leaves each head at its middle or its edge; if that puts the two heads a
third apart and agrees with the readers on ONE head and not the other, the other head takes the walk's place, written blue with both places.
NEVER for a head inside the staff, never any interval but a third, never where the walk agrees with neither head or is silent on either,
never to add a head.

Every case here is a REAL judged column (CLAUDE.md rule 7): its ink cut from the page as the pipeline's Otsu split of the page's grey raster
reads it, saved in `data_far_chord_stem_walk_2685.npz` with its boxes, its staff's lines and the page's own sizes (each cut reads the same
places, edge line and stem as the whole page: checked when the fixture was made). The places are his (loss-ledger FINDINGS, Probe DF rounds
13-15): the eight the rule reads -- Litolff full size p1 Flutes 45, 46; p2 Flutes 52, 55 (55's stem leans: the follower); p7 Bassoon 209,
Flute 229; p9 Flute 288; Brahms p4 Bassoon 62 -- and right controls it must not move: Litolff p1 Flutes 43, 44, 47, p9 Flute 289 (touching,
right today), p2 Flutes 50 (a second by the walk), p5 Flute 168 (a fifth by the walk), Brahms p4 Flute 64, Bassoon 60, Violin 66.
"""
from __future__ import annotations

import json
import os
import pathlib
import unittest
from unittest import mock

import numpy as np

from tools.omr.staged import adjudicate
from tools.omr.staged import adjudicators  # noqa: F401 -- registers decisions
from tools.omr.staged import far_chord_stem_walk as FW
from tools.omr.staged.record import ABSTAIN, Log, Outcome, Q, READERS, glyph as R_glyph, page as R_page

FIX = pathlib.Path(__file__).with_name("data_far_chord_stem_walk_2685.npz")
_Z = np.load(FIX)
NAMES = sorted(k[:-len("__meta")] for k in _Z.files if k.endswith("__meta"))
MOVED = [n for n in NAMES if json.loads(str(_Z[n + "__meta"]))["tag"] == "moved"]
RIGHT = [n for n in NAMES if n not in MOVED]


def case(name):
    m = json.loads(str(_Z[name + "__meta"]))
    shp = tuple(m["shape"])
    ink = np.unpackbits(_Z[name + "__bits"])[:shp[0] * shp[1]].reshape(shp).astype(bool)
    return ink, m


def column(name):
    """the walk of one cut column, with which head each box lies on (the box says only which; `read_page` files the same)"""
    ink, m = case(name)
    r = FW.read_column(ink, m["lines"], m["boxes"], m["kind"], m["sizes"])
    if not r.get("why"):
        ks = ["b%d" % i for i in range(len(m["boxes"]))]
        r.update(marks={k: k for k in ks}, reps={k: k for k in ks},
                 mids={k: (b[1] + b[3]) / 2 for k, b in zip(ks, m["boxes"])})
    return r, m


def readers(m):
    return {"b%d" % i: v for i, v in enumerate(m["written"])}


class TestTheWalk(unittest.TestCase):
    def test_every_cut_reads_the_places_it_read_on_the_whole_page(self):
        for n in NAMES:
            r, m = column(n)
            self.assertEqual([h["place"] for h in r.get("heads") or ()], m["walk_places"], n)

    def test_the_eight_read_his_places(self):
        for n in MOVED:
            r, m = column(n)
            self.assertIsNone(r.get("why"), n)
            self.assertEqual(sorted(h["place"] for h in r["heads"]), sorted(m["his"]), n)

    def test_a_leaning_stem_is_followed_only_where_no_straight_stem_is_found(self):
        hows = {n: column(n)[0]["stem"]["how"] for n in NAMES}
        self.assertEqual(hows["litolff_p2_flutes_55"], "followed")
        self.assertEqual({h for n, h in hows.items() if n != "litolff_p2_flutes_55"}, {"straight"})

    def test_a_missing_page_size_is_silence_never_a_borrowed_size(self):
        ink, m = case("litolff_p1_flutes_45")
        r = FW.read_column(ink, m["lines"], m["boxes"], m["kind"], [s for s in m["sizes"] if (s.get("detail") or {}).get("kind") != m["kind"]])
        self.assertEqual(r["why"], FW.WHY_NO_SIZE)


class TestTheRule(unittest.TestCase):
    def test_it_moves_the_one_wrong_head_of_each_of_the_eight_to_his_place(self):
        for n in MOVED:
            r, m = column(n)
            fired = {k: FW.rule(k, r, readers(m)) for k in readers(m)}
            got = {k: v for k, v in fired.items() if v}
            self.assertEqual(len(got), 1, (n, fired))
            (k, v), = got.items()
            i = int(k[1:])
            self.assertEqual(v["readers"], m["written"][i], n)
            after = list(m["written"])
            after[i] = v["walk"]
            self.assertEqual(sorted(after), sorted(m["his"]), n)

    def test_touching_heads_follow_and_heads_apart_are_merely_best(self):
        touching = {n: FW.rule(k, column(n)[0], readers(column(n)[1]))["touching"]
                    for n in MOVED for k in readers(column(n)[1]) if FW.rule(k, column(n)[0], readers(column(n)[1]))}
        self.assertEqual({n for n, t in touching.items() if not t}, {"litolff_p2_flutes_52"})

    def test_it_moves_no_right_head(self):
        for n in RIGHT:
            r, m = column(n)
            self.assertEqual([k for k in readers(m) if FW.rule(k, r, readers(m))], [], n)

    def test_never_any_interval_but_a_third(self):
        for n in ("litolff_p2_flutes_50", "litolff_p5_flute_168"):
            r, m = column(n)
            self.assertNotEqual(abs(r["heads"][0]["place"] - r["heads"][1]["place"]), 2, n)
            wrong = {"b0": m["his"][0] - 1, "b1": m["his"][1]}           # a planted wrong head: still no move off a non-third
            self.assertIsNone(FW.rule("b0", r, wrong), n)

    def test_never_where_the_walk_agrees_with_neither_head(self):
        r, m = column("litolff_p1_flutes_45")
        self.assertIsNone(FW.rule("b0", r, {"b0": -9, "b1": -11}))

    def test_never_for_a_head_inside_the_staff_nor_to_add_or_drop_a_head(self):
        r, _m = column("litolff_p1_flutes_45")
        inside = dict(r, heads=[dict(r["heads"][0]), dict(r["heads"][1], place="in")])
        self.assertIsNone(FW.rule("b0", inside, {"b0": -5, "b1": -6}))
        self.assertIsNone(FW.rule("b0", r, {"b0": -5}))                       # one written head: never a second head added
        three = dict(r, marks=dict(r["marks"], x="x"), mids=dict(r["mids"], x=r["mids"]["b0"] + 40))
        self.assertIsNone(FW.rule("b0", three, {"b0": -5, "b1": -6, "x": -2}))  # three written heads on two: never one dropped

    def test_one_ink_mark_boxed_twice_is_one_head(self):
        # Litolff p1 Flutes 45 as the page boxed it: the lower head carries two boxes on one ink (one mark), the one that speaks for it a step
        # high; both are moved where they disagree with the walk, and a twin that agrees stays
        r, m = column("litolff_p1_flutes_45")
        r2 = dict(r, marks=dict(r["marks"], twin="b0"), reps=dict(r["reps"], b0="b0"), mids=dict(r["mids"], twin=r["mids"]["b0"] + 18))
        r2["marks"]["b0"] = "b0"
        got = FW.rule("b0", r2, {"b0": -5, "twin": -4, "b1": -6})
        self.assertEqual((got["walk"], got["readers"]), (-4, -5))
        self.assertIsNone(FW.rule("twin", r2, {"b0": -5, "twin": -4, "b1": -6}))
        # where the box that speaks for the mark agrees with the walk, its stray twin is not moved (it is not what is written)
        r3 = dict(r2, reps=dict(r2["reps"], b0="twin"))
        self.assertIsNone(FW.rule("b0", r3, {"b0": -5, "twin": -4, "b1": -6}))

    def test_two_unmarked_boxes_read_at_one_place_are_one_head(self):
        r, m = column("litolff_p2_flutes_52")
        r2 = dict(r, marks=dict(r["marks"], dup="dup"), reps=dict(r["reps"], dup="dup"), mids=dict(r["mids"], dup=r["mids"]["b1"] - 25))
        rp = {"b0": m["written"][0], "b1": m["written"][1], "dup": m["written"][1]}
        self.assertEqual(len(FW.written_heads(r2, rp)), 2)

    def test_silent_on_either_head_is_silent(self):
        r, _m = column("litolff_p1_flutes_45")
        silent = dict(r, heads=[dict(r["heads"][0]), dict(r["heads"][1], place=None)])
        self.assertIsNone(FW.rule("b0", silent, {"b0": -5, "b1": -6}))


class TestTheSwitch(unittest.TestCase):
    def test_on_by_default_a_deny_list(self):
        """Landing run 11 (2026-12-27): ON by default; only 0/false/no/off turn it off (a typo leaves it ON)."""
        for v, want in ((None, True), ("", True), ("0", False), ("off", False), ("no", False), ("yes please", True), ("1", True), ("on", True)):
            env = {} if v is None else {FW.ENV: v}
            with mock.patch.dict(os.environ, env, clear=False):
                if v is None:
                    os.environ.pop(FW.ENV, None)
                self.assertEqual(FW.enabled(), want, v)


def gathered(name):
    """GATHER on a Log holding the column's two boxes, the page's sizes and the readers' (ledger) places as written today."""
    ink, m = case(name)
    log = Log()
    pg = R_page(0)
    for s in m["sizes"]:
        d = dict(s.get("detail") or {})
        if s.get("refused"):
            log.abstain(pg, Q.PAGE_SIZE, reader=READERS.PAGE_SIZES, frame="page", reason=ABSTAIN.BELOW_THRESHOLD, **d)
        else:
            log.observe(pg, Q.PAGE_SIZE, s["value"], reader=READERS.PAGE_SIZES, frame="page", **d)
    subs = []
    for i, (b, w) in enumerate(zip(m["boxes"], m["written"])):
        g = R_glyph(0, 0, 0, 0, i)
        subs.append(g)
        log.observe(g, Q.GLYPH_BOX, ["noteheadHalf" if m["kind"] == "half" else "noteheadBlack"] + [round(v) for v in b], reader="detector",
                    frame="page", bbox_page_px=list(b))
        log.observe(g, Q.FAR_HEAD_LEDGER_POSITION, w, reader="ledger_farhead", frame="cell:0", ledger_reason="x", geometry_position=w)
    gray = np.where(ink, 0, 255).astype(np.uint8)
    summary = FW.gather_far_chord_stem_walk(log, 0, gray, {(0, 0): m["lines"]})
    return log, subs, m, summary


def decide(log, g, on):
    spec = adjudicate.REGISTRY[Q.NOTEHEAD_POSITION]
    with mock.patch.dict(os.environ, {FW.ENV: "1" if on else "0"}):     # landing run 11: "today's" arm is the switch set OFF
        return adjudicate.adjudicate_one(log, spec, g)


class TestThroughTheStages(unittest.TestCase):
    def test_gather_files_a_row_per_box_and_decides_nothing(self):
        log, subs, _m, summary = gathered("litolff_p1_flutes_45")
        self.assertEqual(summary.get("walked"), 1)
        self.assertEqual(len([g for g in subs if log.rows(Q.FAR_CHORD_STEM_WALK, g)]), 2)
        self.assertEqual(list(log.all_verdicts()) if hasattr(log, "all_verdicts") else [], [])

    def test_adjudicate_narrows_the_contested_head_walk_first_and_leaves_its_partner(self):
        for n in MOVED:
            log, subs, m, _s = gathered(n)
            log.freeze()
            out = [decide(log, g, on=True) for g in subs]
            narrowed = [v for v in out if v.outcome is Outcome.NARROWED]
            self.assertEqual(len(narrowed), 1, n)
            v = narrowed[0]
            self.assertEqual(v.reason, FW.WALK_CONTESTS_REASON, n)
            self.assertEqual([c.value for c in v.candidates][1], v.detail["readers_place"], n)
            i = subs.index(v.subject)
            self.assertEqual(sorted([v.candidates[0].value] + [m["written"][1 - i]]), sorted(m["his"]), n)
            other = out[1 - i]
            self.assertEqual((other.outcome, other.value), (Outcome.DECIDED, m["written"][1 - i]), n)

    def test_unset_the_ruling_is_todays(self):
        for n in MOVED:
            log, subs, m, _s = gathered(n)
            log.freeze()
            for g, w in zip(subs, m["written"]):
                v = decide(log, g, on=False)
                self.assertEqual((v.outcome, v.value, v.reason), (Outcome.DECIDED, w, "ledger_position"), n)

    def test_right_columns_keep_todays_ruling_with_the_switch_on(self):
        for n in RIGHT:
            log, subs, m, _s = gathered(n)
            log.freeze()
            for g, w in zip(subs, m["written"]):
                v = decide(log, g, on=True)
                self.assertEqual((v.outcome, v.value), (Outcome.DECIDED, w), n)

    def test_evaluate_writes_the_touching_third_decided_with_both_pitches_and_narrows_heads_apart(self):
        from tools.omr.staged import consequences as C
        for n in ("litolff_p1_flutes_45", "litolff_p2_flutes_52"):
            log, subs, m, _s = gathered(n)
            log.freeze()
            far = [decide(log, g, on=True) for g in subs]
            v = [x for x in far if x.outcome is Outcome.NARROWED][0]
            far_v = type("V", (), dict(outcome=v.outcome, reason=v.reason, detail=dict(v.detail), id="vrd:0"))()
            row = type("Row", (), dict(subject=v.subject))()
            with mock.patch.dict(os.environ, {FW.ENV: "1"}):
                pv = C._far_chord_walk_pitch(log, row, far_v, "treble", ())
            self.assertIsNotNone(pv, n)
            self.assertEqual(len(pv.candidates), 2, n)
            if n.endswith("_45"):
                self.assertEqual((pv.outcome, pv.reason), (Outcome.DECIDED, FW.THIRD_PITCH_REASON))
                self.assertEqual(pv.value, pv.candidates[0].value)
            else:
                self.assertEqual((pv.outcome, pv.reason), (Outcome.NARROWED, FW.NARROWED_PITCH_REASON))


if __name__ == "__main__":
    unittest.main()
