"""ROADMAP 2.378 stage 6c: what page strokes stand in each bracket claim's rectangle (kind, share of their own ink inside), on a saved slice, with the page map the replay builds.
usage: look_strokes.py PLATE PAGE [SLICES]   (STAGED GATHER bookkeeping only; reads the master cell map, no detector, no OCR)"""
import json, os, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
os.environ.setdefault("OMR_SURYA_KEEP_ALIVE", "0")
plate, page = sys.argv[1], int(sys.argv[2])
SL = pathlib.Path(sys.argv[3] if len(sys.argv) > 3 else "/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/lane-2.378-slices-20261203")
from tools.omr.staged import cell_map as CM, gather as G, lane_report as LR, claim_order_replay as CR, header_ink as HI
from tools.omr.staged import barline_columns as BCOL, page_strokes as PST, claims as CL
pdf = LR.LIB / LR.PLATES[plate]["pdf"]
[(pws, cells)] = CM.load_prepared(pdf, [page])
local = G._system_local(pws.staves)
rec = LR.load_slices(SL / plate / ("p%d" % page))
dets = CR.detections_from_rows(rec, cells, local)
pm = PST.map_page(pws, cells, local, dets, BCOL.fit_columns(pws) or None)
print("strokes", len(pm.strokes))
for s in sorted({v[0] for v in local.values()}):
    marks = G._left_edge_marks(pws, s)
    print("system", s, "n marks", len(marks), [sorted(m.keys()) for m in marks][:1])
    for a in CL.left_edge_claims(marks, ()):
        area = a["area"]
        sh = HI.ink_shares(pm, area)
        print("  claim", [round(v) for v in area], a.get("standing"), "n_strokes_touching", len(sh))
        for i, v in sorted(sh.items(), key=lambda t: -t[1]):
            st = pm.strokes[i]
            print("     stroke", i, getattr(st, "kind", ""), "share %.2f" % v, "box", [round(float(x)) for x in st.box], "line_remnant", HI.is_line_remnant(st))
