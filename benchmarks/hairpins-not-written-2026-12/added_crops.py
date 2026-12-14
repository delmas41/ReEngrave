"""ROADMAP 2.483: crops of every hairpin the flag ADDS (found ON, nothing overlapping it found OFF). python3 added_crops.py PLATE MULTI.json OUTDIR"""
import json, sys, os, fitz, numpy as np
from PIL import Image, ImageDraw
EDS = {"brahms": "library/editions/brahms/symphony-1-op68/brahms--symphony-1-op68--breitkopf-hartel-brahms--imslp317803.pdf",
       "litolff": "library/editions/beethoven/symphony-5-op67/beethoven--symphony-5-op67--henry-litolff-s-verlag-1870--imslp984073.pdf"}
plate, mj, out = sys.argv[1], json.load(open(sys.argv[2])), sys.argv[3]
os.makedirs(out, exist_ok=True)
doc = fitz.open(EDS[plate]); tiles = []; adds = []
for page, d in mj.items():
    off, on = d["arms"]["off"], d["arms"]["on"]
    for f in on:
        if not any(o["staff"] == f["staff"] and min(o["x"] + o["w"], f["x"] + f["w"]) > max(o["x"], f["x"]) for o in off):
            adds.append((int(page), f))
    if not any(int(page) == a[0] for a in adds): continue
print(plate, "added", len(adds), "per page", {p: sum(1 for a in adds if a[0] == p) for p in sorted({a[0] for a in adds})})
imgs = {}
for k, (page, f) in enumerate(adds):
    if page not in imgs:
        imgs[page] = Image.frombytes("L", (0, 0), b"") if False else None
        pm = doc[page].get_pixmap(dpi=600, colorspace=fitz.csGRAY); imgs[page] = Image.frombytes("L", (pm.width, pm.height), pm.samples).convert("RGB")
    im = imgs[page]; cx, cy = f["x"] + f["w"] // 2, f["y"] + f["h"] // 2
    W = max(f["w"] + 200, 420); H = 170
    c = im.crop((cx - W // 2, cy - H // 2, cx + W // 2, cy + H // 2)); dr = ImageDraw.Draw(c)
    dr.rectangle((f["x"] - (cx - W // 2) - 2, f["y"] - (cy - H // 2) - 2, f["x"] + f["w"] - (cx - W // 2) + 2, f["y"] + f["h"] - (cy - H // 2) + 2), outline=(255, 0, 0), width=2)
    dr.text((3, 3), "%s p%d sys/staff %s %s x%d" % (plate, page, f["sys_st"], f["kind"][:4], f["x"]), fill=(0, 0, 255))
    tiles.append(c)
for part in range(0, len(tiles), 8):
    ts = tiles[part:part + 8]; w = max(t.width for t in ts)
    sheet = Image.new("RGB", (2 * w + 10, 4 * 180), (255, 255, 255))
    for i, t in enumerate(ts): sheet.paste(t, ((i % 2) * (w + 10), (i // 2) * 180))
    sheet.save(os.path.join(out, "added_%s_%02d.png" % (plate, part // 8)))
json.dump([dict(page=p, **f) for p, f in adds], open(os.path.join(out, "added_%s.json" % plate), "w"))
