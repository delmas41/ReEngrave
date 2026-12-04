"""Stage 5h crops (run by hand): old rectangle (orange) and new area (blue), thin boxes exactly on the claim's own boxes, one staff's neighbourhood each.

    python3 benchmarks/claim-order-2026-12/stage5h_crops.py PLATE [--system system/8/1] [--random N] [--freed]

Reads `out/lane-report/2.378-s5h/PLATE.dyn.json` (from stage5h_readout.py). Writes `out/print/dynamic-own-ink/`.
red = a piece taken back by the join by ink; blue thin = the filed area; orange thin = the old rectangle (OCR / detector).
"""
import json
import pathlib
import random
import sys

sys.path.insert(0, ".")
from PIL import Image, ImageDraw
from tools.omr.preprocessing import render_page
from tools.omr.staged.lane_report import LIB, PLATES

plate = sys.argv[1]
args = sys.argv[2:]
data = json.load(open("out/lane-report/2.378-s5h/%s.dyn.json" % plate))
rows = data["rows"]
sel = []
if "--system" in args:
    s = args[args.index("--system") + 1]
    sel = [r for r in rows if r["subject"] == s]
if "--kept" in args:
    sel = [r for r in rows if r["how"] == "rectangle_kept"]
if "--joined" in args:
    sel = [r for r in rows if r.get("taken_back")]
if "--random" in args:
    n = int(args[args.index("--random") + 1])
    pool = [r for r in rows if r["how"] == "letters_by_ink"]
    sel = random.Random(2378).sample(pool, min(n, len(pool)))
tag = args[args.index("--tag") + 1] if "--tag" in args else "sel"
u = PLATES[plate]["unit"]
out = pathlib.Path("out/print/dynamic-own-ink")
out.mkdir(parents=True, exist_ok=True)
cache = {}
pst = {}
for n, r in enumerate(sel, 1):
    pg = r["page"]
    if pg not in cache:
        cache.clear()
        cache[pg] = Image.fromarray(render_page(str(LIB / PLATES[plate]["pdf"]), pg, dpi=600).rgb).convert("RGB")
    im = cache[pg]
    a, o = r["value"], r["ocr_rect"]
    cx, cy = (o[0] + o[2]) / 2, (o[1] + o[3]) / 2
    x0, y0, x1, y1 = max(0, int(cx - 5 * u)), max(0, int(cy - 3.5 * u)), int(cx + 5 * u), int(cy + 3.5 * u)
    c = im.crop((x0, y0, x1, y1)).copy()
    d = ImageDraw.Draw(c)
    d.rectangle([o[0] - x0, o[1] - y0, o[2] - x0, o[3] - y0], outline=(255, 140, 0), width=1)
    d.rectangle([a[0] - x0, a[1] - y0, a[2] - x0, a[3] - y0], outline=(30, 90, 255), width=1)
    c = c.resize((c.width * 2, c.height * 2))
    name = "%s_%s_%02d_p%d_%s_%s.png" % (plate, tag, n, pg, r["subject"].replace("/", "-"), (r.get("text") or "x"))
    c.save(out / name)
    print(n, name, r["how"], r.get("kept_why"), "old", [round(v) for v in o], "new", [round(v) for v in a], "joined", r.get("taken_back"))
