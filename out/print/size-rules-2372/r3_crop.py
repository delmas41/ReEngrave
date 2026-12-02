"""2.372 r3: crop the print around given glyph boxes (Brahms, saved 20261127-night record), orange 7 px box with its inner edge on the
detector's own box; extra glyphs in blue 4 px (for our own look only). python3 r3_crop.py OUT.png MAINGLYPH [OTHERGLYPH ...]"""
import json
import sys

sys.path.insert(0, ".")
from PIL import Image, ImageDraw  # noqa: E402
from tools.omr.staged import lane_report as LR  # noqa: E402
from tools.omr.preprocessing import render_page  # noqa: E402

SL = LR.RECORDS / "lane-report-slices-20261127-night/brahms-keyed/875dfcc82245"


def boxes_of(glyphs):
    want = set(glyphs)
    obs = []
    with open(SL / "observations.jsonl") as fh:
        for line in fh:
            if any(k + '"' in line for k in want):
                o = json.loads(line)
                if o.get("subject") in want:
                    obs.append(o)
    return LR.glyph_boxes(obs)


def crop(im, b, u, others=(), W=900, B=7, rx=6.0, ry=3.5):
    x0b, y0b, x1b, y1b = [float(v) for v in b["box"]]
    cx, cy = (x0b + x1b) / 2, (y0b + y1b) / 2
    x0, y0, x1, y1 = max(0, int(cx - rx * u)), max(0, int(cy - ry * u)), int(cx + rx * u), int(cy + ry * u)
    c = im.crop((x0, y0, x1, y1)).copy()
    d = ImageDraw.Draw(c)
    for ob in others:
        a = [float(v) for v in ob["box"]]
        d.rectangle([round(a[0] - x0), round(a[1] - y0), round(a[2] - x0), round(a[3] - y0)], outline=(30, 90, 255), width=3)
    d.rectangle([round(x0b - x0) - B, round(y0b - y0) - B, round(x1b - x0) + B - 1, round(y1b - y0) + B - 1], outline=(255, 140, 0), width=B)
    return c.resize((W, int(W * c.height / c.width)), Image.LANCZOS)


if __name__ == "__main__":
    out, main, others = sys.argv[1], sys.argv[2], sys.argv[3:]
    bx = boxes_of([main] + others)
    b = bx[main]
    pdf = LR.LIB / LR.PLATES["brahms"]["pdf"]
    im = Image.fromarray(render_page(str(pdf), b["page"], dpi=600).rgb).convert("RGB")
    crop(im, b, LR.PLATES["brahms"]["unit"], [bx[o] for o in others if o in bx]).save(out)
    print(out, b["box"], [bx[o]["box"] for o in others if o in bx])
