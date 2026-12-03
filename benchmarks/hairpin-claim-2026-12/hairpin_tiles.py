"""ROADMAP 2.369 r5b -- one blind tile per GAINED hairpin (a `wedge_box` row the ON gather files and the OFF gather does not), shuffled, one sheet + key json.

    python3 benchmarks/hairpin-claim-2026-12/hairpin_tiles.py OUT_PREFIX PLATE:PAGE:WEDGEROWS.json:BOXES.json [...]

Each tile: the 600-dpi page cut to ONE staff (the hairpin's own staff, from the reader's subject key) plus the room the hairpin takes below it, and the staff
BELOW as well where the hairpin sits between the two; the whole hairpin end to end with 2 staff spaces of room either side; ONE orange box, line 7 px, whose
INNER edge sits exactly on the hairpin reader's own box (`bbox_page_px` of its `wedge_box` row); nothing else drawn. The key (not shown to Sean) names plate,
page, system, staff, row, kind and the box.
"""
import json
import os
import random
import sys

sys.path.insert(0, os.getcwd())
from PIL import Image, ImageDraw  # noqa: E402

from tools.omr.preprocessing import render_page  # noqa: E402

LIB = "/Users/seanjohnson/Desktop/ReEngrave/library/editions/"
PDF = {"brahms": LIB + "brahms/symphony-1-op68/brahms--symphony-1-op68--breitkopf-hartel-brahms--imslp317803.pdf",
       "litolff": LIB + "beethoven/symphony-5-op67/beethoven--symphony-5-op67--henry-litolff-s-verlag-1870--imslp984073.pdf"}
ORANGE = (255, 120, 0)
LINE = 7
W = 1250


def staff_rows(boxes, page, sys_, staff, x0, x1):
    pre = "glyph/%d/%d/%d/" % (page, sys_, staff)
    top, bot = [], []
    for k, v in boxes.items():
        if k.startswith(pre) and v.get("cls") == "staff":
            b = v["box"]
            if b[2] >= x0 and b[0] <= x1:
                top.append(b[1])
                bot.append(b[3])
    return (min(top), max(bot)) if top else None


def main(out_prefix, specs):
    items = []
    for s in specs:
        plate, page, rows_json, boxes_json = s.split(":")
        rows = json.load(open(rows_json))["on_only"]
        boxes = json.load(open(boxes_json))
        for r in rows:
            items.append((plate, int(page), r, boxes))
    random.Random(2377).shuffle(items)
    items = items[:24]
    pages, tiles, key = {}, [], []
    for n, (plate, pg, r, boxes) in enumerate(items, 1):
        _, _pg, sy, st = r["subject"].split("/")[:4]
        sy, st = int(sy), int(st)
        bx = r["box"]
        sp = float(r.get("sp") or (27.5 if plate == "brahms" else 15.75))
        if (plate, pg) not in pages:
            pages[(plate, pg)] = Image.fromarray(render_page(PDF[plate], pg, dpi=600).rgb).convert("RGB")
        im = pages[(plate, pg)]
        x0, x1 = bx[0] - 4 * sp, bx[2] + 4 * sp
        if x1 - x0 < 0.5 * W:
            c = (x0 + x1) / 2.0
            x0, x1 = c - 0.25 * W, c + 0.25 * W
        own = staff_rows(boxes, pg, sy, st, x0, x1)
        below = staff_rows(boxes, pg, sy, st + 1, x0, x1)
        top = own[0] if own else bx[1] - 5 * sp
        bot = own[1] if own else bx[1] - sp
        y0 = min(top, bx[1]) - 1.5 * sp
        y1 = max(bot, bx[3]) + 1.5 * sp
        between = below is not None and bx[3] + 2.0 * sp > below[0]
        if between:
            y1 = below[1] + 1.0 * sp
        x0, x1, y0, y1 = max(0, x0), min(im.width, x1), max(0, y0), min(im.height, y1)
        crop = im.crop((int(x0), int(y0), int(x1), int(y1)))
        sc = W / crop.width
        tile = crop.resize((W, int(round(crop.height * sc))), Image.LANCZOS)
        dr = ImageDraw.Draw(tile)
        b = [(bx[0] - int(x0)) * sc, (bx[1] - int(y0)) * sc, (bx[2] - int(x0)) * sc, (bx[3] - int(y0)) * sc]
        dr.rectangle([b[0] - LINE, b[1] - LINE, b[2] + LINE - 1, b[3] + LINE - 1], outline=ORANGE, width=LINE)
        tile.save("%s_tile_%d.png" % (out_prefix, n))
        tiles.append(tile)
        key.append(dict(tile=n, plate=plate, page=pg, system=sy, staff=st, row=r["id"], kind=r["kind"], box_page_px=bx, crop_page_px=[int(x0), int(y0), int(x1), int(y1)],
                        scale=sc, staff_below_included=between))
    gap, lab = 30, 34
    rows_ = [tiles[j:j + 2] for j in range(0, len(tiles), 2)]
    H = sum(max(t.height for t in r) + lab for r in rows_)
    sheet = Image.new("RGB", (2 * W + gap, H), "white")
    dr = ImageDraw.Draw(sheet)
    y = 0
    for j, r in enumerate(rows_):
        for k, t in enumerate(r):
            dr.text((k * (W + gap) + 6, y + 8), "Tile %d" % (2 * j + k + 1), fill=(0, 0, 0))
            sheet.paste(t, (k * (W + gap), y + lab))
        y += max(t.height for t in r) + lab
    sheet.save(out_prefix + ".png")
    json.dump(key, open(out_prefix + "_key.json", "w"), indent=1)
    print(len(tiles), sheet.size)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
