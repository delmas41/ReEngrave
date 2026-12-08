"""ROADMAP 2.383 r6 -- cut the REAL rows of `test_ink_gate_r6_2_383.py` (test tooling; run by hand, never by the suite).

    python3 benchmarks/claim-order-2026-12/r6_fixture_2383.py out/lane-report/2383-r5b/read/work/litolff.on.gathered.record.json

The ON arm's gathered record of the r5b re-read (both ink-gate flags): for two Litolff cells, the glyph_box, unboxed_rest_shape and glyph_strokes observations and every verdict on a subject of the cell.
"""
import gzip
import json
import pathlib
import sys

OUT = pathlib.Path(__file__).resolve().parents[2] / "tools" / "omr" / "tests" / "data_ink_gate_2_383_r6.json.gz"
CELLS = ("glyph/4/1/2/8/", "glyph/2/0/10/15/")


def main(path):
    d = json.load(open(path))["record"]
    keep = {"observations": [], "verdicts": []}
    for o in d["observations"]:
        if o["subject"].startswith(CELLS) and o["quantity"] in ("glyph_box", "unboxed_rest_shape"):
            keep["observations"].append(o)
    for v in d["verdicts"]:
        if v["subject"].startswith(CELLS):
            v = {k: x for k, x in v.items() if k not in ("considered", "correlated")}
            keep["verdicts"].append(v)
    with gzip.open(OUT, "wt") as fh:
        json.dump(keep, fh)
    print(OUT, len(keep["observations"]), len(keep["verdicts"]), OUT.stat().st_size)


if __name__ == "__main__":
    main(sys.argv[1])
