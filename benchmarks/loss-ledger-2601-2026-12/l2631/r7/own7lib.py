"""r7: ownership before placement (Sean's guess), the whitening used by s6.py under R7_OWNFIRST=1. Read-only on the page: a copy of
the patch is kept and put back after the head is read."""
import numpy as np
import sys
sys.path.insert(0, "/private/tmp/claude-501/s/939606582134/scratchpad/l2631/r2")
from inklib import vrun


def neighbour(staves, p, sy, sf, side):
    keys = sorted((tuple(int(x) for x in k.split("/")[2:4]), k) for k in staves if k.startswith(f"staff/{p}/"))
    order = [k for _, k in keys]; me = f"staff/{p}/{sy}/{sf}"
    if me not in order: return None
    i = order.index(me) + (-1 if side == "above" else 1)
    return staves[order[i]] if 0 <= i < len(order) else None


def whiten_neighbour(B, r, st, m, staves, p):
    nb = neighbour(staves, p, r["sys"], r["staff"], r["side"])
    if nb is None or m.get("ya") is None: return None
    above = r["side"] == "above"
    oL = st["staff_lines"][0] if above else st["staff_lines"][-1]
    nL = nb["staff_lines"][-1] if above else nb["staff_lines"][0]
    mid = (oL + nL) / 2.0
    edge = (m["ya"] - m["D"] / 2.0) if above else (m["yb"] + m["D"] / 2.0)   # the head's (stack's) far edge, from its own ink
    start = min(edge, mid) if above else max(edge, mid)                      # never inside our own half or our own head
    W, H, sp = m["W"], m["H"], m["sp"]
    x0, x1 = max(0, int(m["hl"] - 1.5 * W)), min(B.shape[1], int(m["hr"] + 1.5 * W) + 1)
    if above: y0, y1 = max(0, int(start - 4 * sp)), int(start)
    else: y0, y1 = int(start) + 1, min(B.shape[0], int(start + 4 * sp) + 1)
    if y1 <= y0: return None
    keep = B[y0:y1, x0:x1].copy()
    n = 0
    for y in range(y0, y1):
        for x in range(x0, x1):
            if B[y, x] and vrun(B, y, x)[0] <= 2 * H: B[y, x] = False; n += 1
    # a stem's ink is kept (vertical runs taller than two heads were never whitened)
    return (y0, y1, x0, x1, keep, n)


def restore(B, patch):
    y0, y1, x0, x1, keep, n = patch
    B[y0:y1, x0:x1] = keep
