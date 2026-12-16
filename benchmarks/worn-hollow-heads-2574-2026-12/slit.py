"""ROADMAP 2.574 -- the pixel study's one measure: the white SLIT of a hollow head. Read only.

A half note's head is an oval ring tilted up to the right; on the worn Litolff plate at 16 px a space its inside is no more than a thin
white slit leaning up to the right, often open at one end to the paper (so no white is ENCLOSED). A black head has no white inside.
A slit pixel: a white pixel whose white run across the lean (down-right) is short and ends in ink on both sides, and whose run along the
lean (up-right) is clearly longer. A white streak lying flat (the gap between a head and a staff line) has equal runs both ways."""
import numpy as np

D_ACROSS = (1, 1)    # (dx, dy) down-right: across an up-right slit
D_ALONG = (1, -1)    # up-right: along it


def _run(ink, x, y, d, cap):
    """white run through (x, y) along +-d; returns (length in px, closed both ends by ink)"""
    h, w = ink.shape
    n, closed = 1, 0
    for s in (1, -1):
        k = 1
        while k <= cap:
            xx, yy = x + s * d[0] * k, y + s * d[1] * k
            if not (0 <= xx < w and 0 <= yy < h):
                break
            if ink[yy, xx]:
                closed += 1
                break
            k += 1
        n += k - 1
    return n, closed == 2


def _bounded(ink, x, y, d, cap):
    h, w = ink.shape
    for k in range(1, cap + 1):
        xx, yy = x + d[0] * k, y + d[1] * k
        if not (0 <= xx < w and 0 <= yy < h):
            return False
        if ink[yy, xx]:
            return True
    return False


def slit(ink, box, sp, across_max=0.5, along_ratio=1.6, sides=None):
    """`sides` (staff spaces): where given, a slit pixel must also meet ink this near going left, right, up and down"""
    """slit pixels inside `box` (page px), in square staff spaces, and the slit's extent"""
    x0, y0, x1, y1 = (int(round(v)) for v in box)
    cap_a = int(round(across_max * sp / 1.414)) + 1
    cap_l = int(round(1.5 * sp))
    pts = []
    for y in range(max(0, y0), min(ink.shape[0], y1 + 1)):
        for x in range(max(0, x0), min(ink.shape[1], x1 + 1)):
            if ink[y, x]:
                continue
            a, closed = _run(ink, x, y, D_ACROSS, cap_a)
            if not closed or a > cap_a:
                continue
            l, _ = _run(ink, x, y, D_ALONG, cap_l)
            if l < along_ratio * a:
                continue
            if sides is not None:
                cs = int(round(sides * sp))
                if not all(_bounded(ink, x, y, d, cs) for d in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                    continue
            pts.append((x, y))
    return dict(slit_sp2=round(len(pts) / (sp * sp), 3), n=len(pts),
                ext=(None if not pts else [min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts), max(p[1] for p in pts)]))


def fill(ink, box):
    x0, y0, x1, y1 = (int(round(v)) for v in box)
    a = ink[max(0, y0):y1 + 1, max(0, x0):x1 + 1]
    return round(float(a.mean()), 3) if a.size else 0.0
