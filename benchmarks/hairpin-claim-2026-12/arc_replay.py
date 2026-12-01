"""ROADMAP 2.377 -- the arc trace (`page_arcs.read_runs`, GATHER) re-run on ONE page from its saved rows (2.369 r3 slice) and the page canvas
(`page-ink-2026-11/canvas.py`), optionally with the hairpins the arms pass adds (`arms_probe.py` json) filed as the hairpin claims the gather
would file. Prints the runs that touch any hairpin box (read or added), so OFF and ON can be compared run by run.

    [OMR_ARC_STOPS_AT_HAIRPIN=1] python3 benchmarks/hairpin-claim-2026-12/arc_replay.py PLATE PAGE CANVAS_DIR [ARMS_JSON] [OUT_JSON]
"""
from __future__ import annotations

import json
import pathlib
import sys

import cv2

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "benchmarks" / "hairpin-claim-2026-12"))

from probe_p15 import SLICES  # noqa: E402
from tools.omr.staged import page_arcs as m  # noqa: E402


def main(plate, page, cdir, arms_json=None, out_json=None):
    stem = pathlib.Path(cdir) / ("%s-p%d" % (plate, page))
    canvas = cv2.imread(str(stem) + ".canvas.png", cv2.IMREAD_GRAYSCALE)
    raw = cv2.imread(str(stem) + ".raw.png", cv2.IMREAD_GRAYSCALE)
    pj = json.load(open(str(stem) + ".page.json"))
    rows = []
    for line in open(SLICES / plate / ("p%d" % page) / "observations.jsonl"):
        o = json.loads(line)
        if o["quantity"] in ("glyph_box", "claimed_area"):
            rows.append((o["quantity"], o["subject"] if o["quantity"] == "glyph_box" else "", o.get("value"), o.get("detail") or {}))
    hp = [list(map(float, (o[3].get("bbox_page_px")))) for o in rows if o[0] == "claimed_area" and o[3].get("owner") == "hairpin" and o[3].get("bbox_page_px")]
    added = []
    if arms_json:
        for h in json.load(open(arms_json)):
            b = [h["x"], h["y"], h["x"] + h["width"], h["y"] + h["height"]]
            added.append(b)
            rows.append(("claimed_area", "", [], {"owner": "hairpin", "unit": "ink", "bbox_page_px": b, "kind": h["kind"]}))
    boxes, areas, arc_boxes = m.inputs_from_rows(rows)
    line_ys = [y for s in pj["staves"] for y in s["lines"]]
    res = m.read_runs(canvas, float(pj["sp"]), line_ys, boxes, areas, raw=raw, arc_boxes=arc_boxes)
    print("runs", len(res["runs"]), "hairpin areas", sum(1 for o, _ in areas if o == "hairpin"), "added", len(added))
    out = []
    for r in res["runs"]:
        b = r["box"]
        for h in hp + added:
            if min(b[2], h[2]) > max(b[0], h[0]) and min(b[3], h[3]) > max(b[1], h[1]):
                print("run", [round(v) for v in b], "touches hairpin", [round(v) for v in h], "x-overlap %.1f sp" % ((min(b[2], h[2]) - max(b[0], h[0])) / float(pj["sp"])))
                break
        out.append([round(v, 1) for v in b])
    if out_json:
        json.dump(out, open(out_json, "w"))


if __name__ == "__main__":
    a = sys.argv
    main(a[1], int(a[2]), a[3], a[4] if len(a) > 4 and a[4] != "-" else None, a[5] if len(a) > 5 else None)
