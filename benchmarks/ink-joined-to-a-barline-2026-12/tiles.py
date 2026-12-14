"""ROADMAP 2.476: print tiles. One staff per tile, the page's own binary as black ink, a thin box at the mark, NOTHING else drawn.
    tiles.make(items, outdir, name, ncol) -> writes outdir/name_N.png sheets and outdir/name.key.json (the key lives OUTSIDE the tiles)."""
import sys, json, pathlib
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, "benchmarks/ink-joined-to-a-barline-2026-12")
import inklib as I, rasters as R, viz

_cache = {}


def ink(plate, page):
    if (plate, page) not in _cache:
        _cache.clear(); _cache[(plate, page)] = R.cached(I.SCR, plate, page)
    return _cache[(plate, page)]


def staff_of(plate, page, box):
    st = I.staves_of(I.rows_of(plate, page))
    cy = (box[1] + box[3]) / 2; best = None
    for k, s in st.items():
        l = s["lines"]; d = 0 if l[0] - 2 * s["sp"] <= cy <= l[-1] + 2 * s["sp"] else min(abs(cy - l[0]), abs(cy - l[-1]))
        if best is None or d < best[0]:
            best = (d, k, s)
    return best[1], best[2]


def tile(plate, page, box, padl=9.0, padr=3.5, padv=1.2, scale=None):
    im = ink(plate, page)
    k, s = staff_of(plate, page, box)
    sp = s["sp"]; l = s["lines"]
    X0, X1 = max(0, int(box[0] - padl * sp)), min(im.shape[1], int(box[2] + padr * sp))
    Y0, Y1 = max(0, int(min(l[0], box[1]) - padv * sp)), min(im.shape[0], int(max(l[-1], box[3]) + padv * sp))
    a = np.full((Y1 - Y0, X1 - X0, 3), 255, np.uint8)
    a[im[Y0:Y1, X0:X1]] = (0, 0, 0)
    t = Image.fromarray(a)
    k2 = scale or (260.0 / (X1 - X0)) * 1.0
    k2 = max(k2, 18.0 / sp) if scale is None else k2
    t = t.resize((int(t.width * k2), int(t.height * k2)), Image.LANCZOS)
    d = ImageDraw.Draw(t)
    d.rectangle([(box[0] - 2 - X0) * k2, (box[1] - 2 - Y0) * k2, (box[2] + 2 - X0) * k2, (box[3] + 2 - Y0) * k2], outline=(220, 30, 30), width=1)
    return t


def make(items, outdir, name, ncol=2, per=12):
    outdir = pathlib.Path(outdir); outdir.mkdir(parents=True, exist_ok=True)
    key = []
    tl = []
    for i, it in enumerate(items, 1):
        t = tile(it["plate"], it["page"], it["box"])
        d = ImageDraw.Draw(t); d.text((3, 2), str(i), fill=(0, 0, 255))
        tl.append(t); key.append(dict(n=i, **it))
    for j in range(0, len(tl), per):
        viz.sheet(tl[j:j + per], ncol).save(outdir / f"{name}_{j // per + 1}.png")
    json.dump(key, open(outdir / f"{name}.key.json", "w"), indent=1, default=str)
    return key
