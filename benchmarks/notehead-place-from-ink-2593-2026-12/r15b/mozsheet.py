import pickle, numpy as np, sys
from PIL import Image, ImageDraw
sys.path.insert(0, "../r15"); import wit as W
R = pickle.load(open("moz_wit.pkl", "rb")); H = R["heads"]
both = [r for r in R["res"] if r["W3"] is not None and r["W3"] != r["st"] and r["W2"] not in (None, r["st"])]
tiles = []
for i, r in enumerate(both):
    h = H[r["s"]]; p = h["p"]; a = np.load("bin_mozart_%d.npy" % p); sp = h["sp"]; cx, cy = h["cx"], h["cy"]
    L = h["L"]; y0 = int(min(L[0], cy) - 2.5 * sp); y1 = int(max(L[4], cy) + 2.5 * sp)
    t = a[y0:y1, int(cx - 4 * sp):int(cx + 4 * sp)]
    T = Image.fromarray(t).convert("RGB").resize((t.shape[1] * 2, t.shape[0] * 2), Image.NEAREST)
    d = ImageDraw.Draw(T); yy = (cy - y0) * 2; xx = (cx - 0.9 * sp - (cx - 4 * sp)) * 2
    d.line([(xx - 0.8 * sp * 2, yy), (xx, yy)], fill=(230, 0, 0), width=3)
    d.text((3, 3), "#%d %s plain step %s (0 = top line, down +); W2 %s W3 %s Wx %s" % (i, r["s"], r["st"], r["W2"], r["W3"], r["Wx"]), fill=(230, 0, 0))
    tiles.append(T)
W_ = sum(t.width for t in tiles) + 10 * len(tiles); Hh = max(t.height for t in tiles)
S = Image.new("RGB", (W_, Hh), "grey"); x = 0
for t in tiles: S.paste(t, (x, 0)); x += t.width + 10
S.save("moz_contra.png"); print(S.size)
