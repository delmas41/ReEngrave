"""2.467 crops: one staff per case, clef and key in view, a thin box on the mark. Read only.
Top panel: the staff from its left end to just past the mark (scaled); bottom panel: the mark's neighbourhood.
    PYTHONPATH=. python3 benchmarks/brahms-pitch-moved-2026-12/crops.py ITEMS.json OUTDIR [--sheet NAME] [--nolabel]
ITEMS.json: [{"plate" (default brahms), "page", "box":[x0,y0,x1,y1], "lines":[5 staff line ys], "left": staff_extent x0, "label": str}]"""
import json, sys, pathlib
from PIL import Image, ImageDraw
from tools.omr.preprocessing import render_page
from tools.omr.staged.lane_report import LIB, PLATES

U = 32.0
RED = (220, 30, 30)


def staff_left(im, lines):
    g = im.convert("L")
    y = int(lines[2])
    run = 0
    for x in range(0, g.width):
        if min(g.getpixel((x, yy)) for yy in range(y - 3, y + 4)) < 128:
            run += 1
            if run > 60:
                return x - run
        else:
            run = 0
    return 0


def cut(im, it):
    lines, (x0, y0, x1, y1) = it["lines"], it["box"]
    U = (lines[-1] - lines[0]) / 4.0
    top = min(lines[0], y0) - 3 * U
    bot = max(lines[-1], y1) + 3 * U
    left = it["left"] - 10 if it.get("left") is not None else staff_left(im, lines)
    if left > x0 - 6 * U:
        left = max(0, x0 - 40 * U)
    right = x1 + 5 * U
    a = im.crop((int(left), int(top), int(right), int(bot))).copy()
    ImageDraw.Draw(a).rectangle([x0 - 3 - left, y0 - 3 - top, x1 + 3 - left, y1 + 3 - top], outline=RED, width=3)
    s = min(1.0, 1500 / a.width)
    a = a.resize((int(a.width * s), int(a.height * s)))
    cl = max(left, x0 - 14 * U)
    b = im.crop((int(cl), int(top), int(right), int(bot))).copy()
    ImageDraw.Draw(b).rectangle([x0 - 3 - cl, y0 - 3 - top, x1 + 3 - cl, y1 + 3 - top], outline=RED, width=3)
    k = 0.75 * max(1.0, 24.0 / U)          # a small-staff plate (Litolff) is drawn larger
    b = b.resize((int(b.width * k), int(b.height * k)))
    out = Image.new("RGB", (max(a.width, b.width), a.height + b.height + 6), (255, 255, 255))
    out.paste(a, (0, 0)); out.paste(b, (0, a.height + 6))
    return out


def main():
    items = json.load(open(sys.argv[1]))
    od = pathlib.Path(sys.argv[2]); od.mkdir(parents=True, exist_ok=True)
    nolabel = "--nolabel" in sys.argv
    name = sys.argv[sys.argv.index("--sheet") + 1] if "--sheet" in sys.argv else "sheet"
    cache, tiles = {}, []
    for n, it in enumerate(items, 1):
        pg = (it.get("plate", "brahms"), it["page"])
        if pg not in cache:
            cache.clear()
            cache[pg] = Image.fromarray(render_page(str(LIB / PLATES[pg[0]]["pdf"]), pg[1], dpi=600).rgb).convert("RGB")
        t = cut(cache[pg], it)
        t.save(od / f"{name}_{n:02d}.png")
        tiles.append((n, it, t))
    W = 1500
    H = sum(t.height + 34 for _, _, t in tiles) + 10
    sheet = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(sheet); y = 6
    for n, it, t in tiles:
        d.text((6, y + 4), f"{n}" + ("" if nolabel else "  " + it.get("label", "")), fill=(0, 0, 0))
        sheet.paste(t, (0, y + 26)); y += t.height + 34
    sheet.save(od / f"{name}.png")
    (od / f"{name}.key.json").write_text(json.dumps(items, indent=1))


if __name__ == "__main__":
    main()
