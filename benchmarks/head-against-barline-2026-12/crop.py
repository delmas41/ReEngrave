"""ROADMAP 2.462 -- OUR look (not a tile for Sean): crops of the print around census rows, a thin box at the box the detector drew.
usage: python3 crop.py PLATE ROWS.json OUT.png [reason ...]   (rows from census.py; filter by reason)"""
import json, pathlib, sys
from PIL import Image, ImageDraw
from tools.omr.staged import lane_report as LR
from tools.omr.preprocessing import render_page
plate, rows_p, out = sys.argv[1], sys.argv[2], pathlib.Path(sys.argv[3])
want = set(sys.argv[4:])
rows = [r for r in json.load(open(rows_p)) if not want or r["reason"] in want]
rows.sort(key=lambda r: r["sub"])
cache, crops = {}, []
for n, r in enumerate(rows):
    pg = int(r["sub"].split("/")[1]); u = r["space"]
    if pg not in cache:
        cache.clear(); cache[pg] = Image.fromarray(render_page(str(LR.LIB / LR.PLATES[plate]["pdf"]), pg, dpi=600).rgb).convert("RGB")
    x0, y0, x1, y1 = r["box"]
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    X0, X1, Y0, Y1 = int(cx - 4 * u), int(cx + 4 * u), int(cy - 4 * u), int(cy + 4 * u)
    cr = cache[pg].crop((X0, Y0, X1, Y1)).copy()
    d = ImageDraw.Draw(cr)
    d.rectangle((x0 - X0 - 2, y0 - Y0 - 2, x1 - X0 + 2, y1 - Y0 + 2), outline=(255, 120, 0))
    cr = cr.resize((240, 240))
    crops.append(("%d %s %s %s" % (n + 1, r["sub"][6:], r["reason"].replace("claimed_by:", "cb:"), r["bar"]), cr))
cols = 4; H = 256
sh = Image.new("RGB", (cols * 250 + 10, ((len(crops) + cols - 1) // cols) * H + 10), (255, 255, 255))
d = ImageDraw.Draw(sh)
for n, (t, c) in enumerate(crops):
    x, y = 5 + (n % cols) * 250, 5 + (n // cols) * H
    d.text((x, y), t, fill=(0, 0, 0)); sh.paste(c, (x, y + 13))
out.parent.mkdir(parents=True, exist_ok=True); sh.save(out); print(out, len(crops))
