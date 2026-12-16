"""ROADMAP 2.550 (flag `OMR_DYNAMIC_AT_ITS_NOTE`, default ON since 2026-12-15): a dynamic is ONE mark on the page and is written at the note it stands at.

Sean (2026-10-09): *"If it is on a note, it starts on the note. If it's between notes, it impacts the next one coming up."* The cause (2.545 census, groups G3 and G2): `adjudicate_dynamic` spells the
letters each bar's CROP holds, so a `pp` printed across a barline is `p` in one bar and `p` in the next, and `_place_directions` writes every word in the bar its letters were cut in; the staff-level
`dynamic_anchor` verdict that already finds the note was read by nobody. Every case here has its control the other way (a flag-OFF run, two letters that stand apart, a union that is no dynamic).
"""
from __future__ import annotations

import gzip
import json
import os
import pathlib
import unittest
from types import SimpleNamespace
from unittest import mock

from tools.omr.staged import adjudicate
from tools.omr.staged import adjudicators  # noqa: F401
from tools.omr.staged import export as E
from tools.omr.staged import record as R
from tools.omr.staged.adjudicators import text as T
from tools.omr.staged.record import Log, Q, READERS
from tools.omr.tests.test_staged_dynamic_anchor_2026_10_09 import STAFF, _head, _letter

FLAG = T.DYNAMIC_AT_ITS_NOTE_ENV


def _decide(log):
    log.freeze()
    adjudicate.run(log)
    return log.verdict(Q.DYNAMIC_ANCHOR, STAFF)


def _with(flag):
    return mock.patch.dict(os.environ, {FLAG: flag})


class TestTheAssembly(unittest.TestCase):

    def _ff_across_the_barline(self, gap=0.0, a="f", b="f"):
        log = Log()
        _head(log, 0, 1, 0, 100)
        _head(log, 0, 1, 1, 760, w=20.0)          # the last note of the bar before: its head stands under the left letter
        _head(log, 0, 2, 0, 830)
        _letter(log, 0, 1, 5, a, 750, 774, sp=15.0)
        _letter(log, 0, 2, 5, b, 774 + gap, 798 + gap, sp=15.0)
        return _decide(log)

    def test_off_nothing_changes_and_no_new_key_is_filed(self):
        with _with("0"):
            v = self._ff_across_the_barline()
        self.assertEqual(len(v.value), 2)
        self.assertNotIn("sources", v.value[0])

    def test_on_two_touching_letters_across_a_barline_are_one_dynamic(self):
        with _with("1"):
            v = self._ff_across_the_barline()
        self.assertEqual(len(v.value), 1)
        m = v.value[0]
        self.assertEqual((m["text"], m["anchor_cell"]), ("ff", 2))
        self.assertEqual([s["cell"] for s in m["sources"]], [1, 2])

    def test_on_a_pp_is_a_pp(self):
        with _with("1"):
            v = self._ff_across_the_barline(a="p", b="p")
        self.assertEqual([m["text"] for m in v.value], ["pp"])

    def test_control_letters_that_stand_apart_stay_two(self):
        """The control that can fail: a full space between the letters is two dynamics (one at the end of a bar, one at the start of the next), never joined."""
        with _with("1"):
            v = self._ff_across_the_barline(gap=15.0)
        self.assertEqual(len(v.value), 2)

    def test_control_touching_letters_that_make_no_dynamic_stay_two(self):
        with _with("1"):
            v = self._ff_across_the_barline(a="p", b="f")
        self.assertEqual(len(v.value), 2)

    def test_control_the_letters_are_in_the_same_bar_is_not_this_rule(self):
        log = Log()
        _head(log, 0, 1, 0, 100)
        _letter(log, 0, 1, 5, "f", 750, 774, sp=15.0)
        _letter(log, 0, 1, 6, "f", 774, 798, sp=15.0)
        with _with("1"):
            v = _decide(log)
        self.assertEqual([m["text"] for m in v.value], ["ff"])
        self.assertEqual(len(v.value[0]["sources"]), 1)

    def test_a_bar_with_no_note_read_is_said_so(self):
        log = Log()
        _head(log, 0, 1, 0, 300)
        _letter(log, 0, 0, 5, "f", 200, 225)
        with _with("1"):
            v = _decide(log)
        self.assertIs(v.value[0]["own_bar_has_notes"], False)
        log2 = Log()
        _head(log2, 0, 0, 0, 100)
        _head(log2, 0, 1, 0, 300)
        _letter(log2, 0, 0, 5, "f", 200, 225)
        with _with("1"):
            v2 = _decide(log2)
        self.assertIs(v2.value[0]["own_bar_has_notes"], True)


class _Rec:
    """The two reads `_relocate_dynamics_to_their_notes` makes of a record."""

    def __init__(self, marks, markings=None, staff="staff/0/0/0"):
        self.marks, self.markings, self.staff = marks, markings or {}, staff

    def value(self, q, sub):
        return self.marks if (q == Q.DYNAMIC_ANCHOR and sub == self.staff) else None

    def verdict(self, q, sub):
        if q == Q.MARKING and sub in self.markings:
            return {"detail": {"markings": self.markings[sub]}}
        return None


def _run(directions):
    run = SimpleNamespace(page=0, system=0, staff=0, n_measures=4, cells={})
    for c, ds in directions.items():
        run.cells[c] = E.Cell(0, 0, 0, c, directions=list(ds))
    return run


def _mark(text, src, dest, x0=200.0, own=True, spelled=True, anchor="glyph/0/0/0/1/0"):
    return {"text": text, "spelled": spelled, "x0": x0, "x1": x0 + 25, "anchor": anchor, "anchor_cell": dest, "detected_in_cell": src[0][0],
            "sources": [{"cell": c, "text": t, "x_page": x} for c, t, x in src], "own_bar_has_notes": own}


class TestTheExport(unittest.TestCase):

    def setUp(self):
        p = mock.patch.object(E, "MOVE_ONE_PIECE_DYNAMICS", True)
        p.start()
        self.addCleanup(p.stop)

    def test_by_default_a_mark_of_one_piece_is_left_where_it_was_read(self):
        """Sean's Brahms p1, the two bars that went right -> wrong: a plain mark read in one piece and anchored in the next bar is not moved."""
        with mock.patch.object(E, "MOVE_ONE_PIECE_DYNAMICS", False):
            run = _run({0: [(200.0, "dynamics", "f")]})
            got = self._go(_Rec([_mark("f", [(0, "f", 200.0)], 1)]), run)
        self.assertEqual(got[0], [(200.0, "dynamics", "f")])
        self.assertEqual(E.DYNAMIC_RELOCATION_COUNTS, {"one_piece_left_where_read": 1})

    def _go(self, rec, run, flag="1"):
        with _with(flag):
            E._relocate_dynamics_to_their_notes(rec, {"k": run})
        return {c: cell.directions for c, cell in run.cells.items()}

    def test_a_dynamic_between_notes_is_written_at_the_next_note(self):
        run = _run({0: [(200.0, "dynamics", "f")]})
        got = self._go(_Rec([_mark("f", [(0, "f", 200.0)], 1)]), run)
        self.assertEqual(got[0], [])
        self.assertEqual(got[1], [(200.0, "dynamics", "f")])

    def test_off_nothing_moves(self):
        run = _run({0: [(200.0, "dynamics", "f")]})
        got = self._go(_Rec([_mark("f", [(0, "f", 200.0)], 1)]), run, flag="0")
        self.assertEqual(got[0], [(200.0, "dynamics", "f")])
        self.assertNotIn(1, got)

    def test_two_halves_are_taken_out_of_both_bars_and_written_once(self):
        run = _run({1: [(750.0, "dynamics", "f")], 2: [(774.0, "dynamics", "f")]})
        got = self._go(_Rec([_mark("ff", [(1, "f", 750.0), (2, "f", 774.0)], 2, x0=750.0)]), run)
        self.assertEqual(got[1], [])
        self.assertEqual(got[2], [(750.0, "dynamics", "ff")])

    def test_a_dynamic_already_in_its_notes_bar_is_not_touched(self):
        run = _run({1: [(200.0, "dynamics", "p"), (300.0, "dynamics", "f")]})
        got = self._go(_Rec([_mark("p", [(1, "p", 200.0)], 1)]), run)
        self.assertEqual(len(got[1]), 2)

    def test_a_dynamic_the_text_reader_read_inside_one_word_stays_with_it(self):
        run = _run({0: [(200.0, "dynamics", "f")]})
        rec = _Rec([_mark("f", [(0, "f", 200.0)], 1)],
                   markings={"cell/0/0/0/0": [{"word": "f espr.", "text": "f espr.", "reason": "read_together", "dynamics": ["f"]}]})
        got = self._go(rec, run)
        self.assertEqual(got[0], [(200.0, "dynamics", "f")])

    def test_a_dynamic_printed_beside_a_word_moves_and_the_marking_keeps_its_word(self):
        """`p cresc. f`: the `f` at the barline is the next bar's; `cresc.` stays in its own bar as a word, the marking is not left holding a dynamic the bar no longer has."""
        run = _run({0: [(100.0, "words", "cresc."), (200.0, "dynamics", "f")]})
        rec = _Rec([_mark("f", [(0, "f", 200.0)], 1)],
                   markings={"cell/0/0/0/0": [{"word": "cresc.", "reason": "word_then_dynamic", "dynamics": ["f"], "absorbs_dynamics": ["f"]}]})
        with _with("1"):
            E._relocate_dynamics_to_their_notes(rec, {"k": run})
            E._place_markings(rec, {"k": run})
        self.assertEqual(run.cells[0].directions, [(100.0, "words", "cresc.")])
        self.assertEqual(run.cells[1].directions, [(200.0, "dynamics", "f")])

    def test_control_a_marking_with_no_dynamic_moved_is_written_as_before(self):
        run = _run({0: [(100.0, "words", "cresc."), (200.0, "dynamics", "f")]})
        rec = _Rec([], markings={"cell/0/0/0/0": [{"word": "cresc.", "reason": "word_then_dynamic", "dynamics": ["f"], "absorbs_dynamics": ["f"]}]})
        with _with("1"):
            E._relocate_dynamics_to_their_notes(rec, {"k": run})
            E._place_markings(rec, {"k": run})
        self.assertEqual([k for _x, k, _t in run.cells[0].directions], ["marking"])

    def test_a_bar_with_no_note_read_keeps_its_dynamic(self):
        run = _run({0: [(200.0, "dynamics", "f")]})
        got = self._go(_Rec([_mark("f", [(0, "f", 200.0)], 1, own=False)]), run)
        self.assertEqual(got[0], [(200.0, "dynamics", "f")])

    def test_a_guess_or_an_unspelled_mark_is_never_moved(self):
        run = _run({0: [(200.0, "dynamics_guess", "{}")]})
        got = self._go(_Rec([_mark(None, [(0, None, 200.0)], 1, spelled=False)]), run)
        self.assertEqual(got[0], [(200.0, "dynamics_guess", "{}")])

    def test_a_word_the_bar_did_not_write_is_not_invented(self):
        """The mark names a word the source bar does not hold (an earlier step dropped it): nothing is taken or put."""
        run = _run({0: [(500.0, "dynamics", "p")]})
        got = self._go(_Rec([_mark("f", [(0, "f", 200.0)], 1)]), run)
        self.assertEqual(got[0], [(500.0, "dynamics", "p")])
        self.assertNotIn(1, got)

    def test_no_note_after_it_leaves_it_where_it_was(self):
        run = _run({0: [(200.0, "dynamics", "f")]})
        m = _mark("f", [(0, "f", 200.0)], None, anchor=None)
        got = self._go(_Rec([m]), run)
        self.assertEqual(got[0], [(200.0, "dynamics", "f")])


class TestTheMarkingsCopy(unittest.TestCase):
    """Litolff p2 Timpani: `p cresc. f` is read as ONE word listing `p` and `f` in bar 18; the page's own `f` stands at the first note of bar 19 and is written there."""

    def _run_it(self, flag, dest_has_it=True, reason="read_together"):
        run = _run({1: [(100.0, "words", "p cresc. f")], 2: ([(200.0, "dynamics", "f")] if dest_has_it else [])})
        mk = {"cell/0/0/0/1": [{"word": "cresc.", "text": "p cresc. f", "reason": reason, "dynamics": ["p", "f"]}]}
        rec = _Rec([_mark("f", [(2, "f", 200.0)], 2)], markings=mk)
        with _with(flag):
            E._relocate_dynamics_to_their_notes(rec, {"k": run})
            E._place_markings(rec, {"k": run})
        return run

    def _dynamics_of_the_marking(self, run):
        (_x, kind, payload), = run.cells[1].directions
        self.assertEqual(kind, "marking")
        return json.loads(payload)["dynamics"]

    def test_on_the_trailing_f_is_written_once_at_its_note(self):
        run = self._run_it("1")
        self.assertEqual(self._dynamics_of_the_marking(run), ["p"])
        self.assertEqual(run.cells[2].directions, [(200.0, "dynamics", "f")])

    def test_off_nothing_changes(self):
        run = self._run_it("0")
        self.assertEqual(self._dynamics_of_the_marking(run), ["p", "f"])

    def test_control_the_f_is_not_dropped_where_it_is_not_written_at_its_note(self):
        run = self._run_it("1", dest_has_it=False)
        self.assertEqual(self._dynamics_of_the_marking(run), ["p", "f"])


_FIXTURE = pathlib.Path(__file__).with_name("data_dynamic_at_its_note_2_550.json.gz")


@unittest.skipUnless(_FIXTURE.exists(), "fixture")
class TestRealRows(unittest.TestCase):
    """REAL rows (saved 12-13 night gather, Sean's own pages): the letters' boxes and the heads of the staff, as the detector drew them.

    `bra_pp`: Brahms p1 system 1 staff 8, the `pp` printed across the barline (Sean: written `p` in bar 20 and `p` in bar 21). `lit_f`: Litolff p2 system 0 staff 3, the `f` printed on the barline,
    cut by it into 12 px and 27 px (the Timpani 'p cresc. f'). Each case runs flag OFF first (it must be wrong there: that is the control that can fail), then ON."""

    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(gzip.decompress(_FIXTURE.read_bytes()))

    def _log(self, case):
        d = self.data[case]
        log = Log()
        for r in d["rows"]:
            _p, _s, _st, _c, _i = (int(x) for x in r["subject"].split("/")[1:])
            g = R.glyph(_p, _s, _st, _c, _i)
            if r["quantity"] == "glyph_box":
                det = r["detail"]
                log.observe(g, Q.GLYPH_BOX, r["value"], reader=READERS.DETECTOR, frame=f"cell:{_c}", score=r["score"],
                            category=det["category"], bbox_page_px=det["bbox_page_px"])
            else:
                log.observe(g, Q.DYNAMIC_LETTER, r["value"], reader=READERS.DETECTOR, frame=r["frame"], score=r["score"], **r["detail"])
        log.freeze()
        adjudicate.run(log)
        return log, R.staff(*d["staff"])

    def _marks(self, case, flag):
        with _with(flag):
            log, staff = self._log(case)
            return log.verdict(Q.DYNAMIC_ANCHOR, staff).value

    def test_the_pp_across_the_barline(self):
        off = self._marks("bra_pp", "0")
        self.assertEqual(sorted(m["text"] for m in off if m["detected_in_cell"] in (5, 6) and m["x0"] > 4400 and m["x0"] < 4600), ["p", "p"])
        on = [m for m in self._marks("bra_pp", "1") if m["x0"] > 4400 and m["x0"] < 4600]
        self.assertEqual([m["text"] for m in on], ["pp"])
        self.assertEqual(on[0]["anchor_cell"], 6)

    def test_the_f_cut_by_the_barline(self):
        on = [m for m in self._marks("lit_f", "1") if 700 < m["x0"] < 850]
        self.assertEqual([m["text"] for m in on], ["f"])
        self.assertEqual(len(on[0]["sources"]), 2)
        self.assertEqual(on[0]["anchor_cell"], 2)


if __name__ == "__main__":
    unittest.main()
