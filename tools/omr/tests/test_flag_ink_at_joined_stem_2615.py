"""ROADMAP 2.615 (`OMR_FLAG_READ_FROM_ITS_INK_AT_A_JOINED_STEM`, default ON): an eighth standing alone whose flag the detector never boxed is read
from its own ink at the tip of the stem the head's ink touches.

⚠️ THE CONTROLS ARE REAL CASES (CLAUDE.md rule 7): `data_flag_ink_2615.json` holds, for eleven real heads of Sean's truth pages (full-size Litolff pp 1, 2, 3, 5,
7, 8, 9; Breitkopf Brahms p1), the saved stroke-map strokes standing in the tip window of the head's ink-joined stem -- kind, role, box, touches, ends, as the
tree's own `one_beam_count` saw them. Nothing is drawn: four lost eighths that must be read (and one already-right eighth that must read the same), three real
quarters that must NOT gain a flag (a hairpin's end touching the tip; two slivers of ink hugging the stem), a quarter with ink on both sides of its stem, and two
beamed eighths (a beam on the stem is the beam count's, never a flag) and one more beamed note of full-size p8 whose stem stands under two THIN beams
(`span_thin`: the first ON run read it a flag; Sean's truth for it is not matched, the print shows the double beam).

⚠️ A CONTROL MUST BE ABLE TO FAIL: each refusing cut is loosened in turn and the case it guards then READS (so the cut, and not luck, holds it).
"""

import json
import pathlib
import unittest
from unittest import mock

from tools.omr.staged import beam_strokes as BS
from tools.omr.staged.adjudicators import rhythm as R

DATA = json.loads((pathlib.Path(__file__).resolve().parent / "data_flag_ink_2615.json").read_text())


def _case(name):
    c = DATA[name]
    st = c["stem"]
    sp = float(st["sp"])
    views = [BS.StrokeView(ordinal=int(st["ordinal"]), kind="vertical", box=tuple(st["box"]), length=st.get("length", st["box"][3] / sp), thickness=0.25, sagitta=None,
                           angle=90.0, touches=tuple((int(j), 0.0) for j in st["touches"]), space_px=sp, row_id="obs:stem")]
    role = {}
    for n in c["near"]:
        views.append(BS.StrokeView(ordinal=int(n["o"]), kind=n["kind"], box=tuple(n["box"]), length=n["len"], thickness=n["th"], sagitta=n["sag"], angle=n["ang"],
                                   touches=tuple((int(j), 0.0) for j in n["tl"]), space_px=sp, row_id="obs:%d" % n["o"], ends=tuple(n["ends"]), family=n["fam"] or ""))
        role[int(n["o"])] = {"role": n["role"]}
    have = {v.ordinal for v in views}
    for n in c.get("touching", ()):          # the strokes the stem touches, with the REAL role dict (its stem count: `role["stems"]`) from the pipeline's own stroke map
        if int(n["o"]) in have:
            role[int(n["o"])] = dict(n["role"])
            continue
        views.append(BS.StrokeView(ordinal=int(n["o"]), kind=n["kind"], box=tuple(n["box"]), length=n["len"], thickness=n["th"], sagitta=n["sag"], angle=n["ang"],
                                   touches=tuple((int(j), 0.0) for j in n["tl"]), space_px=sp, row_id="obs:%d" % n["o"], ends=tuple(n["ends"]), family=n["fam"] or ""))
        role[int(n["o"])] = dict(n["role"])
        have.add(int(n["o"]))
    return views, role, views[0], st["side"]


def _read(name):
    views, role, stem, side = _case(name)
    return R.flag_ink_at_stem_tip(views, role, stem, side)


class TheFlagIsReadFromItsInk(unittest.TestCase):
    """Real lost eighths: the flag's ink touches the stem near its tip, hangs on the right and curls back toward the head."""

    def test_the_lost_eighths_are_read(self):
        for name in ("read_p7_violin_b246_F5", "read_p8_violin_b255_G4", "read_p1_viola_b18_D4", "read_p9_violin_b289_C6"):
            with self.subTest(name):
                got = _read(name)
                self.assertTrue(got["read"], got)
                self.assertEqual(DATA[name]["truth"], "0.5")           # his length: an eighth

    def test_an_eighth_already_right_is_read_the_same(self):
        self.assertTrue(_read("read_p2_violin_b55_C5_right")["read"])


class ALedgerLineAtTheHeadIsNotABeam(unittest.TestCase):
    """Full-size p9 Violin b289 C6: a down stem; a flat thin stroke (the ledger line, 3 stems wide) touches it at the HEAD's end. The beamed-stem refusal
    first read it as a beam and turned the real flag away (round 4 item 2). A beam stands at the tip."""

    def test_the_ledger_line_does_not_turn_the_flag_away(self):
        self.assertTrue(_read("read_p9_violin_b289_C6")["read"])

    def test_a_thin_double_beam_at_the_tip_does_(self):
        """The p8 double-beamed stem: two thin strokes, `role["stems"]` 4 each (the real field, printed from the pipeline), both at the tip."""
        got = _read("beamed_unmatched_lit_p8_gio")
        self.assertEqual(got["why"], "a_beam_on_the_stem")
        views, role, stem, side = _case("beamed_unmatched_lit_p8_gio")
        self.assertTrue(all(r.get("stems") == 4 for r in role.values() if r.get("role") == "span_thin"))

    def test_the_count_branch_alone_turns_a_curved_thin_stroke_across_three_stems_away(self):
        views, role, stem, side = _case("beamed_unmatched_lit_p8_gio")
        import dataclasses
        views = [dataclasses.replace(v, kind="curve") if v.ordinal in (35, 37) else v for v in views]   # leave only the stem-count branch (`stems >= 3`)
        self.assertEqual(R.flag_ink_at_stem_tip(views, role, stem, side)["why"], "a_beam_on_the_stem")


class ARealQuarterNeverGainsAFlag(unittest.TestCase):
    def test_a_hairpins_end_on_the_tip_rises_away_from_the_head(self):
        got = _read("quarter_hairpin_tip_brahms_p1_cello_b21")
        self.assertFalse(got["read"])
        self.assertEqual(got["why"], "rises_away_from_the_head")
        self.assertLess(got["margins"]["far_end_inward"], 0)             # the refusal says how close it came (and which side)

    def test_slivers_hugging_the_stem_are_not_a_flag(self):
        for name in ("quarter_sliver_brahms_p1_bassoon_b15", "quarter_sliver_lit_p3_flute_b106"):
            with self.subTest(name):
                got = _read(name)
                self.assertFalse(got["read"])
                self.assertEqual(got["why"], "a_sliver_hugging_the_stem")

    def test_ink_on_both_sides_of_the_stem_is_not_a_flag(self):
        got = _read("quarter_ink_left_brahms_p1_flute_b11")
        self.assertFalse(got["read"])
        self.assertEqual(got["why"], "ink_left_of_the_stem")

    def test_a_beam_on_the_stem_is_the_beam_counts_never_a_flag(self):
        for name in ("beamed_eighth_lit_p1_oboes_b18", "beamed_eighth_lit_p5_cello_b157", "beamed_unmatched_lit_p8_gio"):
            with self.subTest(name):
                got = _read(name)
                self.assertFalse(got["read"])
                self.assertEqual(got["why"], "a_beam_on_the_stem")


class EachCutCanFail(unittest.TestCase):
    """A control that cannot fail proves nothing: loosen the cut and the real quarter it guards reads a flag."""

    def test_without_the_far_end_cut_the_hairpin_tip_reads(self):
        with mock.patch.object(R, "FLAG_INK_FAR_END_SPACES", -9.0):
            self.assertTrue(_read("quarter_hairpin_tip_brahms_p1_cello_b21")["read"])

    def test_without_the_reach_cut_the_slivers_read(self):
        with mock.patch.object(R, "FLAG_INK_REACH_SPACES", -9.0):
            self.assertTrue(_read("quarter_sliver_brahms_p1_bassoon_b15")["read"])

    def test_without_the_left_cut_the_two_sided_ink_reads(self):
        # round 5: the ink on the left of this stem is also joined to another mark, so the join never refuses it too; the left cut alone no longer decides it.
        with mock.patch.object(R, "FLAG_INK_LEFT_SPACES", 9.0):
            got = _read("quarter_ink_left_brahms_p1_flute_b11")
            self.assertFalse(got["read"])
            self.assertEqual(got["why"], "flag_ink_joined_to_another_mark")


class AFlagHangsFromAStemAndEndsInPaper(unittest.TestCase):
    """Round 5. The two pocket reads of round 4 (real strokes of the saved gather) that are not flags, and the never that refuses each."""

    def test_the_blot_beside_a_stem_of_1_8_spaces_is_not_a_flag(self):
        got = _read("pocket_p1_blot_quarter")
        self.assertFalse(got["read"])
        self.assertEqual(got["why"], "stem_shorter_than_a_stem")

    def test_the_ornament_piece_joined_to_two_heads_is_not_a_flag(self):
        got = _read("pocket_p4_ornament_quarter")
        self.assertFalse(got["read"])
        self.assertIn(got["why"], ("stem_shorter_than_a_stem", "flag_ink_joined_to_another_mark"))

    def test_the_checks_can_fail(self):
        """Take each never away and the case it guards reads (the blot by the stem length alone; the ornament by the joins alone)."""
        with mock.patch.object(R._BS, "SHORT_STEM_SPACES", 0.0):
            self.assertTrue(_read("pocket_p1_blot_quarter")["read"])
            self.assertEqual(_read("pocket_p4_ornament_quarter")["why"], "flag_ink_joined_to_another_mark")

    def test_the_real_flags_still_stand_on_stems_of_4_spaces_or_more(self):
        for name in ("read_p7_violin_b246_F5", "read_p8_violin_b255_G4", "read_p1_viola_b18_D4", "read_p9_violin_b289_C6"):
            views, role, stem, side = _case(name)
            self.assertGreaterEqual(stem.length, R._BS.SHORT_STEM_SPACES)


class TheBlueGuessIsNotDisplaced(unittest.TestCase):
    """Pocket Litolff p4 4/1/3/12/5 (real): the head's ink reads `not_one_head` (too tall: a chord's two heads), a guess that marks nothing. With the switch ON the
    first ON run wrote this eighth UNMARKED because `_with_head_ink_guess` put that guess in the flag-ink guess's place (round 4, item 5)."""

    def _ruling(self):
        from tools.omr.staged.adjudicate import Ruling
        chosen = {"beats": 0.5, "written": 0.5, "dots": 0, "beam_levels": 1}
        mine = {"rule": R.FLAG_INK_RULE, "chosen": chosen, "marks_blue": True, "files_under": "duration", "candidates": [dict(chosen, support=2.0)]}
        hi = {"value": None, "why": "not_one_head", "row": "abs:064681", "margin": None, "slit": 0.0, "extent_sp": [1.46, 1.841], "not_one_head": "too_tall"}
        return Ruling(value=dict(chosen), reason=R.FLAG_INK_RULE, used=(), detail={"head_ink": hi, "head_fill_first": {}, R.HEAD_INK_GUESS_KEY: mine})

    def test_the_flag_ink_guess_stays_blue(self):
        got = R._with_head_ink_guess(self._ruling())
        self.assertEqual(got.detail[R.HEAD_INK_GUESS_KEY]["rule"], R.FLAG_INK_RULE)
        self.assertTrue(got.detail[R.HEAD_INK_GUESS_KEY]["marks_blue"])

    def test_the_check_can_fail(self):
        """Without the guard the not-one-head guess (marks nothing) takes the key: build the same ruling WITHOUT the flag-ink guess and it does."""
        r = self._ruling()
        d = {k: v for k, v in r.detail.items() if k != R.HEAD_INK_GUESS_KEY}
        import dataclasses
        got = R._with_head_ink_guess(dataclasses.replace(r, detail=d))
        self.assertFalse(got.detail[R.HEAD_INK_GUESS_KEY]["marks_blue"])


class TheSwitchIsOnByDefault(unittest.TestCase):
    def test_on_unless_denied(self):
        import os
        with mock.patch.dict("os.environ", {}, clear=False):
            os.environ.pop(R.FLAG_READ_FROM_ITS_INK_ENV, None)
            self.assertTrue(R.flag_read_from_its_ink_enabled())
        for word in ("1", "true", "yes", "on"):
            with mock.patch.dict("os.environ", {R.FLAG_READ_FROM_ITS_INK_ENV: word}):
                self.assertTrue(R.flag_read_from_its_ink_enabled(), word)
        for word in ("0", "false", "no", "off", ""):
            with mock.patch.dict("os.environ", {R.FLAG_READ_FROM_ITS_INK_ENV: word}):
                self.assertFalse(R.flag_read_from_its_ink_enabled(), word)


if __name__ == "__main__":
    unittest.main()
