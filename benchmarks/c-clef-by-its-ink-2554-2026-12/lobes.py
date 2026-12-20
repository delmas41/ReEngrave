"""ROADMAP 2.554 step 0: the C clef's two bowls and the point where they meet, by ink: the right edge of the clef's own ink, row by row,
right of its bars (staff lines cleared). TEST TOOLING (the shipped reader is `clef_pagewide.c_bowls_by_ink`)."""
import sys, json, os
import numpy as np
sys.path.insert(0, "."); sys.path.insert(0, "benchmarks/c-clef-by-its-ink-2554-2026-12")
import probe as P
from tools.omr.staged import clef_pagewide as CP

def edge_profile(ink, ll, sp, xbar_left, xbar_right, y0, y1, reach=2.6):
    """right edge (spaces right of the bar) of the clef's OWN ink: the 8-connected piece joined to the bar, staff lines cleared and bridged."""
    import cv2
    from scipy import ndimage as ndi
    half = max(1, int(round(CP.BOWL_LINE_HALF_SPACES * sp)))
    x0, x1 = int(xbar_left), int(xbar_right + reach * sp)
    sub = CP._without_lines(ink[y0:y1, x0:x1], [int(round(l)) - y0 for l in ll], half)
    sub = cv2.morphologyEx(sub.astype(np.uint8), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_RECT, (1, 2 * half + 1))).astype(bool)
    lab, n = ndi.label(sub, structure=np.ones((3, 3), dtype=bool))
    bar = lab[:, int(xbar_left) - x0: int(xbar_right) - x0]
    ids = np.unique(bar[bar > 0])
    own = np.isin(lab, ids)
    r = np.zeros(own.shape[0])
    for i in range(own.shape[0]):
        c = np.flatnonzero(own[i])
        r[i] = (c.max() + 1 - (xbar_right - x0)) / sp if c.size else 0.0
    return r

if __name__ == "__main__":
    d = json.load(open(sys.argv[1]))
    for key, v in d.items():
        if "pin" not in v: continue
        if not v["pin"]: continue
        c = v["pin"][0]
        if not (c["bar_width_spaces"] >= 0.35 and c.get("bowl_fill_upper") is not None): continue
        k, sub = key.split(":"); _, pg, si, li = sub.split("/")
        h = P.header(k, int(pg), int(si), int(li)); ink, ll, sp = h["ink"], h["lines"], h["sp"]
        # bar right edge: c["x1"]; rows of the bar
        y0 = int(ll[0] - 1.3 * sp); y1 = int(ll[4] + 1.3 * sp)
        # use the bar's own rows via outside edges when available
        r = edge_profile(ink, ll, sp, c["x0"], c["x1"], y0, y1)
        mid = c.get("outside_middle") or (ll[2])
        m = int(round(mid)) - y0
        rows = np.arange(len(r))
        up = r[: max(1, m - int(0.4 * sp))]; lo = r[m + int(0.4 * sp):]
        dipw = r[max(0, m - int(0.5 * sp)): m + int(0.5 * sp) + 1]
        dip = float(dipw.min()) if dipw.size else None
        dip_row = y0 + int(rows[max(0, m - int(0.5 * sp)): m + int(0.5 * sp) + 1][int(np.argmin(dipw))]) if dipw.size else None
        print(f"{key:22s} {v['meta']['record']:11s} {str(c['passed'])[:1]} {str(c['why'])[:10]:10s} peakUp {up.max():.2f} peakLo {lo.max():.2f} dip {dip:.2f} dipRow-mid {(dip_row-mid)/sp:+.2f}sp  lineIdx(mid) {[round(abs(mid-l)/sp,2) for l in ll[1:3]]}")
