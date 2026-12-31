"""ROADMAP 2.754 controls: REAL page pixels of five far heads on Litolff imslp575951 (full size), cut from the 600 dpi page render, with the
rows the 2026-12-30 gather held for them (boxes, classes, staff lines at the head's bar, the page's half-note height). Run from the repo root:
`python3 tools/omr/tests/fixtures/white_inside_2754/make_fixture.py EXTRACTS_DIR` (the 2.753 probe's `x.<set>.pkl` record extracts and its
`base.py` harness, scratch files; kept only to say how the fixture was made)."""
import json
import os
import pickle
import sys

import numpy as np

S = sys.argv[1].rstrip("/") + "/"
sys.path[:0] = [os.getcwd(), S + "probeEK", S + "probeEI"]
ns = {"__name__": "b"}
exec(open(S + "probeEK/base.py").read().replace("lg.derive_note_first_step=_spy", ""), ns)
OUT = os.path.dirname(os.path.abspath(__file__))
CASES = {"violin_224": ("lit69", 7, "glyph/7/0/6/18/1"), "horn_169": ("lit45", 5, "glyph/5/1/4/11/4"),
         "flute_169_black": ("lit45", 5, "glyph/5/1/0/11/1"), "viola_295_two_black": ("lit69", 9, "glyph/9/1/9/7/2"), "flute_245_black": ("lit69", 7, "glyph/7/1/0/17/0")}
FH = ns["FH"]
doc, crops = {}, {}
for name, (st, pg, sub) in CASES.items():
    D = ns["load"](st)
    pub = ns["SETS"][st][0]
    gray, ctx, jobs, heads = ns["build"](D, pub, pg)
    h = [j for j in jobs if j["subject"] == sub][0]
    ph = [o["detail"]["page_head_height_sp"] for o in D.raw["obs"] if o["quantity"] == "far_head_ledger_position"
          and o["subject"].startswith("glyph/%d/" % pg) and o["detail"].get("page_head_height_sp")]
    ctx.hollow_height_sp = ph[0]
    sp = (h["global_lines"][-1] - h["global_lines"][0]) / 4.0
    b, lines = h["box"], h["global_lines"]
    x0, x1 = int(b[0] - 12 * sp), int(b[2] + 12 * sp)
    y0, y1 = int(min(b[1], lines[0]) - 4 * sp), int(max(b[3], lines[-1]) + 4 * sp)
    near = lambda bb: bb[2] > x0 and bb[0] < x1 and bb[3] > y0 and bb[1] < y1
    mv = lambda bb: [bb[0] - x0, bb[1] - y0, bb[2] - x0, bb[3] - y0]
    st_key = "staff/" + "/".join(sub.split("/")[1:4])
    crops[name] = gray[y0:y1, x0:x1]
    doc[name] = dict(subject=sub, cls=h["cls"], box=mv(b), global_lines=[v - y0 for v in lines], staff=st_key,
                     staff_lines=[v - y0 for v in D.sl[st_key]], hollow_height_sp=ph[0], shape=ctx.shape,
                     shape_source=ctx.shape_source,
                     boxes=[[o["subject"], o["value"][0], mv(o["detail"]["bbox_page_px"])] for o in D.gb[pg]
                            if o["detail"].get("bbox_page_px") and near(o["detail"]["bbox_page_px"])])
json.dump(doc, open(OUT + "/cases.json", "w"), indent=1, default=float)
np.savez_compressed(OUT + "/crops.npz", **crops)
