"""2.598 B: measure a dot against its head FROM THE INK of the 600-dpi page raster (a box is only where to look).
`measure(g, head_box, dot_box, sp)` -> dict. All numbers are page px unless named *_sp (staff spaces, from `sp`, the local staff space in px) or *_hw (head widths of the page's own head).
Staff-line rows are found from the raster itself (a row inked across >=85% of a 4-space window) and removed; the head is the connected piece of ink that overlaps its box most;
its right edge is the right-most ink of that piece in the box's own rows (capped 0.6 sp past the box so a neighbour's ink is never taken); the dot is the ink inside its box (grown 1 px)
off the line rows."""
import numpy as np
from scipy import ndimage as ndi

def _line_rows(ink, x0, x1):
    w = ink[:, x0:x1]
    return w.mean(axis=1) >= 0.85

def measure(g, head_box, dot_box, sp, head_trim=None):
    ink_full = None
    hx0, hy0, hx1, hy1 = head_box
    dx0, dy0, dx1, dy1 = dot_box
    pad = int(round(2 * sp))
    X0, X1 = int(min(hx0, dx0) - pad), int(max(hx1, dx1) + pad)
    Y0, Y1 = int(min(hy0, dy0) - pad), int(max(hy1, dy1) + pad)
    Y0, X0 = max(Y0, 0), max(X0, 0)
    ink = (np.array(g[Y0:Y1, X0:X1]) < 128)
    # staff-line rows over the window's own width (a 4-space stretch centred on the head/dot pair)
    cx0 = max(int(hx0 - 1.0 * sp - X0), 0); cx1 = min(int(dx1 + 1.0 * sp - X0), ink.shape[1])
    lines = _line_rows(ink, cx0, cx1) if cx1 - cx0 >= 4 * sp * 0.6 else np.zeros(ink.shape[0], bool)
    work = ink.copy(); work[lines, :] = False
    lab, n = ndi.label(work, structure=np.ones((3, 3)))
    def local(b): return (int(b[0] - X0), int(b[1] - Y0), int(b[2] - X0), int(b[3] - Y0))
    lx0, ly0, lx1, ly1 = local(head_box)
    sub = lab[max(ly0, 0):ly1 + 1, max(lx0, 0):lx1 + 1]
    ids, cnt = np.unique(sub[sub > 0], return_counts=True)
    out = {}
    if len(ids):
        hid = ids[np.argmax(cnt)]
        comp = (lab == hid)
        cap = int(lx1 + 0.6 * sp)
        rows = np.arange(max(ly0, 0), min(ly1 + 1, comp.shape[0]))
        c = comp[rows][:, :cap + 1]
        ys, xs = np.nonzero(c)
        if len(xs):
            out["head_right_ink"] = float(xs.max() + X0)
            out["head_left_ink"] = float(xs.min() + X0)
            out["head_cy_ink"] = float(ys.mean() + rows[0] + Y0)
            out["head_w_ink"] = out["head_right_ink"] - out["head_left_ink"] + 1
    if head_trim is not None:       # the pipeline's own ink read of the head (`head_ink` observation, `trimmed` = the head cut to its own ink, page px): it replaces mine
        out["head_left_ink"], out["head_right_ink"] = float(head_trim[0]), float(head_trim[2])
        out["head_cy_ink"] = (head_trim[1] + head_trim[3]) / 2.0
        out["head_w_ink"] = out["head_right_ink"] - out["head_left_ink"] + 1
        out["head_by"] = "head_ink reader"
    else:
        out["head_by"] = "own ink probe"
    # the dot's ink
    ex = 1
    ddx0, ddy0, ddx1, ddy1 = local(dot_box)
    ddx0, ddy0 = max(ddx0 - ex, 0), max(ddy0 - ex, 0)
    dwin = work[ddy0:ddy1 + ex + 1, ddx0:ddx1 + ex + 1]
    # keep only the ink pieces that are not the head's own piece
    if len(ids):
        dl = lab[ddy0:ddy1 + ex + 1, ddx0:ddx1 + ex + 1]
        dwin = dwin & (dl != hid)
    ys, xs = np.nonzero(dwin)
    if len(xs):
        out["dot_left_ink"] = float(xs.min() + ddx0 + X0); out["dot_right_ink"] = float(xs.max() + ddx0 + X0)
        out["dot_top_ink"] = float(ys.min() + ddy0 + Y0); out["dot_bottom_ink"] = float(ys.max() + ddy0 + Y0)
        out["dot_cy_ink"] = float(ys.mean() + ddy0 + Y0)
        out["dot_w_sp"] = (out["dot_right_ink"] - out["dot_left_ink"] + 1) / sp
        out["dot_h_sp"] = (out["dot_bottom_ink"] - out["dot_top_ink"] + 1) / sp
        out["dot_px"] = int(len(xs))
    if "head_right_ink" in out and "dot_left_ink" in out:
        out["gap_px"] = out["dot_left_ink"] - out["head_right_ink"] - 1
        out["gap_sp"] = out["gap_px"] / sp
        out["gap_hw"] = out["gap_px"] / out["head_w_ink"]
        out["dy_sp"] = (out["dot_cy_ink"] - out["head_cy_ink"]) / sp      # negative: the dot stands higher
    out["line_rows_removed"] = int(lines.sum())
    return out
