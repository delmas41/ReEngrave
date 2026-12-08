"""ROADMAP 2.405 -- every record box (any class, unclassed ink included) near a point on a page, with the exporter's fate and the
verdicts that name a reason. usage: near.py FACTS.json PAGE X Y [R=30]"""
import json
import sys

f = json.load(open(sys.argv[1]))
pg, x, y = int(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4])
R = float(sys.argv[5]) if len(sys.argv) > 5 else 30
for s, g in f["glyphs"].items():
    if g["page"] != pg or g["cls"] in ("staff", "ledgerLine"):
        continue
    b = g["box"]
    cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
    if abs(cx - x) < R and abs(cy - y) < R:
        v = {q: "%s/%s" % (z["outcome"], z["reason"]) for q, z in (g.get("v") or {}).items()}
        print(s, g["cls"], g.get("category"), [round(t) for t in b], g.get("fate"), v)
