"""ROADMAP 2.383 r3 -- the page map's ink under each detector box of ONE real page, from the PDF raster (CV only: no detector run, no OCR, no adjudication).

    python3 benchmarks/claim-order-2026-12/r3_page_ink.py PLATE PAGE EXTRACT.json.gz OUT.json

Reads the saved record's `glyph_box` rows of the page (EXTRACT: the rows of a saved whole-movement record, cut by the fixture tooling), cuts the page from the library PDF at 600 dpi (the master cell
map), builds the page stroke map as the gatherer does and files, for every box, exactly what GATHER files as `Q.GLYPH_STROKES` `page_ink` (`page_ledger.box_page_ink`). OUT = {box key: page_ink}.
A record gathered before 2.373 (Brahms 20261130-night) carries no `page_ink`; this is how the same rows are given the ink the gate asks about. Run by hand; one page, one process."""
import gzip
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))


def main(plate, page, extract, out):
    from tools.omr.staged import barline_columns as BC, cell_map as CM, claim_order_replay as RP, gather as G, lane_report as LR, page_ledger as PL, page_strokes as PS
    page = int(page)
    d = json.load(gzip.open(extract, "rt"))
    rec = {"observations": [o for o in d["observations"] if o["quantity"] == "glyph_box" and o["subject"].split("/")[1] == str(page)], "verdicts": []}
    [(pws, cells)] = CM.load_prepared(LR.LIB / LR.PLATES[plate]["pdf"], [page])
    local = G._system_local(pws.staves)
    det = RP.detections_from_rows(rec, cells, local)
    pm = PS.map_page(pws, cells, local, det, BC.fit_columns(pws))
    shape = getattr(getattr(getattr(pws, "page", None), "binary", None), "shape", None)
    labels = PL.labels_of(pm, shape)
    lines, ext = PL.line_strokes(pm), PL.stroke_extents(pm)
    res = {}
    for o in rec["observations"]:
        bb = (o.get("detail") or {}).get("bbox_page_px")
        if bb:
            res[o["subject"]] = PL.box_page_ink(bb, labels, lines, ext)
    json.dump(res, open(out, "w"))
    print(plate, page, len(res), "boxes")


if __name__ == "__main__":
    main(*sys.argv[1:5])
