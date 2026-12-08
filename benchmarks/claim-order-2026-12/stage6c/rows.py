"""ROADMAP 2.378 stage 6c: the bracket rows the early step files on a saved page (rectangle rows and companions), flag ON, on a log rebuilt from the saved slice.
usage: rows.py PLATE PAGE [SLICES]"""
import os
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
os.environ["OMR_BRACKET_OWN_INK"] = "1"
plate, page = sys.argv[1], int(sys.argv[2])
SL = pathlib.Path(sys.argv[3] if len(sys.argv) > 3 else "/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/lane-2.378-slices-20261203")
from tools.omr.staged import barline_columns as BCOL, bracket_ink as BI, cell_map as CM, claim_order_replay as CR
from tools.omr.staged import gather as G, lane_report as LR, page_strokes as PST
from tools.omr.staged.record import Q
from tools.omr.staged.review import rerun as RR

pdf = LR.LIB / LR.PLATES[plate]["pdf"]
[(pws, cells)] = CM.load_prepared(pdf, [page])
local = G._system_local(pws.staves)
rec = LR.load_slices(SL / plate / ("p%d" % page))
dets = CR.detections_from_rows(rec, cells, local)
pm = PST.map_page(pws, cells, local, dets, BCOL.fit_columns(pws) or None)
rec["verdicts"] = []
log, _ = RR.rebuild_gather({"observations": [o for o in rec["observations"] if not ((o.get("detail") or {}).get("owner") == "bracket" and o.get("quantity") == "claimed_area")],
                            "abstentions": rec["abstentions"], "verdicts": []})
BI.gather_bracket_claim(log, pws, cells, local, dets, page_map=pm)
for r in log.rows(Q.CLAIMED_AREA, __import__("tools.omr.staged.record", fromlist=["R"]).page(page), scope=__import__("tools.omr.staged.record", fromlist=["Scope"]).Scope.SELF_AND_DESCENDANTS):
    d = r.detail or {}
    if d.get("owner") != "bracket":
        continue
    print(r.id, d.get("source"), d.get("unit"), d.get("standing"), "kind", d.get("kind"), "value", (r.value if d.get("unit") == "area" else "n=%d" % len(r.value)), "replaces", d.get("replaces"),
          "line_right", d.get("line_right"), "right_of_line", d.get("right_of_line"))

if len(sys.argv) > 4:
    from tools.omr.staged import adjudicators  # noqa
    from tools.omr.staged.adjudicate import REGISTRY, Evidence
    from tools.omr.staged.adjudicators import stroke_owner as A
    from tools.omr.staged.record import Kind
    log.freeze()
    spec = REGISTRY[Q.STROKE_OWNER]
    cl = sorted({s.at(Kind.CELL) for s in log.subjects(Kind.GLYPH) if s.page == page and s.at(Kind.CELL) is not None}, key=lambda s: s.to_key())
    A.clear_page_memo()
    led = A._page_ledger(Evidence(log, cl[0], spec), cl[0])
    for o in sys.argv[4].split(","):
        w = led["owned"].get(int(o))
        print("page stroke", o, None if w is None else (w.state, w.family, w.owners, [(c.get("claimant"), c.get("key"), c.get("how")) for c in w.candidates]))
