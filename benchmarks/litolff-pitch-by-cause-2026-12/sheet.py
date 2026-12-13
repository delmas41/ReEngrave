"""ROADMAP 2.454 -- contact sheets of the census items, for OUR look at the print (never sent to Sean: a thin red box marks the
written head; an unread item shows its staff's whole bar). Header (clef + key) of the staff on the left of each crop.

    PYTHONPATH=. python3 benchmarks/litolff-pitch-by-cause-2026-12/sheet.py --read DIR --page 2 --context 1 --out DIR
"""
import argparse
import importlib.util
import json
import pathlib

from PIL import Image, ImageDraw, ImageFont

from tools.omr.staged import lane_report as LR

HERE = pathlib.Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("bt_tiles", str(HERE / "tiles.py"))
T = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(T)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--read", required=True)
    ap.add_argument("--page", type=int, required=True)
    ap.add_argument("--context", default="1")
    ap.add_argument("--out", required=True)
    ap.add_argument("--per", type=int, default=8)
    a = ap.parse_args()
    rd = pathlib.Path(a.read)
    rows = json.loads((rd / ("census-p%d.json" % a.page)).read_text())
    boxes = json.loads((rd / ("litolff-p%d.boxes.json" % a.page)).read_text())
    pages = sorted({a.page} | {int(x) for x in a.context.split(",") if x})
    cells, staves = T.cell_geometry(LR.ensure_slices("litolff", pages, "20261210-night"), a.page)
    img = T.page_image("litolff", a.page)
    f = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 15)
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    tiles = []
    for i, r in enumerate(rows):
        s, st, c = r["system"], r["staff_idx"], r["cell"]
        ln = staves[(s, st)]["lines"]
        sp = (ln[-1] - ln[0]) / 4.0
        y0, y1 = int(ln[0] - 5 * sp), int(ln[-1] + 5 * sp)
        cx0, _, cx1, _ = cells[(s, st, c)]
        bx = (boxes.get(r.get("rg") or "") or {}).get("box")
        x0, x1 = int(cx0 - 40), int(cx1 + 60)
        bar = img.crop((x0, y0, x1, y1)).convert("RGB")
        if bx:
            ImageDraw.Draw(bar).rectangle((bx[0] - x0 - 2, bx[1] - y0 - 2, bx[2] - x0 + 2, bx[3] - y0 + 2), outline=(230, 0, 0))
        c0 = cells[(s, st, 0)]
        hx0 = staves[(s, st)]["x0"] or c0[0]
        if not (c0[0] <= hx0 < c0[0] + 0.5 * (c0[2] - c0[0])):
            hx0 = c0[0]
        hx1 = min(hx0 + 10 * sp, cells[(s, st, 0)][2])
        head = img.crop((int(hx0), y0, int(hx1), y1)).convert("RGB")
        w = head.width + 8 + bar.width
        t = Image.new("RGB", (max(w, 420), bar.height + 40), "white")
        t.paste(head, (0, 40))
        t.paste(bar, (head.width + 8, 40))
        ImageDraw.Draw(t).text((4, 2), "#%d p%d %s bar %s beat %g: truth %s, written %s" % (
            i, a.page, r["staff"], r["bar"], r["onset"], r["truth"], r.get("written") or "nothing"), fill=(0, 0, 0), font=f)
        ImageDraw.Draw(t).text((4, 20), "truth bar: %s" % r["truth_bar"][:70], fill=(0, 0, 160), font=f)
        tiles.append(t)
    for k in range(0, len(tiles), a.per):
        grp = tiles[k:k + a.per]
        cols = 2
        rws = (len(grp) + 1) // 2
        cw = max(t.width for t in grp)
        rh = max(t.height for t in grp)
        sheet = Image.new("RGB", (cols * cw + 10, rws * rh + 10 * rws), "white")
        for j, t in enumerate(grp):
            sheet.paste(t, ((j % 2) * (cw + 10), (j // 2) * (rh + 10)))
        sc = min(1.0, 1900.0 / sheet.width)
        sheet = sheet.resize((int(sheet.width * sc), int(sheet.height * sc)), Image.LANCZOS)
        p = out / ("p%d-sheet-%02d.png" % (a.page, k // a.per))
        sheet.save(p)
        print(p)


if __name__ == "__main__":
    main()
