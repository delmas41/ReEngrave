import pickle, sys, collections, itertools
sys.path.insert(0, "."); import wx
R = pickle.load(open("ev3.pkl", "rb"))
V106 = "glyph/4/1/8/8/10"
OUT = ("W0", "W2", "Wx"); 
for plate in R:
    M = pickle.load(open("m_%s.pkl" % plate, "rb")); H = M["heads"]
    for o in R[plate]["ctl"]:
        st = o["step"]; picks = [wx.Wx_choose(plate, H[o["s"]], [st, x]) for x in (st - 1, st + 1)]
        bad = [p for p in picks if p is not None and p != st]
        o["Wx"] = bad[0] if bad else (st if any(p == st for p in picks) else None)
def ok(v): return v is not None and v != "neither" and v != "x"
RULES = {
 "W2+W3": lambda x: x["W3"] if ok(x["W2"]) and x["W2"] == x["W3"] else None,
 "W0+W3": lambda x: x["W3"] if ok(x["W0"]) and x["W0"] == x["W3"] else None,
 "Wx+W3": lambda x: x["W3"] if ok(x["Wx"]) and x["Wx"] == x["W3"] else None,
 "W0+Wx": lambda x: x["Wx"] if ok(x["W0"]) and x["W0"] == x["Wx"] else None,
 "outline(any of W0,W2,Wx, none against)+W3": lambda x: (x["W3"] if ok(x["W3"]) and any(ok(x[w]) and x[w] == x["W3"] for w in OUT)
                                                    and not any(ok(x[w]) and x[w] != x["W3"] for w in OUT) else None),
 "W1+W3": lambda x: x["W3"] if ok(x["W1"]) and x["W1"] == x["W3"] else None,
}
for plate in R:
    pop, ctl = R[plate]["pop"], R[plate]["ctl"]
    print("==", plate)
    for name, f in RULES.items():
        P = [x for x in pop if isinstance(x["his"], int) and x["his"] in x["cands"]]
        sp = [x for x in P if f(x) is not None]; his = sum(f(x) == x["his"] for x in sp)
        mv = [x for x in sp if f(x) != x["w"]]
        wr = [x["s"] for x in mv if f(x) == x["his"]]; rw = [x["s"] for x in mv if x["w"] == x["his"]]; ww = [x["s"] for x in mv if x["w"] != x["his"] and f(x) != x["his"]]
        cbad = [o for o in ctl if f(o) is not None and ok(f(o)) and f(o) != o["step"]]
        print("  %-42s speaks %3d his %3d | moves %d: wrong->right %d right->wrong %d %s | control %d heads: both against %d %s" % (
            name, len(sp), his, len(mv), len(wr), len(rw), rw, len(ctl), len(cbad), collections.Counter(o["kind"] for o in cbad)))
        if wr: print("      w->r", wr, "(V106 among)" if V106 in wr else "")
pickle.dump(R, open("ev4.pkl", "wb"))
