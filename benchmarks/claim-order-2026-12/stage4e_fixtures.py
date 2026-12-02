"""ROADMAP 2.378 stage 4e -- cuts the REAL-PIXEL fixtures of `tools/omr/tests/test_header_ink_2_378_s4e.py` from the saved pages.

    python3 benchmarks/claim-order-2026-12/stage4e_fixtures.py CASE      # ~30 s a case; writes tools/omr/tests/data_header_ink_2_378_s4e.npz

Two real cases (nothing drawn; every pixel and every stroke is the page's own). Each holds what `stage4c_fixtures.cut` holds (the carved raster's ink, the structure
label bits, the strokes that meet the window with their masks, the carved rules, the saved claim rows) PLUS the page's RAW binary raster over the window (staff lines in
place: the key and time-signature readers measure against them), the staff's five lines, its space, the clef the page-wide pass read (kind, right edge) and the detector's
key / accidental boxes in the staff's header cell:
  * `p3_s0_key_c`   Brahms p3 staff 0 (system 0): the treble clef, three flats, then a printed COMMON TIME `C` (saved `meter_template` read [4, 4], 'C'; the pixels are in the crop).
  * `p3_s13_ts_on_flats`  Brahms p3 staff 13 (system 0, a bass staff with three flats): the detector drew a `timeSig1` box (`glyph/3/0/13/0/9`, 830-853 x 3616-3689) ON the flats.
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE))

import stage4c_fixtures as F4  # noqa: E402
from tools.omr.staged import cell_map as CM  # noqa: E402
from tools.omr.staged import claim_order_replay as RP  # noqa: E402
from tools.omr.staged import clef_pagewide as CPW  # noqa: E402
from tools.omr.staged import gather as G  # noqa: E402
from tools.omr.staged import lane_report as LR  # noqa: E402
from tools.omr.staged import record as R  # noqa: E402
from tools.omr.staged.record import Q  # noqa: E402
from tools.omr.staged.review import rerun as RR  # noqa: E402

OUT = ROOT / "tools" / "omr" / "tests" / "data_header_ink_2_378_s4e.npz"
CASES = {
    "p3_s0_key_c": dict(plate="brahms", page=3, rect=(740, 440, 1100, 700), subject="staff/3/0/0", owner="key_signature", glyph=None, staff=(0, 0)),
    "p3_s13_ts_on_flats": dict(plate="brahms", page=3, rect=(740, 3500, 1000, 3800), subject="staff/3/0/13", owner="key_signature", glyph="glyph/3/0/13/0/9", staff=(0, 13)),
}


def main(which: str) -> None:
    spec = CASES[which]
    got = F4.cut(spec)
    plate, page, rect = spec["plate"], spec["page"], spec["rect"]
    rec = LR.load_slices(F4.SLICES / plate / ("p%d" % page))
    [(pws, cells)] = CM.load_prepared(LR.LIB / LR.PLATES[plate]["pdf"], [page])
    local = G._system_local(pws.staves)
    dets = RP.detections_from_rows(rec, cells, local)
    log, _ = RR.rebuild_gather(rec)
    cell_of = {(c.staff_index, c.measure_index): c for c in cells}
    st = next(s for s in pws.staves if local.get(s.staff_index) == spec["staff"])
    c0 = cell_of[(st.staff_index, 0)]
    sys_idx, li = spec["staff"]
    sp = G._spacing(st)
    kb = []
    for gi, d in enumerate(dets.get(R.cell(page, sys_idx, li, 0).to_key(), ())):
        pb = G._page_box(c0, d)
        if pb is not None and str(d.smufl_name).startswith(("key", "accidental")):
            kb.append([float(v) for v in pb])
    hr = [r for r in CPW.header_reads(log.rows(Q.CLAIMED_AREA, R.staff(page, sys_idx, li))) if (r.detail or {}).get("cell") == 0]
    first = min(hr, key=lambda r: float(r.value[2]))
    x0, y0, x1, y1 = rect
    raw = pws.page.binary[y0:y1, x0:x1]
    ts = [dict(name=o["value"][0], box=(o.get("detail") or {}).get("bbox_page_px")) for o in rec["observations"]
          if o["quantity"] == "glyph_box" and o["subject"].startswith("glyph/%d/%d/%d/0/" % (page, sys_idx, li)) and str(o["value"][0]).startswith("timeSig")]
    meta = {k: v for k, v in got.items() if k not in ("canvas", "bits", "masks")}
    meta["masks"] = [{k: v for k, v in m.items() if k != "data"} for m in got["masks"]]
    meta.update(lines=[float(v) for v in st.line_ys], sp_staff=float(sp), clef_kind=(first.detail or {}).get("kind"), clef_right=float(first.value[2]),
                key_boxes=kb, timesig_boxes=ts, raw_shape=list(raw.shape))
    arrays = {"canvas": got["canvas"], "bits": got["bits"], "raw": np.packbits(raw == 0)}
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
    print("wrote", OUT, OUT.stat().st_size, "bytes; lines", meta["lines"], "clef", meta["clef_kind"], meta["clef_right"], "key boxes", kb, "timeSig", ts, "rows", got["rows"])


if __name__ == "__main__":
    main(sys.argv[1])
