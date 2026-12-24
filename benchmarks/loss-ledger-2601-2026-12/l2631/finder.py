"""L2631 THE FINDER for a notehead beyond the staff -- OUTSIDE the pipeline, ink only (the box says only where to look).

In a musician's words (ours, from his rulings in page-facts section 3):
  * Find the head's own ink: its left and right edge are where its rows end (the stem is the narrow stroke that runs on past the
    head, and is set aside); its rows run from the staff side to the far side.
  * A LINE is ink that runs past the head's own left edge AND its right edge, thin as a line (his: "a ledger THROUGH a head, stubs on
    both sides, means the head is ON it"; a ring or the head's own cap never runs past both edges).
  * Count the printed lines from the staff outward, at the head's own place, until you reach the head's ink.
  * A line that runs through the head's middle: the head is ON it. Else the head hangs in the space beyond the last line it
    TOUCHES. A head that stands CLEAR of the last line (white between) has its own line hidden in it: it is ON the next line (ours,
    from his "there is no far note without a ledger line").
  * Heads a third apart on one stem touch each other: a stack is read as heads one line-spacing apart, the box says which is ours.
  * Never extend the staff spacing past the outer line as a witness; never count a line that is not printed; never a stem as head;
    "cannot tell" where the white is too wide for either reading, where the ink is not one head or a stack of thirds, or the
    head's edges are not found.

Sizes: staff spacing and the outer line measured at the head's x; the line thickness and the head's height and width for its kind
from the page's measured sizes (Q.PAGE_SIZE). Pixel numbers: only one-pixel raster quanta."""
import numpy as np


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
    for s in range(-int(1.5 * sp0), int(1.5 * sp0) + 1):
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


def head_edges(B, box, W, H, sp):
    """the head's own left/right edge from its ink in the box's middle rows, the stem (a narrow stroke whose ink runs on past the head
    by more than a space) set aside. Returns (hl, hr, stem_cols(set), why)"""
    x0, y0, x1, y1 = box
    h = y1 - y0
    ra, rb = int(y0 + 0.15 * h), int(y1 - 0.15 * h)
    ca, cb = int(x0 - 0.5 * W), int(x1 + 0.5 * W) + 1
    ca = max(ca, 0); cb = min(cb, B.shape[1])
    # vertical run of every column through the box's middle rows
    runlen = np.zeros(cb - ca)
    ys = int((y0 + y1) / 2)
    for i, c in enumerate(range(ca, cb)):
        col = B[:, c]
        best = 0
        for yy in range(ra, rb + 1, max(1, (rb - ra) // 6)):
            if not col[yy]: continue
            a = b = yy
            while a - 1 >= 0 and col[a - 1] and yy - a < 8 * sp: a -= 1
            while b + 1 < len(col) and col[b + 1] and b - yy < 8 * sp: b += 1
            best = max(best, b - a + 1)
        runlen[i] = best
    stem = set()
    longc = runlen >= H + 0.75 * sp
    i = 0
    while i < len(longc):
        if longc[i]:
            j = i
            while j + 1 < len(longc) and longc[j + 1]: j += 1
            grp = list(range(i, j + 1))
            if (j - i + 1) <= 0.35 * W:
                stem.update(ca + g for g in grp)
            else:   # a stack of heads with its stem: the stem is what runs on a space past the rest of the group
                med = float(np.median(runlen[i:j + 1]))
                stem.update(ca + g for g in grp if runlen[g] >= med + sp)
            i = j + 1
        else: i += 1
    lefts, rights = [], []
    bx0, bx1 = x0 + 0.3 * (x1 - x0), x1 - 0.3 * (x1 - x0)
    for y in range(ra, rb + 1):
        row = B[y, ca:cb].copy()
        for s in stem: row[s - ca] = False
        idx = np.where(row)[0]
        if not len(idx): continue
        # runs
        runs = []; s0 = idx[0]; pv = idx[0]
        for v in idx[1:]:
            if v != pv + 1: runs.append((s0, pv)); s0 = v
            pv = v
        runs.append((s0, pv))
        core = [r for r in runs if ca + r[1] >= bx0 and ca + r[0] <= bx1]
        if not core: continue
        a, b = min(r[0] for r in core), max(r[1] for r in core)
        # a hollow head's two walls: runs inside the box with a gap under half a head width
        for r in runs:
            if r[1] < a and a - r[1] <= 0.5 * W and ca + r[0] >= x0 - 0.15 * W: a = r[0]
            if r[0] > b and r[0] - b <= 0.5 * W and ca + r[1] <= x1 + 0.15 * W: b = r[1]
        lefts.append(ca + a); rights.append(ca + b)
    if len(lefts) < 3: return None, None, stem, "no_head_ink_in_the_box"
    hl, hr = float(np.median(lefts)), float(np.median(rights))
    if not (0.6 * W <= hr - hl + 1 <= 1.6 * W): return hl, hr, stem, "head_width_not_a_head"
    return hl, hr, stem, None


def find(B, box, lines, side, sz, debug=False):
    out = dict(ok=False)
    x0, y0, x1, y1 = box
    cx = (x0 + x1) / 2.0; cy = (y0 + y1) / 2.0
    sp0 = (lines[-1] - lines[0]) / 4.0
    Hk = sz["Hh"] if sz["kind"] == "hollow" else sz["Hb"]
    Wk = sz["Wh"] if sz["kind"] == "hollow" else sz["Wb"]
    ys, th = local_staff(B, lines, cx, sp0, (x0, x1), sz["lt"])
    sp = (ys[-1] - ys[0]) / 4.0
    sign = -1 if side == "above" else 1
    edge = ys[0] if sign < 0 else ys[-1]
    lt = sz["lt"]
    H = Hk * sp; W = Wk * sp
    out.update(sp=round(sp, 2), edge=round(edge, 1), H=round(H, 1), W=round(W, 1))
    # (i) the head's own left/right edge
    hl, hr, stem, why = head_edges(B, box, W, H, sp)
    out.update(hl=hl, hr=hr, stem=sorted(stem)[:1] + sorted(stem)[-1:] if stem else [])
    if why: out["why"] = why; return out
    far = max(abs(y0 - edge), abs(y1 - edge)) + 1.5 * sp
    rows = np.arange(int(round(edge)), int(round(edge + sign * far)), sign)
    rows = rows[(rows >= 0) & (rows < B.shape[0])]
    if not len(rows): out["why"] = "off_page"; return out
    c = int(round((hl + hr) / 2.0))            # the head's middle column, from its own ink
    a_, b_ = int(round(c - 0.4 * W)), int(round(c + 0.4 * W)) + 1
    keep = np.array([cc not in stem for cc in range(a_, b_)])
    core = B[rows][:, a_:b_][:, keep].mean(axis=1) if keep.any() else np.zeros(len(rows))
    Wd = B.shape[1]
    def reach(y):
        """how far ink runs along row y from the head's middle, the shorter side, as a share of half the page's head width (stem
        columns count as ink)"""
        row = B[y]
        if not (row[c] or c in stem): return 0.0
        a = c
        while a - 1 >= 0 and (row[a - 1] or (a - 1) in stem): a -= 1
        b = c
        while b + 1 < Wd and (row[b + 1] or (b + 1) in stem): b += 1
        return min(c - a, b - c) / (W / 2.0)
    # a hollow head's hole: its rows are ink only at the two walls, at the head's sides -- still the head
    la, lb = int(round(c - 0.55 * W)), int(round(c - 0.2 * W)) + 1
    ra_, rb_ = int(round(c + 0.2 * W)), int(round(c + 0.55 * W)) + 1
    lk = np.array([cc not in stem for cc in range(la, lb)]); rk = np.array([cc not in stem for cc in range(ra_, rb_)])
    wall_l = B[rows][:, la:lb][:, lk].any(axis=1) if lk.any() else np.zeros(len(rows), bool)
    wall_r = B[rows][:, ra_:rb_][:, rk].any(axis=1) if rk.any() else np.zeros(len(rows), bool)
    kind = []
    for k, y in enumerate(rows):
        if core[k] >= 0.8 and reach(int(y)) >= 1.0: kind.append("L")
        elif core[k] >= 0.2 or (sz["kind"] == "hollow" and wall_l[k] and wall_r[k]): kind.append("H")
        else: kind.append(".")
    kind = list(kind)
    # an isolated thin stroke (white on both sides, no thicker than two lines) is a line, however short
    i = 0
    while i < len(kind):
        if kind[i] != ".":
            j = i
            while j + 1 < len(kind) and kind[j + 1] != ".": j += 1
            if (j - i + 1) <= 2 * lt + 1 and i > 0 and j + 1 < len(kind):
                for k in range(i, j + 1): kind[k] = "L"
            i = j + 1
        else: i += 1
    # a blob that starts on a line: its first rows fill the head's columns at once (a line), where a head's own cap narrows to a
    # point and fills them only gradually -- those rows are the line the head touches, whatever their stubs
    i = 1
    while i < len(kind):
        if kind[i] != "." and kind[i - 1] == ".":
            n0 = 0
            while i + n0 < len(kind) and core[i + n0] >= 0.8 and n0 <= lt: n0 += 1
            if n0 >= max(2, int(lt / 2)):
                for k in range(i, i + min(n0, int(lt) + 1)):
                    if kind[k] == "H": kind[k] = "L"
            while i < len(kind) and kind[i] != ".": i += 1
        i += 1
    kind = "".join(kind)
    out["profile"] = kind if debug else None
    # bands: (type, start, end) in row index
    bands = []
    i = 0
    while i < len(kind):
        j = i
        while j + 1 < len(kind) and kind[j + 1] == kind[i]: j += 1
        bands.append([kind[i], i, j]); i = j + 1
    # a line band thicker than two line thicknesses is not a line (merged with something): call it head ink
    for bnd in bands:
        if bnd[0] == "L" and (bnd[2] - bnd[1] + 1) > 2 * lt + 1: bnd[0] = "H"
    # merge neighbours of same type after relabel
    mb = []
    for bnd in bands:
        if mb and mb[-1][0] == bnd[0]: mb[-1][2] = bnd[2]
        else: mb.append(list(bnd))
    bands = mb
    if not bands or bands[0][0] == "." or bands[0][1] > 1:
        out["why"] = "staff_line_not_at_the_head"; return out
    # blobs: runs of non-white bands; the staff line's own band starts the first
    blobs = []
    cur = []
    for bnd in bands:
        if bnd[0] == ".":
            if cur: blobs.append(cur); cur = []
        else: cur.append(bnd)
    if cur: blobs.append(cur)
    # the blob holding the box's middle (the box says which ink is ours)
    yrel = lambda k: float(rows[0] + sign * k)
    box_k = sign * (cy - rows[0])
    tgt = None
    for bi, bl in enumerate(blobs):
        if bl[0][1] - 1 <= box_k <= bl[-1][2] + 1: tgt = bi; break
    if tgt is None:
        out["why"] = "box_middle_on_white"; return out
    out["blobs"] = [[(b[0], int(b[1]), int(b[2])) for b in bl] for bl in blobs] if debug else None
    # every printed line counted outward up to the end of our blob: the staff line (row 0), each L band
    Y = [0.0]
    for bi, bl in enumerate(blobs[:tgt + 1]):
        for b in bl:
            if b[0] != "L": continue
            if bi == 0 and b is bl[0] and b[1] <= 1: continue      # the staff line's own band
            Y.append((b[1] + b[2]) / 2.0)
    out["lines"] = [round(yrel(k), 1) for k in Y]
    ds = np.diff(Y)
    if len(ds) and ((ds < 0.5 * sp).any() or (ds > 1.5 * sp).any()):
        out["why"] = "ladder_not_a_space_apart"; out["ladder"] = [round(float(v) / sp, 2) for v in ds]; return out
    D = float(np.median(ds)) if len(ds) else sp
    out["D"] = round(D / sp, 3)
    bl = blobs[tgt]
    hk = [k for b in bl if b[0] == "H" for k in range(b[1], b[2] + 1)]
    if tgt == 0:
        hk = [k for k in hk if k > 0.5 * (lt + 1)]
    if not hk:
        out["why"] = "no_head_rows_in_the_blob"; return out
    na, nb = min(hk), max(hk)
    out["head_rows"] = [round(yrel(na), 1), round(yrel(nb), 1)]
    idx_before = lambda k: max(j for j, y in enumerate(Y) if y < k)
    def stubs_at(yk):
        """is a line drawn through the head at row index yk? look just outside the head's own left and right ink edges: a thin
        stroke there (no thicker than two lines) is a stub of the line; white is a free side with no stub; thick ink is a neighbour,
        a slur or the stem covering that side"""
        yy = int(round(rows[0] + sign * yk)); res = []
        for xs in (int(round(hl - max(2, 0.05 * W))), int(round(hr + max(2, 0.05 * W)))):
            if xs in stem or not (0 <= xs < Wd): res.append("covered"); continue
            win = range(int(yy - lt), int(yy + lt) + 1)
            hit = [y for y in win if 0 <= y < B.shape[0] and B[y, xs]]
            if not hit: res.append("free"); continue
            a = hit[0]
            while a - 1 >= 0 and B[a - 1, xs]: a -= 1
            b = hit[-1]
            while b + 1 < B.shape[0] and B[b + 1, xs]: b += 1
            res.append("stub" if (b - a + 1) <= 2 * lt + 1 else "covered")
        return res
    # INNER EDGE: does the head touch the last line before it (no white between), or stand clear of it?
    j = idx_before(na)
    nxt = [jj for jj, y in enumerate(Y) if y >= na and y - na <= 1.5 * lt]
    if nxt and all(kind[k] != "." for k in range(na, int(Y[nxt[0]]))):
        j = nxt[0]
    touching = all(kind[k] != "." for k in range(int(Y[j]), na)) or Y[j] >= na
    g_on = D - H / 2.0 - lt / 2.0
    g_bey = min(D - lt, 1.5 * D - H / 2.0 - lt / 2.0)
    if touching:
        inner = {2 * j + 1}; how_in = "touches_line_%d" % j
    else:
        gap = (na - Y[j]) - 0.5 * lt
        out.update(gap_sp=round(gap / sp, 3), g_on=round(g_on / sp, 3), g_bey=round(g_bey / sp, 3))
        if gap < (g_on + g_bey) / 2.0:
            if j + 1 < len(Y):
                inner = {2 * (j + 1)}; how_in = "clear_of_line_%d_on_the_next" % j
            else:
                # clear of the line, and no further line seen: on a line hidden in the head, or in the space just past the line
                inner = {2 * j + 1, 2 * (j + 1)}; how_in = "clear_of_line_%d_next_not_seen" % j
        elif gap < g_bey + D / 4.0:
            # as wide as the white a line at the head's own edge would leave, if that line went unseen: on the next line, or in the
            # space beyond it
            inner = {2 * (j + 1), 2 * (j + 1) + 1}; how_in = "clear_of_line_%d_wide" % j
        else:
            inner = set(); how_in = "white_too_wide_a_line_not_seen"
    # OUTER EDGE: how far past the last line does the head's ink run? Half a head: the line is THROUGH it; a whole head: the line
    # is at its near edge (the space beyond); only its cap: the line touches its far side (the space before)
    after_line = bl[-1][0] == "L" and bl[-1][1] > nb
    jl = idx_before(nb + 0.5)
    through_line = False
    if after_line:
        outer = {2 * (len(Y) - 1) - 1}; how_out = "touches_line_beyond"
    else:
        o = nb - Y[jl]
        out["over_sp"] = round(o / sp, 3)
        if o < H / 4.0 and jl > 0:
            outer = {2 * jl - 1}; how_out = "cap_past_line_%d" % jl
        elif o < H / 2.0 + D / 4.0:
            outer = {2 * jl}; how_out = "line_%d_through" % jl; through_line = jl > 0
        elif o < H / 2.0 + 3.0 * D / 4.0:
            outer = {2 * jl + 1}; how_out = "space_beyond_line_%d" % jl
        elif o < H / 2.0 + 1.25 * D:
            # resting in the space beyond the line, or ON a line hidden in the head: the line would show as stubs beside the head
            st_ = stubs_at(Y[jl] + D)
            out["stubs"] = st_
            if "stub" in st_:
                outer = {2 * jl + 2}; how_out = "on_hidden_line_%d_stubs_seen" % (jl + 1)
            elif "free" in st_:
                outer = {2 * jl + 1}; how_out = "space_beyond_%d_no_stub_on_a_free_side" % jl
            else:
                outer = set(); how_out = "space_or_hidden_line_sides_covered"
        else:
            outer = set(); how_out = "far_edge_too_far_a_line_not_seen"
    out.update(inner=sorted(inner), outer=sorted(outer), how_in=how_in, how_out=how_out)
    if inner == {1} and outer == {0}:
        # in the first space or ON the outer staff line? how far the head's ink reaches back inside the staff, past the line
        inw = 0
        while inw < 1.2 * sp:
            ry = int(round(edge - sign * (0.5 * lt + 1 + inw)))
            if not (0 <= ry < B.shape[0]): break
            if B[ry, a_:b_][keep].mean() < 0.2: break
            inw += 1
        inward = (0.5 * lt + inw) / sp
        out["inward_sp"] = round(inward, 3)
        if inward >= H / 2.0 / sp - D / 4.0 / sp: out["why"] = "on_the_outer_staff_line"; return out
        outer = {1}; how_out = "space_beyond_staff_by_inward_reach"
    if through_line and len(outer) == 1:
        qo = next(iter(outer))
        if inner == {qo - 1} and (nb - na) < H + D / 2.0:
            # a printed line runs through the head's middle (ink half a head past it): the head is ON it (his rule); the cap reaching
            # back to the line before is heavy ink, not a head in that space
            inner = {qo}; how_in += ":cap_reaches_back,line_through_decides"
    if not inner and not outer:
        out["why"] = "neither_edge_reads"; return out
    if not inner or not outer:
        out["why"] = "one_edge_only:" + (how_in if not inner else how_out); return out
    pairs = [(a, b) for a in inner for b in outer if b >= a and (b - a) % 2 == 0]
    ones = [p for p in pairs if p[0] == p[1]]
    if len(ones) == 1: q_in, q_out = ones[0]
    elif not ones and len(pairs) == 1: q_in, q_out = pairs[0]
    else:
        out["why"] = "inner_and_outer_edges_disagree" if not pairs else "edges_leave_two_places"; return out
    n = (q_out - q_in) // 2 + 1
    span = nb - na + 1
    out["span_sp"] = round(span / sp, 3)
    if abs(span - (H + (n - 1) * D)) >= D / 2.0:
        # the heads' ink does not span what n heads a third apart would: the count of heads (or a line) is wrong
        out["why"] = "heads_span_does_not_fit_%d" % n; out["q_in"] = q_in; out["q_out"] = q_out; return out
    def centre(qq):
        if qq % 2 == 0 and qq // 2 < len(Y): return Y[qq // 2]
        jj = qq // 2
        if jj + 1 < len(Y): return (Y[jj] + Y[jj + 1]) / 2.0
        return None
    cs = [centre(q_in + 2 * i) for i in range(n)]
    if n == 1: i_t = 0
    else:
        known = [(abs(cc - box_k), i) for i, cc in enumerate(cs) if cc is not None]
        if cs[-1] is None: known.append((abs((nb - H / 2.0) - box_k), n - 1))
        i_t = min(known)[1]
    q = q_in + 2 * i_t
    out.update(ok=True, q=q, how=how_in + "|" + how_out, n_heads=n, i_t=i_t)
    return out
