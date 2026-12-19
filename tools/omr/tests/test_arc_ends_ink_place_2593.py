"""ROADMAP 2.593 r14 -- a tie or slur is judged by the places of the two notes it joins, and a note whose place was read from its own ink is at
that place: the arc binder's end step for such a head is its ink place (`ownership._ink_end_step`, `head_place_ink.ARC_ENDS_FROM_INK_PLACE`,
rides `OMR_HEAD_PLACE_FROM_INK`). STAGED, ADJUDICATE.

Real rows, the saved full-read ON gathered record (Litolff p10, Oboe bars 290-291, the arc Sean reads as a TIE: Eb5 to Eb5): the left head
`glyph/10/1/1/2/1` -- box place 0.3 (step 0, F5), its ink read step 1 (Eb5; ink and box disagree, written blue); the right head
`glyph/10/1/1/3/3` -- ink step 1. The binder read the left end off its tall box (step 0) and wrote a slur. A head whose place was not read
from its ink (no `head_place_from_ink`) gives no ink step: as before. The binder-level control (the arc becomes a tie; an arc that must stay
a slur stays one) is the replay of the saved records, ROADMAP 2.593 r14 FINDINGS.
"""
import unittest

from tools.omr.staged import adjudicate
from tools.omr.staged import head_place_ink as H
from tools.omr.staged import record as R
from tools.omr.staged.adjudicators import ownership as O
from tools.omr.staged.record import Log, Q, READERS

ROWS = [
    ("glyph/10/1/1/2/1", Q.NOTEHEAD_STAFF_POSITION, 0.3, {"residual": 0.3, "rounded": 0}),
    ("glyph/10/1/1/2/1", Q.NOTEHEAD_STAFF_POSITION_INK, 1.0,
     {"residual": 0.0, "rounded": 1, "head_place_from_ink": 1, "detector_position_float": 0.3, "head_place_candidates": [1, 0], "head_place_box_disagrees": 0}),
    ("glyph/10/1/1/3/3", Q.NOTEHEAD_STAFF_POSITION, 1.0, {"residual": 0.0, "rounded": 1}),
    ("glyph/10/1/1/3/3", Q.NOTEHEAD_STAFF_POSITION_INK, 1.0, {"residual": 0.0, "rounded": 1, "head_place_from_ink": 1, "detector_position_float": 0.5}),
    # a head whose place was NOT read from its ink (no reading fitted): written as every reader places it
    ("glyph/10/1/1/3/1", Q.NOTEHEAD_STAFF_POSITION, -1.0, {"residual": 0.0, "rounded": -1}),
    ("glyph/10/1/1/3/1", Q.NOTEHEAD_STAFF_POSITION_INK, -1.0, {"residual": 0.0, "rounded": -1, "head_place_refused": "outside the staff: placed as every reader places it"}),
]


def _ev():
    log = Log()
    for s, q, v, d in ROWS:
        g = R.Subject.from_key(s)
        log.observe(g, q, v, reader=READERS.GEOMETRY, frame="cell:%d" % g.cell, **d)
    log.freeze()
    return adjudicate.Evidence(log, R.page(10), adjudicate.REGISTRY[Q.PAGE_ARC_BINDING])


class _Row:
    def __init__(self, key):
        self.subject = R.Subject.from_key(key)


class ArcEndsFromInkPlace(unittest.TestCase):
    def test_both_ends_of_the_oboe_tie_are_at_one_place_by_their_ink(self):
        ev = _ev()
        self.assertEqual(O._ink_end_step(ev, _Row("glyph/10/1/1/2/1")), 1)      # Eb5, not the box's F5 (step 0)
        self.assertEqual(O._ink_end_step(ev, _Row("glyph/10/1/1/3/3")), 1)

    def test_a_head_not_read_from_its_ink_gives_no_ink_step(self):
        self.assertIsNone(O._ink_end_step(_ev(), _Row("glyph/10/1/1/3/1")))

    def test_the_rule_is_on_with_the_switch(self):
        self.assertTrue(H.ARC_ENDS_FROM_INK_PLACE)
        self.assertEqual(H.ARC_END_INK_SOURCE, "ink_place")


if __name__ == "__main__":
    unittest.main()
