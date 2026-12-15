"""ROADMAP 2.526: Sean's judged answers scored on the EXPORTED FILE (`judged score-file`), and the control that can fail.

The fixtures are REAL (CLAUDE.md rule 7): `data/judged_file_2_526/export_bars.xml` is the ten part-measures of the 20261213-night Litolff export
(`rank/litolff.tag-all.musicxml`, traced: every note carries its `rg` stamp) that Sean's judged tiles sit on; `rows.json` is those ten tiles
copied VERBATIM from `benchmarks/acceptance/judged-tiles.json`; `boxes.json` is the page box of each stamp (the arm's `.symbols.json`). Nothing
is drawn by hand. The tiles (item / tile -> Sean's words):

  2.70-review / 1       "Half note"          a written value     Litolff p6, glyph/6/0/1/11/2
  2.181-review / 8      "eighth rest"        a rest              p13, glyph/13/1/1/8/2
  2.98-review / 1       "whole rest"         the whole-bar rest  cell/3/0/6/13 (a bar, stamped by its cell)
  2.164-review / 10     "Tie" (not a note)   not a note          p3, nothing pitched is written from that ink
  2.347-leaves / 1      "a notehead ..."     is a note           p10, glyph/10/1/9/0/5
  2.250-tiles / 1, 4, 5 "tie"                arc kind            p2 and p10 (tile 5 sits on a note with no arc of its own)
  p7-tie-question / 1   "Yes" (a tie)        arc kind            p7
  2.145-review / 11     "4 rest"             a TILE WINDOW: no place, never right

One planted fault per kind turns the matching answer: a note dropped (right -> not written), a value changed (right -> wrong), a tie turned into
a slur (right -> wrong), a note written from ink he says is no note (right -> wrong), a rest changed to a note (right -> wrong).
"""
import json
import pathlib
import unittest

from tools.omr.staged import judged as J
from tools.omr.staged import judged_file as F

D = pathlib.Path(__file__).resolve().parent / "data" / "judged_file_2_526"
UNIT = 15.75


def _load():
    rows = json.loads((D / "rows.json").read_text())
    boxes = json.loads((D / "boxes.json").read_text())
    return dict(tiles=rows), boxes, (D / "export_bars.xml").read_text()


IDX, BOXES, XML = _load()


def score(xml, boxes=None):
    rep = F.score_view(F.read_view(xml, boxes or BOXES), IDX, "litolff", UNIT)
    return {(t["item"], t["tile"]): t for t in rep["rows"]}, rep


BASE, BASE_REP = score(XML)
T_VALUE, T_REST, T_WHOLE = ("2.70-review", "1"), ("2.181-review", "8"), ("2.98-review", "1")
T_NOTE, T_ISNOTE = ("2.164-review", "10"), ("2.347-leaves", "1")
T_ARCS = [("2.250-tiles", "1"), ("2.250-tiles", "4"), ("2.250-tiles", "5"), ("p7-tie-question", "1")]
T_WINDOW = ("2.145-review", "11")


def rgs(key):
    return BASE[key]["rgs"]


class TheRealTilesScoreRightOnTheRealFile(unittest.TestCase):
    def test_every_placed_real_tile_is_right_on_the_real_bars(self):
        for k in [T_VALUE, T_REST, T_WHOLE, T_NOTE, T_ISNOTE] + T_ARCS:
            self.assertEqual(BASE[k]["status"], "right", (k, BASE[k]["note"]))
        self.assertEqual(BASE[T_VALUE]["kind"], "value")
        self.assertEqual(BASE[T_WHOLE]["kind"], "rest")
        self.assertEqual(BASE[T_NOTE]["kind"], "not_a_note")
        self.assertEqual(BASE[T_ISNOTE]["kind"], "is_a_note")
        self.assertEqual({BASE[k]["kind"] for k in T_ARCS}, {"arc"})

    def test_how_each_is_placed(self):
        self.assertEqual(BASE[T_VALUE]["how"], "key+box")           # the old gallery: the key's cell and a mark-sized page box
        self.assertEqual(BASE[T_ISNOTE]["how"], "position")          # 2.231: the gallery recorded the place
        self.assertEqual(BASE[T_WHOLE]["how"], "cell")                # a bar
        self.assertEqual(BASE[T_VALUE]["rg"], "glyph/6/0/1/11/2")     # found by the stamp's cell and the box, not by Sean's key (.../3)
        self.assertEqual(J.key_place(BASE[T_VALUE]["rg"]), (6, 0, 1, 11))

    def test_a_tile_window_has_no_place_and_is_never_right(self):
        t = BASE[T_WINDOW]
        self.assertEqual(t["status"], "no_place")
        self.assertIn("window", t["note"])

    def test_table_and_total(self):
        text = F.render(BASE_REP)
        self.assertIn("TOTAL", text)
        self.assertEqual(sum(BASE_REP["table"]["arc"].values()), 4)
        self.assertEqual(BASE_REP["table"]["value"].get("right"), 1)


class OneFaultPerKindTurnsTheMatchingAnswer(unittest.TestCase):
    def test_a_note_dropped_is_not_written(self):
        for k in [T_VALUE, T_REST, T_ISNOTE]:
            got, _ = score(F.plant(XML, "drop", rgs(k)))
            self.assertEqual(got[k]["status"], "not_written", (k, got[k]["note"]))
        got, _ = score(F.plant(XML, "drop", [h["rg"] for h in F.read_view(XML, BOXES).by_cell[(3, 0, 6, 13)]]))
        self.assertEqual(got[T_WHOLE]["status"], "not_written")      # the whole-bar rest dropped: no bar at that cell
        self.assertNotEqual(got[T_VALUE]["status"], "not_written")   # ... and only the answers on the dropped notes move

    def test_a_value_changed_is_wrong(self):
        got, _ = score(F.plant(XML, "value", rgs(T_VALUE)))
        self.assertEqual(got[T_VALUE]["status"], "wrong")
        self.assertIn("quarter", got[T_VALUE]["written"])             # the half became a quarter
        got, _ = score(F.plant(XML, "value", rgs(T_REST)))
        self.assertEqual(got[T_REST]["status"], "wrong")              # an eighth rest written as another rest
        self.assertEqual(score(F.plant(XML, "value", rgs(T_VALUE)))[0][T_REST]["status"], "right")

    def test_a_tie_turned_into_a_slur_is_wrong(self):
        for k in T_ARCS:
            self.assertEqual(BASE[k]["value"], "tie")
            got, _ = score(F.plant(XML, "tie_as_slur", rgs(k)))
            self.assertNotEqual(got[k]["status"], "right", (k, got[k]["note"]))
            self.assertEqual(got[k]["would"] or got[k]["status"], "wrong", (k, got[k]["note"]))   # a wrong in a red-marked bar shows as marked
            self.assertIn("slur", got[k]["note"])

    def test_a_note_written_from_ink_he_says_is_no_note_is_wrong(self):
        box = [float(x) for x in next(r for r in IDX["tiles"] if (r["item"], r["tile"]) == T_NOTE)["page_box"]]
        stamp = "glyph/3/1/5/15/99"
        got, _ = score(F.plant_invented_note(XML, stamp), dict(BOXES, **{stamp: box}))
        self.assertEqual(got[T_NOTE]["status"], "wrong")
        self.assertIn("writes a note from it", got[T_NOTE]["note"])

    def test_a_rest_changed_to_a_note_is_wrong(self):
        got, _ = score(F.plant(XML, "rest_to_note", rgs(T_REST)))
        self.assertEqual(got[T_REST]["status"], "wrong")
        got, _ = score(F.plant(XML, "rest_to_note", [h["rg"] for h in F.read_view(XML, BOXES).by_cell[(3, 0, 6, 13)]]))
        self.assertEqual(got[T_WHOLE]["status"], "wrong")             # the bar holds a note where he says a whole rest

    def test_an_unknown_fault_raises(self):
        with self.assertRaises(ValueError):
            F.plant(XML, "no_such_fault", rgs(T_VALUE))


class TwoFilesGiveTheRightToWrongListByPlace(unittest.TestCase):
    def test_same_file_changes_nothing(self):
        cmp = F.compare(BASE_REP, BASE_REP)
        self.assertEqual(cmp, {})

    def test_the_planted_faults_are_the_list(self):
        bad = F.plant(F.plant(XML, "value", rgs(T_VALUE)), "tie_as_slur", rgs(("2.250-tiles", "1")))
        _got, rep = score(bad)
        cmp = F.compare(BASE_REP, rep)
        listed = {(r["item"], r["tile"]) for r in cmp["right_to_wrong"]}
        self.assertEqual(listed, {T_VALUE, ("2.250-tiles", "1")})
        row = next(r for r in cmp["right_to_wrong"] if (r["item"], r["tile"]) == T_VALUE)
        self.assertEqual(row["place"], "6/0/1/11")                    # by place: page / system / staff / cell
        self.assertIn("half", row["off_written"])
        self.assertIn("quarter", row["on_written"])
        self.assertTrue(any("RIGHT -> WRONG" in ln for ln in F.compare_lines(cmp)))

    def test_a_dropped_note_is_listed_apart_from_right_to_wrong(self):
        _got, rep = score(F.plant(XML, "drop", rgs(T_REST)))
        cmp = F.compare(BASE_REP, rep)
        self.assertEqual([(r["item"], r["tile"]) for r in cmp["right_to_not_written"]], [T_REST])
        self.assertNotIn("right_to_wrong", cmp)


class MarkedIsWhatTheFileShows(unittest.TestCase):
    def test_a_blue_note_is_marked_not_right_and_keeps_what_it_would_be(self):
        import xml.etree.ElementTree as ET     # colour the very note the value tile reads, in a copy
        root = ET.fromstring(XML)
        for n in root.iter("note"):
            if n.get("rg") == rgs(T_VALUE)[0]:
                n.set("color", F.BT.BLUE)
        got, _ = score(ET.tostring(root, encoding="unicode"))
        self.assertEqual(got[T_VALUE]["status"], "marked")
        self.assertEqual((got[T_VALUE]["would"], got[T_VALUE]["mark"]), ("right", "blue"))

    def test_a_wrong_note_in_a_red_marked_bar_is_marked(self):
        import xml.etree.ElementTree as ET
        root = ET.fromstring(F.plant(XML, "value", rgs(T_VALUE)))
        for m in root.iter("measure"):
            if any(n.get("rg") == rgs(T_VALUE)[0] for n in m.findall("note")):
                d = ET.SubElement(m, "direction")
                w = ET.SubElement(ET.SubElement(d, "direction-type"), "words", {"color": F.BT.RED})
                w.text = "unread"
        got, _ = score(ET.tostring(root, encoding="unicode"))
        self.assertEqual((got[T_VALUE]["status"], got[T_VALUE]["would"], got[T_VALUE]["mark"]), ("marked", "wrong", "red bar"))


class TheCommand(unittest.TestCase):
    def test_score_file_prints_a_total_row_and_plant_fails_it(self):
        import contextlib
        import io
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            x = pathlib.Path(d) / "a.musicxml"
            x.write_text(XML)
            (pathlib.Path(d) / "a.symbols.json").write_text(json.dumps(dict(hosts=[dict(rg=k, box=v) for k, v in BOXES.items()])))
            idx = pathlib.Path(d) / "idx.json"
            idx.write_text(json.dumps(IDX))
            ok = F.score_file(x, "litolff", index_path=idx)
            bad = F.score_file(x, "litolff", fault="value:1", index_path=idx)
        self.assertEqual(ok["table"]["value"].get("right"), 1)
        self.assertEqual(bad["table"]["value"].get("right", 0), 0)
        self.assertEqual(bad["fault"], "value:1")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            F.run(type("A", (), dict(files=[], doc="litolff", symbols=None, record=None, list=False, plant=None, json=None))())
        self.assertEqual(buf.getvalue(), "")

    def test_judged_score_is_unchanged_and_score_file_is_a_subcommand(self):
        import argparse
        ap = argparse.ArgumentParser()
        F.add_arguments(ap)
        a = ap.parse_args(["x.musicxml", "--doc", "brahms", "--plant", "drop:40"])
        self.assertEqual((a.doc, a.plant), ("brahms", "drop:40"))
        with self.assertRaises(SystemExit):
            J.main(["score-file"])        # the file is required
        with self.assertRaises(SystemExit):
            J.main(["score", "rec.json"])  # `score` keeps its own required --doc


if __name__ == "__main__":
    unittest.main()
