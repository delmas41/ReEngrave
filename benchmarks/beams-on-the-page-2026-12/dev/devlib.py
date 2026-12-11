"""Dev helpers (lane 2.402): load a dumped page canvas, map cell px -> page px, crop to PNG."""
import json, pathlib
import numpy as np
from PIL import Image, ImageDraw

OUT = pathlib.Path(__file__).parent


def load(plate, p, raw=False):
    z = np.load(OUT / ("canvas_%s_%d.npz" % (plate, p)))
    h, w = z["shape"]
    ink = np.unpackbits(z["raw" if raw else "bits"], axis=1)[:, :w].astype(bool)
    geo = json.loads((OUT / ("geo_%s_%d.json" % (plate, p))).read_text())
    return ink, geo


def local_map(geo):
    by_sys = {}
    for s in geo["staves"]:
        by_sys.setdefault(s["sys"], []).append(s["i"])
    out = {}
    for sy, idx in by_sys.items():
        for k, i in enumerate(sorted(idx)):
            out[(sy, k)] = i
    return out


def cell_of(geo, system, staff, measure):
    lm = local_map(geo)
    si = lm[(system, staff)]
    for c in geo["cells"]:
        if c["staff"] == si and c["measure"] == measure:
            return c
    raise KeyError((system, staff, measure))


def to_page(c, box):
    r, up = c["rect"], c["up"]
    x, y, w, h = box
    return [r[0] + x / up, r[1] + y / up, w / up, h / up]


def crop_png(ink, cx, cy, half_w, half_h, path, boxes=(), scale=4):
    x0, y0 = max(0, int(cx - half_w)), max(0, int(cy - half_h))
    x1, y1 = min(ink.shape[1], int(cx + half_w)), min(ink.shape[0], int(cy + half_h))
    a = np.where(ink[y0:y1, x0:x1], 0, 255).astype(np.uint8)
    im = Image.fromarray(a).convert("RGB").resize(((x1 - x0) * scale, (y1 - y0) * scale), Image.NEAREST)
    d = ImageDraw.Draw(im)
    for b, col in boxes:
        d.rectangle([(b[0] - x0) * scale, (b[1] - y0) * scale, (b[0] + b[2] - x0) * scale, (b[1] + b[3] - y0) * scale], outline=col, width=2)
    im.save(path)
    return (x0, y0)
