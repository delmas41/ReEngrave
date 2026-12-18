"""ROADMAP 2.588 round 3 (flag OMR_WORD_INK_ECHO, default ON since 2026-12-18): the same printed word found by its own ink on the other staves of a system.

REAL PIXELS (the control is built from a judged case, CLAUDE rule 7): Litolff p6 system 1, bars 166-167, staves Horn..Contrabass, the ink as
the word reader sees it (render < 180) cut from the page, with each staff's own lines from the saved gather. Sean's bars (truth
`data/hand-truth/bars/imslp984073/6.json`): `cresc.` printed in bar 166 under Horn, both Violins, Viola, Cello, Contrabass; NOTHING under
Trumpet and Timpani. The template is the Horn's READ `Crésc.` (gather box). BOTH SIDES: the Contrabass's word (lost today) and the
Violin's (read right) are found; Trumpet and Timpani (no word printed) are not."""
from __future__ import annotations
import base64, json, os, pathlib, unittest
from unittest import mock
import numpy as np
from tools.omr.types import Staff
from tools.omr.staged import word_near_miss as WN

D = json.loads(pathlib.Path(__file__).with_name("data_word_ink_echo_2_588r3_litolff_p6.json").read_text())
OX, OY = D["origin"]
INK = np.unpackbits(np.frombuffer(base64.b64decode(D["bits"]), np.uint8))[: D["shape"][0] * D["shape"][1]].reshape(D["shape"]).astype(bool)
STAVES = [Staff(page_index=6, staff_index=s["staff"], line_ys=[y - OY for y in s["line_ys"]], x_start=0, x_end=INK.shape[1], system_index=1)
          for s in D["staves"] if s["staff"] >= 4]
HORN_CRESC = [1955 - OX, 2699 - OY, 2053 - OX, 2722 - OY]       # the Horn's READ `Crésc.` (gather box, page px), bar 166


def _echo():
    return {e["staff_on_page"]: e["score"] for e in WN.ink_echoes(INK, STAVES, HORN_CRESC, 4)}


class T(unittest.TestCase):
    def test_lost_word_found_by_its_ink(self):
        self.assertGreaterEqual(_echo().get(11, 0.0), WN.ECHO_MIN)          # Contrabass bar 166: printed, lost today

    def test_right_word_also_found(self):
        e = _echo()
        for s in (7, 8, 10):                                                 # Violin I, Violin II, Cello: printed, read right today
            self.assertGreaterEqual(e.get(s, 0.0), WN.ECHO_MIN, s)

    def test_no_word_printed_is_not_found(self):
        e = _echo()
        for s in (5, 6):                                                     # Trumpet, Timpani bar 166: nothing printed
            self.assertLess(e.get(s, 0.0), WN.ECHO_MIN, s)

    def test_blank_paper_is_never_a_word(self):
        blank = np.zeros_like(INK)
        blank[:, :] = INK
        y0, y1 = STAVES[-1].bottom_y + 5, STAVES[-1].bottom_y + 80
        blank[y0:y1, :] = False                                              # erase under the Contrabass
        e = {x["staff_on_page"]: x["score"] for x in WN.ink_echoes(blank, STAVES, HORN_CRESC, 4)}
        self.assertLess(e.get(11, 0.0), WN.ECHO_MIN)

    def test_solid_ink_is_never_a_word(self):
        solid = INK.copy()
        y0 = STAVES[-1].bottom_y + 5
        solid[y0:y0 + 80, :] = True                                          # a black block under the Contrabass (a beam, a smear)
        e = {x["staff_on_page"]: x["score"] for x in WN.ink_echoes(solid, STAVES, HORN_CRESC, 4)}
        self.assertLess(e.get(11, 0.0), WN.ECHO_MIN)

    def test_a_barline_is_never_a_word(self):
        # the barline of bar 166/167 under the Horn (real pixels; nothing printed there in Sean's bar). Before the line-column guard
        # this box echoed 1.0 onto five staves: a barline stands on every staff at one x (a wrong page frame on Dvorak 8 found it).
        bar = [205, 149, 260, 172]
        self.assertTrue(INK[bar[1]:bar[3], 219:226].all(axis=0).any())     # the box does hold the barline
        e = {x["staff_on_page"]: x["score"] for x in WN.ink_echoes(INK, STAVES, bar, 4)}
        self.assertTrue(all(v < WN.ECHO_MIN for v in e.values()), e)

    def test_a_page_with_no_raster_has_no_echo(self):
        from types import SimpleNamespace
        from tools.omr.staged import gather as G
        with mock.patch.dict(os.environ, {WN.ECHO_ENV: "1"}):
            pws = SimpleNamespace(page=SimpleNamespace(page_index=0), staves=[])
            self.assertEqual(G._word_ink_echoes(pws, {}, SimpleNamespace(bbox_page=[0, 0, 1, 1], staff_index=0), None, {}, 0, {}), [])

    def test_flag_is_on_by_default(self):
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop(WN.ECHO_ENV, None)
            self.assertTrue(WN.echo_enabled())
        for off in ("0", "false", "no", "off", ""):
            with mock.patch.dict(os.environ, {WN.ECHO_ENV: off}):
                self.assertFalse(WN.echo_enabled(), off)


if __name__ == "__main__":
    unittest.main()
