"""ROADMAP 2.593 r10 -- THE SEAM: only the readers eight rounds measured (the pitch, and the tie/slur kind that follows it) take a head's
place from its ink; every other reader reads `Q.NOTEHEAD_STAFF_POSITION`, filed with the flag ON exactly as with it OFF. STAGED.

The readers are DERIVED from the code by the flow map (`flow_map.build()`, the same derivation `docs/data-flow.md` is generated from): every
function that reads `Q.NOTEHEAD_STAFF_POSITION_INK` must be named in `head_place_ink.INK_READERS`, and every name there must still read it.
The ink-only detail keys (`head_place_candidates`, `head_place_from_ink`, the `head_place_no_reading` abstention) are filed on that quantity
only, so a function reaches them only by reading it (or being handed a row by a reader that does -- `INK_DETAIL_READERS`).
"""
import os
import unittest
from unittest import mock

from tools.omr.staged import flow_map as FM
from tools.omr.staged import head_place_ink as H
from tools.omr.staged.record import Q


def _flow_readers():
    b = FM.build()
    f = b.fs[Q.NOTEHEAD_STAFF_POSITION_INK]
    out = set()
    for s in list(f.reads_live) + list(f.reads_dead):
        path, fn = s.where.split(":", 1)
        out.add("%s.%s" % (path.rsplit("/", 1)[-1][:-3], fn.split(".")[0]))
    return out


class TestTheSeam(unittest.TestCase):
    def test_every_reader_of_the_ink_place_is_named(self):
        stray = sorted(_flow_readers() - set(H.INK_READERS))
        self.assertEqual(stray, [], "a reader of Q.NOTEHEAD_STAFF_POSITION_INK outside head_place_ink.INK_READERS: %s" % stray)

    def test_every_named_reader_still_reads_it(self):
        gone = sorted(set(H.INK_READERS) - _flow_readers())
        self.assertEqual(gone, [], "INK_READERS names a function that no longer reads the ink place: %s" % gone)

    def test_RED_the_derivation_sees_the_off_place_readers_too(self):
        # the control can fail: the same derivation on the OFF place finds the readers that must NOT be on the list (the dot owner)
        b = FM.build()
        off = {s.where.split(":", 1)[1] for s in list(b.fs[Q.NOTEHEAD_STAFF_POSITION].reads_live) + list(b.fs[Q.NOTEHEAD_STAFF_POSITION].reads_dead)}
        self.assertIn("_pos_verdicts", off)
        self.assertFalse(any(r.endswith("._pos_verdicts") for r in H.INK_READERS))

    def test_the_ink_place_is_read_only_with_the_flag(self):
        with mock.patch.dict(os.environ, {H.ENV: "1"}):
            self.assertEqual(H.place_q(), Q.NOTEHEAD_STAFF_POSITION_INK)
        with mock.patch.dict(os.environ, {H.ENV: "0"}):
            self.assertEqual(H.place_q(), Q.NOTEHEAD_STAFF_POSITION)


if __name__ == "__main__":
    unittest.main()
