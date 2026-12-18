"""ROADMAP 2.588 (flag OMR_UNREAD_LINE_PRINTED_LETTERS, default OFF). REAL ROWS (fixture cut from the saved gather of Brahms p1, system 0 staves 0, 1, 9): the one printed `p` of bar 9 on Flute and Oboe is
boxed three times (twin boxes); OFF it counts as an unread word and is written `A PIZZ.` (blue) from the violins' read `A PIZZ.`; ON it is not. The violins' own READ `A PIZZ.` is untouched."""
from __future__ import annotations
import json, os, pathlib, unittest
from unittest import mock
from tools.omr.staged import adjudicate
from tools.omr.staged import adjudicators  # noqa: F401
from tools.omr.staged import record as R
from tools.omr.staged.record import Log, Q

ROWS = json.loads(pathlib.Path(__file__).with_name("data_unread_line_printed_letters_2_588.json").read_text())
FLAG = "OMR_UNREAD_LINE_PRINTED_LETTERS"


def _decided(flag):
    with mock.patch.dict(os.environ, {FLAG: flag, "OMR_UNREAD_WORD_SIBLING": "1"}):
        log = Log()
        for r in ROWS:
            sub = R.Subject.from_key(r["subject"]); d = dict(r.get("detail") or {})
            if r["_kind"] == "obs":
                log.observe(sub, r["quantity"], r["value"], reader=r["reader"], frame=r["frame"], score=r.get("score"), **d)
            else:
                log.abstain(sub, r["quantity"], reader=r["reader"], frame=r["frame"], reason=r["reason"], **d)
        log.freeze(); adjudicate.run(log)
        return log


def _guessed(log, staff):
    v = log.verdict(Q.DIRECTION, R.cell(1, 0, staff, 1))
    return [g["text"] for g in ((v.detail or {}).get("guessed_words") or [])] if v else []


class T(unittest.TestCase):
    def test_off_guesses_a_pizz_on_the_p(self):          # must FAIL where the fault is: OFF reproduces the two wrong words
        off = _decided("0")
        self.assertEqual(_guessed(off, 0), ["A PIZZ."]); self.assertEqual(_guessed(off, 1), ["A PIZZ."])

    def test_on_writes_none(self):
        on = _decided("1")
        self.assertEqual(_guessed(on, 0), []); self.assertEqual(_guessed(on, 1), [])
        v = on.verdict(Q.DIRECTION, R.cell(1, 0, 9, 1))
        self.assertEqual(v.value, ["A PIZZ."])            # the read word stays


if __name__ == "__main__":
    unittest.main()
