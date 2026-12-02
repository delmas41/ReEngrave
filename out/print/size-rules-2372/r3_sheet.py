"""2.372 r3: the blind sheet for Sean, up to 24 tiles: every mark we call 'lost' or 'cannot tell' first, then a random fill of 'held'.
Reads r3_removed.json + r3_class.json ({glyph: "lost"|"cannot"|"held"}). Same tile rules as holds_17: one staff, the detector's own
box in orange (7 px, inner edge on the box), nothing of ours drawn, no verdict text. Writes holds_r3_24.png + holds_r3_24.key.json."""
import json
import pathlib
import random
import sys

sys.path.insert(0, ".")
sys.path.insert(0, "out/print/size-rules-2372")
from PIL import Image, ImageDraw  # noqa: E402
from tools.omr.staged import lane_report as LR  # noqa: E402
from tools.omr.preprocessing import render_page  # noqa: E402
import r3_crop as C  # noqa: E402

HERE = pathlib.Path("out/print/size-rules-2372")
rows = {r["glyph"]: r for r in json.load(open(HERE / "r3_work/restored.json"))}
rows.update({r["glyph"]: r for r in json.load(open(HERE / "r3_removed.json"))})
cls = json.load(open(HERE / "r3_class.json"))
rng = random.Random(23722)
first = [g for g in rows if cls.get(g) in ("lost", "cannot")]
held = [g for g in rows if cls.get(g) == "held"]
rng.shuffle(first)
rng.shuffle(held)
items = (first + held[:max(0, 24 - len(first))])[:24]
print("lost/cannot", len(first), "held", len(held), "tiles", len(items))
pdf = LR.LIB / LR.PLATES["brahms"]["pdf"]
u = LR.PLATES["brahms"]["unit"]
W = 520
bx = C.boxes_of(items)
tiles, key, cache = [], [], {}
for n, g in enumerate(items, 1):
    b = bx[g]
    if b["page"] not in cache:
        cache.clear()
        cache[b["page"]] = Image.fromarray(render_page(str(pdf), b["page"], dpi=600).rgb).convert("RGB")
    tiles.append(C.crop(cache[b["page"]], b, u, W=W))
    sub = LR.tile_position(dict(subject=g, box=b["box"]))
    key.append(dict(tile=n, doc="brahms", glyph=g, page=sub["page"], system=sub["system"], staff=sub["staff"], cell=sub["cell"],
                    box=b["box"], cls=b["cls"], box_is="detector glyph box", ours=cls[g], off_wrote=[rows[g]["kind"], rows[g]["pitch"], rows[g]["type"]]))
cols = 3
nrows = (len(tiles) + cols - 1) // cols
h = max(t.height for t in tiles)
sheet = Image.new("RGB", (cols * (W + 8) + 8, nrows * (h + 24) + 8), (255, 255, 255))
d = ImageDraw.Draw(sheet)
for i, t in enumerate(tiles):
    x, y = 8 + (i % cols) * (W + 8), 8 + (i // cols) * (h + 24)
    d.text((x, y + 2), str(i + 1), fill=(0, 0, 0))
    sheet.paste(t, (x, y + 16))
sheet.save(HERE / "holds_r3_24.png")
json.dump(key, open(HERE / "holds_r3_24.key.json", "w"), indent=1, default=str)
print(len(key), "tiles ->", HERE / "holds_r3_24.png")
