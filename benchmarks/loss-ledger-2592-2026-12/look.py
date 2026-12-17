"""2.592: the lane's own look (not a sheet for Sean): crops of ledger rows with the lane's search window drawn in red and
our boxes of its kind in blue. usage: look.py ledger.json OUT.png 'python filter over r' [max]"""
import json, sys
import numpy as np
from PIL import Image, ImageDraw
SCR = "/private/tmp/claude-501/s/939606582134/scratchpad/"
L = json.load(open(sys.argv[1]))["lost"]
f = eval("lambda r: " + sys.argv[3])
rows = [r for r in L if f(r)][: int(sys.argv[4]) if len(sys.argv) > 4 else 12]
tiles = []
for r in rows:
    a = np.load(SCR + "rgb_%s_%d.npy" % (r["plate"], r["page"]))
    u = r["u"]
    w = r["window"]
    x0, x1 = int(w[0] - 6 * u), int(w[2] + 6 * u)
    y0, y1 = int(w[1] - 5 * u), int(w[3] + 5 * u)
    x0, y0 = max(0, x0), max(0, y0)
    im = Image.fromarray(a[y0:y1, x0:x1].astype(np.uint8)).convert("RGB")
    d = ImageDraw.Draw(im)
    d.rectangle([w[0] - x0, w[1] - y0, w[2] - x0, w[3] - y0], outline=(255, 0, 0), width=2)
    for b in r.get("own_boxes") or []:
        bb = b["box"]
        d.rectangle([bb[0] - x0, bb[1] - y0, bb[2] - x0, bb[3] - y0], outline=(0, 0, 255), width=1)
    d.text((3, 3), "%s p%d %s %s %s | %s" % (r["plate"][:3], r["page"], r["where"], r["sub"][:28], r.get("got") or "", r["why"][:70]), fill=(200, 0, 200))
    im.thumbnail((900, 500))
    tiles.append(im)
W = max(t.width for t in tiles); H = sum(t.height + 4 for t in tiles)
out = Image.new("RGB", (W, H), "white"); y = 0
for t in tiles:
    out.paste(t, (0, y)); y += t.height + 4
out.save(sys.argv[2])
print(len(tiles))
