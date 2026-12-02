"""ROADMAP 2.379 step 0 -- crop a page region with the saved page-arc runs drawn on it (reading only, STAGED, the page arc reader's runs).

    python3 benchmarks/arc-unwitnessed-2026-11/r5_crop.py PLATE PAGE X0 Y0 X1 Y1 BINDING_JSON OUT_PNG [RUN_ID ...]

Draws every run whose box meets the crop (or only the named runs) on the raw page raster, each in its own colour, its id written at its left end.
"""
from __future__ import annotations

import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
SLICES = pathlib.Path("/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/lane-2.369-r3-slices")
CACHE = pathlib.Path("/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/lane-2.379-rasters")     # machine-local, not committed


def page_binary(plate: str, page: int):
    import numpy as np
    CACHE.mkdir(parents=True, exist_ok=True)
    f = CACHE / ("%s.p%d.npy" % (plate, page))
    if f.exists():
        return np.load(f)
    from tools.omr.staged import claim_readout as CR, cell_map as CM
    src = CR.resolve_source(str(SLICES / plate / ("p%d" % page)))
    rows = CR.read_rows(src, [page])
    pdf = CR.LIB / CR.edition_info(rows)["edition_path"]
    (pws, _cells), = CM.load_prepared(pdf, [page], root=CM.ROOT_DEFAULT)
    b = pws.page.binary
    np.save(f, b)
    return b


COLS = [(230, 0, 0), (0, 0, 230), (0, 150, 0), (200, 0, 200), (230, 120, 0), (0, 160, 160)]


def main(a):
    from PIL import Image, ImageDraw
    plate, page = a[0], int(a[1])
    x0, y0, x1, y1 = map(int, a[2:6])
    runs = json.loads(pathlib.Path(a[6]).read_text())["runs"]
    out = pathlib.Path(a[7])
    want = set(a[8:])
    b = page_binary(plate, page)
    im = Image.fromarray(b[y0:y1, x0:x1]).convert("RGB")
    k = 2
    im = im.resize((im.width * k, im.height * k))
    d = ImageDraw.Draw(im)
    n = 0
    for r in runs:
        bb = r["detail"].get("bbox_page_px")
        if not bb or r.get("value") not in ("run", "seeded"):
            continue
        if want and r["id"] not in want:
            continue
        if bb[2] < x0 or bb[0] > x1 or bb[3] < y0 or bb[1] > y1:
            continue
        c = COLS[n % len(COLS)]
        n += 1
        pts = [((p[0] - x0) * k, (p[1] - y0) * k) for p in r["detail"]["points"]]
        d.line(pts, fill=c, width=2)
        d.text((pts[0][0], pts[0][1] - 14), r["id"].split(":")[-1], fill=c)
        print(r["id"], c, [round(v) for v in bb], r["detail"].get("staff"))
    out.parent.mkdir(parents=True, exist_ok=True)
    im.save(out)


if __name__ == "__main__":
    main(sys.argv[1:])
