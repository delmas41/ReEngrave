"""ROADMAP 2.688 -- a refusal test measures ONE head's own ink (switch `OMR_REFUSAL_MEASURES_ONE_HEADS_INK`, built OFF), on the REAL saved
GATHER rows of head boxes on Sean's answered pages (`data_refusal_one_heads_ink_2_688.json.gz`, cut by
`benchmarks/loss-ledger-2601-2026-12/fixture_2688.py`: full-size Litolff 12-26 night record, Brahms 12-25 record). Nothing here is drawn.

CAUSE (STAGED ADJUDICATE, `notehead_precision.adjudicate_notehead_is_not_a_notehead`): four refusal tests said "not a note" because the ink
they measured was the head TOGETHER WITH MORE OF ITS OWN NOTE (the other head on its stem, its own ledger line), or was cut against a "stem"
that is the heads' own ink. RULE, as a musician says it: a head is refused as a note only on the ink of that one head; its own note's other
ink is set aside first, and a stem is a thin line that runs on past its heads.

HIS NOTES, LOST TODAY (each a real note of his bar truth, refused as a note): Oboes 48 G5, Clarinet 154 A4, Horn 87 C4, Horn 234 D5,
Flutes 51 E-flat 6, Oboe 95 A-flat 5. RIGHT TODAY, MUST NOT MOVE: the stem-end box on p3 whose wide ink no reader vouches for; the box on a
slash crossing a thin stem (p1); two boxes the walk read on ONE head; an ordinary head beside its thin stem.
"""
import gzip
import json
import os
import pathlib
import unittest
from types import SimpleNamespace as NS
from unittest import mock

from tools.omr.staged.adjudicators import notehead_precision as NP
from tools.omr.staged.record import Kind, Q, Scope, Subject

FIX = pathlib.Path(__file__).resolve().parent / "data_refusal_one_heads_ink_2_688.json.gz"
_D = {}
ON = {NP.REFUSAL_ONE_HEADS_INK_ENV: "1"}
OFF = {NP.REFUSAL_ONE_HEADS_INK_ENV: "0"}     # landing run 11 (2026-12-27): ON by default; "today's" arm is the switch set OFF

#: (plate, box, the ink reader's word, his note) -- stem-end boxes refused `stem_end_ink_disagrees` today, each a real note of his
STEM_END_LOST = [("litolff", "glyph/1/1/1/14/8", "too_wide", "Oboes 48 G5: a second, a hollow head either side of the stem"),
                 ("litolff", "glyph/5/0/2/9/4", "too_tall", "Clarinet 154 A4: a hollow third"),
                 ("litolff", "glyph/3/0/4/4/12", "too_wide", "Horn 87 C4: a hollow head with its own ledger line through it")]
#: refused `stem_end_ink_disagrees` today in a bar where every note of his is written: stays refused
STEM_END_RIGHT = [("litolff", "glyph/3/1/8/0/16", "too_wide")]
#: black heads refused `tremolo_slash_crosses_stem` today, each a real note of his (the upper head of a third on ledger lines)
COLUMN_LOST = [("litolff", "glyph/2/0/0/2/0", "Flutes 51 E-flat 6"), ("litolff", "glyph/3/0/1/12/1", "Oboe 95 A-flat 5")]
#: a box on a slash crossing a thin stem (refused today, rightly), and an ordinary black head beside its own thin stem
COLUMN_RIGHT = [("litolff", "glyph/1/0/4/7/6"), ("litolff", "glyph/3/0/1/12/0")]
#: (plate, refused box, the box it was called a copy of): the stem walk read them on two different heads -- his two notes
TWO_HEADS = [("litolff", "glyph/7/1/4/6/4", "glyph/7/1/4/6/3", "Horn 234: D5 + F5"),
             ("brahms", "glyph/4/0/6/10/8", "glyph/4/0/6/10/4", "Horn 69: D5 + E5")]
#: the walk read both boxes on ONE head: a head boxed twice stays one
ONE_HEAD = [("litolff", "glyph/1/1/4/11/7", "glyph/1/1/4/11/2"), ("litolff", "glyph/1/1/2/11/3", "glyph/1/1/2/11/1"),
            ("litolff", "glyph/7/1/4/6/3", "glyph/7/1/4/6/2")]


def _data():
    if not _D:
        with gzip.open(FIX, "rt") as fh:
            _D.update(json.load(fh))
    return _D


class Ev:
    """The evidence one head box's decision sees, over the fixture's real rows (observations, and GATHER's refusals for `refusals`)."""

    def __init__(self, plate, glyph):
        self.subject = Subject.from_key(glyph)
        mk = lambda o: NS(id=o["id"], subject=Subject.from_key(o["subject"]), quantity=o["quantity"], value=o.get("value"),   # noqa: E731
                          detail=o.get("detail") or {}, score=o.get("score"), reason=o.get("reason"))
        rows = _data()["rows"][plate]
        self.obs = [mk(o) for o in rows if o.get("_k") == "o"]
        self.abs = [mk(o) for o in rows if o.get("_k") != "o"]

    def _pick(self, pool, q, scope, subject):
        subject = self.subject if subject is None else subject
        out = [r for r in pool if r.quantity == q]
        if scope == Scope.SELF_AND_ANCESTORS:
            keep = {subject} | set(subject.ancestors())
            return [r for r in out if r.subject in keep]
        if scope == Scope.SELF_AND_DESCENDANTS:
            return [r for r in out if subject.contains(r.subject)]
        return [r for r in out if r.subject == subject]

    def rows(self, q, scope=None, subject=None):
        return self._pick(self.obs, q, scope, subject)

    def refusals(self, q, scope=None, subject=None):
        return self._pick(self.abs, q, scope, subject)

    def box(self):
        return self.rows(Q.GLYPH_BOX)[-1]


def _head_ink(ev):
    ab = ev.refusals(Q.HEAD_INK)
    return (ab[-1].detail.get("not_one_head"), ab[-1].detail.get("extent_sp")) if ab else (None, None)


class TheSwitch(unittest.TestCase):
    def test_on_by_default_a_deny_list(self):
        """Landing run 11 (2026-12-27): ON by default; only 0/false/no/off turn it off; unset, empty and a typo are ON."""
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop(NP.REFUSAL_ONE_HEADS_INK_ENV, None)
            self.assertTrue(NP.refusal_measures_one_heads_ink_enabled())
        for v in ("0", "false", "no", "off"):
            with mock.patch.dict(os.environ, {NP.REFUSAL_ONE_HEADS_INK_ENV: v}):
                self.assertFalse(NP.refusal_measures_one_heads_ink_enabled(), v)
        for v in ("", "1", "yes please"):
            with mock.patch.dict(os.environ, {NP.REFUSAL_ONE_HEADS_INK_ENV: v}):
                self.assertTrue(NP.refusal_measures_one_heads_ink_enabled(), v)

    def test_the_fixture_holds_the_cases_it_names(self):
        for plate, g, word, _his in STEM_END_LOST + [r + ("",) for r in STEM_END_RIGHT]:
            ev = Ev(plate, g)
            self.assertEqual(ev.box().detail.get("source"), "stem_end_head", g)
            self.assertEqual(_head_ink(ev)[0], word, g)


class StemEndInk(unittest.TestCase):
    """`stem_end_ink_disagrees`: ink too wide or too tall for ONE head that is the head with more of its own note."""

    def test_off_every_case_is_refused_as_today(self):
        with mock.patch.dict(os.environ, OFF):
            for plate, g, _word, his in STEM_END_LOST:
                ev, aside = Ev(plate, g), {}
                r = NP._stem_end_box_ink_disagrees(ev, ev.box(), aside)
                self.assertIsNotNone(r, his)
                self.assertEqual((r.value, r.reason), (True, "stem_end_ink_disagrees"), his)
                self.assertEqual(aside, {}, his)

    def test_on_his_notes_are_not_refused_and_say_why(self):
        want = {"glyph/1/1/1/14/8": "the_stem_walk_read_this_head_and_another_on_its_stem",
                "glyph/5/0/2/9/4": "the_stem_walk_read_this_head_and_another_on_its_stem",
                "glyph/3/0/4/4/12": "the_width_is_its_own_ledger_line"}
        with mock.patch.dict(os.environ, ON):
            for plate, g, word, his in STEM_END_LOST:
                ev, aside = Ev(plate, g), {}
                self.assertIsNone(NP._stem_end_box_ink_disagrees(ev, ev.box(), aside), his)
                self.assertEqual(aside.get("why"), want[g], his)
                self.assertEqual((aside.get("at"), aside.get("head_ink")), ("stem_end", word), his)

    def test_on_the_walk_read_his_two_heads(self):
        with mock.patch.dict(os.environ, ON):
            for g, step, side in (("glyph/1/1/1/14/8", -1, "R"), ("glyph/5/0/2/9/4", 5, "R")):
                ev, aside = Ev("litolff", g), {}
                NP._stem_end_box_ink_disagrees(ev, ev.box(), aside)
                self.assertEqual((aside["step"], aside["side"], aside["heads_on_stem"]), (step, side, 2), g)

    def test_on_the_ledger_line_is_the_widest_thing_in_the_ink(self):
        with mock.patch.dict(os.environ, ON):
            ev, aside = Ev("litolff", "glyph/3/0/4/4/12"), {}
            NP._stem_end_box_ink_disagrees(ev, ev.box(), aside)
            self.assertLessEqual(aside["width_sp"], aside["ledger_line_sp"])

    def test_on_a_right_refusal_stands(self):
        with mock.patch.dict(os.environ, ON):
            for plate, g, _word in STEM_END_RIGHT:
                ev, aside = Ev(plate, g), {}
                r = NP._stem_end_box_ink_disagrees(ev, ev.box(), aside)
                self.assertIsNotNone(r, g)
                self.assertEqual(r.reason, "stem_end_ink_disagrees", g)
                self.assertEqual(aside, {}, g)

    def test_never_ink_of_another_mark_or_no_head_ink(self):
        with mock.patch.dict(os.environ, ON):
            ev = Ev("litolff", "glyph/1/1/1/14/8")
            for word in ("holds_another_marks_ink", "no_head_ink", "too_small", None):
                self.assertIsNone(NP._stem_end_ink_is_its_notes_own(ev, word, [1.9, 1.1]), word)

    def test_never_too_tall_on_a_ledger_line_alone(self):
        with mock.patch.dict(os.environ, ON):
            ev = Ev("litolff", "glyph/3/0/4/4/12")           # the walk is silent beyond the staff: only its width is its ledger line's
            self.assertIsNone(NP._stem_end_ink_is_its_notes_own(ev, "too_tall", [1.9, 1.4]))
            self.assertIsNone(NP._stem_end_ink_is_its_notes_own(ev, "too_wide", [9.0, 1.4]))    # wider than its ledger line


class TheCrossedStem(unittest.TestCase):
    """`tremolo_slash_crosses_stem`: the "stem" the box was cut against is the dark column through two touching black heads."""

    def _ask(self, plate, g):
        ev = Ev(plate, g)
        cross = ev.rows(Q.NOTEHEAD_STEM_CROSS_INK)[-1].detail
        return NP._crossed_stem_is_the_heads_own_ink(ev, ev.box(), cross)

    def test_off_nothing_is_said(self):
        with mock.patch.dict(os.environ, OFF):
            for plate, g, his in COLUMN_LOST:
                self.assertIsNone(self._ask(plate, g), his)

    def test_on_his_two_heads_are_cut_against_their_own_ink(self):
        with mock.patch.dict(os.environ, ON):
            for plate, g, his in COLUMN_LOST:
                got = self._ask(plate, g)
                self.assertIsNotNone(got, his)
                self.assertEqual(got["why"], "the_crossed_stem_is_the_heads_own_ink", his)
                self.assertGreaterEqual(got["thick_sp"], NP.OWN_COLUMN_MIN_THICK_SP, his)
                self.assertLessEqual(got["long_sp"], NP.OWN_COLUMN_MAX_LONG_SP, his)

    def test_on_a_thin_stem_is_a_stem(self):
        with mock.patch.dict(os.environ, ON):
            for plate, g in COLUMN_RIGHT:
                self.assertIsNone(self._ask(plate, g), g)


class TwoBoxesTwoHeads(unittest.TestCase):
    """`stacked_head_duplicate`: two boxes the stem walk read on two different heads (the walk's own answer, asked of the real rows;
    the Brahms pair is his two notes too, and is refused by `notehead_is_a_duplicate_box`, which this lane leaves as it is)."""

    def test_the_walk_read_his_two_notes(self):
        for plate, g, other, his in TWO_HEADS:
            got = NP._walk_read_two_heads(Ev(plate, g), Subject.from_key(other))
            self.assertIsNotNone(got, his)
            self.assertEqual(got["other"], other, his)
            self.assertNotEqual(got["mine"], got["others"], his)

    def test_two_boxes_on_one_head_stay_one(self):
        for plate, g, other in ONE_HEAD:
            self.assertIsNone(NP._walk_read_two_heads(Ev(plate, g), Subject.from_key(other)), (g, other))

    def test_never_where_the_walk_was_silent(self):
        ev = Ev("litolff", "glyph/3/0/4/4/12")                 # beyond the staff: the walk says nothing
        self.assertIsNone(NP._walk_head_here(ev.rows(Q.HALF_NOTE_HEADS_ALONG_STEM)))
        self.assertIsNone(NP._walk_read_two_heads(ev, Subject.from_key("glyph/3/0/4/4/12")))


class TheDecision(unittest.TestCase):
    def test_the_new_reason_is_registered_and_narrowed_blue_at_export(self):
        from tools.omr.staged import export as E
        self.assertEqual(NP.JOINED_TO_ITS_NOTES_INK_REASON, E.HEAD_JOINED_TO_ITS_NOTES_INK_REASON)
        self.assertEqual(Kind.CELL, Subject.from_key("glyph/1/1/1/14/8").at(Kind.CELL).kind)


if __name__ == "__main__":
    unittest.main()
