"""Cut the 17-tile blind sheet for lane 2.372 holds (9 heads + 8 rests, Brahms, written with the flag OFF).
Boxes: the detector's own glyph_box rows of the saved 20261127-night gather (the record the measure replayed).
Run from the repo root: python3 out/print/size-rules-2372/cut_holds.py"""
import json
import pathlib
import random
import sys

sys.path.insert(0, ".")
from PIL import Image, ImageDraw  # noqa: E402
from tools.omr.staged import lane_report as LR  # noqa: E402
from tools.omr.preprocessing import render_page  # noqa: E402

SL = LR.RECORDS / "lane-report-slices-20261127-night/brahms-keyed/875dfcc82245"
HEADS = ["glyph/6/1/3/3/18", "glyph/7/0/5/8/16", "glyph/10/0/6/2/5", "glyph/10/1/13/0/20", "glyph/13/0/0/8/17",
         "glyph/14/0/11/1/8", "glyph/16/0/2/3/18", "glyph/19/1/8/1/12", "glyph/25/0/0/3/2"]
RESTS = ["glyph/3/0/9/5/12", "glyph/3/0/9/8/10", "glyph/5/0/13/2/10", "glyph/5/1/2/7/15", "glyph/6/0/9/3/10",
         "glyph/8/0/9/4/13", "glyph/12/0/2/9/0", "glyph/24/0/13/6/16"]
want = {k: "head" for k in HEADS} | {k: "rest" for k in RESTS}
obs = []
with open(SL / "observations.jsonl") as fh:
    for line in fh:
        if any(k + '"' in line for k in want):
            o = json.loads(line)
            if o.get("subject") in want:
                obs.append(o)
boxes = LR.glyph_boxes(obs)
print("boxes found:", len(boxes), "missing:", [k for k in want if k not in boxes])
pdf = LR.LIB / LR.PLATES["brahms"]["pdf"]
u = LR.PLATES["brahms"]["unit"]
items = [(k, want[k]) for k in HEADS + RESTS if k in boxes]
random.Random(2372).shuffle(items)
W, B = 520, 7
tiles, key = [], []
cache = {}
for n, (k, kind) in enumerate(items, 1):
    b = boxes[k]
    pg = b["page"]
    if pg not in cache:
        cache.clear()
        cache[pg] = Image.fromarray(render_page(str(pdf), pg, dpi=600).rgb).convert("RGB")
    im = cache[pg]
    x0b, y0b, x1b, y1b = [float(v) for v in b["box"]]
    cx, cy = (x0b + x1b) / 2, (y0b + y1b) / 2
    x0, y0, x1, y1 = max(0, int(cx - 6 * u)), max(0, int(cy - 3.5 * u)), int(cx + 6 * u), int(cy + 3.5 * u)
    crop = im.crop((x0, y0, x1, y1)).copy()
    # a B px line whose INNER edge sits on the detector box: the frame is drawn just outside it
    ImageDraw.Draw(crop).rectangle([round(x0b - x0) - B, round(y0b - y0) - B, round(x1b - x0) + B - 1, round(y1b - y0) + B - 1],
                                   outline=(255, 140, 0), width=B)
    crop = crop.resize((W, int(W * crop.height / crop.width)), Image.LANCZOS)
    tiles.append(crop)
    sub = LR.tile_position(dict(subject=k, box=b["box"]))
    key.append(dict(tile=n, doc="brahms", glyph=k, kind=kind, page=sub["page"], system=sub["system"], staff=sub["staff"],
                    cell=sub["cell"], box=b["box"], cls=b["cls"], crop_origin=[x0, y0], box_is="detector glyph box",
                    off_wrote="a written note (flag OFF)" if kind == "head" else "a written rest (flag OFF)",
                    on_verdict="held: taller_than_one_head" if kind == "head" else "held: taller_than_one_rest"))
cols = 3
rows = (len(tiles) + cols - 1) // cols
h = max(t.height for t in tiles)
sheet = Image.new("RGB", (cols * (W + 8) + 8, rows * (h + 24) + 8), (255, 255, 255))
d = ImageDraw.Draw(sheet)
for i, t in enumerate(tiles):
    x, y = 8 + (i % cols) * (W + 8), 8 + (i // cols) * (h + 24)
    d.text((x, y + 2), str(i + 1), fill=(0, 0, 0))
    sheet.paste(t, (x, y + 16))
out = pathlib.Path(__file__).parent
sheet.save(out / "holds_17.png")
(out / "key.json").write_text(json.dumps(key, indent=1, default=str))
print(len(key), "tiles")
