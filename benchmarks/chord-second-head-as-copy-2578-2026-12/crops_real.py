"""2.578 -- zoomed look at chosen cases: python3 crops_real.py trace.json OUT.png R_subj:other,other ...  (R red; others blue; every other notehead box grey)"""
import json, sys
import numpy as np
from PIL import Image, ImageDraw
SC = "/private/tmp/claude-501/s/939606582134/scratchpad/"
R = json.load(open(sys.argv[1])); B = {b["subj"]: b for b in R["boxes"]}
tiles = []
for spec in sys.argv[3:]:
    rs, *oth = spec.split(":"); oth = oth[0].split(",") if oth and oth[0] else []
    r = B[rs]; ks = [B[o] for o in oth]; u = r["u"]
    allb = [r] + ks
    x0 = min(b["box"][0] for b in allb) - 1.8 * u; x1 = max(b["box"][2] for b in allb) + 1.8 * u
    y0 = min(b["box"][1] for b in allb) - 1.8 * u; y1 = max(b["box"][3] for b in allb) + 1.8 * u
    a = np.load(SC + "rgb_%s_%d.npy" % (r["plate"], r["page"]), mmap_mode="r"); H, W = a.shape[:2]
    X0, Y0, X1, Y1 = int(max(0, x0)), int(max(0, y0)), int(min(W, x1)), int(min(H, y1))
    im = Image.fromarray(np.array(a[Y0:Y1, X0:X1])); f = min(5.0, 330.0 / im.height, 300.0 / im.width) if im.height > 0 else 3
    f = max(f, 2.0)
    im = im.resize((int(im.width * f), int(im.height * f)), Image.LANCZOS); d = ImageDraw.Draw(im)
    for b in R["boxes"]:
        if b["plate"] == r["plate"] and b["page"] == r["page"] and b["subj"] not in [r["subj"]] + oth and b["box"][0] < x1 and b["box"][2] > x0 and b["box"][1] < y1 and b["box"][3] > y0:
            d.rectangle([(b["box"][0] - X0) * f, (b["box"][1] - Y0) * f, (b["box"][2] - X0) * f, (b["box"][3] - Y0) * f], outline=(170, 170, 170), width=1)
    for b, col in [(k, (0, 90, 255)) for k in ks] + [(r, (255, 0, 0))]:
        d.rectangle([(b["box"][0] - X0) * f, (b["box"][1] - Y0) * f, (b["box"][2] - X0) * f, (b["box"][3] - Y0) * f], outline=col, width=1)
    T = Image.new("RGB", (max(320, im.width + 4), im.height + 26), "white"); T.paste(im, (2, 26))
    ImageDraw.Draw(T).text((2, 2), "%s p%d %s %s" % (rs[6:], r["page"], r["fate"], r["why"] or ""), fill=(0, 0, 0))
    ImageDraw.Draw(T).text((2, 13), "R pos %s | %s" % (None if r["pos"] is None else round(r["pos"], 1), " ".join("%s:%s" % (k["subj"][-4:], None if k["pos"] is None else round(k["pos"], 1)) for k in ks)), fill=(0, 0, 0))
    tiles.append(T)
cols = 3; rows = (len(tiles) + cols - 1) // cols
rh = [max(t.height for t in tiles[r * cols:(r + 1) * cols]) for r in range(rows)]
cw = max(t.width for t in tiles)
S = Image.new("RGB", (cols * (cw + 4), sum(rh) + 4 * rows), "white"); y = 0
for r_ in range(rows):
    for c, t in enumerate(tiles[r_ * cols:(r_ + 1) * cols]): S.paste(t, (c * (cw + 4), y))
    y += rh[r_] + 4
S.save(sys.argv[2]); print(S.size)
