"""Prototype v2: a head in a stack of touching heads is read from the STACK's own ink at the head's columns: staff and ledger lines
(thin full rows) and the stem taken out; the stack's top and bottom edges, centred; heads one staff space apart."""
import numpy as np
from scipy import ndimage as ndi

def stack_extent(ink_page, box, sp):
    x0, y0, x1, y1 = box
    w = x1 - x0
    X0, X1 = int(x0 - 1.0 * sp), int(x1 + 1.0 * sp)
    Y0, Y1 = int(y0 - 3 * sp), int(y1 + 3 * sp)
    win = ink_page[Y0:Y1, X0:X1].copy()
    stems = ndi.binary_opening(win, structure=np.ones((int(2.2 * sp), 1), bool))
    win &= ~stems
    cx0, cx1 = int(x0 - X0 + 0.2 * w), int(x1 - X0 - 0.2 * w)
    cols = win[:, cx0:cx1]
    fill = cols.mean(axis=1)
    inked = cols.sum(axis=1) >= 2
    # thin full runs (staff lines, ledger lines) are not head ink: a run of rows filled >= 0.85, at most 0.4 sp thick
    full = fill >= 0.85
    thin_full = np.zeros_like(full)
    lab, n = ndi.label(full)
    for k in range(1, n + 1):
        r = np.where(lab == k)[0]
        if len(r) <= 0.4 * sp: thin_full[r] = True
    head = inked & ~thin_full
    cy = int(round((y0 + y1) / 2 - Y0))
    idx = np.where(head)[0]
    if not len(idx): return None
    c0 = int(idx[np.argmin(abs(idx - cy))])
    if abs(c0 - cy) > 0.5 * sp: return None
    gap = int(round(0.4 * sp))
    def grow(step):
        r = c0; last = c0; g = 0
        while 0 < r < len(head) - 1:
            r += step
            if head[r]: last = r; g = 0
            elif thin_full[r]: continue        # a line through the stack: look past it
            else:
                g += 1
                if g > gap: break
        return last
    top, bot = grow(-1) + Y0, grow(1) + Y0 + 1
    return dict(top=top, bot=bot, E=(bot - top) / sp)

def stack_heads(ink_page, box, sp, pos_of, head_h=1.15):
    """(heads' positions, n, extent) -- n heads stand one space apart; head_h is a head's height in spaces (a measured page fact)"""
    st = stack_extent(ink_page, box, sp)
    if st is None: return None
    n = max(1, int(round(st['E'] - head_h + 1)))
    c = pos_of((st['top'] + st['bot']) / 2.0)
    if c is None: return None
    st.update(n=n, heads=[c + 2 * (k - (n - 1) / 2.0) for k in range(n)])
    return st
