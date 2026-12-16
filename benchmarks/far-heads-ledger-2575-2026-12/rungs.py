"""Count the ledger lines PRINTED toward the staff at a head's own x, off the 600 dpi page raster (ROADMAP 2.575; ours, an independent reading,
not the pipeline's reader).

A printed ledger line is a short thin horizontal stroke on the staff's own line grid, one staff space apart, running out from the staff edge to the head.
For each expected rung row (the staff edge line moved k spaces away) the ink run across the head's column is measured; a rung is PRINTED where the run
there reaches at least `RUN_MIN_SP` spaces and is thin (it must hold across the head's width, and past the head body on the rung that goes through
it). The count is the number of printed rungs between the staff edge and the head's centre (a rung through the head counts; a rung beyond the head,
more than a quarter space past its centre (the head then sits in the space on this side of it), belongs to another head).
"""
import numpy as np

RUN_MIN_SP = 1.15      # a rung is at least this many staff spaces of ink across the column (a head is ~1.2-1.3 wide; a bare rung runs ~2)
THROUGH_MIN_SP = 1.65  # a row that runs through the head must run past a bare head's own width (a head alone ~1.3-1.5 spaces)
SEARCH_SP = 0.30       # the rung is looked for within this many spaces of its grid row


def ink_mask(gray):
    t = int(0.55 * np.percentile(gray, 60))   # robust: the paper level is the bulk of the page
    return gray < max(90, min(150, t + 40))


def run_at(mask_row, cx, reach):
    """ink run (x0, x1) through column cx on one row, tolerant of a 1 px break; None if the row is blank at cx."""
    n = mask_row.size
    cx = int(round(cx))
    lo, hi = max(0, cx - 2), min(n, cx + 3)
    if not mask_row[lo:hi].any():
        return None
    x0 = cx
    gap = 0
    while x0 > 0 and (cx - x0) < reach:
        if mask_row[x0 - 1]:
            gap = 0
        else:
            gap += 1
            if gap > 1:
                break
        x0 -= 1
    x1 = cx
    gap = 0
    while x1 < n - 1 and (x1 - cx) < reach:
        if mask_row[x1 + 1]:
            gap = 0
        else:
            gap += 1
            if gap > 1:
                break
        x1 += 1
    return x0, x1


def edge_line_y(mask, line_ys, cx, sp, side):
    """the staff's outer line (top for side -1, bottom for +1) AT THE HEAD'S OWN COLUMN: the row, within 0.8 sp of the staff's recorded line, whose ink run
    through cx is longest (a staff line runs the whole bar: 8+ spaces; a head body or a rung only 1-2), ties to the row nearest the recorded line.
    A scanned staff tilts and the record's staff-wide rows sit up to ~0.5 sp off the ink here: never a staff-wide value."""
    y0 = line_ys[0] if side < 0 else line_ys[-1]
    best, by = (-1.0, 0.0), y0
    for dy in np.arange(-0.8 * sp, 0.81 * sp, 1.0):
        y = int(round(y0 + dy))
        r = run_at(mask[y], cx, 9 * sp)
        ln = 0.0 if r is None else (r[1] - r[0] + 1) / sp
        key = (round(ln, 1), -abs(dy))
        if key > best:
            best, by = key, float(y)
    return by


def count_rungs(mask, line_ys, sp, cx, cy, side, head_w, kmax=7):
    """-> dict(count, rows=[(k, y, run_sp, printed)], edge_y). `side` -1 head above the staff, +1 below; cy the head's centre row."""
    ey = edge_line_y(mask, line_ys, cx, sp, side)
    rows = []
    printed = 0
    for k in range(1, kmax + 1):
        yk = ey + side * k * sp
        if side < 0 and yk < cy - 0.25 * sp:
            break
        if side > 0 and yk > cy + 0.25 * sp:
            break
        best = (0.0, None)
        for dy in np.arange(-SEARCH_SP * sp, SEARCH_SP * sp + 0.1, 1.0):
            y = int(round(yk + dy))
            r = run_at(mask[y], cx, 4.5 * sp)
            if r is None:
                continue
            ln = (r[1] - r[0] + 1) / sp
            if ln > best[0]:
                best = (ln, y)
        through = abs(yk - cy) < 0.45 * sp           # the rung runs through the head: its row must stand out past the head's own width
        ok = best[0] >= (THROUGH_MIN_SP if through else RUN_MIN_SP)
        rows.append((k, float(best[1] if best[1] is not None else yk), round(best[0], 2), bool(ok)))
    # contiguous from the staff outward
    for k, y, ln, ok in rows:
        if ok:
            printed += 1
        else:
            break
    return dict(count=printed, rows=rows, edge_y=ey, any_printed=sum(1 for r in rows if r[3]))
