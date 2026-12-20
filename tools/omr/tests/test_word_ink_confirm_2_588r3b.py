"""ROADMAP 2.588 round 3b: the near-miss copy (flag OMR_WORD_NEAR_MISS_SIBLING, OFF) is confirmed only where the sibling word's own
letters stand on THIS staff's ink (`word_near_miss.ink_confirms` over `ink_echoes`).

REAL PIXELS, both sides (CLAUDE rule 7):
- REFUSED: Litolff p8 bar 218, Clarinet. Round 3 wrote `sempre a` there, blue, copied from the Violin I's READ `sempre A` (itself a wrong
  reading); Sean's bar (`data/hand-truth/bars/imslp984073/8.json`) has no word on the Clarinet in bar 218.
- KEPT: Litolff p6 bar 166, Viola and Contrabass `cresc.` (Sean's bar: printed; written blue by the near-miss copy in round 3), found by the
  Horn's READ `Crésc.` ink (the round-3 control data)."""
from __future__ import annotations
import base64, json, pathlib, unittest
import numpy as np
from tools.omr.types import Staff
from tools.omr.staged import word_near_miss as WN


def _load(name, page, system):
    D = json.loads(pathlib.Path(__file__).with_name(name).read_text())
    ox, oy = D["origin"]
    ink = np.unpackbits(np.frombuffer(base64.b64decode(D["bits"]), np.uint8))[: D["shape"][0] * D["shape"][1]].reshape(D["shape"]).astype(bool)
    staves = [Staff(page_index=page, staff_index=s["staff"], line_ys=[y - oy for y in s["line_ys"]], x_start=0, x_end=ink.shape[1],
                    system_index=system) for s in D["staves"]]
    return D, ox, oy, ink, staves


def _echoes(ink, staves, box, staff, page, system):
    """`ink_echoes` keyed as GATHER keys them (`staff/<page>/<system>/<staff>`)."""
    return [dict(e, staff="staff/%d/%d/%d" % (page, system, e["staff_on_page"])) for e in WN.ink_echoes(ink, staves, box, staff)]


class T(unittest.TestCase):
    def test_wrong_copy_refused_on_real_pixels(self):
        D, ox, oy, ink, staves = _load("data_word_ink_confirm_2_588r3b_litolff_p8.json", 8, 0)
        w = [a - o for a, o in zip(D["violin_read_sempre_a"], (ox, oy, ox, oy))]
        cand = [a - o for a, o in zip(D["clarinet_candidate"], (ox, oy, ox, oy))]
        self.assertTrue(ink[cand[1]:cand[3], cand[0]:cand[2]].any())               # there is ink at the Clarinet's place
        self.assertFalse(WN.ink_confirms(_echoes(ink, staves, w, 5, 8, 0), "staff/8/0/2", cand))

    def test_right_copies_kept_on_real_pixels(self):
        D, ox, oy, ink, staves = _load("data_word_ink_echo_2_588r3_litolff_p6.json", 6, 1)
        staves = [s for s in staves if s.staff_index >= 4]
        horn = [1955 - ox, 2699 - oy, 2053 - ox, 2722 - oy]
        ech = _echoes(ink, staves, horn, 4, 6, 1)
        for staff in (9, 11):                                                      # Viola, Contrabass bar 166
            e = next(x for x in ech if x["staff_on_page"] == staff)
            self.assertTrue(WN.ink_confirms(ech, "staff/6/1/%d" % staff, e["box"]), staff)
        e9 = next(x for x in ech if x["staff_on_page"] == 9)
        self.assertFalse(WN.ink_confirms(ech, "staff/6/1/11", e9["box"]))         # another staff's place is never this staff's


if __name__ == "__main__":
    unittest.main()
