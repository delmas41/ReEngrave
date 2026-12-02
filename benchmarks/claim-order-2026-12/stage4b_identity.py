"""ROADMAP 2.378 stage 4b -- identity of the GATHER change: `page_strokes.gather_page_strokes` files the SAME `Q.PAGE_STROKE` rows (every field, every row, in order) on this
tree and on origin/main. The structure layer is in memory only, so nothing on the record may move. Reading only; one fresh process per tree.

    STAGE2_TREE=/path/to/main-archive python3 benchmarks/claim-order-2026-12/stage4b_identity.py PLATE PAGE OUT.json
    python3 benchmarks/claim-order-2026-12/stage4b_identity.py PLATE PAGE OUT2.json          # this tree
    cmp OUT.json OUT2.json

The page and its cells come from the master cell map; the detector's boxes from the slice's `glyph_box` rows (the same rebuild `claim_order_replay.detections_from_rows`
makes, spelled out here so the script runs on a tree that does not have it). Prints the number of rows and a sha256 of the dump.
"""
from __future__ import annotations

import hashlib
import json
import os
import pathlib
import sys

ROOT = pathlib.Path(os.environ.get("STAGE2_TREE") or pathlib.Path(__file__).resolve().parents[2])
sys.path.insert(0, str(ROOT))
os.environ.setdefault("OMR_SURYA_KEEP_ALIVE", "0")

from tools.omr.staged import cell_map as CM  # noqa: E402
from tools.omr.staged import gather as G  # noqa: E402
from tools.omr.staged import lane_report as LR  # noqa: E402
from tools.omr.staged import page_strokes as PS  # noqa: E402
from tools.omr.staged import record as R  # noqa: E402
from tools.omr.template_matcher import SymbolDetection  # noqa: E402

SLICES = pathlib.Path("/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/lane-2.369-r3-slices")


def main(plate: str, page: int, out: pathlib.Path) -> None:
    rec = LR.load_slices(SLICES / plate / ("p%d" % page))
    [(pws, cells)] = CM.load_prepared(LR.LIB / LR.PLATES[plate]["pdf"], [page])
    local = G._system_local(pws.staves)
    by_key = {R.cell(c.page_index, local[c.staff_index][0], local[c.staff_index][1], c.measure_index).to_key(): c for c in cells if c.staff_index in local}
    box: dict = {}
    for o in rec["observations"]:
        if o.get("quantity") == "glyph_box":
            s = R.Subject.from_key(o["subject"])
            box.setdefault(s.at(R.Kind.CELL).to_key(), {})[int(s.glyph)] = o
    dets = {}
    for ck, gl in box.items():
        dets[ck] = [SymbolDetection(cell=by_key[ck], smufl_name=gl[i]["value"][0], category=(gl[i].get("detail") or {}).get("category", ""),
                                    x_canonical=int(gl[i]["value"][1]), y_canonical=int(gl[i]["value"][2]), width_canonical=int(gl[i]["value"][3]),
                                    height_canonical=int(gl[i]["value"][4]), confidence=float(gl[i].get("score") or 0.0)) for i in range(len(gl))]
    log = R.Log()
    pm = PS.gather_page_strokes(log, pws, cells, local, dets, None)
    rows = [r for r in log.to_json()["observations"] if r["quantity"] == "page_stroke"]
    for r in rows:
        r.pop("id", None)
    txt = json.dumps(rows, sort_keys=True, default=str)
    out.write_text(txt)
    print("%s p%d: %d Q.PAGE_STROKE rows (%d strokes, %d rules), sha256 %s; has structure layer: %s" % (
        plate, page, len(rows), len(pm.strokes), len(pm.barlines), hashlib.sha256(txt.encode()).hexdigest()[:16], getattr(pm, "structure", None) is not None))


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]), pathlib.Path(sys.argv[3]))
