"""r15b step 1: crop sheets. Each head twice: tight (x4/x2.5) and with its bar; a small red tick LEFT of the head only says which head."""
import json, pickle, numpy as np
from PIL import Image, ImageDraw
P = "../probe-S/"
sel = json.load(open("key.json")); out = []; seen = set()
for x in sel:
    if x["s"] in seen: continue
    seen.add(x["s"]); out.append(x)
json.dump(out, open("key41.json", "w"))
M = {pl: pickle.load(open("../r15/m_%s.pkl" % pl, "rb")) for pl in ("litolff", "brahms")}
_r = {}
def raster(pl, p):
    if (pl, p) not in _r: _r[(pl, p)] = np.load(P + "bin_%s_%d.npy" % (pl, p))
    return _r[(pl, p)]
def crop(a, x0, y0, x1, y1):
    H, W = a.shape; c = np.full((y1 - y0, x1 - x0), 255, np.uint8)
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
    c[ya - y0:yb - y0, xa - x0:xb - x0] = a[ya:yb, xa:xb]; return c
tiles = []
for i, x in enumerate(out):
    pl = x["plate"]; p = int(x["s"].split("/")[1]); a = raster(pl, p)
    cls, bb = M[pl]["D"]["box"][x["s"]]; h = M[pl]["heads"][x["s"]]; sp = h["sp"]
    cx, cy = (bb[0] + bb[2]) / 2, (bb[1] + bb[3]) / 2
    z = 4 if pl == "litolff" else 2.4
    tw, th_ = int(2.2 * sp), int(3.2 * sp)
    t = crop(a, int(cx - tw), int(cy - th_), int(cx + tw), int(cy + th_))
    T = Image.fromarray(t).convert("RGB").resize((int(t.shape[1] * z), int(t.shape[0] * z)), Image.NEAREST)
    d = ImageDraw.Draw(T); yy = (cy - (cy - th_)) * z; xx = (bb[0] - (cx - tw)) * z
    d.line([(max(0, xx - 0.9 * sp * z), yy), (max(0, xx - 0.35 * sp * z), yy)], fill=(230, 0, 0), width=3)
    bw, bh = int(10 * sp), int(6 * sp)
    b = crop(a, int(cx - bw), int(cy - bh), int(cx + bw), int(cy + bh))
    zb = 1.6 if pl == "litolff" else 0.95
    B = Image.fromarray(b).convert("RGB").resize((int(b.shape[1] * zb), int(b.shape[0] * zb)), Image.LANCZOS)
    d = ImageDraw.Draw(B); yy = bh * zb; xx = (bb[0] - (cx - bw)) * zb
    d.line([(xx - 1.2 * sp * zb, yy), (xx - 0.5 * sp * zb, yy)], fill=(230, 0, 0), width=2)
    W = T.width + B.width + 30; Hh = max(T.height, B.height) + 22
    tile = Image.new("RGB", (W, Hh), "white"); tile.paste(T, (0, 22)); tile.paste(B, (T.width + 30, 22))
    ImageDraw.Draw(tile).text((4, 4), "#%d  %s p%d" % (i, pl, p), fill=(0, 0, 0))
    tiles.append(tile)
for k in range(0, len(tiles), 6):
    g = tiles[k:k + 6]; W = max(t.width for t in g); H = sum(t.height for t in g) + 8 * len(g)
    S = Image.new("RGB", (W, H), (200, 200, 200)); y = 0
    for t in g: S.paste(t, (0, y)); y += t.height + 8
    S.save("look_%02d.png" % (k // 6))
print(len(tiles))
