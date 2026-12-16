"""2.574 -- stems by ink on the page binary (study only): a stem is an upright run of ink at least STEM_MIN_SP long and no wider than
STEM_MAX_W_SP; neighbouring columns are one stem. Read only."""
import numpy as np
STEM_MIN_SP = 2.5
STEM_MAX_W_SP = 0.4


def column_runs(ink, x, y0, y1, min_len):
    col = ink[y0:y1, x]
    runs, start = [], None
    for i, v in enumerate(col):
        if v and start is None: start = i
        if (not v or i == len(col) - 1) and start is not None:
            end = i if not v else i + 1
            if end - start >= min_len: runs.append((y0 + start, y0 + end - 1))
            start = None
    return runs


def stems_in(ink, box, sp):
    """upright runs in `box`: list of dict(x, x0, x1, yt, yb). Columns are grouped when adjacent and their runs overlap by half."""
    x0, y0, x1, y1 = (int(round(v)) for v in box)
    y0, y1 = max(0, y0), min(ink.shape[0], y1)
    x0, x1 = max(0, x0), min(ink.shape[1], x1)
    ml = int(round(STEM_MIN_SP * sp))
    cols = []
    for x in range(x0, x1):
        for (a, b) in column_runs(ink, x, y0, y1, ml):
            cols.append((x, a, b))
    cols.sort()
    groups = []
    for (x, a, b) in cols:
        for g in groups:
            if g['x1'] == x - 1 and min(b, g['yb']) - max(a, g['yt']) >= 0.5 * min(b - a, g['yb'] - g['yt']):
                g['x1'] = x; g['cols'].append((x, a, b)); break
        else:
            groups.append(dict(x0=x, x1=x, yt=a, yb=b, cols=[(x, a, b)]))
    out = []
    for g in groups:
        w = g['x1'] - g['x0'] + 1
        if w > STEM_MAX_W_SP * sp + 1:
            continue
        mid = g['cols'][len(g['cols']) // 2]
        out.append(dict(x=(g['x0'] + g['x1']) / 2.0, x0=g['x0'], x1=g['x1'], yt=min(c[1] for c in g['cols']), yb=max(c[2] for c in g['cols']), w=w))
    return out
