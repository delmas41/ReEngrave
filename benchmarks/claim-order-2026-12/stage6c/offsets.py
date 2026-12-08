"""ROADMAP 2.378 stage 6c: where do the strokes a bracket names stand against the staves' start? For each named stroke: its centre x minus the system's median staff start, in staff spaces.
Measured on the saved pages (no detector, no OCR). usage: offsets.py PLATE PAGE [SLICES]"""
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
plate, page = sys.argv[1], int(sys.argv[2])
SL = pathlib.Path(sys.argv[3] if len(sys.argv) > 3 else "/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/lane-2.378-slices-20261203")
from tools.omr.staged import barline_columns as BCOL, bracket_ink as BI, cell_map as CM, claim_order_replay as CR, claims as CL
from tools.omr.staged import gather as G, lane_report as LR, page_strokes as PST

pdf = LR.LIB / LR.PLATES[plate]["pdf"]
[(pws, cells)] = CM.load_prepared(pdf, [page])
local = G._system_local(pws.staves)
rec = LR.load_slices(SL / plate / ("p%d" % page))
dets = CR.detections_from_rows(rec, cells, local)
pm = PST.map_page(pws, cells, local, dets, BCOL.fit_columns(pws) or None)
for s in sorted({v[0] for v in local.values()}):
    xs = sorted(float(st.x_start) for st in pws.staves if local.get(st.staff_index, (None,))[0] == s and getattr(st, "x_start", None) is not None)
    sps = sorted(float(G._spacing(st)) for st in pws.staves if local.get(st.staff_index, (None,))[0] == s and G._spacing(st))
    if not xs or not sps:
        continue
    x0, sp = xs[len(xs) // 2], sps[len(sps) // 2]
    held = {}
    for a in CL.left_edge_claims(G._left_edge_marks(pws, s), ()):
        if a["standing"] != "READ" or a["kind"] not in BI.NAMED_KINDS:
            continue
        got = BI.name_ink(pm, a["area"], held)
        for i in got["named"]:
            held[i] = "b"
        offs = []
        for i in got["named"]:
            bx, by, bw, bh = (float(v) for v in pm.strokes[i].box)
            offs.append(((bx + bw / 2.0 - x0) / sp, (bx - x0) / sp, i, getattr(pm.strokes[i], "kind", ""), int(bw), int(bh)))
        offs.sort(reverse=True)
        print("system", s, a["kind"], "staff start x %.0f (staff starts %.0f..%.0f) space %.1f rect right edge %+.2f sp" % (x0, xs[0], xs[-1], sp, (a["area"][2] - x0) / sp),
              "named", len(offs), "| the 3 stands most to the right (centre, left edge, stroke, kind, w, h):", [(round(c, 2), round(l, 2), i, k, w, h) for c, l, i, k, w, h in offs[:3]])
