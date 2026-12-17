"""ROADMAP 2.593: a notehead's place from its own ink against its own lines (`head_place_ink`), on the pixels of heads Sean has judged
(Rule 7: crops of the page rasters, never drawings). Litolff p3 Clarinets bar 49 (printed E4+G4, written F4+A4 today: each line cuts its
hollow head in two and the halves were boxed as heads in spaces); a Litolff black head in a space that must stay; a Brahms p1 Flute bar 8
head (two voices, a beam crossing below it) that the manager's quick test moved the wrong way."""
import json
import os
import unittest

import numpy as np

from tools.omr.staged import head_place_ink as H

DATA = os.path.join(os.path.dirname(__file__), "data", "head_place_2593")


def _case(name):
    meta = json.load(open(os.path.join(DATA, "cases.json")))[name]
    z = np.load(os.path.join(DATA, name + ".npz"))
    shape = tuple(int(v) for v in z["shape"])
    ink = np.unpackbits(z["ink"], axis=1)[:, :shape[1]].astype(bool)
    return ink, meta


def _read(name):
    ink, m = _case(name)
    boxes = [h["box"] for h in m["heads"]]
    sp = m["sp"]
    xa = min(b[0] for b in boxes); xb = max(b[2] for b in boxes)
    lines = H.local_lines(ink, m["staff_lines"], sp, (xa + xb) / 2.0)
    r = H.head_place(ink, xa, xb, [(b[1], b[3]) for b in boxes], lines, sp, others=m["others"],
                     hollow=any(h["cls"].startswith(("noteheadHalf", "noteheadWhole")) for h in m["heads"]))
    return r, m, lines


def _box_centre_steps(m, lines):
    gap = (lines[4] - lines[0]) / 8.0
    return [int(round(((h["box"][1] + h["box"][3]) / 2.0 - lines[0]) / gap)) for h in m["heads"]]


class HeadPlaceFromInk(unittest.TestCase):
    def test_clarinets_49_is_on_the_lines(self):
        r, m, lines = _read("clarinets49")
        self.assertNotEqual(_box_centre_steps(m, lines), m["truth"])   # today's reader (the box centre) is a step high
        got = r["place"] or r.get("agree")
        self.assertEqual(got[1], m["truth"][1])                        # E4: its lower half hangs under the bottom line -> on that line
        # G4: the ink also fits a head in the space above with E4 a fourth below (5, 8); never the wrong step: right, or cannot tell
        self.assertIn(got[0], (m["truth"][0], None))

    def test_a_head_in_a_space_stays(self):
        r, m, _ = _read("in_space_stays")
        self.assertEqual(r["place"], m["truth"])

    def test_brahms_flute_bar_8_stays(self):
        r, m, _ = _read("brahms_flute8")
        self.assertIn((r["place"] or r.get("agree") or [None])[0], (m["truth"][0], None))
        self.assertEqual(r["place"], m["truth"])

    def test_flag_built_off(self):
        old = os.environ.pop(H.ENV, None)
        try:
            self.assertFalse(H.enabled())
            os.environ[H.ENV] = "0"
            self.assertFalse(H.enabled())
            os.environ[H.ENV] = "on"
            self.assertTrue(H.enabled())
        finally:
            os.environ.pop(H.ENV, None)
            if old is not None:
                os.environ[H.ENV] = old


if __name__ == "__main__":
    unittest.main()
