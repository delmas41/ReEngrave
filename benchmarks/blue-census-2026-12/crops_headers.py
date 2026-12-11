"""ROADMAP 2.426 (read-only): the left end (clef + key) of the staff-lines whose notes were written blue by fill_part_key / carry_clef_past_unread_mark.
python3 crops_headers.py PLATE RULE -> out/print/2426-census/<plate>/HEADERS_<rule>.png  (8 largest staff-lines, thin blue box on the first blue note)"""
import json, sys, os, collections
sys.path.insert(0, os.getcwd())
import cv2, numpy as np
from tools.omr.preprocessing import render_page
LIB = "/Users/seanjohnson/Desktop/ReEngrave/library/"
PDF = {"litolff": LIB + "editions/beethoven/symphony-5-op67/beethoven--symphony-5-op67--henry-litolff-s-verlag-1870--imslp984073.pdf",
       "brahms": LIB + "editions/brahms/symphony-1-op68/brahms--symphony-1-op68--breitkopf-hartel-brahms--imslp317803.pdf"}
plate, rule = sys.argv[1:3]
J = [h for h in json.load(open("benchmarks/blue-census-2026-12/joined_%s.json" % plate)) if h["kind"] == "note" and h["rule"] == rule]
g = collections.defaultdict(list)
for h in J: g[tuple(h["rg"].split("/")[1:4])].append(h)
top = sorted(g.items(), key=lambda kv: -len(kv[1]))[:8]
W, H = 900, 230; tiles = []
for (pg, sy, st), hs in top:
    im = render_page(PDF[plate], int(pg)).rgb
    cy = int(np.median([h["cy"] for h in hs])); first = min(hs, key=lambda h: h["cx"])
    y0 = max(0, cy - H // 2); X0 = 120 if plate == "litolff" else max(0, int(min(h["cx"] for h in hs)) - 1000); X0 = min(X0, im.shape[1] - W); c = im[y0:y0 + H, X0:X0 + W].copy()
    b = [int(t) for t in first["box"]]; cv2.rectangle(c, (b[0] - X0, b[1] - y0), (b[2] - X0, b[3] - y0), (235, 111, 31), 1) if 0 <= b[0] - X0 and b[2] - X0 < W else None
    cv2.putText(c, "%s p%s sys%s staff%s  %d blue notes" % (hs[0]["part"], pg, sy, st, len(hs)), (4, 14), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (200, 0, 0), 1)
    tiles.append(c); del im
while len(tiles) % 2: tiles.append(np.full_like(tiles[0], 255))
rows = [np.concatenate([tiles[i], np.full((H, 10, 3), 255, np.uint8), tiles[i + 1]], axis=1) for i in range(0, len(tiles), 2)]
out = rows[0]
for r in rows[1:]: out = np.concatenate([out, np.full((6, rows[0].shape[1], 3), 255, np.uint8), r], axis=0)
od = "out/print/2426-census/" + plate; os.makedirs(od, exist_ok=True)
cv2.imwrite(os.path.join(od, "HEADERS_%s.png" % rule), cv2.cvtColor(out, cv2.COLOR_RGB2BGR)); print(plate, rule, len(top))
