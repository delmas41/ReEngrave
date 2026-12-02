"""ROADMAP 2.378 stage 4b -- cuts the REAL-PIXEL fixtures of `tools/omr/tests/test_structure_layer_2_378_s4b.py` from the saved pages.

    python3 benchmarks/claim-order-2026-12/stage4b_fixtures.py        # one page at a time, ~25 s each; writes tools/omr/tests/data_structure_layer_2_378_s4b.npz

Two real cases (nothing drawn; every pixel is the page's own):
  * `p3_bass_clef`: Brahms p3 system 1 (0-based) staff 3, the bass clef printed just before the first barline in Sean's tile
    `out/print/clef-barline-2376/brahms_p3_s1_staff3_x1500-2700.png` (Sean 2026-12-01: "yes bass clef"). Its repeat-less thin barline is the page map's rule 13;
    the clef's two dots stand against it.
  * `p8_sliver`: Brahms p8, the detector's rest box `glyph/8/1/5/9/3` (`benchmarks/claim-order-2026-12/brahms_p8_rest_glyph_8_1_5_9_3.png`, the manager's look:
    the barline's edge, not a rest), box [4429.2, 5464.9, 4437.8, 5504.8] page px.
The page map is rebuilt the way `gather` builds it: the master cell map's cells, the detector's boxes from the slice's `glyph_box` rows (`claim_order_replay.
detections_from_rows`), the fitted barline columns. Its strokes are compared with the slice's own `page_stroke` rows (the identity control, printed).
Per case the npz holds: the carved raster's ink and the structure label bits over the crop (packed), the reduced-frame piece masks that touch the crop, the page
map's scale and spacing, the carved rules' rows (fitted x per row, width) and carved pixels inside the crop.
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
OUT = ROOT / "tools" / "omr" / "tests" / "data_structure_layer_2_378_s4b.npz"
CASES = {
    "p3_bass_clef": dict(plate="brahms", page=3, rect=(1840, 4730, 2010, 4900)),
    "p8_sliver": dict(plate="brahms", page=8, rect=(4380, 5420, 4490, 5550)),
}


def cut(plate: str, page: int, rect) -> dict:
    rec = LR.load_slices(SLICES / plate / ("p%d" % page))
    pdf = LR.LIB / LR.PLATES[plate]["pdf"]
    [(pws, cells)] = CM.load_prepared(pdf, [page])
    local = G._system_local(pws.staves)
    dets = RP.detections_from_rows(rec, cells, local)
    pm = PS.map_page(pws, cells, local, dets, None)
    saved = [o for o in rec["observations"] if o["quantity"] == "page_stroke" and o["value"] != "barline"]
    same = len(saved) == len(pm.strokes) and all(
        [int(v) for v in o["detail"]["stroke_box"]] == [int(v) for v in st.box] for o, st in zip(sorted(saved, key=lambda o: o["detail"]["ordinal"] if "ordinal" in o["detail"] else 0), pm.strokes))
    print("%s p%d: %d strokes (slice %d), boxes equal in order: %s; %d rules; seconds %s" % (plate, page, len(pm.strokes), len(saved), same, len(pm.barlines), pm.seconds))
    x0, y0, x1, y1 = rect
    st = pm.structure
    s = pm.scale
    masks = []
    for i, (m, mx, my) in enumerate(pm.masks):
        if getattr(m, "size", 0) and mx < x1 * s + 2 and mx + m.shape[1] > x0 * s - 2 and my < y1 * s + 2 and my + m.shape[0] > y0 * s - 2:
            masks.append((i, m, mx, my))
    rules = []
    for k, r in enumerate(st.rules):
        sel = (r["rows_y"] >= y0) & (r["rows_y"] < y1) & (r["xc"] >= x0 - 20) & (r["xc"] < x1 + 20)
        if not sel.any():
            continue
        px = (r["ys"] >= y0) & (r["ys"] < y1) & (r["xs"] >= x0) & (r["xs"] < x1)
        rules.append(dict(rule=k, rows_y=r["rows_y"][sel].tolist(), xc=r["xc"][sel].tolist(), rule_width_px=int(r["rule_width_px"]),
                          ys=r["ys"][px].tolist(), xs=r["xs"][px].tolist()))
    return dict(rect=list(rect), scale=float(s), sp=float(pm.sp), shape=list(pm.assembly.canvas.shape),
                canvas=np.packbits(pm.assembly.canvas[y0:y1, x0:x1] == 0), bits=st.bits[y0:y1, x0:x1].copy(),
                masks=[dict(ordinal=i, shape=list(m.shape), mx=int(mx), my=int(my), data=np.packbits(m.astype(bool))) for i, m, mx, my in masks],
                rules=rules, identity=dict(strokes=len(pm.strokes), slice_strokes=len(saved), boxes_equal=same))


def main(which: str) -> None:
    spec = CASES[which]
    got = cut(spec["plate"], spec["page"], spec["rect"])
    meta = {k: v for k, v in got.items() if k not in ("canvas", "bits", "masks")}
    meta["masks"] = [{k: v for k, v in m.items() if k != "data"} for m in got["masks"]]
    arrays = {"canvas": got["canvas"], "bits": got["bits"]}
    for m in got["masks"]:
        arrays["mask_%d" % m["ordinal"]] = m["data"]
    # merge into the npz one case at a time (one page per process)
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
    print("wrote", OUT, OUT.stat().st_size, "bytes")


if __name__ == "__main__":
    main(sys.argv[1])
