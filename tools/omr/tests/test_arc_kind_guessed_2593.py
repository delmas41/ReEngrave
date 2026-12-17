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
