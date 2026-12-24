"""L2631 STEP 1-2 driver (read-only): run the finder on every far head of STEP 0's cases, one page image at a time.
usage: s1.py fs|bra|nov [tag]"""
import json, sys, gc, importlib, collections
sys.path.insert(0, "/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a09cc9245e3b9c6b2")
sys.path.insert(0, "/private/tmp/claude-501/s/939606582134/scratchpad/l2631/r2")
import numpy as np, cv2
from tools.omr import preprocessing as PP
import finder2 as F
L = "/private/tmp/claude-501/s/939606582134/scratchpad/l2631"
PL = sys.argv[1]; TAG = sys.argv[2] if len(sys.argv) > 2 else "v1"
PF = {"fs": {1: "f013", 3: "f013", 2: "f0259", 5: "f0259", 9: "f0259", 7: "f078", 8: "f078"}, "bra": {1: "br014", 4: "br014"},
      "nov": {4: "nov", 5: "nov"}}[PL]
pf = {k: json.load(open(f"{L}/pf.{k}.json")) for k in set(PF.values())}
rows = json.load(open(f"{L}/cases.{PL}.json"))["rows"]
def sizes(p):
    d = pf[PF[p]]; pg = d["pages"][str(p)]["sizes"]; doc = d["pages"].get("document", {})
    def get(kind):
        v = pg.get(kind) if (pg.get(kind) or {}).get("n", 0) >= 6 else doc.get(kind)
        return v
    b, h, l = get("black"), get("half"), pg.get("staff_line")
    return dict(Hb=b["height_sp"]["median"], Wb=b["width_sp"]["median"], Hh=(h or b)["height_sp"]["median"], Wh=(h or b)["width_sp"]["median"],
                lt=l["thickness_px"]["median"], half_from=("page" if (pg.get("half") or {}).get("n", 0) >= 6 else ("document" if h else "black")))
def q_of(pos, side): return -pos if side == "above" else pos - 8
out = []
import os
ONLY = [int(x) for x in os.environ.get("PAGES", "").split(",") if x]
for p in sorted(set(r["page"] for r in rows)):
    if ONLY and p not in ONLY: continue
    d = pf[PF[p]]
    pi = PP.render_page(d["pdf"], p, d["dpi"]); gray = cv2.cvtColor(pi.rgb, cv2.COLOR_RGB2GRAY); del pi; gc.collect()
    _t, bw = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU); B = bw < 128; del gray, bw
    sz0 = sizes(p)
    for r in rows:
        if r["page"] != p or not r.get("box"): continue
        st = d["pages"][str(p)]["staves"].get(f"staff/{p}/{r['sys']}/{r['staff']}")
        if not st: continue
        sz = dict(sz0, kind=("hollow" if r["type"] in ("half", "whole", "breve") else "black"))
        try:
            f = F.find(B, r["box"], st["staff_lines"], r["side"], sz, debug=bool(os.environ.get("DBG")))
        except Exception as e:
            f = dict(ok=False, why="error:" + repr(e)[:80])
        r2 = dict(r, f=f, q_ours=q_of(r["ours_pos"], r["side"]) if "ours_pos" in r else None,
                  q_his=q_of(r["his_pos"], r["side"]) if "his_pos" in r else None, kind=sz["kind"])
        out.append(r2)
    print(p, len(out), flush=True); del B; gc.collect()
json.dump(out, open(f"{L}/r2/run.{PL}.{TAG}.json", "w"), default=float)
