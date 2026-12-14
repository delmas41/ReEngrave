"""Prototype: the HOLES of a stack of hollow heads, read on the page raster around a head box (each enclosed white slit is one
head; two slit pieces either side of one staff line are one hole)."""
import numpy as np
from scipy import ndimage as ndi

def holes(b, box, sp, L, reach=1.6):
    x0, y0, x1, y1 = box
    X0, X1 = int(x0 - 0.3 * sp), int(x1 + 0.3 * sp) + 1
    Y0, Y1 = int(y0 - reach * sp), int(y1 + reach * sp) + 1
    win = b[Y0:Y1, X0:X1]
    white = ~win
    lab, n = ndi.label(white)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]])))
    out = []
    for k in range(1, n + 1):
        if k in border: continue
        ys, xs = np.where(lab == k)
        a = len(ys)
        if a < 3 or a > 0.8 * sp * sp: continue
        out.append(dict(y0=ys.min() + Y0, y1=ys.max() + Y0, x0=xs.min() + X0, x1=xs.max() + X0, cy=ys.mean() + Y0, cx=xs.mean() + X0, a=a))
    # join pieces of one slit cut by a staff line: vertically adjacent across a line (gap <= 0.45 sp), x-ranges overlapping
    out.sort(key=lambda h: h['cy'])
    merged = []
    for h in out:
        if merged:
            m = merged[-1]
            gap = h['y0'] - m['y1']
            line_between = any(m['y1'] - 1 <= l <= h['y0'] + 1 for l in L)
            if 0 < gap <= 0.45 * sp and line_between and min(m['x1'], h['x1']) >= max(m['x0'], h['x0']) - 0.2 * sp:
                a = m['a'] + h['a']
                merged[-1] = dict(y0=m['y0'], y1=h['y1'], x0=min(m['x0'], h['x0']), x1=max(m['x1'], h['x1']),
                                  cy=(m['y0'] + h['y1']) / 2.0, cx=(m['cx'] * m['a'] + h['cx'] * h['a']) / a, a=a, cut=True)
                continue
        merged.append(dict(h))
    return merged
