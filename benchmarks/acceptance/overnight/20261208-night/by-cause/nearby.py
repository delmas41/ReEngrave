"""For each lost (GONE/REPLACED) note: what the OTHER file writes within 1.2 staff spaces of it (any glyph).
usage: nearby.py PLATE(lit|br)   -> prints and updates classified-PLATE.json with 'near'"""
import json, sys
sys.path.insert(0, ".")
from tools.omr.staged import lane_report as L
pl = sys.argv[1]; plate = {"lit": "litolff", "br": "brahms"}[pl]; U = L.PLATES[plate]["unit"]
R = "/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/overnight-20261208-night/compare/rank/"
A = json.load(open(R + plate + ".base-all.symbols.json")); B = json.load(open(R + plate + ".tag-all.symbols.json"))
S = "/private/tmp/claude-501/scr/classified-%s.json" % pl
rows = json.load(open(S))
for r in rows:
    if r["cls"] not in ("GONE", "REPLACED") or not r["box"]: continue
    src, oth = (A, B) if r["side"] == "lost" else (B, A)
    cx, cy = (r["box"][0] + r["box"][2]) / 2, (r["box"][1] + r["box"][3]) / 2
    near = [(h["kind"], h["type"], h["pitch"], h["rg"], round(((h["cx"] - cx) ** 2 + (h["cy"] - cy) ** 2) ** .5 / U, 2), h["blue"])
            for h in oth["hosts"] if h["page"] == r["page"] and h["kind"] in ("note", "rest") and abs(h["cx"] - cx) < 1.6 * U and abs(h["cy"] - cy) < 2.5 * U]
    near.sort(key=lambda t: t[4])
    r["near"] = near[:3]
    print(r["side"], r["rg"], r["value"], "->", near[:2])
json.dump(rows, open(S, "w"), indent=1)
