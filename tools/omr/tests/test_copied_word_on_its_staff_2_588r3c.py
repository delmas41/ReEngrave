"""ROADMAP 2.588 round 3c (flag OMR_COPIED_WORD_FOUND_ON_ITS_STAFF, default OFF): a copied word must be found again on the staff's own
ink. The 2.303 part-1 copy (`OMR_UNREAD_WORD_SIBLING`, default ON) of a sibling's READ word onto an unread text line is kept only where
that word's letters are found on this staff there (`word_near_miss.ink_confirms` at `COPY_CONFIRM_MIN`).

REAL PIXELS, both sides, each checked on the print (CLAUDE rule 7):
- REFUSED: Litolff p6 bar 168. `faster` (an `f` and beamed notes read as a word) was copied blue to five staves; nothing of the kind is
  printed on any of them. Its letters stand on none of the eight unread lines of that bar.
- KEPT: Litolff p7 bar 175. `più f` is printed on every staff; the Flute's unread line took `piu` from the Oboe-II staff's READ `piu`
  (the 20261213 night file, blue). The Flute's own ink holds the same letters (likeness 0.76)."""
from __future__ import annotations
import base64, json, os, pathlib, unittest
from unittest import mock
import numpy as np
from tools.omr.types import Staff
from tools.omr.staged import word_near_miss as WN

D = json.loads(pathlib.Path(__file__).with_name("data_copied_word_on_its_staff_2_588r3c_litolff.json").read_text())


def _case(name, page, system):
    c = D[name]
    ox, oy = c["origin"]
    ink = np.unpackbits(np.frombuffer(base64.b64decode(c["bits"]), np.uint8))[: c["shape"][0] * c["shape"][1]].reshape(c["shape"]).astype(bool)
    staves = [Staff(page_index=page, staff_index=s["staff"], line_ys=[y - oy for y in s["line_ys"]], x_start=0, x_end=ink.shape[1],
                    system_index=system) for s in c["staves"]]
    rec_of = {s["staff"]: s["record_staff"] for s in c["staves"]}
    sh = lambda b: [b[0] - ox, b[1] - oy, b[2] - ox, b[3] - oy]
    return c, ink, staves, rec_of, sh


def _echoes(ink, staves, box, page_staff, rec_of, page, system):
    return [dict(e, staff="staff/%d/%d/%d" % (page, system, rec_of[e["staff_on_page"]]))
            for e in WN.ink_echoes(ink, staves, box, page_staff)]


class T(unittest.TestCase):
    def test_faster_refused_on_every_staff(self):
        c, ink, staves, rec_of, sh = _case("p6_bar168", 6, 1)
        page_staff = next(s for s, r in rec_of.items() if r == c["faster_read_on_record_staff"])
        ech = _echoes(ink, staves, sh(c["faster_box"]), page_staff, rec_of, 6, 1)
        for t, b in c["unread_line_boxes"].items():
            self.assertTrue(ink[sh(b)[1]:sh(b)[3], sh(b)[0]:sh(b)[2]].any(), t)          # there is ink on each line
            self.assertFalse(WN.ink_confirms(ech, "staff/6/1/%s" % t, sh(b), floor=WN.COPY_CONFIRM_MIN), t)

    @mock.patch.dict(os.environ, {"OMR_WORDS_READ_OFF_THE_UNTOUCHED_PAGE": ""})
    def test_printed_piu_kept(self):
        c, ink, staves, rec_of, sh = _case("p7_bar175", 7, 0)
        ech = _echoes(ink, staves, sh(c["piu_box"]), 2, rec_of, 7, 0)
        self.assertTrue(WN.ink_confirms(ech, "staff/7/0/0", sh(c["flute_unread_line_box"]), floor=WN.COPY_CONFIRM_MIN))
        # the same likeness is below the bar for writing a word on its own: the echo alone would not write it
        self.assertFalse(WN.ink_confirms(ech, "staff/7/0/0", sh(c["flute_unread_line_box"])))

    def test_flag_off_by_default(self):
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop(WN.COPY_CONFIRM_ENV, None)
            os.environ.pop("OMR_WORDS_READ_OFF_THE_UNTOUCHED_PAGE", None)
            self.assertFalse(WN.copy_confirm_enabled())
            os.environ["OMR_WORDS_READ_OFF_THE_UNTOUCHED_PAGE"] = "1"          # ROADMAP 2.722: that reader never takes another staff's word unseen
            self.assertTrue(WN.copy_confirm_enabled())
            line = dict(staff="staff/14/1/9", box=[5261, 6620, 5408, 6672])       # Brahms p14 bar 281, the Violas' printed `piu p`: the Oboes' `dim.` found there at 0.66
            self.assertFalse(WN.ink_confirms([dict(line, score=0.657)], "staff/14/1/9", [5238, 6615, 5443, 6697], floor=WN.COPY_CONFIRM_MIN))
            self.assertTrue(WN.ink_confirms([dict(line, score=0.948)], "staff/14/1/9", [5238, 6615, 5443, 6697], floor=WN.COPY_CONFIRM_MIN))

    def test_reach_dynamic_words_only_when_all_words_switch_is_off(self):
        # 2.588 r4 landed `OMR_WORD_INK_ECHO_ALL_WORDS` default ON (2026-12-18); with it set to 0 the reach is dynamic words only.
        self.assertFalse(WN.ECHO_ALL_PLAYING_WORDS)
        _env = mock.patch.dict(os.environ, {WN.ALL_WORDS_ENV: "0"})
        _env.start()
        self.addCleanup(_env.stop)
        for w in ("cresc.", "Crésc.", "dim.", "dimin", "più", "PiU", "sempre più", "decresc."):
            self.assertTrue(WN.echo_reaches(w), w)
        for w in ("arco", "pizz.", "espr.", "dolce", "a 2", "marc."):
            self.assertFalse(WN.echo_reaches(w), w)
        with mock.patch.object(WN, "ECHO_ALL_PLAYING_WORDS", True):
            self.assertTrue(WN.echo_reaches("arco"))


if __name__ == "__main__":
    unittest.main()
