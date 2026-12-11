"""ROADMAP 2.421 (read-only): contact sheets of the print for the lost arc runs, 8 per bucket (random, seed 7, UNJUDGED runs first choice: Sean's judged ones settle themselves).
usage: crops.py PLATE ANALYSE.json BUCKET_REASON N OUTPNG   (BUCKET_REASON = the reason word, exact; page index = record page - 1)
A thin green box on the traced ink and the cell number; nothing else of ours."""
import json, sys, random
import cv2, numpy as np
sys.path.insert(0, "/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a85091cd8d43358e0")
from tools.omr.preprocessing import render_page
LIB = "/Users/seanjohnson/Desktop/ReEngrave/library/"
PDF = {"litolff": LIB + "editions/beethoven/symphony-5-op67/beethoven--symphony-5-op67--henry-litolff-s-verlag-1870--imslp984073.pdf",
       "brahms": LIB + "editions/brahms/symphony-1-op68/brahms--symphony-1-op68--breitkopf-hartel-brahms--imslp317803.pdf"}
BASE = {"litolff": 0, "brahms": 0}      # print page index = record page (checked: ink along the traced run points, 99% at dy 0 on Litolff p2, p4)
plate, an, reason, n, out = sys.argv[1:6]
A = json.load(open(an))
rows = [r for r in A["rows"] if not r["second_half"] and r["bbox"] and r["bucket"][2] == reason]
random.Random(7).shuffle(rows)
rows = sorted(rows, key=lambda r: r["judged"] is not None)[: int(n)]
rows.sort(key=lambda r: r["page"])
CW, CH = 560, 330
cells, cache = [], {}
for i, r in enumerate(rows):
    p = r["page"]
    if p not in cache:
        cache = {p: render_page(PDF[plate], p - BASE[plate]).rgb}
    img = cache[p]
    x0, y0, x1, y1 = [int(v) for v in r["bbox"]]
    w, h = max(x1 - x0 + 160, 420), max(y1 - y0 + 150, 240)
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    a, b = max(0, cx - w // 2), max(0, cy - h // 2)
    c = img[b:b + h, a:a + w].copy()
    cv2.rectangle(c, (x0 - a, y0 - b), (x1 - a, y1 - b), (0, 150, 0), 1)
    s = min(CW / c.shape[1], CH / c.shape[0])
    c = cv2.resize(c, (int(c.shape[1] * s), int(c.shape[0] * s)), interpolation=cv2.INTER_AREA)
    cell = np.full((CH, CW, 3), 255, np.uint8)
    cell[:c.shape[0], :c.shape[1]] = c
    cv2.putText(cell, "%d p%d %s" % (i + 1, p, (r["judged"] or {}).get("sean", "")), (4, CH - 6), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 200), 1)
    cv2.rectangle(cell, (0, 0), (CW - 1, CH - 1), (180, 180, 180), 1)
    cells.append(cell)
    print(i + 1, "p%d" % p, [int(v) for v in r["bbox"]], r["end_state"], (r["judged"] or {}).get("sean"))
while len(cells) % 2:
    cells.append(np.full((CH, CW, 3), 255, np.uint8))
sheet = np.vstack([np.hstack(cells[j:j + 2]) for j in range(0, len(cells), 2)])
cv2.imwrite(out, cv2.cvtColor(sheet, cv2.COLOR_RGB2BGR))
