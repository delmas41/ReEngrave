"""2.582 micro test, reader 3 -- HEADS COUNTED BY THEIR WAIST. Page raster, no pipeline.
Each row's head width inside the two boxes' columns: the longest stretch of ink with gaps under half a space bridged (a hollow head's
hole), set to nothing where it is under half a space (a stem alone, a thin stroke). Staff/ledger line rows are never read: their width
is drawn straight between the rows just above and below. A head is ONE LOBE of that profile: widest at its own middle, narrowing to
both ends. Two heads that touch (Litolff merges) show a WAIST between them -- the width falls to WAIST of the narrower lobe -- at the
line between two heads in spaces, or mid-space between two heads on lines. Blank rows separate heads outright."""
import numpy as np
from count import ras, local_grid, LINES
MIN_W = 0.5      # a row narrower than this (spaces) carries no head ink
GAP = 0.5        # gaps in a row up to this (spaces) are a head's hole, bridged
WAIST = 0.8      # a dip to at most this share of the narrower lobe's peak divides two heads
MIN_PEAK = 0.8   # a lobe is a head only where its widest row is at least this (spaces)

def profile(B, ys, x0, x1, u):
    out = []
    for y in ys:
        if y < 0 or y >= B.shape[0]: out.append(0.0); continue
        row = B[y, x0:x1]; idx = np.flatnonzero(row)
        if not len(idx): out.append(0.0); continue
        best = cur = 1; start = idx[0]; best_len = 1
        s = idx[0]; prev = idx[0]
        for c in idx[1:]:
            if c - prev - 1 > GAP * u:
                best_len = max(best_len, prev - s + 1); s = c
            prev = c
        best_len = max(best_len, prev - s + 1)
        w = best_len / u
        out.append(w if w >= MIN_W else 0.0)
    return np.array(out)

def count(plate, page, key, boxes, u, x_range=None, pad=0.0):
    B = ras(plate, page)
    lines = LINES.get((plate, page, key[0], key[1]))
    if not lines: return dict(k=None, why="no_lines")
    x0 = int(min(b[0] for b in boxes)); x1 = int(np.ceil(max(b[2] for b in boxes)))
    if x_range: x0, x1 = x_range
    y0 = int(np.floor(min(b[1] for b in boxes) - pad * u)); y1 = int(np.ceil(max(b[3] for b in boxes) + pad * u))
    ly, th = local_grid(B, lines, x0, x1, u)
    sp = (ly[-1] - ly[0]) / 4.0; top = ly[0]; ht = th / 2.0 + 0.5
    allines = [top + m * sp for m in range(-8, 13)]
    ys = list(range(y0, y1 + 1))
    w = profile(B, ys, x0, x1, u)
    isline = np.array([any(abs(y - L) <= ht for L in allines) for y in ys])
    # line rows: drawn straight between the nearest read rows either side (0 at the window's edge)
    wl = w.copy()
    for i in np.flatnonzero(isline):
        a = i - 1
        while a >= 0 and isline[a]: a -= 1
        b = i + 1
        while b < len(ys) and isline[b]: b += 1
        wa = w[a] if a >= 0 else 0.0; wb = w[b] if b < len(ys) else 0.0
        if wa == 0.0 or wb == 0.0: wl[i] = 0.0
        else: wl[i] = wa + (wb - wa) * (i - a) / (b - a)
    # lobes
    heads = []; groups = []; i = 0
    while i < len(wl):
        if wl[i] <= 0: i += 1; continue
        j = i
        while j < len(wl) and wl[j] > 0: j += 1
        seg = wl[i:j]; groups.append((ys[i], ys[j - 1]))
        # split the segment at waists, recursively
        def split(a, b):
            s = seg[a:b]
            if len(s) < 3: return [(a, b)]
            best = None
            for m in range(1, len(s) - 1):
                L = s[:m].max(); R = s[m + 1:].max(); d = s[m]
                if d <= WAIST * min(L, R) and min(L, R) >= MIN_PEAK:
                    # the lobes must each be at least half a space tall
                    if m >= 0.5 * u and (len(s) - m - 1) >= 0.5 * u:
                        r = d / min(L, R)
                        if best is None or r < best[0]: best = (r, m)
            if best is None: return [(a, b)]
            m = best[1]
            return split(a, a + m) + split(a + m + 1, b)
        for a, b in split(0, len(seg)):
            s = seg[a:b]
            if s.max() >= MIN_PEAK:
                yc = ys[i + a + int(np.argmax(s))]
                heads.append(dict(y=yc, pos=round((yc - top) / (sp / 2.0), 2), top=ys[i + a], bot=ys[i + b - 1], peak=round(float(s.max()), 2)))
        i = j
    return dict(k=len(heads), heads=heads, top=round(top, 1), sp=round(sp, 2), prof=[round(float(v), 2) for v in wl], y0=y0)
