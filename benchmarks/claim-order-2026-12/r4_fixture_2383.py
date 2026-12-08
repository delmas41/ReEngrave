"""ROADMAP 2.383 r4 -- cut the REAL-ROW controls of `test_ink_gate_r4_2_383.py` (test tooling; run by hand, never by the suite).

    python3 benchmarks/claim-order-2026-12/r4_fixture_2383.py LITOLFF_EXTRACT.json.gz BRAHMS_EXTRACT.json.gz

The extracts are the rows of the pages of the saved whole-movement records of 2026-12-02 night (`library/_shared-records/beethoven5-litolff-mvt1-whole-20261202-night.record.json` pages 2 4 13;
`brahms1-breitkopf-mvt1-whole-20261202-night.record.json` pages 2 5): glyph_box, glyph_strokes (with `page_ink`, the page map's ink under each box), page_mark, claimed_area -- the boxes and ink the
pipeline filed, not a drawing. The fixture keeps, per wanted cell, the rows of the cell plus the page-claim rows of its system.
"""
import gzip
import json
import pathlib
import sys

OUT = pathlib.Path(__file__).resolve().parents[2] / "tools" / "omr" / "tests" / "data_ink_gate_2_383_r4.json.gz"
CELLS = {
    ("litolff", "13/1/5/8"): "changes tile 6: head 2 (a real eighth, 'ff' tail welded to it) and head 9, the 12-02 sheet's lost notes",
    ("litolff", "13/1/4/8"): "changes tile 3's cell: head 12 is a twin box on a quarter rest (the rest is right), head 6 the real unison eighth",
    ("litolff", "13/0/0/5"): "changes tile 2's cell: head 6 is a piece of an eighth rest, head 2 the real eighth with its flag",
    ("litolff", "2/1/9/10"): "changes tile 10's cell: head 1 a real eighth under an f, a flag box on it; head 9 tile 10's eighth",
    ("litolff", "2/1/9/11"): "changes tile 4: two half-note heads a third apart (Sean), a rest8th box drawn over them",
    ("litolff", "2/1/2/9"): "a real quarter whose bottom edge an f's box clips",
    ("litolff", "13/0/8/6"): "changes tile 11: a quarter rest (Sean), a head box on it",
    ("litolff", "4/1/1/8"): "a real quarter beside a narrow 'restQuarter' box on its stem",
    ("brahms", "5/0/12/7"): "a real dotted quarter under a thin 'restQuarter' box (an arpeggiato line)",
    ("brahms", "5/1/13/2"): "a real eighth inside a 'restHBar' box",
    ("brahms", "5/0/13/2"): "a real quarter by an f's hook",
    ("brahms", "2/1/11/5"): "a real quarter under a 'pp'",
    ("brahms", "5/0/5/0"): "the m of an mf (a piece of a letter)",
    ("brahms", "2/0/0/2"): "Sean's tile 6 of the 24-tile sheet: part of an ff, beside a beam",
}


def main(lit, bra):
    out = {"cells": {"%s:%s" % k: v for k, v in CELLS.items()}, "rows": {}}
    for plate, path in (("litolff", lit), ("brahms", bra)):
        d = json.load(gzip.open(path, "rt"))
        want = {c for (p, c) in CELLS if p == plate}
        systems = {"/".join(c.split("/")[:2]) for c in want}
        keep = []
        for o in d["observations"]:
            s = o["subject"]
            cell = "/".join(s.split("/")[1:5])
            if s.startswith("glyph/") and cell in want and o["quantity"] in ("glyph_box", "glyph_strokes", "page_mark", "unboxed_rest_shape"):
                keep.append(o)
            elif o["quantity"] == "claimed_area" and "/".join(s.split("/")[1:3]) in systems:
                keep.append(o)
        out["rows"][plate] = {"observations": keep}
        print(plate, len(keep))
    with gzip.open(OUT, "wt") as fh:
        json.dump(out, fh)
    print(OUT, OUT.stat().st_size)


if __name__ == "__main__":
    main(*sys.argv[1:3])
