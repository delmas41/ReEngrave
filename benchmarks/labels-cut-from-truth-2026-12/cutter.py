"""2.510 -- the head's own ink at a known step gives its box.  STAGED-side tool, benchmarks only (nothing under tools/ changes).

One function, `cut_head`, used three ways: on Sean's truth heads on the page (`cut_truth.py`), on his hand-labelled cells to see how
his boxes are drawn (`vs_hand.py`), and by the review sheets.  The rule, as a musician would say it:

  * the head is the ink at its step, on its staff's own lines read at the head's x;
  * a staff or ledger line is not the head: a line pixel is head ink only where the head's ink touches the line (ink directly above
    or below the line in that column), never the bare line running past;
  * a stem is not the head: ink in a long vertical stroke is cut off where it leaves the head's rows;
  * the box is the whole head and only the head; where two heads of one chord touch (a third whose rims fuse, a second side by side),
    the shared side is set from the head's FREE side and the plate's head size (Sean's hand boxes are full height on both heads),
    never from a split of the fused ink;
  * never over blank paper, never a guess: no ink at the step, ink the truth does not explain (an accidental, a beam, a slur, another
    head) fused to it, a hollow head with no hole or a black head with one -- the head is REFUSED with its reason.

Numbers stand beside the rule in `P` (staff spaces); each is measured against Sean's hand boxes in FINDINGS.md.
"""
import numpy as np
from scipy import ndimage as ndi

P = dict(
    band=0.85,          # rows looked at either side of the step (sp): a head is about one space tall
    stem_run=1.25,      # a vertical run longer than this is a stem (or a barline), not a head
    at_step=0.40,       # the head's ink centre must lie within this of the step (sp) -- a step is 0.5 sp
    w_lo=0.75, w_hi=1.30, h_lo=0.70, h_hi=1.30,   # head size against the plate's own head size (w0, h0)
    black_fill=0.55,
    edge_max=9.0,       # OFF (tried at 0.80: refused 126 heads, uppers worse; FINDINGS);      # no edge of a head lies further than this from its step (sp): more is a stem stub, slur or other mark
    reach=0.55,         # a head reaches about half a space past its step; further, toward a neighbour, is the neighbour's
    bridge=0.35,        # a gap in a line row shorter than this between two touched columns is the head's own
    hollow_white=0.10, black_white=0.07,   # white inside the head's oval
    thin=0.17,          # half the width of a stroke that is not head (sp): stems, slur ends, joins    # a black head fills at least this of its box
)


def local_lines(ink, x, ys, sp, x_excl=None):
    """the five line centres read on columns 1.5-4 sp either side of x (never under the head) -- 2.505 trace.py, unchanged"""
    H, Wd = ink.shape
    cols = [c for c in list(range(int(x - 4 * sp), int(x - 1.5 * sp))) + list(range(int(x + 1.5 * sp), int(x + 4 * sp)))
            if 0 <= c < Wd and not (x_excl and x_excl[0] - 2 <= c <= x_excl[1] + 2)]
    out = []
    for y in ys:
        lo, hi = max(0, int(y - 0.6 * sp)), int(y + 0.6 * sp) + 1
        prof = ink[lo:hi][:, cols].mean(axis=1) if cols else None
        if prof is None or prof.max() < 0.5:
            out.append(float(y)); continue
        sel = prof >= 0.6 * prof.max()
        r = np.arange(lo, hi)[sel]
        out.append(float(np.average(r, weights=prof[sel])))
    return out


def all_lines(LL, reach=6):
    """the staff's five lines plus where ledger lines would sit, `reach` either side (a ledger line with no ink erases nothing)"""
    sp = (LL[4] - LL[0]) / 4.0
    return [LL[0] - k * sp for k in range(reach, 0, -1)] + list(LL) + [LL[4] + k * sp for k in range(1, reach + 1)]


def _vruns(a):
    """length of the vertical ink run through each pixel"""
    H, W = a.shape
    out = np.zeros(a.shape, np.int32)
    for c in range(W):
        col = a[:, c]
        if not col.any():
            continue
        lab, n = ndi.label(col)
        if n:
            sizes = np.bincount(lab)
            out[:, c] = np.where(col, sizes[lab], 0)
    return out


def head_ink(ink, cx, yt, sp, lines, t, half_w=1.6, half_h=1.6):
    """the window round (cx, yt) with bare line pixels and stems taken away.  Returns (mask, x0, y0)."""
    H, W = ink.shape
    x0, x1 = max(0, int(cx - half_w * sp)), min(W, int(cx + half_w * sp) + 1)
    y0, y1 = max(0, int(yt - half_h * sp)), min(H, int(yt + half_h * sp) + 1)
    a = ink[y0:y1, x0:x1].copy()
    keep = a.copy()
    tb = max(1.0, t / 2.0 + 0.75)
    for ly in lines:
        r0, r1 = int(np.floor(ly - tb)) - y0, int(np.ceil(ly + tb)) - y0
        if r1 < 0 or r0 >= a.shape[0]:
            continue
        r0c, r1c = max(0, r0), min(a.shape[0] - 1, r1)
        above = a[r0c - 1] if r0c - 1 >= 0 else np.zeros(a.shape[1], bool)
        below = a[r1c + 1] if r1c + 1 < a.shape[0] else np.zeros(a.shape[1], bool)
        touch = above | below
        # a column's line pixels stay only where some stroke leaves the line in that column (or its neighbours: a rim is curved)
        touch = ndi.binary_dilation(touch, iterations=1)
        # a short gap between two touching columns is the head's own (a hollow head's slit, a rim the line runs along): kept
        g = max(2, int(round(P['bridge'] * sp)))
        touch = ndi.binary_closing(np.pad(touch, g), structure=np.ones(g, bool))[g:-g] | touch
        for r in range(r0c, r1c + 1):
            keep[r] &= touch
    # stems: long vertical runs, cut where they leave the head's rows
    # (a vertical opening finds the stroke; widened 2 px each side so its ragged edge goes with it)
    L_ = max(3, int(round(P['stem_run'] * sp)))
    stem = ndi.binary_opening(keep, structure=np.ones((L_, 1), bool))
    stem = ndi.binary_dilation(stem, structure=np.ones((1, 5), bool))
    rows = np.arange(a.shape[0])[:, None] + y0
    off = np.abs(rows - yt) > 0.5 * sp
    keep &= ~(stem & off)
    return keep, x0, y0


def ink_extent(comp, x0, y0, lines, t):
    """the box of the head's ink: left/right from the rows OFF the lines (a line row next to a head carries the line's own
    thickening, not head); top/bottom from all rows, but where the head only meets a line (no head ink beyond it) the edge is the
    line's centre, not its far side"""
    ys, xs = np.nonzero(comp)
    tb = max(1.0, t / 2.0 + 0.75)
    onl = np.zeros(comp.shape[0], bool)
    for ly in lines:
        a, b = int(np.floor(ly - tb)) - y0, int(np.ceil(ly + tb)) - y0
        onl[max(0, a):max(0, min(comp.shape[0], b + 1))] = True
    off = ~onl[ys]
    xs_ = xs[off] if off.sum() >= 0.3 * len(xs) else xs
    bx0, bx1 = xs_.min() + x0, xs_.max() + x0 + 1
    by0, by1 = ys.min() + y0, ys.max() + y0 + 1
    for ly in lines:
        if abs(by0 - ly) <= tb + 0.5 and ly < (by0 + by1) / 2:
            by0 = int(round(ly))
        if abs(by1 - 1 - ly) <= tb + 0.5 and ly > (by0 + by1) / 2:
            by1 = int(round(ly)) + 1
    return bx0, bx1, by0, by1


def _junction(comp, y0, yt, sp, sgn, fallback):
    """where two stacked heads' rims meet: the row of least head ink between this head's step and its neighbour's (a third: one
    space away), searched from 0.25 to 0.75 sp off the step; the shared rim row belongs to both boxes.  No clear narrowing: fallback"""
    prof = comp.sum(axis=1).astype(float)
    rows = [int(round(yt + sgn * f * sp)) - y0 for f in np.arange(0.25, 0.76, 0.05)]
    rows = sorted(set(r for r in rows if 0 <= r < len(prof)))
    if not rows:
        return fallback
    v = [prof[r] for r in rows]
    i = int(np.argmin(v))
    if v[i] > 0.7 * prof.max():
        return fallback
    return rows[i] + y0


def _comp_at(m, x0, y0, cx, yt, sp, band):
    """components of the head's rows; the one at (cx, yt): holding it, or the nearest with ink within 0.6 sp"""
    r0 = max(0, int(yt - band * sp) - y0)
    r1 = min(m.shape[0], int(yt + band * sp) + 1 - y0)
    b = np.zeros_like(m)
    b[r0:r1] = m[r0:r1]
    lab, n = ndi.label(b, structure=np.ones((3, 3)))
    if not n:
        return None, lab, (r0, r1)
    best, bd = None, None
    for i, sl in enumerate(ndi.find_objects(lab), 1):
        ys, xs = np.nonzero(lab[sl] == i)
        if len(ys) < 0.05 * sp * sp:
            continue
        ys = ys + sl[0].start + y0; xs = xs + sl[1].start + x0
        inside = (xs.min() - 1 <= cx <= xs.max() + 1) and (ys.min() - 1 <= yt <= ys.max() + 1)
        d = 0.0 if inside else float(np.min(np.hypot(xs - cx, ys - yt)))
        if d <= 0.6 * sp and (bd is None or d < bd):
            best, bd = i, d
    return best, lab, (r0, r1)


def cut_head(ink, cx, yt, sp, LL, t, hollow, mates=(), size=None, pos=None):
    """Cut one head.  ink: bool page raster; (cx, yt): where to look (x from wherever, y = the truth step on the local lines);
    LL: the five local lines; t: line thickness px; hollow: the truth says hollow; mates: steps (relative, +1 = one step DOWN) of the
    other heads printed at the same onset on this staff; size: (w0, h0) plate head size in px, None on the sizing pass.
    Returns dict(ok, why, box=[x0,y0,x1,y1] page px, centre_pos, ...)."""
    lines = all_lines(LL)
    m, x0, y0 = head_ink(ink, cx, yt, sp, lines, t)
    i, lab, (r0, r1) = _comp_at(m, x0, y0, cx, yt, sp, P['band'])
    if i is None:
        return dict(ok=False, why='no_ink_at_step')
    comp = lab == i
    # the head is the solid of its ink (hole filled); a stroke thinner than about a third of a space (stem, slur end, barline stub,
    # the ink that joins it to a beam or an accidental) is not head: open the solid with a disc that thin strokes cannot hold,
    # keep the opened piece at the step, and take back the head's own ink inside it
    rr = max(1, int(round(P['thin'] * sp)))
    yy_, xx_ = np.mgrid[-rr:rr + 1, -rr:rr + 1]
    disc = (yy_ ** 2 + xx_ ** 2) <= rr * rr
    solid = ndi.binary_fill_holes(ndi.binary_closing(comp, structure=np.ones((3, 3)), iterations=1) | comp)
    op = ndi.binary_opening(solid, structure=disc)
    lab2, n2 = ndi.label(op)
    if n2:
        best, bd = None, None
        for j, sl in enumerate(ndi.find_objects(lab2), 1):
            ys2, xs2 = np.nonzero(lab2[sl] == j)
            ys2 = ys2 + sl[0].start + y0; xs2 = xs2 + sl[1].start + x0
            d = float(np.min(np.hypot(xs2 - cx, ys2 - yt)))
            if best is None or d < bd:
                best, bd = j, d
        if bd <= 0.6 * sp:
            comp = comp & ndi.binary_dilation(lab2 == best, structure=np.ones((3, 3)), iterations=rr + 1)
    ys, xs = np.nonzero(comp)
    bx0, bx1, by0, by1 = ink_extent(comp, x0, y0, lines, t)
    hit_top = ys.min() <= r0
    hit_bot = ys.max() >= r1 - 1
    up = [d for d in mates if d in (-1, -2)]        # a mate one/two steps ABOVE
    dn = [d for d in mates if d in (1, 2)]
    side = [d for d in mates if abs(d) == 1]
    out = dict(ok=True, why='', fused='')
    w, h = bx1 - bx0, by1 - by0
    if size is not None:
        w0, h0 = size
        # a second: the two heads sit side by side; keep the columns on this head's side of cx, width from the free side
        if w > P['w_hi'] * w0:
            if side:
                cols = comp.any(axis=0)
                xs_all = np.nonzero(cols)[0] + x0
                if cx - xs_all.min() < xs_all.max() - cx:     # free side is left
                    bx0, bx1 = xs_all.min(), xs_all.min() + int(round(w0))
                else:
                    bx1, bx0 = xs_all.max() + 1, xs_all.max() + 1 - int(round(w0))
                out['fused'] = 'second'
                sub = comp[:, bx0 - x0:bx1 - x0]
                yy = np.nonzero(sub.any(axis=1))[0]
                by0, by1 = yy.min() + y0, yy.max() + y0 + 1
                h = by1 - by0
            else:
                # heads of a run that touch (low-resolution beamed notes): split at the ink's narrowest columns either side of cx
                prof = comp.sum(axis=0).astype(float)
                cols = np.nonzero(prof)[0]
                c_ = int(round(cx)) - x0
                seg = None
                if cols.min() < c_ < cols.max():
                    sm = np.convolve(prof, np.ones(3) / 3, 'same')
                    lo_ = [c for c in range(cols.min() + 1, c_) if sm[c] <= sm[c - 1] and sm[c] <= sm[c + 1] and sm[c] < 0.5 * sm[c_]]
                    hi_ = [c for c in range(c_ + 1, cols.max()) if sm[c] <= sm[c - 1] and sm[c] <= sm[c + 1] and sm[c] < 0.5 * sm[c_]]
                    a_ = lo_[-1] + 1 if lo_ else cols.min(); b_ = hi_[0] if hi_ else cols.max() + 1
                    if P['w_lo'] * w0 <= b_ - a_ <= P['w_hi'] * w0:
                        seg = (a_, b_)
                if seg is None:
                    return dict(ok=False, why='too_wide', box=[bx0, by0, bx1, by1])
                comp = comp.copy(); comp[:, :seg[0]] = False; comp[:, seg[1]:] = False
                bx0, bx1, by0, by1 = ink_extent(comp, x0, y0, lines, t)
                h = by1 - by0
                out['fused'] = 'split_at_narrowest'
        # a third: rims fuse top or bottom.  A head reaches about half a space past its step; ink running on past 0.55 sp toward a
        # neighbour the truth puts there is that neighbour's: the shared edge is the narrowest ink row between the two steps (the
        # midpoint split, as Sean's pairs meet, and an edge limit were tried and lost more than they gained: FINDINGS)
        reach = P['reach'] * sp
        if by0 < yt - reach and up:
            by0 = _junction(comp, y0, yt, sp, -1, int(round(yt - 0.5 * sp))); out['fused'] = (out['fused'] + ' above').strip()
        if by1 > yt + reach and dn:
            by1 = _junction(comp, y0, yt, sp, +1, int(round(yt + 0.5 * sp))) + 1; out['fused'] = (out['fused'] + ' below').strip()
        h = by1 - by0
        if by0 < yt - P['edge_max'] * sp or by1 > yt + P['edge_max'] * sp:
            return dict(ok=False, why='ink_past_head', box=[bx0, by0, bx1, by1])
        if h > P['h_hi'] * h0 or (hit_top and not up) or (hit_bot and not dn):
            return dict(ok=False, why='too_tall', box=[bx0, by0, bx1, by1])
        w, h = bx1 - bx0, by1 - by0
        if w < P['w_lo'] * w0:
            return dict(ok=False, why='too_narrow', box=[bx0, by0, bx1, by1])
        if h < P['h_lo'] * h0:
            return dict(ok=False, why='too_short', box=[bx0, by0, bx1, by1])
    cy = (by0 + by1) / 2.0
    if abs(cy - yt) > P['at_step'] * sp:
        return dict(ok=False, why='no_ink_at_step', box=[bx0, by0, bx1, by1])
    # hollow or black, from the ink inside the box (the bare lines already taken away)
    sub = m[by0 - y0:by1 - y0, bx0 - x0:bx1 - x0]
    filled = ndi.binary_fill_holes(sub)
    hole = int((filled & ~sub).sum())
    # a hole the line cut in two is opened by taking the bare line away, so one closed white is expected; some plates leave it open
    # against the line: count white inside the box's middle as the second witness
    ih, iw = sub.shape
    core = sub[int(ih * 0.3):int(np.ceil(ih * 0.7)), int(iw * 0.3):int(np.ceil(iw * 0.7))]
    core_fill = float(core.mean()) if core.size else 1.0
    fill = float(sub.mean()) if sub.size else 0.0
    out.update(box=[int(bx0), int(by0), int(bx1), int(by1)], hole=hole, core_fill=round(core_fill, 2), fill=round(fill, 2),
               centre_off=(cy - yt) / sp)
    # hollow or black: the white inside the head's own oval (80% of the box, the RAW print, lines included).  On Litolff the hole is
    # a slit open to the staff line, so a closed hole is not asked for; measured on the three pages: black <= 0.06, hollow >= 0.10
    raw = ink[by0:by1, bx0:bx1]
    hh_, ww_ = raw.shape
    yy, xx = np.mgrid[0:hh_, 0:ww_]
    oval = ((yy + .5 - hh_ / 2) / (hh_ / 2 * 0.8)) ** 2 + ((xx + .5 - ww_ / 2) / (ww_ / 2 * 0.8)) ** 2 <= 1
    white = float(1 - raw[oval].mean()) if oval.any() else 0.0
    out['white'] = round(white, 3)
    if size is not None:
        if hollow and white < P['hollow_white']:
            out.update(ok=False, why='hollow_no_white' if white <= P['black_white'] else 'kind_unclear')
        elif not hollow and white > P['black_white']:
            out.update(ok=False, why='black_has_white' if white >= P['hollow_white'] else 'kind_unclear')
    return out
