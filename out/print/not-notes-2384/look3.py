"""2.384 build step: the three whole rests Sean named (tiles 1, 3, 19) with the staff's own five line positions at the mark's x (green ticks at the left
edge, our drawing, look only) -- bigger than the sheet."""
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import make_tiles as M  # noqa: E402
from PIL import Image  # noqa: E402

key = {k["tile"]: k for k in json.loads((HERE / "tiles_24_key.json").read_text())}
ims = []
for t in (1, 3, 19, 2):
    k = key[t]
    ims.append(M.tile(k["plate"], k["glyph"], k["box_page_px"]))
w = max(i.width for i in ims)
sheet = Image.new("RGB", (w, sum(i.height + 10 for i in ims)), (255, 255, 255))
y = 0
for i in ims:
    sheet.paste(i, (0, y))
    y += i.height + 10
sheet.save(HERE / "look_rests_1_3_19_2.png")
print(sheet.size)
