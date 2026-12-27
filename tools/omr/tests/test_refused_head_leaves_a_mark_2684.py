"""ROADMAP 2.684 (b), STAGED EXPORT (`export._file_dropped_heads` -> `_refused_head_may_be_a_note` / `_refused_head_stays_silent`),
flag `OMR_REFUSED_HEAD_LEAVES_A_MARK`, default OFF.

THE RULE, as a musician says it: a head the reader refused as "not a note", where no written note stands at that head's own place (its
own line or space, in its own column), carries the red "unread note" word at its spot -- never where a written note stands there (a cut
piece or second box of a written head, a tall or wide box over written heads, a written head a step off whose pitch is this head's),
never on another mark's ink, never a mark less than a head tall, never a head the refusal gives to a nearer staff.

Every case is REAL rows of one of Sean's answered bars (fixture `refused_head_2684.json.gz`, cut from the lane's own re-decides of the
12-25 saved gathers); the expectation is his page (`what`): the four lost chord heads he named (Horn 87, Oboes 48, Clarinet 154,
Bassoons 78) are marked, the rest stay silent. Two more bars test the 2.351 head the owner drew no box for
(`relocation_inside_owner_view`): Oboe 168's A5, drawn on the Flute staff and not written in the Oboe, is marked in the OBOE's bar;
Violin 218's A3, written in the Violin and boxed a second time on the Viola staff, is NOT moved into the Violin's bar (it stays where
2.351 puts it, `_owner_writes_its_pitch`); a sliver on the Timpani staff given to the Violin I is less than a head tall and stays too
(`_relocated_head_is_head_tall`).
"""
import gzip
import json
import os
import pathlib
import types
import unittest
from unittest import mock

from tools.omr.staged import export as E

FIX = pathlib.Path(__file__).resolve().parent / "fixtures" / "refused_head_2684.json.gz"
ON = {E.REFUSED_HEAD_LEAVES_A_MARK_ENV: "1"}


def _all():
    return json.loads(gzip.decompress(FIX.read_bytes()))["cases"]


def _cases():
    return [c for c in _all() if c["expected"] != "relocated_mark"]


def _relocated():
    return [c for c in _all() if c["expected"] == "relocated_mark"]


def _record(case):
    vs = [dict(v, id="vrd:%06d" % i, supersedes=None, outcome=v.get("outcome", "decided")) for i, v in enumerate(case["verdicts"])]
    obs = [dict(o, id="obs:%06d" % i) for i, o in enumerate(case["observations"])]
    return E.Record({"record": {"observations": obs, "verdicts": vs, "abstentions": []}})


def _runs(case):
    """One run per staff of the case's bar, holding that bar's cell (what `_file_dropped_heads` files onto)."""
    runs = {}
    for sub in case["fates"]:
        p = [int(x) for x in sub.split("/")[1:5]]
        k = E._staff_key(p[0], p[1], p[2])
        run = runs.setdefault(k, types.SimpleNamespace(page=p[0], system=p[1], staff=p[2], cells={}))
        run.cells.setdefault(p[3], types.SimpleNamespace(dropped_heads=[]))
    return runs


def _filed(case, env, by_staff=False):
    with mock.patch.dict(os.environ, env, clear=False):
        rec, runs = _record(case), _runs(case)
        counts = E._file_dropped_heads(rec, runs, dict(case["fates"]))
    if by_staff:
        return counts, {d["sub"]: "staff/%d/%d/%d" % (r.page, r.system, r.staff) for r in runs.values() for c in r.cells.values()
                        for d in c.dropped_heads}
    marked = [d["sub"] for r in runs.values() for c in r.cells.values() for d in c.dropped_heads]
    return counts, marked


#: landing run 11 (2026-12-27): the switch is ON by default; "today's" arm is the switch set explicitly OFF
OFF = {E.REFUSED_HEAD_LEAVES_A_MARK_ENV: "0"}


class TestRefusedHeadLeavesAMark(unittest.TestCase):
    def setUp(self):
        os.environ.pop(E.REFUSED_HEAD_LEAVES_A_MARK_ENV, None)

    def test_switch_is_on_by_default_and_an_explicit_off_works(self):
        self.assertTrue(E.refused_head_leaves_a_mark_enabled())       # landing run 11: ON by default (deny-list)
        for off in ("0", "false", "no", "off"):
            with mock.patch.dict(os.environ, {E.REFUSED_HEAD_LEAVES_A_MARK_ENV: off}):
                self.assertFalse(E.refused_head_leaves_a_mark_enabled(), off)

    def test_unset_marks_no_refused_head(self):
        """The control must be able to fail: unset, none of the four lost heads Sean names is marked (today's file)."""
        for c in _cases():
            _counts, marked = _filed(c, OFF)
            self.assertNotIn(c["sub"], marked, c["what"])

    def test_on_marks_his_lost_heads_and_nothing_else(self):
        for c in _cases():
            counts, marked = _filed(c, ON)
            if c["expected"] == "mark":
                self.assertIn(c["sub"], marked, c["what"])
            else:
                self.assertNotIn(c["sub"], marked, c["what"])

    def test_on_each_silent_case_says_why(self):
        for c in _cases():
            if c["expected"] in ("mark", "not_in_scope", "second_box_on_a_dropped_head"):
                continue
            with mock.patch.dict(os.environ, ON):
                rec = _record(c)
                pb = {}
                for o in c["observations"]:
                    b = (o.get("detail") or {}).get("bbox_page_px") if o["quantity"] == "glyph_box" else None
                    if b:
                        pb.setdefault(o["subject"], (c["page"], [float(x) for x in b]))
                ctx = E._refused_head_context(rec, c["fates"], pb)
                self.assertEqual(E._refused_head_stays_silent(rec, c["sub"], ctx), c["expected"], c["what"])

    def test_relocated_head_marked_in_its_owners_bar_unless_written_there(self):
        cases = _relocated()
        self.assertEqual(len(cases), 3)
        for c in cases:
            own = "staff/" + "/".join(c["sub"].split("/")[1:4])
            _counts, unset = _filed(c, OFF, by_staff=True)
            self.assertEqual(unset.get(c["sub"]), own, c["what"])         # today: the bar of the staff that drew the box
            _counts, on = _filed(c, ON, by_staff=True)
            self.assertEqual(on.get(c["sub"]), c["mark_on"], c["what"])

    def test_one_lost_note_one_word(self):
        """Trumpet 103: the F5 whose value was not read is marked once; the cut piece on its space is the second box on it."""
        c = [c for c in _cases() if c["expected"] == "second_box_on_a_dropped_head"]
        self.assertEqual(len(c), 1)
        counts, marked = _filed(c[0], ON)
        self.assertIn("glyph/3/1/5/5/2", marked)
        self.assertNotIn(c[0]["sub"], marked)
        with mock.patch.object(E, "_refused_head_on_a_marked_head", lambda *a: False):
            _counts, marked = _filed(c[0], ON)
        self.assertIn(c[0]["sub"], marked)          # the control fails without the rule

    def test_scope_of_reasons(self):
        self.assertTrue(E._refused_head_may_be_a_note("not_a_notehead:head_cut_piece"))
        self.assertTrue(E._refused_head_may_be_a_note("not_a_notehead:stem_end_ink_disagrees"))
        for r in ("not_a_notehead:too_narrow", "not_a_notehead:clipped_fragment", "not_a_notehead:claimed_by:clef",
                  "not_a_notehead:on_a_read_meter", "not_a_notehead:belongs_to_a_nearer_staff", "duration_narrowed", "written"):
            self.assertFalse(E._refused_head_may_be_a_note(r), r)

    def test_marks_add_no_note(self):
        """Only the spot list grows: the fates (what was written) are untouched."""
        for c in _all():
            before = dict(c["fates"])
            with mock.patch.dict(os.environ, ON):
                E._file_dropped_heads(_record(c), _runs(c), c["fates"])
            self.assertEqual(before, c["fates"])


if __name__ == "__main__":
    unittest.main()
