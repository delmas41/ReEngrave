"""ROADMAP 2.679 -- the note journey (`tools.omr.staged.note_journey`): every note of Sean's answered bars followed through every stage.

The fixture `data_note_journey_2_679/litolff3` is CUT FROM A REAL READ (`note_journey cut`: the 2026-12-26 night record of the full-size
Litolff, page 3 -- Clarinet 101, Violin 101, Bassoon 111, Oboe 88-90, Horn 87, Flute 91), never drawn: the written file's measures, the
detector's boxes, the symbols, the page's rows at those bars and his truth of them. Each control below is shown FAILING where it should.
"""
import copy
import gzip
import json
import pathlib
import re
import tempfile
import unittest

from tools.omr.staged import note_journey as NJ
from tools.omr.staged import reach

D = pathlib.Path(__file__).parent / "data_note_journey_2_679" / "litolff3"
DB = D.parent / "brahms4"
PLATE, PAGE = "litolff-fullsize", 3


def _truth():
    return {(PLATE, PAGE): json.loads((D / "truth.json").read_text())}


class _Built(unittest.TestCase):
    """The fixture's table, built once."""

    @classmethod
    def setUpClass(cls):
        cls.W = NJ.Written(D / "read", PLATE, [PAGE], truth=_truth())
        cls.R = NJ.load_rows(NJ.rows_path(D / "read", PAGE))
        cls.rows, cls.extras = NJ.page_rows(cls.W, cls.R, PAGE)

    def note(self, who, bar, beat, pitch):
        hit = [r for r in self.rows if r["instrument"] == who and str(r["bar"]) == str(bar) and abs(r["beat"] - beat) < 1e-6 and r["his"]["pitch"] == pitch]
        self.assertEqual(len(hit), 1, "%s bar %s beat %s %s: %d rows" % (who, bar, beat, pitch, len(hit)))
        return hit[0]


class TestEveryNoteHasARow(_Built):
    """Control 5: nothing silently skipped."""

    def test_one_row_per_note_of_his(self):
        his = sum(len(NJ.his_notes(b)) for b in _truth()[(PLATE, PAGE)])
        self.assertGreater(his, 20)
        self.assertEqual(len(self.rows), his)
        self.assertEqual(len({NJ.key_of(r) for r in self.rows}), his)

    def test_every_row_has_five_judged_cells_per_answer_and_a_story(self):
        for r in self.rows:
            for a in NJ.ANSWERS:
                self.assertEqual([st for st in NJ.STAGES if r[a][st]["j"] in NJ.JUDGEMENTS], list(NJ.STAGES))
                self.assertTrue(r["story"][a])

    def test_a_scorer_item_with_no_note_of_his_raises(self):
        W = copy.copy(self.W)
        ghost = dict(next(i for i in self.W.items if i["kind"] == "pitch"), sub="beat 99 C9", t=99.0, truth="C9")
        W.items = list(self.W.items) + [ghost]
        with self.assertRaises(NJ.Unplaced):
            NJ.page_rows(W, self.R, PAGE)

    def test_a_verdict_no_stage_claims_raises(self):
        mark = next(r["mark"] for r in self.rows if r["mark"])
        R = NJ.load_rows(NJ.rows_path(D / "read", PAGE))
        R.ver[mark].append(dict(id="vrd:99999999", subject=mark, quantity="pitch", outcome="decided", value="C4", decider="a_rule_nobody_registered", reason="x"))
        NJ._STAGE.pop("a_rule_nobody_registered", None)
        with self.assertRaises(NJ.Unplaced):
            NJ.page_rows(self.W, R, PAGE)

    def test_extras_are_counted_not_dropped(self):
        scorer_extras = sum(1 for i in self.W.items if i["kind"] == "extra" and i["page"] == PAGE)
        self.assertEqual(len(self.extras), scorer_extras)


class TestReconcile(_Built):
    """Control 1: the table's own reading of the written file equals the bar-truth scorer's, note by note."""

    def test_reconciles(self):
        self.assertEqual(NJ.reconcile(self.rows, self.extras, self.W.items, PAGE), [])
        self.assertEqual({k: v for k, v in NJ.totals(self.rows, self.extras).items() if v}, {k: v for k, v in NJ.scorer_totals(self.W.items, PAGE).items() if v})

    def test_fails_when_the_scorer_says_otherwise(self):
        rows = copy.deepcopy(self.rows)
        r = next(x for x in rows if x["scorer"]["pitch"] == "right")
        r["scorer"]["pitch"] = "wrong"
        bad = NJ.reconcile(rows, self.extras, self.W.items, PAGE)
        self.assertEqual(len(bad), 1)
        self.assertIn("%s bar %s" % (r["instrument"], r["bar"]), bad[0])

    def test_fails_when_the_written_note_on_the_mark_is_another_pitch(self):
        W = copy.copy(self.W)
        r = next(x for x in self.rows if x["scorer"]["pitch"] == "right" and x["mark"] in self.W.notes)
        W.notes = dict(self.W.notes)
        W.notes[r["mark"]] = dict(self.W.notes[r["mark"]], pitch="C9")
        rows, extras = NJ.page_rows(W, self.R, PAGE)
        bad = NJ.reconcile(rows, extras, W.items, PAGE)
        self.assertTrue(any("pitch -- table wrong" in b and "scorer right" in b for b in bad), bad)
        self.assertTrue(any("pitch right" in b or "pitch wrong" in b for b in bad if ": table " in b), bad)


class TestTheOtherPublisher(unittest.TestCase):
    """A second fixture, cut from the Brahms read (page 4: Violin 67-68, Bassoon 62, Clarinet 69, Cello 60, Contrabass 61-62)."""

    @classmethod
    def setUpClass(cls):
        cls.truth = {("brahms", 4): json.loads((DB / "truth.json").read_text())}
        cls.W = NJ.Written(DB / "read", "brahms", [4], truth=cls.truth)
        cls.R = NJ.load_rows(NJ.rows_path(DB / "read", 4))
        cls.rows, cls.extras = NJ.page_rows(cls.W, cls.R, 4)

    def note(self, who, bar, beat, pitch, staff=None):
        hit = [r for r in self.rows if r["instrument"] == who and str(r["bar"]) == str(bar) and abs(r["beat"] - beat) < 1e-6 and r["his"]["pitch"] == pitch
               and (staff is None or r["staff"] == staff)]
        self.assertEqual(len(hit), 1, "%s bar %s beat %s %s: %d rows" % (who, bar, beat, pitch, len(hit)))
        return hit[0]

    def test_reconciles_and_every_note_has_a_row(self):
        self.assertEqual(len(self.rows), sum(len(NJ.his_notes(b)) for b in self.truth[("brahms", 4)]))
        self.assertEqual(NJ.reconcile(self.rows, self.extras, self.W.items, 4), [])

    def test_a_chord_note_written_shorter_than_the_chords_first_note_is_explained_not_hidden(self):
        # `bar_truth.written_events` reads a chord's length off its FIRST note; this note of the chord is written a quarter where his is
        # a dotted quarter. The row keeps what the written note says, and the difference is listed with its reason.
        r = self.note("Violin", 67, 1.5, "D4", staff=9)                              # the first violins (both violin staves are named Violin)
        y = r["length"]["EXPORT"]
        self.assertEqual((y["as"], r["scorer"]["value"], y["written"]), ("wrong", "right", 1.0))
        self.assertIn("first note", y["explained"])
        self.assertEqual(len(NJ.explained(self.rows)), 3)
        rows = copy.deepcopy(self.rows)
        for q in rows:
            q["length"]["EXPORT"].pop("explained", None)                            # the control failing: unexplained, it is a difference
        self.assertEqual(len([b for b in NJ.reconcile(rows, self.extras, self.W.items, 4) if ": length -- table wrong" in b]), 3)

    def test_the_ledger_count_overrules_the_heads_place_against_the_staff(self):
        r = self.note("Bassoon", 62, 0.0, "Db4")
        g = {x["quantity"]: x.get("j") for x in r["pitch"]["GATHER"]["place"]["readers"] if x.get("j") in (NJ.RIGHT, NJ.WRONG)}
        self.assertEqual(g["notehead_staff_position_ink"], NJ.RIGHT)
        self.assertEqual(g["far_head_ledger_position"], NJ.WRONG)
        self.assertEqual(NJ.cause_pitch(r)[0], "the head's place: a reader had it, another reader's place was taken (a far note, on ledger lines)")

    def test_a_sign_held_over_the_barline_is_carried_by_the_exporter_only(self):
        r = self.note("Contrabass", 62, 0.0, "Fb4")
        self.assertEqual(r["inputs"]["sign_kind"], "tied")
        self.assertEqual((r["pitch"]["INFER"]["j"], r["pitch"]["EXPORT"]["j"]), (NJ.WRONG, NJ.RIGHT))
        self.assertIn("tie_carries", " ".join(r["pitch"]["EXPORT"].get("guess_rules") or []) + str(r["changes"]["pitch"]))

    def test_agrees_with_trace(self):
        rec = NJ.record_of_rows(NJ.rows_path(DB / "read", 4))
        for r in self.rows:
            if r["mark"]:
                self.assertEqual(NJ.agree_with_trace(r, rec), [], NJ.key_of(r))


class TestKnownCases(_Built):
    """Control 3: the probes' stories (ledger FINDINGS, PROBE DG rounds 2-3), re-found from the rows."""

    def test_clarinet_101_the_natural_is_read_from_its_ink_and_written_second(self):
        r = self.note("Clarinet", 101, 0.5, "B4")
        self.assertEqual(r["inputs"]["sign_kind"], "printed")
        g = r["pitch"]["GATHER"]
        self.assertEqual(g["place"]["j"], NJ.RIGHT)
        right = {(x["reader"], x["quantity"]) for x in g["sign"]["readers"] if x.get("j") in (NJ.RIGHT, NJ.OPEN_WITH)}
        self.assertIn(("ink_shape_layer", "sign_before_note_ink"), right)        # the page's own sign shapes (2.653)
        self.assertIn(("cv_stroke", "sign_own_ink"), right)                       # the sign read by its own ink (2.638)
        self.assertEqual(r["pitch"]["ADJUDICATE"]["j"], NJ.OPEN_WITH)
        self.assertEqual(r["pitch"]["EVALUATE"]["text"], "Bb4")                    # the key rule files the spelling as decided
        x = r["pitch"]["EXPORT"]
        self.assertEqual((x["written"], x["colour"], x["j"]), ("Bb4", "blue", NJ.OPEN_WITH))
        self.assertIn("B4", x["candidates"])
        self.assertEqual(r["story"]["pitch"], "his answer among the candidates at ADJUDICATE, another written")
        self.assertEqual(r["first"]["pitch"]["right"], None)
        self.assertEqual(r["first"]["pitch"]["among"], "GATHER")

    def test_clarinet_101_the_second_b_hangs_on_the_first(self):
        r = self.note("Clarinet", 101, 1.5, "B4")
        self.assertEqual(r["inputs"]["sign_kind"], "carried")
        self.assertEqual(tuple(r["hangs_on"]), NJ.key_of(self.note("Clarinet", 101, 0.5, "B4")))

    def test_violin_101_two_readers_have_the_natural_and_the_stroke_readers_flat_is_tied(self):
        r = self.note("Violin", 101, 0.5, "A5")
        g = r["pitch"]["GATHER"]["sign"]
        self.assertIn(("ink_shape_layer", NJ.RIGHT), {(x["reader"], x.get("j")) for x in g["readers"]})
        self.assertIn(("detector", NJ.RIGHT), {(x["reader"], x.get("j")) for x in g["readers"]})
        self.assertIn(("cv_stroke", NJ.WRONG), {(x["reader"], x.get("j")) for x in g["readers"]})
        a = r["pitch"]["ADJUDICATE"]
        self.assertEqual(a["sign"]["tied"], ["b"])
        lost = [c for c in r["changes"]["pitch"] if c["j_from"] == NJ.OPEN_WITH and c["j_to"] == NJ.WRONG]
        self.assertEqual([(c["stage"], c["by"]) for c in lost], [("ADJUDICATE", "adjudicate_accidental_owner")])
        self.assertEqual(r["pitch"]["EXPORT"]["written"], "Ab5")

    def test_bassoon_111_the_clef_change_inside_the_line(self):
        r = self.note("Bassoon", 111, 0.0, "Eb4")
        self.assertEqual(r["pitch"]["EVALUATE"]["j"], NJ.OPEN_WITH)                # E4 (tenor) is one of the three places
        self.assertEqual(r["pitch"]["INFER"]["j"], NJ.WRONG)
        self.assertIn("clef", NJ.cause_pitch(r)[0])

    def test_an_unread_ledger_count_is_not_an_unread_clef(self):
        r = copy.deepcopy(self.note("Bassoon", 111, 0.0, "Eb4"))
        r["final"] = dict(r["final"], reasons=["position_and_clef_ledger_unread"], place=NJ.OPEN_WITH)
        r.pop("input_cause", None)
        self.assertEqual(NJ.cause_pitch(r)[0], "the head's place: a far note whose ledger lines were not counted, the place left open")

    def test_a_right_note_is_right_all_the_way(self):
        r = self.note("Clarinet", 101, 0.0, "G4")
        self.assertEqual([r[a][st]["j"] for a in NJ.ANSWERS for st in NJ.STAGES], [NJ.RIGHT] * 15)
        self.assertEqual(r["story"], {"exists": "right all the way", "pitch": "right all the way", "length": "right all the way"})
        self.assertEqual(r["changes"], {"pitch": [], "length": [], "exists": []})

    def test_a_far_note_two_readers_disagree_and_the_ledger_count_is_taken(self):
        r = self.note("Flute", 91, 0.0, "Eb6")
        g = r["pitch"]["GATHER"]["place"]
        self.assertEqual(g["j"], NJ.OPEN_WITH)
        # The readers are DERIVED from the declared `wants` of the place decisions. Since ROADMAP 2.685 (landing run 11, 2026-12-27)
        # `adjudicate_notehead_position` also declares `Q.NOTEHEAD_STAFF_POSITION` (the box-place row it reads for the stem walk), so the
        # GATHER place reader at this head is shown and judged too -- WRONG here, as its ink twin is.
        self.assertEqual({x["quantity"]: x.get("j") for x in g["readers"] if x.get("j") in (NJ.RIGHT, NJ.WRONG)},
                         {"notehead_staff_position": NJ.WRONG, "notehead_staff_position_ink": NJ.WRONG,
                          "far_head_ledger_position": NJ.RIGHT, "far_head_owner_ledger": NJ.RIGHT})
        self.assertEqual(r["first"]["pitch"]["right"], "ADJUDICATE")
        self.assertEqual(r["story"]["pitch"], "open or unread at GATHER, settled right at ADJUDICATE")


class TestStagesAreThePipelinesOwn(_Built):
    """Control 2: every row the table shows at a note's mark is in `trace.trace` of that mark, under the same stage."""

    def test_agrees_with_trace_on_every_note_of_the_fixture(self):
        rec = NJ.record_of_rows(NJ.rows_path(D / "read", PAGE))
        checked = 0
        for r in self.rows:
            if r["mark"]:
                self.assertEqual(NJ.agree_with_trace(r, rec), [], NJ.key_of(r))
                checked += 1
        self.assertGreater(checked, 20)

    def test_fails_when_a_row_is_shown_under_another_stage(self):
        rec = NJ.record_of_rows(NJ.rows_path(D / "read", PAGE))
        r = copy.deepcopy(self.note("Clarinet", 101, 0.5, "B4"))
        step = r["pitch"]["EVALUATE"]["steps"][0]
        step["stage"] = "INFER"
        bad = NJ.agree_with_trace(r, rec)
        self.assertEqual(len(bad), 1)
        self.assertIn("under INFER, the trace under EVALUATE", bad[0])

    def test_fails_when_the_table_drops_a_verdict(self):
        rec = NJ.record_of_rows(NJ.rows_path(D / "read", PAGE))
        r = copy.deepcopy(self.note("Clarinet", 101, 0.5, "B4"))
        gone = r["pitch"]["EVALUATE"]["steps"].pop()
        bad = NJ.agree_with_trace(r, rec)
        self.assertTrue(any(gone["id"] in b and "the table does not show it" in b for b in bad), bad)

    def test_the_stage_map_is_traces(self):
        from tools.omr.staged import trace as T
        for v in (x for vs in self.R.ver.values() for x in vs):
            self.assertEqual(NJ.stage_of(v["decider"]), T.stage_of_decider(v["decider"]))


class TestCompare(_Built):
    """Control 4 in small: ONE decided value changed in a copy of the rows -> compare names that note at that stage and no other."""

    def test_same_table_nothing_moves(self):
        self.assertEqual(NJ.compare(self.rows, self.rows)["moved"], [])

    def test_one_planted_verdict_moves_one_note_at_its_stage(self):
        target = self.note("Clarinet", 101, 0.0, "G4")
        R = NJ.load_rows(NJ.rows_path(D / "read", PAGE))
        v = [x for x in R.ver[target["mark"]] if x["quantity"] == "pitch" and x["outcome"] == "decided"][-1]
        self.assertEqual(NJ.stage_of(v["decider"]), "EVALUATE")
        v["value"] = "A4"                                                           # the planted fault
        rows, _ = NJ.page_rows(self.W, R, PAGE)
        c = NJ.compare(self.rows, rows)
        self.assertEqual([tuple(m["key"]) for m in c["moved"]], [NJ.key_of(target)])
        d = c["moved"][0]["diff"]
        self.assertEqual(set(d), {"pitch"})
        self.assertEqual(d["pitch"]["first_stage"], "EVALUATE")
        self.assertEqual(d["pitch"]["stages"], ["EVALUATE", "INFER"])              # INFER carries EVALUATE's answer; the file was not written again
        self.assertEqual(d["pitch"]["story_b"], "wrong at EVALUATE, put right at EXPORT")

    def test_a_detectors_confidence_figure_is_not_a_change_of_story(self):
        rows = copy.deepcopy(self.rows)
        cell = rows[0]["exists"]["GATHER"]
        self.assertIn("(confidence ", cell["text"])
        cell["text"] = re.sub(r"\(confidence [^)]*\)", "(confidence 0.123...)", cell["text"])
        self.assertEqual(NJ.compare(self.rows, rows)["moved"], [])
        cell["text"] = cell["text"].replace("boxed ", "boxed and doubted ")           # ... and any other word is
        self.assertEqual(len(NJ.compare(self.rows, rows)["moved"]), 1)

    def test_the_tally_says_which_way_the_file_moved(self):
        target = self.note("Clarinet", 101, 0.0, "G4")
        rows = copy.deepcopy(self.rows)
        r = next(q for q in rows if NJ.key_of(q) == NJ.key_of(target))
        r["pitch"]["EXPORT"]["j"] = NJ.WRONG
        text = NJ.render_compare(NJ.compare(self.rows, rows))
        self.assertIn("right in A's file, not right in B's", text)
        self.assertIn("first differs at EXPORT", text)

    def test_a_note_in_one_read_only_is_listed(self):
        c = NJ.compare(self.rows, self.rows[1:])
        self.assertEqual(len(c["only_a"]), 1)


class TestTheWordsOfARow(_Built):
    def test_note_opens_in_plain_words(self):
        text = NJ.render_note(self.note("Clarinet", 101, 0.5, "B4"))
        first = text.splitlines()[:2]
        self.assertIn("Clarinet, bar 101, beat 0.5", first[0])
        self.assertIn("his note is B4", first[0])
        self.assertNotIn("glyph/", "".join(first))
        self.assertNotIn("adjudicate_", "".join(first))
        for st in NJ.STAGES:
            self.assertIn(st, text)

    def test_summary_and_analysis_run(self):
        text = NJ.analyse(self.rows, self.extras)
        self.assertIn("THE FUNNEL, pitch", text)
        self.assertIn("BY FIRST CAUSE", text)
        self.assertIn("RECONCILED with bar_truth: yes", NJ.summary(self.rows, self.extras, [], "fixture"))


class TestJudgingAndStories(unittest.TestCase):
    def cells(self, *js):
        return {st: {"j": j} for st, j in zip(NJ.STAGES, js)}

    def test_judge_set(self):
        self.assertEqual(NJ.judge_set(["A4"], "A4", True), NJ.RIGHT)
        self.assertEqual(NJ.judge_set(["A4"], "B4", True), NJ.WRONG)
        self.assertEqual(NJ.judge_set(["A4", "B4"], "B4", False), NJ.OPEN_WITH)
        self.assertEqual(NJ.judge_set(["A4", "C5"], "B4", False), NJ.OPEN_WITHOUT)
        self.assertEqual(NJ.judge_set([], "B4", False), NJ.SILENT)
        self.assertEqual(NJ.judge_set(["B4"], "B4", False), NJ.OPEN_WITH)          # one candidate, not decided: still open

    def test_stories(self):
        R, O, X, W, S = NJ.RIGHT, NJ.OPEN_WITH, NJ.OPEN_WITHOUT, NJ.WRONG, NJ.SILENT
        self.assertEqual(NJ.story("pitch", self.cells(R, R, R, R, R), []), "right all the way")
        self.assertEqual(NJ.story("pitch", self.cells(S, S, S, S, S), []), "never seen")
        self.assertEqual(NJ.story("pitch", self.cells(R, R, W, W, W), []), "right at ADJUDICATE, lost at EVALUATE")
        self.assertEqual(NJ.story("pitch", self.cells(R, R, R, R, S), []), "right at INFER, lost at EXPORT")
        self.assertEqual(NJ.story("pitch", self.cells(O, O, W, W, W), []), "his answer among the candidates at ADJUDICATE, another written")
        self.assertEqual(NJ.story("pitch", self.cells(W, W, W, W, W), []), "never held: wrong from the first reading")
        self.assertEqual(NJ.story("pitch", self.cells(W, W, R, R, R), []), "wrong at GATHER, put right at EVALUATE")
        self.assertEqual(NJ.story("pitch", self.cells(O, R, R, R, R), []), "open or unread at GATHER, settled right at ADJUDICATE")
        self.assertEqual(NJ.story("exists", self.cells(S, S, S, S, W), []), "never boxed")
        self.assertEqual(NJ.story("pitch", self.cells(X, X, X, X, W), []), "never held: wrong from the first reading")

    def test_a_pitch_is_its_place_and_its_sign(self):
        self.assertEqual(NJ.Note.combine(NJ.RIGHT, NJ.RIGHT), NJ.RIGHT)
        self.assertEqual(NJ.Note.combine(NJ.RIGHT, NJ.SILENT), NJ.WRONG)           # a needed sign nobody read: what is held is the wrong note
        self.assertEqual(NJ.Note.combine(NJ.SILENT, NJ.RIGHT), NJ.SILENT)
        self.assertEqual(NJ.Note.combine(NJ.OPEN_WITH, NJ.RIGHT), NJ.OPEN_WITH)
        self.assertEqual(NJ.Note.combine(NJ.RIGHT, NJ.WRONG), NJ.WRONG)

    def test_what_made_a_bars_count_slide(self):
        self.assertIn("a rest of his earlier in the bar is not written", NJ.slid_kind("a note written at beat 0, where he has a rest"))
        self.assertIn("an earlier note of the bar is written with another length", NJ.slid_kind("a note written at beat 0 with length 0.75, his is 0.5"))
        self.assertIn("a rest is written that he does not have", NJ.slid_kind("a rest written at beat 0.5, where he has none"))
        self.assertEqual(NJ.slid_kind("a note written at beat 2, where he has none"), "the bar's count slid")
        self.assertEqual(NJ.slid_kind(None), "the bar's count slid")

    def test_spelling(self):
        self.assertEqual(NJ.spelled("B4", "b"), "Bb4")
        self.assertEqual(NJ.spelled("B4", "natural"), "B4")
        self.assertEqual(NJ.spelled("B4", None), "B4")
        self.assertEqual(NJ.spelled("F5", "#"), "F#5")
        self.assertEqual(NJ.key_alter(-3, "A"), -1)
        self.assertEqual(NJ.key_alter(-3, "D"), 0)
        self.assertEqual(NJ.key_alter(2, "C"), 1)

    def test_the_key_check_reads_printed_naturals_and_ties(self):
        def note(cell, beat, pitch, printed=False, tie=False):
            return dict(cell=cell, beat=beat, his=dict(pitch=pitch, printed_sign=printed, tie=tie))
        line = [note(0, 0, "Eb4"), note(1, 0, "B4", printed=True, tie=True), note(2, 0, "B4"), note(2, 1, "B4"), note(3, 0, "Bb4")]
        self.assertEqual(NJ.key_fit(line, -3), (0, 0))          # a printed natural, held over the barline, carried along the bar: three flats fit
        self.assertEqual(NJ.key_fit(line, 0)[0], 0)
        self.assertGreaterEqual(NJ.key_fit(line, 0)[1], 2)      # no flats: the E-flat and the B-flat are signs the key lacks
        plain = [note(0, 0, "Eb4"), note(1, 0, "B4"), note(2, 0, "B4"), note(3, 0, "A4")]
        self.assertEqual(NJ.key_fit(plain, -3)[0], 3)           # three naturals with nothing printed: they cannot be in three flats

    def test_a_key_is_blamed_only_on_naturals_no_sign_explains_never_on_sharps_that_may_be_printed(self):
        def row(cell, beat, pitch, printed=False, j=NJ.WRONG, tie=False):
            return dict(page=5, system=1, staff=1, cell=cell, beat=beat, instrument="Oboe", bar=cell, mark="m%d%g" % (cell, beat), places=[], changes=dict(pitch=[]),
                        his=dict(pitch=pitch, printed_sign=printed, tie=tie), inputs=dict(key_signature=dict(outcome="decided", value="-3", reason="markers")),
                        pitch=dict(EXPORT=dict(j=j)), final=dict(place=NJ.RIGHT), story=dict(pitch="x"))
        # Sean's Litolff p5 bars 166-170 (Oboe): one A with no natural marked, then F-sharps and printed A-naturals (one held over the
        # barline). Not a key.
        line = [row(0, 0, "G5"), row(1, 1, "A5"), row(2, 0, "F#5"), row(2, 0, "A5", printed=True, tie=True), row(3, 0, "F#5"), row(3, 0, "A5"), row(4, 0, "F#5"),
                row(4, 0, "A5", printed=True)]
        NJ.mark_inputs(line)
        self.assertEqual([r.get("input_cause") for r in line if (r.get("input_cause") or "").startswith("key")], [])
        self.assertEqual([r["bar"] for r in line if r.get("unexplained_natural")], [1])
        # ... and a line that IS in another key: naturals on B, E and A throughout, none printed.
        line = [row(0, 0, "G4", j=NJ.RIGHT)] + [row(c, b, p) for c in (1, 2, 3) for b, p in ((0, "B4"), (1, "E5"), (2, "A4"))]
        NJ.mark_inputs(line)
        self.assertEqual(sum(1 for r in line if (r.get("input_cause") or "").startswith("key")), 9)
        # ... the same line where our file writes those naturals RIGHT under the key we read: their signs were read; not a key.
        line = [row(0, 0, "G4", j=NJ.RIGHT)] + [row(c, b, p, j=NJ.RIGHT) for c in (1, 2, 3) for b, p in ((0, "B4"), (1, "E5"), (2, "A4"))] + [row(4, 0, "Ab4", printed=False)]
        NJ.mark_inputs(line)
        self.assertEqual(sum(1 for r in line if (r.get("input_cause") or "").startswith("key")), 0)
        self.assertEqual(sum(1 for r in line if r.get("unexplained_natural")), 9)


class TestRegistered(unittest.TestCase):
    def test_a_checking_tool_not_a_stage(self):
        self.assertIn("note_journey.py", reach.NOT_A_STAGE)
        self.assertTrue(NJ.DERIVED_CHECK)

    def test_the_fixture_is_cut_from_a_real_read(self):
        info = json.loads((D / "info.json").read_text())
        self.assertEqual((info["plate"], info["page"]), (PLATE, PAGE))
        with gzip.open(NJ.rows_path(D / "read", PAGE), "rt") as fh:
            meta = json.loads(fh.readline())
        self.assertEqual(meta["_k"], "meta")
        self.assertIn("night", meta["cut_from"] + info["cut_from"])


if __name__ == "__main__":
    unittest.main()
