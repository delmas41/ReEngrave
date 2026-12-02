"""2.369 r3 -- the 11 slur markers the flags lost (OFF wrote them, ON does not) are 6 arcs; one blind tile per arc, shuffled.

Reads saved output only (the OFF arm's per-page binding.json / boxes.json under library/_shared-records/lane-2.369-r3-runs/m1201-off); renders the
600-dpi page; draws ONE orange box, line 7 px, whose inner edge sits exactly on the extent of the arc reader's own traced run (`bbox_page_px` of the
OFF arm's page_arc row); nothing else. One staff plus the room the arc takes above or below it, both ends of the arc and the notes at each end whole.

    python3 out/print/arc-build/lost_slurs_r3_11_cut.py            (run from the worktree root)
"""
import json
import os
import random
import sys

sys.path.insert(0, os.getcwd())
from PIL import Image, ImageDraw  # noqa: E402

from tools.omr.preprocessing import render_page  # noqa: E402

RUNS = "/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/lane-2.369-r3-runs/m1201-off/"
LIB = "/Users/seanjohnson/Desktop/ReEngrave/library/editions/"
PDF = {"brahms": LIB + "brahms/symphony-1-op68/brahms--symphony-1-op68--breitkopf-hartel-brahms--imslp317803.pdf",
       "litolff": LIB + "beethoven/symphony-5-op67/beethoven--symphony-5-op67--henry-litolff-s-verlag-1870--imslp984073.pdf"}
ORANGE = (255, 120, 0)
LINE = 7
W = 1250
OUT = os.path.join("out", "print", "arc-build")

# (plate, page, [system, staff], OFF run row id)
ARCS = [
    ("litolff", 3, (0, 1), "obs:029767"),
    ("litolff", 3, (0, 4), "obs:029761"),
    ("litolff", 10, (1, 4), "obs:046024"),
    ("brahms", 19, (0, 1), "obs:072309"),
    ("brahms", 19, (0, 1), "obs:072314"),
    ("brahms", 26, (0, 5), "obs:063149"),
]


def staff_extent(boxes, page, sys_, staff, x0, x1):
    top, bot = [], []
    pre = "glyph/%d/%d/%d/" % (page, sys_, staff)
    for k, v in boxes.items():
        if k.startswith(pre) and v.get("cls") == "staff":
            b = v["box"]
            if b[2] >= x0 and b[0] <= x1:
                top.append(b[1])
                bot.append(b[3])
    return min(top), max(bot)


def main():
    rng = random.Random(369)
    order = list(range(len(ARCS)))
    rng.shuffle(order)
    pages, tiles, key = {}, [], []
    for n, idx in enumerate(order, 1):
        plate, pg, (sy, st), row = ARCS[idx]
        d = json.load(open(RUNS + "%s.p%d.binding.json" % (plate, pg)))
        run = next(r for r in d["runs"] if r["id"] == row)
        bx = run["detail"]["bbox_page_px"]
        boxes = json.load(open(RUNS + "%s.p%d.boxes.json" % (plate, pg)))
        if (plate, pg) not in pages:
            pages[(plate, pg)] = Image.fromarray(render_page(PDF[plate], pg, dpi=600).rgb).convert("RGB")
        im = pages[(plate, pg)]
        sp = run["detail"]["space_page_px"]
        s_top, s_bot = staff_extent(boxes, pg, sy, st, bx[0] - 3 * sp, bx[2] + 3 * sp)
        x0, x1 = bx[0] - 3.5 * sp, bx[2] + 3.5 * sp
        if x1 - x0 < 0.64 * W:
            c = (x0 + x1) / 2.0
            x0, x1 = c - 0.32 * W, c + 0.32 * W
        y0 = min(s_top, bx[1]) - 1.5 * sp
        y1 = max(s_bot, bx[3]) + 1.5 * sp
        x0, x1, y0, y1 = max(0, x0), min(im.width, x1), max(0, y0), min(im.height, y1)
        crop = im.crop((int(x0), int(y0), int(x1), int(y1)))
        sc = W / crop.width
        tile = crop.resize((W, int(round(crop.height * sc))), Image.LANCZOS)
        dr = ImageDraw.Draw(tile)
        # inner edge of the 7 px ring exactly on the run's own extent
        bxs = [(bx[0] - int(x0)) * sc, (bx[1] - int(y0)) * sc, (bx[2] - int(x0)) * sc, (bx[3] - int(y0)) * sc]
        dr.rectangle([bxs[0] - LINE, bxs[1] - LINE, bxs[2] + LINE - 1, bxs[3] + LINE - 1], outline=ORANGE, width=LINE)
        tile.save(os.path.join(OUT, "lost_slurs_r3_11_tile_%d.png" % n))
        tiles.append(tile)
        key.append(dict(tile=n, plate=plate, page=pg, system=sy, staff=st, off_run_row=row, run_box_page_px=bx, crop_page_px=[int(x0), int(y0), int(x1), int(y1)], scale=sc))
    gap, lab = 30, 34
    rows = [tiles[j:j + 2] for j in range(0, len(tiles), 2)]
    H = sum(max(t.height for t in r) + lab for r in rows)
    sheet = Image.new("RGB", (2 * W + gap, H), "white")
    dr = ImageDraw.Draw(sheet)
    y = 0
    for j, r in enumerate(rows):
        for k, t in enumerate(r):
            dr.text((k * (W + gap) + 6, y + 8), "Tile %d" % (2 * j + k + 1), fill=(0, 0, 0))
            sheet.paste(t, (k * (W + gap), y + lab))
        y += max(t.height for t in r) + lab
    sheet.save(os.path.join(OUT, "lost_slurs_r3_11.png"))
    json.dump(key, open(os.path.join(OUT, "lost_slurs_r3_11_places.json"), "w"), indent=1)   # becomes the key's place half (not shown to Sean)
    print([(k["tile"], k["plate"], k["page"]) for k in key], sheet.size)


if __name__ == "__main__":
    main()
