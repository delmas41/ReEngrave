"""ROADMAP 2.432 (STAGED INFER, flag OMR_FILL_KEEPS_OWN_KEY, default ON since 2026-12-11): a staff that prints no new key keeps its own last
printed key; the fill never hands it the concert change moved by its crook.

Sean 2026-12-02 (page-facts, *"make it a general rule"*), on the print of Brahms 1 mvt 1 (B&H): at the change to D major the
B-flat clarinet (`Klar. (B)`, named on the staff itself) prints one flat as before, and prints one flat again at the return.

Controls are REAL rows of the 20261210-night Brahms record (`fixtures/fill_keeps_own_key_2_432_brahms.json`): the document's
`Q.PART_KEY`, and for the Oboe and Klar. (B) staves their decided slot, their ADJUDICATE key row and their margin label.
- p11 sys0 and sys1, Klar. (B), read -1: the fill writes +4 OFF (the failure), keeps -1 ON.
- must NOT change: p3/1 and p16/1, Klar. (B) misread -2 (filled -1 both arms); p11/0 Oboe misread +1 (filled +2 both arms).
"""

from __future__ import annotations

import json
import os
import pathlib
import unittest
from unittest import mock

from tools.omr.staged import inferences
from tools.omr.staged import record as R
from tools.omr.staged.record import Kind, Log, Outcome, Q, READERS, Subject, Verdict

FIX = pathlib.Path(__file__).parent / "fixtures" / "fill_keeps_own_key_2_432_brahms.json"
DOC = Subject(Kind.DOCUMENT)


def _subject(s: str) -> Subject:
    _, p, sy, st = s.split("/")
    return R.staff(int(p), int(sy), int(st))


def _log() -> Log:
    fx = json.loads(FIX.read_text())
    log = Log()
    pk = fx["part_key"]
    log.record(Verdict(id=log._next_id("vrd"), subject=DOC, quantity=Q.PART_KEY, outcome=Outcome.DECIDED,
                       value=pk["value"], decider="adjudicate_part_key", reason=pk["reason"]))
    for st in fx["staves"]:
        sub = _subject(st["subject"])
        if st["label"] is not None:
            log.observe(sub, Q.MARGIN_LABEL, st["label"], reader=READERS.TEXT_LAYER, frame="page")
        log.record(Verdict(id=log._next_id("vrd"), subject=sub, quantity=Q.SLOT_INDEX, outcome=Outcome.DECIDED,
                           value=st["slot"], decider="adjudicate_slot_index", reason="paired_by_name"))
        k = st["key"]
        log.record(Verdict(id=log._next_id("vrd"), subject=sub, quantity=Q.KEY_SIGNATURE,
                           outcome=Outcome(k["outcome"]), value=k["value"], decider="adjudicate_key_signature",
                           reason=k["reason"], detail=dict(k["detail"])))
    return log


def _name(sub: Subject) -> str:
    return "staff/%d/%d/%d" % (sub.page, sub.system, sub.staff)


def _fills(env: str):
    with mock.patch.dict(os.environ, {"OMR_FILL_KEEPS_OWN_KEY": env}):
        return {_name(p.subject): p for p in inferences.fill_part_key(_log(), DOC)}


class TestAStaffKeepsItsOwnPrintedKey(unittest.TestCase):

    def test_the_fixture_is_the_real_case(self):
        fx = json.loads(FIX.read_text())
        by = {s["subject"]: s for s in fx["staves"]}
        for s in ("staff/11/0/2", "staff/11/1/2"):
            self.assertEqual(by[s]["label"], "Klar. (B)")
            self.assertEqual(by[s]["key"]["outcome"], "abstained")
            self.assertEqual(by[s]["key"]["detail"]["written_fifths"], -1)

    def test_OFF_the_fill_writes_the_concert_change_moved_by_the_crook(self):
        fills = _fills("0")
        for s in ("staff/11/0/2", "staff/11/1/2"):
            self.assertEqual(fills[s].value, 4)
            self.assertEqual(fills[s].reason, "key_from_document_majority")

    def test_ON_the_clarinet_keeps_its_one_flat(self):
        fills = _fills("1")
        for s in ("staff/11/0/2", "staff/11/1/2"):
            p = fills[s]
            self.assertEqual(p.value, -1)
            self.assertEqual(p.reason, "key_kept_own_printed")
            self.assertEqual(p.detail["fill_would_be"], 4)
            self.assertEqual(p.detail["concert_before"], -3)
            self.assertEqual(p.detail["part_before"], -1)
            self.assertTrue(p.witnesses)   # the part's own decided -1 headers before the change

    def test_unset_is_ON(self):
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("OMR_FILL_KEEPS_OWN_KEY", None)
            fills = {_name(p.subject): p for p in inferences.fill_part_key(_log(), DOC)}
        self.assertEqual(fills["staff/11/0/2"].value, -1)

    def test_a_misread_is_still_filled_both_arms(self):
        for env in ("0", "1"):
            fills = _fills(env)
            self.assertEqual(fills["staff/3/1/2"].value, -1)      # Klar. read -2
            self.assertEqual(fills["staff/16/1/2"].value, -1)     # Klar. read -2, after the return
            self.assertEqual(fills["staff/11/0/1"].value, 2)      # Oboe read +1 on the D-major stretch
            self.assertNotEqual(fills["staff/11/0/1"].reason, "key_kept_own_printed")

    def test_only_the_two_clarinet_staves_change(self):
        off, on = _fills("0"), _fills("1")
        self.assertEqual(set(off), set(on))
        changed = sorted(s for s in off if (off[s].value, off[s].reason) != (on[s].value, on[s].reason))
        self.assertEqual(changed, ["staff/11/0/2", "staff/11/1/2"])


if __name__ == "__main__":
    unittest.main()
