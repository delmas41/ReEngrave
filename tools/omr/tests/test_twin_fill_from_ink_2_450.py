"""ROADMAP 2.450 -- one printed head, one fill: two boxes on one head take its fill from its ink (STAGED ADJUDICATE,
`OMR_TWIN_FILL_FROM_INK`, default ON; `rhythm._twin_class_from_ink`).

THE RULE, as a musician says it: a head is black or hollow by its ink. Where the detector drew two boxes on one printed head, one called
black and one hollow, both are that one head, and both are as black or as hollow as the head's own ink -- never as the box was called.
Never where the head's ink is unread or divided, never against a black head's own first fill read (2.220 fix B), never by box class.

CAUSE: each box of one head was decided on its own; a hollow-classed box is a half from its class alone, so two boxes on one black head
decided a quarter and a half, and the stem's value then wrote the black head as a half (or the chord was held unwritten).

Real marks (fixture `twin_fill_from_ink_2_450.json.gz`: the GATHER rows of each cell in the 20261210-night records, with every row they
name). FAIL OFF / PASS ON (our crop look at the print, labelled ours): Brahms 4/0/11/5/0+14 and 7/1/1/6/1+12 (a black head, written a half
on main), Litolff 4/0/6/0/1+5 (a black head written a half), Litolff 9/0/0/5/7+8 (a hollow head; its chord held unwritten on main).
NEVER (unchanged OFF and ON): Brahms 3/0/7/0/8 (a flagged black head whose trimmed ink reads a slit; the black box's own first read says
black), Litolff 9/0/0/2/1 (a hollow head whose black box's first read says black: divided, left as it is), Litolff 15/0/0/0/5 (the head's
ink unread), Litolff 6/1/0/10/11 (a black box twinned with a whole box: half or whole is its stem's question).
"""
from __future__ import annotations

import gzip
import json
import os
import pathlib
import unittest
from unittest import mock

from tools.omr.staged import adjudicate
from tools.omr.staged import adjudicators  # noqa: F401
from tools.omr.staged.adjudicators import rhythm as RH
from tools.omr.staged.record import Q, Subject
from tools.omr.staged.review import rerun as RR

FX = json.loads(gzip.decompress((pathlib.Path(__file__).parent / "fixtures" / "twin_fill_from_ink_2_450.json.gz").read_bytes()))
FLAG = RH.TWIN_FILL_ENV

#: (cell key, the two boxes of one head, written value OFF of each, written value ON of both)
FIXED = [("brahms|cell/4/0/11/5", ("glyph/4/0/11/5/0", "glyph/4/0/11/5/14"), (1.0, 2.0), 1.0),
         ("brahms|cell/7/1/1/6", ("glyph/7/1/1/6/1", "glyph/7/1/1/6/12"), (1.0, 2.0), 1.0),
         ("litolff|cell/4/0/6/0", ("glyph/4/0/6/0/1", "glyph/4/0/6/0/5"), (1.0, 2.0), 1.0),
         ("litolff|cell/9/0/0/5", ("glyph/9/0/0/5/7", "glyph/9/0/0/5/8"), (1.0, 2.0), 2.0)]
NEVER = [("brahms|cell/3/0/7/0", ("glyph/3/0/7/0/8", "glyph/3/0/7/0/14")),
         ("litolff|cell/9/0/0/2", ("glyph/9/0/0/2/1", "glyph/9/0/0/2/7")),
         ("litolff|cell/15/0/0/0", ("glyph/15/0/0/0/5", "glyph/15/0/0/0/10")),
         # a black box twinned with a WHOLE box on a stemmed head: half or whole is the stem's question, never the fill's (page read r1
         # made the black box a whole and moved the chord's value)
         ("litolff|cell/6/1/0/10", ("glyph/6/1/0/10/11", "glyph/6/1/0/10/5"))]

_CACHE = {}


def _run(key, on):
    if (key, on) not in _CACHE:
        with mock.patch.dict(os.environ, {FLAG: "1" if on else "0"}):
            log, _ = RR.rebuild_gather(FX[key])
            adjudicate.run(log)
        _CACHE[(key, on)] = log
    return _CACHE[(key, on)]


def _value(log, glyph):
    v = log.verdict(Q.DURATION, Subject.from_key(glyph))
    if v is None:
        return None
    return (v.outcome.name, (v.value or {}).get("written") if isinstance(v.value, dict) else None, v.reason)


class TwinFillFromInk(unittest.TestCase):

    def test_flag_default_on(self):
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop(FLAG, None)
            self.assertTrue(RH.twin_fill_from_ink_enabled())
        for w in ("0", "", "false", "no", "off"):
            with mock.patch.dict(os.environ, {FLAG: w}):
                self.assertFalse(RH.twin_fill_from_ink_enabled())

    def test_twins_disagree_off(self):
        for key, boxes, off, _on in FIXED:
            with self.subTest(key):
                log = _run(key, False)
                self.assertEqual(tuple(_value(log, b)[1] for b in boxes), off)

    def test_twins_take_the_inks_fill_on(self):
        for key, boxes, _off, on in FIXED:
            with self.subTest(key):
                log = _run(key, True)
                for b in boxes:
                    self.assertEqual(_value(log, b)[:2], ("DECIDED", on))
                moved = [b for b in boxes if _value(_run(key, False), b)[1] != on]
                for b in moved:
                    tf = (log.verdict(Q.DURATION, Subject.from_key(b)).detail or {}).get("twin_fill_from_ink") or {}
                    self.assertEqual(tf.get("rule"), RH.TWIN_FILL_RULE)
                    self.assertTrue(set(boxes) <= set(tf.get("same_head_boxes") or ()))     # 9/0/0/5 has a third box on the head

    def test_hollow_by_ink_alone_is_written_guessed(self):
        """A black-classed box read hollow only by the head's ink is one witness: GUESSED (blue), never promoted to plain."""
        log = _run("litolff|cell/9/0/0/5", True)
        g = (log.verdict(Q.DURATION, Subject.from_key("glyph/9/0/0/5/7")).detail or {}).get("head_ink_guess") or {}
        if RH.head_ink_consumer_enabled():
            self.assertEqual(g.get("rule"), RH.TWIN_FILL_RULE)
            self.assertTrue(g.get("marks_blue"))

    def test_a_blue_half_stays_blue(self):
        """Litolff 8/1/3/3/5: a black box main writes a blue half (2.148 read nothing on it, the trimmed ink reads hollow); its hollow twin
        never promotes it to plain (page read r2 did, on a box too tall for 2.148 to read)."""
        if not RH.head_ink_consumer_enabled():
            self.skipTest("OMR_FILL_FROM_STROKES off")
        for on in (False, True):
            log = _run("litolff|cell/8/1/3/3", on)
            v = log.verdict(Q.DURATION, Subject.from_key("glyph/8/1/3/3/5"))
            self.assertEqual(_value(log, "glyph/8/1/3/3/5")[:2], ("DECIDED", 2.0))
            self.assertTrue(((v.detail or {}).get("head_ink_guess") or {}).get("marks_blue"), on)

    def test_never_cases_unchanged(self):
        for key, boxes in NEVER:
            with self.subTest(key):
                off, on = _run(key, False), _run(key, True)
                for b in boxes:
                    self.assertEqual(_value(off, b), _value(on, b))
                    self.assertNotIn("twin_fill_from_ink", (on.verdict(Q.DURATION, Subject.from_key(b)).detail or {}))

    def test_every_other_verdict_of_the_cell_unchanged(self):
        for key, boxes, _off, _on in FIXED:
            with self.subTest(key):
                off, on = _run(key, False), _run(key, True)
                cell = key.split("|")[1].replace("cell/", "glyph/") + "/"
                for o in FX[key]["observations"]:
                    s = o["subject"]
                    if o["quantity"] == Q.NOTEHEAD_CLASS and s.startswith(cell) and s not in boxes:
                        self.assertEqual(_value(off, s), _value(on, s), s)


if __name__ == "__main__":
    unittest.main()
