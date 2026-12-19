"""Round 4: the page's own ink sizes, in staff spaces, per publisher -- a clean single head's ink height and width (black and hollow
apart: heads the measure placed with ONE reading, a single head in its column) and the staff line's thickness at the head's x. Whether
an sp-sized cut-off is the same fraction of the page's own head on every publisher. `measure(I, box, lines, sp)` is shared with mozart.py."""
import numpy as np
def measure(I, box, lines, sp, place):
    x0, y0, x1, y1 = box; cx = int((x0 + x1) / 2); gap = (lines[4] - lines[0]) / 8.0
    yc = lines[0] + place * gap
    # head ink: the connected vertical run of rows (staff line rows included) at the head's centre column band, measured on the ink
    band = I[int(yc - 1.5 * sp):int(yc + 1.5 * sp), int(x0 - 0.3 * sp):int(x1 + 0.3 * sp)]
    rows = band.mean(axis=1) > 0.35
    c = int(1.5 * sp); a = b = c
    if not rows[c]: return None
    while a - 1 >= 0 and rows[a - 1]: a -= 1
    while b + 1 < len(rows) and rows[b + 1]: b += 1
    mid = band[(a + b) // 2]; idx = np.flatnonzero(mid)
    w = (idx[-1] - idx[0] + 1) if len(idx) else 0
    # line thickness: the nearest staff line's ink run at a column 2 sp left of the head
    lx = int(x0 - 2 * sp); ln = min(lines, key=lambda v: abs(v - yc)); col = I[int(ln - 0.5 * sp):int(ln + 0.5 * sp), lx]
    t = int(col.sum()) if col.any() else None
    return (b - a + 1) / sp, w / sp, (t / sp if t is not None else None)
if __name__ == '__main__':
    import collections
    from table import *
    import statistics as st
    from tools.omr.staged.head_place_ink import head_place
    R = collections.defaultdict(list)
    for b in test.heads:
        if not (-1 <= round(b['pos']) <= 9): continue
        I = ink(b['plate'], b['page']); sp = b['u']; pool = ALL[(b['plate'], b['page'], staff_of(b))]; col = column_of(b, pool)
        if len(col) != 1: continue
        L = local_lines(I, nominal_lines(b), sp, (b['box'][0] + b['box'][2]) / 2)
        hol = test.grp(b['cls']) == 'hollow'
        r = head_place(I, b['box'][0], b['box'][2], [(b['box'][1], b['box'][3])], L, sp, others=others_of(b, pool, col), hollow=hol)
        if r.get('why') != 'one reading fits': continue
        m = measure(I, b['box'], L, sp, r['place'][0])
        if m: R[(b['plate'], 'hollow' if hol else 'black')].append(m)
    for k, v in sorted(R.items()):
        print(k, len(v), 'height %.2f width %.2f line %.3f sp' % (st.median(x[0] for x in v), st.median(x[1] for x in v), st.median(x[2] for x in v if x[2])))
