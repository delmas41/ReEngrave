"""ROADMAP 2.578 -- contact sheets of refused-duplicate boxes: the refused box R (red) and the box it was refused for, K (blue), thin, at their own size,
on the page raster (no ink drawn).  python3 cropsheet.py trace.json OUT_PREFIX IDX,IDX,...   (idx = position in trace.json 'pairs')"""
import json, sys
import numpy as np
from PIL import Image, ImageDraw
SC = "/private/tmp/claude-501/s/939606582134/scratchpad/"
R = json.load(open(sys.argv[1])); B = {b["subj"]: b for b in R["boxes"]}
idx = [int(x) for x in sys.argv[3].split(",")] if len(sys.argv) > 3 and sys.argv[3] != "all" else range(len(R["pairs"]))
RAS = {}
def ras(plate, page):
    k = (plate, page)
    if k not in RAS: RAS[k] = np.load(SC + "rgb_%s_%d.npy" % (plate, page), mmap_mode="r")
    return RAS[k]
tiles = []
for i in idx:
    p = R["pairs"][i]; r = B[p["subj"]]; k = B[p["keeper"]]; u = r["u"]
    x0 = min(r["box"][0], k["box"][0]) - 2.0 * u; x1 = max(r["box"][2], k["box"][2]) + 2.0 * u
    y0 = min(r["box"][1], k["box"][1]) - 2.0 * u; y1 = max(r["box"][3], k["box"][3]) + 2.0 * u
    a = ras(p["plate"], p["page"]); H, W = a.shape[:2]
    X0, Y0, X1, Y1 = int(max(0, x0)), int(max(0, y0)), int(min(W, x1)), int(min(H, y1))
    im = Image.fromarray(np.array(a[Y0:Y1, X0:X1]))
    f = max(1.0, min(3.0, 190.0 / max(1, im.height)))
    f = min(f, 230.0 / max(1, im.width)) if im.width * f > 230 else f
    im = im.resize((max(1, int(im.width * f)), max(1, int(im.height * f))), Image.LANCZOS)
    d = ImageDraw.Draw(im)
    for b, col in ((k, (0, 90, 255)), (r, (255, 0, 0))):
        d.rectangle([(b["box"][0] - X0) * f, (b["box"][1] - Y0) * f, (b["box"][2] - X0) * f, (b["box"][3] - Y0) * f], outline=col, width=1)
    cap = "#%d %s p%d %s" % (i, p["plate"][:3], p["page"], p["reason"][:5])
    T = Image.new("RGB", (240, im.height + 28), "white"); T.paste(im, (2, 28)); ImageDraw.Draw(T).text((2, 2), cap, fill=(0, 0, 0))
    ImageDraw.Draw(T).text((2, 14), "R pos %s K pos %s %s" % (None if r["pos"] is None else round(r["pos"], 1), None if k["pos"] is None else round(k["pos"], 1), k["fate"][:6]), fill=(0, 0, 0))
    tiles.append(T)
cols = 4; n = 0
for s in range(0, len(tiles), 12):
    ch = tiles[s:s + 12]; rows = (len(ch) + cols - 1) // cols
    rh = [max(t.height for t in ch[r * cols:(r + 1) * cols]) for r in range(rows)]
    S = Image.new("RGB", (cols * 244, sum(rh) + 4 * rows), "white"); y = 0
    for r in range(rows):
        for c, t in enumerate(ch[r * cols:(r + 1) * cols]): S.paste(t, (c * 244, y))
        y += rh[r] + 4
    S.save("%s_%d.png" % (sys.argv[2], n)); n += 1
print("sheets", n)
