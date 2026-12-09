"""ROADMAP 2.404 r2 -- A BOXED ACCIDENTAL CLAIMS ITS OWN INK BEFORE THE HEADS (STAGED GATHER, flag `OMR_NOT_A_NOTE_CLAIMS_FIRST`, default ON).

Rule, as a musician says it: a sharp, flat or natural the detector boxed, whose ink reads as an accidental, is the accidental's ink before any notehead is read; the
head reader may mark it, never take it. NEVER a real note's oval (a head whose oval holds ink besides the accidental's keeps what it shares with it).

Every case is REAL: the page strokes, detector boxes, page head read and earlier claims of the 20261202-night slices and the master cells, in a window around each
accidental (`tests/data/not_a_note_first_2_404.json`, dumped by the lane's probe). RED with the flag OFF: the page head claim takes the twin head's strokes (the
census 2.403 bar 35 sharp, Brahms p6, was written as a quarter note G2). CONTROL (round 1's): Brahms p10 `glyph/10/0/6/2/6`, a real eighth under a flat box, is never
claimed; and a real note touching a flat keeps the stroke it shares with it (Litolff p4 `glyph/4/0/8/3/1`)."""
from __future__ import annotations

import json
import os
import pathlib
import unittest
from types import SimpleNamespace
from unittest import mock

from tools.omr.staged import not_a_note_first as NN
from tools.omr.staged import page_accidental_ink as PAI
from tools.omr.staged import page_heads as PH
from tools.omr.staged import ink_owner as IO
from tools.omr.staged import record as R
from tools.omr.staged.record import Log, Q, Scope

DATA = json.loads((pathlib.Path(__file__).parent / "data" / "not_a_note_first_2_404.json").read_text())

#: the accidental box -> the head box that is the same ink read a second time (the print: a sharp / flat, never a note; the agent's look at the crops, 2026-12-08;
#: the first is census 2.403 bar 35)
CLAIMED_OVER_A_HEAD = {"brahms:glyph/6/1/10/1/7": "glyph/6/1/10/1/8", "brahms:glyph/16/1/10/4/7": "glyph/16/1/10/4/6",
                       "litolff:glyph/15/0/7/7/8": "glyph/15/0/7/7/6", "brahms:glyph/10/1/13/0/11": "glyph/10/1/13/0/20",
                       "litolff:glyph/4/0/7/3/5": "glyph/4/0/7/3/6"}
#: round 1's control: the flat box over a real eighth (head `glyph/10/0/6/2/6`, stem and flag) with no note to alter
REAL_EIGHTH_FLAT_BOX = "brahms:glyph/10/0/6/2/4"
#: a real note touching its flat keeps the stroke it shares with it
NOTE_TOUCHING = "litolff:glyph/4/0/8/3/1"


def _stroke(d):
    s = SimpleNamespace(**{k: v for k, v in d.items() if k not in ("box", "touches", "parts")})
    s.box = tuple(d["box"])
    s.touches = [(int(j), float(c)) for j, c in d.get("touches") or ()]
    s.parts = [_stroke(p) for p in d.get("parts") or ()]
    return s


def _read(case):
    c = DATA[case]
    strokes = [_stroke(d) for d in c["strokes"]]
    accs = [dict(a, box=tuple(a["box"])) for a in c["accs"]]
    heads = [PAI.Head(h["box"], h["conf"], h["key"]) for h in c["heads"]]
    tr = {}
    found, reasons = NN.read_boxed(strokes, c["sp"], accs, heads, c["page_heads"], c["held"], c["barlines"], shapes=c["shapes"], trace=tr)
    return {f["key"]: f for f in found}, tr


def _key(case):
    return case.split(":", 1)[1]


def _page(case):
    return int(_key(case).split("/")[1])


def _claim_row(case, found):
    """The claim the reader files for `case`, as the one gate reads it (page ordinals)."""
    c = DATA[case]
    f = found[_key(case)]
    return {"id": "obs:claim", "detail": {"owner": NN.OWNER, "unit": NN.UNIT, "standing": "READ", "source": NN.SOURCE,
                                          "page_strokes": [c["page_ordinals"][m] for m in f["members"]]}}


class TestTheBoxedAccidentalClaimsItsInk(unittest.TestCase):
    def test_default_on_and_a_deny_list(self):
        with mock.patch.dict(os.environ):
            os.environ.pop(NN.ENV, None)
            self.assertTrue(NN.enabled())
        for off in ("0", "", "false", "no", "off"):
            with mock.patch.dict(os.environ, {NN.ENV: off}):
                self.assertFalse(NN.enabled(), off)
                self.assertIsNone(NN.gather_not_a_note_first(Log(), None, (), {}, {}, None))
        with mock.patch.dict(os.environ, {NN.ENV: "1"}):
            self.assertTrue(NN.enabled())

    def test_each_accidental_read_twice_as_a_head_claims_its_ink_over_that_head(self):
        for case, head in CLAIMED_OVER_A_HEAD.items():
            found, tr = _read(case)
            self.assertIn(_key(case), found, (case, tr.get(_key(case))))
            self.assertIn(head, found[_key(case)]["twin_heads"], case)
            self.assertEqual(found[_key(case)]["kept_by_note"], [], case)

    def test_the_real_eighth_under_a_flat_box_is_never_claimed(self):
        found, tr = _read(REAL_EIGHTH_FLAT_BOX)
        self.assertNotIn(_key(REAL_EIGHTH_FLAT_BOX), found, tr.get(_key(REAL_EIGHTH_FLAT_BOX)))

    def test_a_real_note_touching_its_flat_keeps_the_stroke_they_share(self):
        found, tr = _read(NOTE_TOUCHING)
        f = found.get(_key(NOTE_TOUCHING))
        self.assertIsNotNone(f, tr.get(_key(NOTE_TOUCHING)))
        self.assertTrue(f["kept_by_note"])
        self.assertFalse(set(f["kept_by_note"]) & set(f["members"]))
        self.assertEqual(f["twin_heads"], [])

    def test_the_page_head_claim_marks_the_ink_and_never_takes_it(self):
        """RED OFF: the page head claim files the twin head's oval. ON: the accidental's claim is on the log first, the head files nothing for that oval."""
        for case, head in CLAIMED_OVER_A_HEAD.items():
            c = DATA[case]
            found, _tr = _read(case)
            ph = next(h for h in c["page_heads"] if head in h["members"])
            page_strokes = [c["page_ordinals"][m] for m in ph["strokes"]]
            p = _page(case)
            for flag in (False, True):
                log = Log()
                if flag:
                    row = _claim_row(case, found)
                    log.observe(R.page(p), Q.CLAIMED_AREA, _key(case), reader="cv_not_a_note_first", frame="page", **row["detail"])
                oh = PH.OneHeads()
                oh.heads = [dict(ordinal=1, members=list(ph["members"]), rep=head, oval=[0, 0, 1, 1], staff=None, strokes=list(page_strokes))]
                oh.census = dict(boxes=1, heads=1, oval=1, claimed_strokes=len(page_strokes))
                with mock.patch.dict(os.environ, {PH.LEDGER_ENV: "1", PH.ONE_ENV: "1"}):
                    PH.file_one_claims(log, SimpleNamespace(page=SimpleNamespace(page_index=p)), oh)
                filed = [r for r in log.rows(Q.CLAIMED_AREA, R.page(p), scope=Scope.SELF_AND_DESCENDANTS)
                         if (r.detail or {}).get("source") == PH.ONE_SOURCE and (r.detail or {}).get("owner") == PH.ONE_OWNER]
                if flag:
                    self.assertEqual(filed, [], case)
                else:
                    self.assertEqual(len(filed), 1, case)

    def test_the_one_gate_refuses_the_twin_head_by_the_accidental(self):
        """ADJUDICATE's one gate (`ink_owner`): the twin head box's own ink, as GATHER filed it, is mostly the claim's -> refused, the owner the accidental's ink
        (`claimed_by:accidental` in the head decider). With no claim (OFF) nothing holds it."""
        for case, head in CLAIMED_OVER_A_HEAD.items():
            c = DATA[case]
            pi = c["head_page_ink"].get(head)
            if pi is None:
                continue
            found, _tr = _read(case)
            self.assertIsNone(IO.box_on_claimed_ink(pi, IO.claims_by_page_stroke([])), case)
            got = IO.box_on_claimed_ink(pi, IO.claims_by_page_stroke([_claim_row(case, found)], own=IO.OWN_KINDS["head"]))
            self.assertTrue(got and got["refuse"] and got["owner"] == NN.OWNER, (case, got))
            # and the accidental box itself never yields to its own ink
            self.assertIn(NN.OWNER, IO.OWN_KINDS["accidental"])

    def test_note_keeps_is_pure_and_by_ink(self):
        self.assertEqual(NN.note_keeps([1, 2, 3], [{"strokes": [2], "members": ["g/a"]}]), ([], ["g/a"]))          # the head's oval is wholly the accidental's
        self.assertEqual(NN.note_keeps([1, 2, 3], [{"strokes": [3, 9], "members": ["g/b"]}]), ([3], []))           # a real head touching it keeps the shared stroke
        self.assertEqual(NN.note_keeps([1, 2], [{"strokes": [7], "members": ["g/c"]}]), ([], []))


#: KIND C, REAL rows (Brahms 20261202-night, master cells, the page slash finder's own output): the stem, the short upright the stroke map cut from the filled-in
#: paper between two slashes beside it (the "wedge"), and the finder's candidate refused `one_sided` because its track stopped at the wedge. Census 2.403 bar 311
#: (p16 stem 1751) and bar 221 (p12 stem 1450); the print shows two slashes on each (the agent's look).
SP_BRAHMS = 27.5
WEDGE_CASES = [
    ((1751, (1934.0, 2719.0, 5.0, 125.0)), (1726, (1920.0, 2728.0, 7.0, 62.0)),
     {"reason": "one_sided", "left_reach": 0.14, "right_reach": 0.44, "angle_deg": 29.3, "thickness_ratio": 2.24, "residual_spaces": 0.06, "y": 2733.2,
      "box": [1924.0, 2719.0, 1956.0, 2769.0]}),
    ((1450, (1319.0, 2773.0, 9.0, 117.0)), (1434, (1304.0, 2780.0, 9.0, 54.0)),
     {"reason": "one_sided", "left_reach": 0.25, "right_reach": 0.58, "angle_deg": 24.3, "thickness_ratio": 2.47, "residual_spaces": 0.03, "y": 2784.3,
      "box": [1310.0, 2770.0, 1345.0, 2813.0]}),
]


class TestTheSlashesPastAWedge(unittest.TestCase):
    def setUp(self):
        from tools.omr.staged import page_tremolo as PT
        self.PT = PT

    def test_finder_off_when_flag_denied(self):
        with mock.patch.dict(os.environ, {NN.ENV: ""}):
            self.assertFalse(self.PT.wedge_enabled())

    def test_the_wedge_is_found_and_the_slash_read_past_it(self):
        for stem, wedge, cand in WEDGE_CASES:
            w = self.PT.wedges_of([stem, wedge], SP_BRAHMS)
            self.assertEqual([x[0] for x in w.get(stem[0], ())], [wedge[0]], stem)
            got = self.PT.slash_past_wedge(cand, stem[1], w[stem[0]], SP_BRAHMS)
            self.assertIsNotNone(got, stem)
            self.assertIsNone(got["reason"])
            self.assertEqual(got["wedge"], wedge[0])

    def test_never_an_upright_as_long_as_the_stem_or_a_slash_another_test_refuses(self):
        stem, wedge, cand = WEDGE_CASES[0]
        tall = (wedge[0], (wedge[1][0], stem[1][1], wedge[1][2], stem[1][3]))           # an upright as long as the stem: a second stem, never a wedge
        self.assertEqual(self.PT.wedges_of([stem, tall], SP_BRAHMS).get(stem[0], []), [])
        far = (wedge[0], (stem[1][0] - 1.0 * SP_BRAHMS - 7.0, wedge[1][1], 7.0, wedge[1][3]))   # a space away: not filled-in paper
        self.assertEqual(self.PT.wedges_of([stem, far], SP_BRAHMS).get(stem[0], []), [])
        w = self.PT.wedges_of([stem, wedge], SP_BRAHMS)[stem[0]]
        self.assertIsNone(self.PT.slash_past_wedge(dict(cand, angle_deg=5.0), stem[1], w, SP_BRAHMS))               # level: not a slash
        self.assertIsNone(self.PT.slash_past_wedge(dict(cand, thickness_ratio=1.0), stem[1], w, SP_BRAHMS))         # thin: a stem's hairline
        self.assertIsNone(self.PT.slash_past_wedge(dict(cand, left_reach=0.6, right_reach=0.1), stem[1], w, SP_BRAHMS))   # short on the side with no wedge
        self.assertIsNone(self.PT.slash_past_wedge(dict(cand, reason="not_straight"), stem[1], w, SP_BRAHMS))


if __name__ == "__main__":
    unittest.main()
