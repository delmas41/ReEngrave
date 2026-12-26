"""ROADMAP 2.593 r5 (STAGED ADJUDICATE, `adjudicators/ownership.py`): an arc end whose head's place is GUESSED decides nothing its other
candidates would not decide too. Real case: Litolff p3 Horns bars 53-54 (Sean: C5 tied to C5). Round 4's read wrote the bar-54 head blue at
D5 (its ink allowed steps 2, 3, 4; the first guess 2) and the arc became a hidden SLUR. Under every candidate the relation is not one thing
-> the kind is unread; the tie's "same pitch" would settle the head (counted for the owner, never applied)."""
import unittest

from tools.omr.staged.adjudicators import ownership as O


def _rel(x, y):           # the two-note rule's relation at one height (both ends near)
    if x is None or y is None:
        return "unread"
    return "same" if x == y else "conflict"


class GuessedArcEnd(unittest.TestCase):
    def test_a_first_guess_never_decides_the_kind(self):
        # bar 53's head read plain at step 3 (C5 in the treble staff, horn in Es); bar 54's guessed among [2, 3, 4], first guess 2
        self.assertEqual(_rel(3, 2), "conflict")                               # the first guess alone: not the same note
        rel, settle = O._relation_over_guesses(_rel, None, [2, 3, 4], 3, 2)
        self.assertEqual(rel, "unread")                                        # the candidates disagree: the kind is not read
        self.assertTrue(settle)                                                # "same pitch" would name step 3: counted only

    def test_every_candidate_agreeing_still_decides(self):
        rel, settle = O._relation_over_guesses(lambda x, y: "different", None, [5, 6], 2, 5)
        self.assertEqual(rel, "different")
        self.assertFalse(settle)

    def test_no_guessed_end_changes_nothing(self):
        self.assertEqual(O._relation_over_guesses(_rel, None, None, 3, 3), (None, None))


if __name__ == "__main__":
    unittest.main()


class GuessedRunMarksBothNotes(unittest.TestCase):
    """EXPORT: Litolff p3 Horns bars 54 -> 55 (Sean: Eb5 tied to Eb5; the flat printed in bar 54 only). With the tie's kind unread at a guessed
    end, bar 55's head was written E5 PLAIN (the flat crosses the barline only through a written tie): the stop of such a run is marked too."""

    def _halves(self, guessed):
        from tools.omr.staged import export as E
        a = {"glyph": "glyph/3/0/4/5/6", "category": "notehead"}
        b = {"glyph": "glyph/3/0/4/6/6", "category": "notehead"}
        run = {"row": 7, "start": a["glyph"], "stop": b["glyph"], "kind_unread": True}
        if guessed:
            run["guessed_end"] = True
        halves = []
        E._register_unread_kind_runs([{"detections": [a]}, {"detections": [b]}], [run], halves)
        return [h["det"]["glyph"] for h in halves]

    def test_a_guessed_run_marks_its_stop_too(self):
        self.assertEqual(self._halves(True), ["glyph/3/0/4/5/6", "glyph/3/0/4/6/6"])

    def test_a_run_unread_for_another_reason_is_unchanged(self):
        self.assertEqual(self._halves(False), ["glyph/3/0/4/5/6"])


class OpenArcNamesEveryChordMember(unittest.TestCase):
    """r6 (`OMR_OPEN_ARC_CHORD_MEMBERS`, built OFF, now default ON; EXPORT): the real run of Litolff p3 Clarinets bars 49 -> 50 (Sean: E4 tied, G4 tied). Its
    left end is unbound (unread ink at the end) with the chord's two heads as candidates, the G4 first; the G4 carries its own written tie,
    so the open mark on it was not drawn and the E4's missing tie was hidden."""
    RUN = {"ordinal": 29, "row": "obs:098980", "status": "abstained", "witnesses": ["glyph/3/0/2/0/3", "glyph/3/0/3/0/1"],
           "home": "staff/3/0/2", "why": "end_unbound",
           "left": {"unbound": "unread_ink_at_end", "candidates": [["glyph/3/0/2/0/7", "glyph/3/0/2/0/7", "glyph/3/0/2/0/9", "glyph/3/0/2/0/7"],
                                                                  "page_stroke:332"], "margin_spaces": -0.973},
           "right": {"head": "glyph/3/0/2/1/7"}}

    def _notes(self, on):
        import os
        from tools.omr.staged import not_dropped as N
        old = os.environ.get(N.OPEN_ARC_CHORD_MEMBERS_ENV)
        os.environ[N.OPEN_ARC_CHORD_MEMBERS_ENV] = "1" if on else "0"
        try:
            return N.open_run_notes(self.RUN)
        finally:
            if old is None:
                os.environ.pop(N.OPEN_ARC_CHORD_MEMBERS_ENV, None)
            else:
                os.environ[N.OPEN_ARC_CHORD_MEMBERS_ENV] = old

    def test_on_the_e4_is_named_too(self):
        self.assertIn(("glyph/3/0/2/0/9", "start"), self._notes(True))

    def test_off_unchanged(self):
        self.assertEqual(self._notes(False), [("glyph/3/0/2/0/7", "start"), ("glyph/3/0/2/1/7", "stop")])


class ClefChangeBarFromItsInk(unittest.TestCase):
    """r6 (`OMR_CLEF_CHANGE_BAR_FROM_ITS_INK`, built OFF, now default ON; EXPORT). The real rows of Brahms p1 Bassoon (staff/1/1/3, ON record of round 6): a
    tenor clef claimed in bar 18 (cell 3) and a bass clef claimed at the end of bar 19 (cell 4, Sean: the clef is in bar 19). No head of
    bar 19 was pitched from the bass clef (the two barline boxes that had carried it in OFF are no heads), so today it is written in bar 20."""
    ROWS = [{"id": "obs:094303", "value": [3240.0, 4894.0, 3314.0, 5017.0],
             "detail": {"source": "clef_pagewide", "cell": 3, "change": True, "kind": "tenor", "family": "C", "line": 4}},
            {"id": "obs:094307", "value": [3917.0, 4928.0, 3986.4, 5004.0],
             "detail": {"source": "clef_pagewide", "cell": 4, "change": True, "kind": "bass", "family": "F", "line": 4}}]
    PITCHES = [{"subject": "glyph/1/1/3/4/0", "reason": "position_and_clef_change", "basis": ["obs:067817", "obs:094303"]},
               {"subject": "glyph/1/1/3/5/1", "reason": "position_and_clef_change", "basis": ["obs:067825", "obs:094307"]},
               {"subject": "glyph/1/1/3/3/2", "reason": "position_and_clef_change", "basis": ["vrd:107570", "obs:094303"]}]

    class _Rec:
        def __init__(self, rows, pitches):
            self._rows, self._p = rows, pitches

        def obs(self, q, key):
            return list(self._rows) if key == "staff/1/1/3" else []

        def verdicts_of(self, q):
            return list(self._p)

    def _bars(self, on):
        import os
        from tools.omr.staged import export as E
        old = os.environ.get(E.CLEF_BAR_FROM_INK_ENV)
        os.environ[E.CLEF_BAR_FROM_INK_ENV] = "1" if on else "0"
        try:
            return E._clef_changes_by_bar(self._Rec(self.ROWS, self.PITCHES), "staff/1/1/3")
        finally:
            if old is None:
                os.environ.pop(E.CLEF_BAR_FROM_INK_ENV, None)
            else:
                os.environ[E.CLEF_BAR_FROM_INK_ENV] = old

    def test_off_the_bass_clef_moves_to_bar_20(self):
        self.assertEqual(self._bars(False), {3: "tenor", 5: "bass"})

    def test_on_each_clef_stands_in_the_bar_of_its_own_ink(self):
        self.assertEqual(self._bars(True), {3: "tenor", 4: "bass"})


class ClefAtItsInkInTheBar(unittest.TestCase):
    """r7 (`OMR_CLEF_CHANGE_BAR_FROM_ITS_INK`, built OFF, now default ON; GATHER files which marks of the clef's bar stand LEFT of its own ink, EXPORT writes the
    clef after the last of them). Real rows of Litolff p2 Bassoons (staff/2/1/3, the round-7 ON record): a tenor clef claimed at the end of bar 35
    (cell 1, a whole-bar rest before it) and a bass clef at the end of bar 37 (cell 3). A clef before a barline announces the next bar: the
    marks before it keep the old clef, the next bar starts in the new one, no pitch moves."""
    ROWS = [{"id": "obs:tenor", "value": [706.6, 2536.3, 754.0, 2608.7],
             "detail": {"source": "clef_pagewide", "cell": 1, "change": True, "kind": "tenor", "family": "C", "line": 4,
                        "ink_left_of_clef": ["glyph/2/1/3/1/0", "glyph/2/1/3/1/4"], "ink_right_of_clef": ["glyph/2/1/3/1/1", "glyph/2/1/3/1/2"]}},
            {"id": "obs:bass", "value": [972.2, 2558.7, 1017.8, 2601.0],
             "detail": {"source": "clef_pagewide", "cell": 3, "change": True, "kind": "bass", "family": "F", "line": 4,
                        "ink_left_of_clef": ["glyph/2/1/3/3/0", "glyph/2/1/3/3/1", "glyph/2/1/3/3/2", "glyph/2/1/3/3/4", "glyph/2/1/3/3/5"],
                        "ink_right_of_clef": []}}]

    def _env(self, on):
        import os
        from tools.omr.staged import export as E
        self._old = os.environ.get(E.CLEF_BAR_FROM_INK_ENV)
        os.environ[E.CLEF_BAR_FROM_INK_ENV] = "1" if on else "0"

    def tearDown(self):
        import os
        from tools.omr.staged import export as E
        if self._old is None:
            os.environ.pop(E.CLEF_BAR_FROM_INK_ENV, None)
        else:
            os.environ[E.CLEF_BAR_FROM_INK_ENV] = self._old

    def _rec(self):
        rows = self.ROWS

        class R:
            def obs(self, q, key):
                return list(rows) if key == "staff/2/1/3" else []

            def verdicts_of(self, q):
                return []
        return R()

    def test_on_the_next_bar_starts_in_the_new_clef(self):
        from tools.omr.staged import export as E
        self._env(True)
        self.assertEqual(E._clef_changes_by_bar(self._rec(), "staff/2/1/3"), {2: "tenor", 4: "bass"})
        mid = E._clef_mid_bars(self._rec(), "staff/2/1/3")
        self.assertEqual(sorted(mid), [1, 3])
        self.assertEqual(mid[1][0], "tenor")

    def test_on_written_after_the_whole_bar_rest_of_bar_35(self):
        import collections
        from tools.omr.staged import export as E
        self._env(True)
        rest = {"kind": "rest", "rest": {"glyph": "glyph/2/1/3/1/0"}, "x_position": 40.0, "duration_beats": 2.0, "duration_type": "half",
                "measure_rest": True}
        self.assertTrue(E.mark_clef_after([rest], E._clef_mid_bars(self._rec(), "staff/2/1/3")[1]))
        out, _ = E._measure_events_xml([rest], 4, collections.Counter())
        text = "\n".join(out)
        self.assertLess(text.index("<rest"), text.index("<clef>"))              # after the rest: bar 35 itself keeps the old clef
        self.assertIn("<sign>C</sign>", text)
        self.assertIn("<line>4</line>", text)

    def test_off_unchanged(self):
        from tools.omr.staged import export as E
        self._env(False)
        self.assertEqual(E._clef_mid_bars(self._rec(), "staff/2/1/3"), {})
        self.assertEqual(E._clef_changes_by_bar(self._rec(), "staff/2/1/3"), {2: "tenor", 4: "bass"})   # no head cites them: the next bar, as before


class ClefAtItsInkInTheBarBrahms(unittest.TestCase):
    """r7, the second publisher: the real rows of Brahms p1 Bassoon (staff/1/1/3, the round-7 ON record). The tenor clef stands INSIDE bar 18
    (cell 3): five heads left of its ink (Ab3 G3 Ab3 Ab3 G3), the Ab4 right of it; the bass clef stands at the end of bar 19 (cell 4, Sean: the
    clef is in bar 19), every head of the bar left of it. Heads are the real glyph ids with their cell-local x."""
    ROWS = [{"id": "obs:094303", "value": [3240.0, 4894.0, 3314.0, 5017.0],
             "detail": {"source": "clef_pagewide", "cell": 3, "change": True, "kind": "tenor", "family": "C", "line": 4,
                        "ink_left_of_clef": ["glyph/1/1/3/3/1", "glyph/1/1/3/3/3", "glyph/1/1/3/3/6", "glyph/1/1/3/3/10", "glyph/1/1/3/3/12"],
                        "ink_right_of_clef": ["glyph/1/1/3/3/2"]}},
            {"id": "obs:094307", "value": [3917.0, 4928.0, 3986.4, 5004.0],
             "detail": {"source": "clef_pagewide", "cell": 4, "change": True, "kind": "bass", "family": "F", "line": 4,
                        "ink_left_of_clef": ["glyph/1/1/3/4/0", "glyph/1/1/3/4/1", "glyph/1/1/3/4/2", "glyph/1/1/3/4/3", "glyph/1/1/3/4/6",
                                             "glyph/1/1/3/4/9"],
                        "ink_right_of_clef": ["glyph/1/1/3/4/11"]}}]
    HEADS_18 = [("glyph/1/1/3/3/1", 155), ("glyph/1/1/3/3/10", 403), ("glyph/1/1/3/3/6", 671), ("glyph/1/1/3/3/3", 1009),
                ("glyph/1/1/3/3/12", 1253), ("glyph/1/1/3/3/2", 1699)]

    def _rec(self):
        rows = self.ROWS

        class R:
            def obs(self, q, key):
                return list(rows) if key == "staff/1/1/3" else []

            def verdicts_of(self, q):
                return []
        return R()

    @staticmethod
    def _events(heads):
        return [{"kind": "note", "noteheads": [{"glyph": g}], "x_position": float(x)} for g, x in heads]

    def test_on_the_next_bar_starts_in_the_new_clef(self):
        from tools.omr.staged import export as E
        self._env(True)
        self.assertEqual(E._clef_changes_by_bar(self._rec(), "staff/1/1/3"), {4: "tenor", 5: "bass"})
        self.assertEqual(sorted(E._clef_mid_bars(self._rec(), "staff/1/1/3")), [3, 4])

    _env = ClefAtItsInkInTheBar._env
    tearDown = ClefAtItsInkInTheBar.tearDown

    def test_on_bar_18_tenor_clef_before_the_ab4(self):
        from tools.omr.staged import export as E
        self._env(True)
        evs = self._events(self.HEADS_18)
        self.assertTrue(E.mark_clef_after(evs, E._clef_mid_bars(self._rec(), "staff/1/1/3")[3]))
        self.assertEqual([e.get("clef_after") for e in evs], [None, None, None, None, "tenor", None])

    def test_off_unchanged(self):
        from tools.omr.staged import export as E
        self._env(False)
        self.assertEqual(E._clef_mid_bars(self._rec(), "staff/1/1/3"), {})
