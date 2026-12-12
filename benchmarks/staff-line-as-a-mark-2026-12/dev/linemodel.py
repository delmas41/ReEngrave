"""2.430: ONE per-staff line model, measured on the RAW page at every x (whole staff width, no stems used).
For each staff line: at every column the raw vertical run through the line (nearest ink to the running path within 0.3 sp);
'bare' columns = run no taller than LINE_CAP; top/bottom = running medians of bare columns' top/bottom over WIN sp, interpolated across gaps."""
import os
import json, numpy as np
from scipy.ndimage import median_filter

D = os.environ.get("STUDY_2430_DIR", "out/2430/dump/")
LINE_CAP_SP = 0.4      # a bare line is no taller than this (ours; eraser's thickness cap is 0.35)
WIN_SP = 3.0           # running window for the path (ours)
SEARCH_SP = 0.3

def load(plate, p):
    z = np.load(D + f"{plate}_{p}.npz"); h, w = z["shape"]
    un = lambda k: np.unpackbits(z[k], axis=1)[:, :w].astype(bool)
    geo = json.load(open(D + f"{plate}_{p}.json"))
    return un("raw"), un("erased"), un("carved"), geo

def runs_at(col, y, r):
    """run (a,b) inclusive containing the ink row nearest y within r; None."""
    n = len(col)
    for d in range(0, r + 1):
        for yy in ((y,) if d == 0 else (y - d, y + d)):
            if 0 <= yy < n and col[yy]:
                a = yy
                while a > 0 and col[a - 1]: a -= 1
                b = yy
                while b < n - 1 and col[b + 1]: b += 1
                return a, b
    return None

def staff_xrange(geo, si):
    xs = [c["rect"] for c in geo["cells"] if c["staff"] == si]
    return int(min(r[0] for r in xs)), int(max(r[2] for r in xs))

def model_line(raw, y0, x0, x1, sp, seed=None):
    W = x1 - x0
    cap = LINE_CAP_SP * sp
    r = int(round(SEARCH_SP * sp))
    top = np.full(W, np.nan); bot = np.full(W, np.nan)
    A = np.full(W, -1); B = np.full(W, -1)
    # pass 1 nominal y; pass 2 along the pass-1 path
    path = np.full(W, float(y0)) if seed is None else seed.astype(float)
    for it in range(2):
        top[:] = np.nan; bot[:] = np.nan
        for i in range(W):
            x = x0 + i
            rr = runs_at(raw[:, x], int(round(path[i])), r)
            if rr is None:
                A[i] = B[i] = -1; continue
            A[i], B[i] = rr
            if rr[1] - rr[0] + 1 <= cap:
                top[i], bot[i] = rr
        ok = ~np.isnan(top)
        if ok.sum() < 10:
            return None
        k = max(3, int(WIN_SP * sp) | 1)
        idx = np.arange(W)
        # running median over bare columns only: interpolate first, then median filter, then keep
        ti = np.interp(idx, idx[ok], top[ok]); bi = np.interp(idx, idx[ok], bot[ok])
        tm = median_filter(ti, size=k, mode="nearest"); bm = median_filter(bi, size=k, mode="nearest")
        path = (tm + bm) / 2
    # distance (cols) to nearest bare column
    okc = np.flatnonzero(ok)
    near = np.abs(idx[:, None] - okc[None, :]).min(axis=1) if len(okc) < 20000 else None
    return dict(top=tm, bot=bm, rtop=top, rbot=bot, A=A, B=B, bare=ok, near=near, x0=x0, x1=x1)

def cell_seeds(geo, si, x0, x1, nl):
    """the cells' own line ys (each cell's local fit), mapped to page px, interpolated over x: the eraser's own anchors"""
    pts = []
    for c in geo["cells"]:
        if c["staff"] != si or len(c["lys"]) != nl: continue
        r = c["rect"]; sc = c["ishape"][0] / max(1.0, (r[3] - r[1]))
        pts.append(((r[0] + r[2]) / 2, [r[1] + y / sc for y in c["lys"]]))
    if not pts: return None
    pts.sort()
    xs = np.array([p[0] for p in pts]); idx = np.arange(x0, x1)
    return [np.interp(idx, xs, np.array([p[1][k] for p in pts])) for k in range(nl)]

def page_models(plate, p):
    raw, erased, carved, geo = load(plate, p)
    sp = geo["sp"]
    out = {}
    for s in geo["staves"]:
        si = s["i"]
        try:
            x0, x1 = staff_xrange(geo, si)
        except ValueError:
            continue
        x0 = max(0, x0); x1 = min(raw.shape[1], x1)
        seeds = cell_seeds(geo, si, x0, x1, len(s["lines"]))
        out[si] = [model_line(raw, int(round(y)), x0, x1, s["spacing"], None if seeds is None else seeds[k]) for k, y in enumerate(s["lines"])]
    return raw, erased, carved, geo, out
