"""Dev (ROADMAP 2.423): every stem end of a dumped page (`dump_2423.py`) read with `OMR_BEAM_JOINS_STEMS` off and on (the page's notehead boxes from
the dump's record, as `gather_beam_ink` fills them); list the ends whose reading moves (and, with
--notes, only the tip ends the page's notes read: the census rows). Prints one line per moved end; writes `whatif_<plate>_<page>.json`.

usage: python3 whatif_2423.py DUMP_DIR PLATE PAGE [--notes]
"""
import json
import os
import pathlib
import re
import sys

import numpy as np

from tools.omr.staged import beam_ink as BI

d, plate, page_i = pathlib.Path(sys.argv[1]), sys.argv[2], int(sys.argv[3])
notes_only = "--notes" in sys.argv
meta = json.load(open(d / ("page_%s_%d.json" % (plate, page_i))))
z = np.load(d / ("page_%s_%d.npz" % (plate, page_i)))
h, w = z["shape"]
U = lambda k: np.unpackbits(z[k], axis=1)[:, :w].astype(bool)


def key(s):
    if s.startswith("glyph/"):
        return s
    v = dict(re.findall(r"(page|system|staff|cell|glyph)=(\d+)", s))
    return "glyph/%s/%s/%s/%s/%s" % (v["page"], v["system"], v["staff"], v["cell"], v["glyph"])


def page():
    pg = BI.prepare(U("ink"), meta["sp"], U("claimed"), raw=U("raw"), t=meta["t0"], letters=U("letters"), slashes=U("slashes"))
    pg.t, pg.p = meta["t"], meta["p"]
    pg.head_boxes = HEAD_BOXES          # as gather_beam_ink fills it with the rule on (`beam_ink.head_boxes`)
    return pg


_rec = json.load(open(d / ("rec_%s_%d.json" % (plate, page_i))))
_rec = _rec.get("record", _rec)
HEAD_BOXES = [o["detail"]["bbox_page_px"] for o in _rec["observations"] if o["quantity"] == "glyph_box"
              and (o["detail"] or {}).get("category") == "notehead" and (o["detail"] or {}).get("bbox_page_px")]
del _rec
tips = None
if notes_only:
    cen = json.load(open(d / ("census_all_%s_%d.json" % (plate, page_i))))
    tips = {(tuple(round(v, 2) for v in o["stem"]), o["end"]): o["note"] for o in cen if o["stem"]}
res = {}
for arm in ("0", "1"):
    os.environ[BI.JOINS_ENV] = arm
    pg = page()
    for e in meta["ends"]:
        x0, x1, yt, yb = e["stem"]
        for end, y in (("top", yt), ("bottom", yb)):
            k = (tuple(round(v, 2) for v in e["stem"]), end)
            if tips is not None and k not in tips:
                continue
            r = BI._compact(BI.read_end(pg, x0, x1, y, end, length_px=yb - yt))
            res.setdefault(k, {})["subject"] = key(e["subject"])
            res[k][arm] = r
os.environ.pop(BI.JOINS_ENV, None)
moved = []
for k, v in res.items():
    a, b = v["0"], v["1"]
    if (a["state"], a["certain"], a["possible"]) != (b["state"], b["certain"], b["possible"]):
        moved.append(dict(subject=v["subject"], note=(tips or {}).get(k), stem=list(k[0]), end=k[1], off=a, on=b))
for m in moved:
    print(m["note"] or m["subject"], m["end"], "OFF", m["off"]["state"], m["off"]["certain"], m["off"]["possible"], m["off"]["why"], "-> ON",
          m["on"]["state"], m["on"]["certain"], m["on"]["possible"], m["on"]["why"], "tip", m["on"]["tip_y"])
print(len(moved), "of", len(res), "ends moved")
(d / ("whatif_%s_%d%s%s.json" % (plate, page_i, "_notes" if notes_only else ""  , ""))).write_text(json.dumps(moved, indent=1))
