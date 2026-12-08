"""ROADMAP 2.383 r2 -- the ink gate answers by the ink a word NAMES, never by the word's rectangle; the head asks the read dynamic's ink (flags `OMR_INK_GATE_NAMED_INK`,
`OMR_INK_GATE_MORE_DECIDERS`, both default OFF).

CAUSE. A word claim row files a rectangle (`value`, `unit` area) and, under `OMR_WORD_OWN_INK`, the letters it names (`detail.own_ink.page_strokes`, nested). The gate
(`ink_owner.claims_by_page_stroke` / `area_claims_by_ink`) read only a TOP-LEVEL `page_strokes` and otherwise held every stroke wholly inside the rectangle: each word fix
(5c `Fag.`, 5d `sempre piu p`) cut the rectangle and left the gate reading a rectangle. LESSON: one claim is one fact for every reader; the reader reads what the claim NAMES.

THE RULES, as a musician says them.
  * A word claims the letters it names, never the notes or the paper in the box around them. NEVER a stroke the word does not name; a word that names no letter claims nothing.
  * A piece of a dynamic letter that stands clear of any note is never a notehead; a real note that a letter's tail touches stays a note.

CONTROLS. The word controls are cut from the REAL pixels of Litolff p8 `sempre piu p` (the lost half note of bar 119, Sean's stage-5 tiles 3 and 7) and p4 `Fag.` (tile 2), the
fixtures of stage 5 / 5c, each SEEN FAILING first (the OCR rectangle, as a row that still files one, holds the head's strokes). The dynamic-letter controls are MECHANISM tests on
stand-in rows: no saved record carries `page_ink` for Sean's tiles 6, 11, 14 (Brahms p2, Litolff p13), so their real-pixel controls are cut by the queued measure
(`benchmarks/claim-order-2026-12/r2_measure_2383.sh`, summary beside it) and NOT here.
"""
import unittest
from types import SimpleNamespace as NS

from tools.omr.staged import ink_owner as IO
from tools.omr.staged import word_ink as WI
from tools.omr.tests import test_word_ink_2_378_s5 as S5
from tools.omr.tests import test_word_ink_2_378_s5c as S5C


def _word_row(rect, named):
    return {"id": "word1", "value": [float(v) for v in rect],
            "detail": {"owner": "word", "unit": "area", "standing": "READ", "own_ink": {"how": "letters_by_ink", "page_strokes": list(named)}}}


class TheGateReadsTheNamedInkNotTheRectangle(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.case = S5._case("sempre_p8")
        cls.pm = S5._pm(cls.case)
        cls.rect = cls.case["rect"]
        cls.got = WI.name_letters(cls.pm, cls.rect, 15.75, notes=S5._notes(cls.case), held_rects=S5._held(cls.case))
        cls.pi = S5C._page_ink(cls.pm)
        cls.heads = {t: S5._on_box(cls.pm, b, range(len(cls.pm.strokes)), 0.5) for t, b in cls.case["named"].items()}

    def test_the_rectangle_reading_holds_the_half_notes_and_the_named_reading_does_not(self):
        row = _word_row(self.rect, self.got["named"])
        old = {s for c in IO.area_claims_by_ink(self.pi, [row]) for s in c["detail"]["page_strokes"]}
        for tile, strokes in self.heads.items():
            self.assertTrue(strokes and set(strokes) & old, "%s: SEEN FAILING -- the rectangle must hold this head's ink or the control cannot fail" % tile)
        view = IO.named_view(row)
        self.assertEqual(IO.area_claims_by_ink(self.pi, [view], skip_named=True), [])
        held = {o: w for o, w in IO.claims_by_page_stroke([view]).items()}
        self.assertEqual(set(held), set(self.got["named"]))
        for tile, strokes in self.heads.items():
            self.assertFalse(set(strokes) & set(held), "%s: the word's claim must never hold the notes beside it" % tile)

    def test_no_head_is_refused_by_the_word_on_the_named_reading(self):
        row = IO.named_view(_word_row(self.rect, self.got["named"]))
        for tile, strokes in self.heads.items():
            pi = [e for e in self.pi if e[0] in set(strokes)]
            got = IO.box_on_claimed_ink(pi, IO.claims_by_page_stroke([row], own=IO.OWN_KINDS["head"]))
            self.assertTrue(got is None or not got["refuse"], tile)

    def test_a_word_that_names_no_letter_claims_nothing(self):
        row = IO.named_view(_word_row(self.rect, []))
        self.assertEqual(IO.claims_by_page_stroke([row]), {})
        self.assertEqual(IO.area_claims_by_ink(self.pi, [row], skip_named=True), [])

    def test_a_row_that_names_nothing_is_read_as_before(self):
        plain = {"id": "w0", "value": [float(v) for v in self.rect], "detail": {"owner": "word", "unit": "area", "standing": "READ"}}
        self.assertIs(IO.named_view(plain), plain)
        self.assertTrue(IO.area_claims_by_ink(self.pi, [plain], skip_named=True))


class TheFlagIsOnByDefault(unittest.TestCase):
    """Default ON since the 2026-12-07 landing (Sean: "Land with both on"); 0 switches it off."""

    def test_flags(self):
        import os
        for env, fn in ((IO.ENV_NAMED, IO.named_asked), (IO.ENV_MORE, IO.more_asked)):
            old = os.environ.pop(env, None)
            try:
                self.assertTrue(fn())
                os.environ[env] = "0"
                self.assertFalse(fn())
            finally:
                os.environ.pop(env, None)
                if old is not None:
                    os.environ[env] = old


class _Row(NS):
    pass


class _Ev:
    """A stand-in for the evidence the head decider reads (MECHANISM tests only: rows are handed in, not read from a page)."""

    def __init__(self, boxes, marks, strokes):
        self.boxes, self.marks, self.strokes = boxes, marks, strokes

    def rows(self, q, scope=None, subject=None):
        from tools.omr.staged.record import Q
        if q == Q.GLYPH_BOX:
            return self.boxes
        if q == Q.PAGE_MARK:
            return [m for m in self.marks if m.subject == subject]
        if q == Q.GLYPH_STROKES:
            return [s for s in self.strokes if s.subject == subject]
        return []


class _Subj:
    def __init__(self, k):
        self.k = k

    def parent(self):
        return "cell"

    def __eq__(self, o):
        return isinstance(o, _Subj) and o.k == self.k

    def __hash__(self):
        return hash(self.k)


def _ev(dyn_family="dynamic", dyn_strokes=((10, 80, False, 10, 10, 30, 30), (11, 60, False, 40, 10, 60, 30))):
    """r4: a stroke is filed with its extent (id, px, line, x0, y0, x1, y1) and the dynamic box with its `bbox_page_px` (0, 0, 100, 100): the gate reads where the ink stands."""
    head, dyn = _Subj("head"), _Subj("dyn")
    boxes = [_Row(subject=head, value=["noteheadBlackOnLine", 0, 0, 1, 1], id="b0"), _Row(subject=dyn, value=["dynamicF", 0, 0, 1, 1], id="b1", detail={"bbox_page_px": [0, 0, 100, 100]})]
    marks = [_Row(subject=dyn, detail={"family": dyn_family})]
    strokes = [_Row(subject=dyn, id="s1", detail={"page_ink": [list(e) for e in dyn_strokes]})]
    return _Ev(boxes, marks, strokes), _Row(subject=head, id="b0", value=["noteheadBlackOnLine", 0, 0, 1, 1])


class ThePieceOfALetterIsNotANoteButANoteTheLetterTouchesIs(unittest.TestCase):
    """MECHANISM (stand-in rows): tiles 6, 11, 14 are stemless pieces of a read letter; Sean's 12 real notes are stemmed."""

    def test_a_stemless_piece_on_a_read_letter_is_the_letters(self):
        ev, head = _ev()
        got = IO.dynamic_ink_claims(ev, head, [[10, 50, False], [11, 30, False]])
        self.assertEqual(len(got), 1)
        r = IO.box_on_claimed_ink([[10, 50, False], [11, 30, False]], IO.claims_by_page_stroke(got, own=IO.OWN_KINDS["head"]))
        self.assertTrue(r and r["refuse"] and r["owner"] == "dynamic")

    def test_a_note_with_a_stem_the_letter_does_not_hold_stays(self):
        ev, head = _ev()
        self.assertEqual(IO.dynamic_ink_claims(ev, head, [[10, 50, False], [99, 400, True]]), [])

    def test_a_box_the_page_pass_did_not_read_as_a_dynamic_has_no_letter_ink(self):
        ev, head = _ev(dyn_family=None)
        self.assertEqual(IO.dynamic_ink_claims(ev, head, [[10, 50, False]]), [])

    def test_a_head_clear_of_the_letter_is_not_asked(self):
        ev, head = _ev()
        got = IO.dynamic_ink_claims(ev, head, [[70, 50, False]])
        r = IO.box_on_claimed_ink([[70, 50, False]], IO.claims_by_page_stroke(got, own=IO.OWN_KINDS["head"]))
        self.assertIsNone(r)


if __name__ == "__main__":
    unittest.main()
