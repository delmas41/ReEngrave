"""ROADMAP 2.378 stage 6c step 1: how many page strokes does the page settle see under BOTH a bracket claim and a header-column claim, on the re-saved slices.
STAGED ADJUDICATE read-only (saved GATHER rows, the stroke owner's page settle). usage: count_both.py PLATE PAGE OUT.json [SLICES]"""
import json, os, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
os.environ.setdefault("OMR_SURYA_KEEP_ALIVE", "0")
from tools.omr.staged import adjudicators  # noqa
from tools.omr.staged import lane_report as LR
from tools.omr.staged.adjudicate import REGISTRY, Evidence
from tools.omr.staged.adjudicators import stroke_owner as A
from tools.omr.staged.record import Kind, Q
from tools.omr.staged.review import rerun as RR

plate, page, out = sys.argv[1], int(sys.argv[2]), pathlib.Path(sys.argv[3])
SL = pathlib.Path(sys.argv[4] if len(sys.argv) > 4 else "/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/lane-2.378-slices-20261203")
rec = LR.load_slices(SL / plate / ("p%d" % page))
rec["verdicts"] = []
log, _ = RR.rebuild_gather(rec)
del rec
spec = REGISTRY[Q.STROKE_OWNER]
cells = sorted({s.at(Kind.CELL) for s in log.subjects(Kind.GLYPH) if s.page == page and s.at(Kind.CELL) is not None}, key=lambda s: s.to_key())
A.clear_page_memo()
led = A._page_ledger(Evidence(log, cells[0], spec), cells[0])
res = {"plate": plate, "page": page, "strokes": {}}
for o, w in sorted(led["owned"].items()):
    cs = list(w.candidates)
    res["strokes"][str(o)] = dict(state=w.state, family=w.family, owners=list(w.owners), by=w.by,
                                  claimants=sorted({str(c.get("claimant")) for c in cs}))
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(res, indent=0, default=str))
both = [k for k, v in res["strokes"].items() if "bracket" in v["claimants"] and "column" in v["claimants"]]
br = [k for k, v in res["strokes"].items() if "bracket" in v["claimants"]]
print(plate, page, "strokes", len(res["strokes"]), "bracket", len(br), "both bracket+column", len(both))
st = {}
for k in both:
    v = res["strokes"][k]
    key = (v["state"], v["family"], tuple(v["owners"]))
    st[key] = st.get(key, 0) + 1
for k, n in sorted(st.items(), key=lambda x: -x[1]):
    print("  ", n, k)
