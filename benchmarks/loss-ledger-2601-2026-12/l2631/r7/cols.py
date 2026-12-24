import sys, numpy as np
L = "/private/tmp/claude-501/s/939606582134/scratchpad/l2631"
PL, p, y0, y1 = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]); xs = [int(v) for v in sys.argv[5].split(",")]
g = np.load(f"{L}/r3/ras/{PL}.p{p}.npz")["gray"]
def runs(col):
    r = []; s = None
    for i, v in enumerate(col):
        if v and s is None: s = i
        if not v and s is not None: r.append((s, i - 1)); s = None
    if s is not None: r.append((s, len(col) - 1))
    return r
for x in xs:
    print(x, [(a + y0, b + y0) for a, b in runs(g[y0:y1, x] < 128)])
