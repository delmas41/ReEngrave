"""ROADMAP 2.405 -- an eighth rest whose tail stands nearly the mark's whole height (a thick scan) is an eighth rest.

The cases are the MEASURED rows of two printed eighth rests (Litolff p5 s0 staff 7 bar 119 and p11 s0 staff 8 bar 317, the
20261208-night GATHER rows replayed; both crops are a bulb at the top left and a stroke down to the right before a beamed
group): every eighth window holds and only the 0.92 cap on the tallest column refused them (margins -0.012 and -0.022).
`OMR_EIGHTH_REST_TALL_TAIL` OFF (set to 0; default ON since 2026-12-08) is the refusal as it stood; ON decides `eighth` and the verdict says it is a guess (written
blue). The controls run where they fail: OFF refuses the real rows; a flat, a sharp, a quarter rest and a cluster whose
profile has a stem on its left stay refused with the flag ON.
"""
from __future__ import annotations

import os
import unittest
from unittest import mock

from tools.omr.staged import adjudicate
from tools.omr.staged import adjudicators  # noqa: F401  registers them
from tools.omr.staged import record as R
from tools.omr.staged.adjudicators import unboxed_rest as UR
from tools.omr.staged.record import Log, Outcome, Q, READERS

G = R.glyph(0, 0, 0, 2, 350_000)
ENV = {"OMR_EIGHTH_REST_TALL_TAIL": "1"}

#: The two real rows (`unboxed_rest_shape` details of glyph/5/0/7/6/350000 and glyph/11/0/8/14/350000).
LIT_P5_BAR119 = dict(w=1.34, h=1.91, step=3.43, mass_y=0.373, col=0.932, profile=[0.43, 0.47, 0.47, 0.86, 0.93, 0.57])
LIT_P11_BAR317 = dict(w=1.34, h=2.42, step=3.94, mass_y=0.458, col=0.942, profile=[0.31, 0.55, 0.55, 0.6, 0.73, 0.94])
FLAT = dict(w=1.04, h=2.7, step=4.0, mass_y=0.57, col=1.0, profile=[1.0, 1.0, 0.35, 0.35, 0.33, 0.23])
SHARP = dict(w=1.18, h=3.06, step=4.0, mass_y=0.49, col=1.0, profile=[0.68, 1.0, 0.98, 0.7, 0.92, 0.75])
QUARTER = dict(w=1.19, h=2.81, step=4.4, mass_y=0.55, col=1.0, profile=[0.4, 0.89, 1.0, 0.77, 0.6, 0.31])
#: an eighth-sized mark with a full-height stroke on its LEFT (a stem with a bowl): never a rest, flag or no flag
STEM_LEFT = dict(w=1.34, h=2.3, step=3.9, mass_y=0.45, col=1.0, profile=[0.95, 0.95, 0.5, 0.5, 0.5, 0.5])


def _case(row, **env):
    log = Log()
    log.observe(G, Q.UNBOXED_REST_SHAPE, row["h"], reader=READERS.CV_UNBOXED_REST_SHAPE, frame="cell:2",
                n_pieces=1, width_spaces=row["w"], height_spaces=row["h"], staff_step=row["step"], fill=0.5,
                max_column_share=row["col"], mass_y=row["mass_y"], column_profile=row["profile"], coverage=0.0,
                covered_by=[], right_head=None, first_cell=False, header_known=True, left_of_header=False,
                touches_cell_edge=False, bbox_canonical=[10, 10, 30, 40], bbox_page_px=[0.0, 0.0, 10.0, 10.0])
    log.freeze()
    adjudicate._ensure_decisions()
    with mock.patch.dict(os.environ, env):
        adjudicate.run(log, order=(Q.UNBOXED_INK_IS_A_REST,))
    return log.verdict(Q.UNBOXED_INK_IS_A_REST, G)


class TestTallTail(unittest.TestCase):

    def test_default_is_on_and_disabled_by_the_deny_list(self):
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("OMR_EIGHTH_REST_TALL_TAIL", None)
            self.assertTrue(UR.eighth_rest_tall_tail_enabled())
        for off in ("0", "false", "no", "off", ""):
            with mock.patch.dict(os.environ, {"OMR_EIGHTH_REST_TALL_TAIL": off}):
                self.assertFalse(UR.eighth_rest_tall_tail_enabled())

    def test_control_the_real_rows_are_refused_with_the_flag_off(self):
        for row in (LIT_P5_BAR119, LIT_P11_BAR317):
            v = _case(row, OMR_EIGHTH_REST_TALL_TAIL="0")
            self.assertIs(v.outcome, Outcome.ABSTAINED)
            self.assertEqual(v.reason, "shape_cannot_tell")

    def test_the_real_rows_are_eighth_rests_written_as_a_guess_with_the_flag_on_RED(self):
        for row in (LIT_P5_BAR119, LIT_P11_BAR317):
            v = _case(row, **ENV)
            self.assertIs(v.outcome, Outcome.DECIDED)
            self.assertEqual(v.value, "eighth")
            self.assertTrue(((v.detail or {}).get("tall_tail") or {}).get("guessed"))

    def test_a_cluster_under_the_cap_is_read_plain_not_guessed(self):
        under = dict(LIT_P5_BAR119, col=0.80)
        for env in ({}, ENV):
            v = _case(under, **env)
            self.assertIs(v.outcome, Outcome.DECIDED)
            self.assertFalse(((v.detail or {}).get("tall_tail") or {}).get("guessed"))

    def test_what_is_not_an_eighth_rest_stays_refused_with_the_flag_on(self):
        for name, row in (("flat", FLAT), ("sharp", SHARP), ("quarter", QUARTER), ("stem_left", STEM_LEFT)):
            v = _case(row, **ENV)
            self.assertNotEqual(v.value, "eighth", name)


if __name__ == "__main__":
    unittest.main()
