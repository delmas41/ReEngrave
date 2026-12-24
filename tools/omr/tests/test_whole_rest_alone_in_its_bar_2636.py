"""ROADMAP 2.636 -- a whole rest alone in its bar is written as read when the only other notes in that strip are the neighbouring staff's
(flag `OMR_WHOLE_REST_ALONE_IN_ITS_BAR_IS_PLAIN`, LANDED ON 2026-12-24: default ON, a deny-list).

THE RULE, as a musician says it (Sean 2026-12-24 *"Yes plain"*; how we know whose a note is, is ours, page-facts section 1): a whole rest found
standing alone in its bar is written as read, not as a guess, when every other note in that strip of the page belongs to the staff above or below --
known from the note's own ink: it stands on the other staff's lines (or in the space just outside them), or it hangs from it by its ledger lines and
stem, or another mark's ink has claimed it. NEVER: a bar that holds a note or rest of this staff's own, read or unread (his whole-rest m2 tile 2,
Brahms p12 m88, "no"); a note given to the other staff only because it is nearer (Litolff Timpani bar 41 stays blue); a note placed by the middle of
its box; a cut-off scrap of a rest at the bar's edge (not yet asked of him) -- each keeps the rest a guess (blue).

CONTROLS ARE REAL ROWS (rule 7; Sean 2026-11-10): `data_whole_rest_alone_2636.json` holds, for twelve real bars of the saved gathers (full-size Litolff
f013 / f0259 / f078, Brahms br014), every other head or rest box in the bar with its export fate and its owner ruling as main 84faca515 made them
(Probe CA's capture, ledger FINDINGS 'Probe CA'), the page-mark members those boxes share their ink with and those members' own ink-place rows, the
bar's ledger-line boxes and the staff's lines. Nine bars are found whole rests his truth pages judge right, written blue on main; the two NEVER bars
are the closest real cases on the saved records to his m2 tile 2 (Brahms p12 is in no saved page record): bars where the search found a whole rest
and the staff's own notes stand (f078 p8: two half notes written; a head left unread as too narrow beside a whole-rest box).
"""
from __future__ import annotations

import json
import os
import pathlib
import unittest
from unittest import mock

from tools.omr.staged import export as SX
from tools.omr.staged.record import Q

DATA = json.load(open(pathlib.Path(__file__).resolve().parent / "data_whole_rest_alone_2636.json"))
CASE = {(c["record"], c["rest"]): c for c in DATA}
FLAG = SX.WHOLE_REST_ALONE_ENV


class _Rec:
    """The rows `_place_found_whole_rests` and the 2.636 ink test ask of a record, for ONE real bar."""

    def __init__(self, case):
        self.case = case
        self.rest = case["rest"]
        self._gb = {}
        for b in case["boxes"]:
            self._gb[b["sub"]] = (b["cls"], b["bbox_page_px"])
            for m, r in (b.get("member_rows") or {}).items():
                self._gb.setdefault(m, (r.get("cls"), r.get("bbox_page_px")))
        for k, pb in (case.get("bar_ledger_boxes") or {}).items():
            self._gb[k] = ("ledgerLine", pb)
        self._box = {b["sub"]: b for b in case["boxes"]}
        self._ink = {m: r.get("notehead_staff_position_ink") for b in case["boxes"] for m, r in (b.get("member_rows") or {}).items()}
        s = self.rest.split("/")
        self._staff = "staff/%s/%s/%s" % (s[1], s[2], s[3])

    def obs_of(self, q):
        if q == Q.EMPTY_BAR_REST_SEARCH:
            return [{"subject": self.rest, "detail": {"ink_bbox_canonical": [10, 20, 40, 32], "bbox_page_px": self.case["found_pb"]}}]
        if q == Q.GLYPH_BOX:
            return [{"subject": s, "value": [cls, 0, 0, 10, 10], "detail": {"bbox_page_px": pb}} for s, (cls, pb) in self._gb.items()]
        return []

    def obs(self, q, key):
        if q == Q.GLYPH_BOX:
            return [o for o in self.obs_of(Q.GLYPH_BOX) if o["subject"] == key]
        if q == Q.STAFF_LINES and key == self._staff:
            return [{"subject": key, "value": self.case["lines"]}]
        if q == Q.PAGE_MARK and key in self._box and self._box[key].get("page_mark_members"):
            return [{"subject": key, "detail": {"members": self._box[key]["page_mark_members"]}}]
        if q == Q.NOTEHEAD_STAFF_POSITION_INK and self._ink.get(key) is not None:
            return [{"subject": key, "detail": self._ink[key]}]
        return []

    def verdict(self, q, subject):
        if q == Q.EMPTY_BAR_WHOLE_REST:
            return {"outcome": "decided", "value": True, "reason": "whole_rest_found_by_search"}
        if q == Q.GLYPH_OWNER and subject in self._box:
            return self._box[subject].get("glyph_owner")
        return None


def _fates(case):
    return {b["sub"]: b["fate"] for b in case["boxes"]}


def _write(case, on):
    rec = _Rec(case)
    s = case["rest"].split("/")
    key = "staff/%s/%s/%s" % (s[1], s[2], s[3])
    run = SX.StaffRun(key=key, page=int(s[1]), system=int(s[2]), staff=int(s[3]), n_measures=int(s[4]) + 1)
    env = {k: v for k, v in os.environ.items() if k != FLAG}
    if not on:
        env[FLAG] = "0"
    with mock.patch.dict(os.environ, env, clear=True):
        SX._place_found_whole_rests(rec, {key: run}, None, {}, _fates(case))
    cell = run.cells.get(int(s[4]))
    return [d for d in (cell.detections if cell else []) if d.get("found_whole_rest")]


#: his truth pages: found whole rests, right, written blue on main; the other notes in each bar are the neighbour's by their own ink
TURN_PLAIN = [("f013", "cell/1/0/2/0"),      # Clarinets bar 17: the Bassoon's note, its ledger lines and stem
              ("f013", "cell/1/1/0/2"),      # Flutes bar 36: the Oboe's half note, placed by its ink in the space above the Oboe's top line
              ("f013", "cell/1/0/5/15"),     # Trumpets bar 32: three Timpani notes, placed by their ink on the Timpani's lines
              ("f013", "cell/3/0/0/7"),      # Flute bar 90: a cut-off piece of the next staff's head, that head's ledger lines
              ("f0259", "cell/5/1/5/9"),     # Trumpet bar 167: two cut-off pieces, the next staff's heads by their ledger lines
              ("br014", "cell/4/0/4/7"),     # Contrabassoon bar 66: a ledger note and three notes on the Horn's lines by their ink
              ("br014", "cell/4/1/0/2")]     # Flute bar 72: the Oboe's note, placed by its ink just above the Oboe's top line


class TestTheSwitch(unittest.TestCase):
    def test_default_on_and_only_the_words_that_turn_it_off(self):
        env = {k: v for k, v in os.environ.items() if k != FLAG}
        with mock.patch.dict(os.environ, env, clear=True):
            self.assertTrue(SX.whole_rest_alone_in_its_bar_is_plain_enabled())
        for v in ("1", "true", "yes", "on", "ON", "", "2"):
            with mock.patch.dict(os.environ, {FLAG: v}):
                self.assertTrue(SX.whole_rest_alone_in_its_bar_is_plain_enabled(), v)
        for v in ("0", "false", "no", "off", "OFF"):
            with mock.patch.dict(os.environ, {FLAG: v}):
                self.assertFalse(SX.whole_rest_alone_in_its_bar_is_plain_enabled(), v)


class TestHisBarsTurnPlain(unittest.TestCase):
    """Seven of his bars (four Litolff, two Brahms, and a cut-off head piece): blue with the switch off ("0"), as before; read with it on (unset)."""

    def test_blue_with_the_switch_off(self):
        for k in TURN_PLAIN:
            with self.subTest(case=k, his=CASE[k]["his"]):
                dets = _write(CASE[k], on=False)
                self.assertEqual(len(dets), 1)
                self.assertIsNotNone(dets[0]["guess"])
                self.assertEqual(dets[0]["guess"]["rule"], SX.FOUND_WHOLE_REST_RULE)

    def test_read_with_it_on(self):
        for k in TURN_PLAIN:
            with self.subTest(case=k, his=CASE[k]["his"]):
                self.assertEqual(CASE[k]["his_answer"], "right")
                dets = _write(CASE[k], on=True)
                self.assertEqual(len(dets), 1)
                self.assertIsNone(dets[0]["guess"])

    def test_each_other_box_is_named_by_an_ink_fact(self):
        for k in TURN_PLAIN:
            alone, words = SX._found_rest_alone_by_ink(_Rec(CASE[k]), CASE[k]["rest"], _fates(CASE[k]))
            with self.subTest(case=k, words=words):
                self.assertTrue(alone)
                self.assertTrue(all(f in ("owner_by_ledger", "owner_by_ledger_and_stem", "owner_by_stem", "owner_by_ledger_over_stem",
                                          "on_the_other_staffs_lines_by_its_ink") or (f or "").startswith("claimed_by:") for _b, f, _w in words))


class TestStaysBlue(unittest.TestCase):
    def test_timpani_41_a_note_given_to_the_next_staff_only_because_it_is_nearer(self):
        c = CASE[("f013", "cell/1/1/6/7")]
        self.assertEqual(c["his"], "Timpani bar 41")
        dets = _write(c, on=True)
        self.assertEqual(len(dets), 1)
        self.assertIsNotNone(dets[0]["guess"])
        _alone, words = SX._found_rest_alone_by_ink(_Rec(c), c["rest"], _fates(c))
        self.assertEqual([w for _b, f, w in words if f is None], ["owner_not_by_the_page_owner:distance"])

    def test_a_cut_off_rest_scrap_is_not_yet_asked(self):
        for k in (("f013", "cell/1/0/0/15"), ("br014", "cell/4/1/6/7")):      # Flutes bar 32, Horn bar 77
            with self.subTest(case=k, his=CASE[k]["his"]):
                dets = _write(CASE[k], on=True)
                self.assertEqual(len(dets), 1)
                self.assertIsNotNone(dets[0]["guess"])
                _alone, words = SX._found_rest_alone_by_ink(_Rec(CASE[k]), CASE[k]["rest"], _fates(CASE[k]))
                self.assertIn("rest_scrap", [w for _b, f, w in words if f is None])

    def test_a_note_placed_by_its_box_middle_alone_is_not_the_neighbours(self):
        # Flutes bar 36's one other box, with the Oboe's own ink place taken away: what is left is the box's middle inside the Oboe's
        # lines (`inside_staff`), which never frees the rest
        c = json.loads(json.dumps(CASE[("f013", "cell/1/1/0/2")]))
        for b in c["boxes"]:
            for r in (b.get("member_rows") or {}).values():
                r["notehead_staff_position_ink"] = None
        dets = _write(c, on=True)
        self.assertIsNotNone(dets[0]["guess"])


class TestTheNever(unittest.TestCase):
    """A bar holding a note of this staff's own, read or unread, never turns its rest plain (his m2 tile 2, Brahms p12 m88: "no")."""

    def test_the_staffs_own_notes_written(self):
        c = CASE[("f078", "cell/8/0/2/13")]
        alone, words = SX._found_rest_alone_by_ink(_Rec(c), c["rest"], _fates(c))
        self.assertFalse(alone)
        self.assertTrue(all(f is None for _b, f, _w in words if _b.endswith(("/0", "/2"))))
        self.assertEqual(_write(c, on=True), [])

    def test_the_staffs_own_head_left_unread(self):
        c = CASE[("f078", "cell/8/1/4/4")]
        alone, _words = SX._found_rest_alone_by_ink(_Rec(c), c["rest"], _fates(c))
        self.assertFalse(alone)
        self.assertEqual(_write(c, on=True), [])

    def test_a_half_note_of_this_staff_on_its_own_lines(self):
        # Brahms p4 cell 4/0/7/10: the search found a whole rest and the staff's own half note is written, its page owner this staff
        c = CASE[("br014", "cell/4/0/7/10")]
        alone, _words = SX._found_rest_alone_by_ink(_Rec(c), c["rest"], _fates(c))
        self.assertFalse(alone)
        self.assertEqual(_write(c, on=True), [])

    def test_the_owner_ruling_names_this_staff_so_the_note_is_never_the_neighbours(self):
        # the same written half note, asked as though the export had left it to another staff: its owner ruling (and its ink place)
        # name THIS staff, so it is still not the neighbour's
        c = CASE[("br014", "cell/4/0/7/10")]
        head = [b for b in c["boxes"] if b["glyph_owner"]][0]
        fact, why = SX._whose_by_its_own_ink(_Rec(c), head["sub"], "owned_by_another_staff", "staff/4/0/7")
        self.assertIsNone(fact)
        self.assertEqual(why, "owner_is_this_staff")


if __name__ == "__main__":
    unittest.main()
