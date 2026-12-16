"""2.582 -- the 2x2: the ink question against 2.578's classes and his bar truth.  python3 decide.py [count3]"""
import json, sys, collections, importlib
C = importlib.import_module(sys.argv[1] if len(sys.argv) > 1 else "count3")
SC = "/private/tmp/claude-501/s/939606582134/scratchpad/"
P = json.load(open("pairs.json")); R = json.load(open(SC + "l2578/trace.json"))
W = collections.defaultdict(list)
for b in R["boxes"]:
    if b["fate"] == "written": W[(b["plate"], b["page"], tuple(b["key"][:2]))].append(b)
REAL = {17: "Violin II 20 C5", 68: "Viola 49 F3", 31: "Viola 48 D3", 33: "Bassoons 48 D3", 49: "Bassoons 67 G3"}
DOUBT = {35: "Oboes 48 F5 (doubtful)"}
def xov(a, b): return min(a[2], b[2]) - max(a[0], b[0]) > 0
def decide(p, verbose=False):
    k = p["keepers"][0]; u = p["u"]
    res = C.count(p["plate"], p["page"], p["key"], [p["box"], k["box"]], u)
    if not res.get("k"): return "CANNOT", res, None
    others = [b for b in W[(p["plate"], p["page"], tuple(p["key"][:2]))] if xov(b["box"], p["box"]) or b["subj"] == k["subj"]]
    others = [b["box"] for b in others] + [k["box"]]
    # every box holds ONE head: the lobe nearest its own centre (within a space of it)
    def nearest(bx):
        c = (bx[1] + bx[3]) / 2.0
        hs = sorted(res["heads"], key=lambda h: abs(h["y"] - c))
        return hs[0] if hs and abs(hs[0]["y"] - c) <= 1.0 * u else None
    mine = nearest(p["box"])
    held = [nearest(o) for o in others]
    own = [mine] if mine is not None and all(h is not mine for h in held) else []
    return ("TWO" if own else "COPY"), res, own
out = collections.Counter(); names = collections.defaultdict(list)
for i, p in enumerate(P):
    d, res, own = decide(p)
    truth = "REAL" if i in REAL else ("DOUBT" if i in DOUBT else "COPY")
    out[(truth, d)] += 1
    nm = REAL.get(i) or DOUBT.get(i) or "%d %s %s %s" % (i, p["plate"][:3], p["reason"][:8], p["label"][:16])
    names[(truth, d)].append("%s [%s]" % (nm, ",".join(str(h["pos"]) for h in (own or []))))
for k in sorted(out): print(k, out[k])
for k in sorted(names):
    if k[0] != "COPY" or k[1] != "COPY": print(k, names[k])
