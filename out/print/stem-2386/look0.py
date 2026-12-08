"""2.386 step 0: a contact sheet for OUR look (not a tile for Sean): each head's crop, its box orange, the stem the PAGE map found blue
(nothing blue: the page found none), the index printed above.
    python3 out/print/stem-2386/look0.py SORT.json KEY(sample|judged) OUT.png"""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
from PIL import Image, ImageDraw  # noqa: E402
from tools.omr.staged import lane_report as LR  # noqa: E402
from tools.omr.preprocessing import render_page  # noqa: E402

_C = {}


def page_img(plate, pg):
    if (plate, pg) not in _C:
        _C.clear()
        _C[(plate, pg)] = Image.fromarray(render_page(str(LR.LIB / LR.PLATES[plate]["pdf"]), pg, dpi=600).rgb).convert("RGB")
    return _C[(plate, pg)]


def tile(x, i):
    plate = x["plate"]
    pg = int(x["glyph"].split("/")[1])
    im = page_img(plate, pg)
    u = LR.PLATES[plate]["unit"]
    sc = 30.0 / u
    x0b, y0b, x1b, y1b = x["page_box"]
    cx, cy = (x0b + x1b) / 2, (y0b + y1b) / 2
    X0, Y0 = int(cx - 6 * u), int(cy - 6 * u)
    c = im.crop((X0, Y0, int(cx + 6 * u), int(cy + 6 * u))).copy().resize((360, 360), Image.LANCZOS)
    d = ImageDraw.Draw(c)
    for st in ((x.get("page") or {}).get("stems") or ()):
        bx, by, bw, bh = st["box"]
        d.rectangle([(bx - X0) * sc - 3, (by - Y0) * sc - 3, (bx + bw - X0) * sc + 3, (by + bh - Y0) * sc + 3], outline=(30, 110, 235), width=2)
    d.rectangle([(x0b - X0) * sc - 3, (y0b - Y0) * sc - 3, (x1b - X0) * sc + 3, (y1b - Y0) * sc + 3], outline=(255, 140, 0), width=3)
    d.text((4, 4), str(i), fill=(200, 0, 0))
    return c


def main(src, key, outp):
    d = json.loads(pathlib.Path(src).read_text())[key]
    d = sorted(d, key=lambda x: (x["plate"], x["glyph"]))
    cols = 8
    rows = (len(d) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * 364, rows * 364), "white")
    for i, x in enumerate(d):
        sheet.paste(tile(x, i + 1), ((i % cols) * 364, (i // cols) * 364))
        print(i + 1, x["plate"], x["glyph"], x["fate"], x["written"], x["cell"]["state"], x["cell"]["cls"], (x.get("page") or {}).get("why"))
    sheet.save(outp)


if __name__ == "__main__":
    main(*sys.argv[1:4])
