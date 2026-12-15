"""Scratch 2.532: the head's own ink against its own staff's lines at its own x, on the page raster (600 dpi)."""
import json, sys, numpy as np
from PIL import Image
STEPS = {'C': 0, 'D': 1, 'E': 2, 'F': 3, 'G': 4, 'A': 5, 'B': 6}
TOP = {'treble': ('F', 5), 'bass': ('A', 3), 'alto': ('G', 4), 'tenor': ('E', 4)}
import re
def pos_of(name, clef):
    m = re.match(r'([A-G])[#bxn]*(-?\d+)', name)
    s, o = TOP[clef]
    return (STEPS[s] + 7 * o) - (STEPS[m.group(1)] + 7 * int(m.group(2)))

def local_lines(B, xa, xb, guess, sp):
    """five line centres from the row profile of columns [xa,xb), each searched within 0.35 sp of the staff-wide guess"""
    xa, xb = int(max(0, xa)), int(min(B.shape[1], xb))
    if xb - xa < 4:
        return None
    prof = B[:, xa:xb].mean(axis=1)
    out = []
    for g in guess:
        lo, hi = int(g - 0.35 * sp), int(g + 0.35 * sp) + 1
        rows = [y for y in range(lo, hi) if prof[y] > 0.6]
        if not rows:
            return None
        # the run containing the max
        out.append(float(np.mean(rows)))
    return out

def measure(B, box, lines, sp):
    x0, y0, x1, y1 = box
    w = x1 - x0
    L = local_lines(B, x0 - 1.6 * sp, x0 - 0.25 * sp, lines, sp)
    R = local_lines(B, x1 + 0.25 * sp, x1 + 1.6 * sp, lines, sp)
    loc = [(a + b) / 2 for a, b in zip(L, R)] if (L and R) else (L or R)
    if loc is None:
        return None
    hs = (loc[-1] - loc[0]) / 8.0
    # head ink: the middle 50% of the box's columns, rows near the box
    ca, cb = int(x0 + 0.25 * w), int(x1 - 0.25 * w)
    ya, yb = int(y0 - 0.6 * sp), int(y1 + 0.6 * sp)
    sub = B[ya:yb, ca:cb]
    fill = sub.mean(axis=1)
    cy = int((y0 + y1) / 2) - ya
    # the run of rows with ink in >=40% of the band through the box centre
    ink = fill >= 0.4
    if not ink[cy]:
        near = [i for i in range(len(ink)) if ink[i]]
        if not near:
            return dict(loc=loc, hs=hs, why='no_ink')
        cy = min(near, key=lambda i: abs(i - cy))
    a = cy
    while a > 0 and ink[a - 1]:
        a -= 1
    b = cy
    while b < len(ink) - 1 and ink[b + 1]:
        b += 1
    top, bot = ya + a, ya + b + 1
    # trim a staff line glued at either end: a line row is within 0.12 sp of a local line centre and outside the head's own middle
    th = 0.13 * sp * 2
    for ly in loc:
        if abs(top - (ly - th / 2)) <= th * 0.9 and bot - top > 1.3 * sp:
            top = max(top, int(ly + th / 2))
        if abs(bot - (ly + th / 2)) <= th * 0.9 and bot - top > 1.3 * sp:
            bot = min(bot, int(ly - th / 2))
    c = (top + bot) / 2.0
    p = (c - loc[0]) / hs
    return dict(loc=[round(v, 1) for v in loc], hs=round(hs, 2), top=top, bot=bot, h_sp=round((bot - top) / (2 * hs), 2), ink_pos=round(p, 2),
                box_pos=round(((y0 + y1) / 2 - loc[0]) / hs, 2))

if __name__ == '__main__':
    trace, pagedir = sys.argv[1], sys.argv[2]
    pages = {}
    for n, r in enumerate(json.load(open(trace))):
        it = r['item']
        clef = (r['clef'] or [{}])[0].get('value')
        if it['page'] not in pages:
            pages[it['page']] = (np.asarray(Image.open('%s/page%d.png' % (pagedir, it['page'])).convert('L')) < 128)
        B = pages[it['page']]
        lines = r['lines'][0]['value']
        sp = (lines[-1] - lines[0]) / 4.0
        tp = pos_of(it['truth'], clef) if clef in TOP else None
        gp = pos_of(it['got'], clef) if clef in TOP else None
        for w in r['written']:
            box = w['box'][0]['detail']['bbox_page_px']
            m = measure(B, box, lines, sp)
            rec = w['pos'][0]['value'] if w['pos'] else None
            print('%02d' % n, it['where'], it['sub'], 'T', it['truth'], tp, 'G', it['got'], gp, 'g%d' % w['glyph'][4], w['box'][0]['value'][0],
                  'rec', round(rec, 2) if rec is not None else None, m and {k: m[k] for k in m if k not in ('loc',)})
