"""ROADMAP 2.258 -- 12 blind tiles at the heads whose tie / slur the ON file (OMR_ARC_ONE_CURVE) wrote differently, cut from the page (STAGED).

Each tile: one staff, ONE thin orange box on the head, nothing of ours drawn, +-11 spaces wide so both ends of every arc at that
head show. The key (outside the folder) holds what the OFF and ON files wrote at that head and the role (change / control).

    python3 benchmarks/omr-arc-binding-2026-10/tiles_2258.py OUT_DIR KEY.json SPEC.json
SPEC: [{"plate", "record" (gathered record, for the head's box), "off_xml", "on_xml", "rg", "role"}, ...] in tile order.
Reuses tiles_2252_r6 (the head's box from the record, the writer's tie types from the MusicXML `rg`), with a slur-aware question.
"""
import importlib.util
import pathlib
import sys

_spec = importlib.util.spec_from_file_location("tiles_r6", pathlib.Path(__file__).with_name("tiles_2252_r6.py"))
R6 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(R6)

R6.T3.README = """# 2.258 tiles -- arcs at one note

Each picture is a piece of a scanned score page, one staff, with ONE thin orange box and nothing else drawn. The box only
says where to look; it says nothing about what we read. Each picture shows the notes before and after the box and the whole
of every arc that touches the boxed note.

**Question, for every tile:** which arcs touch the note in the orange box, and is each one a TIE (the same line or space held
over to the very next note) or a SLUR (over several notes, or joining notes on different lines or spaces)? Say where each arc
begins and ends (the note before the box, the boxed note, the note after it), and which of two arcs is nearer the notes.
If there are two notes in the box, answer for each.

Answer by tile number.
"""

if __name__ == "__main__":
    R6.main()
