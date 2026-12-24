"""L2631 r5 STEP 2 study: does a ledger line run THROUGH the head or does the head only TOUCH it? For every line the finder read
inside or at the end of our head's rows, on his right heads, what the ink shows -- labelled by his place. usage: edge.py fs|bra TAG"""
import json, sys, os, collections, re
import numpy as np
L = "/private/tmp/claude-501/s/939606582134/scratchpad/l2631"
PL, TAG = sys.argv[1], sys.argv[2]
sys.argv = [sys.argv[0], PL]; sys.path.insert(0, f"{L}/r5")
import sc5
PFX = {"fs": "fs", "bra": "bra"}[PL]
rows = [r for r in sc5.load(f"{L}/r5/run.{PL}.{TAG}.json") if r["lab"] == "right" and "_d" in r["f"]]
ras = {}


def raster(p):
    if p not in ras:
        ras.clear(); z = np.load(f"{L}/r3/ras/{PL}.p{p}.npz"); shp = tuple(z["shape"])
        ras[p] = np.unpackbits(z["bits"])[:shp[0] * shp[1]].reshape(shp).astype(bool)
    return ras[p]


def features(r):
    f = r["f"]; d = f["_d"]; B = raster(r["page"])
    sign = d["sign"]; r0 = d["rows0"]; Y = lambda k: r0 + sign * k
    hc = list(range(int(np.floor(d["hl"])), int(np.ceil(d["hr"])) + 1))
    stem = set(d["stem"]); hc_ns = [x for x in hc if not any(abs(x - s) <= 2 for s in stem)]
    inband = set()
    for b in d["bands"]: inband.update(range(b[0], b[1] + 1))
    out = []
    qh = sc5.qh(r)
    for si, (a, c) in enumerate(d["segs"]):
        if not (a <= d["k_mid"] <= c): continue
        for bi, rb in enumerate(d["raw"]):
            if bi < 1: continue
            wb = d["bands"][bi]
            # inside the segment, or at its end (touching: within a line's thickness)
            ins = a < rb[0] and rb[1] < c
            near_a = (not ins) and wb[1] >= a - 2 and rb[0] <= a + 1
            near_c = (not ins) and wb[0] <= c + 2 and rb[1] >= c - 1
            if not (ins or near_a or near_c): continue
            ql = 2 * (bi - 1)
            lab = "through" if qh == ql else ("beyond" if qh == ql + 1 else ("inside" if qh == ql - 1 else "other"))
            # stub rows: both sides stub, within the widened band
            srows = [k for k in range(wb[0], wb[1] + 1) if d["kl"][k] == "s" and d["kr"][k] == "s"]
            ys = float(np.mean(srows)) if srows else None
            # the head's own ink rows (segment +- the band), widths per row off the band
            lo = min(a, wb[0]); hi = max(c, wb[1])
            W = {}
            for k in range(lo, hi + 1):
                if k in inband or not d["hink"][k] == "1": continue
                xs = [x for x in hc_ns if B[Y(k), x]]
                W[k] = (xs[-1] - xs[0] + 1) if xs else 0
            ks = sorted(W)
            top = min([k for k in range(lo, hi + 1) if d["hink"][k] == "1"] or [lo]); bot = max([k for k in range(lo, hi + 1) if d["hink"][k] == "1"] or [hi])
            up = [k for k in ks if k < wb[0]]; dn = [k for k in ks if k > wb[1]]
            wmax = max(W.values()) if W else 0
            kw = [k for k in ks if W[k] == wmax]
            kw_c = float(np.mean(kw)) if kw else None
            w_up_adj = W[max(up)] if up else 0; w_dn_adj = W[min(dn)] if dn else 0
            w_up_max = max([W[k] for k in up] or [0]); w_dn_max = max([W[k] for k in dn] or [0])
            out.append(dict(page=r["page"], where=r["where"], his=r["his"], kind=r["kind"], bi=bi, lab=lab, ins=ins, end="a" if near_a else ("c" if near_c else "in"),
                            n=len(d["segs"]), u=len(up), dd=len(dn), ys=ys, mid=(wb[0] + wb[1]) / 2.0, top=top, bot=bot, kw=kw_c,
                            wua=w_up_adj, wda=w_dn_adj, wum=w_up_max, wdm=w_dn_max, wmax=wmax, Wh=d["W"], lt=d["lt"], sp=d["sp"],
                            finder=f.get("q") if f.get("ok") else f.get("why"), agree=sc5.v(f, r), qh=qh, ql=ql, bw=d["bwhy"][bi]))
    return out


if __name__ == "__main__":
    allf = []
    for r in sorted(rows, key=lambda r: r["page"]):
        allf += features(r)
    json.dump(allf, open(f"{L}/r5/edge.{PL}.{TAG}.json", "w"))
    print(PL, len(allf), collections.Counter((x["lab"], x["end"]) for x in allf))
