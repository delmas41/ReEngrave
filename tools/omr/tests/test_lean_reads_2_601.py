"""ROADMAP 2.601 round 2: the saved read keeps the lean reads (`lane_report.lean_reads`, the mini-record's last key `lean_reads`).

Additive only: every reader of the mini-record (judged's streamed readers, lane_report's own) reads the same thing from a file with
`lean_reads` as from the same file without it, and the loss ledger falls back to "cannot tell" on a read without it."""
import json
import pathlib
import tempfile
import unittest

from tools.omr.staged import judged as J
from tools.omr.staged import lane_report as L
from tools.omr.staged import loss_ledger as LL

DATA = pathlib.Path(__file__).parent / "data_loss_ledger_2_601"


def _record():
    big = list(range(400))
    return {
        "observations": [
            {"id": "obs:1", "subject": "glyph/2/0/0/3/1", "quantity": "notehead_staff_position", "value": -7.58, "reader": "geometry",
             "basis": [], "detail": {"residual": 0.42, "rounded": -8}},
            {"id": "obs:2", "subject": "glyph/2/0/0/3/9", "quantity": "accidental_staff_position", "value": -8.1, "reader": "geometry",
             "basis": [], "detail": {"alteration": "natural", "family": {"long": big}}},
            {"id": "obs:3", "subject": "glyph/5/0/0/3/9", "quantity": "accidental_staff_position", "value": 1, "reader": "geometry"},
            {"id": "obs:4", "subject": "glyph/2/0/0/3/1", "quantity": "glyph_box", "value": ["noteheadBlack"], "detail": {}},
        ],
        "abstentions": [
            {"id": "abs:1", "subject": "glyph/2/0/0/4/90001", "quantity": "direction_word", "reader": "surya", "reason": "no_reading",
             "detail": {"page_n_read": 15}},
        ],
        "verdicts": [
            {"id": "vrd:1", "subject": "glyph/2/0/0/3/9", "quantity": "accidental_owner", "outcome": "decided", "value": "glyph/2/0/0/3/2",
             "decider": "adjudicate_accidental_owner", "reason": "immediately_right_same_position", "considered": big, "used": ["obs:2"],
             "correlated": [big], "basis": big, "excluded": [], "missing": ["x"], "candidates": [], "margin": None, "supersedes": None,
             "basis_from": "considered", "detail": {"alteration": "natural"}},
            {"id": "vrd:2", "subject": "glyph/2/0/0/3/1", "quantity": "duration", "outcome": "decided", "value": {"beats": 1},
             "decider": "adjudicate_duration", "reason": "x", "considered": big},
        ],
    }


class LeanReads(unittest.TestCase):
    def test_keeps_the_listed_quantities_on_the_counted_pages_without_evidence_lists(self):
        rows = L.lean_reads(_record(), [2])
        self.assertEqual(sorted((r["row"], r["quantity"]) for r in rows), [
            ("abstention", "direction_word"), ("observation", "accidental_staff_position"), ("observation", "notehead_staff_position"),
            ("verdict", "accidental_owner")])
        ao = next(r for r in rows if r["quantity"] == "accidental_owner")
        for k in L.LEAN_DROP:
            self.assertNotIn(k, ao)
        self.assertEqual((ao["value"], ao["reason"], ao["missing"]), ("glyph/2/0/0/3/2", "immediately_right_same_position", ["x"]))
        sign = next(r for r in rows if r["quantity"] == "accidental_staff_position")
        self.assertEqual(sign["detail"], {"alteration": "natural", "_dropped": ["family"]})

    def test_every_listed_group_is_a_quantity_the_ledger_names(self):
        self.assertEqual(set(L.LEAN_GROUPS) - set(LL.MISSING), set())

    def test_old_readers_read_the_same_from_a_file_with_lean_reads(self):
        old = json.loads((DATA / "fixture.mini-record.json").read_text())
        new = dict(old)
        new["lean_reads"] = L.lean_reads(_record(), [2])
        with tempfile.TemporaryDirectory() as td:
            po, pn = pathlib.Path(td) / "old.json", pathlib.Path(td) / "new.json"
            po.write_text(json.dumps(old))
            pn.write_text(json.dumps(new))
            for key in ("observations", "verdicts", "abstentions"):
                self.assertEqual(list(J.iter_array(po, key)), list(J.iter_array(pn, key)), key)
            subs = sorted({o["subject"] for o in old["observations"]})
            self.assertEqual(J.page_boxes(po, subs), J.page_boxes(pn, subs))
            self.assertEqual(J.standing_for(po, subs), J.standing_for(pn, subs))
            self.assertEqual(J.place_boxes(po, [2]), J.place_boxes(pn, [2]))
            self.assertEqual(L.glyph_boxes(J.iter_array(po, "observations")), L.glyph_boxes(J.iter_array(pn, "observations")))
            self.assertFalse(LL.has_key(po, "lean_reads"))
            self.assertTrue(LL.has_key(pn, "lean_reads"))
            self.assertFalse(LL.Record(po, [2]).lean)
            rec = LL.Record(pn, [2])
            self.assertTrue(rec.lean)
            self.assertEqual(rec.standing("glyph/2/0/0/3/9", "accidental_owner")["raw"], "glyph/2/0/0/3/2")
            self.assertEqual(len(rec.lean_in((2, 0, 0, 3), "accidental_staff_position")), 1)


if __name__ == "__main__":
    unittest.main()
