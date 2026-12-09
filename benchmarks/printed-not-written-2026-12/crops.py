"""ROADMAP 2.405 -- crops of page boxes for the eye (print only; a thin box sized to the mark, drawn on a copy beside it).
usage: crops.py PLATE OUT.png PAGE:x0:y0:x1:y1 [PAGE:x0:y0:x1:y1 ...]"""
import sys

sys.path.insert(0, ".")
from PIL import Image, ImageDraw

from tools.omr.preprocessing import render_page
from tools.omr.staged import lane_report as L

plate, out = sys.argv[1], sys.argv[2]
P = L.PLATES[plate]
U = P["unit"]
PDF = str(L.LIB / P["pdf"])
tiles = []
cache = {}
for spec in sys.argv[3:]:
    pg, x0, y0, x1, y1 = [float(t) for t in spec.split(":")]
    pg = int(pg)
    if pg not in cache:
        cache[pg] = Image.fromarray(render_page(PDF, pg, dpi=600).rgb).convert("RGB")
    pad = 3 * U
    c = cache[pg].crop((int(x0 - pad - 4 * U), int(y0 - pad), int(x1 + pad + 4 * U), int(y1 + pad)))
    s = 2.0 if plate == "litolff" else 1.5
    c = c.resize((int(c.width * s), int(c.height * s)), Image.LANCZOS)
    d = ImageDraw.Draw(c)
    ox, oy = (pad + 4 * U) * s, pad * s
    d.rectangle([ox, oy, ox + (x1 - x0) * s, oy + (y1 - y0) * s], outline=(220, 0, 0), width=1)
    d.text((2, 2), "p%d" % pg, fill=(0, 0, 200))
    tiles.append(c)
W = sum(t.width + 6 for t in tiles[:4])
rows = [tiles[i:i + 4] for i in range(0, len(tiles), 4)]
Wm = max(sum(t.width + 6 for t in r) for r in rows)
H = sum(max(t.height for t in r) + 6 for r in rows)
sheet = Image.new("RGB", (Wm, H), (190, 190, 190))
y = 0
for r in rows:
    x = 0
    for t in r:
        sheet.paste(t, (x, y))
        x += t.width + 6
    y += max(t.height for t in r) + 6
sheet.save(out)
print(out, sheet.size)
