"""ROADMAP 2.378 stage 6c: crops of real bracket / brace cases under out/print/bracket-own-ink/ (STAGED GATHER bookkeeping on a saved slice and the master cell map; no detector, no OCR).
usage: crops.py PLATE PAGE [MAX]
Colours: ORANGE frame = the rectangle the left-edge reader drew around the mark (where it looked); BLUE ink = the page strokes the bracket NAMES as its own ink (stage 6c);
GREEN ink = the strokes of the clef the saved page holds beside it (the clef's own rectangle, `header_ink.own_strokes`); RED ink = a page stroke the header column's rectangle held under the
SAVED rules that the bracket now names (column -> bracket, the stage-6c change on this page); grey = everything else. Nothing of ours is written on the page."""
import json
import os
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
import numpy as np
from PIL import Image

plate, page = sys.argv[1], int(sys.argv[2])
cap = int(sys.argv[3]) if len(sys.argv) > 3 else 2
SL = pathlib.Path(os.environ.get("S6C_SLICES", "/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/lane-2.378-slices-20261203"))
OUT = ROOT / "out" / "print" / "bracket-own-ink"
OUT.mkdir(parents=True, exist_ok=True)
from tools.omr.staged import barline_columns as BCOL, bracket_ink as BI, cell_map as CM, claim_order_replay as CR, claims as CL
from tools.omr.staged import gather as G, header_ink as HI, lane_report as LR, page_strokes as PST

pdf = LR.LIB / LR.PLATES[plate]["pdf"]
[(pws, cells)] = CM.load_prepared(pdf, [page])
local = G._system_local(pws.staves)
rec = LR.load_slices(SL / plate / ("p%d" % page))
dets = CR.detections_from_rows(rec, cells, local)
pm = PST.map_page(pws, cells, local, dets, BCOL.fit_columns(pws) or None)
binary = pws.page.binary
clef_rects = [list(o["value"]) for o in rec["observations"] if o.get("quantity") == "claimed_area" and (o.get("detail") or {}).get("owner") == "clef"
              and (o.get("detail") or {}).get("standing") == "READ" and (o.get("detail") or {}).get("unit") == "area" and isinstance(o.get("value"), list) and len(o["value"]) == 4]
col_rects = [list(o["value"]) for o in rec["observations"] if o.get("quantity") == "claimed_area" and (o.get("detail") or {}).get("owner") == "leading_column"
             and (o.get("detail") or {}).get("unit") == "area" and isinstance(o.get("value"), list) and len(o["value"]) == 4]
clef_strokes = set()
for c in clef_rects:
    clef_strokes |= set(HI.own_strokes(pm, c, "clef")["named"])
col_strokes = set()
for c in col_rects:
    col_strokes |= {i for i, sh in HI.ink_shares(pm, c).items() if sh >= 0.5}


def paint(img, i, rgb, x0, y0):
    m, mx, my = pm.masks[i]
    s = float(pm.scale)
    ys, xs = np.nonzero(m)
    k = int(np.ceil(1.0 / s))                    # a reduced-frame pixel covers k x k page pixels: fill the block, only where the page itself holds ink
    for dy in range(k):
        for dx in range(k):
            px = ((mx + xs) / s).astype(int) + dx - x0
            py = ((my + ys) / s).astype(int) + dy - y0
            ok = (px >= 0) & (py >= 0) & (px < img.shape[1]) & (py < img.shape[0])
            ok[ok] &= (binary[py[ok] + y0, px[ok] + x0] == 0)
            img[py[ok], px[ok]] = rgb


n = 0
held = {}
for s in sorted({v[0] for v in local.values()}):
    for a in CL.left_edge_claims(G._left_edge_marks(pws, s), ()):
        if a["standing"] != "READ" or a["kind"] not in BI.NAMED_KINDS:
            continue
        area = [float(v) for v in a["area"]]
        got = BI.name_ink(pm, area, held)
        for i in got["named"]:
            held[i] = "bracket"
        x0, y0 = int(max(0, area[0] - 60)), int(max(0, area[1] - 40))
        x1, y1 = int(min(binary.shape[1], area[2] + 520)), int(min(binary.shape[0], area[3] + 40))
        if y1 - y0 > 1500:                       # a tall system: the top 1500 px show the head of the mark and the first clef
            y1 = y0 + 1500
        gray = np.where(binary[y0:y1, x0:x1] == 0, 150, 255).astype(np.uint8)
        img = np.stack([gray] * 3, -1)
        for i in got["named"]:
            c = (230, 120, 20) if False else (20, 90, 220)
            if i in col_strokes:
                c = (220, 30, 30)
            paint(img, i, c, x0, y0)
        for i in sorted(clef_strokes):
            bx, by, bw, bh = pm.strokes[i].box
            if bx + bw >= x0 and bx <= x1 and by + bh >= y0 and by <= y1:
                paint(img, i, (30, 160, 60), x0, y0)
        ax0, ay0, ax1, ay1 = (int(round(v)) for v in (area[0] - x0, area[1] - y0, area[2] - x0, min(area[3], y1) - y0))
        for t in (0, 1):
            img[max(0, ay0 - t):max(0, ay0 - t) + 1, max(0, ax0):ax1] = (255, 140, 0)
            img[min(img.shape[0] - 1, ay1 + t), max(0, ax0):ax1] = (255, 140, 0)
            img[max(0, ay0):ay1, max(0, ax0 - t)] = (255, 140, 0)
            img[max(0, ay0):ay1, min(img.shape[1] - 1, ax1 + t)] = (255, 140, 0)
        name = "%s_p%d_system%d_%s_%d.png" % (plate, page, s, a["kind"], n)
        Image.fromarray(img).save(OUT / name)
        print(name, "named", len(got["named"]), "of which the column's under the saved rules", sorted(set(got["named"]) & col_strokes)[:12], "held_by", got["held_by"][:3])
        n += 1
        if n >= cap:
            sys.exit(0)
