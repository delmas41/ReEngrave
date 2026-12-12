"""Dev (ROADMAP 2.423): explain the band(s) a page reading counted at one stem end on a dumped page (`dump_2423.py`): each band's box, length,
thickness, how straight its middle runs, the stems it joins by ink, and which earlier claims' ink lies on or beside it; and a crop: render grey,
band ink blue, each claim owner's ink its own colour.

usage: python3 explain_2423.py DUMP_DIR PLATE PAGE NOTE_PREFIX [OUT_PNG]     (NOTE_PREFIX e.g. glyph/15/1/12/9 -- every stem row whose subject starts so)
"""
import json
import pathlib
import sys

import numpy as np

from tools.omr.staged import beam_ink as BI

d, plate, page_i, pref = pathlib.Path(sys.argv[1]), sys.argv[2], int(sys.argv[3]), sys.argv[4]
outp = sys.argv[5] if len(sys.argv) > 5 else None
meta = json.load(open(d / ("page_%s_%d.json" % (plate, page_i))))
z = np.load(d / ("page_%s_%d.npz" % (plate, page_i)))
h, w = z["shape"]
U = lambda k: np.unpackbits(z[k], axis=1)[:, :w].astype(bool)
ink, raw, claimed, letters, slashes = (U(k) for k in ("ink", "raw", "claimed", "letters", "slashes"))
owners = {k[4:]: U(k) for k in z.files if k.startswith("own_")}
sp = meta["sp"]
pg = BI.prepare(ink, sp, claimed, raw=raw, t=meta["t0"], letters=letters, slashes=slashes)
both = [(e["stem"][0], e["stem"][1], e["stem"][2], "top") for e in meta["ends"]] + [(e["stem"][0], e["stem"][1], e["stem"][3], "bottom") for e in meta["ends"]]
BI.measure_page(pg, both)
print("page t %.3f p %.3f (dump %.3f %.3f) sp %.2f" % (pg.t, pg.p, meta["t"], meta["p"], sp))
from scipy import ndimage
import re


def key(s):
    """`Subject(kind=<Kind.GLYPH: 'glyph'>, page=15, system=1, ...)` -> glyph/15/1/9/4/375014."""
    if s.startswith("glyph/"):
        return s
    v = dict(re.findall(r"(page|system|staff|cell|glyph)=(\d+)", s))
    return "glyph/%s/%s/%s/%s/%s" % (v["page"], v["system"], v["staff"], v["cell"], v["glyph"])


for e in meta["ends"]:
    e["subject"] = key(e["subject"])
    if not e["subject"].startswith(pref):
        continue
    x0, x1, yt, yb = e["stem"]
    for end in ("top", "bottom"):
        r = BI.read_end(pg, x0, x1, yt if end == "top" else yb, end, length_px=yb - yt)
        if not r["possible"]:
            continue
        inward = 1 if end == "top" else -1
        print("\n%s row %s end %s stem x %.0f-%.0f y %.0f-%.0f: %s %s-%s why=%s tip %s" % (e["subject"], e["row"], end, x0, x1, yt, yb, r["state"],
              r["certain"], r["possible"], r.get("why"), r["tip_y"]))
        labs = sorted({l for s in (r["L"], r["R"]) for l in (s.get("bands") or ())})
        for s, nm in ((r["L"], "L"), (r["R"], "R")):
            print("  %s %s" % (nm, {k: s.get(k) for k in ("state", "certain", "possible", "why", "outer_joins", "reach", "one_stem", "runs", "share")}))
        for lab in labs:
            sl = BI._band_box(pg, lab)
            m = pg.labels[sl] == lab
            cols = np.flatnonzero(m.any(axis=0))
            mids, ths = [], []
            for j in cols:
                rr = np.flatnonzero(m[:, j])
                mids.append((rr.min() + rr.max()) / 2.0)
                ths.append(rr.size)
            mids, ths = np.array(mids), np.array(ths)
            fit = np.polyfit(cols, mids, 1) if cols.size >= 3 else (0, 0)
            res = float(np.max(np.abs(mids - np.polyval(fit, cols)))) if cols.size >= 3 else 0.0
            fit2 = np.polyfit(cols, mids, 2) if cols.size >= 5 else (0, 0, 0)
            stems = BI.band_stems(pg, lab, inward)
            near = ndimage.binary_dilation(pg.labels == lab, iterations=3)
            own = {o: int((mm & near).sum()) for o, mm in owners.items() if (mm & near).any()}
            print("  band %d box x %d-%d y %d-%d len %.2fsp thick med %.2fsp max %.2fsp; mid-line off a straight line max %.2fsp, quad %.4f; slope %.3f;"
                  " stems %s; front&back %s; apart %d; owners beside %s" % (
                      lab, sl[1].start, sl[1].stop, sl[0].start, sl[0].stop, cols.size / sp, np.median(ths) / sp, ths.max() / sp, res / sp,
                      float(fit2[0]) * sp, float(fit[0]), [round(x) for x in stems], BI.stems_front_and_back(pg, lab, inward),
                      BI.band_levels_apart(pg, lab), own))
        if outp:
            from PIL import Image
            cx, cy = (x0 + x1) / 2, r["tip_y"]
            a, b = int(max(0, cx - 4 * sp)), int(min(w, cx + 4 * sp))
            c, e_ = int(max(0, cy - 3 * sp)), int(min(h, cy + 3 * sp))
            rgb = np.full((e_ - c, b - a, 3), 255, np.uint8)
            rgb[raw[c:e_, a:b]] = (170, 170, 170)
            pal = [(230, 120, 0), (0, 160, 0), (200, 0, 200), (0, 170, 170), (150, 90, 0), (120, 0, 0), (0, 0, 120), (90, 90, 0)]
            for i, (o, mm) in enumerate(sorted(owners.items())):
                rgb[mm[c:e_, a:b] & raw[c:e_, a:b]] = pal[i % len(pal)]
            rgb[pg.band[c:e_, a:b]] = (0, 60, 255)
            for lab in labs:
                rgb[pg.labels[c:e_, a:b] == lab] = (255, 0, 0)
            im = Image.fromarray(rgb).resize(((b - a) * 3, (e_ - c) * 3), Image.NEAREST)
            p = outp.replace(".png", "_%s_%s.png" % (e["row"].replace(":", ""), end))
            im.save(p)
            print("  crop", p, "owners colours:", {o: pal[i % len(pal)] for i, o in enumerate(sorted(owners))})
