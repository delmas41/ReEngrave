"""ROADMAP 2.436: a small test run sees what the whole movement sees, or says what it cannot -- the harness half.

The refusals below are controls (CLAUDE.md rule 7): each is shown firing on a real case of this tree, and each shows the old
harness passing that case through."""
import json
import os
import pathlib
import tempfile
import unittest

from tools.omr.staged import lane_report as L

#: The hand list the derivation replaced (lane_report before 2.436), kept here only to show the real cases it let through.
OLD_HAND_LIST = ("gather.py", "positions.py", "arcs_system.py", "detector_views.py", "second_hollow.py", "stem_end_heads.py", "legacy.py",
                 "page_marks.py", "page_owner.py", "barline_columns.py", "page_strokes.py", "page_heads.py", "page_accidental_ink.py",
                 "head_ink.py")
NIGHT_TREE = "7a8d548451f950189d550a81b1d3ce912b06125b"       # 20261210-night was gathered here (its record's provenance)


class TestGatherModulesDerived(unittest.TestCase):
    def test_the_readers_the_hand_list_missed_are_found(self):
        mods = L.gather_modules()
        for m in ("gather.py", "beam_ink.py", "page_arcs.py", "page_tremolo.py", "stroke_map.py", "key_object.py", "header_ink.py",
                  "not_a_note_first.py", "page_claim_names.py", "claim_order.py", "page_pass.py", "positions.py", "page_owner.py"):
            self.assertIn(m, mods)
        for m in OLD_HAND_LIST:
            if m != "legacy.py":        # the divergence-table loader: no GATHER code, no flag
                self.assertIn(m, mods)

    def test_later_stages_and_tools_are_not_gather(self):
        mods = L.gather_modules()
        for m in ("adjudicators/rhythm.py", "adjudicators/notehead_precision.py", "record.py", "adjudicate.py", "evaluate.py",
                  "infer.py", "inferences.py", "export.py", "pipeline.py", "lane_report.py", "one_test.py", "judged.py"):
            self.assertNotIn(m, mods)
        self.assertFalse(L.acts_in_gather(["staged/adjudicators/rhythm.py"]))
        self.assertFalse(L.acts_in_gather(["transcribe.py"]))

    def test_a_real_gather_flag_the_old_list_missed_is_refused_now(self):
        # ROADMAP 2.423 (OMR_BEAM_JOINS_STEMS) lives in beam_ink.py, a GATHER reader: an ADJUDICATE replay cannot show it.
        homes = L.flag_homes("OMR_BEAM_JOINS_STEMS")
        self.assertEqual(homes, ["staged/beam_ink.py"])
        self.assertFalse(any(pathlib.PurePath(h).name in OLD_HAND_LIST for h in homes))     # the old list let it through
        self.assertTrue(L.acts_in_gather(homes))
        with self.assertRaises(SystemExit):
            L.decide_from("adjudicate", [("OMR_BEAM_JOINS_STEMS", "0", "1")], False)
        self.assertEqual(L.decide_from("auto", [("OMR_BEAM_JOINS_STEMS", "0", "1")], False)[0], "gather")

    def test_a_new_reader_wired_into_gather_is_found_the_day_it_is_wired(self):
        with tempfile.TemporaryDirectory() as d:
            s = pathlib.Path(d) / "staged"
            (s / "adjudicators").mkdir(parents=True)
            (s / "gather.py").write_text("from . import new_reader\nfrom .adjudicators import rhythm\nfrom . import record\n")
            (s / "new_reader.py").write_text("def f():\n    from .helper import x\n")
            (s / "helper.py").write_text("x = 1\n")
            (s / "tool.py").write_text("from . import far\nif __name__ == \"__main__\":\n    pass\n")
            (s / "far.py").write_text("")
            (s / "record.py").write_text("from . import tool\n")
            (s / "adjudicators" / "rhythm.py").write_text("from .. import helper\n")
            self.assertEqual(L.gather_modules(s), frozenset({"gather.py", "new_reader.py", "helper.py"}))


class TestStaleGather(unittest.TestCase):
    def test_a_gather_change_landed_since_the_night_is_named(self):
        r = L._git(["cat-file", "-e", NIGHT_TREE + "^{commit}"])
        if r.returncode != 0:
            self.skipTest("the 20261210-night commit is not in this clone")
        mods, why = L.stale_gather_modules(NIGHT_TREE)
        self.assertIn("beam_ink.py", mods)      # 2.407 r6 / 2.423 landed ON in beam_ink.py after that night
        head = L.git_out(["rev-parse", "HEAD"])
        mods2, _ = L.stale_gather_modules(head)
        self.assertTrue(all(m in L.gather_modules() for m in mods2))    # only what this worktree itself has edited
        self.assertIsNone(L.stale_gather_modules(None)[0])
        self.assertIsNone(L.stale_gather_modules("0" * 40)[0])          # not an ancestor: cannot tell, never "clean"

    def test_adjudicate_replay_of_a_stale_gather_is_refused_unless_accepted(self):
        orig_prov, orig_stale = L.record_provenance, L.stale_gather_modules
        try:
            L.record_provenance = lambda path: {"commit": NIGHT_TREE}
            L.stale_gather_modules = lambda c, repo=None: (["beam_ink.py"], "gathered on %s" % c[:12])
            with self.assertRaises(SystemExit):
                L.stale_gather_notes("20261210-night", ["litolff"], False)
            notes = L.stale_gather_notes("20261210-night", ["litolff"], True)
            self.assertTrue(any(n.startswith("STALE GATHER ACCEPTED") and "beam_ink.py" in n for n in notes))
            L.stale_gather_modules = lambda c, repo=None: ([], "gathered on %s" % c[:12])
            self.assertTrue(L.stale_gather_notes("20261210-night", ["litolff"], False)[0].endswith("no GATHER module changed since"))
            L.stale_gather_modules = lambda c, repo=None: (None, "the record names no gather commit")
            with self.assertRaises(SystemExit):         # cannot tell is refused too, never taken for clean
                L.stale_gather_notes("20261210-night", ["litolff"], False)
        finally:
            L.record_provenance, L.stale_gather_modules = orig_prov, orig_stale

    def test_provenance_is_read_off_the_tail(self):
        with tempfile.TemporaryDirectory() as d:
            p = pathlib.Path(d) / "r.record.json"
            p.write_text(json.dumps({"record": {"observations": [{"x": "provenance"}] * 50}, "provenance": {"commit": "abc", "dirty": False}}))
            self.assertEqual(L.record_provenance(p)["commit"], "abc")
            q = pathlib.Path(d) / "none.record.json"
            q.write_text(json.dumps({"record": {}}))
            self.assertIsNone(L.record_provenance(q))


class TestOcrUnreliable(unittest.TestCase):
    #: the messages `staff_labels_surya` logs when a crop runs out its time (lane 2.429's one-arm failure)
    FAILED = "surya failed on one crop: crop wall-time guard"

    def _log(self, d, body):
        p = pathlib.Path(d) / "brahms.on.gather.log"
        p.write_text(body)
        return p

    def test_a_failure_is_put_on_the_page_whose_gather_it_was_in(self):
        with tempfile.TemporaryDirectory() as d:
            p = self._log(d, "[run]        2s  gather start\nsurya: crop abandoned (timeout)\n%s\n"
                             "[run]      190s  page 0 (1/2) prepare 0s gather 188s\n[run]      369s  page 4 (2/2) prepare 0s\n"
                             "direction reader surya failed: boom\n" % self.FAILED)
            f = L.ocr_failures(p)
            self.assertEqual(sorted(f, key=str), [0, "after the pages"])
            self.assertEqual(len(f[0]), 2)
            lines = L.unreliable_lines("brahms", {"off": {}, "on": f})
            self.assertTrue(lines and lines[0].startswith("  UNRELIABLE page 0 (on arm)"))

    def test_the_real_brahms_slice_failure(self):
        # copied from the lane's own Brahms slice gather (pages 0,4,12,19,25; benchmarks/small-run-fidelity-2026-12/FINDINGS.md)
        with tempfile.TemporaryDirectory() as d:
            p = self._log(d, "surya: session job failed (worker silent for 20.0s); falling back to a one-shot spawn and closing the session\n"
                             "surya: crop abandoned (surya session gave no answer in 20.0s)\n%s\n"
                             "[run]      856s  page 0 (1/5) prepare 5s gather 849s  rss 8.76 GB  peak 8.77 GB\n"
                             "[run]     2059s  page 12 (3/5) prepare 11s gather 556s  rss 13.77 GB  peak 14.65 GB\n" % self.FAILED)
            self.assertEqual({k: len(v) for k, v in L.ocr_failures(p).items()}, {0: 3})

    def test_a_clean_log_marks_nothing(self):
        with tempfile.TemporaryDirectory() as d:
            p = self._log(d, "[run]   190s  page 0 (1/1) prepare 0s gather 188s\n  surya rung: on\n")
            self.assertEqual(L.ocr_failures(p), {})
            self.assertEqual(L.unreliable_lines("brahms", {"off": {}, "on": {}}), [])
            self.assertIn("OCR not checked", L.unreliable_lines("brahms", {"off": None})[0])


class TestOnePlaceForTheNight(unittest.TestCase):
    def test_default_tag_is_read_from_the_sample(self):
        self.assertEqual(L.DEFAULT_TAG, json.loads((L.ROOT / "benchmarks" / "lane-report" / "sample.json").read_text())["record_tag"])
        self.assertNotIn("DEFAULT_TAG = \"", (L.STAGED / "lane_report.py").read_text())


if __name__ == "__main__":
    unittest.main()


class TestSliceBlindSpots(unittest.TestCase):
    """What a slice cannot see, printed per page (FINDINGS: page-turn arcs, whole-document counts, the far-head size pool)."""

    def _rec(self):
        obs = [{"subject": "staff/%d/0/0" % p, "quantity": "staff_lines"} for p in (1, 2, 8, 16)]
        obs.append({"subject": "glyph/8/0/0/1/2", "quantity": "far_head_ledger_position", "detail": {"shape_source": "document pool n=11"}})
        obs.append({"subject": "glyph/2/0/0/1/2", "quantity": "far_head_ledger_position", "detail": {"shape_source": "page"}})
        vs = [{"subject": "staff/8/0/3", "quantity": "key_signature", "decider": "infer:fill_part_key", "reason": "key_from_other_systems",
               "outcome": "decided"},
              {"subject": "staff/2/0/3", "quantity": "key_signature", "decider": "adjudicate_key_signature", "reason": "disagrees_with_part",
               "outcome": "abstained"},
              {"subject": "staff/2/0/4", "quantity": "key_signature", "decider": "adjudicate_key_signature", "reason": "markers",
               "outcome": "decided"}]
        return {"observations": obs, "verdicts": vs}

    def test_each_page_says_what_it_could_not_see(self):
        b = L.slice_blind_spots(self._rec(), [2, 8, 16], list(range(1, 17)), own_gather=True)
        self.assertEqual(len(b[2]["edges"]), 1)          # page 1 is loaded; page 3 is not
        self.assertEqual(len(b[8]["edges"]), 2)
        self.assertEqual(len(b[16]["edges"]), 1)         # the movement's last page has no page after it
        self.assertEqual(b[8]["document_count"], {"key_signature key_from_other_systems": 1})
        self.assertEqual(b[2]["document_count"], {"key_signature disagrees_with_part": 1})
        self.assertEqual((b[8]["size_pool"], b[2]["size_pool"]), (1, 0))
        self.assertEqual(L.slice_blind_spots(self._rec(), [8], list(range(1, 17)), own_gather=False)[8]["size_pool"], 0)
        lines = L.blind_lines("litolff", b)
        self.assertTrue(all(l.startswith("  SLICE CANNOT SEE, page ") for l in lines) and len(lines) == 3)

    def test_a_whole_movement_sees_everything(self):     # the control: nothing to print when every page is loaded
        rec = self._rec()
        rec["observations"] += [{"subject": "staff/%d/0/0" % p, "quantity": "staff_lines"} for p in range(1, 17)]
        rec["verdicts"] = []
        rec["observations"] = [o for o in rec["observations"] if o["quantity"] == "staff_lines"]
        self.assertEqual(L.blind_lines("litolff", L.slice_blind_spots(rec, range(1, 17), list(range(1, 17)), own_gather=True)), [])
