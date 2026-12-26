"""ROADMAP 2.607 -- how large an edition is printed, and the order that follows.

Every PDF here is made in the test, in a temporary store (``SCORE_LIBRARY_ROOT``);
none reads ``library/``.  The staves are drawn at 600 dpi at a known spacing, so the
staff-space measure is checked against a number we chose, by the shared staff finder.
"""
from __future__ import annotations

import io
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import fitz
import numpy as np
from PIL import Image

from tools.library import printing, scan_measure
from tools.library import score_library as lib


def _staves(w: int, h: int, spacing: int, n: int = 4) -> np.ndarray:
    page = np.full((h, w), 255, np.uint8)
    y = int(h * 0.12)
    for _ in range(n):
        for k in range(5):
            page[y + k * spacing: y + k * spacing + 2, int(w * 0.08): int(w * 0.92)] = 0
        for x in (int(w * 0.08), int(w * 0.5), int(w * 0.92) - 2):
            page[y: y + 4 * spacing + 2, x: x + 2] = 0
        y += 9 * spacing
    return page


def make_scan(path: Path, w_in: float, h_in: float, spacing: int, mode: str = "1") -> Path:
    """A one-page scan at 600 dpi: an image the size of the page, with staves on it."""
    w, h = int(w_in * 600), int(h_in * 600)
    buf = io.BytesIO()
    pixels = _staves(w, h, spacing)
    if mode == "L":
        pixels[:8, :8] = 128          # a true grey, so the encoder cannot fold it to 1-bit
    Image.fromarray(pixels).convert(mode).save(buf, "PNG")
    doc = fitz.open()
    page = doc.new_page(width=w_in * 72, height=h_in * 72)
    page.insert_image(page.rect, stream=buf.getvalue())
    doc.save(str(path))
    return path


def make_coarse_large_page(path: Path) -> Path:
    """A large page carried by a small image: cheap to make, large as printed."""
    buf = io.BytesIO()
    Image.fromarray(np.full((120, 95), 255, np.uint8)).convert("1").save(buf, "PNG")
    doc = fitz.open()
    page = doc.new_page(width=9.5 * 72, height=12 * 72)
    page.insert_image(page.rect, stream=buf.getvalue())
    doc.save(str(path))
    return path


def make_corrupt(path: Path) -> Path:
    path.write_bytes(b"%PDF-1.4 nothing")
    return path


def make_vector(path: Path) -> Path:
    doc = fitz.open()
    page = doc.new_page(width=8.5 * 72, height=11 * 72)
    page.insert_text((72, 100), "Typeset words " * 20)
    page.draw_line((72, 200), (500, 200))
    doc.save(str(path))
    return path


class TestMeasureFromTheFile(unittest.TestCase):
    def test_one_bit_scan_page_pixels_dpi_and_staff_space(self):
        with tempfile.TemporaryDirectory() as d:
            m = scan_measure.measure_pdf(make_scan(Path(d) / "a.pdf", 2.4, 3.2, 16))
        self.assertEqual(m["kind"], "scan")
        self.assertEqual(m["page_in"], [2.4, 3.2])
        self.assertEqual(m["image_px"], [1440, 1920])
        self.assertEqual((m["bit_depth"], m["colour"]), (1, "1-bit"))
        self.assertEqual(m["dpi_effective"], 600)
        self.assertAlmostEqual(m["staff_space_px_render"], 16, delta=1)
        self.assertAlmostEqual(m["staff_space_mm"], 16 / 600 * 25.4, delta=0.05)
        self.assertAlmostEqual(m["staff_space_px_scan"], m["staff_space_px_render"], delta=0.2)

    def test_grey_is_told_from_one_bit_and_staff_space_can_be_left_owed(self):
        with tempfile.TemporaryDirectory() as d:
            m = scan_measure.measure_pdf(make_scan(Path(d) / "g.pdf", 2.4, 3.2, 16, "L"),
                                         staff_space=False)
        self.assertEqual((m["bit_depth"], m["colour"]), (8, "grey"))
        self.assertTrue(m["staff_space_owed"])
        self.assertNotIn("staff_space_mm", m)

    def test_a_pdf_with_no_page_image_is_said_to_be_vector_and_no_scan_fact_is_invented(self):
        with tempfile.TemporaryDirectory() as d:
            m = scan_measure.measure_pdf(make_vector(Path(d) / "v.pdf"), staff_space=False)
        self.assertEqual(m["kind"], "vector")
        self.assertTrue(m["has_text_layer"])
        for key in ("image_px", "bit_depth", "dpi_effective"):
            self.assertNotIn(key, m)

    def test_sampling_stays_in_the_middle_of_the_book(self):
        picks = scan_measure.sample_page_indexes(100)
        self.assertEqual(len(picks), 5)
        self.assertTrue(all(25 <= i < 75 for i in picks))
        self.assertEqual(scan_measure.sample_page_indexes(3), [0, 1, 2])


def _scan_block(w, h, mm, px=None):
    b = {"version": 1, "kind": "scan", "page_in": [w, h], "staff_space_mm": mm}
    if px is not None:
        b["staff_space_px_scan"] = px
    return b


class TestThePocketRule(unittest.TestCase):
    """Both sides of the boundary, on the two real Beethoven printings and their neighbours."""

    def test_the_two_beethoven_printings(self):
        self.assertEqual(printing.printed_class(_scan_block(4.83, 6.35, 0.67, 15.8)), "pocket")
        self.assertEqual(printing.printed_class(_scan_block(9.02, 12.02, 1.29, 30.5)), "full")

    def test_a_coarse_scan_of_a_large_page_is_never_pocket(self):
        # Brahms 1, the 300 dpi printing: 12.9 pixels to a staff space on a 9.5 x 12 in page.
        self.assertEqual(printing.printed_class(_scan_block(9.5, 12.0, 1.10, 12.9)), "full")

    def test_a_fine_scan_of_a_small_page_is_still_pocket(self):
        self.assertEqual(printing.printed_class(_scan_block(4.8, 6.4, 0.68, 60.0)), "pocket")

    def test_the_boundary_sits_between_the_nearest_held_pages_and_says_when_it_is_near(self):
        small = _scan_block(6.0, 8.99, 1.33, 26.4)       # Glinka, the largest pocket page we hold
        large = _scan_block(6.38, 9.01, 1.11, 6.2)       # Haydn, the smallest full page we hold
        self.assertEqual(printing.printed_class(small), "pocket")
        self.assertEqual(printing.printed_class(large), "full")
        self.assertTrue(printing.near_boundary(small) and printing.near_boundary(large))
        self.assertIn("near the boundary", printing.describe(small))
        self.assertFalse(printing.near_boundary(_scan_block(9.02, 12.02, 1.29)))

    def test_the_staff_space_on_paper_does_not_decide_the_class(self):
        # Rachmaninoff, The Bells: a dense 9.6 in page printed at 0.60 mm.
        self.assertEqual(printing.printed_class(_scan_block(6.41, 9.57, 0.60, 10.7)), "full")
        self.assertEqual(printing.printed_class(_scan_block(5.2, 7.5, 1.40, 30)), "pocket")

    def test_a_thumbnail_scan_with_a_placeholder_resolution_is_unknown_not_pocket(self):
        self.assertEqual(printing.printed_class(_scan_block(2.38, 2.82, 0.25, 3.9)), "unknown")

    def test_unmeasured_is_unknown(self):
        self.assertEqual(printing.printed_class(None), "unknown")
        self.assertEqual(printing.printed_class({"kind": "unreadable"}), "unknown")


class TestTheLargestPrintingFirst(unittest.TestCase):
    ROWS = [
        {"kind": "edition", "work_id": "w", "imslp_id": "1", "scan": _scan_block(4.83, 6.35, 0.67, 15.8)},
        {"kind": "edition", "work_id": "w", "imslp_id": "2", "scan": _scan_block(9.02, 12.02, 1.29, 30.5)},
        {"kind": "edition", "work_id": "w", "imslp_id": "3", "scan": _scan_block(9.15, 12.04, 1.07, 25.4)},
        {"kind": "edition", "work_id": "other", "imslp_id": "9", "scan": _scan_block(9, 12, 1.2, 30)},
    ]

    def test_order_is_largest_printing_then_finest_scan_and_pocket_carries_its_name(self):
        rows = printing.editions_of_work("w", sidecars=self.ROWS)
        self.assertEqual([r["imslp_id"] for r in rows], ["3", "2", "1"])
        self.assertEqual([printing.pocket_label(r["scan"]) for r in rows], ["", "", "POCKET"])

    def test_the_reengrave_ranking_puts_a_pocket_source_last_whatever_its_score(self):
        from tools.reengrave import planning

        def held(imslp, scan, publisher):
            return {"kind": "edition", "work_id": "beethoven--symphony-5", "imslp_id": imslp,
                    "path": f"editions/x/{imslp}.pdf", "publisher": publisher, "pages": 88,
                    "image_type": "Normal Scan", "scan": scan}

        catalog = {"entries": [
            held("1", _scan_block(4.83, 6.35, 0.67, 15.8), "Breitkopf & Hartel, Leipzig, 1862"),
            held("2", _scan_block(9.02, 12.02, 1.29, 30.5), "Henry Litolff's Verlag, 1870"),
        ]}
        with mock.patch.object(planning.bw, "score_candidate",
                               side_effect=lambda c, fam: 90.0 if c["imslp_id"] == "1" else 10.0):
            ranked = planning.rank_editions("beethoven--symphony-5", catalog=catalog, wishlist_rows=[])
        self.assertEqual([c["imslp_id"] for c in ranked], ["2", "1"])
        self.assertTrue(ranked[1]["printing"].startswith("pocket"))


class _Store:
    def __init__(self, test: unittest.TestCase):
        self.tmp = tempfile.TemporaryDirectory()
        test.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        patcher = mock.patch.dict(os.environ, {"SCORE_LIBRARY_ROOT": str(self.root)})
        patcher.start()
        test.addCleanup(patcher.stop)

    def add(self, name: str, make, *, work="w--1", sha="aa", **kw) -> Path:
        folder = self.root / "editions" / "c" / "w"
        folder.mkdir(parents=True, exist_ok=True)
        pdf = make(folder / f"{name}.pdf", **kw)
        lib.sidecar_path(pdf).write_text(json.dumps(
            {"kind": "edition", "work_id": work, "source": "imslp", "sha256": sha,
             "imslp_id": name, "title": "T"}))
        return pdf


class TestBackfill(unittest.TestCase):
    def test_the_backfill_records_a_block_keeps_every_other_field_and_is_idempotent(self):
        store = _Store(self)
        pdf = store.add("pocket", make_scan, w_in=2.4, h_in=3.2, spacing=16)
        side = lib.sidecar_path(pdf)

        self.assertEqual(scan_measure.measure_all(), {"measured": 1, "current": 0, "failed": 0})
        first = side.read_bytes()
        data = json.loads(first)
        self.assertEqual(data["title"], "T")
        self.assertEqual(data["scan"]["page_in"], [2.4, 3.2])
        self.assertEqual(data["scan"]["sha256"], "aa")

        self.assertEqual(scan_measure.measure_all(), {"measured": 0, "current": 1, "failed": 0})
        self.assertEqual(side.read_bytes(), first)

    def test_a_quick_pass_leaves_the_staff_space_owed_and_the_next_full_run_fills_it(self):
        store = _Store(self)
        pdf = store.add("a", make_scan, w_in=2.4, h_in=3.2, spacing=16)
        scan_measure.measure_all(staff_space=False)
        self.assertTrue(json.loads(lib.sidecar_path(pdf).read_text())["scan"]["staff_space_owed"])
        self.assertEqual(scan_measure.measure_all()["measured"], 1)
        self.assertNotIn("staff_space_owed", json.loads(lib.sidecar_path(pdf).read_text())["scan"])

    def test_a_changed_file_is_measured_again_and_one_work_can_be_asked_for(self):
        store = _Store(self)
        pdf = store.add("a", make_scan, w_in=2.4, h_in=3.2, spacing=16)
        store.add("b", make_scan, work="other--1", w_in=2.4, h_in=3.2, spacing=16)
        self.assertEqual(scan_measure.measure_all(work="w--1")["measured"], 1)
        side = lib.sidecar_path(pdf)
        data = json.loads(side.read_text())
        data["sha256"] = "bb"
        side.write_text(json.dumps(data))
        self.assertEqual(scan_measure.measure_all(work="w--1")["measured"], 1)

    def test_a_corrupt_pdf_is_recorded_as_unreadable_and_does_not_stop_the_run(self):
        store = _Store(self)
        store.add("ok", make_scan, w_in=2.4, h_in=3.2, spacing=16)
        bad = store.add("bad", make_corrupt)
        counts = scan_measure.measure_all()
        self.assertEqual(counts["measured"] + counts["failed"], 2)
        self.assertEqual(json.loads(lib.sidecar_path(bad).read_text())["scan"]["kind"], "unreadable")


class TestThePocketWarning(unittest.TestCase):
    def _store(self):
        store = _Store(self)
        small = store.add("small", make_scan, w_in=3.4, h_in=5.2, spacing=16)
        big = store.add("big", make_coarse_large_page)
        # A large page printed with ordinary spacing, made cheaply: record the block, not the pixels.
        lib.set_sidecar_block(big, "scan", _scan_block(9.02, 12.02, 1.29, 30.5))
        scan_measure.measure_edition(small, staff_space=True)
        return small, big

    def test_one_line_names_the_pocket_source_and_the_larger_printing(self):
        small, big = self._store()
        note = printing.pocket_notice(small)
        self.assertIn("POCKET-SIZE", note)
        self.assertIn("big.pdf", note)
        self.assertNotIn("\n", note)

    def test_nothing_is_said_for_a_full_size_source_or_a_file_outside_the_library(self):
        small, big = self._store()
        self.assertIsNone(printing.pocket_notice(big))
        with tempfile.TemporaryDirectory() as d:
            self.assertIsNone(printing.pocket_notice(make_scan(Path(d) / "x.pdf", 3.4, 5.2, 16)))

    def test_with_no_larger_printing_held_it_says_so(self):
        store = _Store(self)
        small = store.add("small", make_scan, w_in=3.4, h_in=5.2, spacing=16)
        scan_measure.measure_edition(small)
        self.assertIn("no larger printing", printing.pocket_notice(small))


if __name__ == "__main__":
    unittest.main()


@unittest.skipUnless((lib.MACHINE_ROOT / "library" / "editions" / "beethoven" / "symphony-5-op67").exists(),
                     "the Beethoven 5 editions are not held on this machine")
class TestTheTwoRealBeethovenPrintings(unittest.TestCase):
    """SLOW (reads the two real files): the pocket Litolff and the full-size Litolff, one engraving."""

    def test_pocket_and_full_size_litolff(self):
        folder = lib.MACHINE_ROOT / "library" / "editions" / "beethoven" / "symphony-5-op67"
        pocket = next(folder.glob("*imslp984073.pdf"))
        full = next(folder.glob("*imslp575951.pdf"))
        a, b = scan_measure.measure_pdf(pocket), scan_measure.measure_pdf(full)
        self.assertEqual((a["page_in"], a["image_px"]), ([4.83, 6.35], [2897, 3813]))
        self.assertEqual((b["page_in"], b["image_px"]), ([9.02, 12.02], [5409, 7207]))
        self.assertAlmostEqual(a["staff_space_px_render"], 15.8, delta=1.5)
        self.assertAlmostEqual(b["staff_space_px_render"], 30.5, delta=1.5)
        self.assertEqual((printing.printed_class(a), printing.printed_class(b)), ("pocket", "full"))


try:
    import pytest as _pytest
    TestTheTwoRealBeethovenPrintings = _pytest.mark.slow(TestTheTwoRealBeethovenPrintings)
except ImportError:  # pragma: no cover
    pass
