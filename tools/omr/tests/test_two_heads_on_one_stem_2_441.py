"""ROADMAP 2.441 -- two heads on one stem a step apart are two notes (STAGED ADJUDICATE, `OMR_TWO_HEADS_ON_ONE_STEM`, default ON).

THE RULE, as a musician says it: two heads on one stem that stand a step or more apart are two notes, whatever the size of the boxes
drawn on them. Never a box taller than two heads (a box over a head and its stem, or over a stem, kept in the competition); never a sliver narrower than a head.

CAUSE: `notehead_precision._stacked_head_duplicate_refusal` lets every box over the black-head size cap (1.6 sp tall) compete with every
box on its stem, near or far; 12% of Litolff's hollow-head boxes are that tall, so the second half note on a stem (an octave or a sixth
away) was refused as a duplicate.

Real marks (fixture `two_heads_on_one_stem_2_441.json.gz`: GATHER rows of each cell of the 20261210-night Litolff record, with every row
they name). FAIL OFF / PASS ON: 4/1/0/4/1, 11/1/3/15/3, 9/0/3/12/1 (half notes, the other head of the stem written; our crop look) and
9/0/3/5/9 (Sean 2026-12-10, 2418-question tile 19: "half note"). NEVER (refused OFF and ON): 13/0/1/1/5 (a box 4.6 sp tall over a stem),
9/0/3/2/4 (Sean tile 18, "half note": the box holds its twin 9/0/3/2/8, which is the head written as a half), 2/0/7/3/2 and 4/1/0/14/6
(boxes drawn over a head and its stem).
"""
from __future__ import annotations

import gzip
import json
import os
import pathlib
import unittest
from unittest import mock

from tools.omr.staged import adjudicate
from tools.omr.staged import adjudicators  # noqa: F401
from tools.omr.staged.adjudicators import notehead_precision as NP
from tools.omr.staged.record import Q, Subject
from tools.omr.staged.review import rerun as RR

FX = json.loads(gzip.decompress((pathlib.Path(__file__).parent / "fixtures" / "two_heads_on_one_stem_2_441.json.gz").read_bytes()))
FLAG = NP.TWO_HEADS_ON_ONE_STEM_ENV

#: a second real head on its stem, refused OFF; with the head the stem keeps (written a half on the night)
SECOND_HEADS = {"litolff|glyph/4/1/0/4/1": "glyph/4/1/0/4/8", "litolff|glyph/11/1/3/15/3": "glyph/11/1/3/15/4",
                "litolff|glyph/9/0/3/12/1": "glyph/9/0/3/12/4", "litolff|glyph/9/0/3/5/9": "glyph/9/0/3/5/3"}
#: boxes that are rightly refused as duplicates, OFF and ON
NEVER = ["litolff|glyph/13/0/1/1/5", "litolff|glyph/9/0/3/2/4", "litolff|glyph/2/0/7/3/2", "litolff|glyph/4/1/0/14/6"]


def _run(key, on, env=None):
    e = {FLAG: "1" if on else "0"}
    e.update(env or {})
    with mock.patch.dict(os.environ, e):
        log, _ = RR.rebuild_gather(FX[key])
        adjudicate.run(log)
    return log


def _refused(log, glyph):
    v = log.verdict(Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, Subject.from_key(glyph))
    return (v.value, v.reason)


class TwoHeadsOnOneStem(unittest.TestCase):

    def test_flag_default_on_deny_list(self):
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop(FLAG, None)
            self.assertTrue(NP.two_heads_on_one_stem_enabled())
        for w in ("0", "", "false", "no", "off"):
            with mock.patch.dict(os.environ, {FLAG: w}):
                self.assertFalse(NP.two_heads_on_one_stem_enabled())
        for w in ("1", "true", "yes", "on"):
            with mock.patch.dict(os.environ, {FLAG: w}):
                self.assertTrue(NP.two_heads_on_one_stem_enabled())

    def test_second_head_refused_off(self):
        for k in SECOND_HEADS:
            with self.subTest(k):
                self.assertEqual(_refused(_run(k, False), k.split("|")[1]), (True, "stacked_head_duplicate"))

    def test_second_head_kept_on_and_its_stem_mate_stays(self):
        for k, mate in SECOND_HEADS.items():
            with self.subTest(k):
                log = _run(k, True)
                self.assertEqual(_refused(log, k.split("|")[1]), (False, "notehead"))
                self.assertIsNot(_refused(log, mate)[0], True)       # the stem's other head is not refused (11/1/3/15/4 stays its stem-end narrowing)
                v = log.verdict(Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, Subject.from_key(k.split("|")[1]))
                self.assertIn(mate, (v.detail or {}).get("two_heads_on_one_stem") or [])

    def test_kept_head_is_a_half(self):
        for k in SECOND_HEADS:
            if k.endswith("9/0/3/5/9"):
                continue        # a black-class box over a half (Sean tile 19): its value is the class's, the 2.441 list's next item
            with self.subTest(k):
                v = _run(k, True).verdict(Q.DURATION, Subject.from_key(k.split("|")[1]))
                self.assertEqual((v.value or {}).get("written"), 2.0)

    def test_never_cases_stay_refused(self):
        for k in NEVER:
            for on in (False, True):
                with self.subTest(k=k, on=on):
                    self.assertEqual(_refused(_run(k, on), k.split("|")[1]), (True, "stacked_head_duplicate"))

    def test_height_cap_is_what_holds_the_never_cases(self):
        """Lift the two-heads height cap and no box drawn over a head and its stem (or over a stem) is refused as a duplicate any more."""
        with mock.patch.object(NP, "TWO_HEADS_BOX_MAX_HEADS_TALL", 100.0):
            for k in NEVER:
                with self.subTest(k):
                    self.assertNotEqual(_refused(_run(k, True), k.split("|")[1]), (True, "stacked_head_duplicate"))


#: the night verdicts and boxes of three of Sean's 2418-question tiles (fixture `judged_twins_2_441.json`, rows of the 20261210-night record)
TWINS = pathlib.Path(__file__).parent / "fixtures" / "judged_twins_2_441.json"


class JudgedTwinScoredOnItsNote(unittest.TestCase):
    """The counter fix (DECISIONS 2026-12-12): Sean's answer on a box refused as a second box on a head is scored on the note written
    from its twin -- the same ink -- never on a keeper a step away."""

    def test_same_ink_twin_maps_to_its_keeper(self):
        from tools.omr.staged import judged as J
        subs = {"glyph/9/0/3/2/4", "glyph/10/0/8/4/3", "glyph/9/0/3/5/9"}
        tw = J.duplicate_twins(TWINS, J.standing_for(TWINS, subs))
        # tiles 18 and 0, "half note": the head is written a half from the other box on the same ink
        self.assertEqual(tw.get("glyph/9/0/3/2/4"), "glyph/9/0/3/2/8")
        self.assertEqual(tw.get("glyph/10/0/8/4/3"), "glyph/10/0/8/4/2")
        # tile 19, "half note": refused for a head a step away on its stem -- a real loss, never scored on the other head
        self.assertNotIn("glyph/9/0/3/5/9", tw)

    def test_share_cut_is_what_separates_them(self):
        from tools.omr.staged import judged as J
        subs = {"glyph/9/0/3/2/4", "glyph/10/0/8/4/3", "glyph/9/0/3/5/9"}
        with mock.patch.object(J, "TWIN_SHARE_MIN", 0.0):
            self.assertIn("glyph/9/0/3/5/9", J.duplicate_twins(TWINS, J.standing_for(TWINS, subs)))


if __name__ == "__main__":
    unittest.main()
