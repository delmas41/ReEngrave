"""ROADMAP 2.388 (b) -- a head's size comes from the page or the document, never from the pages gathered earlier (flag
`OMR_FARHEAD_DOC_SHAPE` = path of the document's shape file, default OFF). STAGED GATHER `gather_far_head_ledger_positions`.

Control: the SAME page (a far head on its ledger lines, no clean on-line heads of its own, as every Litolff page) is read with two
different "earlier pages" histories: none, and eight clean heads from earlier pages. OFF the rows differ (held then `no_page_shape`,
versus a position read with a pooled size) -- the cause, and the control can fail. ON they are identical, and name their size source.
The pixels are the 2.56 suite's page (a drawn page, not a scan): NOT a real-scan control.
"""
import json
import os
import pathlib
import tempfile
import unittest
from unittest import mock

from tools.omr.staged import gather
from tools.omr.staged.record import Log, Q
from tools.omr.tests import test_staged_far_head_ledger_2_56 as T

SHAPE = dict(T.SHAPE)


def _rows(env, history_samples):
    gray, box = T._page(ledgers=True, head_pos=-4)
    state = gather.FarHeadState()
    state.pool.extend([dict(SHAPE)] * history_samples)
    with mock.patch.dict(os.environ, env):
        log, g, census = T._run(gray, box, patch=False, state=state)
        gather.finish_far_head_ledger_positions(log, state)
    obs = [(r.value, (r.detail or {}).get("shape_source")) for r in log.rows(Q.FAR_HEAD_LEDGER_POSITION, g)]
    ref = [(r.reason, (r.detail or {}).get("shape_source")) for r in log.refusals(Q.FAR_HEAD_LEDGER_POSITION, g)]
    return obs, ref


class TestPageAloneEqualsPageAmongOthers(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.TemporaryDirectory()
        self.fact = pathlib.Path(self.d.name) / "doc_shape.json"
        self.fact.write_text(json.dumps(dict(width_sp=SHAPE["long_sp"], height_sp=SHAPE["short_sp"], tilt_deg=SHAPE["tilt"])))
        self.ON = {gather.DOC_SHAPE_ENV: str(self.fact)}
        self.OFF = {gather.DOC_SHAPE_ENV: ""}

    def tearDown(self):
        self.d.cleanup()

    def test_OFF_the_page_reads_differently_with_other_pages_before_it(self):
        alone, among = _rows(self.OFF, 0), _rows(self.OFF, 8)
        self.assertNotEqual(alone, among)
        self.assertEqual([r[0] for r in alone[1]], ["no_page_shape"])
        self.assertEqual(len(among[0]), 1)

    def test_ON_the_same_rows_whatever_came_before_and_the_source_is_named(self):
        alone, among = _rows(self.ON, 0), _rows(self.ON, 8)
        self.assertEqual(alone, among)
        self.assertEqual(len(alone[0]), 1)
        self.assertEqual(alone[0][0][1], "document")

    def test_ON_with_no_document_shape_abstains_and_says_none_never_borrows(self):
        missing = {gather.DOC_SHAPE_ENV: str(pathlib.Path(self.d.name) / "absent.json")}
        alone, among = _rows(missing, 0), _rows(missing, 8)
        self.assertEqual(alone, among)
        self.assertEqual(alone[0], [])
        self.assertEqual(alone[1], [("no_page_shape", "none")])


if __name__ == "__main__":
    unittest.main()
