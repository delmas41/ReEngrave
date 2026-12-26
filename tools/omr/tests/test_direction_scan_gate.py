"""The proof that a page is a scan (`direction_text.page_is_scanned`).

The switch that used this proof to skip the word reader on a scan (the
direction-text scan gate) was removed 2026-12-25 (ROADMAP 2.655 round 2):
the reader has run on scans since 2026-10-08 and costs about 18 s a page. The
proof itself stays, with its tests: a page must PROVE a scan rather than fail to
prove an engraving, and `page_is_scanned` is a separate function from
`not page_is_engraved` for exactly that reason.
"""
from __future__ import annotations

import os
import unittest
from types import SimpleNamespace

from tools.omr import direction_text as DT


def _pdf(tmp, name, *, drawings=0, images=(), pages=1):
    """A PDF with a chosen number of vector drawings and image rectangles.

    `images` is a list of coverage fractions of the sheet.
    """
    import fitz
    doc = fitz.open()
    for _ in range(pages):
        page = doc.new_page(width=600, height=800)
        for i in range(drawings):
            page.draw_line(fitz.Point(10, 10 + i), fitz.Point(20, 20 + i))
        for cover in images:
            side = (cover * 600 * 800) ** 0.5
            pix = fitz.Pixmap(fitz.csRGB, fitz.IRect(0, 0, 8, 8), False)
            pix.clear_with(255)
            page.insert_image(fitz.Rect(0, 0, side, side), pixmap=pix)
    path = os.path.join(tmp, name)
    doc.save(path)
    doc.close()
    return SimpleNamespace(pdf_path=path, page_index=0)


class TestPageIsScannedProvesItsOwnSide(unittest.TestCase):

    def setUp(self):
        import tempfile
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = self._tmp.name

    def tearDown(self):
        self._tmp.cleanup()

    def test_one_sheet_covering_raster_is_a_scan(self):
        self.assertTrue(DT.page_is_scanned(
            _pdf(self.tmp, "scan.pdf", drawings=0, images=(0.9,))))

    def test_a_TILED_raster_is_a_scan_too(self):
        """The commonest residue, and the case `OMR_WEIGHT_ROUTING` already
        names: a printing cut into strips has no single big image."""
        self.assertTrue(DT.page_is_scanned(
            _pdf(self.tmp, "tiled.pdf", drawings=0,
                 images=(0.2,) * 5 + (0.1,))))

    def test_vector_art_is_NOT_a_scan(self):
        self.assertFalse(DT.page_is_scanned(
            _pdf(self.tmp, "eng.pdf", drawings=500, images=())))

    def test_a_HYBRID_is_not_proved_either_way(self):
        """Raster AND vector art. Neither proof holds, and the ambiguous band
        keeps the reader ON -- which costs money, not evidence."""
        page = _pdf(self.tmp, "hybrid.pdf", drawings=500, images=(0.9,))
        self.assertFalse(DT.page_is_scanned(page))
        self.assertFalse(DT.page_is_engraved(page))

    def test_a_blank_page_is_not_proved_either_way(self):
        page = _pdf(self.tmp, "blank.pdf", drawings=0, images=())
        self.assertFalse(DT.page_is_scanned(page))
        self.assertFalse(DT.page_is_engraved(page))

    def test_no_pdf_path_is_not_a_scan(self):
        self.assertFalse(DT.page_is_scanned(
            SimpleNamespace(pdf_path=None, page_index=0)))

    def test_an_unopenable_file_is_not_a_scan(self):
        self.assertFalse(DT.page_is_scanned(
            SimpleNamespace(pdf_path="/nope/missing.pdf", page_index=0)))

    def test_a_page_index_past_the_end_is_not_a_scan(self):
        page = _pdf(self.tmp, "short.pdf", images=(0.9,))
        page.page_index = 99
        self.assertFalse(DT.page_is_scanned(page))

    def test_THE_TWO_PROOFS_NEVER_BOTH_HOLD(self):
        """⚠️ If they ever did, one of them is wrong, and the gate would be
        skipping a page the other function calls engraved."""
        for name, kw in (("scan", dict(images=(0.9,))),
                         ("tiled", dict(images=(0.2,) * 5)),
                         ("eng", dict(drawings=500)),
                         ("hybrid", dict(drawings=500, images=(0.9,))),
                         ("blank", {})):
            page = _pdf(self.tmp, name + "2.pdf", **kw)
            with self.subTest(name):
                self.assertFalse(DT.page_is_scanned(page)
                                 and DT.page_is_engraved(page))


if __name__ == "__main__":
    unittest.main()
