"""ROADMAP 2.401 -- cut the REAL rows of `test_dynamic_never_takes_a_head_2_401.py` (test tooling; run by hand, never by the suite).

    python3 benchmarks/dynamic-notehead-2026-12/fixture_2401.py <beethoven5-litolff...20261208-night.record.json> [<brahms1...20261208-night.record.json>]

For each cell below: the glyph_box, glyph_strokes and page_mark observations of every box of the cell, and the claimed_area rows (staff, system, page) that name a glyph of the cell or a page
stroke of one of its boxes. Litolff cells: p5 8/13 (the real head `glyph/5/0/8/13/7`), p7 7/9 (the f hook `7/0/7/9/2`), p13 7/10 (`13/0/7/10/7`), p15 1/9 (`15/0/1/9/6`).
Brahms cells: p1 6/0 (`glyph/1/0/6/0/15`), p2 0/2 (`glyph/2/0/0/2/20`).
"""
import gzip
import json
import pathlib
import sys

OUT = pathlib.Path(__file__).resolve().parents[2] / "tools" / "omr" / "tests" / "data_dynamic_head_2_401.json.gz"
CELLS = {"litolff": ["glyph/5/0/8/13/", "glyph/7/0/7/9/", "glyph/13/0/7/10/", "glyph/15/0/1/9/"],
         "brahms": ["glyph/1/0/6/0/", "glyph/2/0/0/2/"]}
QS = ("glyph_box", "glyph_strokes", "page_mark")


def cut(path, cells):
    d = json.load(open(path))["record"]
    keep, strokes = [], set()
    for o in d["observations"]:
        if o["quantity"] in QS and any(o["subject"].startswith(c) for c in cells):
            o.pop("basis", None)
            keep.append(o)
            if o["quantity"] == "glyph_strokes":
                strokes.update(int(e[0]) for e in (o.get("detail") or {}).get("page_ink") or ())
    pages = {c.split("/")[1] for c in cells}
    for o in d["observations"]:
        parts = o["subject"].split("/")
        if o["quantity"] != "claimed_area" or len(parts) < 2 or parts[1] not in pages or parts[0] == "document":
            continue
        det = o.get("detail") or {}
        named = {int(x[0] if isinstance(x, (list, tuple)) else x) for x in det.get("page_strokes") or ()}
        if (named & strokes) or any(str(m).startswith(c) for m in det.get("members") or () for c in cells):
            o.pop("basis", None)
            keep.append(o)
    return keep


def main(lit, brahms=None):
    out = {"litolff": cut(lit, CELLS["litolff"])}
    if brahms:
        out["brahms"] = cut(brahms, CELLS["brahms"])
    with gzip.open(OUT, "wt") as fh:
        json.dump({"rows": out}, fh)
    print(OUT, {k: len(v) for k, v in out.items()}, OUT.stat().st_size)


if __name__ == "__main__":
    main(*sys.argv[1:3])
