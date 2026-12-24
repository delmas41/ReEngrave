"""L2631 r2 STEP 1: what a ledger line's ink is, measured on the far heads the finder AGREES on (his place), both publishers.
For every printed ledger the finder counted between the staff and the head (clear of the head), and for the line THROUGH a lone
head his place puts ON a ledger: follow the line's own thin stroke out of both sides; its thickness against the page's staff-line
thickness; how far it sticks out past the head's own left and right ink edge, as a share of the page's head width for the head's
kind; left-right evenness; its length against the other ledgers of the same ladder. usage: m1.py fs|bra TAG(run to read)"""
import json, sys, gc, os
sys.path.insert(0, "/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a09cc9245e3b9c6b2")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2
from tools.omr import preprocessing as PP
import inklib as K
L = "/private/tmp/claude-501/s/939606582134/scratchpad/l2631"
PL, TAG = sys.argv[1], sys.argv[2]
SEL = sys.argv[3] if len(sys.argv) > 3 else "agree"
PF = {"fs": {1: "f013", 3: "f013", 2: "f0259", 5: "f0259", 9: "f0259", 7: "f078", 8: "f078"}, "bra": {1: "br014", 4: "br014"}}[PL]
pf = {k: json.load(open(f"{L}/pf.{k}.json")) for k in set(PF.values())}
rows = json.load(open(f"{L}/run.{PL}.{TAG}.json"))
def lt_of(p):
    return pf[PF[p]]["pages"][str(p)]["sizes"]["staff_line"]["thickness_px"]["median"]
def chosen(r):
    f = r["f"]
    if r["lab"] != "right": return False
    if SEL == "agree": return f.get("ok") and f["q"] == r["q_his"]
    if SEL == "disagree": return f.get("ok") and f["q"] != r["q_his"]
    return True
out = []
for p in sorted(set(r["page"] for r in rows)):
    sel = [r for r in rows if r["page"] == p and chosen(r) and r["f"].get("hl") is not None]
    if not sel: continue
    d = pf[PF[p]]
    pi = PP.render_page(d["pdf"], p, d["dpi"]); gray = cv2.cvtColor(pi.rgb, cv2.COLOR_RGB2GRAY); del pi; gc.collect()
    _t, bw = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU); B = bw < 128; del gray, bw
    lt = lt_of(p)
    for r in sel:
        f = r["f"]; W = f["W"]; hl, hr = f["hl"], f["hr"]; c = (hl + hr) / 2.0
        stem = f.get("stem") or []
        lines = f.get("lines") or []
        hrows = f.get("head_rows")
        if not hrows: continue
        na, nb = sorted(hrows)
        rec = dict(page=p, where=r["where"], his=r.get("his"), kind=r["kind"], side=r["side"], chord=r.get("chord"), q_his=r["q_his"],
                   lt=lt, W=W, sp=f["sp"], hl=hl, hr=hr, ledgers=[], through=None)
        for i, y in enumerate(lines[1:], 1):
            if na - lt <= y <= nb + lt: continue          # at or in the head: not a clear ledger
            # follow from the head's middle column, out of each side; the stem's columns are stepped over
            res = {}
            for side, st, xedge in (("l", -1, hl), ("r", 1, hr)):
                x = int(round(c)); yc = y
                # step over the stem if it stands at the start
                xe, ys, ths, why = K.follow(B, int(round(yc)), x, st, lt, maxlen=int(3 * W), cross=int(2 * lt + 1))
                res[side] = (xe, ths, why)
            (xl, thl, wl), (xr, thr, wr) = res["l"], res["r"]
            ths = thl + thr
            rec["ledgers"].append(dict(i=i, y=y, end_l=xl, end_r=xr, why_l=wl, why_r=wr, th=float(np.median(ths)) if ths else None,
                                       stub_l=(hl - xl) / W, stub_r=(xr - hr) / W, len_W=(xr - xl + 1) / W))
        if not r.get("chord") and r["q_his"] % 2 == 0 and r["q_his"] > 0 and f.get("n_heads") == 1:
            y = (na + nb) / 2.0
            e = K.line_extent(B, int(round(y)), hl, hr, lt, int(2 * W))
            rec["through"] = dict(y=y, end_l=e["end_l"], end_r=e["end_r"], why_l=e["why_l"], why_r=e["why_r"],
                                  th_l=e["th_l"], th_r=e["th_r"], stub_l=(hl - e["end_l"]) / W, stub_r=(e["end_r"] - hr) / W)
        out.append(rec)
    print(p, len(out), flush=True); del B; gc.collect()
json.dump(out, open(f"{L}/r2/m1.{PL}.{SEL}.json", "w"), default=float)
