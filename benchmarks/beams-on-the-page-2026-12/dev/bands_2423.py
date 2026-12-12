"""Dev (ROADMAP 2.423): for every note of a page census (`census_2423.py`), the band(s) its tip reading counted, with Sean's beam witnesses asked of
each (2.419: stems joined by ink front and back, a beam's thickness along its run) -- which of the narrowed / changed readings rest on a band no
witness calls a beam. Writes `bands_<plate>_<page>.json` beside the census.

usage: python3 bands_2423.py DUMP_DIR PLATE PAGE
"""
import json
import pathlib
import sys

import numpy as np

from tools.omr.staged import beam_ink as BI

d, plate, page_i = pathlib.Path(sys.argv[1]), sys.argv[2], int(sys.argv[3])
meta = json.load(open(d / ("page_%s_%d.json" % (plate, page_i))))
cen = json.load(open(d / ("census_%s_%d.json" % (plate, page_i))))
z = np.load(d / ("page_%s_%d.npz" % (plate, page_i)))
h, w = z["shape"]
U = lambda k: np.unpackbits(z[k], axis=1)[:, :w].astype(bool)
owners = {k[4:]: U(k) for k in z.files if k.startswith("own_")}
pg = BI.prepare(U("ink"), meta["sp"], U("claimed"), raw=U("raw"), t=meta["t0"], letters=U("letters"), slashes=U("slashes"))
both = [(e["stem"][0], e["stem"][1], e["stem"][2], "top") for e in meta["ends"]] + [(e["stem"][0], e["stem"][1], e["stem"][3], "bottom") for e in meta["ends"]]
BI.measure_page(pg, both)
sp, t = pg.sp, pg.t
from scipy import ndimage

out = []
for o in cen:
    if not o["stem"]:
        continue
    x0, x1, yt, yb = o["stem"]
    end = o["end"]
    inward = 1 if end == "top" else -1
    r = BI.read_end(pg, x0, x1, yt if end == "top" else yb, end, length_px=yb - yt)
    labs = sorted({l for s in (r["L"], r["R"]) if s["state"] != "none" for l in (s.get("bands") or ())})
    bands = []
    for lab in labs:
        sl = BI._band_box(pg, lab)
        m = pg.labels[sl] == lab
        ths = m.sum(axis=0)
        ths = ths[ths > 0]
        near = ndimage.binary_dilation(pg.labels == lab, iterations=3)
        bands.append(dict(label=lab, len_sp=round(m.shape[1] / sp, 2), thick_med_t=round(float(np.median(ths)) / sp / t, 2),
                          stems=[round(x) for x in BI.band_stems(pg, lab, inward)], front_back=BI.stems_front_and_back(pg, lab, inward),
                          owners_beside={k: int((v & near).sum()) for k, v in owners.items() if (v & near).any()}))
    o2 = dict(note=o["note"], outcome=o["outcome"], end=end, page=[r["state"], r["certain"], r["possible"], r.get("why")], was=o["was"][:2],
              bands=bands, any_beam=any(b["front_back"] for b in bands))
    out.append(o2)
    flag = "" if o2["any_beam"] or not bands else "  <-- NO BAND WITH STEMS FRONT AND BACK"
    print(o2["note"], o2["outcome"], end, o2["page"], "was", o2["was"], [(b["label"], b["len_sp"], b["thick_med_t"], len(b["stems"]), b["front_back"],
                                                                         b["owners_beside"]) for b in bands], flag)
(d / ("bands_%s_%d.json" % (plate, page_i))).write_text(json.dumps(out, indent=1))
