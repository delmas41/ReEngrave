"""ROADMAP 2.383 r7 -- cut the REAL rows of `test_ink_gate_r7_2_383.py` (test tooling; run by hand, never by the suite).

    python3 benchmarks/claim-order-2026-12/r7_fixture_2383.py <litolff.on.gathered.record.json of the r6 frozen-sample read>

For Litolff p6 system 1 staff 9 cell 10 (Sean's 2.154-review tile 8, `glyph/6/1/9/10/4`): the glyph_box, glyph_strokes and page_mark observations of every box of the cell, and the claimed_area rows of the staff.
"""
import gzip
import json
import pathlib
import sys

OUT = pathlib.Path(__file__).resolve().parents[2] / "tools" / "omr" / "tests" / "data_ink_gate_2_383_r7.json.gz"
CELL = "glyph/6/1/9/10/"
QS = ("glyph_box", "glyph_strokes", "page_mark")


def main(path):
    d = json.load(open(path))["record"]
    keep = [o for o in d["observations"]
            if (o["subject"].startswith(CELL) and o["quantity"] in QS) or (o["subject"] == "staff/6/1/9" and o["quantity"] == "claimed_area")]
    for o in keep:
        o.pop("basis", None)
    with gzip.open(OUT, "wt") as fh:
        json.dump({"observations": keep}, fh)
    print(OUT, len(keep), OUT.stat().st_size)


if __name__ == "__main__":
    main(sys.argv[1])
