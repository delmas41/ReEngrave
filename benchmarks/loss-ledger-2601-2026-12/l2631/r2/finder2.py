"""L2631 r2 THE FINDER, BY COUNTING -- outside the pipeline. No distance places a head (Sean, 12-23: the spaces between ledger lines
are not even and measurements do not work). A place is a COUNT: how many line strokes stand between the staff and the head, in
order outward, and what the last one does to the head's ink -- runs THROUGH it, TOUCHES its edge, or stands CLEAR of it.

In a musician's words (ours, from his rulings in page-facts section 3):
  * A LINE is a thin stroke, as thin as a staff line, that sticks out past the head on BOTH sides (his: "a ledger through a head with
    stubs on both sides means the head is on it"). Each side, starting at the head's own edge, is one of: a STUB (the thin stroke
    runs out and ends in white paper, or runs on as a line to the next note), FREE (white paper at the head's edge: no line there),
    or COVERED (other ink -- a neighbouring head, a slur, a beam -- meets it at once, so that side cannot say).
  * A line runs THROUGH the head when the head's own ink stands on both sides of it; TOUCHES it when the head's ink stands on one
    side only; stands CLEAR when there is paper between.
  * Count from the staff's outer line (line 0) outward. Every line before the head stands clear of it. The head is ON the line it
    goes through, or IN THE SPACE beyond the last line it touches.
  * NEVER: a place from a distance; a line where one side is covered (it is "cannot tell", not a line and not paper); a place where
    a line could hide between the staff and the head (a stretch where neither side is free paper and no line is read), or inside the
    head (the head's rows where neither side is free and no line is read); a stem as a head; a place from the box.
Sizes from the page's own ink tell marks apart only: a line's thickness (the staff line's), the head's width for its kind."""
import numpy as np
import finder as F1
from inklib import vrun, follow


SLIDE = 0.6   # the filed staff may be slid less than a space to meet its ink at the head (a bend), never a whole space (a ledger run would fit)


def local_staff(B, lines, x, sp0, avoid, lt=None):
    """the five staff lines measured at this x. First the comb: the filed five lines slid up or down (up to a space and a half) to
    where all five fall on ink and the places a space outside the outer two do not, in columns 1 to 4 spaces left and right of the
    head (its own columns left out) -- a staff tilts and bends across a page. Then each line: in every column, the ink run nearest
    the slid line that is no thicker than two lines (a line, not a head, stem or beam lying on it); the median of their middles."""
    ys, th = [], []
    Hh, Ww = B.shape
    lt = lt or 0.25 * sp0
    cols = list(range(max(0, int(x - 4 * sp0)), max(0, int(avoid[0] - 0.5 * sp0)))) + list(range(min(Ww, int(avoid[1] + 0.5 * sp0)), min(Ww, int(x + 4 * sp0))))
    cols = np.array(cols)
    if len(cols) == 0: return [float(v) for v in lines], [None] * 5
    sub = B[:, cols].mean(axis=1)
    def at(y):
        y = int(round(y)); h = max(1, int(lt / 2))
        return float(sub[max(0, y - h):y + h + 1].max()) if 0 <= y < Hh else 0.0
    best = None
    for s in range(-int(SLIDE * sp0), int(SLIDE * sp0) + 1):
        on = min(at(y + s) for y in lines)
        off = max(at(lines[0] + s - sp0), at(lines[-1] + s + sp0))
        sc = on - off
        if best is None or sc > best[0] + 1e-9 or (abs(sc - best[0]) <= 1e-9 and abs(s) < abs(best[1])): best = (sc, s)
    shift = best[1] if best and best[0] > 0.2 else 0
    for y0f in lines:
        y = y0f + shift
        y0, y1 = int(y - 0.4 * sp0), int(y + 0.4 * sp0) + 1
        mids, ths = [], []
        for c in cols:
            col = B[y0:y1, c]
            idx = np.where(col)[0]
            if not len(idx): continue
            runs = []; s0 = idx[0]; pv = idx[0]
            for v in idx[1:]:
                if v != pv + 1: runs.append((s0, pv)); s0 = v
                pv = v
            runs.append((s0, pv))
            runs = [r for r in runs if r[0] > 0 and r[1] < len(col) - 1 and (r[1] - r[0] + 1) <= 2 * lt + 1]
            if not runs: continue
            r = min(runs, key=lambda r: abs(y0 + (r[0] + r[1]) / 2.0 - y))
            mids.append(y0 + (r[0] + r[1]) / 2.0); ths.append(r[1] - r[0] + 1)
        if len(mids) < 5:
            ys.append(float(y)); th.append(None); continue
        ys.append(float(np.median(mids))); th.append(float(np.median(ths)))
    return ys, th


def count_holes(B, rows, ka, kb, raw, hl, hr, stem, W, H):
    """the holes of hollow heads in the ink rows ka..kb across the head's columns: white areas closed on every side by ink, big
    enough to be a head's hole (a share of a head's area); a line's ink lying across a hole (paper right above and below it in that
    column) is lifted first, so a hole a line runs through counts once"""
    import cv2
    lo, hi = sorted((int(rows[ka]), int(rows[kb])))
    x0 = int(hl - 0.1 * W); x1 = int(hr + 0.1 * W) + 1
    sub = B[lo:hi + 1, x0:x1].copy()
    for b in raw:
        ya, yb = sorted((int(rows[b[0]]), int(rows[b[1]])))
        ya -= 1; yb += 1
        if yb < lo or ya > hi: continue
        for x in range(x0, x1):
            above = ya - 1; below = yb + 1
            if 0 <= above < B.shape[0] and 0 <= below < B.shape[0] and not B[above, x] and not B[below, x]:
                for y in range(max(ya, lo), min(yb, hi) + 1): sub[y - lo, x - x0] = False
    wht = (~sub).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(wht, connectivity=4)
    hs = 0
    for i in range(1, n):
        x, y, w, h, a = st[i]
        if x == 0 or y == 0 or x + w >= wht.shape[1] or y + h >= wht.shape[0]: continue
        if a >= HOLE_MIN * W * H: hs += 1
    return hs


def side_at(B, y, edge, step, lt, W, stem):
    """what row y holds on one side of the head, walking outward from the head's own edge column `edge` (the median of its rows'
    ends). Returns (kind, reach): 'stub' -- a thin stroke reaches past the head's edge by a stub's length (a share of the head's
    width); 'free' -- paper before that; 'covered' -- thick ink (not a stem crossing) stands there. reach = how far the ink runs past
    the edge (columns), for the record."""
    Wd = B.shape[1]; tmax = 2 * lt + 1; smin = STUB_MIN * W
    x = int(edge) - step          # one column inside the head's edge
    o = -1                        # columns past the edge
    seen_thin = False
    while True:
        x += step; o += 1
        if not (0 <= x < Wd): return "covered", o
        if x in stem:
            o = -1; continue      # the stem stands at the head's edge: measure from its far side
        if not B[y, x]:
            if o < smin: return "free", o
            return "stub", o
        L = vrun(B, y, x)[0]
        if L > tmax:
            if o < 0 or (not seen_thin and o < smin): continue      # the head's own ink, a little past its median edge
            # thick ink past the edge: a stem-like crossing (narrow) after a thin start is stepped over; else another mark
            k = 0
            while 0 <= x + step * k < Wd and B[y, x + step * k] and vrun(B, y, x + step * k)[0] > tmax and k <= 2 * lt + 1: k += 1
            if seen_thin and k <= 2 * lt + 1 and 0 <= x + step * k < Wd and B[y, x + step * k]:
                x += step * (k - 1); o += k - 1; continue
            if o < smin: return "covered", o
            return "stub", o
        seen_thin = True
        if o >= smin:
            # a stub: follow it on to where it ends (for the record only)
            xe, ys, ths, why = follow(B, y, x, step, lt, maxlen=int(3 * W), cross=int(2 * lt + 1))
            return "stub", o + abs(xe - x)


STUB_MIN = 0.10
WAIST = 0.75
LIN = 1.0
HALF = 0.3          # thin ink across this share of the head's columns, between staff and head, is a stroke to account for
ACROSS = 0.6        # a line clear of the head inks (nearly) every one of the head's columns
HOLE_MIN = 0.03    # a hole of a hollow head, as a share of a head's area (a speck in a black head is smaller)
N_CUTS = (1.32, 2.2, 2.95, 3.7)   # ink height in head heights: one head, two, three... (a size telling one head from a stack; measured below)        # one head is widest where a line runs through its middle; two heads meeting at a line are narrow there     # a share of the page's head width: a thin stroke shorter than this that runs into other ink is that ink's edge


def find(B, box, lines, side, sz, debug=False):
    out = dict(ok=False)
    x0, y0, x1, y1 = box
    cx = (x0 + x1) / 2.0; cy = (y0 + y1) / 2.0
    sp0 = (lines[-1] - lines[0]) / 4.0
    Hk = sz["Hh"] if sz["kind"] == "hollow" else sz["Hb"]
    Wk = sz["Wh"] if sz["kind"] == "hollow" else sz["Wb"]
    lt = sz["lt"]
    ys, th = local_staff(B, lines, cx, sp0, (x0, x1), lt)
    sp = (ys[-1] - ys[0]) / 4.0          # a SEARCH size only (how far to look), never a place
    sign = -1 if side == "above" else 1
    edge = ys[0] if sign < 0 else ys[-1]
    H = Hk * sp; W = Wk * sp
    hl, hr, stem, why = F1.head_edges(B, box, W, H, sp)
    out.update(hl=hl, hr=hr, W=round(W, 1), sp=round(sp, 2), edge=round(edge, 1))
    if why: out["why"] = why; return out
    c = int(round((hl + hr) / 2.0))
    lim = int(0.25 * W) + (len(stem) and (max(stem) - min(stem) + 1) or 0)
    # the rows to read: from just inside the staff's outer line outward to past the box's far edge
    far = max(abs(y0 - edge), abs(y1 - edge)) + 1.0 * sp
    inner = ys[1] if sign < 0 else ys[3]          # the staff's second line from the outside: read from just inside it
    r0 = int(round(inner - sign * 2 * lt))
    rows = np.arange(r0, int(round(edge + sign * far)), sign)
    rows = rows[(rows >= 0) & (rows < B.shape[0])]
    if not len(rows): out["why"] = "off_page"; return out
    L = []; R = []
    for y in rows:
        L.append(side_at(B, int(y), int(round(hl)), -1, lt, W, stem))
        R.append(side_at(B, int(y), int(round(hr)), 1, lt, W, stem))
    kl = [a[0] for a in L]; kr = [a[0] for a in R]
    # line bands: consecutive rows with a stub on BOTH sides, no thicker than a line
    # or: a thin stroke running right across the head's own columns, clear of the head (a ledger between the staff and the head --
    # it need not stick out on both sides by a stub to be a line, since no head ink is there to be mistaken for it)
    tmax_ = 2 * lt + 1
    cols_ = [x for x in range(int(np.floor(hl)), int(np.ceil(hr)) + 1) if x not in stem and 0 <= x < B.shape[1]]
    def across(y):
        n_in = 0; n_thick = 0; run_t = 0; best_t = 0
        for x in cols_:
            if not B[y, x]: run_t = 0; continue
            if vrun(B, y, x)[0] > tmax_:
                n_thick += 1; run_t += 1; best_t = max(best_t, run_t); continue
            run_t = 0; n_in += 1
        # thick ink only where a stem crosses (one narrow run); the rest of the head's columns thin ink
        if best_t > tmax_ or n_thick > best_t: return False
        return n_in >= ACROSS * (len(cols_) - n_thick)
    acr = [across(int(y)) for y in rows]
    is_line = [(kl[i] == "stub" and kr[i] == "stub") or (acr[i] and (kl[i] == "stub" or kr[i] == "stub")) for i in range(len(rows))]
    bands = []
    i = 0
    while i < len(rows):
        if is_line[i]:
            j = i
            while j + 1 < len(rows) and is_line[j + 1]: j += 1
            bands.append([i, j]); i = j + 1
        else: i += 1
    thick_bands = [b for b in bands if (b[1] - b[0] + 1) > 2 * lt + 1]
    bands = [b for b in bands if (b[1] - b[0] + 1) <= 2 * lt + 1]
    # the head's ink: its own columns (the stem's left out), rows outside the line bands
    hc = [x for x in range(int(np.floor(hl)), int(np.ceil(hr)) + 1) if x not in stem]
    # a line's own ink is a little thicker where it meets the head than at its stubs: its zone is the band widened by half a line
    ex = int(np.ceil(lt / 2.0))
    raw = [list(b) for b in bands]
    bands = [[max(0, b[0] - ex), min(len(rows) - 1, b[1] + ex)] for b in bands]
    inband = np.zeros(len(rows), bool)
    for b in bands: inband[b[0]:b[1] + 1] = True
    def head_ink(y):
        """does row y hold head ink in the head's own columns? A lone narrow stroke at one edge of the head's columns is a stem
        passing (the head's own stem, or a neighbour's), not head ink; a hollow head's two walls stand at BOTH edges."""
        seg = B[int(y), hc]
        idx = np.where(seg)[0]
        if not len(idx): return False
        runs = []; s0 = idx[0]; pv = idx[0]
        for v in idx[1:]:
            if v != pv + 1: runs.append((s0, pv)); s0 = v
            pv = v
        runs.append((s0, pv))
        nar = 2 * lt + 1; e = 2 * lt + 1; n_ = len(hc)
        at_l = [r for r in runs if r[1] - r[0] + 1 <= nar and r[0] <= e]
        at_r = [r for r in runs if r[1] - r[0] + 1 <= nar and r[1] >= n_ - 1 - e]
        if len(runs) == 1 and (at_l or at_r) and not (at_l and at_r): return False
        return True
    hink = np.array([head_ink(y) for y in rows])
    # a line could hide where, row after row, neither side of the head is free paper and no line is read
    def hidden(a, b):
        z = []
        for k in range(a, b + 1):
            if inband[k]: continue
            if kl[k] != "free" and kr[k] != "free": z.append(k)
        runs = 0; best = 0
        for k in range(a, b + 1):
            runs = runs + 1 if k in z else 0; best = max(best, runs)
        return best >= max(2, int(lt))

    # the head's blob: from the box's middle row (the box says WHICH ink is ours), outward and inward over head ink, crossing a line
    # band only where head ink stands right on its other side
    k_mid = int(round(sign * (cy - rows[0])))
    if not (0 <= k_mid < len(rows)) or not (hink[k_mid] or inband[k_mid]):
        out["why"] = "box_middle_on_paper"; return out
    def grow(k, d):
        while 0 <= k + d < len(rows):
            n = k + d
            if hink[n] and not inband[n]: k = n; continue
            if inband[n]:
                m = n
                while 0 <= m + d < len(rows) and inband[m + d]: m += d
                if 0 <= m + d < len(rows) and hink[m + d] and not inband[m + d]: k = m + d; continue
            break
        return k
    ka, kb = grow(k_mid, -1), grow(k_mid, +1)
    # the staff's inside is not this finder's business: the ink is read no further in than the staff's second line
    if bands and ka < bands[0][0] and k_mid > bands[0][1]: ka = bands[0][0]
    if inband[ka] or inband[kb]:
        pass
    out["head_rows"] = [float(rows[ka]), float(rows[kb])]
    # the staff's two outer lines must be read at the head: line -1 (inside) and line 0 (the outer line)
    if len(bands) < 2 or bands[0][0] > int(3 * lt) + 2:
        out["why"] = "staff_lines_not_read_at_the_head"; return out
    out["n_lines"] = len(bands) - 1
    out["lines"] = [float(rows[(b[0] + b[1]) // 2]) for b in bands]
    if debug: out["prof"] = "".join({"stub": "s", "free": ".", "covered": "#"}[a] + {"stub": "s", "free": ".", "covered": "#"}[b] + ("H" if hink[i] else " ") + ("L" if inband[i] else " ") for i, (a, b) in enumerate(zip(kl, kr))); out["stem"] = sorted(stem)[:1] + sorted(stem)[-1:] if stem else []; out["rows0"] = int(rows[0])
    # HOW MANY HEADS ARE IN THIS INK: from its height, against the page's own head height for its kind (a size that tells one head
    # from a stack, never a place)
    # the ink's height without the lines it only touches at its ends (a touching line's thickness is not head)
    ka2, kb2 = ka, kb
    while ka2 < kb2 and inband[ka2]: ka2 += 1
    while kb2 > ka2 and inband[kb2]: kb2 -= 1
    span = (kb2 - ka2 + 1) / H
    n = 1 + int(sum(span > t for t in N_CUTS))
    out["span_H"] = round(span, 2)
    # a hollow head has one hole: count the holes in the ink (a line running across a hole does not split it)
    if sz["kind"] == "hollow":
        nh = count_holes(B, rows, ka, kb, raw, hl, hr, stem, W, H)
        out["holes"] = nh
        pass                   # holes are recorded, not used: a line or a broken ring splits a hole (tried; 60 wrong on Litolff)
    out["n_heads"] = n
    # the lines INSIDE the ink (head ink on both sides) and those it only touches at its ends
    inside = []; touch_a = touch_b = None
    for bi, b in enumerate(bands):
        # inside: the head's ink stands on both sides of the line by at least a line's own thickness (more than the line's ragged
        # edge where it meets the head); else the line only touches the ink's end
        rb = raw[bi]
        if rb[0] - ka >= LIN * lt and kb - rb[1] >= LIN * lt: inside.append(bi)
        elif ka <= b[1] + 1 and rb[0] - ka < LIN * lt and kb > rb[1]: touch_a = bi
        elif kb >= b[0] - 1 and kb - rb[1] < LIN * lt and ka < rb[0]: touch_b = bi
    out["inside"] = [i - 1 for i in inside]; out["touch"] = [None if touch_a is None else touch_a - 1, None if touch_b is None else touch_b - 1]
    m = len(inside)
    if m and any(b2 - b1 != 1 for b1, b2 in zip(inside, inside[1:])):
        out["why"] = "lines_inside_not_in_order"; return out
    if m == n:
        # every head is ON a line: head i on the i-th line inside
        slots = [("on", bi) for bi in inside]
    elif m == n - 1:
        # every head IN A SPACE: the heads meet at the lines inside; the first head is in the space before the first line inside
        if m:
            first = inside[0] - 1
        else:
            if touch_a is not None: first = touch_a
            elif touch_b is not None: first = touch_b - 1
            else:
                out["why"] = "head_meets_no_line"; return out
        slots = [("space", first + i) for i in range(n)]
    else:
        out["why"] = "heads_and_lines_do_not_fit"; out["m"] = m; return out
    # q per head, counted from the outer staff line (band 1 = line 0)
    qs = [2 * (bi - 1) if kind == "on" else 2 * (bi - 1) + 1 for kind, bi in slots]
    out["qs"] = qs
    # a head in a space must meet a line (his rule); a head beyond every line meets the last one
    if slots[0][0] == "space" and m == 0 and touch_a is None and touch_b is None:
        out["why"] = "head_meets_no_line"; return out
    # which head is ours: the one whose line (or space) holds the box's middle (the box identifies, the count places)
    def where(kind, bi):
        if kind == "on": return (bands[bi][0] + bands[bi][1]) / 2.0
        if bi + 1 < len(bands): return (bands[bi][1] + bands[bi + 1][0]) / 2.0
        return bands[bi][1] + 0.5 * H
    i_t = min(range(n), key=lambda i: abs(where(*slots[i]) - k_mid))
    q = qs[i_t]
    if q < 0:
        out["why"] = "our_head_is_inside_the_staff"; out["qs"] = qs; return out
    # no line may hide between the staff and the ink, nor inside a head in a space
    # a stroke between the staff and the head that is not a read line (a stub on one side only, or thin ink across part of the
    # head's columns) may be a ledger we only half see: it can be neither counted nor ignored
    def half_seen(a, b):
        run = 0
        for k in range(a, b + 1):
            if inband[k]: run = 0; continue
            y = int(rows[k])
            thin = sum(1 for x in cols_ if B[y, x] and vrun(B, y, x)[0] <= tmax_)
            cand = kl[k] == "stub" or kr[k] == "stub" or thin >= HALF * len(cols_)
            run = run + 1 if cand else 0
            if run >= 2: return True
        return False
    if half_seen(bands[1][1] + 1, ka - 1):
        out["why"] = "a_stroke_between_staff_and_head_not_read_as_a_line"; out["q_try"] = q; return out
    if hidden(bands[1][1] + 1, ka - 1):
        out["why"] = "a_line_could_hide_between_staff_and_head"; out["q_try"] = q; return out
    if slots[i_t][0] == "space" and hidden(ka, kb):
        out["why"] = "a_line_could_hide_in_the_head"; out["q_try"] = q; return out
    out.update(ok=True, q=q, how="%s_%d_of_%d_heads_%d_lines_inside" % (slots[i_t][0], i_t, n, m))
    out["stem"] = sorted(stem)[:1] + sorted(stem)[-1:] if stem else []
    return out
