"""2.381: a contact sheet of crops for a list of (plate, glyph, page box) -- one staff region each, orange 7 px box on the reader's own head box.
    python3 out/print/note-length-2381/sheet.py LIST.json OUT.png [half_w half_h]   (LIST: [[plate, glyph, [x0,y0,x1,y1]], ...])"""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from PIL import Image, ImageDraw  # noqa: E402
import crop as C  # noqa: E402


def main(lst, out, hw=6.0, hh=6.0, cols=4, W=300):
    items = json.loads(pathlib.Path(lst).read_text())
    tiles = []
    tmp = pathlib.Path(out).with_suffix("")
    tmp.mkdir(parents=True, exist_ok=True)
    for i, (plate, g, box) in enumerate(items, 1):
        p = tmp / ("%02d_%s_%s.png" % (i, plate, g.replace("glyph/", "").replace("/", "-")))
        C.crop(plate, g, box, str(p), half_w=hw, half_h=hh)
        im = Image.open(p)
        im = im.resize((W, int(W * im.height / im.width)))
        tiles.append((i, im))
    h = max(t.height for _, t in tiles)
    rows = (len(tiles) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * (W + 8) + 8, rows * (h + 22) + 8), (255, 255, 255))
    d = ImageDraw.Draw(sheet)
    for k, (i, t) in enumerate(tiles):
        x, y = 8 + (k % cols) * (W + 8), 8 + (k // cols) * (h + 22)
        d.text((x, y + 2), str(i), fill=(0, 0, 0))
        sheet.paste(t, (x, y + 16))
    sheet.save(out)


if __name__ == "__main__":
    a = sys.argv[1:]
    main(a[0], a[1], *(float(v) for v in a[2:4]))
