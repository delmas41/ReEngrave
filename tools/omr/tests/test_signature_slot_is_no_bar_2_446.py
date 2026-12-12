"""ROADMAP 2.446 (flag `OMR_SIGNATURE_SLOT_IS_NO_BAR`, default OFF; STAGED ADJUDICATE `structure.adjudicate_measure_partition`).

A key, clef or meter change printed at a barline belongs to the bar after it: a slot after a system's last barline that holds a clef,
key or meter sign and no note or rest is not a bar. Brahms (Breitkopf 317803) p11 system 1 ends with a double barline and the new key
on every staff; the 2.47b vote asks that EVERY box in a staff's slot be a clef/key/meter box, and the detector also boxes the staff,
the ends of ties and beams from the bar before, and a cancelling natural as an accidental -- so 1 staff of 14 voted and the slot stayed
a bar (+1 to every later bar number; 2.86 parked it). With the flag a staff votes "no bar" when its slot holds a sign and no note or
rest box.

Controls are the REAL detector rows of the 20261210-night records (`fixtures/signature_slot_is_no_bar_2_446.json.gz`), verbatim:
Brahms p11 s1 fails OFF (11 bars) and passes ON (10); Brahms p0 s0's cautionary 9/8 (2.47b's own case) is demoted both ways; NEVER:
Brahms p1 s1 (a real last bar with notes, a clef box on 3 staves) and Litolff p2 s0 (a real last bar) stay bars both ways.
"""
from __future__ import annotations

import gzip
import json
import os
import pathlib
import unittest
from unittest import mock

from tools.omr.staged import adjudicate
from tools.omr.staged import adjudicators  # noqa: F401  registers them
from tools.omr.staged import record as R
from tools.omr.staged.adjudicators import structure as S
from tools.omr.staged.record import Log, Outcome, Q, READERS

FIX = pathlib.Path(__file__).parent / "fixtures" / "signature_slot_is_no_bar_2_446.json.gz"
DATA = json.loads(gzip.decompress(FIX.read_bytes()))["plates"]


def _log(plate, page, system):
    log = Log()
    for r in DATA[plate]["barline_column"]:
        _k, p, s, st = r["subject"].split("/")
        if (int(p), int(s)) == (page, system):
            log.observe(R.staff(int(p), int(s), int(st)), Q.BARLINE_COLUMN, int(r["value"]), reader=READERS.GEOMETRY, frame="page")
    for r in DATA[plate]["glyph_box"]:
        _k, p, s, st, c, i = r["subject"].split("/")
        if (int(p), int(s)) == (page, system):
            log.observe(R.glyph(int(p), int(s), int(st), int(c), int(i)), Q.GLYPH_BOX, tuple(r["value"]), reader=READERS.DETECTOR,
                        frame=r["frame"], score=r["score"])
    log.freeze()
    return log


def _bars(plate, page, system, on):
    with mock.patch.dict(os.environ, {S.SIGNATURE_SLOT_IS_NO_BAR_ENV: "1" if on else ""}):
        log = _log(plate, page, system)
        out = set()
        for r in DATA[plate]["barline_column"]:
            _k, p, s, st = r["subject"].split("/")
            if (int(p), int(s)) != (page, system):
                continue
            v = adjudicate.adjudicate_one(log, adjudicate.REGISTRY[Q.MEASURE_PARTITION], R.staff(page, system, int(st)))
            assert v.outcome == Outcome.DECIDED
            out.add((v.value, v.reason))
        assert len(out) == 1, out           # every staff of the system answers alike
        return out.pop()


class TestSignatureSlotIsNoBar(unittest.TestCase):

    def test_the_key_change_slot_is_no_bar(self):
        """Brahms p11 s1: fails OFF (11, the slot a bar), passes ON (10)."""
        self.assertEqual(_bars("brahms", 11, 1, on=False), (11, "read"))
        self.assertEqual(_bars("brahms", 11, 1, on=True), (10, "cautionary_tail_not_a_bar"))

    def test_the_cautionary_meter_stays_demoted(self):
        """Brahms p0 s0, the cautionary 9/8 (2.47b): no bar both ways."""
        for on in (False, True):
            self.assertEqual(_bars("brahms", 0, 0, on=on), (7, "cautionary_tail_not_a_bar"), on)

    def test_real_last_bars_stay_bars(self):
        """NEVER: a real last bar holding notes or rests stays a bar, with a clef box on some staves (Brahms p1 s1) or not (Litolff p2 s0)."""
        for on in (False, True):
            self.assertEqual(_bars("brahms", 1, 1, on=on), (8, "read"), on)
            self.assertEqual(_bars("litolff", 2, 0, on=on), (17, "read"), on)

    def test_a_staff_slot_with_a_rest_is_music(self):
        """Per staff, on Brahms p11 s1's real rows: staff 0's slot also holds a (spurious) `rest8th` box -- it votes "a bar" even ON."""
        rows = [r for r in DATA["brahms"]["glyph_box"] if r["subject"].startswith("glyph/11/1/0/10/")]
        names = [r["value"][0] for r in rows]
        self.assertIn("rest8th", names)
        fake = [mock.Mock(value=tuple(r["value"])) for r in rows]
        ts = [f.value for f in fake if S._is_signature_glyph_class(f.value[0])]
        self.assertFalse(S._staff_slot_holds_a_sign_and_no_music(fake, ts))


if __name__ == "__main__":
    unittest.main()
