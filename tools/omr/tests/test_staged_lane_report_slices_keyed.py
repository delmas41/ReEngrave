"""Lane-report slices are keyed by their page list (tooling only; no flag, no exported byte).

The real hazard: `slice_dir(plate, tag)` was ONE folder rebuilt in place whenever the page list changed, so two runs with
different page lists overlapping in time read each other's half-written slice. Tiny fake records stand in for the night record.
"""
from __future__ import annotations

import json
import os
import pathlib
import tempfile
import time
import unittest

from tools.omr.staged import lane_report as L

TAG = "faketag"


def _write_record(path: pathlib.Path) -> None:
    obs = [{"subject": "glyph/%d/1" % p, "quantity": "q"} for p in range(1, 12)] + [{"subject": "document", "quantity": "d"}]
    path.write_text(json.dumps({"observations": obs, "abstentions": [], "verdicts": []}))


class TestKeyedSlices(unittest.TestCase):
    def setUp(self):
        self.tmp = pathlib.Path(tempfile.mkdtemp())
        self._orig = (L.RECORDS, L.LOCK)
        L.RECORDS = self.tmp
        L.LOCK = self.tmp / ".lock"
        _write_record(L.record_path("litolff", TAG))
        self.q = lambda *a: None

    def tearDown(self):
        L.RECORDS, L.LOCK = self._orig

    def pages_in(self, d):
        rows = [json.loads(x) for x in (d / "observations.jsonl").read_text().splitlines()]
        return sorted({L.page_of(r["subject"]) for r in rows if L.page_of(r["subject"]) is not None})

    def test_two_page_lists_two_folders_and_same_list_reuses(self):
        a = L.ensure_slices("litolff", [1, 2, 3], TAG, log=self.q)
        b = L.ensure_slices("litolff", [1, 5], TAG, log=self.q)
        self.assertNotEqual(a, b)
        self.assertEqual(self.pages_in(a), [1, 2, 3])
        self.assertEqual(self.pages_in(b), [1, 5])        # the second run did not rewrite the first's folder
        body = (a / "observations.jsonl").read_text()
        self.assertEqual(L.ensure_slices("litolff", [3, 2, 1], TAG, log=self.q), a)
        self.assertEqual((a / "observations.jsonl").read_text(), body)

    def test_a_half_built_temp_dir_is_never_read(self):
        a = L.ensure_slices("litolff", [1, 2], TAG, log=self.q)
        half = a.parent / ".tmp-deadbeef-xyz"
        half.mkdir()
        (half / "observations.jsonl").write_text("{broken")
        k = L.keyed_slice_dir("litolff", [1, 9], TAG)
        self.assertFalse(L._complete(k))                  # nothing at the key yet
        b = L.ensure_slices("litolff", [1, 9], TAG, log=self.q)
        self.assertEqual(self.pages_in(b), [1, 9])
        self.assertTrue(half.exists())                    # young temp dirs are left for their builder
        self.assertNotEqual(b, half)

    def test_old_layout_used_only_on_exact_stamp(self):
        old = L.slice_dir("litolff", TAG)
        old.mkdir(parents=True)
        for kind in ("observations", "abstentions", "verdicts"):
            (old / ("%s.jsonl" % kind)).write_text("")
        (old / "stamp.json").write_text(json.dumps(L._slice_stamp("litolff", [1, 2], TAG)))
        self.assertEqual(L.ensure_slices("litolff", [2, 1], TAG, log=self.q), old)
        other = L.ensure_slices("litolff", [1, 2, 4], TAG, log=self.q)
        self.assertNotEqual(other, old)
        self.assertEqual(json.loads((old / "stamp.json").read_text())["pages"], [1, 2])     # never rewritten

    def test_prune_keeps_recent_and_removes_idle_extras(self):
        ds = [L.ensure_slices("litolff", [1, n], TAG, log=self.q) for n in range(2, 11)]    # 9 slices
        self.assertTrue(all(d.exists() for d in ds))      # all recent: nothing removed
        old = time.time() - 13 * 3600
        for i, d in enumerate(ds[:4]):
            os.utime(d / "stamp.json", (old + i, old + i))
        L._prune_keyed(ds[0].parent, ds[-1])
        self.assertEqual([d.exists() for d in ds], [False, False, False, True, True, True, True, True, True])


if __name__ == "__main__":
    unittest.main()
