"""ROADMAP 2.377 step 0 -- one contact sheet of every (read hairpin, arc run) box pair that overlaps on a page, numbered, at full resolution,
hairpin green, the run orange (only that run), for LOOKING: does the run's ink continue onto the hairpin's arms?

    python3 benchmarks/hairpin-claim-2026-12/sheet.py PLATE PAGE LOOKDIR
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

from probe_p15 import PDF  # noqa: E402
from tools.omr.staged import cell_map  # noqa: E402


def main(plate, page, look: pathlib.Path):
    d = json.load(open(look / ("%s_p%02d.json" % (plate, page))))
    pairs = []
    for w in d["wedges"]:
        for rid, r in d["runs"]:
            if min(w[2], r[2]) > max(w[0], r[0]) and min(w[3], r[3]) > max(w[1], r[1]):
                pairs.append((w, rid, r))
    (pws, _c), = cell_map.load_prepared(PDF[plate], [page])
    base = cv2.cvtColor(np.where(pws.page.binary == 0, 0, 255).astype(np.uint8), cv2.COLOR_GRAY2BGR)
    tiles = []
    for n, (w, rid, r) in enumerate(pairs, 1):
        vis = base.copy()
        x0, y0, x1, y1 = map(int, w)
        cv2.rectangle(vis, (x0 - 4, y0 - 4), (x1 + 4, y1 + 4), (0, 170, 0), 2)
        a0, b0, a1, b1 = map(int, r)
        cv2.rectangle(vis, (a0 - 1, b0 - 1), (a1 + 1, b1 + 1), (0, 140, 255), 2)
        X0, Y0 = min(x0, a0) - 40, min(y0, b0) - 40
        X1, Y1 = max(x1, a1) + 40, max(y1, b1) + 40
        t = vis[max(0, Y0):Y1, max(0, X0):X1]
        t = cv2.copyMakeBorder(t, 30, 6, 6, 6, cv2.BORDER_CONSTANT, value=(255, 255, 255))
        cv2.putText(t, "%d %s" % (n, rid), (4, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (200, 0, 0), 2)
        tiles.append(t)
        print(n, rid, [round(v) for v in w], [round(v) for v in r])
    if not tiles:
        return
    Wm = max(t.shape[1] for t in tiles)
    rows, row, rw = [], [], 0
    for t in tiles:
        if rw + t.shape[1] > max(Wm, 1400) and row:
            rows.append(row)
            row, rw = [], 0
        row.append(t)
        rw += t.shape[1]
    rows.append(row)
    W = max(sum(t.shape[1] for t in r) for r in rows)
    out = []
    for r in rows:
        h = max(t.shape[0] for t in r)
        line = np.full((h, W, 3), 255, np.uint8)
        x = 0
        for t in r:
            line[:t.shape[0], x:x + t.shape[1]] = t
            x += t.shape[1]
        out.append(line)
    cv2.imwrite(str(look / ("sheet_%s_p%02d.png" % (plate, page))), np.vstack(out))


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]), pathlib.Path(sys.argv[3]))
