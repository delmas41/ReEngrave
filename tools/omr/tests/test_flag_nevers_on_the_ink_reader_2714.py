"""Landing run 19: the NEVERs that `pins_2714.py` holds on the OLD readers, asked of the reader that is ON by default (`flag_strokes`, ROADMAP 2.714).

Each case is the pinned test's own (same image or same rows); only the assertion is the musical one -- nothing here is a flag -- because the new reader
files its own reason words. The control at the end runs the same harness on a drawn flag and must count one."""

import os
import unittest
from unittest import mock

from tools.omr.staged import adjudicate, adjudicators  # noqa: F401
from tools.omr.staged import flag_strokes as FS
from tools.omr.staged import gather
from tools.omr.staged.record import Log, Q, READERS
from tools.omr.staged import record as R
from tools.omr.tests import test_staged_duration as D
from tools.omr.tests import test_staged_stem_tip_flag_2_83 as F
from tools.omr.tests import test_staged_stem_tip_on_a_line_2_73 as L
from tools.omr.tests import test_staged_tip_unblocked_2_104 as U

_ON = mock.patch.dict(os.environ, {FS.FLAG_STROKES_ENV: "1"})


def _counted(mod, img, space, box):
    """Strokes the ON reader counted or saw at either end of the stem `box`: the `hooks` / True rows it files."""
    log = Log()
    with _ON:
        gather._observe_stem_tip_ink(log, mod.SUB, "cell:0", mod.FakeCell(img), "obs:stem-1", box, [], space)
    return [(r.detail["end"], r.detail.get("hooks")) for r in log.rows(Q.STEM_TIP_INK, mod.SUB) if r.value]


class TestInkThatIsNotAFlag(unittest.TestCase):
    def test_a_short_ledger_line_at_the_tip_is_not_a_flag(self):
        img = L._paper()
        L._stem(img)
        L._draw(img, L.STEM_X1, 128, 206, 138)
        self.assertEqual(_counted(L, img, L.SP, L.STEM_BOX), [])

    def test_a_beams_end_is_not_a_flag(self):
        img = F._paper()
        F._stem(img)
        F._draw(img, F.STEM_X1, F.TOP_Y, F.STEM_X1 + 90, F.TOP_Y + 12)
        self.assertEqual(_counted(F, img, F.SP, F.STEM_BOX), [])

    def test_a_head_at_the_end_of_the_stem_is_not_a_flag(self):
        img = F._paper()
        F._stem(img)
        F._draw(img, F.STEM_X1, F.TOP_Y - 4, F.STEM_X1 + 26, F.TOP_Y + 18)
        self.assertEqual(_counted(F, img, F.SP, F.STEM_BOX), [])

    def test_a_wedge_with_no_arm_is_not_a_flag(self):
        img = U._paper()
        U._draw(img, U.STEM_X0, U.TOP_Y, U.STEM_X1, U.BOTTOM_Y)
        U._draw(img, U.STEM_X1, U.TOP_Y, U.STEM_X1 + 12, U.TOP_Y + 6)
        box = (U.STEM_X0, U.TOP_Y, U.STEM_X1 - U.STEM_X0, U.BOTTOM_Y - U.TOP_Y)
        self.assertEqual(_counted(U, img, F.SP, box), [])

    def test_a_bare_stem_is_not_a_flag_whatever_box_stands_over_it(self):
        img = F._paper()
        F._stem(img)
        self.assertEqual(_counted(F, img, F.SP, F.STEM_BOX), [])

    def test_CONTROL_can_fail_a_drawn_flag_is_counted(self):
        img = F._paper()
        F._stem(img)
        x, y = F.STEM_X1, F.TOP_Y
        for k in range(int(3 * F.SP)):                     # a curved stroke leaving the tip and falling toward the head
            out = int(min(1.3 * F.SP, 1.3 * F.SP * (k / (2.0 * F.SP)) ** 0.7))
            F._draw(img, x + max(0, out - int(0.3 * F.SP)), y + k, x + out + 2, y + k + 1)
        self.assertEqual([h for end, h in _counted(F, img, F.SP, F.STEM_BOX) if end == "top"], [1])


@_ON
class TestANeighboursInkIsNotThisNotesFlag(unittest.TestCase):
    def _stemmed(self, log, gi, x):
        g = D._note(log, gi, "noteheadBlack", x=x, ink=True)
        return g, D._stem(log, x=x - 10, y=8, h=60)

    def test_ANOTHER_notes_flag_does_not_reach_this_one(self):
        log = Log()
        g, _ = self._stemmed(log, 0, D.X)
        o, other = self._stemmed(log, 1, D.X + 300)
        D._stem_tip_ink(log, stem_row_id=other.id, end="bottom", found=True, hooks=1, hooks_min=1, hooks_max=1, why="counted")
        D._flag(log, gi=50, cls="flag8thUp", x=D.X + 290, y=40, w=12, h=40)
        adjudicate.run(log)
        self.assertEqual(log.verdict(Q.DURATION, g).value["beats"], 1.0)
        self.assertEqual(log.verdict(Q.DURATION, o).value["beats"], 0.5)          # the control, inside the test

    def test_a_flag_with_no_stem_to_hang_on_is_not_claimed(self):
        log = Log()
        g = D._note(log, 0, "noteheadBlack")
        D.file_strokes(log, [("blob", (D.X - 10, 0, 20, 16), 1.25, 0.9, [])], sp=D.SPACE)
        D._flag(log, gi=50, cls="flag8thUp", x=D.X - 10, y=40, w=12, h=40)
        adjudicate.run(log)
        self.assertEqual(log.verdict(Q.DURATION, g).value["beats"], 1.0)

    def test_a_stroke_across_both_sides_of_the_stem_makes_no_eighth(self):
        """The ON reader files an abstention for a slash or a ledger line (`crosses_both_sides`), never a row: the quarter stays a quarter."""
        log = Log()
        g, st = self._stemmed(log, 0, D.X)
        log.abstain(R.cell(0, 0, 0, 0), Q.STEM_TIP_INK, reader=READERS.CV_STEM_TIP, frame="cell:0", reason="ambiguous",
                    stem_row_id=st.id, end="bottom", why="crosses_both_sides")
        adjudicate.run(log)
        self.assertEqual(log.verdict(Q.DURATION, g).value["written"], 1.0)


if __name__ == "__main__":
    unittest.main()
