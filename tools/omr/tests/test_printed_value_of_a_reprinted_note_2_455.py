"""ROADMAP 2.455 -- the change counters read the value a note's OWN HEAD shows (`lane_report.printed_type`), not the `<type>` it shares with its chord.

A string chord reprinted as printed (2.449, flag `OMR_STRING_CHORD_REPRINT`) writes its shorter note on the chord's `<type>` with
`<notehead filled="yes">`. Read from `<type>` alone, `lane_report` and `note-loss-funnel-2026-11/extract.py` (which uses `lane_report.parse_symbols`)
showed it as "value changed half (was quarter)". Control from a REAL row (CLAUDE rule 7): `fixtures/reprinted_string_chord_2_455.json` is the
exporter's own XML for Brahms 1 p0 staff 13 (Contrabass), a dotted-half stop C3 over a B-flat3 printed as a quarter -- 2.449 ON writes both on
`<type>half</type>`, the B-flat with a black head. This changes no exported byte: it reads the file.
"""
from __future__ import annotations

import json
import re
import pathlib
import xml.etree.ElementTree as ET

FX = json.loads((pathlib.Path(__file__).parent / "fixtures" / "reprinted_string_chord_2_455.json").read_text())


def _doc(lines):
    return ("<score-partwise><part-list><score-part id=\"P1\"><part-name>Contrabass</part-name></score-part></part-list>"
            "<part id=\"P1\"><measure number=\"1\"><attributes><divisions>%d</divisions></attributes>%s</measure></part></score-partwise>"
            % (FX["divisions"], "\n".join(lines)))


def _boxes():
    return {g: dict(page=0, box=[10.0 * i, 0.0, 10.0 * i + 8.0, 8.0], cls="noteheadBlack") for i, g in enumerate(FX["glyphs"])}


def test_the_real_row_is_what_it_says():
    """The control must be able to fail: the real row has a black head on a half `<type>`."""
    notes = ET.fromstring(_doc(FX["note_lines"])).findall(".//note")
    assert [n.findtext("type") for n in notes] == ["half", "half"]
    assert [n.find("notehead") is not None for n in notes] == [False, True]


def test_parse_symbols_reads_the_value_the_head_shows():
    from tools.omr.staged import lane_report as LR
    hosts = {h["rg"]: h for h in LR.parse_symbols(_doc(FX["note_lines"]), _boxes())["hosts"]}
    long_note, short_note = (hosts[g] for g in FX["glyphs"])
    assert (long_note["type"], len(long_note["sub"]["dot"])) == ("half", 1)              # the dotted half reads as the dotted half
    assert (short_note["type"], len(short_note["sub"].get("dot", ()))) == ("quarter", 0)    # the reprinted note reads as its own quarter head
    assert LR.written_beats(short_note) == 1.0


def test_a_note_without_the_mark_is_its_type():
    from tools.omr.staged import lane_report as LR
    el = ET.fromstring("<note><pitch><step>C</step><octave>4</octave></pitch><duration>1</duration><type>half</type></note>")
    assert LR.printed_type(el) == "half"
    el = ET.fromstring("<note><pitch><step>C</step><octave>4</octave></pitch><duration>1</duration><type>eighth</type>"
                       "<notehead filled=\"yes\">normal</notehead></note>")
    assert LR.printed_type(el) == "eighth"        # a black head on a short value is that value


def test_a_pair_that_differs_only_by_the_reprint_is_no_change():
    """The cause of the misleading counter: with 2.449 OFF the B-flat is written as its own quarter; ON it is reprinted on the chord's half with a
    black head. The pair must not be reported as a changed value (it did: "half (was quarter)"); a REAL change of the same note still is."""
    from tools.omr.staged import lane_report as LR
    boxes = _boxes()
    on = LR.parse_symbols(_doc(FX["note_lines"]), boxes)
    off_lines = list(FX["note_lines"])
    assert "notehead filled" in off_lines[1]
    off_lines[1] = re.sub(r"\s*<notehead[^>]*>[^<]*</notehead>", "", off_lines[1]).replace("<type>half</type>", "<type>quarter</type>")   # 2.449 OFF: its own quarter
    off = LR.parse_symbols(_doc(off_lines), boxes)
    d = LR.diff_arms(off, on, tol=50.0)
    assert not [c for c in d["changes"] if c["kind"] == "value"], d["changes"]
    # the control that can fail: read from `<type>` alone (the old reading) the same pair IS a changed value
    on_old = {**on, "hosts": [dict(h, type=("half" if h["type"] == "quarter" else h["type"])) for h in on["hosts"]]}
    assert [c for c in LR.diff_arms(off, on_old, tol=50.0)["changes"] if c["kind"] == "value"]
