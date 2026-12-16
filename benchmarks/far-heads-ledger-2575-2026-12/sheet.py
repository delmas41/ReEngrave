"""ROADMAP 2.575: the print sheet for the owner (saved, not sent). One tile per bar holding a far head his bar truth names that the file writes wrong or not at all:
one staff, clef and key in view (the staff's start, cut from the same page), the bar's own part of the page, the print and nothing else. A thin box where the
reader has a head box on the head (the title says whose). No pitch, no count, no arrow."""
import sys
from common import *
from render import page_gray
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont

BOXC = (0, 120, 255)   # thin box colour (BGR below)


def staff_extent(idx_obs, skey):
    return idx_obs[skey]


def tile(plate, rows, rec_idx, page_cache):
    r0 = rows[0]
    page, system, staff, cell = r0["page"], r0["system"], r0["staff"], r0["cell"]
    skey = "staff/%d/%d/%d" % (page, system, staff)
    sp = rec_idx["sp"][skey]
    lines = rec_idx["lines"][skey]
    g = page_cache(plate, page)
    ext = rec_idx["extent"][skey]
    cb = rec_idx["cellbox"]["cell/%d/%d/%d/%d" % (page, system, staff, cell)]
    top = int(lines[0] - 11.5 * sp)
    bot = int(lines[-1] + 11.5 * sp)
    # clef + key strip: from the staff's start to ~11 spaces
    x0s = int(ext[0] - 0.5 * sp)
    strip = g[top:bot, x0s:int(x0s + 12 * sp)]
    # the bar
    bx0 = int(max(cb[0] - 1 * sp, x0s + 12 * sp))
    bx1 = int(min(cb[2] + 1 * sp, g.shape[1] - 1))
    if bx1 - bx0 > 900:
        bx1 = bx0 + 900
    body = g[top:bot, bx0:bx1]
    sep = np.full((strip.shape[0], 6), 128, np.uint8)
    img = np.concatenate([strip, sep, body], axis=1)
    img = cv2.cvtColor(img, cv2.COLOR_GRAY2BGR)
    off_x = strip.shape[1] + 6 - bx0
    drawn = 0
    seen = set()
    for r in rows:
        boxes = []
        if r.get("written"):
            boxes.append(r["box"])
        for x in r.get("boxes_near", []) or []:
            if x["cls"].startswith("notehead"):
                boxes.append(x["box"])
        for b in boxes:
            k = tuple(round(v) for v in b)
            if k in seen:
                continue
            seen.add(k)
            if bx0 - 5 <= (b[0] + b[2]) / 2 <= bx1:
                cv2.rectangle(img, (int(b[0] + off_x), int(b[1] - top)), (int(b[2] + off_x), int(b[3] - top)), (255, 120, 0), 1)
                drawn += 1
    sc = 1.4
    if sc != 1.0:
        img = cv2.resize(img, None, fx=sc, fy=sc, interpolation=cv2.INTER_AREA)
    return img, drawn


def main():
    from table import record_index
    T = json.load(open(OUT / "far_table.json"))
    tiles = []
    for plate in PLATES:
        rec = load_record(plate)
        idx = record_index(rec)
        idx["extent"] = {o["subject"]: o["value"] for o in rec["record"]["observations"] if o["quantity"] == "staff_extent"}
        bars = collections.OrderedDict()
        for r in T:
            if r["plate"] != plate:
                continue
            b = r["bt"]
            if b and b["verdict"] == "right":
                continue
            bars.setdefault((r["page"], r["system"], r["staff"], r["cell"], r["staff_name"], r["bar"]), []).append(r)
        for k, rows in bars.items():
            img, drawn = tile(plate, rows, idx, page_gray)
            title = "%s p%d  %s  bar %s   (thin box = the reader's own head box where it has one)" % ("Litolff" if plate == "litolff" else "Brahms", k[0], k[4], k[5])
            tiles.append((plate, k, title, img))
    outd = ROOT / "out" / "print" / "2575-far-heads"
    outd.mkdir(parents=True, exist_ok=True)
    # sheets of at most 4 tiles (small sheets)
    n = 0
    for i in range(0, len(tiles), 2):
        chunk = tiles[i:i + 2]
        W = max(t[3].shape[1] for t in chunk)
        pil = []
        H = 0
        for plate, k, title, img in chunk:
            H += img.shape[0] + 34
        canvas = Image.new("RGB", (W, H), "white")
        d = ImageDraw.Draw(canvas)
        y = 0
        for plate, k, title, img in chunk:
            d.text((6, y + 8), "%d.  %s" % (i + chunk.index((plate, k, title, img)) + 1, title), fill=(0, 0, 0))
            y += 34
            canvas.paste(Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB)), (0, y))
            y += img.shape[0]
        n += 1
        canvas.save(outd / ("sheet-%d.png" % n))
    print(len(tiles), "tiles,", n, "sheets")
    json.dump([(t[0], t[1], t[2]) for t in tiles], open(OUT / "sheet_index.json", "w"))


if __name__ == "__main__":
    main()
