"""2.595 r1: diagnostic crop sheets for OUR look (never an owner tile): each item's bar and its neighbours on the pipeline's page raster, with
the page-ink runs drawn over it (green = written, red = abstained, orange = kind unread; a dot at each traced point) and the stems the
binder saw (blue thin boxes).

    python3 sheet.py PLATE PROBE.json RASTER_DIR OUT.png  "page,system,staff,cell[,label]" ...  (cells from his truth places)"""
import json, sys, os, re
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.getcwd())
from tools.omr.staged import bar_truth as BT
PL, PROBE, RD, OUT = sys.argv[1:5]
ITEMS = sys.argv[5:]
P = json.load(open(PROBE))
T = BT.load_truth(PL)
box = {}
for (pl, pg), bars in T.items():
    for b in bars:
        p = b["place"]
        box[(pg, p["system"], p["staff"], p["cell"])] = (p.get("cell_box_page_px"), p.get("bar"), p.get("staff_name"))
status = {}
for r in P["runs"]:
    status[r.get("row")] = "kind_unread" if r.get("kind_unread") else r.get("status")
col = {"written": (0, 160, 0), "abstained": (220, 0, 0), "kind_unread": (255, 140, 0), None: (150, 150, 150)}
tiles = []
for it in ITEMS:
    f = it.split(",")
    pg, sy, st, ce = (int(x) for x in f[:4])
    lab = f[4] if len(f) > 4 else ""
    bb = [box.get((pg, sy, st, c)) for c in (ce - 1, ce, ce + 1)]
    bs = [b[0] for b in bb if b and b[0]]
    if not bs:
        print("no box", it); continue
    x0 = min(b[0] for b in bs); x1 = max(b[2] for b in bs); y0 = min(b[1] for b in bs); y1 = max(b[3] for b in bs)
    ras = np.load(os.path.join(RD, "%s_%d.npy" % (PL, pg)), mmap_mode="r")
    pad = 40
    X0, Y0, X1, Y1 = int(max(0, x0 - pad)), int(max(0, y0 - pad)), int(min(ras.shape[1], x1 + pad)), int(min(ras.shape[0], y1 + pad))
    im = Image.fromarray(np.where(ras[Y0:Y1, X0:X1], 0, 255).astype(np.uint8)).convert("RGB")
    d = ImageDraw.Draw(im)
    cb = box.get((pg, sy, st, ce))[0]
    d.rectangle([cb[0] - X0, cb[1] - Y0, cb[2] - X0, cb[3] - Y0], outline=(180, 180, 255))
    for rid, row in P["rows"].items():
        if row["subject"] != "page/%d" % pg or not row.get("points"):
            continue
        pts = [(x - X0, y - Y0) for x, y in row["points"]]
        if not any(0 <= x < X1 - X0 and 0 <= y < Y1 - Y0 for x, y in pts):
            continue
        c = col.get(status.get(rid), (150, 150, 150))
        d.line(pts, fill=c, width=1)
        for x, y in pts[::3]:
            d.ellipse([x - 1, y - 1, x + 1, y + 1], fill=c)
        d.text((pts[0][0], pts[0][1] - 10), str(row.get("ordinal")), fill=c)
    name = box.get((pg, sy, st, ce))
    tiles.append((im, "%s p%d %s bar %s %s" % (PL, pg, name[2], name[1], lab)))
if tiles:
    W = max(t[0].width for t in tiles); H = sum(t[0].height + 16 for t in tiles)
    sheet = Image.new("RGB", (W, H), "white")
    y = 0
    d = ImageDraw.Draw(sheet)
    for im, lab in tiles:
        d.text((2, y + 2), lab, fill=(0, 0, 0)); sheet.paste(im, (0, y + 16)); y += im.height + 16
    sheet.save(OUT)
    print("wrote", OUT, len(tiles))
