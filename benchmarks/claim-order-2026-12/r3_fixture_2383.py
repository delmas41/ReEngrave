"""ROADMAP 2.383 r3 -- cut the REAL-ROW controls of `test_ink_gate_head_asks_2_383_r3.py` (test tooling; run by hand, never by the suite).

    python3 benchmarks/claim-order-2026-12/r3_fixture_2383.py LITOLFF_EXTRACT.json.gz BRAHMS_EXTRACT.json.gz

The extracts are the rows of the pages of the saved whole-movement records (`library/_shared-records/beethoven5-litolff-mvt1-whole-20261202-night.record.json`, page 13 15 6; `brahms1-
breitkopf-mvt1-whole-20261130-night.record.json`, pages 2 4 5 23: glyph_box, glyph_strokes (with `page_ink`, the page map's ink under each box), page_mark, claimed_area) -- Sean's judged marks'
own boxes and ink as the pipeline filed them, not a drawing. The fixture keeps, per wanted cell, those rows of the cell plus the page-claim rows of its system.
"""
import gzip
import json
import pathlib
import sys

REST_EXTRACT = "/private/tmp/claude-501/-Users-seanjohnson-Desktop-ReEngrave--claude-worktrees-session-manager-onboarding-c53b7e/e142ceb2-5a36-4ebc-8cc0-8eb1f032def3/scratchpad/bra23_rest.json.gz"   # `extract` of the Brahms record, page 23, quantities unboxed_rest_shape
OUT = pathlib.Path(__file__).resolve().parents[2] / "tools" / "omr" / "tests" / "data_ink_gate_2_383_r3.json.gz"
# (plate, cell) -> why it is here
CELLS = {
    ("litolff", "13/0/7/10"): "tile 11 'part of an F'", ("litolff", "13/0/7/14"): "tile 14 'part of an F in SF' (no dynamic box drawn)",
    ("litolff", "15/1/8/8"): "tiles 7, 17 real quarter notes", ("litolff", "6/0/2/10"): "tile 10 accidental pieces; stem-bucket head",
    ("brahms", "2/0/0/2"): "tile 6 'part of an F'", ("brahms", "23/1/2/4"): "tile 2 'part of an eighth note rest'",
    ("brahms", "4/1/12/8"): "tiles 9, 12 real notes", ("brahms", "4/0/0/6"): "tile 16 real dotted quarter",
}
# the stem lane's twelve "only a short upright piece" heads (out/print/stem-2386, cause E)
E12 = ["brahms:glyph/23/0/10/8/14", "brahms:glyph/23/1/2/4/16", "brahms:glyph/5/0/5/0/15", "litolff:glyph/13/0/7/10/7", "litolff:glyph/13/0/7/14/13", "litolff:glyph/13/0/8/6/4",
       "litolff:glyph/6/0/1/8/9", "litolff:glyph/6/0/2/10/7", "litolff:glyph/6/0/2/10/11", "litolff:glyph/6/1/2/9/12", "litolff:glyph/6/1/9/12/5", "litolff:glyph/6/1/11/11/1"]


def main(lit, bra, *ink_files):
    """`ink_files`: `r3_page_ink.py` outputs ({box key: page_ink}); a record gathered before 2.373 (the Brahms one) gets the ink the gatherer would have filed (the builder reproduces
    Litolff p13's saved `page_ink` exactly: 3297 of 3297 boxes)."""
    ink = {}
    for f in ink_files:
        ink.update(json.load(open(f)))
    for h in E12:
        pl, g = h.split(":")
        CELLS.setdefault((pl, "/".join(g.split("/")[1:5])), "stem bucket E")
    out = {"cells": {"%s:%s" % k: v for k, v in CELLS.items()}, "e12": E12, "rows": {}}
    for plate, path in (("litolff", lit), ("brahms", bra)):
        d = json.load(gzip.open(path, "rt"))
        if plate == "brahms":                      # the unboxed-rest cluster rows of page 23 (tile 2): a second extract of the same record
            d["observations"] = d["observations"] + [o for o in json.load(gzip.open(REST_EXTRACT, "rt"))["observations"] if o["quantity"] == "unboxed_rest_shape"]
        want = {c for (p, c) in CELLS if p == plate}
        systems = {"/".join(c.split("/")[:2]) for c in want}
        keep = []
        for o in d["observations"]:
            s = o["subject"]
            cell = "/".join(s.split("/")[1:5])
            if s.startswith("glyph/") and cell in want and o["quantity"] in ("glyph_box", "glyph_strokes", "page_mark", "unboxed_rest_shape"):
                if o["quantity"] == "glyph_strokes" and (o.get("detail") or {}).get("page_ink") is None and s in ink:
                    o = dict(o, detail=dict(o.get("detail") or {}, page_ink=ink[s]))
                keep.append(o)
            elif o["quantity"] == "claimed_area" and "/".join(s.split("/")[1:3]) in systems:
                keep.append(o)
        ver = [v for v in d["verdicts"] if v["quantity"] == "notehead_is_not_a_notehead" and "/".join(v["subject"].split("/")[1:5]) in want]
        out["rows"][plate] = {"observations": keep, "verdicts": ver}
        print(plate, len(keep), len(ver))
    with gzip.open(OUT, "wt") as fh:
        json.dump(out, fh)
    print(OUT, OUT.stat().st_size)


if __name__ == "__main__":
    main(*sys.argv[1:])
