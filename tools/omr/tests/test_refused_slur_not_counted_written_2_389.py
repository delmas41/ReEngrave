"""ROADMAP 2.389 (a), STAGED EXPORT: `_page_bound_slur_spans` must not leave a REFUSED slur in `written`.

Brahms p21 tile 20's slur is bound at both ends but its heads sit in two voices (bar 15): refused, nothing in the file, yet `written.add(curve)` ran
first, so `page_arc_slurs_in_file` counted it. A refused slur is counted as not written; the reason counter beside it names why.
"""
import collections

from tools.omr.staged import export as SX


def _dets():
    return [{"glyph": "glyph/0/0/1/6/3", "category": "notehead", "bbox_page": [100, 50, 10, 8]},
            {"glyph": "glyph/0/0/1/6/2", "category": "notehead", "bbox_page": [200, 50, 10, 8]}]


BOUND = {"page_arc/p21/1": {"start": "glyph/0/0/1/6/3", "stop": "glyph/0/0/1/6/2", "pieces": 1}}


def _run(voice_of_fn):
    ms = [{"detections": _dets(), "bbox_page_px": None}]
    counters, written = collections.Counter(), set()
    out = SX._page_bound_slur_spans(ms, dict(BOUND), voice_of_fn(ms[0]["detections"]), set(), written, counters)
    return out, counters, written


def test_two_voices_is_refused_and_not_counted_written():
    out, counters, written = _run(lambda d: {id(d[0]): 1})
    assert out == [] and counters["slur_bound_ends_in_two_voices"] == 1
    assert written == set()


def test_a_slur_that_is_written_stays_written():
    out, counters, written = _run(lambda d: {})
    assert len(out) == 1 and written == set(BOUND)
