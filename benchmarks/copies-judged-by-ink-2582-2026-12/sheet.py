import json, numpy as np, sys
from PIL import Image, ImageDraw
SC = "/private/tmp/claude-501/s/939606582134/scratchpad/"
P = json.load(open(sys.argv[1])); which = sys.argv[2]; idx = [int(i) for i in sys.argv[3].split(",")] if len(sys.argv) > 3 else range(len(P))
ras = {}
tiles = []
for i in idx:
    p = P[i]; key = "%s_%d" % (p["plate"], p["page"])
    if key not in ras: ras[key] = np.load(SC + "rgb_%s.npy" % key, mmap_mode="r")
    a = ras[key]; u = p["u"]; k = p["keepers"][0]
    x0 = min(p["box"][0], k["box"][0]) - 1.5*u; x1 = max(p["box"][2], k["box"][2]) + 1.5*u
    y0 = min(p["box"][1], k["box"][1]) - 1.5*u; y1 = max(p["box"][3], k["box"][3]) + 1.5*u
    x0, y0 = int(max(0, x0)), int(max(0, y0)); x1, y1 = int(x1), int(y1)
    im = Image.fromarray(np.ascontiguousarray(a[y0:y1, x0:x1])).convert("RGB")
    s = 4 if u < 20 else 2
    im = im.resize((im.width*s, im.height*s), Image.NEAREST); d = ImageDraw.Draw(im)
    for bb, col in ((k["box"], (0,160,0)), (p["box"], (220,0,0))):
        d.rectangle([(bb[0]-x0)*s, (bb[1]-y0)*s, (bb[2]-x0)*s, (bb[3]-y0)*s], outline=col, width=1)
    lab = "%d %s %s %s" % (i, p["reason"][:6], p["label"][:10], (p["lost"][0][:22] if p["lost"] else ""))
    can = Image.new("RGB", (max(im.width, 260), im.height + 14), "white"); can.paste(im, (0, 14)); ImageDraw.Draw(can).text((2, 1), lab, fill=(0,0,200))
    tiles.append(can)
W = 1600; x = y = rowh = 0; pos = []
for t in tiles:
    if x + t.width > W: x = 0; y += rowh + 6; rowh = 0
    pos.append((x, y)); x += t.width + 6; rowh = max(rowh, t.height)
sheet = Image.new("RGB", (W, y + rowh), (230,230,230))
for t, q in zip(tiles, pos): sheet.paste(t, q)
sheet.save(which)
print(sheet.size)
