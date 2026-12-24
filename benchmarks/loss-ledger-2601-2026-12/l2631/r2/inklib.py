"""L2631 r2: shared ink helpers (outside the pipeline). A LINE's ink along its own row: start at a column, follow the thin stroke
left and right (re-centring on its ink each column so a tilt is followed), stop where the stroke ends (a gap wider than one raster
column) or where the ink in the window turns thick (another mark). Thickness is the vertical run through the row at each column."""
import numpy as np


def vrun(B, y, x):
    """length of the vertical ink run through (y, x); 0 on white"""
    H = B.shape[0]
    if not (0 <= y < H) or not B[y, x]: return 0, y, y
    a = b = y
    while a - 1 >= 0 and B[a - 1, x]: a -= 1
    while b + 1 < H and B[b + 1, x]: b += 1
    return b - a + 1, a, b


def follow(B, y, x, step, lt, stop_at=None, maxlen=None, cross=None):
    """follow a thin stroke from (y, x) in direction step (+1 right, -1 left). Returns (end_x, ys, ths, why) -- end_x the last inked
    column of the stroke; ths the thickness at each column; why: 'gap' (white), 'thick' (ink thicker than 2.5 lines: another mark
    meets the stroke), 'edge'."""
    W = B.shape[1]
    yc = float(y); xe = x; ys, ths = [], []
    gap = 0; xx = x
    tmax = 2.5 * lt + 1
    n = 0
    while True:
        xx += step; n += 1
        if not (0 <= xx < W): return xe, ys, ths, "edge"
        if maxlen and n > maxlen: return xe, ys, ths, "max"
        best = None
        for dy in range(-int(lt / 2) - 2, int(lt / 2) + 3):
            yy = int(round(yc + dy))
            if 0 <= yy < B.shape[0] and B[yy, xx]:
                L, a, b = vrun(B, yy, xx)
                cand = (abs((a + b) / 2.0 - yc), L, a, b)
                if best is None or cand < best: best = cand
        if best is None:
            gap += 1
            if gap > 1: return xe, ys, ths, "gap"
            continue
        _, L, a, b = best
        if L > tmax:
            # a stem (or barline) crossing the line: thick ink no wider than `cross` columns, the thin stroke going on past it
            if cross:
                k = 1
                while k <= cross:
                    x2 = xx + step * k
                    if not (0 <= x2 < W): break
                    col = [vrun(B, int(round(yc + dy)), x2) for dy in range(-int(lt / 2) - 1, int(lt / 2) + 2)]
                    col = [c for c in col if c[0] > 0]
                    if col and min(c[0] for c in col) <= tmax: break
                    k += 1
                if k <= cross and (0 <= xx + step * k < W):
                    xx = xx + step * (k - 1); gap = 0; continue
            return xe, ys, ths, "thick"
        gap = 0; xe = xx; yc = 0.7 * yc + 0.3 * (a + b) / 2.0; ys.append((a + b) / 2.0); ths.append(L)


def line_extent(B, y, x_from_left, x_from_right, lt, maxlen):
    """a line at row y crossing a head whose own ink edges are x_from_left..x_from_right: follow it out of each side.
    Returns dict(left_end, right_end, why_l, why_r, th)"""
    # start just outside each edge on the line's row (search the nearest thin ink there)
    res = {}
    for side, x0, st in (("l", int(round(x_from_left)), -1), ("r", int(round(x_from_right)), 1)):
        xe, ys, ths, why = follow(B, y, x0, st, lt, maxlen=maxlen, cross=int(2 * lt + 1))
        res["end_" + side] = xe; res["why_" + side] = why; res["th_" + side] = float(np.median(ths)) if ths else None
        res["n_" + side] = len(ths)
    return res
