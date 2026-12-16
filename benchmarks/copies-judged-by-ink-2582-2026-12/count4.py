"""2.582 micro test, reader 4 -- REUSE of GATHER's own stacked-head count (`gather.fit_stacked_head_count`, 2.42/2.41: a standard head
template scored with `notehead_ink_under` at every half-step on the grid, the FEWEST heads that explain the ink), run on the page raster
around the two boxes with the five staff lines bridged out by `gather.erase_staff_lines` (the mark's body crossing a line survives)."""
import sys, numpy as np, math
sys.path.insert(0, "/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a75dcd0331d5630e3")
from tools.omr.staged import gather as G
from count import ras, local_grid, LINES

def count(plate, page, key, boxes, u, x_range=None):
    Bm = ras(plate, page)
    lines = LINES.get((plate, page, key[0], key[1]))
    if not lines: return dict(k=None, why="no_lines")
    x0 = int(min(b[0] for b in boxes)); x1 = int(np.ceil(max(b[2] for b in boxes)))
    y0 = min(b[1] for b in boxes); y1 = max(b[3] for b in boxes)
    ly, th = local_grid(Bm, lines, x0, x1, u)
    sp = (ly[-1] - ly[0]) / 4.0; top = ly[0]; hs = sp / 2.0
    wx0 = max(0, int(x0 - 3 * u)); wx1 = int(x1 + 3 * u); wy0 = max(0, int(y0 - 3 * u)); wy1 = int(y1 + 3 * u)
    ink = np.array(Bm[wy0:wy1, wx0:wx1])
    bands = [(int(round(L - th / 2.0)) - wy0, int(round(L + th / 2.0)) - wy0) for L in ly]
    ink = G.erase_staff_lines(ink, bands)
    img = np.where(ink, 0, 255).astype(np.uint8)
    cx = np.mean([(b[0] + b[2]) / 2.0 for b in boxes]) - wx0
    tl = top - wy0
    obs = [(((b[1] + b[3]) / 2.0) - top) / hs for b in boxes]
    lo = int(math.floor(min(obs))) - G.STACKED_HEAD_SEARCH_MARGIN_POSITIONS; hi = int(math.ceil(max(obs))) + G.STACKED_HEAD_SEARCH_MARGIN_POSITIONS
    fit = G.fit_stacked_head_count(img, cx, list(range(lo, hi + 1)), tl, hs, sp, 2, observed=obs)
    if fit is None: return dict(k=None, why="no_mask")
    if fit["ambiguous"]: return dict(k=None, why="ambiguous", heads=[])
    return dict(k=fit["k"], heads=[dict(pos=p, y=top + p * hs) for p in fit["positions"]])
