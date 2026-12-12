"""ROADMAP 2.443 -- the doubt is held where it lies (STAGED EXPORT, 2.89's hold, `OMR_DOUBT_HELD_WHERE_IT_LIES`, default OFF).

THE RULE, as a musician says it: when the notes printed together disagree on their length, a mark standing on a dynamic letter or a whole
rest, or a length we only guessed, is held alone; a note read plainly beside it is written on its own reading, never lost for its
neighbour's doubt. NEVER: where every head stands on a known stem the group is held as before (one wind stem shares one length; two stems
are two voices); plain readings that disagree are held whole; a head whose staff is decided by nearness alone stays held; and nothing is
parted where a written head would stand on a held head's box (2.333 marks a held head only where no written head stands on it).

CAUSE (census of the 20261210-night records re-adjudicated on this tree): of the notes ADJUDICATE decided that never reach the file, the
largest EXPORT share is 2.89's hold (`chord_value_undecided`, Litolff 25 decided notes, 8 of them halves): when two heads at one place
disagree, every head of the group is held, the plainly read one with the doubtful one.

Real marks (fixture `doubt_held_where_it_lies_2_443.json.gz`: each bar's detections exactly as 2.89 sees them on the Litolff record, with the
page's letter and whole-rest boxes and its `glyph_owner` verdicts). FAIL OFF / PASS ON (written ON, held OFF; our crop look: real notes on
the print): 11/1/3/8/5 (a half; the head beside it, a hollow head read a guessed quarter, held), 4/1/7/4/2 (the missing eighth of a beamed
four, beside a box on the "pp"). NEVER (held OFF and ON): the guessed heads themselves, the box on the "pp", 12/0/2/5/10 (the upper head of
the staff below's half-note chord, filed to this staff by distance: our print check of the first page read), 14/0/4/8/1 (a quarter whose
box stands on the held guessed half's box: writing it hid the half's mark in the first page read), 16/0/0/2 and 14/0/4/4 (plain readings
that disagree), 15/0/0/9 and 6/0/8/0 (every head on a known stem).
"""
from __future__ import annotations

import gzip
import json
import os
import pathlib
import unittest
from unittest import mock

from tools.omr.staged import export as E
from tools.omr.staged import staff_family as SF
from tools.omr.staged.record import Q

FX = json.loads(gzip.decompress((pathlib.Path(__file__).parent / "fixtures" / "doubt_held_where_it_lies_2_443.json.gz").read_bytes()))
FLAG = E.DOUBT_HELD_WHERE_IT_LIES_ENV

#: written ON, held OFF (real notes on the print)
FREED = {"litolff|11/1/3/8": ["glyph/11/1/3/8/5"], "litolff|4/1/7/4": ["glyph/4/1/7/4/2"]}
#: held OFF and ON
NEVER = {"litolff|11/1/3/8": ["glyph/11/1/3/8/3"], "litolff|12/0/2/5": ["glyph/12/0/2/5/0", "glyph/12/0/2/5/3", "glyph/12/0/2/5/10"],
         "litolff|14/0/4/8": ["glyph/14/0/4/8/3", "glyph/14/0/4/8/1"], "litolff|4/1/7/4": ["glyph/4/1/7/4/18"],
         "litolff|16/0/0/2": ["glyph/16/0/0/2/10", "glyph/16/0/0/2/12"], "litolff|14/0/4/4": ["glyph/14/0/4/4/0", "glyph/14/0/4/4/3"],
         "litolff|15/0/0/9": ["glyph/15/0/0/9/2", "glyph/15/0/0/9/6", "glyph/15/0/0/9/7"],
         "litolff|6/0/8/0": ["glyph/6/0/8/0/17", "glyph/6/0/8/0/2"]}


class _Rec:
    """The page's glyph boxes, all 2.314 rule C reads (`_head_touches_a_letter_or_whole_rest`)."""

    def __init__(self, rows, owners):
        self._rows = rows
        self._owners = owners

    def obs_of(self, q):
        return list(self._rows) if q == Q.GLYPH_BOX else []

    def obs(self, q, sub):
        return [o for o in self._rows if o["subject"] == sub] if q == Q.GLYPH_BOX else []

    def verdict(self, q, sub):
        return self._owners.get(sub) if q == Q.GLYPH_OWNER else None


def held(key: str, on: bool) -> set:
    bar = FX[key]
    page, system, staff, ci = (int(v) for v in key.split("|")[1].split("/"))
    cell = E.Cell(page, system, staff, ci, detections=json.loads(json.dumps(bar["detections"])))
    cell.two_stems_declined = bar["two_stems_declined"]
    run = E.StaffRun(key="staff/%d/%d/%d" % (page, system, staff), page=page, system=system, staff=staff, cells={ci: cell})
    with mock.patch.dict(os.environ, {FLAG: "1" if on else "0", "OMR_CHORD_BY_STEM_INK": "1"}), \
            mock.patch.object(SF, "families_of_record", lambda rec, keys: {run.key: {"family": bar["family"]}}):
        removed = E._chords_whose_value_would_be_voted({run.key: run}, rec=_Rec(bar["glyph_boxes"], bar["glyph_owner"]), stats={})
    return {d.get("glyph") for d in removed}


class DoubtHeldWhereItLies(unittest.TestCase):

    def test_flag_default_off(self):
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop(FLAG, None)
            self.assertFalse(E.doubt_held_where_it_lies_enabled())

    def test_plain_note_beside_a_doubt_is_held_off(self):
        for key, glyphs in FREED.items():
            for g in glyphs:
                self.assertIn(g, held(key, on=False), key)

    def test_plain_note_beside_a_doubt_is_written_on(self):
        for key, glyphs in FREED.items():
            for g in glyphs:
                self.assertNotIn(g, held(key, on=True), key)

    def test_never_cases_stay_held(self):
        for key, glyphs in NEVER.items():
            off, on = held(key, on=False), held(key, on=True)
            for g in glyphs:
                self.assertIn(g, off, key)
                self.assertIn(g, on, key)

    def test_each_never_rule_can_fail(self):
        # the nearness rule and the hidden-mark rule each hold a real case: removed, that case is freed
        with mock.patch.object(E, "_staff_by_nearness_alone", lambda rec, sub: False):
            self.assertNotIn("glyph/12/0/2/5/10", held("litolff|12/0/2/5", on=True))
        with mock.patch.object(E, "_a_written_head_would_hide_a_held_one", lambda rec, heads, h: False):
            self.assertNotIn("glyph/14/0/4/8/1", held("litolff|14/0/4/8", on=True))
        with mock.patch.object(E, "_head_touches_a_letter_or_whole_rest", lambda rec, sub: None):
            self.assertIn("glyph/4/1/7/4/2", held("litolff|4/1/7/4", on=True))

    def test_only_the_freed_heads_change(self):
        for key in FX:
            off, on = held(key, on=False), held(key, on=True)
            self.assertEqual(off - on, set(FREED.get(key, ())), key)
            self.assertEqual(on - off, set(), key)


if __name__ == "__main__":
    unittest.main()
