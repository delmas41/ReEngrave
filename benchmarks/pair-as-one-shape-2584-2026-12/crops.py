"""2.584: crops with OUR cut drawn (for the lane's own check, never for the owner): red = top/bottom edge of the shape,
green = his two positions, blue ticks = the local grid lines, orange = head columns."""
import json, sys, numpy as np
from PIL import Image, ImageDraw
SC = "/private/tmp/claude-501/s/939606582134/scratchpad/"
res = json.load(open(sys.argv[1]))["items"]; sel = sys.argv[2].split(";"); out = sys.argv[3]
tiles = []
for r in res:
    tag = "p%d %s t%.1f %s" % (r["page"], r["where"], r["t"], r["kind"])
    if not any(s == tag for s in sel) or not r["m"]["ok"]: continue
    m = r["m"]; im = np.load(SC + "rgb_litolff_%d.npy" % r["page"], mmap_mode="r") if "brahms" not in out else np.load(SC + "rgb_brahms_1.npy", mmap_mode="r")
    sp = m["sp"]; y0 = int(m["top"] - 2.5 * sp); y1 = int(m["bot"] + 2.5 * sp); x0 = int(m["cx"] - 2.5 * sp); x1 = int(m["cx"] + 2.5 * sp)
    t = Image.fromarray(np.ascontiguousarray(im[y0:y1, x0:x1])).convert("RGB"); z = 6
    t = t.resize((t.width * z, t.height * z), Image.NEAREST); d = ImageDraw.Draw(t)
    for k in range(-8, 13):
        L = m["top0"] + k * sp
        if y0 <= L < y1: d.line([(0, (L - y0) * z), (12, (L - y0) * z)], fill=(0, 0, 255), width=2)
    for yy in (m["top"], m["bot"]): d.line([(0, (yy - y0) * z), (t.width, (yy - y0) * z)], fill=(255, 0, 0), width=1)
    for yy in r["y"]: d.line([(t.width - 14, (yy - y0) * z), (t.width, (yy - y0) * z)], fill=(0, 160, 0), width=3)
    for xx in (m["cx"] - 0.85 * sp, m["cx"] + 0.85 * sp): d.line([((xx - x0) * z, 0), ((xx - x0) * z, 10)], fill=(255, 128, 0), width=2)
    d.text((4, t.height - 14), tag + " h%.2f" % m["height"], fill=(255, 0, 0))
    tiles.append(t)
W = sum(t.width for t in tiles) + 10 * len(tiles); Hh = max(t.height for t in tiles)
S = Image.new("RGB", (W, Hh), "white"); x = 0
for t in tiles: S.paste(t, (x, 0)); x += t.width + 10
S.save(out); print(out, S.size, len(tiles))
