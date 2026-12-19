import pickle, sys, numpy as np, collections
sys.path.insert(0, "../r15"); sys.path.insert(0, ".")
import nw
from wit import O, yof
for plate in ("litolff", "brahms"):
    M = pickle.load(open("m_%s.pkl" % plate, "rb")); H, C = M["heads"], M["ctrl"]
    th = O.TH[plate]; G = collections.defaultdict(list)
    for s, c in C.items():
        h = H[s]
        if h["h"] > nw.MAX_ONE_HEAD: continue
        st = c["step"]; sp = h["sp"]; hol = h["fill"] < 0.8
        if st % 2:   # in a space: lines at st-1, st+1
            ga = h["y0"] - (yof(h["L"], st - 1) + th / 2); gb = (yof(h["L"], st + 1) - th / 2) - h["y1"]
        else:
            ga = h["y0"] - (yof(h["L"], st - 2) + th / 2); gb = (yof(h["L"], st + 2) - th / 2) - h["y1"]
        G[("space" if st % 2 else "line", "hollow" if hol else "filled")].append((ga / sp, gb / sp, h["h"]))
    for k, v in sorted(G.items()):
        a = np.array(v); m = np.minimum(a[:, 0], a[:, 1]); M_ = np.maximum(a[:, 0], a[:, 1])
        print(plate, k, len(v), "min-gap q05/50/95 %.2f %.2f %.2f" % tuple(np.percentile(m, [5, 50, 95])),
              "max-gap q05/50/95 %.2f %.2f %.2f" % tuple(np.percentile(M_, [5, 50, 95])), "height q50 %.2f" % np.median(a[:, 2]))
