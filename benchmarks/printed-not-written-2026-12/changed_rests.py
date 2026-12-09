"""ROADMAP 2.405 -- the rests the flag adds (ON hosts whose glyph is an unboxed-ink cluster and that OFF does not write), each with
its bar's written sequence ON and OFF, and a crop of the print around it.
usage: changed_rests.py WORKDIR PLATE OUT.png"""
import json
import sys

sys.path.insert(0, ".")
from PIL import Image, ImageDraw

from tools.omr.preprocessing import render_page
from tools.omr.staged import lane_report as L

work, plate, out = sys.argv[1], sys.argv[2], sys.argv[3]
P = L.PLATES[plate]
U = P["unit"]
PDF = str(L.LIB / P["pdf"])
off = json.load(open("%s/%s.off.symbols.json" % (work, plate)))["hosts"]
on = json.load(open("%s/%s.on.symbols.json" % (work, plate)))["hosts"]
offg = {h["rg"] for h in off}
new = [h for h in on if h["rg"] not in offg and h.get("kind") == "rest"]
print("rests ON not OFF:", len(new))
tiles = []
cache = {}
for h in new:
    pg = h["page"]
    if pg not in cache:
        cache.clear()
        cache[pg] = Image.fromarray(render_page(PDF, pg, dpi=600).rgb).convert("RGB")
    b = h["box"]
    bar = lambda hs: sorted([(x["cx"], "%s%s" % (x.get("type"), "" if x.get("kind") == "rest" else " " + str(x.get("pitch"))) + ("*" if x.get("status") == "GUESSED" else "") + ("(rest)" if x.get("kind") == "rest" else ""))
                             for x in hs if x["page"] == pg and x.get("part") == h.get("part") and str(x.get("measure")) == str(h.get("measure"))])
    print(h["rg"], "bar", h.get("part"), h.get("measure"), "ON:", [t for _, t in bar(on)], "OFF:", [t for _, t in bar(off)], "status", h.get("status"))
    pad = 4 * U
    c = cache[pg].crop((int(b[0] - 6 * U), int(b[1] - pad), int(b[2] + 8 * U), int(b[3] + pad)))
    s = 1.6 if plate == "litolff" else 1.2
    c = c.resize((int(c.width * s), int(c.height * s)))
    d = ImageDraw.Draw(c)
    ox, oy = 6 * U * s, pad * s
    d.rectangle([ox, oy, ox + (b[2] - b[0]) * s, oy + (b[3] - b[1]) * s], outline=(30, 90, 235), width=1)
    d.text((2, 2), "p%d %s m%s" % (pg, h.get("part"), h.get("measure")), fill=(0, 0, 200))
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
