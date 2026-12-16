"""2.582 micro test, reader 2 -- how many HEADS are in the ink under two boxes, on the staff's own local grid (page raster, no pipeline).
Set aside: the staff and ledger lines (found locally beside the window; their rows are never read) and the stem (a row counts as head ink
only where it carries more than half a space of ink, which a stem alone never does). Each SPACE's interior is read in thirds (top /
middle / bottom), each FILLED where most of its rows carry head ink. A head IN a space fills all three thirds of it; a head ON a line
fills the bottom and middle of the space above and the top and middle of the space below (a head is taller than a space's white on
this plate). The count is the FEWEST heads that fill every filled third and stand only where their own thirds are filled; where no
set does, CANNOT TELL. A merged blob is therefore counted by where its ink lies against the lines, never by its box or its height alone."""
import itertools, numpy as np
from count import ras, local_grid, LINES
ROW_INK = 0.55     # a row carries head ink where it holds at least this many spaces of ink inside the window (a stem alone: 0.25-0.4)
THIRD_FILL = 0.5   # a third is filled where at least this share of its rows carry head ink
IN_RANGE = 0.5     # a third is read only where at least half of it lies inside the two boxes' own height

def count(plate, page, key, boxes, u, x_range=None):
    B = ras(plate, page)
    lines = LINES.get((plate, page, key[0], key[1]))
    if not lines: return dict(k=None, why="no_lines")
    x0 = int(min(b[0] for b in boxes)); x1 = int(np.ceil(max(b[2] for b in boxes)))
    if x_range: x0, x1 = x_range
    y0 = min(b[1] for b in boxes); y1 = max(b[3] for b in boxes)
    ly, th = local_grid(B, lines, x0, x1, u)
    sp = (ly[-1] - ly[0]) / 4.0; top = ly[0]; ht = max(1.0, th / 2.0)
    m_lo = int(np.floor((y0 - top) / sp)) - 1; m_hi = int(np.ceil((y1 - top) / sp)) + 1     # line indices (0 = top line)
    def rowink(y):
        if y < 0 or y >= B.shape[0]: return False
        return B[y, x0:x1].sum() >= ROW_INK * u
    thirds = {}      # (space m = between line m and m+1, part 0 top/1 mid/2 bottom) -> filled True/False, or None (outside the boxes)
    for m in range(m_lo, m_hi):
        a = top + m * sp + ht; b = top + (m + 1) * sp - ht
        for part in range(3):
            ta = a + (b - a) * part / 3.0; tb = a + (b - a) * (part + 1) / 3.0
            inside = max(0.0, min(tb, y1) - max(ta, y0)) / (tb - ta)
            ys = range(int(np.ceil(ta)), int(np.floor(tb)) + 1)
            fill = np.mean([rowink(y) for y in ys]) if len(ys) else 0.0
            thirds[(m, part)] = (fill >= THIRD_FILL) if inside >= IN_RANGE else None
    filled = {t for t, v in thirds.items() if v}
    # candidate heads: in space m (pos 2m+1) or on line m (pos 2m); half-step positions from the top line
    cands = {}
    for m in range(m_lo, m_hi + 1):
        cands[2 * m + 1] = ({(m, 0), (m, 1), (m, 2)}, {(m, 0), (m, 1), (m, 2)})               # (requires, explains)
        cands[2 * m] = ({(m - 1, 2), (m, 0)}, {(m - 1, 2), (m - 1, 1), (m, 0), (m, 1)})
    def ok_req(req): return all(thirds.get(t) in (True, None) for t in req) and any(thirds.get(t) for t in req)
    usable = [p for p, (req, ex) in cands.items() if ok_req(req)]
    if not filled: return dict(k=0, heads=[], thirds=thirds, top=top, sp=sp)
    for n in range(1, 5):
        sols = []
        for combo in itertools.combinations(sorted(usable), n):
            if any(b - a < 2 for a, b in zip(combo, combo[1:])): continue   # two heads on one side of a stem stand a third or more apart
            ex = set().union(*[cands[p][1] for p in combo])
            if filled <= ex: sols.append(combo)
        if sols:
            return dict(k=n, heads=sols[0], alts=sols[:4], thirds={str(t): v for t, v in thirds.items()}, top=round(top, 1), sp=round(sp, 2))
    return dict(k=None, heads=[], thirds={str(t): v for t, v in thirds.items()}, why="no_set")
