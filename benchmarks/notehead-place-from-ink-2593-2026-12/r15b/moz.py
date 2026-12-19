"""Step 5: the witnesses on Mozart 40 (Baerenreiter) pp 0, 6, 7 from the saved gathered record (r3/moz, flag off: the place is the
plain read); each witness picks among (step-1, step, step+1); count how often it contradicts the plainly read step."""
import sys, collections, pickle, numpy as np
sys.path.insert(0, "../r15"); sys.path.insert(0, ".")
sys.path.insert(0, "/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-aea7238d9621edd56")
import wit as W, nw, wx
from wit import O
from tools.omr.staged.judged import iter_array
REC = "/private/tmp/claude-501/s/939606582134/scratchpad/r3/moz/mozart.gather.gathered.record.json"
D = dict(box={}, lines={}, pos={})
for o in iter_array(REC, "observations"):
    s = o.get("subject") or ""; q = o["quantity"]
    if q == "glyph_box" and str(o["value"][0]).startswith("notehead"):
        bb = (o.get("detail") or {}).get("bbox_page_px")
        if bb: D["box"][s] = (o["value"][0], bb)
    elif q == "staff_lines": D["lines"][s] = o["value"]
    elif q == "notehead_staff_position": D["pos"][s] = (o["value"], o.get("detail") or {})
sps = [np.mean(np.diff(v)) for v in D["lines"].values() if len(v) == 5]
O.SP["mozart"] = float(np.median(sps)); O.TH["mozart"] = max(2, int(round(0.2 * O.SP["mozart"])))
for p in (0, 6, 7): O._ink[("mozart", p)] = np.load("bin_mozart_%d.npy" % p) < 128
print("sp", O.SP["mozart"], "th", O.TH["mozart"], "heads", len(D["pos"]))
heads, step = {}, {}
for s, (v, d) in D["pos"].items():
    if s not in D["box"]: continue
    try: st = int(round(float(v)))
    except Exception: continue
    pass
    h = W.head_ink("mozart", D, s)
    if h is None: continue
    heads[s] = h; step[s] = st
print("measured", len(heads))
T = collections.defaultdict(list)
for s, st in step.items():
    h = heads[s]; T[(h["p"], h["fill"] < 0.8, st % 2)].append(W.patch("mozart", h, W.yof(h["L"], st)))
Ts = {k: (np.sum(v, axis=0), len(v)) for k, v in T.items()}
def W3(s, h, cands, own):
    sc = {}
    for c in cands:
        k = (h["p"], h["fill"] < 0.8, c % 2)
        if k not in Ts: return None
        ts, n = Ts[k]
        if c % 2 == own % 2: ts = ts - W.patch("mozart", h, W.yof(h["L"], own)); n -= 1
        sc[c] = W.corr(W.patch("mozart", h, W.yof(h["L"], c)), ts / max(1, n))
    o = sorted(sc.items(), key=lambda z: -z[1])
    return o[0][0] if o[0][1] - o[1][1] >= 0.05 else None
res = []
for s, st in step.items():
    h = heads[s]; c3 = [st - 1, st, st + 1]; r = dict(s=s, st=st, fill=h["fill"])
    if st % 2 == 0:
        v = W.W2("mozart", h, st); r["W2"] = None if v is None else (st if v == "on" else "x")
    else:
        va, vb = W.W2("mozart", h, st - 1), W.W2("mozart", h, st + 1)
        r["W2"] = "x" if (va not in (None, "below")) or (vb not in (None, "above")) else (st if (va or vb) else None)
    r["W3"] = W3(s, h, c3, st)
    pk = [wx.Wx_choose("mozart", h, [st, o]) for o in (st - 1, st + 1)]
    bad = [p for p in pk if p is not None and p != st]; r["Wx"] = bad[0] if bad else (st if st in pk else None)
    res.append(r)
for w in ("W2", "W3", "Wx"):
    sp_ = [r for r in res if r[w] is not None]; bad = [r for r in sp_ if r[w] != r["st"]]
    print(w, "spoke", len(sp_), "contradicts", len(bad))
both = [r for r in res if r["W3"] is not None and r["W3"] != r["st"] and r["W2"] not in (None, r["st"])]
print("W2 and W3 both against the plain read:", len(both), [r["s"] for r in both])
pickle.dump(dict(res=res, heads=heads), open("moz_wit.pkl", "wb"))
