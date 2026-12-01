"""ROADMAP 2.377 step 0 -- one full-resolution crop of a page window with the read hairpins (green) and arc runs (orange) drawn, for looking.

    python3 benchmarks/hairpin-claim-2026-12/crop.py PLATE PAGE X0 Y0 X1 Y1 OUT.png [SCALE]
"""
from __future__ import annotations

import json
import pathlib
import sys

import cv2
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "benchmarks" / "hairpin-claim-2026-12"))

from probe_p15 import PDF, SLICES  # noqa: E402
from tools.omr.staged import cell_map  # noqa: E402


def main(plate, page, win, out, scale=1.0, slice_dir=None):
    (pws, _cells), = cell_map.load_prepared(PDF[plate], [page])
    ink = (pws.page.binary == 0)
    vis = cv2.cvtColor(np.where(ink, 0, 255).astype(np.uint8), cv2.COLOR_GRAY2BGR)
    for line in open(pathlib.Path(slice_dir or (SLICES / plate / ("p%d" % page))) / "observations.jsonl"):
        o = json.loads(line)
        q = o.get("quantity")
        b = (o.get("detail") or {}).get("bbox_page_px")
        if not b or q not in ("wedge_box", "page_arc"):
            continue
        x0, y0, x1, y1 = map(int, b)
        if q == "wedge_box" and o.get("reader") == "cv_hairpins":
            cv2.rectangle(vis, (x0 - 4, y0 - 4), (x1 + 4, y1 + 4), (0, 170, 0), 3)
        elif q == "page_arc" and o.get("value") == "run":
            cv2.rectangle(vis, (x0 - 1, y0 - 1), (x1 + 1, y1 + 1), (0, 140, 255), 2)
    X0, Y0, X1, Y1 = win
    crop = vis[Y0:Y1, X0:X1]
    if scale != 1.0:
        crop = cv2.resize(crop, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
    pathlib.Path(out).parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(out), crop)


if __name__ == "__main__":
    a = sys.argv
    main(a[1], int(a[2]), tuple(int(v) for v in a[3:7]), a[7], float(a[8]) if len(a) > 8 else 1.0)
