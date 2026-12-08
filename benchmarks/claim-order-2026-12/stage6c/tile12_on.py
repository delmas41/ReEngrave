"""ROADMAP 2.378 stage 6c: Sean's Brahms too-narrow tile 12 (`glyph/22/1/3/0/18`, "part of a staff bracket", box page px [662.4, 4925.6, 680.6, 4939.3]) on the real page pixels.
Which page strokes lie under the box, which bracket claim (switch ON) holds them, and is the box on strokes the bracket NAMES. Reads the saved p22 slice (cut from the 20261202-night record) and the master cell map; no gather.
usage: tile12_on.py [SLICE_DIR]   writes a crop under out/print/bracket-own-ink/"""
import os
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
import numpy as np
from PIL import Image

os.environ["OMR_BRACKET_OWN_INK"] = "1"
SLICE = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/lane-2.369-r3-slices/brahms/p22")
BOX = [662.413, 4925.563, 680.566, 4939.334]
from tools.omr.staged import barline_columns as BCOL, bracket_ink as BI, cell_map as CM, claim_order_replay as CR, claims as CL
from tools.omr.staged import gather as G, header_ink as HI, lane_report as LR, page_strokes as PST

pdf = LR.LIB / LR.PLATES["brahms"]["pdf"]
[(pws, cells)] = CM.load_prepared(pdf, [22])
local = G._system_local(pws.staves)
rec = LR.load_slices(SLICE)
dets = CR.detections_from_rows(rec, cells, local)
pm = PST.map_page(pws, cells, local, dets, BCOL.fit_columns(pws) or None)
under = HI.ink_shares(pm, BOX)
print("page strokes under the box (share of THEIR ink inside the box):", {i: round(v, 2) for i, v in sorted(under.items(), key=lambda t: -t[1])})
print("their kinds / boxes:", {i: (getattr(pm.strokes[i], "kind", ""), [round(float(x)) for x in pm.strokes[i].box]) for i in under})
named_by = {}
for s in sorted({v[0] for v in local.values()}):
    held = {}
    for a in CL.left_edge_claims(G._left_edge_marks(pws, s), ()):
        got = BI.name_ink(pm, a["area"], held if a["standing"] == "READ" and a["kind"] in BI.NAMED_KINDS else {})
        inside_rect = a["area"][0] <= BOX[0] and BOX[2] <= a["area"][2] and a["area"][1] <= BOX[1] and BOX[3] <= a["area"][3]
        if inside_rect:
            print("  the box lies inside the left-edge mark", [round(v) for v in a["area"]], a["kind"], a["standing"], "| strokes it names:", len(got["named"]))
        if a["standing"] == "READ" and a["kind"] in BI.NAMED_KINDS:
            for i in got["named"]:
                held[i] = "bracket"
                named_by[i] = [round(v) for v in a["area"]]
print("strokes under the box that a READ bracket / brace names:", {i: named_by[i] for i in under if i in named_by})
print("strokes under the box named by no bracket:", sorted(i for i in under if i not in named_by))
x0, y0, x1, y1 = int(BOX[0] - 200), int(BOX[1] - 200), int(BOX[2] + 300), int(BOX[3] + 200)
binary = pws.page.binary
g = np.where(binary[y0:y1, x0:x1] == 0, 150, 255).astype(np.uint8)
img = np.stack([g] * 3, -1)
s = float(pm.scale)
for i in under:
    m, mx, my = pm.masks[i]
    ys, xs = np.nonzero(m)
    k = int(np.ceil(1.0 / s))
    for dy in range(k):
        for dx in range(k):
            px = ((mx + xs) / s).astype(int) + dx - x0
            py = ((my + ys) / s).astype(int) + dy - y0
            ok = (px >= 0) & (py >= 0) & (px < img.shape[1]) & (py < img.shape[0])
            ok[ok] &= (binary[py[ok] + y0, px[ok] + x0] == 0)
            img[py[ok], px[ok]] = (20, 90, 220) if i in named_by else (220, 30, 30)
bx0, by0, bx1, by1 = (int(round(v)) for v in (BOX[0] - x0, BOX[1] - y0, BOX[2] - x0, BOX[3] - y0))
for t in (0, 1):
    img[by0 - t, bx0:bx1 + 1] = (255, 140, 0)
    img[by1 + t, bx0:bx1 + 1] = (255, 140, 0)
    img[by0:by1 + 1, bx0 - t] = (255, 140, 0)
    img[by0:by1 + 1, bx1 + t] = (255, 140, 0)
out = ROOT / "out" / "print" / "bracket-own-ink" / "brahms_p22_tile12_on.png"
Image.fromarray(img).save(out)
print(out)
