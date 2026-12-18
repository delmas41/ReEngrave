"""A close crop of one staff across bars, with pitch-name ticks at the bar's OWN staff lines (measured locally at
each side of each bar: a scanned staff tilts). For filling a page's reading by eye (ROADMAP 2.448).

    PYTHONPATH=. python3 benchmarks/bar-truth-2026-12/crop.py --plate litolff --page 3 --context 2 \\
        --system 0 --staff 7 --cells 0-3 --clef G --out /tmp/x.png [--scale 3 --up 7 --down 6] [--whole-system]

--clef G | F | C3 (alto) | C4 (tenor): names the ticks; red = lines, green = spaces. The labels can be off by a line
at a tilted staff's far end: read the actual lines. --whole-system draws every staff of the system for the cells
(no ticks), to see what the other instruments do.
"""
import argparse
import importlib.util as _ilu
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from tools.omr.staged import lane_report as LR  # noqa: E402

_spec = _ilu.spec_from_file_location("bt_tiles", pathlib.Path(__file__).with_name("tiles.py"))
T = _ilu.module_from_spec(_spec)
_spec.loader.exec_module(T)

NAMES = "CDEFGAB"


def di(n):
    return int(n[1]) * 7 + NAMES.index(n[0])


def name(k):
    return NAMES[k % 7] + str(k // 7)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--plate", required=True)
    ap.add_argument("--page", type=int, required=True)
    ap.add_argument("--context", default="")
    ap.add_argument("--tag", default="20261210-night")
    ap.add_argument("--system", type=int, required=True)
    ap.add_argument("--staff", type=int, default=0)
    ap.add_argument("--cells", required=True, help="a-b")
    ap.add_argument("--clef", default="G")
    ap.add_argument("--out", required=True)
    ap.add_argument("--scale", type=float, default=3)
    ap.add_argument("--up", type=float, default=7)
    ap.add_argument("--down", type=float, default=6)
    ap.add_argument("--whole-system", action="store_true")
    a = ap.parse_args()
    pages = sorted({a.page} | {int(x) for x in a.context.split(",") if x})
    cells, staves = T.cell_geometry(LR.ensure_slices(a.plate, pages, a.tag), a.page)
    img = T.page_image(a.plate, a.page).convert("L")
    A = np.asarray(img)
    s, st = a.system, a.staff
    c0, c1 = map(int, a.cells.split("-"))
    if a.whole_system:
        sts = sorted(k[1] for k in staves if k[0] == s)
        y0 = int(staves[(s, sts[0])]["lines"][0] - 60)
        y1 = int(staves[(s, sts[-1])]["lines"][-1] + 60)
        x0, x1 = int(cells[(s, sts[0], c0)][0]), int(cells[(s, sts[0], c1)][2])
        im = img.crop((x0, y0, x1, y1))
        sc = min(1.0, 1600.0 / max(im.width, im.height))
        im.resize((int(im.width * sc), int(im.height * sc)), Image.LANCZOS).save(a.out)
        print(a.out)
        return
    ln = staves[(s, st)]["lines"]
    sp = (ln[-1] - ln[0]) / 4
    b = di({"G": "E4", "F": "G2", "C3": "F3", "C4": "D3"}[a.clef])
    y0, y1 = int(ln[0] - a.up * sp), int(ln[-1] + a.down * sp)
    x0, x1 = int(cells[(s, st, c0)][0]), int(cells[(s, st, c1)][2])
    im = img.crop((x0, y0, x1, y1)).convert("RGB")
    im = im.resize((int(im.width * a.scale), int(im.height * a.scale)), Image.LANCZOS)
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 16)
    for c in range(c0, c1 + 1):
        cx0, _, cx1, _ = cells[(s, st, c)]
        for side, (xa, xb) in (("L", (cx0 + 6, cx0 + 40)), ("R", (cx1 - 40, cx1 - 6))):
            xa, xb = int(xa), int(xb)
            prof = (255 - A[int(ln[0] - sp):int(ln[-1] + sp), xa:xb]).mean(1)
            loc = []
            for L in ln:
                lo, hi = int(L - sp / 3 - (ln[0] - sp)), int(L + sp / 3 - (ln[0] - sp))
                loc.append(ln[0] - sp + lo + int(np.argmax(prof[lo:hi])))
            lsp = (loc[-1] - loc[0]) / 4
            for i in range(-12, 13):
                yy = (loc[-1] - i * lsp / 2 - y0) * a.scale
                X = ((xa if side == "L" else xb) - x0) * a.scale
                col = (220, 0, 0) if i % 2 == 0 else (0, 150, 0)
                d.line((X - 14, yy, X, yy) if side == "L" else (X, yy, X + 14, yy), fill=col, width=2)
                if i % 2 == 0 and side == "L":
                    d.text((X - 48, yy - 9), name(b + i), fill=col, font=f)
    im.save(a.out)
    print(a.out, im.size)


if __name__ == "__main__":
    main()
