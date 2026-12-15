"""ROADMAP 2.538 -- a trio is not a new movement. STAGED ADJUDICATE `adjudicate_movement_start`, flag
`OMR_MOVEMENT_NEEDS_NAMES` (2.477; default ON since 2.538, the tests set it explicitly).

REAL ROWS: the fixture is the GATHER rows (direction words, meter glyphs, margin labels, staff lines and extents) of three
systems of Tchaikovsky 4, third movement, Jurgenson (imslp377460), taken from
`tchaikovsky4-jurgenson-mvt1-whole-20261215-fourth.record.json`: pdf 136 system 0 (the opening: 16 of 17 staves name an
instrument), pdf 141 system 2 (the system before the cut) and pdf 142 system 0 (the system after: one `Picc.` printed, the
margin read as `|`, `A`, `chy`, and `Tempo I.` read as `Tempo f.`). The print shows no title and no new key there; the
movement continues (the dossier holds the whole of it as one movement of 414 bars).
"""
from __future__ import annotations

import json
import os
import re
import unittest
from pathlib import Path

from tools.omr.staged import adjudicate
from tools.omr.staged import adjudicators  # noqa: F401 -- registers ADJUDICATE
from tools.omr.staged.adjudicators import movement as MOV
from tools.omr.staged.record import Outcome, Q
from tools.omr.staged.review import rerun as RR

FIXTURE = Path(__file__).parent / "fixtures" / "movement_trio_2538_tchaikovsky4_jurgenson_p136_p141_p142.json"
SPEC = adjudicate.REGISTRY[Q.MOVEMENT_SPANS]


def _rows(*, opening_as_page=None, keep=("141/2", "142/0", "136/0")):
    doc = json.loads(FIXTURE.read_text())
    out = []
    for o in doc["observations"]:
        sub = o["subject"]
        m = re.match(r"^\w+/(\d+)/(\d+)", sub)
        if not m or "%s/%s" % (m.group(1), m.group(2)) not in keep:
            continue
        if opening_as_page is not None and m.group(1) == "136":
            sub = re.sub(r"^(\w+)/136/", r"\1/%d/" % opening_as_page, sub)
        elif opening_as_page is not None and m.group(1) == "136":
            continue
        out.append(dict(o, subject=sub))
    return {"observations": out, "abstentions": [], "verdicts": []}


def _decide(rec, names):
    old = os.environ.get(MOV.MOVEMENT_NEEDS_NAMES_ENV)
    os.environ[MOV.MOVEMENT_NEEDS_NAMES_ENV] = "1" if names else "0"
    try:
        log, _ = RR.rebuild_gather(rec)
        log.freeze()
        subject = adjudicate.subjects_for(log, SPEC)[0]
        return SPEC.fn(adjudicate.Evidence(log, subject, SPEC))
    finally:
        if old is None:
            os.environ.pop(MOV.MOVEMENT_NEEDS_NAMES_ENV, None)
        else:
            os.environ[MOV.MOVEMENT_NEEDS_NAMES_ENV] = old


class TestTrioIsNotAMovement(unittest.TestCase):
    def test_off_the_real_rows_cut_the_scherzo_at_pdf_142(self):
        """The control that can fail: OFF reproduces the fault (label_reset on margin noise + the tempo word)."""
        r = _decide(_rows(keep=("141/2", "142/0")), names=False)
        self.assertEqual(r.reason, "detected")
        self.assertEqual([(b["system"], b["cues"]) for b in r.detail["boundaries"]],
                         [("system/142/0", ["label_reset", "tempo_word"])])

    def test_on_no_cut_where_the_margin_names_no_instrument(self):
        r = _decide(_rows(keep=("141/2", "142/0")), names=True)
        self.assertEqual(r.reason, "no_boundary_detected")
        self.assertIsNone(r.value)

    def test_never_side_a_full_lineup_of_names_with_a_tempo_heading_still_cuts_on(self):
        """The same score's own opening system (16 of 17 staves named, 'Allegro.' above) standing where the cut was:
        a new movement is still found ON."""
        r = _decide(_rows(opening_as_page=150, keep=("141/2", "136/0")), names=True)
        self.assertEqual(r.reason, "detected")
        self.assertEqual([b["system"] for b in r.detail["boundaries"]], ["system/150/0"])
        self.assertIn("label_reset", r.detail["boundaries"][0]["cues"])
        self.assertIn("tempo_word", r.detail["boundaries"][0]["cues"])


if __name__ == "__main__":
    unittest.main()
