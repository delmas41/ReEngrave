"""ROADMAP 2.377 -- why `find_arms` keeps or drops the band components in a window: per two-stroke stretch, its numbers.

    python3 benchmarks/hairpin-claim-2026-12/arms_debug.py PLATE PAGE X0 Y0 X1 Y1
"""
from __future__ import annotations

import pathlib
import sys

import cv2
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "benchmarks" / "hairpin-claim-2026-12"))

from probe_p15 import PDF, SLICES, det_boxes, staff_rows  # noqa: E402
from tools.omr import hairpin_detection as H  # noqa: E402
from tools.omr.staged import cell_map  # noqa: E402


def main(plate, page, win):
    (pws, _c), = cell_map.load_prepared(PDF[plate], [page])
    ink = (pws.page.binary == 0).astype(np.uint8) * 255
    rows = staff_rows(pws)
    sps = sorted(r["spacing"] for r in rows)
    blanked = H.blank_point_detections(ink, det_boxes(SLICES / plate / ("p%d" % page) / "observations.jsonl", page), sps[len(sps) // 2])
    search, _iso = H.reach_inks(ink, blanked, rows)
    X0, Y0, X1, Y1 = win
    order = sorted(rows, key=lambda r: r["bottom"])
    for i, s in enumerate(order):
        sp = s["spacing"]
        top, bot = H._band_bounds(order, i)
        if bot < Y0 or top > Y1:
            continue
        band = search[top:bot, :]
        n, lab, stats, _c2 = cv2.connectedComponentsWithStats(band, 8)
        for k in range(1, n):
            x, y, w, h, _a = stats[k]
            if x > X1 or x + w < X0 or top + y > Y1 or top + y + h < Y0 or w < H.ARMS_MIN_STRETCH_SP * sp:
                continue
            m = lab[y:y + h, x:x + w] == k
            thin = max(2, int(round(H.ARMS_THIN_SP * sp)))
            cols = [H._col_runs(m[:, c]) for c in range(w)]
            two = [len(r) == 2 and all(e - s_ <= thin for s_, e in r) for r in cols]
            nr = [len(r) for r in cols]
            print("staff", s["index"], "comp", [x, top + y, x + w, top + y + h], "w %.1f sp" % (w / sp), "two-stroke cols", sum(two))
            # a compact run-count profile, 1 char per 4 columns
            prof = "".join(str(min(9, max(nr[c:c + 4]))) for c in range(0, w, 4))
            print("   runs/col:", prof)
            prof2 = "".join("T" if any(two[c:c + 4]) else "." for c in range(0, w, 4))
            print("   two-thin:", prof2)
            why = []
            print("   finds:", H.find_arms(m, sp, why))
            print("   refused:", why)


if __name__ == "__main__":
    a = sys.argv
    main(a[1], int(a[2]), tuple(int(v) for v in a[3:7]))
