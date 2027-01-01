"""Reading a computer-made PDF from its own shapes (tools/omr/vectorpdf, ROADMAP 2.758).

The page fixture is real: the positions of every mark on the first music page of Mozart 39 in the Gory
edition (CC BY 3.0). What it should say was read off the print: bars 1-3, and the same bars in the Dover.
"""
import json
import tempfile
import unittest
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path
from unittest import mock
from xml.etree import ElementTree

from tools.omr.vectorpdf import glyphs, marks, music, musicxml, page, parts, route, score

FIXTURE = Path(__file__).parent / "fixtures" / "vectorpdf_mozart39_p2.json"


def real_page(change=None):
    d = json.loads(FIXTURE.read_text())
    if change:
        change(d)
    systems = [page.System([page.Staff(*s) for s in y["staves"]], [page.Barline(*b) for b in y["barlines"]], y["x0"])
               for y in d["systems"]]
    return page.Page(0, [glyphs.Glyph(n, x, y, z, "", 0, tuple(b)) for n, x, y, z, b in d["glyphs"]], systems,
                     [tuple(v) for v in d["vertical"]], [tuple(v) for v in d["ledgers"]],
                     [page.Beam(*b) for b in d["beams"]], [page.Curve(*c) for c in d["curves"]], [],
                     [page.Word(*w) for w in d["words"]], [(k, tuple(b)) for k, b in d["other"]])


def read(change=None):
    p = real_page(change)
    carry = {"clef": {}, "slurs": {}, "ties": {}}
    reader = music.SystemReader(p, p.systems[0], 0, carry)
    bars = reader.read()
    for b in bars:
        music.time_bar(b, F(4), False)
    marks.read_curves(reader, bars, carry)
    marks.read_directions(reader, bars, [])
    return reader, bars


def said(staff_bar):
    return [("+".join(f"{h.letter}{h.octave}{'b' * -h.alter}" for h in e.heads) or "rest", str(e.dur))
            for e in staff_bar.events]


class RealPage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.reader, cls.bars = read()

    def test_every_bar_is_read(self):
        self.assertEqual(len(self.bars), 3)
        self.assertEqual({s.status for b in self.bars for s in b.staves}, {"read"})

    def test_notes_of_the_flute(self):
        self.assertEqual(said(self.bars[0].staves[0]), [("E6b", "2"), ("E5b", "7/4"), ("E5b", "1/4")])

    def test_the_violin_run_with_its_stacked_beams(self):
        run = said(self.bars[1].staves[6])
        self.assertEqual(run[:3], [("G3+E4b", "2"), ("rest", "1/2"), ("B5b", "1/8")])
        self.assertEqual({d for _, d in run[2:]}, {"1/8"})
        self.assertEqual(len(run), 14)

    def test_labels_name_and_transpose(self):
        names = [parts.Part(t) for t in parts.labels(self.reader.page, self.reader.system)]
        self.assertEqual([p.name for p in names],
                         ["Flute", "Clarinet in B♭", "Bassoon", "Horn in E♭", "Trumpet in E♭", "Timpani", "Violin I",
                          "Violin II", "Viola", "Cello and Contrabass"])
        self.assertEqual([p.shift for p in names[1:5]], [-2, 0, -9, 3])
        self.assertEqual(names[5].notes, [("E", -1), ("B", -1)])

    def test_dynamics_stand_under_their_note(self):
        d = [x[:3] for x in self.bars[1].staves[1].directions]
        self.assertEqual(d, [(F(1), "dynamic", "p")])


class WhatItRefuses(unittest.TestCase):
    """The same real page with one mark taken away: the bar must not pass as read."""

    def test_a_missing_note_turns_its_bar_red_or_doubtful(self):
        def drop(d):
            i = next(i for i, g in enumerate(d["glyphs"]) if g[0] == "head_black" and g[2] < 150)
            del d["glyphs"][i]
        _, bars = read(drop)
        self.assertNotEqual(bars[0].staves[0].status, "read")
        self.assertEqual({s.status for s in bars[0].staves[1:]}, {"read"})

    def test_a_missing_beam_is_noticed(self):
        _, bars = read(lambda d: d["beams"].clear())
        self.assertNotEqual(bars[1].staves[6].status, "read")

    def test_an_accidental_after_a_barline_on_one_staff_is_not_a_key_change(self):
        # Mozart 39 Andante, bassoon bar 94: naturals standing clear of their chord were read as a new key.
        d = json.loads(FIXTURE.read_text())
        line = d["systems"][0]["barlines"][0]
        size = next(g[3] for g in d["glyphs"] if g[0] == "head_black")
        shape = glyphs.BANK["natural"][0][:4]

        def add(staves):
            def change(d):
                for s in staves:
                    s = page.Staff(*d["systems"][0]["staves"][s])
                    d["glyphs"].append(["natural", line[4] + 0.3 * s.sp, s.ys[2], size, list(shape)])
            return change
        plain = [s.key for s in read()[1][1].staves]
        self.assertEqual(plain[0], -3)
        self.assertEqual([s.key for s in read(add([0]))[1][1].staves], plain)
        signed = [k for k, key in enumerate(plain) if key and k in (0, 6, 7)]  # treble staves: B is the middle line
        self.assertEqual([s.key for s in read(add(signed))[1][1].staves], plain)  # three staves are still not all

    def test_the_first_notes_own_flat_does_not_join_the_key(self):
        # Mozart 40, Gory, page 37, viola: a flat in the right order, 3.5 spaces after the two of the key.
        staff = page.Staff([0, 1, 2, 3, 4], 0, 100)

        def flat(x, y):
            return mock.Mock(x=x, y=y, left=x, right=x + 0.8, **{}, size=4)
        signs = [flat(3, 2), flat(4.02, 0.5), flat(5.04, 2.5)]  # B, E, A in the treble
        for s in signs:
            s.name = "flat"
        clef = ("G", 4, -2, "clef_g")
        self.assertEqual(music.key_run(signs, staff, clef, [], 0)[1], -3)
        signs[2].x = 7.5
        self.assertEqual(music.key_run(signs, staff, clef, [], 0)[1], -2)

    def test_a_red_bar_writes_no_notes(self):
        bar = self._bar("red")
        self.assertEqual(len(bar.findall("note")), 1)
        self.assertIsNone(bar.find("note/pitch"))
        self.assertEqual(bar.find("note").get("color"), musicxml.RED)

    def test_a_doubtful_bar_is_blue(self):
        self.assertEqual({n.get("color") for n in self._bar("check").findall("note")}, {musicxml.BLUE})

    def _bar(self, status):
        _, bars = read()
        for b in bars:
            b.signature, b.staves = ((4, 4), "common"), b.staves[:1]
        bars[0].staves[0].status = status
        m = score.Movement([parts.Part("Flauta")], bars, numbers=musicxml.bar_numbers(bars))
        return ElementTree.fromstring(musicxml.write(score.Score([m], [], {}), 0)).find("part/measure")


class Rules(unittest.TestCase):
    def test_no_two_known_shapes_can_be_confused(self):
        shapes = [(n, s) for n, all_ in glyphs.BANK.items() for s in all_]
        for (a, s), (b, t) in combinations(shapes, 2):
            if a != b:
                near = max(abs(x - y) for x, y in zip(s[:4], t[:4])) <= 2 * glyphs.TOLERANCE
                self.assertFalse(near and abs(s[4] - t[4]) <= 2 * glyphs.AREA_TOLERANCE, (a, b))
            self.assertEqual(glyphs.name_of(s[:4], s[4]), a)

    def test_an_unknown_shape_is_not_named(self):
        self.assertEqual(glyphs.name_of((0, 0, 999, 999), 500), "unknown")

    def test_two_voices_must_each_fill_the_bar(self):
        def note(x, stem, base):
            return music.Event(x, [object()], F(base), stem=stem)
        good = [note(0, "up", 2), note(0, "down", 1), note(20, "down", 1)]
        self.assertTrue(music.solve(good, F(2)))
        self.assertEqual([e.onset for e in good], [0, 0, 1])
        self.assertFalse(music.solve([note(0, "up", 2), note(0, "down", 1)], F(2)))

    def test_a_packed_note_does_not_join_the_next_notes_stem(self):
        # Mozart 39, Gory, Andante bar 104, violin I: a tight triplet with its stems down. The right edge of each
        # head touches the stem of the next; only the left side is its own.
        def head(left, y):
            g = mock.Mock(left=left, right=left + 1.2, y=y)
            g.name = "head_black"
            return g
        heads = [head(0, 0), head(1.2, -0.5), head(2.4, -1)]
        reader = mock.Mock(stems=[(0, 0, 4), (1.2, -0.5, 4), (2.4, -1, 4)])
        on = music.SystemReader.own_stems(reader, heads, 1)
        self.assertEqual([on[id(h)] for h in heads], [[s] for s in reader.stems])
        # a second in one chord, its lower head pushed to the wrong side, keeps the only stem it has
        pair, reader.stems = [head(0, 0), head(-1.2, 0.5)], [(0, 0, 4)]
        on = music.SystemReader.own_stems(reader, pair, 1)
        self.assertEqual([on[id(h)] for h in pair], [[reader.stems[0]]] * 2)

    def test_bar_numbers_count_a_split_bar_once(self):
        def bar(length):
            b = music.Bar(0, 0, 0, 0, [])
            b.length, b.meter_length = F(length), F(2)
            return b
        self.assertEqual(musicxml.bar_numbers([bar(F(1, 2)), bar(2), bar(F(3, 2)), bar(F(1, 2)), bar(2)]),
                         ["0", "1", "2", "2b", "3"])

    def test_a_flat_written_as_the_letter_b(self):
        self.assertEqual([parts.Part(t).name for t in ("Trompa en Mib", "B♭ Cl.", "Trompa en Sol", "Oboe")],
                         ["Horn in E♭", "Clarinet in B♭", "Horn in G", "Oboe"])

    def test_dynamic_between_staves(self):
        system = page.System([page.Staff([0, 1, 2, 3, 4], 0, 9), page.Staff([14, 15, 16, 17, 18], 0, 9)], [], 0)
        self.assertEqual(marks.staff_of(system, 8, marks.NEXT_STAFF), 0)
        self.assertEqual(marks.staff_of(system, 12.5, marks.NEXT_STAFF), 1)

    def test_a_dynamic_in_the_gap_is_not_given_to_a_staff_with_no_note_there(self):
        # Mozart 40, Gory, printed page 33: a p 0.61 down the gap, a whole note under it, nothing above it.
        above, below = [268.41, 272.66, 276.92, 281.17, 285.42], [332.56, 336.82, 341.07, 345.32, 349.58]
        system = page.System([page.Staff(above, 0, 500), page.Staff(below, 0, 500)], [], 0)

        def mark(name, x, cy):
            return mock.Mock(**{"left": x - 2, "right": x + 2, "cy": cy}, staff=None)
        p, head = mark("p", 365.5, 314.07), mark("head", 367, 324.08)
        head.name = "head_whole"
        reader = mock.Mock(system=system, glyphs=[head], head_staff=lambda h: (h.staff, 0))
        for owner, expected in ((1, 1), (0, 0)):
            head.staff = owner
            self.assertEqual(marks._dynamic_staff(reader, [p]), expected)
        reader.glyphs = []
        self.assertEqual(marks._dynamic_staff(reader, [p]), 0)


class Routing(unittest.TestCase):
    def _made(self, draw):
        import fitz
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        doc = fitz.open()
        draw(doc.new_page(), fitz)
        path = Path(tmp.name) / "made"
        doc.save(str(path))
        return path

    def test_a_scan_goes_to_the_picture_reader_without_a_word(self):
        def scan(p, fitz):
            pix = fitz.Pixmap(fitz.csGRAY, fitz.IRect(0, 0, 60, 80))
            pix.clear_with(200)
            p.insert_image(p.rect, pixmap=pix)
        self.assertEqual(route.can_read(self._made(scan), [0]), (False, ""))

    def test_an_unknown_music_font_goes_to_the_picture_reader_and_says_why(self):
        def lines(p, fitz):
            for i in range(80):
                p.draw_line((50, 50 + 5 * i), (500, 50 + 5 * i))
        ok, why = route.can_read(self._made(lines), [0])
        self.assertFalse(ok)
        self.assertIn("music font", why)

    def _command(self, *extra, can=(True, "x")):
        from tools.omr.staged import __main__ as cli
        from tools.omr.staged import pipeline
        with mock.patch.object(route, "can_read", return_value=can) as asked, \
                mock.patch.object(route, "run", return_value=0) as shapes, \
                mock.patch.object(pipeline, "run_staged", side_effect=InterruptedError) as picture:
            try:
                cli.main(["a score", "--no-roster", *extra])
            except InterruptedError:
                pass
        return asked.called, shapes.called, picture.called

    def test_the_normal_command_sends_it_to_this_reader(self):
        self.assertEqual(self._command(), (True, True, False))

    def test_everything_else_still_goes_to_the_picture_reader(self):
        self.assertEqual(self._command(can=(False, "")), (True, False, True))
        self.assertEqual(self._command("--as-picture"), (False, False, True))
        self.assertEqual(self._command("--through", "gather"), (False, False, True))



class DynamicMarks(unittest.TestCase):
    def _marks(self, *letters):
        from types import SimpleNamespace as NS
        got = marks._dynamic_marks([NS(name=n, left=a, right=b, y=y) for n, a, b, y in letters], 5.0)
        return ["".join(music.DYNAMICS[g.name] for g in grp) for grp in got]

    def test_mf_and_the_p_tucked_under_it_are_mfp(self):  # minuet, bar 9, as the source draws it
        self.assertEqual(self._marks(("dyn_mf", 117.6, 132.3, 562.9), ("dyn_p", 127.9, 136.5, 562.9)), ["mfp"])

    def test_a_p_and_an_ff_at_two_ends_of_a_line_are_two_marks(self):
        self.assertEqual(self._marks(("dyn_p", 391.2, 399.8, 566.2), ("dyn_ff", 72.8, 86.3, 567.2)), ["ff", "p"])


class TwoPlayersOnOneHead(unittest.TestCase):
    """Andante, horns, bars 54-57: one written C held by both, a curve over it and a curve under it."""

    def _bar(self, x):
        from types import SimpleNamespace as NS
        g = NS(left=x, right=x + 6, y=100.0)
        return [music.Event(x, [music.Head(g, -6, "C", 4)], F(2), stem=s, onset=F(0)) for s in ("up", "down")]

    def _curve(self, x0, x1, y):
        from types import SimpleNamespace as NS
        return NS(x0=x0, x1=x1, y0=y, y1=y, over=y < 100)

    def test_both_curves_are_ties(self):
        a, b, taken = self._bar(50.0), self._bar(150.0), []
        got = [marks._tie(self._curve(57, 149, y), [a + b], 5.0, 400.0, taken, {"ties": {}}) for y in (97, 103)]
        self.assertEqual(got, [True, True])
        self.assertTrue(all(e.heads[0].tie_start for e in a) and all(e.heads[0].tie_stop for e in b))
        self.assertFalse(marks._tie(self._curve(57, 149, 103), [a + b], 5.0, 400.0, taken, {"ties": {}}))  # never a third

    def test_one_curve_holds_only_the_player_who_goes_on(self):  # movement I, bassoons, bars 11-12: E flat, then E flat over C
        for y, mine in ((97, "up"), (103, "down")):
            a, b = self._bar(50.0), self._bar(150.0)[:1]
            self.assertTrue(marks._tie(self._curve(57, 149, y), [a + b], 5.0, 400.0, [], {"ties": {}}))
            self.assertEqual([e.stem for e in a if e.heads[0].tie_start], [mine])
            self.assertTrue(b[0].heads[0].tie_stop)

    def test_one_curve_over_a_line_end_too(self):  # bars 10-11
        a, b, carry = self._bar(380.0), self._bar(60.0)[:1], {"ties": {}}
        for curve, row in ((self._curve(387, 399, 97), a), (self._curve(50, 59, 97), b)):
            self.assertTrue(marks._tie(curve, [row], 5.0, 400.0, [], carry))
        self.assertEqual([e.stem for e in a if e.heads[0].tie_start], ["up"])

    def test_a_curve_from_a_note_of_this_line_did_not_come_from_the_line_above(self):  # K. 459, I, oboes, bar 305
        up = self._bar(380.0)[:1]
        first, then, carry = self._bar(60.0)[0], self._bar(150.0)[0], {"ties": {}}
        first.heads[0].step, first.heads[0].letter = -7, "B"
        self.assertTrue(marks._tie(self._curve(387, 399, 97), [up], 5.0, 400.0, [], carry))
        self.assertFalse(marks._tie(self._curve(64, 149, 97), [[first, then]], 5.0, 400.0, [], carry))

    def test_both_are_held_over_a_line_end(self):
        a, b, carry = self._bar(380.0), self._bar(60.0), {"ties": {}}
        got, taken = [], []
        for y in (97, 103):
            got.append(marks._tie(self._curve(387, 399, y), [a], 5.0, 400.0, taken, carry))
        taken = []
        for y in (97, 103):
            got.append(marks._tie(self._curve(50, 59, y), [b], 5.0, 400.0, taken, carry))
        self.assertEqual((got, carry["ties"][0]), ([True] * 4, []))
        self.assertTrue(all(e.heads[0].tie_start for e in a) and all(e.heads[0].tie_stop for e in b))


class AcrossBars(unittest.TestCase):
    def _movement(self, *events):
        from types import SimpleNamespace as NS
        return NS(parts=[0], bars=[NS(staves=[NS(events=[e])]) for e in events])

    def _note(self, letter, alter, *marked, **ties):
        head = music.Head(None, 0, letter, 4, alter, **ties)
        return music.Event(0.0, [head], F(2), stem="down", onset=F(0), marks=list(marked))

    def test_a_curve_to_another_pitch_is_a_slur(self):
        a, b = self._note("F", 1, tie_start=True), self._note("F", 0, tie_stop=True)
        score._curves_between_two_pitches(self._movement(a, b))
        self.assertFalse(a.heads[0].tie_start or b.heads[0].tie_stop)
        self.assertEqual([s.stop for s in a.slurs], [b])

    def test_a_curve_to_the_same_pitch_stays_a_tie(self):
        a, b = self._note("F", 1, tie_start=True), self._note("F", 1, tie_stop=True)
        score._curves_between_two_pitches(self._movement(a, b))
        self.assertTrue(a.heads[0].tie_start and b.heads[0].tie_stop)
        self.assertEqual(a.slurs, [])

    def test_a_trill_line_goes_on_over_a_line_end(self):
        a = self._note("B", -1, "trill", "wave_start", "wave_stop")
        b = self._note("B", -1, "wave_start", "wave_stop")
        score._trills_over_a_line_end(self._movement(a, b))
        self.assertEqual((a.marks, b.marks), (["trill", "wave_start"], ["wave_stop"]))

    def test_the_engraved_line_runs_to_the_end_of_its_last_note(self):
        for kind in ("Trill", "Text"):
            self.assertEqual(route._trills_to_their_end(f"es2 ~ \\stop{kind}Span | es4"),
                             f"es2 ~ <>\\stop{kind}Span | es4")

    def test_a_tie_waits_only_where_a_players_line_ends(self):  # finale, second clarinet, bar 149
        self.assertEqual(route._ties_past_the_other_player("\\stemDown bes2 ~ s2*17 |"),
                         "\\set Staff.tieWaitForNote = ##t \\stemDown bes2 ~ \\unset Staff.tieWaitForNote s2*17 |")
        for held in ("\\stemDown bes2 ~ | % 150\n \\stemDown bes2", "\\stemDown <g es'>4 ~ \\stemDown g4 s2"):
            self.assertEqual(route._ties_past_the_other_player(held), held)

    def test_a_new_trill_is_a_new_line(self):
        a = self._note("B", -1, "trill", "wave_start", "wave_stop")
        b = self._note("B", -1, "trill", "wave_start", "wave_stop")
        score._trills_over_a_line_end(self._movement(a, b))
        self.assertIn("wave_stop", a.marks)
        self.assertIn("wave_start", b.marks)


if __name__ == "__main__":
    unittest.main()
