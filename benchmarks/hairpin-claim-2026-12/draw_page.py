"""ROADMAP 2.377 step 0 -- crops for LOOKING (not a counter): one page of a saved 20261127-night slice, the page raster with the read
hairpins (CV `wedge_box`, green) and the arc reader's traced runs (`page_arc` run, orange, thin) drawn on it, cut into strips of a few
staves, so a person can count printed hairpins that carry no green box and orange runs that run onto a hairpin.

    python3 benchmarks/hairpin-claim-2026-12/draw_page.py PLATE PAGE OUTDIR [STAVES_PER_STRIP]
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

from probe_p15 import PDF, SLICES, staff_rows  # noqa: E402
from tools.omr.staged import cell_map  # noqa: E402


def main(plate, page, out: pathlib.Path, per=4):
    (pws, _cells), = cell_map.load_prepared(PDF[plate], [page])
    ink = (pws.page.binary == 0)
    vis = np.where(ink, 0, 255).astype(np.uint8)
    vis = cv2.cvtColor(vis, cv2.COLOR_GRAY2BGR)
    wedges, runs = [], []
    for line in open(SLICES / plate / ("p%d" % page) / "observations.jsonl"):
        o = json.loads(line)
        q = o.get("quantity")
        if q not in ("wedge_box", "page_arc"):
            continue
        b = (o.get("detail") or {}).get("bbox_page_px")
        if not b:
            continue
        if q == "wedge_box" and o.get("reader") == "cv_hairpins":
            wedges.append(b)
        elif q == "page_arc" and o.get("value") == "run":
            runs.append((o["id"], b))
    for b in runs:
        x0, y0, x1, y1 = map(int, b[1])
        cv2.rectangle(vis, (x0 - 2, y0 - 2), (x1 + 2, y1 + 2), (0, 140, 255), 3)
    for b in wedges:
        x0, y0, x1, y1 = map(int, b)
        cv2.rectangle(vis, (x0 - 6, y0 - 6), (x1 + 6, y1 + 6), (0, 170, 0), 5)
    rows = sorted(staff_rows(pws), key=lambda r: r["top"])
    out.mkdir(parents=True, exist_ok=True)
    W = vis.shape[1]
    xs = [r for r in range(0, W, W // 2)][:2]
    n = 0
    for i in range(0, len(rows), per):
        grp = rows[i:i + per]
        y0 = int(grp[0]["top"] - 3 * grp[0]["spacing"])
        y1 = int(grp[-1]["bottom"] + 5 * grp[-1]["spacing"])
        for xa in xs:
            crop = vis[max(0, y0):y1, xa:xa + W // 2 + 100]
            cv2.imwrite(str(out / ("%s_p%02d_st%02d_x%d.png" % (plate, page, i, xa))), cv2.resize(crop, None, fx=0.4, fy=0.4, interpolation=cv2.INTER_AREA))
            n += 1
    json.dump({"wedges": wedges, "runs": runs}, open(out / ("%s_p%02d.json" % (plate, page)), "w"))
    print(plate, page, "wedges", len(wedges), "runs", len(runs), "strips", n)


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]), pathlib.Path(sys.argv[3]), int(sys.argv[4]) if len(sys.argv) > 4 else 4)
