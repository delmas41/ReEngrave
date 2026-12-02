"""Cut the 9-tile blind sheet "gate removes, round 2" (lane 2.373): the 8 unjudged notes the claimed-ink gate removes
plus the Litolff p4 quarter rest. Boxes: the detector's own glyph_box rows of the OFF arm's saved record
(out-2.373/work/<plate>.off.mini-record.json). Page raster: 600 dpi, as the pipeline renders it.
Run from the repo root: python3 out/print/claimed-ink/cut_gate_removes_r2.py"""
import json
import pathlib
import random
import re
import sys

sys.path.insert(0, ".")
from PIL import Image, ImageDraw  # noqa: E402
from tools.omr.staged import lane_report as LR  # noqa: E402
from tools.omr.preprocessing import render_page  # noqa: E402

RAW = pathlib.Path("/Users/seanjohnson/Desktop/ReEngrave-measure-raw-1201/out-2.373/work")
# NOTE: the measure's gate_removed.py missed notes written blue (GUESSED) in the ON arm, so 6 of its 15 Litolff "removals"
# (p6 G4 x3, F3 half, p9 F5 and A-flat5) are still written ON, with a sharp added; this sheet uses notes whose glyph key is
# in OFF's MusicXML and in no note of ON's (checked by place too: no twin under another key).
ITEMS = [("litolff", "glyph/4/0/4/8/5", "note", "C5 half, tied both ways"),
         ("litolff", "glyph/4/1/0/12/16", "rest", "quarter rest"),
         ("litolff", "glyph/4/0/3/0/7", "note", "A-flat3 half, bar before the tie"),
         ("litolff", "glyph/2/0/7/4/12", "note", "C5 quarter"),
         ("litolff", "glyph/4/0/3/1/2", "note", "A-flat2 half, tie start"),
         ("litolff", "glyph/4/0/3/1/3", "note", "A-flat3 half, tie start"),
         ("litolff", "glyph/8/0/5/12/1", "note", "C-sharp4 half"),
         ("litolff", "glyph/8/0/5/14/1", "note", "C4 half"),
         ("brahms", "glyph/12/0/11/0/14", "note", "B-flat3 half")]
HW, HH = 8, 4.2   # window half-width / half-height in staff spaces
W, B = 560, 7


def find_box(text, key):
    """the detector's glyph_box row for `key`: (bbox_page_px, class)"""
    m = re.search(r'"subject": "%s", "quantity": "glyph_box", "value": \["(\w+)".{0,400}?"bbox_page_px": \[([^\]]+)\]'
                  % re.escape(key), text)
    if not m:
        return None
    return [float(v) for v in m.group(2).split(",")], m.group(1)


boxes = {}
for plate in ("litolff", "brahms"):
    text = (RAW / ("%s.off.mini-record.json" % plate)).read_text()
    for pl, key, kind, what in ITEMS:
        if pl == plate:
            boxes[key] = find_box(text, key)
    del text
print({k: (v[1] if v else None) for k, v in boxes.items()})
items = [it for it in ITEMS if boxes[it[1]]]
assert len(items) == 9, [it[1] for it in ITEMS if not boxes[it[1]]]
random.Random(373002).shuffle(items)
tiles, key = [], []
for n, (plate, k, kind, what) in enumerate(items, 1):
    b, cls = boxes[k]
    u = LR.PLATES[plate]["unit"]
    page = int(k.split("/")[1])
    pdf = LR.LIB / LR.PLATES[plate]["pdf"]
    im = Image.fromarray(render_page(str(pdf), page, dpi=600).rgb).convert("RGB")
    x0b, y0b, x1b, y1b = b
    cx, cy = (x0b + x1b) / 2, (y0b + y1b) / 2
    x0, y0, x1, y1 = max(0, int(cx - HW * u)), max(0, int(cy - HH * u)), int(cx + HW * u), int(cy + HH * u)
    crop = im.crop((x0, y0, x1, y1)).copy()
    s = W / crop.width
    crop = crop.resize((W, int(crop.height * s)), Image.LANCZOS)
    # B px line, INNER edge exactly on the detector box, drawn after resizing so the line is a true B px
    bx0, by0, bx1, by1 = [round((x0b - x0) * s), round((y0b - y0) * s), round((x1b - x0) * s), round((y1b - y0) * s)]
    ImageDraw.Draw(crop).rectangle([bx0 - B, by0 - B, bx1 + B - 1, by1 + B - 1], outline=(255, 140, 0), width=B)
    tiles.append(crop)
    sub = LR.tile_position(dict(subject=k, box=b))
    key.append(dict(tile=n, plate=plate, glyph=k, page=sub["page"], system=sub["system"], staff=sub["staff"], cell=sub["cell"],
                    box_page_px=b, detector_class=cls, box_is="the detector's glyph_box, OFF arm's record (inner edge of the line)",
                    crop_page_px=[x0, y0, x1, y1], scale=round(s, 4), line_px=B,
                    off_wrote=("a written rest, " if kind == "rest" else "a written note, ") + what,
                    gate_says="ink owned by another claim (the gate removes it in the ON arm)",
                    our_read="TODO"))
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
sheet.save(out / "gate_removes_r2_9.png")
(out / "gate_removes_r2_9_key.json").write_text(json.dumps(key, indent=1))
print(len(key), "tiles")
