"""ROADMAP 2.388 r2 -- the step that WRITES the document's head-shape file (flag `OMR_FARHEAD_DOC_SHAPE=build:<path>`), and the real-record
control for why it is needed. STAGED GATHER `gather_far_head_ledger_positions` / `finish_far_head_ledger_positions`.

Real control (no machine run): `data_far_head_pool_by_page_litolff_20261202.json` is read off the saved 20261202-night Litolff record -- for
each page, the size source its far heads were read with ("document pool n=K": K is the pool of clean heads over the pages gathered so far).
The record keeps no per-head measurement, so the SHAPE VALUES are not in it; the counts and sources are, and they show the cause: pages
1-15 each have fewer than the minimum of clean heads of their own (alone, each abstains `no_page_shape`), and a page's size was the median of
whichever earlier pages happened to be in the pool (K = 9, 10, 11, 12, 15, 17, 20 on successive pages).
The build tests below use a drawn page (the 2.56 suite's) with injected samples: NOT a real-scan control (said so, never claimed).
"""
import json
import os
import pathlib
import tempfile
import unittest
from unittest import mock

from tools.omr.annotate import far_head_reader as FH
from tools.omr.staged import gather
from tools.omr.staged.record import Log, Q
from tools.omr.tests import test_staged_far_head_ledger_2_56 as T

FIX = pathlib.Path(__file__).parent / "data_far_head_pool_by_page_litolff_20261202.json"
MIN = FH.MIN_PAGE_SHAPE_HEADS


def _sample(long_sp, short_sp, tilt):
    return dict(long_sp=long_sp, short_sp=short_sp, tilt=tilt)


class _SamplePage(FH.FarHeadPage):
    """The real page reader, its clean-head samples handed in (the drawn page has none of its own)."""
    EXTRA: list = []

    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.samples = list(type(self).EXTRA)
        own = FH.pooled_shape(self.samples)
        if own is not None:
            self.adopt(own, f"page n={len(self.samples)}")


def _page_rows(env, samples, state):
    gray, box = T._page(ledgers=True, head_pos=-4)
    sub = type("S", (_SamplePage,), {"EXTRA": samples})
    with mock.patch.dict(os.environ, env), mock.patch.object(FH, "FarHeadPage", sub):
        log = Log()
        g = T.R_glyph(0, 0, 0, 0, 0)
        log.observe(g, Q.NOTEHEAD_STAFF_POSITION, -4.0, reader="geometry", frame="cell:0", residual=0.0, rounded=-4)
        dets = {T.R_cell(0, 0, 0, 0).to_key(): [T._Det(box)]}
        census = gather.gather_far_head_ledger_positions(log, T._Pws(gray), [T._Cell()], {0: (0, 0)}, dets, state)
    return log, g, census


def _filed(log, g):
    obs = [(r.value, (r.detail or {}).get("shape_source")) for r in log.rows(Q.FAR_HEAD_LEDGER_POSITION, g)]
    ref = [(r.reason, (r.detail or {}).get("shape_source")) for r in log.refusals(Q.FAR_HEAD_LEDGER_POSITION, g)]
    return obs, ref


PAGES = {"A": [_sample(1.40, 1.05, 28.0)] * 3, "B": [_sample(1.50, 1.10, 30.0)] * 3, "C": [_sample(1.30, 1.00, 26.0)] * 3}


def _whole_run(path, order, flag_prefix="build:"):
    """One shared state over the pages in `order`; returns {page: (obs, refusals)}."""
    state = gather.FarHeadState()
    env = {gather.DOC_SHAPE_ENV: flag_prefix + str(path)}
    filed, held = {}, []
    for i, name in enumerate(order):
        log, g, census = _page_rows(env, PAGES[name], state)
        if census["held"]:
            held.append(i)          # its reading is filed at the end of the run, into the run's one log
        else:
            filed[i] = _filed(log, g)
    end_log = Log()
    with mock.patch.dict(os.environ, env):
        gather.finish_far_head_ledger_positions(end_log, state)
    end_obs, end_ref = _filed(end_log, T.R_glyph(0, 0, 0, 0, 0))
    ends = [("read",) + o for o in end_obs] + [("abstained",) + r for r in end_ref]
    assert len(ends) == len(held), (ends, held)
    results = {i: (("read",) + f[0][0] if f[0] else ("abstained",) + f[1][0]) for i, f in filed.items()}
    results.update(dict(zip(held, ends)))
    return [results[i] for i in range(len(order))]


class TestRealRecordCause(unittest.TestCase):
    """From the saved 20261202-night Litolff record: why the file is needed."""

    def setUp(self):
        self.pages = json.loads(FIX.read_text())["pages"]

    def _pool_n(self, pg):
        return int(self.pages[str(pg)]["sources"][0].rsplit("n=", 1)[1])

    def test_every_litolff_page_alone_has_too_few_clean_heads_and_its_size_was_the_pool_of_earlier_pages(self):
        # pages 1-7 together held 9 (read together when the pool first reached the minimum; a page of 8+ of its own would say "page n=")
        own = {}
        prev = self._pool_n(7)
        for pg in range(8, 16):
            own[pg] = self._pool_n(pg) - prev          # this page's own clean heads = what it added to the pool
            prev = self._pool_n(pg)
        self.assertTrue(all(n < MIN for n in own.values()), own)       # alone: no_page_shape on every one of pages 1-15
        self.assertGreater(len({self._pool_n(pg) for pg in range(1, 16)}), 6)   # a different pool behind different pages
        self.assertTrue(all(self.pages[str(pg)]["sources"][0].startswith("document pool") for pg in range(1, 16)))

    def test_the_pool_depends_on_page_order(self):
        # the same per-page counts, gathered last page first, first reach the minimum on a different page
        counts = {pg: (self._pool_n(pg) - (self._pool_n(pg - 1) if pg > 8 else self._pool_n(7))) for pg in range(8, 16)}
        counts[1] = self._pool_n(7)

        def first_page_to_reach(order):
            n = 0
            for pg in order:
                n += counts[pg]
                if n >= MIN:
                    return pg
        self.assertNotEqual(first_page_to_reach([1, 8, 9, 10, 11, 12, 13, 14, 15]),
                            first_page_to_reach([15, 14, 13, 12, 11, 10, 9, 8, 1]))


class TestTheBuildStep(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.TemporaryDirectory()
        self.path = pathlib.Path(self.d.name) / "farhead_shape.json"

    def tearDown(self):
        self.d.cleanup()

    def test_the_file_is_the_same_whatever_the_page_order_and_every_page_names_the_source(self):
        a = _whole_run(self.path, "ABC")
        fa = json.loads(self.path.read_text())
        self.path.unlink()
        b = _whole_run(self.path, "CBA")
        fb = json.loads(self.path.read_text())
        self.assertEqual(fa, fb)
        self.assertEqual(a, b[::-1])
        for row in a:
            self.assertEqual(row, ("read", -4, "document built n=9"))
        self.assertEqual(fa["height_sp"], 1.05)    # the median of nine heads, 3 each of 1.00 / 1.05 / 1.10

    def test_a_page_run_with_the_file_reads_as_in_the_whole_run_and_names_document(self):
        whole = _whole_run(self.path, "ABC")
        for name, w in zip("ABC", whole):
            log, g, _c = _page_rows({gather.DOC_SHAPE_ENV: str(self.path)}, PAGES[name], None)
            obs, _ref = _filed(log, g)
            self.assertEqual(obs, [(w[1], "document")])

    def test_a_run_of_one_page_never_writes_and_says_none(self):
        log, g, _c = _page_rows({gather.DOC_SHAPE_ENV: "build:" + str(self.path)}, PAGES["A"], None)
        self.assertFalse(self.path.exists())
        self.assertEqual(_filed(log, g), ([], [("no_page_shape", "none")]))

    def test_a_document_below_the_minimum_writes_nothing_and_abstains(self):
        PAGES["F"] = [_sample(1.4, 1.05, 28.0)] * 2
        try:
            res = _whole_run(self.path, "FF")
        finally:
            del PAGES["F"]
        self.assertFalse(self.path.exists())
        self.assertEqual(res, [("abstained", "no_page_shape", "none")] * 2)

    def test_a_page_with_its_own_clean_heads_reads_with_them_never_the_document(self):
        PAGES["O"] = [_sample(1.4, 1.05, 28.0)] * MIN
        try:
            res = _whole_run(self.path, "AO")
        finally:
            del PAGES["O"]
        self.assertEqual(res[1], ("read", -4, f"page n={MIN}"))
        self.assertEqual(res[0], ("read", -4, f"document built n={3 + MIN}"))


if __name__ == "__main__":
    unittest.main()
