"""ROADMAP 2.563 r2: shared helpers for r2_snap.py and r2_offsets.py."""
import numpy as np
from ledger import head_core


def local_lines(ink, lines, x):
    """the staff's five lines at the head's own x: the row of most ink within 3 px of each line, over 40 px around x (page-facts:
    measure against the staff locally)"""
    out = []
    x0, x1 = max(0, int(x) - 20), int(x) + 20
    for y in lines:
        best, by = -1, int(y)
        for dy in range(-3, 4):
            c = ink[int(y) + dy, x0:x1].sum()
            if c > best:
                best, by = c, int(y) + dy
        out.append(by)
    return out


def own_centre(ink2, b, u):
    """the head's own ink, found WITHOUT the truth: one head's band at the box's centre, the column run nearest the box's centre,
    and the centre of mass of the ink inside it"""
    cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
    core = head_core(ink2, b, cy, cx, u)
    if not core:
        return None
    x0, y0, x1, y1 = [int(v) for v in core]
    sub = ink2[y0:y1 + 1, x0:x1 + 1]
    if sub.sum() == 0:
        return None
    ys, xs = np.nonzero(sub)
    return x0 + xs.mean(), y0 + ys.mean()
