"""2.382 step 0: a look-sheet of the flat boxes the rule would act on (and a few it would not), one staff-window per box, our orange box on the
detector's own `accidentalFlat` box.   python3 out/print/flat-stem-2382/sheet.py hits|free OUT.png [N]
Our look only (Sean has not judged these)."""
import json
import pathlib
import random
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
sys.path.insert(0, str(HERE.parents[1] / "print" / "note-length-2381"))
from PIL import Image, ImageDraw  # noqa: E402
import crop as C  # noqa: E402

mode, outp = sys.argv[1], sys.argv[2]
n = int(sys.argv[3]) if len(sys.argv) > 3 else 18
d = json.load(open(HERE / "count.json"))
if mode == "hits":
    items = [h for h in d["hits"] if h["flat"]]
else:
    items = json.load(open(HERE / "free_flats.json"))
items = sorted(items, key=lambda h: (h["plate"], h["page"]))[:n]
tiles = []
for i, h in enumerate(items, 1):
    p = HERE / "tiles" / ("%s_%s.png" % (mode, i))
    C.crop(h["plate"], h["glyph"], h["box"], str(p), scale=0.9 * 40.0 / C.LR.PLATES[h["plate"]]["unit"], half_w=6, half_h=4.5)
    im = Image.open(p).convert("RGB")
    ImageDraw.Draw(im).text((6, 4), "%d  %s p%d" % (i, h["plate"], h["page"]), fill=(200, 0, 0))
    tiles.append(im)
W = max(t.width for t in tiles)
H = max(t.height for t in tiles)
cols = 3
rows = (len(tiles) + cols - 1) // cols
sheet = Image.new("RGB", (cols * W, rows * H), "white")
for k, t in enumerate(tiles):
    sheet.paste(t, ((k % cols) * W, (k // cols) * H))
sheet.save(outp)
json.dump([dict(i=i + 1, **{k: v for k, v in h.items() if k in ("plate", "page", "glyph")}) for i, h in enumerate(items)], open(outp + ".key.json", "w"), indent=1)
print(outp, sheet.size)
