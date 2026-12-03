"""ROADMAP 2.378 stage 4c -- cuts the REAL-PIXEL fixtures of `tools/omr/tests/test_header_ink_2_378_s4c.py` from the saved pages.

    python3 benchmarks/claim-order-2026-12/stage4c_fixtures.py CASE      # one page at a time, ~30 s each; writes tools/omr/tests/data_header_ink_2_378_s4c.npz

Three real cases (nothing drawn; every pixel and every stroke is the page's own; the page map is rebuilt the way `gather` builds it, as `stage4b_fixtures` does):
  * `p7_clef_rest`  Brahms p7, `glyph/7/0/3/1/9` (stage-4 crop 06, our look: a real EIGHTH REST printed just before a bass clef; it touches the clef's tail).
                    The clef's saved claim rectangle (`staff/7/0/3`, cell 1, `clef_pagewide`) and the detector's rest box are stored.
  * `p3_key`        Brahms p3 staff 0: the header's key signature (three flats) after the treble clef, with the saved key claim rectangle and the first bar's ink beside it.
  * `l2_clef_line`  Litolff p2 staff 0, the header's first clef: the staff's bottom line leaves a level remnant 5 spaces long (page stroke 122) across and beside the clef's rectangle.
  * `l2_head`       Litolff p2 `glyph/2/1/7/12/2` (stage-4 crop 04, our look: a real notehead standing against a barline), its structure labels and the carved rule.
Per case the npz holds: the carved raster's ink and the structure label bits over the window (the same as `stage4b_fixtures`), the strokes that meet the window (renumbered
0..n-1, `ordinal` = the page map's own ordinal, kind, box) with their reduced-frame masks, the carved rules' rows, and the saved rows the case needs.
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from tools.omr.staged import cell_map as CM  # noqa: E402
from tools.omr.staged import claim_order_replay as RP  # noqa: E402
from tools.omr.staged import lane_report as LR  # noqa: E402
from tools.omr.staged import page_strokes as PS  # noqa: E402
from tools.omr.staged import gather as G  # noqa: E402

SLICES = pathlib.Path("/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/lane-2.369-r3-slices")
OUT = ROOT / "tools" / "omr" / "tests" / "data_header_ink_2_378_s4c.npz"
CASES = {
    "p7_clef_rest": dict(plate="brahms", page=7, rect=(1430, 1400, 1660, 1560), subject="staff/7/0/3", owner="clef", glyph="glyph/7/0/3/1/9"),
    "p3_key": dict(plate="brahms", page=3, rect=(740, 440, 1000, 660), subject="staff/3/0/0", owner="key_signature", glyph=None),
    "l2_clef_line": dict(plate="litolff", page=2, rect=(330, 370, 500, 500), subject="staff/2/0/0", owner="clef", glyph=None),
    # ROADMAP 2.378 stage 4f: Litolff p4 system 1 staff 0 (flute): the first flat's stem stands in a stroke of its own inside the clef's saved rectangle (key signature of three flats follows)
    "l4_clef_flat": dict(plate="litolff", page=4, rect=(370, 2100, 560, 2300), subject="staff/4/1/0", owner="clef", glyph=None),
    "l2_head": dict(plate="litolff", page=2, rect=(2217, 3090, 2400, 3216), subject=None, owner=None, glyph="glyph/2/1/7/12/2"),
}


def cut(spec: dict) -> dict:
    plate, page, rect = spec["plate"], spec["page"], spec["rect"]
    rec = LR.load_slices(SLICES / plate / ("p%d" % page))
    pdf = LR.LIB / LR.PLATES[plate]["pdf"]
    [(pws, cells)] = CM.load_prepared(pdf, [page])
    local = G._system_local(pws.staves)
    dets = RP.detections_from_rows(rec, cells, local)
    pm = PS.map_page(pws, cells, local, dets, None)
    saved = [o for o in rec["observations"] if o["quantity"] == "page_stroke" and o["value"] != "barline"]
    same = len(saved) == len(pm.strokes)
    print("%s p%d: %d strokes (slice %d); %d rules; seconds %s" % (plate, page, len(pm.strokes), len(saved), len(pm.barlines), pm.seconds))
    x0, y0, x1, y1 = rect
    st, s = pm.structure, pm.scale
    strokes, masks = [], []
    for i, (m, mx, my) in enumerate(pm.masks):
        b = pm.strokes[i].box
        if b[0] + b[2] >= x0 and b[0] <= x1 and b[1] + b[3] >= y0 and b[1] <= y1 and getattr(m, "size", 0):
            strokes.append(dict(ordinal=i, kind=str(pm.strokes[i].kind), box=[float(v) for v in b], end_steps=[float(v) for v in pm.strokes[i].end_steps], length_sp=float(pm.strokes[i].length_sp)))
            masks.append(dict(shape=list(m.shape), mx=int(mx), my=int(my), data=np.packbits(m.astype(bool))))
    rules = []
    for k, r in enumerate(st.rules):
        sel = (r["rows_y"] >= y0) & (r["rows_y"] < y1) & (r["xc"] >= x0 - 20) & (r["xc"] < x1 + 20)
        if not sel.any():
            continue
        px = (r["ys"] >= y0) & (r["ys"] < y1) & (r["xs"] >= x0) & (r["xs"] < x1)
        rules.append(dict(rule=k, rows_y=r["rows_y"][sel].tolist(), xc=r["xc"][sel].tolist(), rule_width_px=int(r["rule_width_px"]),
                          ys=r["ys"][px].tolist(), xs=r["xs"][px].tolist()))
    rows = []
    if spec["subject"]:
        for o in rec["observations"]:
            v, d = o["value"], o.get("detail") or {}
            if o["quantity"] == "claimed_area" and o["subject"] == spec["subject"] and d.get("owner") == spec["owner"] and d.get("unit") == "area" \
                    and d.get("standing") == "READ" and isinstance(v, list) and len(v) == 4 and v[2] >= x0 and v[0] <= x1 and v[3] >= y0 and v[1] <= y1:
                rows.append(dict(rect=v, owner=d["owner"], cell=d.get("cell"), source=d.get("source"), reader=o["reader"]))
    box = None
    if spec["glyph"]:
        for o in rec["observations"]:
            if o["quantity"] == "glyph_box" and o["subject"] == spec["glyph"]:
                box = (o.get("detail") or {}).get("bbox_page_px")
    return dict(rect=list(rect), scale=float(s), sp=float(pm.sp), shape=list(pm.assembly.canvas.shape),
                canvas=np.packbits(pm.assembly.canvas[y0:y1, x0:x1] == 0), bits=st.bits[y0:y1, x0:x1].copy(),
                strokes=strokes, masks=masks, rules=rules, rows=rows, box=box, identity=dict(strokes=len(pm.strokes), slice_strokes=len(saved), same_count=same))


def main(which: str) -> None:
    got = cut(CASES[which])
    meta = {k: v for k, v in got.items() if k not in ("canvas", "bits", "masks")}
    meta["masks"] = [{k: v for k, v in m.items() if k != "data"} for m in got["masks"]]
    arrays = {"canvas": got["canvas"], "bits": got["bits"]}
    for j, m in enumerate(got["masks"]):
        arrays["mask_%d" % j] = m["data"]
    old = {}
    if OUT.exists():
        z = np.load(OUT)
        old = {k: z[k] for k in z.files}
    metas = json.loads(str(old.pop("meta"))) if "meta" in old else {}
    old = {k: v for k, v in old.items() if not k.startswith(which + "/")}
    metas[which] = meta
    for k, v in arrays.items():
        old["%s/%s" % (which, k)] = v
    np.savez_compressed(OUT, meta=json.dumps(metas), **old)
    print("wrote", OUT, OUT.stat().st_size, "bytes; strokes in window:", len(got["strokes"]), "rows:", got["rows"], "box:", got["box"])


if __name__ == "__main__":
    main(sys.argv[1])
