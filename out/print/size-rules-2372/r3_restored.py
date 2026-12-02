"""2.372 r3: the marks r2 REMOVED (removed_2372.txt, measure 2026-12-01) that r3 no longer removes -- cut each one's crop for our own look.
Writes r3_work/restored.json and r3_work/restored/NN_glyph.png, plus montages r3_work/restored_mNN.png (6 per image)."""
import collections
import json
import pathlib
import re
import sys

sys.path.insert(0, ".")
sys.path.insert(0, "out/print/size-rules-2372")
from PIL import Image  # noqa: E402
from tools.omr.staged import lane_report as LR  # noqa: E402
from tools.omr.preprocessing import render_page  # noqa: E402
import r3_crop as C  # noqa: E402

HERE = pathlib.Path("out/print/size-rules-2372")
cur = {r["glyph"] for r in json.load(open(HERE / "r3_removed.json"))}
rows = []
for line in open(HERE / "r3_work/removed_r2.txt"):
    m = re.match(r"out-\S+ brahms (glyph/\S+) \('(\w+)', '([^']+)', '(\w+)'\) (\w+) REMOVED", line)
    if m and m.group(1) not in cur:
        rows.append(dict(glyph=m.group(1), kind=m.group(2), pitch=m.group(3), type=m.group(4), color=m.group(5)))
print(len(rows), collections.Counter(r["kind"] + "/" + r["type"] for r in rows))
out = HERE / "r3_work/restored"
out.mkdir(exist_ok=True)
bx = C.boxes_of([r["glyph"] for r in rows])
pdf = LR.LIB / LR.PLATES["brahms"]["pdf"]
u = LR.PLATES["brahms"]["unit"]
cache, tiles = {}, []
for n, r in enumerate(rows, 1):
    b = bx[r["glyph"]]
    if b["page"] not in cache:
        cache.clear()
        cache[b["page"]] = Image.fromarray(render_page(str(pdf), b["page"], dpi=600).rgb).convert("RGB")
    im = C.crop(cache[b["page"]], b, u, W=560)
    r["n"], r["box"], r["cls"] = n, b["box"], b["cls"]
    im.save(out / ("%02d.png" % n))
    tiles.append((n, im))
json.dump(rows, open(HERE / "r3_work/restored.json", "w"), indent=1, default=str)
from PIL import ImageDraw  # noqa: E402
for k in range(0, len(tiles), 6):
    grp = tiles[k:k + 6]
    h = max(t.height for _, t in grp)
    m = Image.new("RGB", (2 * 570, 3 * (h + 18)), "white")
    d = ImageDraw.Draw(m)
    for i, (n, t) in enumerate(grp):
        x, y = (i % 2) * 570, (i // 2) * (h + 18)
        d.text((x + 4, y + 2), "#%d" % n, fill=(200, 0, 0))
        m.paste(t, (x, y + 16))
    m.save(HERE / ("r3_work/restored_m%02d.png" % (k // 6 + 1)))
print("montages", (len(tiles) + 5) // 6)
