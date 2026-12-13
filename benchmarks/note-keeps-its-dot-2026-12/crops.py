"""ROADMAP 2.452 -- crops of the print for OUR look (not Sean tiles): the dot row boxed orange, the written note it should lengthen boxed
blue (when the item names one). Usage:
    python3 benchmarks/dot-binds-its-head-2026-12/crops.py ITEMS.json OUT_DIR PLATE
ITEMS.json: a list of {"n", "page", "dot_box", "host_box" (optional)}; page boxes in 600-dpi page pixels.
"""
import json
import pathlib
import sys

from PIL import Image, ImageDraw

from tools.omr.preprocessing import render_page
from tools.omr.staged import lane_report as LR


def main(items_path, out_dir, plate):
    items = [i for i in json.load(open(items_path)) if i.get("dot_box")]   # an unwritten head has no box to look at
    out = pathlib.Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    u = LR.PLATES[plate]["unit"]
    pdf = str(LR.LIB / LR.PLATES[plate]["pdf"])
    cache = {}
    tiles = []
    for it in sorted(items, key=lambda i: i["page"]):
        pg = it["page"]
        if pg not in cache:
            cache.clear()
            cache[pg] = Image.fromarray(render_page(pdf, pg, dpi=600).rgb).convert("RGB")
        im = cache[pg]
        b = it["dot_box"]
        cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
        x0, y0 = max(0, int(cx - 5 * u)), max(0, int(cy - 4 * u))
        crop = im.crop((x0, y0, int(cx + 3 * u), int(cy + 4 * u))).copy()
        d = ImageDraw.Draw(crop)
        d.rectangle([b[0] - x0 - 3, b[1] - y0 - 3, b[2] - x0 + 3, b[3] - y0 + 3], outline=(255, 140, 0), width=2)
        hb = it.get("host_box")
        if hb:
            d.rectangle([hb[0] - x0 - 2, hb[1] - y0 - 2, hb[2] - x0 + 2, hb[3] - y0 + 2], outline=(30, 110, 235), width=2)
        crop = crop.resize((crop.width // 1, crop.height // 1))
        crop.save(out / ("c%02d.png" % it["n"]))
        tiles.append((it["n"], crop))
    cols, W = 5, max(t.width for _, t in tiles)
    H = max(t.height for _, t in tiles)
    for s in range(0, len(tiles), 20):
        chunk = tiles[s:s + 20]
        rows = (len(chunk) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * (W + 6), rows * (H + 22)), "white")
        dd = ImageDraw.Draw(sheet)
        for k, (n, t) in enumerate(chunk):
            x, y = (k % cols) * (W + 6), (k // cols) * (H + 22)
            dd.text((x + 2, y + 2), str(n), fill=(200, 0, 0))
            sheet.paste(t, (x, y + 18))
        sheet.save(out / ("sheet_%d.png" % (s // 20)))
    print(out, len(tiles))


if __name__ == "__main__":
    main(*sys.argv[1:4])
