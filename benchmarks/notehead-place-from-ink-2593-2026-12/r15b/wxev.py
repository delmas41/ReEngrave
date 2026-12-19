import pickle, sys, collections
sys.path.insert(0, "."); import wx
R = pickle.load(open("ev5.pkl", "rb"))
for plate in R:
    M = pickle.load(open("m_%s.pkl" % plate, "rb")); H, C = M["heads"], M["ctrl"]
    cc = collections.Counter()
    for s, c in C.items():
        h = H[s]; st = c["step"]; hol = "hollow" if h["fill"] < 0.8 else "filled"
        for other in (st - 1, st + 1):
            r = wx.Wx_choose(plate, h, [st, other])
            cc[(hol, "silent" if r is None else "right" if r == st else "CONTRA")] += 1
    print(plate, "control pairs", dict(sorted(cc.items())))
    pop = R[plate]["pop"]; pc = collections.Counter()
    for x in pop:
        x["Wx"] = wx.Wx_choose(plate, H[x["s"]], x["cands"]) if len(x["cands"]) == 2 else None
        if isinstance(x["his"], int) and x["his"] in x["cands"]:
            pc[(x["kind"][0], "silent" if x["Wx"] is None else "his" if x["Wx"] == x["his"] else "other")] += 1
    print(plate, "pop", dict(sorted(pc.items())))
pickle.dump(R, open("ev6.pkl", "wb"))
