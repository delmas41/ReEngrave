"""2.503 -- an INK-ONLY finder of hollow heads and stacked hollow pairs, run on the cell raster the staged detector is handed.

Used ONLY to choose which cells to offer Sean (a selection aid; it labels nothing, it is never a suggested box).  It is weak by design
(2.497: an ink finder for this shape reaches about half of Sean's chords), so every selected cell is looked at before it is kept.
Nothing here reads a detector box.

A hollow head's counter (the white slit inside the head) is an enclosed white blob.  A staff line through the head splits the counter into
slivers, so slivers within a head's reach are merged into one head.  Two heads on one stem, a third or wider apart in the same
column, are a stacked pair; two heads half a space apart on opposite sides of one stem are a second.
"""
from __future__ import annotations
import numpy as np
from scipy import ndimage as ndi

def _binary(img):
    g = img if img.ndim == 2 else img.mean(axis=2)
    return g < 128

def counters(ink, sp):
    """Enclosed white components of head-counter size: list of dicts (cx, cy, w, h, a)."""
    white = ~ink
    lab, n = ndi.label(white)
    if n == 0:
        return []
    sizes = ndi.sum(white, lab, range(1, n + 1))
    sl = ndi.find_objects(lab)
    H, W = ink.shape
    out = []
    f = sp / 100.0
    for i in range(1, n + 1):
        a = float(sizes[i - 1]); s = sl[i - 1]
        if s[0].start == 0 or s[1].start == 0 or s[0].stop >= H or s[1].stop >= W:
            continue
        h = s[0].stop - s[0].start; w = s[1].stop - s[1].start
        if a < 120 * f * f or a > 7000 * f * f:      # sliver .. a whole counter (page-scale 4..260 px at sp~16)
            continue
        if h > 0.95 * sp or w > 1.6 * sp or w < 0.12 * sp:
            continue
        if a / float(w * h) > 0.62:                  # a staff space shut in by a barline, not a counter (2.497: fill <= 0.62)
            continue
        if s[1].start < 0.4 * sp or s[1].stop > W - 0.4 * sp:   # beside the cell's own barline
            continue
        sub = lab[s] == i
        ys, xs = np.nonzero(sub)
        r = sub[::-1, ::-1]
        sym = float((sub & r).sum()) / max(1.0, float((sub | r).sum()))
        if sym < 0.3:
            continue
        if h < 0.18 * sp or w < 0.4 * sp or w / float(h) > 4.2:     # a head's counter is a fat slit; a tremolo or beam gap is a thin one
            continue
        cyy = int(s[0].start + ys.mean())                 # the ink ring on this row: a head's rim is short; a beam, a tremolo bar or a staff line runs on
        lr = 0; x = s[1].start - 1
        while x >= 0 and ink[cyy, x] and lr < 3 * sp: lr += 1; x -= 1
        rr = 0; x = s[1].stop
        while x < W and ink[cyy, x] and rr < 3 * sp: rr += 1; x += 1
        if lr > 1.1 * sp or rr > 1.1 * sp:
            continue
        out.append(dict(cx=s[1].start + xs.mean(), cy=s[0].start + ys.mean(), w=w, h=h, a=a, y0=s[0].start, y1=s[0].stop, x0=s[1].start, x1=s[1].stop))
    return out

def heads_from(cs, sp):
    """merge slivers of one head (a staff line splits the counter): within 0.55 sp vertically and 0.6 sp across."""
    cs = sorted(cs, key=lambda o: o['cy'])
    heads = []
    for o in cs:
        for h in heads:
            if abs(o['cy'] - h['cy']) <= 0.55 * sp and abs(o['cx'] - h['cx']) <= 0.6 * sp:
                n = h['n']; h['cx'] = (h['cx'] * n + o['cx']) / (n + 1); h['cy'] = (h['cy'] * n + o['cy']) / (n + 1)
                h['y0'] = min(h['y0'], o['y0']); h['y1'] = max(h['y1'], o['y1']); h['x0'] = min(h['x0'], o['x0']); h['x1'] = max(h['x1'], o['x1']); h['n'] = n + 1
                break
        else:
            heads.append(dict(cx=o['cx'], cy=o['cy'], y0=o['y0'], y1=o['y1'], x0=o['x0'], x1=o['x1'], n=1))
    return heads

def find_cell(cell, use_no_staff=False):
    img = cell.image_no_staff if (use_no_staff and cell.image_no_staff is not None) else cell.image
    ink = _binary(img)
    ys = list(cell.staff_line_ys_canonical)
    sp = (ys[-1] - ys[0]) / (len(ys) - 1)
    hs = heads_from(counters(ink, sp), sp)
    pairs = []
    H_, W_ = ink.shape
    def stem_between(a, b):
        """ONE stem touches both heads: a column just outside the counters that is ink from the upper head to past the lower head (or the reverse) for
        at least the pair's span plus 1.5 spaces."""
        ya, yb = int(a['cy']), int(b['cy']); ym = (ya + yb) // 2
        x0 = min(a['x0'], b['x0']); x1 = max(a['x1'], b['x1'])
        for xs in range(int(x1 + 0.05 * sp), int(x1 + 0.6 * sp)) , range(int(x0 - 0.6 * sp), int(x0 - 0.05 * sp)):
            for x in xs:
                if not (0 <= x < W_) or not ink[ym, x]:
                    continue
                t = ym
                while t > 0 and ink[t - 1, x]: t -= 1
                bt = ym
                while bt < H_ - 1 and ink[bt + 1, x]: bt += 1
                if (bt - t) >= (yb - ya) + 1.5 * sp and t <= ya + 0.2 * sp and bt >= yb - 0.2 * sp:
                    return True
        return False
    for i, a in enumerate(hs):
        for b in hs[i + 1:]:
            dy = (b['cy'] - a['cy']) / sp; dx = abs(b['cx'] - a['cx']) / sp
            if 0.8 <= dy <= 2.3 and dx <= 0.55 and stem_between(a, b):
                pairs.append(('stack', a, b))
            elif 0.3 <= dy <= 0.8 and 0.5 <= dx <= 1.5:
                pairs.append(('second', a, b))
    return dict(sp=sp, heads=hs, pairs=pairs, ink=ink)
