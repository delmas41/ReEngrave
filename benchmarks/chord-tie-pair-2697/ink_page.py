"""lane 2.697, the [6.8] line-1 count FROM INK CLAIMS: `claim_readout ink` (tools.omr.staged.claim_readout.run_ink, the one ink number) on ONE page,
then -- on that command's own page ledger canvas, nothing built here -- what stands on the ink of every traced curve of the page (`Q.PAGE_ARC` rows
with their traced `points`): walked along the curve's own trace, is the dark ink there claimed ONCE as an arc, claimed as an arc and something else,
claimed by another kind only, or by nobody.
usage: ink_page.py REC PAGE OUT.json     (REC: a .record.json / saved gather under 5 GB, or its slice directory)"""
import sys, json, os, time, resource, collections
ROOT = os.environ.get("LANE_ROOT", "/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-ae2cfa10eb66d0e71")
sys.path.insert(0, ROOT)
import numpy as np
from tools.omr.staged import claim_readout as CR
rec, page, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
t = time.time(); text = []
rep = CR.run_ink(rec, [page], keep_canvas=True, log=lambda *a: text.append(" ".join(str(x) for x in a)))
cv = rep["canvases"][page]
rows = CR.read_rows(CR.resolve_source(rec), [page])
arc = (cv.fam_eff & CR.FINE_BIT["arc"]) != 0
st, ink = cv.state, cv.ink
H, W = ink.shape
res = {}
for o in rows["observations"]:
    if o.get("quantity") != "page_arc" or o.get("subject") != "page/%d" % page:
        continue
    d = o.get("detail") or {}
    pts = d.get("points")
    if not pts or len(pts) < 2:
        continue
    sp = float(d.get("space_page_px") or 30.0)
    h = int(max(3, round(float(d.get("thickness_spaces") or 0.3) * sp / 2.0) + 2))
    c = collections.Counter(); states = collections.Counter()
    for (x0, y0), (x1, y1) in zip(pts[:-1], pts[1:]):
        n = max(1, int(abs(x1 - x0) // 2))
        for k in range(n):
            x = int(round(x0 + (x1 - x0) * k / n)); y = int(round(y0 + (y1 - y0) * k / n))
            if not (0 <= x < W): continue
            ya, yb = max(0, y - h), min(H, y + h + 1)
            dk = ink[ya:yb, x]
            if not dk.any(): c["no_ink"] += 1; continue
            a_ = arc[ya:yb, x] & dk; s_ = st[ya:yb, x]
            if (a_ & (s_ == CR.ST_ONE)).any(): c["arc_once"] += 1
            elif a_.any():
                c["arc_and_another"] += 1; states[CR.ST_NAMES[int(s_[a_][0])]] += 1
            elif (dk & (s_ == CR.ST_ONE)).any() or (dk & np.isin(s_, (CR.ST_TWIN, CR.ST_TWIN_VIEWS, CR.ST_TWO_OPEN, CR.ST_TWO_VIEWS, CR.ST_PAGE_NOT_CONSULTED))).any(): c["another_kind_only"] += 1
            else:
                c["no_owner"] += 1; states[CR.ST_NAMES[int(s_[dk][0])]] += 1
    res[o["id"]] = dict(c, n=sum(c.values()), states=dict(states), bbox=d.get("bbox_page_px"))
peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // (1 << 20)
json.dump({"rec": rec, "page": page, "shape": [H, W], "curves": res, "ink_number": rep["per_page"][str(page)] if str(page) in rep["per_page"] else rep["per_page"][page],
           "text": text, "seconds": round(time.time() - t, 1), "peak_mb": peak}, open(out, "w"), default=str)
once = sum(1 for v in res.values() if v["n"] and v.get("arc_once", 0) >= 0.8 * v["n"])
print("ink", os.path.basename(out), "curves", len(res), "claimed once as an arc (>= 0.8 of the trace)", once, "seconds", round(time.time() - t, 1), "peak MB", peak, flush=True)
