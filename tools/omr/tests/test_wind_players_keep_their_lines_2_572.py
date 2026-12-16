"""ROADMAP 2.572 (flag `OMR_WIND_PLAYERS_KEEP_THEIR_LINES`, default OFF): on a woodwind or brass staff of two players, a note printed at
a beat where the other player's REST is printed belongs to one player -- its stem's (up the upper, down the lower) -- and the rest to the
other (STAGED ADJUDICATE `adjudicate_voices`, reason `players_apart_at_a_rest`). Every other lone note is NOT given a player by its stem:
where the line goes back to one, it is both players' unison (Sean 2026-12-16: "when it goes back to a single line, it is implied unison
unless there is an A1 or a 1.").

The rows are the REAL rows of Brahms op. 73 p1 Clarinet bar 10 (cell 1/0/2/2; his truth "Bb4/2.~ || r/8 G4/4~ G4/4.~"): the stems,
written values and page places of glyphs 10 (Bb4, up), 2 (eighth rest), 4 and 3 (G4, G4, down) copied from the saved record
`read3/on/brahms.on.gathered.record.json` re-adjudicated on lane-2.572. Each control fails when its fact is taken away.
"""
from __future__ import annotations

import os
import unittest

from tools.omr.staged import adjudicate
from tools.omr.staged import adjudicators  # noqa: F401  registers them
from tools.omr.staged import record as R
from tools.omr.staged import export as E
from tools.omr.staged.adjudicators import rhythm
from tools.omr.staged.record import Log, Outcome, Q, READERS, Verdict

FLAG = rhythm.WIND_PLAYERS_KEEP_THEIR_LINES_ENV
CELL = R.cell(0, 0, 0, 0)
STAFF = R.staff(0, 0, 0)
SYSTEM = R.system(0, 0)

# glyph -> (class, cell box, page box, stem, beats) -- Brahms p1 Clarinet bar 10, real rows
CLARINET_10 = {
    10: ("noteheadHalfOnLine", (188, 526, 159, 117), (2540, 1081, 2583, 1113), "up", 3.0),
    2: ("rest8th", (208, 702, 114, 194), (2545, 1129, 2577, 1182), None, 0.5),
    4: ("noteheadBlackOnLine", (495, 631, 143, 121), (2624, 1110, 2663, 1143), "down", 1.0),
    3: ("noteheadBlackOnLine", (985, 631, 141, 121), (2759, 1110, 2798, 1143), "down", 1.5),
}


def _v(log, sub, q, value, reason="t", outcome=Outcome.DECIDED):
    return log.record(Verdict(id=log._next_id("vrd"), subject=sub, quantity=q, outcome=outcome, value=value,
                              decider="test", reason=reason, detail={}, candidates=()))


def _bar(rows, *, instrument="Clarinet", family="woodwind", drop=(), undecide=()):
    log = Log()
    log.observe(STAFF, Q.STAFF_SPACING, 27.5, reader=READERS.GEOMETRY, frame="page")
    for gi, (cls, box, page, stem, beats) in rows.items():
        if gi in drop:
            continue
        g = R.glyph(0, 0, 0, 0, gi)
        rest = cls.startswith("rest")
        log.observe(g, Q.REST if rest else Q.NOTEHEAD_CLASS, cls, reader=READERS.DETECTOR, frame="cell:0", score=0.9)
        log.observe(g, Q.GLYPH_BOX, (cls,) + tuple(box), reader=READERS.DETECTOR, frame="cell:0", score=0.9,
                    category="rest" if rest else "notehead", bbox_page_px=list(page))
    log.freeze()
    if instrument:
        _v(log, STAFF, Q.INSTRUMENT, {"name": instrument, "family": family})
    _v(log, SYSTEM, Q.METER, {"numerator": 6, "denominator": 8, "raw": "6/8"})
    for gi, (cls, box, page, stem, beats) in rows.items():
        if gi in drop:
            continue
        g = R.glyph(0, 0, 0, 0, gi)
        if stem and gi not in undecide:
            _v(log, g, Q.STEM_DIRECTION, stem)
        _v(log, g, Q.DURATION, {"beats": beats, "written": beats, "dots": 1 if beats in (1.5, 3.0) else 0,
                                **({"is_rest": True} if cls.startswith("rest") else {})})
    adjudicate._ensure_decisions()
    adjudicate.run(log, order=(Q.EVENT, Q.VOICES))
    return log


def _voices(log):
    return log.verdict(Q.VOICES, CELL)


class _Flag(unittest.TestCase):
    ON = True

    def setUp(self):
        self._old = os.environ.get(FLAG)
        os.environ[FLAG] = "1" if self.ON else "0"

    def tearDown(self):
        if self._old is None:
            os.environ.pop(FLAG, None)
        else:
            os.environ[FLAG] = self._old


class TestTheNoteAtTheOtherPlayersRest(_Flag):
    def test_the_up_stem_note_over_the_printed_rest_is_the_upper_player(self):
        v = _voices(_bar(CLARINET_10))
        self.assertEqual(v.reason, rhythm.PLAYERS_APART_AT_A_REST)
        self.assertEqual(v.value["n_voices"], 2)
        self.assertEqual(v.value["players_at_a_rest"], {"10": 0})          # Bb4: the upper player, named by the page
        self.assertEqual({str(k): w for k, w in v.value["rests_displaced_by_position"].items()}, {"2": "lower"})   # the rest is the lower player's
        upper, lower = (set(s) for s in v.value["voices"])
        self.assertIn(10, upper)
        self.assertTrue({3, 4} <= lower and 10 not in lower)

    def test_drop_the_rest_and_the_rule_says_nothing(self):
        v = _voices(_bar(CLARINET_10, drop=(2,)))
        self.assertNotEqual(v.reason, rhythm.PLAYERS_APART_AT_A_REST)
        self.assertNotIn("players_at_a_rest", v.value or {})

    def test_undecide_the_stem_and_the_note_is_not_given_a_player(self):
        v = _voices(_bar(CLARINET_10, undecide=(10,)))
        self.assertNotEqual(v.reason, rhythm.PLAYERS_APART_AT_A_REST)
        self.assertNotIn("players_at_a_rest", v.value or {})

    def test_never_on_a_string_staff(self):
        v = _voices(_bar(CLARINET_10, instrument="Violin", family="strings"))
        self.assertNotEqual(v.reason, rhythm.PLAYERS_APART_AT_A_REST)

    def test_never_on_an_unknown_instrument(self):
        v = _voices(_bar(CLARINET_10, instrument=None))
        self.assertNotEqual(v.reason, rhythm.PLAYERS_APART_AT_A_REST)

    def test_a_lone_note_with_no_rest_beside_it_is_not_named(self):
        """Unison (Sean 2026-11-19, 2026-12-16): one mark printed at the beat speaks for both -- the G4s stand where no rest of the upper
        player is printed, so the record names only the Bb4."""
        v = _voices(_bar(CLARINET_10))
        named = set(v.value["players_at_a_rest"])
        self.assertFalse(named & {"3", "4"})


class TestOffChangesNothing(_Flag):
    ON = False

    def test_off_the_rest_rule_never_fires(self):
        v = _voices(_bar(CLARINET_10))
        self.assertNotEqual(v.reason, rhythm.PLAYERS_APART_AT_A_REST)
        self.assertNotIn("players_at_a_rest", v.value or {})


def _ev(gi, x, y):
    return {"kind": "chord", "x_position": x, "noteheads": [{"glyph": "glyph/0/0/0/0/%d" % gi, "bbox": [x, y, 20, 16]}]}


class TestExportGivesALoneNoteOnlyThePlayerThePageNames(_Flag):
    """`_wind_lower_events` with the record's named players: a lone note at the other's rest goes to its player; a lone note the page
    does not name is marked to take the line free at its place (unison where both are free) -- never its stem's player."""

    def test_a_named_lower_note_is_lower_and_an_unnamed_one_is_left_to_time(self):
        a, b, c = _ev(1, 100, 50), _ev(2, 200, 60), _ev(3, 300, 55)
        lower = E._wind_lower_events([a, b, c], {2: 1, 1: 0})
        self.assertEqual([id(e) for e in lower], [id(b)])
        self.assertTrue(c.get(E.PLAYER_NOT_NAMED))
        self.assertFalse(a.get(E.PLAYER_NOT_NAMED) or b.get(E.PLAYER_NOT_NAMED))

    def test_without_the_record_nothing_is_named(self):
        a, b = _ev(1, 100, 50), _ev(2, 200, 60)
        self.assertIsNone(E._wind_lower_events([a, b], None))
        self.assertFalse(a.get(E.PLAYER_NOT_NAMED) or b.get(E.PLAYER_NOT_NAMED))


if __name__ == "__main__":
    unittest.main()


class _Rec:
    """The one `Q.VOICES` row the exporter reads, as the record holds it."""

    def __init__(self, verdict):
        self._v = verdict

    def verdict(self, quantity, key):
        return self._v if quantity == Q.VOICES and key == self._v["subject"] else None


#: The REAL `Q.VOICES` row of Brahms p1 Clarinet bar 10 (cell 1/0/2/2), lane-2.572 re-adjudicated record, rest flag on.
CLARINET_10_VOICES = {"subject": "cell/1/0/2/2", "outcome": "decided", "reason": "players_apart_at_a_rest",
                      "value": {"n_voices": 2, "voices": [[9, 10, 13, 15, 19, 21, 24], [2, 3, 4, 9, 13]], "rests_in_every_voice": [9, 13],
                                "rests_displaced_by_position": {"2": "lower"}, "players_at_a_rest": {"10": 0}}}


class TestKeepTwoLinesGivesEveryNoteItsStreamsPlayer(unittest.TestCase):
    """`OMR_WIND_BARS_KEEP_TWO_LINES` (2.572 r2 form): every note the record put in one stream is that stream's player -- the G4s
    (glyphs 3, 4) go to the lower line though no rest of the upper player is printed at their beats. Without it only the Bb4 (glyph 10,
    over the printed rest) is named. Fails when the r2 form's mapping is taken out."""

    def setUp(self):
        self._old = {k: os.environ.get(k) for k in (FLAG, rhythm.WIND_BARS_KEEP_TWO_LINES_ENV)}

    def tearDown(self):
        for k, v in self._old.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v

    def _players(self, keep):
        os.environ[FLAG] = "1"
        os.environ[rhythm.WIND_BARS_KEEP_TWO_LINES_ENV] = "1" if keep else "0"
        import types
        run = types.SimpleNamespace(page=1, system=0, staff=2)
        return E._recorded_players(_Rec(CLARINET_10_VOICES), run, 2)

    def test_on_every_lone_note_has_its_streams_player(self):
        p = self._players(True)
        self.assertEqual((p[10], p[3], p[4]), (0, 1, 1))

    def test_off_only_the_note_at_the_printed_rest_is_named(self):
        self.assertEqual(self._players(False), {10: 0})
