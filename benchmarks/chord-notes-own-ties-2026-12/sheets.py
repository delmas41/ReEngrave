"""ROADMAP 2.470 -- contact sheets of the census items, from the PRINT (nothing of ours drawn but a thin box at the arc's
two end notes; one staff; both ends in view). 12 tiles a sheet; the label under each tile is its place in the truth.

    PYTHONPATH=. python3 benchmarks/arcs-from-truth-2026-12/sheets.py --plate litolff --trace TRACE.json [--trace ...] \
        --out out/print/2470-arcs/NAME [--match 'ADJ REFUSED'] [--group tie_missing,...]
"""
import argparse
import json
import pathlib
import re

import fitz
from PIL import Image, ImageDraw, ImageFont

from tools.omr.staged import lane_report as LR

_PAGES = {}


def page(plate, pg):
    if (plate, pg) not in _PAGES:
        pdf = LR.LIB / LR.PLATES[plate]["pdf"]
        pix = fitz.open(str(pdf))[pg].get_pixmap(dpi=600, colorspace=fitz.csGRAY)
        _PAGES[(plate, pg)] = Image.frombytes("L", (pix.width, pix.height), pix.samples).convert("RGB")
    return _PAGES[(plate, pg)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--plate", required=True)
    ap.add_argument("--trace", action="append", required=True)
    ap.add_argument("--boxes", action="append", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--match", default="")
    ap.add_argument("--group", default="")
    ap.add_argument("--per", type=int, default=12)
    a = ap.parse_args()
    boxes = {}
    for f in a.boxes:
        boxes.update(json.load(open(f)))
    items = []
    for f in a.trace:
        for o in json.load(open(f)):
            if a.group and o["group"] not in a.group.split(","):
                continue
            if a.match and not re.search(a.match, o.get("first_loss", "")):
                continue
            items.append(o)
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 22)
    tiles, keys = [], []
    for n, o in enumerate(items):
        t, it = o["trace"], o["item"]
        A = [g for g in t.get("A", []) if g in boxes]
        B = [g for g in t.get("B", []) if g in boxes]
        ends = A + B
        if not ends:
            continue
        pg = boxes[ends[0]]["page"]
        same = [g for g in ends if boxes[g]["page"] == pg and g.split("/")[2:4] == ends[0].split("/")[2:4]]
        bb = [boxes[g]["box"] for g in same]
        sp = sorted(b[3] - b[1] for b in bb)[len(bb) // 2]
        sp = max(14.0, min(sp, 30.0))
        x0, x1 = min(b[0] for b in bb), max(b[2] for b in bb)
        y0, y1 = min(b[1] for b in bb), max(b[3] for b in bb)
        im = page(a.plate, pg)
        cx0, cx1 = int(x0 - 6 * sp), int(x1 + 6 * sp)
        cy0, cy1 = int(min(y0, y1) - 6 * sp), int(max(y0, y1) + 6 * sp)
        crop = im.crop((cx0, cy0, cx1, cy1)).copy()
        d = ImageDraw.Draw(crop)
        d.rectangle((x0 - cx0 - 0.4 * sp, y0 - cy0 - 2 * sp, x1 - cx0 + 0.4 * sp, y1 - cy0 + 2 * sp), outline=(220, 0, 0), width=2)
        sc = min(1.0, 560.0 / crop.width, 300.0 / crop.height) if crop.width > 560 or crop.height > 300 else min(2.0, 560.0 / crop.width, 300.0 / crop.height)
        crop = crop.resize((max(1, int(crop.width * sc)), max(1, int(crop.height * sc))), Image.LANCZOS)
        where = ("%s bar %s %s" % (it.get("staff"), it.get("bar"), it.get("pitch", ""))) if "bar" in it else \
            ("%s %s-%s" % (it.get("staff"), (it.get("start") or [None, "?"])[1], (it.get("stop") or [None, "?"])[1]))
        lab = "%d %s p%d %s" % (len(keys) + 1, o["group"].replace("_", " "), pg, where)
        if it.get("label"):
            lab = "%d %s p0 %s" % (len(keys) + 1, o["group"].replace("_", " "), it["label"])
        tiles.append((crop, lab))
        keys.append(dict(n=len(keys) + 1, group=o["group"], where=where, page=pg, first_loss=o.get("first_loss"), A=A, B=B))
    for s in range(0, len(tiles), a.per):
        chunk = tiles[s:s + a.per]
        W, H = 580, 340
        cols = 3
        rows = (len(chunk) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * W, rows * H), "white")
        d = ImageDraw.Draw(sheet)
        for i, (c, lab) in enumerate(chunk):
            X, Y = (i % cols) * W, (i // cols) * H
            sheet.paste(c, (X + 10, Y + 5))
            d.text((X + 10, Y + H - 32), lab[:52], fill=(0, 0, 0), font=font)
        p = out / ("sheet%02d.png" % (s // a.per + 1))
        sheet.save(p)
        print(p)
    (out / "key.json").write_text(json.dumps(keys, indent=1))


if __name__ == "__main__":
    main()
