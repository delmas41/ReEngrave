"""ROADMAP 2.426 (read-only): 8 print crops per unwritten bucket -> out/print/2426-census/<plate>/UNWRITTEN_<name>.png. Thin orange box = the detector's own box (ours, a place to look).
python3 crops_unwritten.py PLATE   (buckets chosen by (cause, fate, duration-verdict prefix) below)"""
import json, sys, os, random
sys.path.insert(0, os.getcwd())
import cv2, numpy as np
from tools.omr.preprocessing import render_page
LIB = "/Users/seanjohnson/Desktop/ReEngrave/library/"
PDF = {"litolff": LIB + "editions/beethoven/symphony-5-op67/beethoven--symphony-5-op67--henry-litolff-s-verlag-1870--imslp984073.pdf",
       "brahms": LIB + "editions/brahms/symphony-1-op68/brahms--symphony-1-op68--breitkopf-hartel-brahms--imslp317803.pdf"}
plate = sys.argv[1]
R = json.load(open("benchmarks/blue-census-2026-12/unwritten_%s.json" % plate))
B = {"beams_ambiguous": lambda x: x["fate"] == "duration_narrowed" and "beams_ambiguous" in x["duration"],
     "too_narrow": lambda x: x["cause"] == "too_narrow", "clipped": lambda x: x["cause"] == "clipped",
     "chord_value_undecided": lambda x: x["fate"] == "chord_value_undecided",
     "owned_by_another_staff": lambda x: x["fate"] == "owned_by_another_staff",
     "other_stem_end_or_relocation": lambda x: x["cause"] == "other"}
random.seed(26)
picks = {}
for name, f in B.items():
    pool = [m for x in R if f(x) for m in x["examples"]]
    # examples are already <=8 per key; draw 8 across keys
    picks[name] = random.sample(pool, min(8, len(pool)))
need = sorted({m[1] for v in picks.values() for m in v}); tiles = {k: [None] * len(v) for k, v in picks.items()}
W, H = 620, 250
for pg in need:
    im = render_page(PDF[plate], pg).rgb; Hh, Ww = im.shape[:2]
    for bk, v in picks.items():
        for i, (key, page, box) in enumerate(v):
            if page != pg: continue
            cx, cy = (box[0] + box[2]) // 2, (box[1] + box[3]) // 2
            x0 = max(0, min(Ww - W, cx - W // 2)); y0 = max(0, min(Hh - H, cy - H // 2))
            c = im[y0:y0 + H, x0:x0 + W].copy()
            cv2.rectangle(c, (box[0] - x0, box[1] - y0), (box[2] - x0, box[3] - y0), (255, 140, 0), 1)
            cv2.putText(c, "%s p%d" % (key, pg), (4, 14), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (200, 0, 0), 1)
            tiles[bk][i] = c
    del im
od = "out/print/2426-census/" + plate; os.makedirs(od, exist_ok=True)
for bk, ts in tiles.items():
    ts = [t for t in ts if t is not None]
    if not ts: continue
    while len(ts) % 2: ts.append(np.full_like(ts[0], 255))
    rows = [np.concatenate([ts[i], np.full((H, 10, 3), 255, np.uint8), ts[i + 1]], axis=1) for i in range(0, len(ts), 2)]
    out = rows[0]
    for r in rows[1:]: out = np.concatenate([out, np.full((6, rows[0].shape[1], 3), 255, np.uint8), r], axis=0)
    cv2.imwrite(os.path.join(od, "UNWRITTEN_" + bk + ".png"), cv2.cvtColor(out, cv2.COLOR_RGB2BGR)); print(bk, len(ts))
