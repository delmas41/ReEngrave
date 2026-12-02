"""ROADMAP 2.377 step 0 -- list the saved GATHER rows of one page that lie in a page-px window (hairpin / arc / claim rows), to trace a case.

    python3 benchmarks/hairpin-claim-2026-12/near.py OBS.jsonl X0 Y0 X1 Y1 [quantity ...]
"""
import json
import sys

F = sys.argv[1]
X0, Y0, X1, Y1 = map(float, sys.argv[2:6])
QS = set(sys.argv[6:]) or {"wedge_box", "page_arc", "claimed_area", "glyph_box", "page_mark", "page_mark_owner"}
for line in open(F):
    o = json.loads(line)
    q = o.get("quantity")
    if q not in QS:
        continue
    d = o.get("detail") or {}
    b = d.get("bbox_page_px") or d.get("box_page_px")
    v = o.get("value")
    if b is None and q == "claimed_area" and isinstance(v, (list, str)):
        b = json.loads(v) if isinstance(v, str) else v
    if not b or len(b) != 4 or not all(isinstance(t, (int, float)) for t in b):
        continue
    if not (b[0] < X1 and b[2] > X0 and b[1] < Y1 and b[3] > Y0):
        continue
    keep = {k: d[k] for k in ("owner", "unit", "cls", "kind", "verdict", "reason", "source", "stage") if k in d}
    print(q, o.get("id"), o.get("subject"), o.get("reader"), json.dumps(v, default=str)[:70], [round(t) for t in b], keep)
