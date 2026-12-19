import pickle, collections
R = pickle.load(open("ev6.pkl", "rb"))
WS = ("W0", "W1", "W2", "W3", "W4", "Wb", "Ws")
V106 = "glyph/4/1/8/8/10"
def v(x, w):
    a = x.get(w)
    if a is None or a == "neither": return "silent" if a is None else "other"
    if w == "Wb" and a not in x["cands"]: return "other"
    return "his" if a == x["his"] else "other"
for plate in R:
    pop, ctl = R[plate]["pop"], R[plate]["ctl"]
    P = [x for x in pop if isinstance(x["his"], int) and x["his"] in x["cands"]]
    print("==", plate, "pop", len(pop), "his-among", len(P), "control", collections.Counter(o["kind"] for o in ctl))
    for w in WS:
        c = collections.Counter(v(x, w) for x in P)
        k = collections.Counter((x["kind"][0], v(x, w)) for x in P)
        line = "  %-3s pop his %3d other %3d silent %3d | " % (w, c["his"], c["other"], c["silent"])
        for kind in ("filled", "hollow"):
            cc = [o for o in ctl if o["kind"] == kind]
            spoke = [o for o in cc if o.get(w) is not None]
            bad = [o for o in spoke if o[w] != o["step"]]
            line += "%s spoke %d contra %d; " % (kind, len(spoke), len(bad))
        print(line, dict(sorted(k.items())))
