"""ROADMAP 2.377 -- the test fixture from REAL pixels (Brahms p15): page windows of the raw page ink, the detector-blanked ink (as the gather
blanks it for the hairpin reader), the arc reader's canvas and raw raster, the staves, and the slice's boxes / claimed areas in the window
(translated), in one .npz + .json under tools/omr/tests/data/.

    python3 benchmarks/hairpin-claim-2026-12/make_fixture.py CANVAS_DIR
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

WINDOWS = {
    # K.-Fag. bar 9: the tie G->G and the hairpin it touches (Sean 2026-12-01 "A tie followed by a hairpin")
    "kfag_bar9": (3950, 4780, 4640, 5110),
    # K.-B. bar 3: a tie under a slur from one head (two curves that meet at a point: never a hairpin) and the real hairpin beside it
    "kb_bar3": (1780, 6890, 2260, 7160),
}


def main(cdir):
    plate, page = "brahms", 15
    (pws, _c), = cell_map.load_prepared(PDF[plate], [page])
    ink = (pws.page.binary == 0).astype(np.uint8) * 255
    rows = staff_rows(pws)
    sps = sorted(r["spacing"] for r in rows)
    sp = sps[len(sps) // 2]
    obs_path = SLICES / plate / ("p%d" % page) / "observations.jsonl"
    blanked = H.blank_point_detections(ink, det_boxes(obs_path, page), sp)
    stem = pathlib.Path(cdir) / ("%s-p%d" % (plate, page))
    canvas = cv2.imread(str(stem) + ".canvas.png", cv2.IMREAD_GRAYSCALE)
    raw = cv2.imread(str(stem) + ".raw.png", cv2.IMREAD_GRAYSCALE)
    pj = json.load(open(str(stem) + ".page.json"))
    obs = [json.loads(line) for line in open(obs_path)]
    arrays, meta = {}, {"plate": plate, "page": page, "sp_hairpin_reader": sp, "sp_page": pj["sp"], "windows": {}}
    for name, (X0, Y0, X1, Y1) in WINDOWS.items():
        arrays[name + "_ink"] = ink[Y0:Y1, X0:X1] > 0
        arrays[name + "_blanked"] = blanked[Y0:Y1, X0:X1] > 0
        arrays[name + "_canvas"] = canvas[Y0:Y1, X0:X1] == 0
        arrays[name + "_raw"] = raw[Y0:Y1, X0:X1] == 0
        staves = [dict(index=r["index"], top=r["top"] - Y0, bottom=r["bottom"] - Y0, spacing=r["spacing"]) for r in rows
                  if r["bottom"] + 7 * r["spacing"] > Y0 and r["top"] < Y1]
        lines = [y - Y0 for s in pj["staves"] for y in s["lines"] if Y0 - 40 < y < Y1 + 40]
        rws = []
        for o in obs:
            d = o.get("detail") or {}
            if o["quantity"] not in ("glyph_box", "claimed_area"):
                continue
            b = d.get("bbox_page_px")
            v = o.get("value")
            if o["quantity"] == "claimed_area" and d.get("unit") == "area":
                b = json.loads(v) if isinstance(v, str) else v
            if not b or len(b) != 4 or not all(isinstance(t, (int, float)) for t in b):
                continue
            if b[2] < X0 or b[0] > X1 or b[3] < Y0 or b[1] > Y1:
                continue
            tb = [b[0] - X0, b[1] - Y0, b[2] - X0, b[3] - Y0]
            d2 = dict(d)
            if "bbox_page_px" in d2:
                d2["bbox_page_px"] = tb
            if o["quantity"] == "claimed_area" and d.get("unit") == "area":
                v = tb
            elif o["quantity"] == "claimed_area":
                v = []
            rws.append([o["quantity"], o["subject"] if o["quantity"] == "glyph_box" else "", v,
                        {k: d2[k] for k in ("bbox_page_px", "owner", "unit", "kind") if k in d2}])
        meta["windows"][name] = dict(origin=[X0, Y0], staves=staves, line_ys=lines, rows=rws)
    out = ROOT / "tools" / "omr" / "tests" / "data"
    np.savez_compressed(out / "hairpin_arms_2_377.npz", **{k: np.packbits(v, axis=-1) for k, v in arrays.items()},
                        **{k + "_shape": np.array(v.shape) for k, v in arrays.items()})
    json.dump(meta, open(out / "hairpin_arms_2_377.json", "w"))
    print("wrote", out / "hairpin_arms_2_377.npz", {k: v.shape for k, v in arrays.items()})


if __name__ == "__main__":
    main(sys.argv[1])
