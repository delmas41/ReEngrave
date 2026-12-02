"""ROADMAP 2.379 step 0 -- the page claims (`claimed_area`) and detector boxes of a saved page that meet a region (reading only).

    python3 benchmarks/arc-unwitnessed-2026-11/r5_claims_near.py PLATE PAGE X0 Y0 X1 Y1
"""
from __future__ import annotations

import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
SLICES = pathlib.Path("/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/lane-2.369-r3-slices")


def main(a):
    from tools.omr.staged import lane_report as LR
    plate, page = a[0], int(a[1])
    x0, y0, x1, y1 = map(float, a[2:6])
    rec = LR.load_slices(SLICES / plate / ("p%d" % page))
    import collections
    owners = collections.Counter()
    for r in rec["observations"]:
        if r.get("quantity") == "claimed_area":
            d = r.get("detail") or {}
            owners[(d.get("owner"), d.get("unit"))] += 1
            if d.get("owner") == "word" and owners[(d.get("owner"), d.get("unit"))] == 1:
                print("first word claim keys:", list(d), "value", str(r.get("value"))[:200])
    print("claim owners on page:", dict(owners))
    for r in rec["observations"]:
        d = r.get("detail") or {}
        q = r.get("quantity")
        bb = d.get("bbox_page_px") or d.get("rect_page_px") or d.get("box_page_px")
        if q == "claimed_area":
            bb = r.get("value") if d.get("unit") == "area" else (d.get("bbox_page_px") or bb)
        if not bb or not isinstance(bb, (list, tuple)) or len(bb) != 4:
            continue
        try:
            bx = [float(v) for v in bb]
        except (TypeError, ValueError):
            continue
        if bx[2] < x0 or bx[0] > x1 or bx[3] < y0 or bx[1] > y1:
            continue
        if q in ("claimed_area", "word", "text", "barline", "page_word", "direction_text") or "word" in str(q) or "bar" in str(q):
            print(q, r.get("value"), d.get("owner"), d.get("unit"), [round(v) for v in bx], str({k: d[k] for k in list(d)[:6] if k not in ("points",)})[:200])


if __name__ == "__main__":
    main(sys.argv[1:])
