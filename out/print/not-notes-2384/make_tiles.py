"""2.384: the 24-tile sheet of the problem. One staff per tile: the staff's own clef + key (cut from the left of the same staff) beside the window
round the mark; ONE thin box (7 px outward from the reader's own box, so its inner edge sits exactly on the detector's box), nothing else drawn.
    python3 out/print/not-notes-2384/make_tiles.py   -> tiles_24.png, tiles_24_key.json   (the 24 are a seeded random draw of the 33 marks 2.381 turned blue)
Question to Sean for each tile: what is the mark in the box (a note / a rest / part of a letter / part of a slur or tie / something else)?"""
import json
import pathlib
import random
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
sys.path.insert(0, str(HERE.parent / "note-length-2381"))
from PIL import Image, ImageDraw  # noqa: E402
from tools.omr.staged import lane_report as LR  # noqa: E402
from tools.omr.preprocessing import render_page  # noqa: E402
import probe as P  # noqa: E402

B = 7                     # box line, px in the tile
PX_SP = 30.0              # tile scale: px per staff space
HDR_SP = 11.0             # header strip width (clef + key), staff spaces
WIN_SP = 6.5              # window half width round the mark
PAD_SP = 2.5
_pages = {}


def page_img(plate, page):
    k = (plate, page)
    if k not in _pages:
        _pages.clear()
        _pages[k] = Image.fromarray(render_page(str(LR.LIB / LR.PLATES[plate]["pdf"]), page, dpi=600).rgb).convert("RGB")
    return _pages[k]


def boxes(plate, page):
    d = P.cut(plate, page)
    out = {}
    with open(d / "observations.jsonl") as f:
        for line in f:
            if '"glyph_box"' not in line:
                continue
            o = json.loads(line)
            if o.get("quantity") == "glyph_box" and (o.get("detail") or {}).get("bbox_page_px"):
                out[o["subject"]] = (o["value"][0], [float(v) for v in o["detail"]["bbox_page_px"]])
    return out


def tile(plate, glyph, box):
    page, sysn, row, cell = (int(v) for v in re.match(r"glyph/(\d+)/(\d+)/(\d+)/(\d+)/", glyph).groups())
    u = LR.PLATES[plate]["unit"]
    bx = boxes(plate, page)
    own = [b for k, (c, b) in bx.items() if c == "staff" and k.startswith("glyph/%d/%d/%d/%d/" % (page, sysn, row, cell))]
    head = [b for k, (c, b) in bx.items() if c == "staff" and k.startswith("glyph/%d/%d/%d/0/" % (page, sysn, row))]
    sy0, sy1 = (min(b[1] for b in own), max(b[3] for b in own)) if own else (box[1] - 3 * u, box[3] + 3 * u)
    sy0, sy1 = min(sy0, box[1]), max(sy1, box[3])
    hy0, hy1 = (min(b[1] for b in head), max(b[3] for b in head)) if head else (sy0, sy1)
    hx0 = min(b[0] for b in head) if head else box[0] - 20 * u
    im = page_img(plate, page)
    H = int((max(sy1 - sy0, hy1 - hy0) + 2 * PAD_SP * u))
    cy, hcy = (sy0 + sy1) / 2, (hy0 + hy1) / 2
    wx0, wx1 = (box[0] + box[2]) / 2 - WIN_SP * u, (box[0] + box[2]) / 2 + WIN_SP * u
    win = im.crop((int(wx0), int(cy - H / 2), int(wx1), int(cy + H / 2))).copy()
    hdr = im.crop((int(hx0), int(hcy - H / 2), int(hx0 + HDR_SP * u), int(hcy + H / 2))).copy()
    s = PX_SP / u
    win = win.resize((int(win.width * s), int(win.height * s)), Image.LANCZOS)
    hdr = hdr.resize((int(hdr.width * s), int(hdr.height * s)), Image.LANCZOS)
    bb = [(box[0] - int(wx0)) * s, (box[1] - int(cy - H / 2)) * s, (box[2] - int(wx0)) * s, (box[3] - int(cy - H / 2)) * s]
    ImageDraw.Draw(win).rectangle([round(bb[0]) - B, round(bb[1]) - B, round(bb[2]) + B - 1, round(bb[3]) + B - 1], outline=(255, 140, 0), width=B)
    out = Image.new("RGB", (hdr.width + 10 + win.width, max(hdr.height, win.height)), (255, 255, 255))
    out.paste(hdr, (0, 0))
    ImageDraw.Draw(out).line([(hdr.width + 4, 0), (hdr.width + 4, out.height)], fill=(150, 150, 150), width=2)
    out.paste(win, (hdr.width + 10, 0))
    return out


def main():
    blue = json.loads((HERE.parent / "note-length-2381" / "blue_list.json").read_text())
    random.seed(2384)
    pick = sorted(random.sample(blue, 24), key=lambda r: (r[0], r[1]))
    random.shuffle(pick)
    tiles, key = [], []
    for i, (plate, g, box) in enumerate(pick, 1):
        t = tile(plate, g, box)
        tiles.append(t)
        key.append(dict(tile=i, plate=plate, glyph=g, page=int(g.split("/")[1]), box_page_px=[round(v, 1) for v in box]))
    cols = 3
    w = max(t.width for t in tiles)
    h = max(t.height for t in tiles)
    rows = (len(tiles) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * (w + 12) + 12, rows * (h + 26) + 12), (255, 255, 255))
    d = ImageDraw.Draw(sheet)
    for k, t in enumerate(tiles):
        x, y = 12 + (k % cols) * (w + 12), 12 + (k // cols) * (h + 26)
        d.text((x, y + 2), str(k + 1), fill=(0, 0, 0))
        sheet.paste(t, (x, y + 16))
    sheet.save(HERE / "tiles_24.png")
    (HERE / "tiles_24_key.json").write_text(json.dumps(key, indent=1))
    print(sheet.size)


if __name__ == "__main__":
    main()
