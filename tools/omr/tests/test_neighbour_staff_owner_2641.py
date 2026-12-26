"""ROADMAP 2.641 -- a mark's owner looks at the neighbouring staff before giving up (switch `OMR_MARK_OWNER_LOOKS_AT_THE_NEIGHBOURING_STAFF`,
LANDED ON 2026-12-24: unset is ON; deny-list 0/false/no/off). STAGED ADJUDICATE: `ownership.adjudicate_articulation_owner` (via `neighbour_staff_owner.
articulation_on_the_neighbouring_staff`) and `ownership.adjudicate_fermata_owner` (via `neighbour_staff_owner.fermata_carrier_refused`).

THE ROWS ARE REAL: every GATHER row of the named cells (and their staff, system, page and the document) of the saved gathered pages the
lane's page reads use, cut by the lane's `cut.py` (the cut of `benchmarks/dot-belongs-to-its-note-2598-2026-12/measure/r2_cut_fixture.py`);
the test re-decides them. The cases:
  * Brahms p4 Cello bars 59-62 and Contrabass 60-62 (his bar truth: an accent on each, onset 3/2): seven accents boxed only in the staff
    above's padded cell, over ledger-line notes; on main each abstains `no_notehead` and is never written. The second box of the bar-62 Cello
    accent (4/0/11/3/18, the same page strokes as 4/0/11/3/8) is the real "second accent on a note that already has one".
    Over the Cello accents the Viola's own note (stem up, its head facing the mark) fits too: the real "a note fitting on each staff",
    decided by Sean's 2026-10-11 convention -- a mark between two staves with nothing more specific belongs to the staff BELOW.
  * Litolff full-size p9 Flute bar (9/0/1/3): a mark its own staff's reader places on its own note while a note of the staff above stands
    in reach -- it stays on its own staff.
  * Litolff full-size p1 Horns bar 24 and p8 Clarinet 252, Violin 249, Viola 252 (his bar truth: a fermata on each): the pause's carrier on
    main is the box the notehead reader refused as the second box of one head (`head_cut_piece`), so EXPORT writes the other box and the
    pause is dropped. The pause under the Violin 249 is the next staff's (seen in this cell, on the wrong side): it must stay as it is.
"""
import gzip
import json
import os
import pathlib
import unittest
from unittest import mock

from tools.omr.staged import adjudicate
from tools.omr.staged.adjudicators import neighbour_staff_owner as N
from tools.omr.staged.record import Q, Subject
from tools.omr.staged.review import rerun as RR

D = pathlib.Path(__file__).resolve().parent
_ROWS, _RUNS = {}, {}


def _run(name, on, **patch):
    k = (name, on, tuple(sorted(patch.items())))
    if k not in _RUNS:
        if name not in _ROWS:
            with gzip.open(D / ("data_neighbour_staff_owner_2641_%s.json.gz" % name), "rt") as fh:
                _ROWS[name] = json.load(fh)
        ps = [mock.patch.dict(os.environ, {N.ENV: "1" if on else "0", "OMR_SURYA_KEEP_ALIVE": "0"})]
        ps += [mock.patch.object(N, a, b) for a, b in patch.items()]
        for p in ps:
            p.start()
        try:
            log, _ = RR.rebuild_gather(_ROWS[name])
            adjudicate.run(log)
        finally:
            for p in reversed(ps):
                p.stop()
        _RUNS[k] = log
    return _RUNS[k]


def _v(name, on, q, glyph, **patch):
    return _run(name, on, **patch).verdict(q, Subject.from_key(glyph))


#: the seven accents and the note each is his (Brahms p4; his bar truth accent@1.5 on Cello 59-62, Contrabass 60-62)
ACCENTS = {"glyph/4/0/11/0/7": "glyph/4/0/12/0/1", "glyph/4/0/11/1/7": "glyph/4/0/12/1/7", "glyph/4/0/11/2/3": "glyph/4/0/12/2/5",
           "glyph/4/0/11/3/8": "glyph/4/0/12/3/9", "glyph/4/0/12/1/13": "glyph/4/0/13/1/2", "glyph/4/0/12/2/15": "glyph/4/0/13/2/4",
           "glyph/4/0/12/3/15": "glyph/4/0/13/3/3"}
CELLO = ("glyph/4/0/11/0/7", "glyph/4/0/11/1/7", "glyph/4/0/11/2/3", "glyph/4/0/11/3/8")
SECOND_BOX = "glyph/4/0/11/3/18"
#: the pauses re-picked: mark -> (refused box main hangs it on, the written note)
PAUSES = {("lit_p1", "glyph/1/0/4/7/0"): ("glyph/1/0/4/7/7", "glyph/1/0/4/7/3"),
          ("lit_p8", "glyph/8/0/2/5/0"): ("glyph/8/0/2/5/5", "glyph/8/0/2/5/2"),
          ("lit_p8", "glyph/8/0/8/2/0"): ("glyph/8/0/8/2/6", "glyph/8/0/8/2/5"),
          ("lit_p8", "glyph/8/0/9/5/0"): ("glyph/8/0/9/5/3", "glyph/8/0/9/5/2"),
          ("lit_p8", "glyph/8/0/8/5/0"): ("glyph/8/0/8/5/4", "glyph/8/0/8/5/3")}     # stacked_head_duplicate
WRONG_SIDE_TWIN = ("lit_p8", "glyph/8/0/8/2/1", "glyph/8/0/8/2/6")


class TestTheSwitch(unittest.TestCase):
    def test_landed_on_deny_list(self):
        for val, want in (("", True), ("1", True), ("true", True), ("yes", True), ("on", True), ("YES", True), ("2", True),
                          ("0", False), ("false", False), ("no", False), ("off", False), ("OFF", False)):
            with mock.patch.dict(os.environ, {N.ENV: val}):
                self.assertEqual(N.enabled(), want, val)
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop(N.ENV, None)
            self.assertTrue(N.enabled())


class TestTheAccentsComeOutOnTheirNotes(unittest.TestCase):
    """Fails without the look (main abstains on each), with the reason word and the note named."""

    def test_off_each_abstains_as_on_main(self):
        for m in ACCENTS:
            v = _v("br_p4", False, Q.ARTICULATION_OWNER, m)
            self.assertEqual((v.outcome, v.reason), ("abstained", "no_notehead"), m)
            self.assertNotIn("neighbouring_staff", v.detail or {})

    def test_on_each_goes_to_his_note_decided(self):
        for m, head in ACCENTS.items():
            v = _v("br_p4", True, Q.ARTICULATION_OWNER, m)
            self.assertEqual((v.outcome, v.reason, v.value), ("decided", "note_on_the_neighbouring_staff", head), m)
            ns = v.detail["neighbouring_staff"]
            self.assertEqual(ns["why"], "gives")
            self.assertLessEqual(ns["gap_spaces"], N.GAP_MAX_SPACES)
            self.assertEqual(ns["stem_direction"], "down")

    def test_a_note_fits_on_each_staff_and_the_staff_below_takes_it(self):
        """Over the Cello accents the Viola's own note fits too (stem up, its head faces the mark): Sean's convention gives it below."""
        for m in CELLO:
            fits = _v("br_p4", True, Q.ARTICULATION_OWNER, m).detail["neighbouring_staff"].get("a_note_fits_on_each_staff")
            self.assertTrue(fits and fits["decided_by"] == "the_staff_below" and fits["other"].startswith("glyph/4/0/11/"), (m, fits))


class TestTwoNotesFitIsNotDecidedWithoutTheConvention(unittest.TestCase):
    """The same real Cello accents with Sean's lower-staff convention taken out: two notes fit, one on each staff -- NOT decided. (A mark
    printed BELOW, looking up, is in this state always: the staff below is its own.)"""

    def test_not_decided(self):
        for m in CELLO:
            v = _v("br_p4", True, Q.ARTICULATION_OWNER, m, LOWER_STAFF_CONVENTION=False)
            self.assertEqual(v.outcome, "abstained", m)
            self.assertEqual(v.detail["neighbouring_staff"]["why"], "a_note_fits_on_each_staff", m)

    def test_the_contrabass_accents_have_no_second_note_and_still_decide(self):
        for m in ("glyph/4/0/12/1/13", "glyph/4/0/12/2/15", "glyph/4/0/12/3/15"):
            v = _v("br_p4", True, Q.ARTICULATION_OWNER, m, LOWER_STAFF_CONVENTION=False)
            self.assertEqual(v.outcome, "decided", m)


class TestASecondAccentNeverLandsOnANoteThatHasOne(unittest.TestCase):
    def test_the_second_box_of_the_bar_62_accent_stays_undecided(self):
        v = _v("br_p4", True, Q.ARTICULATION_OWNER, SECOND_BOX)
        self.assertEqual(v.outcome, "abstained")
        self.assertEqual(v.detail["neighbouring_staff"]["why"], "second_box_of_one_mark")
        heads = [x.value for x in (_v("br_p4", True, Q.ARTICULATION_OWNER, m) for m in (SECOND_BOX, "glyph/4/0/11/3/8"))
                 if x.outcome == "decided"]
        self.assertEqual(heads, ["glyph/4/0/12/3/9"], "exactly one accent on the bar-62 Cello note")


class TestAMarkWithANoteOnItsOwnStaffStaysThere(unittest.TestCase):
    """Litolff p9: its own staff's reader places it, and the staff above has a note in reach; the look is never asked."""

    def test_same_verdict_both_arms(self):
        off = _v("lit_p9", False, Q.ARTICULATION_OWNER, "glyph/9/0/1/3/4")
        on = _v("lit_p9", True, Q.ARTICULATION_OWNER, "glyph/9/0/1/3/4")
        self.assertEqual((off.outcome, off.reason, off.value), ("decided", "nearest_on_notehead_side", "glyph/9/0/1/3/3"))
        self.assertEqual((on.outcome, on.reason, on.value, on.detail), (off.outcome, off.reason, off.value, off.detail))


class TestAPauseHangsOverAWrittenNote(unittest.TestCase):
    def test_off_main_hangs_it_on_the_refused_box(self):
        for (name, m), (refused, _note) in PAUSES.items():
            self.assertEqual(_v(name, False, Q.FERMATA_OWNER, m).value, refused, m)
            nn = _v(name, False, Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, refused)
            self.assertEqual((nn.outcome, nn.value), ("decided", True), refused)

    def test_on_it_hangs_over_the_written_note(self):
        for (name, m), (refused, note) in PAUSES.items():
            v = _v(name, True, Q.FERMATA_OWNER, m)
            self.assertEqual((v.outcome, v.value), ("decided", note), m)
            self.assertEqual(v.detail["carrier_refused_repicked"]["refused_box"], refused)
            nn = _v(name, True, Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, note)
            self.assertFalse(nn is not None and nn.outcome == "decided" and nn.value is True, note)

    def test_the_next_staffs_pause_seen_here_stays_as_it_is(self):
        name, m, refused = WRONG_SIDE_TWIN
        off = _v(name, False, Q.FERMATA_OWNER, m)
        on = _v(name, True, Q.FERMATA_OWNER, m)
        self.assertEqual(off.value, refused)
        self.assertEqual((on.value, on.reason, on.detail), (off.value, off.reason, off.detail))

    def test_a_pause_on_a_box_nobody_refused_is_untouched(self):
        for name in ("lit_p1", "lit_p8"):
            log_off, log_on = _run(name, False), _run(name, True)
            for v in log_off._vrd.values():
                if v.quantity != Q.FERMATA_OWNER or log_off.verdict(Q.FERMATA_OWNER, v.subject) is not v:
                    continue
                if (name, v.subject.to_key()) in PAUSES:
                    continue
                w = log_on.verdict(Q.FERMATA_OWNER, v.subject)
                self.assertEqual((w.value, w.reason, w.detail), (v.value, v.reason, v.detail), v.subject.to_key())


if __name__ == "__main__":
    unittest.main()
