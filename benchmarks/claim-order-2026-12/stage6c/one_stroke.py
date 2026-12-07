"""ROADMAP 2.378 stage 6c: which bracket names page stroke N, what is the stroke (kind, box, share of its ink in the bracket's rectangle and in the clef's), and a crop of it.
usage: one_stroke.py PLATE PAGE STROKE [SLICES]"""
import os
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
import numpy as np
from PIL import Image

plate, page, want = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
SL = pathlib.Path(sys.argv[4] if len(sys.argv) > 4 else "/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/lane-2.378-slices-20261203")
from tools.omr.staged import barline_columns as BCOL, bracket_ink as BI, cell_map as CM, claim_order_replay as CR, claims as CL
from tools.omr.staged import gather as G, header_ink as HI, lane_report as LR, page_strokes as PST

pdf = LR.LIB / LR.PLATES[plate]["pdf"]
[(pws, cells)] = CM.load_prepared(pdf, [page])
local = G._system_local(pws.staves)
rec = LR.load_slices(SL / plate / ("p%d" % page))
dets = CR.detections_from_rows(rec, cells, local)
pm = PST.map_page(pws, cells, local, dets, BCOL.fit_columns(pws) or None)
st = pm.strokes[want]
print("stroke", want, "kind", getattr(st, "kind", ""), "box", [round(float(v)) for v in st.box])
clefs = [list(o["value"]) for o in rec["observations"] if o.get("quantity") == "claimed_area" and (o.get("detail") or {}).get("owner") == "clef"
         and (o.get("detail") or {}).get("unit") == "area" and isinstance(o.get("value"), list) and len(o["value"]) == 4]
for c in clefs:
    sh = HI.ink_shares(pm, c).get(want)
    if sh:
        print("  in a clef rectangle", [round(v) for v in c], "share %.2f" % sh)
for s in sorted({v[0] for v in local.values()}):
    for a in CL.left_edge_claims(G._left_edge_marks(pws, s), ()):
        sh = HI.ink_shares(pm, a["area"]).get(want)
        if sh:
            print("  in a bracket rectangle", [round(v) for v in a["area"]], a["kind"], a["standing"], "share %.2f" % sh, "named:", want in BI.name_ink(pm, a["area"])["named"])
bx, by, bw, bh = (int(v) for v in st.box)
x0, y0, x1, y1 = max(0, bx - 150), max(0, by - 150), bx + bw + 250, by + bh + 150
binary = pws.page.binary
g = np.where(binary[y0:y1, x0:x1] == 0, 150, 255).astype(np.uint8)
img = np.stack([g] * 3, -1)
m, mx, my = pm.masks[want]
s = float(pm.scale)
ys, xs = np.nonzero(m)
k = int(np.ceil(1.0 / s))
for dy in range(k):
    for dx in range(k):
        px = ((mx + xs) / s).astype(int) + dx - x0
        py = ((my + ys) / s).astype(int) + dy - y0
        ok = (px >= 0) & (py >= 0) & (px < img.shape[1]) & (py < img.shape[0])
        ok[ok] &= (binary[py[ok] + y0, px[ok] + x0] == 0)
        img[py[ok], px[ok]] = (220, 30, 30)
out = ROOT / "out" / "print" / "bracket-own-ink" / ("%s_p%d_stroke%d.png" % (plate, page, want))
Image.fromarray(img).save(out)
print(out)
