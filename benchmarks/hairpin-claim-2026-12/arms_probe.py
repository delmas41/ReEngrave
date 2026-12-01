"""ROADMAP 2.377 -- what the arms pass (`OMR_HAIRPIN_ARMS`) ADDS on one page: `detect_hairpins` run as the gather runs it (reach, not-a-beam,
two arms; the slice's detector boxes blanked), without and with `arms`, and a numbered sheet of every added find (green: the find's box)
for LOOKING.

    python3 benchmarks/hairpin-claim-2026-12/arms_probe.py PLATE PAGE OUTDIR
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

from probe_p15 import PDF, SLICES, det_boxes, staff_rows  # noqa: E402
from tools.omr import hairpin_detection as H  # noqa: E402
from tools.omr.staged import cell_map  # noqa: E402


def main(plate, page, out: pathlib.Path):
    (pws, _c), = cell_map.load_prepared(PDF[plate], [page])
    ink = (pws.page.binary == 0).astype(np.uint8) * 255
    rows = staff_rows(pws)
    sps = sorted(r["spacing"] for r in rows)
    blanked = H.blank_point_detections(ink, det_boxes(SLICES / plate / ("p%d" % page) / "observations.jsonl", page), sps[len(sps) // 2])
    kw = dict(reach=True, no_beams=True, two_arms=True)
    base = H.detect_hairpins(ink, rows, blanked, **kw)
    withm = H.detect_hairpins(ink, rows, blanked, arms=True, **kw)
    added = [h for h in withm if h not in base]
    print(plate, page, "reads", len(base), "->", len(withm), "added", len(added))
    vis = cv2.cvtColor(255 - ink, cv2.COLOR_GRAY2BGR)
    tiles = []
    for n, h in enumerate(added, 1):
        print(n, h.kind, [h.x, h.y, h.x + h.width, h.y + h.height], "staff", h.staff_index, "open %.2f rms %.3f" % (h.open_spaces, h.outline_rms_spaces))
        v = vis[max(0, h.y - 80):h.y + h.height + 80, max(0, h.x - 120):h.x + h.width + 120].copy()
        cv2.rectangle(v, (min(120, h.x) - 3, min(80, h.y) - 3), (min(120, h.x) + h.width + 3, min(80, h.y) + h.height + 3), (0, 170, 0), 2)
        v = cv2.copyMakeBorder(v, 28, 4, 4, 4, cv2.BORDER_CONSTANT, value=(255, 255, 255))
        cv2.putText(v, str(n), (4, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (200, 0, 0), 2)
        tiles.append(v)
    out.mkdir(parents=True, exist_ok=True)
    json.dump([h.__dict__ for h in added], open(out / ("arms_%s_p%02d.json" % (plate, page)), "w"))
    if tiles:
        W = max(t.shape[1] for t in tiles)
        sheet = np.vstack([cv2.copyMakeBorder(t, 0, 0, 0, W - t.shape[1], cv2.BORDER_CONSTANT, value=(255, 255, 255)) for t in tiles])
        cv2.imwrite(str(out / ("arms_%s_p%02d.png" % (plate, page))), sheet)


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]), pathlib.Path(sys.argv[3]))
