"""2.582 micro test -- how many HEADS are in the ink under two boxes (reader level, page raster, no pipeline).
The rule: the staff/ledger lines are found LOCALLY beside the window and set aside; the stem is set aside as ink whose row run is
thinner than a third of a space; what is left is head ink. Each half-step band (half a space, line rows excluded) is OCCUPIED where
most of its rows carry head ink a head wide. A head covers the two bands on either side of its own line or space centre, so a run of
occupied bands 2n long is n heads; an odd run is CANNOT TELL. (A merged blob is counted by its height on the staff's own grid.)"""
import json, pickle, numpy as np, collections
SC = "/private/tmp/claude-501/s/939606582134/scratchpad/"
X = {"litolff": pickle.load(open(SC + "2563/lit_x.pkl", "rb")), "brahms": pickle.load(open(SC + "2563/bra_x.pkl", "rb"))}
LINES = {}
for plate, x in X.items():
    for o in x["obs"]["staff_lines"]:
        s = o["subject"].split("/"); LINES[(plate, int(s[1]), int(s[2]), int(s[3]))] = [float(v) for v in o["value"]]
RAS = {}
def ras(plate, page):
    k = (plate, page)
    if k not in RAS:
        a = np.load(SC + "rgb_%s_%d.npy" % k, mmap_mode="r"); RAS[k] = (np.asarray(a).min(axis=2) < 128)
    return RAS[k]
ROW_HEAD_W = 0.6      # a row carries head ink where its head-ink pixels span at least this many spaces
RUN_MIN = 1.0 / 3     # ink whose row run is thinner than this (spaces) is a stem / thin stroke, not head ink
BAND_IN = 0.5        # only bands at least half inside the two boxes' own height are read
BAND_OCC = 0.5        # a half-space band is occupied where at least this share of its rows carry head ink

def local_grid(B, lines, x0, x1, u):
    """the five lines refined locally: strips beside the window, shift -4..4 px maximising ink on the line rows"""
    H, W = B.shape
    cols = list(range(max(0, int(x0 - 2.5 * u)), max(0, int(x0 - 0.6 * u)))) + list(range(min(W, int(x1 + 0.6 * u)), min(W, int(x1 + 2.5 * u))))
    if not cols: return lines, 0
    best = (-1, 0)
    for d in range(-5, 6):
        s = 0
        for y in lines:
            yy = int(round(y + d))
            if 0 <= yy < H: s += B[yy, cols].mean()
        if s > best[0]: best = (s, d)
    d = best[1]; ly = [y + d for y in lines]
    # thickness: rows around the top line inked in the strips
    th = 0
    for y in ly:
        yy = int(round(y)); t = 0
        for dy in range(-4, 5):
            if 0 <= yy + dy < H and B[yy + dy, cols].mean() > 0.5: t += 1
        th = max(th, t)
    return ly, th

def head_rows(B, y0, y1, x0, x1, u):
    """per row in [y0,y1): the head-ink width (spaces) in columns [x0,x1) -- pixels in a row run of at least RUN_MIN spaces"""
    sub = B[y0:y1, x0:x1]
    out = np.zeros(y1 - y0)
    rmin = RUN_MIN * u
    for i, row in enumerate(sub):
        n = 0; run = 0
        for v in list(row) + [False]:
            if v: run += 1
            else:
                if run >= rmin: n += run
                run = 0
        out[i] = n / u
    return out

def count(plate, page, key, boxes, u):
    """boxes: [x0,y0,x1,y1] page px. Returns dict(k=heads or None, heads=[positions], bands=..)"""
    B = ras(plate, page)
    lines = LINES.get((plate, page, key[0], key[1]))
    if not lines: return dict(k=None, why="no_lines")
    x0 = int(min(b[0] for b in boxes)); x1 = int(np.ceil(max(b[2] for b in boxes)))
    y0 = min(b[1] for b in boxes); y1 = max(b[3] for b in boxes)
    ly, th = local_grid(B, lines, x0, x1, u)
    sp = (ly[-1] - ly[0]) / 4.0; top = ly[0]; hs = sp / 2.0
    half_t = max(1.0, th / 2.0)
    # bands between half-step positions covering the window, padded half a space
    p_lo = int(np.floor((y0 - 0.5 * sp - top) / hs)); p_hi = int(np.ceil((y1 + 0.5 * sp - top) / hs))
    rows = head_rows(B, int(top + p_lo * hs) - 2, int(top + p_hi * hs) + 3, x0, x1, u)
    base = int(top + p_lo * hs) - 2
    occ = {}
    for j in range(p_lo, p_hi):            # band j = [j, j+1] in half steps
        a, b = top + j * hs, top + (j + 1) * hs
        rr = []
        for y in range(int(np.ceil(a)), int(np.floor(b)) + 1):
            # rows of a line (staff line, or a ledger line at an even position outside the staff) set aside
            ln = [top + 2 * m * hs for m in range(-8, 13)]
            if any(abs(y - L) <= half_t for L in ln): continue
            i = y - base
            if 0 <= i < len(rows): rr.append(rows[i] >= ROW_HEAD_W)
        occ[j] = (sum(rr) / len(rr)) if rr else None
    # runs of occupied bands, but only bands inside the boxes' own y-span (+ half a step)
    runs = []; cur = []
    for j in range(p_lo, p_hi):
        o = occ[j]
        a, b = top + j * hs, top + (j + 1) * hs
        inside = max(0.0, min(b, y1) - max(a, y0)) / hs >= BAND_IN
        if inside and o is not None and o >= BAND_OCC: cur.append(j)
        else:
            if cur: runs.append(cur); cur = []
    if cur: runs.append(cur)
    heads = []; cannot = False
    for r in runs:
        n = len(r)
        if n % 2: cannot = True; heads.append(("odd", r[0], n)); continue
        for m in range(n // 2): heads.append(r[0] + 2 * m + 1)   # head centre position (half steps from the top line)
    k = None if cannot else len(heads)
    return dict(k=k, heads=heads, occ={j: (round(v, 2) if v is not None else None) for j, v in occ.items()}, th=th, top=round(top, 1), sp=round(sp, 2))
