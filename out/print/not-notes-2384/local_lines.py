"""2.384: for named marks, the staff lines measured on the page raster at the mark's own x (rows that are ink across the strips just left and right of
the box), against the record's staff-wide `Q.STAFF_LINES`. Look only.
    python3 out/print/not-notes-2384/local_lines.py PLATE GLYPH x0 y0 x1 y1 [...]"""
import json
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
sys.path.insert(0, str(HERE.parent / "note-length-2381"))
from tools.omr.staged import lane_report as LR  # noqa: E402
from tools.omr.preprocessing import render_page  # noqa: E402
import probe as P  # noqa: E402


def local_lines(img, box, u, reach=3.5, gap=0.3):
    """rows (page y) that are ink along a strip left of the box and along a strip right of it, merged to line centres."""
    g = np.asarray(img.convert("L")) < 128
    x0, y0, x1, y1 = box
    ys0, ys1 = int(y0 - 5 * u), int(y1 + 5 * u)
    out = []
    for xa, xb in ((x0 - reach * u, x0 - gap * u), (x1 + gap * u, x1 + reach * u)):
        strip = g[ys0:ys1, int(xa):int(xb)]
        out.append(strip.mean(axis=1) > 0.8)
    rows = out[0] & out[1]
    ys = [ys0 + i for i, v in enumerate(rows) if v]
    lines, cur = [], []
    for y in ys:
        if cur and y - cur[-1] > 1:
            lines.append(sum(cur) / len(cur)); cur = []
        cur.append(y)
    if cur:
        lines.append(sum(cur) / len(cur))
    return lines


def main(plate, items):
    from PIL import Image
    u = LR.PLATES[plate]["unit"]
    for g, box in items:
        page = int(g.split("/")[1])
        im = Image.fromarray(render_page(str(LR.LIB / LR.PLATES[plate]["pdf"]), page, dpi=600).rgb).convert("RGB")
        ls = local_lines(im, box, u)
        top, bot = box[1], box[3]
        print(g, "box y %.0f-%.0f (%.2f sp tall) unit %.1f" % (top, bot, (bot - top) / u, u))
        print("   local lines (y, sp below box top):", [(round(l), round((l - top) / u, 2)) for l in ls])


if __name__ == "__main__":
    plate = sys.argv[1]
    a = sys.argv[2:]
    items = [(a[i], [float(v) for v in a[i + 1:i + 5]]) for i in range(0, len(a), 5)]
    main(plate, items)
