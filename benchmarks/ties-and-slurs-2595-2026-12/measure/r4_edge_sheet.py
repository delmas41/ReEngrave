"""2.595 r4: crop sheet (OURS, for the lane's own look; not an owner tile) of every leaving edge piece: left, the leaving note and the piece's end
(the raster); right, the same staff's first note on the next system and the 8 spaces before it (where a pickup piece would stand). Thin box: the box
key the run bound (left) / the rule's target (right).
    python3 r4_edge_sheet.py PLATE EDGE.json PROBE.json RASTER_DIR OUT.png"""
import json, sys, os
import numpy as np
from PIL import Image, ImageDraw
PL, EJ, PROBE, RD, OUT = sys.argv[1:6]
E = json.load(open(EJ)); P = json.load(open(PROBE))
xy = {}
for s in P["stems"]:
    for h in s["heads"]:
        xy[h["key"]] = (h["cx"], h["cy"], h["w"], h["h"])
for c in P["calls"]:
    for h in c["heads"]:
        xy.setdefault(h["key"], (h["cx"], h["cy"], h["w"], h["h"]))
rows_xy = {r: P["rows"][r] for r in P["rows"]}
def crop(pg, x0, y0, x1, y1, box=None, ends=None):
    f = os.path.join(RD, "%s_%d.npy" % (PL, pg))
    if not os.path.exists(f):
        return Image.new("RGB", (int(x1 - x0), int(y1 - y0)), (220, 220, 220))
    a = np.load(f, mmap_mode="r"); H, W = a.shape
    x0, y0, x1, y1 = max(0, int(x0)), max(0, int(y0)), min(W, int(x1)), min(H, int(y1))
    im = Image.fromarray(np.where(np.asarray(a[y0:y1, x0:x1]), 0, 255).astype("uint8")).convert("RGB")
    d = ImageDraw.Draw(im)
    if box:
        cx, cy, w, h = box
        d.rectangle([cx - w / 2 - x0, cy - h / 2 - y0, cx + w / 2 - x0, cy + h / 2 - y0], outline=(0, 90, 255))
    return im
tiles = []
for r in E["rows"]:
    for g in r["leaving"]:
        if not g.get("target"):
            continue
        sp = 15.75 if PL == "litolff" else 27.5
        a = xy.get(g["head"]); b = xy.get(g["target"])
        if not a or not b:
            continue
        pa = int(g["head"].split("/")[1]); pb = int(g["target"].split("/")[1])
        L = crop(pa, a[0] - 3 * sp, a[1] - 4 * sp, a[0] + 9 * sp, a[1] + 4 * sp, a)
        R = crop(pb, b[0] - 9 * sp, b[1] - 4 * sp, b[0] + 3 * sp, b[1] + 4 * sp, b)
        t = Image.new("RGB", (L.width + R.width + 10, max(L.height, R.height) + 16), "white")
        t.paste(L, (0, 16)); t.paste(R, (L.width + 10, 16))
        ImageDraw.Draw(t).text((2, 2), "%s %s %s->%s %s | truth %s" % (g["row"], r["name"], g["pitch"], g["target_pitch"], g["rule_kind"], g.get("truth")), fill=(0, 0, 0))
        tiles.append(t)
W = max(t.width for t in tiles); Hh = sum(t.height + 6 for t in tiles)
sheet = Image.new("RGB", (W, Hh), "white"); y = 0
for t in tiles:
    sheet.paste(t, (0, y)); y += t.height + 6
sheet.save(OUT); print(OUT, len(tiles))
