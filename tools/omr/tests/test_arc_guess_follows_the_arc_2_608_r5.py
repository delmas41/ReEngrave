"""ROADMAP 2.608 r5 fix: a guessed arc end is written blue on THE ARC'S OWN `<slur>`, not on the first slur of its side. Real case (fixture): Brahms
p1 Viola bar 18 -- two arcs start over one C4 (a short inner slur to the natural B3, read; a longer outer slur to the last B3, its left end a GUESS).
Before the fix the blue went on slur number 1 (the inner arc, read plain) and the guessed outer slur's own start stayed plain. The mirror case: two
arcs STOP on one note and the guessed one is the later-started. STAGED export only (no library, weights or pdf)."""
import collections
import copy
import json
import pathlib
import re
import unittest

from tools.omr import export as _legacy
from tools.omr.staged import export as E

FX = json.loads((pathlib.Path(__file__).parent / "fixtures" / "arc_guess_two_slurs_2_608_r5.json").read_text())
RUN = FX["run"]


def _det(glyph, x):
    return {"glyph": glyph, "category": "notehead", "bbox_page": [x, 100.0, 10.0, 8.0]}


def _slurs(xml):
    """Sorted `[(number, type, colour or None)]` of every `<slur>` element in the note text."""
    out = []
    for m in re.finditer(r"<slur ([^>]*)/>", xml):
        a = dict(re.findall(r'([\w-]+)="([^"]*)"', m.group(1)))
        out.append((int(a["number"]), a["type"], a.get("color")))
    return sorted(out)


def _write(head, pitch):
    """The note as the exporter writes it: the legacy writer with the head's slurs, then the guess marking with the arc numbers kept on the note."""
    xml = _legacy._mxl_note(pitch, "", "eighth", 0, 2, 4, is_chord=False, is_rest=False, indent="      ", voice=1, slur_states=head.get("slur_states"))
    runs = E.note_slur_runs(head, [head]) if hasattr(E, "note_slur_runs") else None
    return E.mark_guessed_note_xml(xml, head.get("guess"), runs) if runs is not None else E.mark_guessed_note_xml(xml, head.get("guess"))


def _outer_span(dets, start, stop):
    """The guessed arc's span as `_page_bound_slur_spans` builds it from the page run (its curve `page_arc/<row>`), over `dets` in one bar."""
    spans = E._page_bound_slur_spans([{"detections": dets}], {"page_arc/" + RUN: {"start": start["glyph"], "stop": stop["glyph"], "pieces": 1}},
                                     {}, set(), set(), collections.Counter())
    assert len(spans) == 1
    return spans[0]


def _number(spans):
    tag = getattr(E, "_tag_slur_run_number", None)
    for number, (_a, _b, first, last) in _legacy._number_spans(spans, _legacy._MAX_SLUR_NUMBER):
        first.setdefault("slur_states", []).append((number, "start"))
        last.setdefault("slur_states", []).append((number, "stop"))
        if tag is not None:
            tag(number, first, last)


class GuessedArcEndFollowsTheArc(unittest.TestCase):
    def test_two_arcs_start_on_one_note_the_blue_is_on_the_guessed_arcs_start(self):
        c4, inner, outer = _det(FX["c4"], 100), _det(FX["b3_inner"], 140), _det(FX["b3_outer"], 180)
        inner_span = ((0, 105.0), (0, 145.0), c4, inner)                       # the short arc, read plain
        _number([inner_span, _outer_span([c4, inner, outer], c4, outer)])       # inner is number 1, the longer outer arc number 2
        c4["guess"], outer["guess"] = copy.deepcopy(FX["guess_start"]), copy.deepcopy(FX["guess_stop"])
        blue = E.GUESS_COLOR
        self.assertEqual(_slurs(_write(c4, "C4")), [(1, "start", None), (2, "start", blue)])      # the OUTER arc's start, never the inner's
        self.assertEqual(_slurs(_write(inner, "B3")), [(1, "stop", None)])                         # the read arc's end stays plain
        self.assertEqual(_slurs(_write(outer, "B3")), [(2, "stop", blue)])
        self.assertIn('id="rg-arc-guess-%s-start"' % re.sub(r"[^A-Za-z0-9_.-]", "", RUN), _write(c4, "C4").split("number=\"2\"")[0].rsplit("<slur", 1)[1])

    def test_two_arcs_stop_on_one_note_the_blue_is_on_the_guessed_arcs_stop(self):
        # the mirror: a read arc p..z and a guessed arc q..z (q after p) both stop on z
        p, q, z = _det("glyph/p", 100), _det("glyph/q", 140), _det("glyph/z", 180)
        read_span = ((0, 105.0), (0, 185.0), p, z)
        _number([read_span, _outer_span([p, q, z], q, z)])
        q["guess"], z["guess"] = copy.deepcopy(FX["guess_start"]), copy.deepcopy(FX["guess_stop"])
        blue = E.GUESS_COLOR
        self.assertEqual(_slurs(_write(p, "C4")), [(1, "start", None)])
        self.assertEqual(_slurs(_write(q, "C4")), [(2, "start", blue)])
        self.assertEqual(_slurs(_write(z, "B3")), [(1, "stop", None), (2, "stop", blue)])


class ScorerColoursTheArcNotTheNote(unittest.TestCase):
    def test_a_slur_is_blue_by_its_own_number_not_by_the_note_it_starts_on(self):
        """`bar_truth._written_slurs` on the slur ends of Viola bar 18 as the fixed file writes them: the guessed outer arc (number 2) is blue, the read
        inner arc (number 1) starting on the same C4 is not."""
        from tools.omr.staged import bar_truth as B
        ends = [dict(type="start", number="1", t=1.0, voice="1", pitch="C4"), dict(type="start", number="2", t=1.0, voice="1", pitch="C4", blue=True),
                dict(type="stop", number="1", t=1.5, voice="1", pitch="B3"), dict(type="stop", number="2", t=2.0, voice="1", pitch="B3", blue=True)]
        out = B._written_slurs([{"kinds_complete": ["marks"]}], [{"slur_ends": ends}])
        self.assertEqual(sorted((o["stop"][1], bool(o.get("blue"))) for o in out), [(1.5, False), (2.0, True)])


if __name__ == "__main__":
    unittest.main()
