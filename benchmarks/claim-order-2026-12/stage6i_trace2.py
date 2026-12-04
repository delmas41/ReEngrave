"""ROADMAP 2.378 stage 6i, part 1b -- do the boxes the replay rebuilds from the slice's `glyph_box` rows sit where the real gather's boxes sat?

    python3 benchmarks/claim-order-2026-12/stage6i_trace2.py PLATE PAGE OUTJSON

For EVERY box of the page: the page-pixel box the replay's rebuilt detection gives (`arcs_system._page_box`, the one the readers use) against the `bbox_page_px` the real gather
saved on the same `glyph_box` row. Reports how many boxes differ by more than 0.01 page px, the largest differences, and by class. Reads only; files nothing."""
from __future__ import annotations

import json
import os
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))


def main() -> int:
    plate, page, outp = sys.argv[1], int(sys.argv[2]), pathlib.Path(sys.argv[3])
    os.environ["OMR_SURYA_KEEP_ALIVE"] = "0"
    from tools.omr.staged import arcs_system as AS
    from tools.omr.staged import cell_map as CM
    from tools.omr.staged import claim_order_replay as RP
    from tools.omr.staged import gather as G
    from tools.omr.staged import lane_report as LR
    from tools.omr.staged import record as R
    root = RP.pick_slices(plate, page)
    rec = LR.load_slices(root / plate / ("p%d" % page))
    pdf = LR.LIB / LR.PLATES[plate]["pdf"]
    [(pws, cells)] = CM.load_prepared(pdf, [page])
    local = G._system_local(pws.staves)
    dets = RP.detections_from_rows(rec, cells, local)
    saved = {o["subject"]: o for o in rec["observations"] if o.get("quantity") == "glyph_box"}
    by_key = {}
    for c in cells:
        k = local.get(c.staff_index)
        if k is not None:
            by_key[R.cell(c.page_index, k[0], k[1], c.measure_index).to_key()] = c
    rows = []
    for ck, ds in dets.items():
        c = by_key[ck]
        for gi, d in enumerate(ds):
            s = R.glyph(c.page_index, *local[c.staff_index], c.measure_index, gi).to_key()
            sv = (saved.get(s, {}).get("detail") or {}).get("bbox_page_px")
            pb = AS._page_box(c, d)
            if sv is None or pb is None:
                rows.append(dict(glyph=s, cls=str(d.smufl_name), saved=sv, rebuilt=None if pb is None else [round(float(v), 2) for v in pb], diff=None))
                continue
            diff = max(abs(float(a) - float(b)) for a, b in zip(sv, pb))
            rows.append(dict(glyph=s, cls=str(d.smufl_name), saved=sv, rebuilt=[round(float(v), 2) for v in pb], diff=round(diff, 3)))
    meas = [r for r in rows if r["diff"] is not None]
    off = sorted([r for r in meas if r["diff"] > 0.01], key=lambda r: -r["diff"])
    by_cls = {}
    for r in off:
        by_cls[r["cls"]] = by_cls.get(r["cls"], 0) + 1
    res = dict(boxes=len(rows), measured=len(meas), differ_over_0_01px=len(off), by_class=by_cls, worst=off[:12],
               the_two=[r for r in rows if r["glyph"] in ("glyph/4/1/3/3/1", "glyph/4/1/3/4/5")])
    outp.write_text(json.dumps(res, indent=1, default=str))
    print("boxes %d measured %d differ>0.01px %d; by class %s" % (len(rows), len(meas), len(off), by_cls))
    return 0


if __name__ == "__main__":
    sys.exit(main())
