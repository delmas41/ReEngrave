"""ROADMAP 2.588 round 2 (flags OMR_KEEP_REFUSED_WORD_READINGS, OMR_WORD_NEAR_MISS_SIBLING, default OFF). REAL ROWS: Litolff p2 systems 0-1 from the saved gather, with the strings the OCR gave each refused
candidate (cut from an instrumented gather). BOTH SIDES: the 5 refused `cresc.` windows (Trumpets, Violin I, Cello & Bass bar 18; Violin II, Cello & Bass bar 34) become `cresc.` GUESSED; the other 21 refused
candidates that carry readings (`wee`, `Tt`, `ff`, `§,`, `cree` ...) become nothing; OFF nothing is written."""
from __future__ import annotations
import json, os, pathlib, unittest
from unittest import mock
from tools.omr.staged import adjudicate
from tools.omr.staged import adjudicators  # noqa: F401
from tools.omr.staged import record as R
from tools.omr.staged import word_near_miss as WN
from tools.omr.staged.record import Log, Q

ROWS = json.loads(pathlib.Path(__file__).with_name("data_word_near_miss_2_588r2.json").read_text())


def _guesses(flag):
    with mock.patch.dict(os.environ, {WN.NEAR_MISS_ENV: flag}):
        log = Log()
        for r in ROWS:
            sub = R.Subject.from_key(r["subject"]); d = dict(r.get("detail") or {})
            if r["_kind"] == "obs":
                log.observe(sub, r["quantity"], r["value"], reader=r["reader"], frame=r["frame"], score=r.get("score"), **d)
            else:
                log.abstain(sub, r["quantity"], reader=r["reader"], frame=r["frame"], reason=r["reason"], **d)
        log.freeze(); adjudicate.run(log)
        out = {}
        for sy in (0, 1):
            for st in range(11):
                for ce in range(40):
                    v = log.verdict(Q.DIRECTION, R.cell(2, sy, st, ce))
                    for g in ((v.detail or {}).get("guessed_words") or []) if v else []:
                        out[(sy, st, ce)] = g["text"]
        return out


class T(unittest.TestCase):
    def test_off_writes_nothing(self):
        self.assertEqual(_guesses("0"), {})

    def test_on_exactly_the_five_printed_words(self):
        self.assertEqual(_guesses("1"), {(0, 5, 1): "cresc.", (0, 7, 1): "cresc.", (0, 10, 1): "cresc.", (1, 8, 0): "cresc.", (1, 10, 0): "cresc."})

    def test_the_one_letter_measure(self):
        for r in ("CTESC.", "Pp crese,", "Bassop cresc.", "crest’"):
            self.assertIsNotNone(WN.near_miss([r], "cresc."), r)
        for r in ("cree", "wee", "Tt", "ff", "§,", "A PIZZ."):    # real junk strings from the same page
            self.assertIsNone(WN.near_miss([r], "cresc."), r)
        self.assertIsNone(WN.near_miss(["arca"], "arco"))       # four letters or fewer: never


if __name__ == "__main__":
    unittest.main()
