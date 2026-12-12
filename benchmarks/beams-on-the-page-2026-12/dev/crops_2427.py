"""crops of every entry of a sorted page list whose key matches. python3 crops2.py PLATE SORTED.json KEYPREFIX OUT.png [N]"""
import json, sys, os
sys.path.insert(0, os.getcwd())
import cv2, numpy as np
from tools.omr.preprocessing import render_page
LIB = "/Users/seanjohnson/Desktop/ReEngrave/library/"
PDF = {"litolff": LIB + "editions/beethoven/symphony-5-op67/beethoven--symphony-5-op67--henry-litolff-s-verlag-1870--imslp984073.pdf",
       "brahms": LIB + "editions/brahms/symphony-1-op68/brahms--symphony-1-op68--breitkopf-hartel-brahms--imslp317803.pdf"}
plate, sf, pref, outn = sys.argv[1:5]; n = int(sys.argv[5]) if len(sys.argv) > 5 else 99
V = [v for v in json.load(open(sf)) if v["key"].startswith(pref) and v["box"]][:n]
if not V: sys.exit("none")
pg = int(V[0]["subject"].split("/")[1]); im = render_page(PDF[plate], pg).rgb; Hh, Ww = im.shape[:2]
W, H = 460, 260; tiles = []
for v in V:
    b = [int(round(float(x))) for x in v["box"]]
    cx, cy = (b[0] + b[2]) // 2, (b[1] + b[3]) // 2
    x0 = max(0, min(Ww - W, cx - W // 2)); y0 = max(0, min(Hh - H, cy - H // 2))
    c = im[y0:y0 + H, x0:x0 + W].copy()
    cv2.rectangle(c, (b[0] - x0 - 2, b[1] - y0 - 2), (b[2] - x0 + 2, b[3] - y0 + 2), (255, 140, 0), 1)
    cv2.putText(c, "%s %s" % (v["subject"][6:], v["key"][:28]), (3, 13), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (200, 0, 0), 1)
    tiles.append(c)
while len(tiles) % 3: tiles.append(np.full_like(tiles[0], 255))
rows = [np.concatenate([tiles[i], np.full((H, 6, 3), 255, np.uint8), tiles[i + 1], np.full((H, 6, 3), 255, np.uint8), tiles[i + 2]], axis=1) for i in range(0, len(tiles), 3)]
out = np.concatenate([np.concatenate([r, np.full((5, r.shape[1], 3), 255, np.uint8)], axis=0) for r in rows], axis=0)
cv2.imwrite(outn, cv2.cvtColor(out, cv2.COLOR_RGB2BGR)); print(len(V))
