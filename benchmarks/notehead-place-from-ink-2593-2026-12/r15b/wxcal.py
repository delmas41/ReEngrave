import pickle, sys, numpy as np, collections
sys.path.insert(0, "."); import wx
for plate in ("litolff", "brahms"):
    M = pickle.load(open("m_%s.pkl" % plate, "rb")); H, C = M["heads"], M["ctrl"]; G = collections.defaultdict(list)
    for s, c in C.items():
        h = H[s]; st = c["step"]; hol = "hollow" if h["fill"] < 0.8 else "filled"
        for other in (st - 1, st + 1):
            r = wx.Wx(plate, h, sorted([st, other]))
            if not r or r[2] is None: continue
            e, sp_, wf, wn = r
            G[(hol, "truth line" if st % 2 == 0 else "truth space")].append((wf, wn if wn is not None else np.nan))
    for k, v in sorted(G.items()):
        a = np.array(v)
        print(plate, k, len(a), "far white q05/25/50/75/95", np.round(np.nanpercentile(a[:, 0], [5, 25, 50, 75, 95]), 2),
              "near-other-side white", np.round(np.nanpercentile(a[:, 1], [5, 50, 95]), 2))
