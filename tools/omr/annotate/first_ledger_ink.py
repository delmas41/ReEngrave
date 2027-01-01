"""ROADMAP 2.635 (A): IS A NOTE AT THE STAFF'S EDGE ON THE FIRST LEDGER LINE, OR IN THE FIRST SPACE? -- read from the note's own ink.

THE RULE (a musician's words; Sean's rulings in page-facts section 3, DECISIONS 2026-10-01 / 10-28 / 12-16; the wording is ours):
a note at the staff's edge is ON THE FIRST LEDGER LINE when a short line runs through its head and shows past it; it is IN THE FIRST
SPACE when no such line is there -- the head touches the staff's outer line and nothing else. This is read from the note's own ink.
NEVER from the middle of its box (the box only says where to look). NEVER a ledger line invented: a head touching the staff's outer
line with no ledger line is an on-staff note (Sean 2026-10-01: "there is no ledger line. It is the first space above the staff").
Where the ink cannot say, the reader is SILENT, and says why -- silence never becomes an answer (CLAUDE.md rule 8).

WHERE IT COMES FROM. A port of the 2.631 round-6 finder (`benchmarks/loss-ledger-2601-2026-12/l2631/r6/finder6.py` on
`origin/lane-2.631-r6`, with its step-A head cores `r4/c4b.py`, head count `r6/count6.py`, kind from enclosed paper `r5/inkkind.py`,
head edges `finder.py`, staff-at-the-head and line stubs `r2/finder2.py`, `r2/inklib.py`) in the one configuration the 2.635 dry run
measured (its tag E1: stub reading, kind from the ink, the stem-side stub on hollow heads, no tip growth, thirds by touch with a
line-filled gap not a touch, the count carried up the stem, a line through the outermost head its own). Its round-3 head counting by
waists, its round-2 placing and the rules rounds 5-7 dropped are NOT here. Only the first-ledger question is answered
(`read_first_ledger`): any other place the finder would name is reported as silence ("the ink names another place"), never used.

SIZES are the page's own: its black / half-note head height and width in staff spaces (`Q.PAGE_SIZE`), its staff-line thickness in
pixels, the staff's spacing measured at the head's own x. The cut-offs are the finder's, each a share of those sizes; the ones with no
boundary shown on Sean's heads only SILENCE (2.631 round 6 / 7 FINDINGS "THE NUMBERS").

Pure functions: a binary page raster (True = ink), a box, the staff's five lines; no record, no flag. The caller decides what to do
with the answer.
"""
from __future__ import annotations

import os
from typing import Any, Dict, List, Optional, Sequence, Tuple

import numpy as np

# --- the finder's numbers (a share of the page's own sizes; see the module docstring) -----------------------------------------------
SLIDE = 0.6        # the filed staff may be slid less than a space to meet its ink at the head (a bend), never a whole space
STUB_MIN = 0.10    # a stub reaches past the head's edge by at least this share of a head's width
ACROSS = 0.6       # a line clear of the head inks (nearly) every one of the head's columns
HALF = 0.3         # thin ink across this share of the head's columns between staff and head is a stroke to account for
HOLE_MIN = 0.03    # a hollow head's hole, as a share of a head's area
FAR = 3.0          # how far past the box to look, in spaces (a search size, never a place)
RT = 0.5           # (kept from the finder: only guards a black head's line with head ink on one side only)
WIN = 0.2          # step A: a hollow head's columns widened by this share of its width
CMIN = 0.5         # step A: a core shorter than one head's core by more than this many spaces is a crumb
GAP = 0.5          # step A: cores closer than this many spaces are one stack
LO, HI = 0.48, 0.90   # step A count: a lump between whole heads (silences)
BLACK_BELOW = 1.0  # kind from the ink: enclosed paper under this many line-thickness squares is a black head
HOLLOW_FROM = 2.0  # ... from this many a hollow head
MAX_DEPTH = 3      # the count carried up the stem: at most this many heads in

#: the answers
LEDGER_1 = "ledger_1"
FIRST_SPACE = "first_space"

#: ROADMAP 2.727 (default ON 2026-12-31 (Sean)): the switch of `line_through_our_head`
LINE_THROUGH_HEAD_ENV = "OMR_LEDGER_LINE_THROUGH_THE_HEADS_MIDDLE"


def line_through_the_head_enabled() -> bool:
    """ROADMAP 2.727: default ON 2026-12-31 (Sean); 0/false/no/off keeps the old reader."""
    return os.environ.get(LINE_THROUGH_HEAD_ENV, "").strip().lower() not in ("0", "false", "no", "off")


def line_through_our_head(wit: Sequence[Tuple[str, int, int, str]], ours: int) -> Optional[List[Tuple[str, int, int, str]]]:
    """ROADMAP 2.727. A note at the edge of the staff is on the ledger line you can see coming out of the middle of ITS head, on both sides,
    even if the head also touches the staff or the note next to it (Sean 2026-10-04 "yes, a line through the head means it's on the line";
    the wording is ours). `wit` is what each line does to each head of the stack, (kind, head, place, how); `ours` the asked head's number.

    Asked only where those witnesses contradict each other. Returns the line witnesses alone (the touches set aside), or None = stay silent.
    NEVER where the line's ends stand at our head's top or bottom (that witness is an "edge_*", not a "through"); NEVER where they are hidden
    or unsure (`find` is silent before it asks); NEVER on a line through only the head NEXT to ours; NEVER where two lines give different
    counts."""
    if not any(w[3] == "through" and w[1] == ours for w in wit):
        return None
    lines = [w for w in wit if w[0] == "on"]
    if len(set(w[2] - 2 * w[1] for w in lines)) != 1:
        return None
    return lines


# ─────────────────────────────────────────────────────────────────────────────
# ink helpers
# ─────────────────────────────────────────────────────────────────────────────

def _vrun(B: np.ndarray, y: int, x: int) -> Tuple[int, int, int]:
    """length of the vertical ink run through (y, x); 0 on white"""
    H = B.shape[0]
    if not (0 <= y < H) or not B[y, x]:
        return 0, y, y
    a = b = y
    while a - 1 >= 0 and B[a - 1, x]:
        a -= 1
    while b + 1 < H and B[b + 1, x]:
        b += 1
    return b - a + 1, a, b


def _follow(B, y, x, step, lt, maxlen=None, cross=None):
    """follow a thin stroke from (y, x) in direction step; returns (end_x, ys, ths, why)"""
    W = B.shape[1]
    yc = float(y); xe = x; ys, ths = [], []
    gap = 0; xx = x
    tmax = 2.5 * lt + 1
    n = 0
    while True:
        xx += step; n += 1
        if not (0 <= xx < W):
            return xe, ys, ths, "edge"
        if maxlen and n > maxlen:
            return xe, ys, ths, "max"
        best = None
        for dy in range(-int(lt / 2) - 2, int(lt / 2) + 3):
            yy = int(round(yc + dy))
            if 0 <= yy < B.shape[0] and B[yy, xx]:
                L, a, b = _vrun(B, yy, xx)
                cand = (abs((a + b) / 2.0 - yc), L, a, b)
                if best is None or cand < best:
                    best = cand
        if best is None:
            gap += 1
            if gap > 1:
                return xe, ys, ths, "gap"
            continue
        _, L, a, b = best
        if L > tmax:
            if cross:
                k = 1
                while k <= cross:
                    x2 = xx + step * k
                    if not (0 <= x2 < W):
                        break
                    col = [_vrun(B, int(round(yc + dy)), x2) for dy in range(-int(lt / 2) - 1, int(lt / 2) + 2)]
                    col = [c for c in col if c[0] > 0]
                    if col and min(c[0] for c in col) <= tmax:
                        break
                    k += 1
                if k <= cross and (0 <= xx + step * k < W):
                    xx = xx + step * (k - 1); gap = 0
                    continue
            return xe, ys, ths, "thick"
        gap = 0; xe = xx; yc = 0.7 * yc + 0.3 * (a + b) / 2.0; ys.append((a + b) / 2.0); ths.append(L)


def _runs_of(idx) -> List[Tuple[int, int]]:
    if not len(idx):
        return []
    out = []; s0 = idx[0]; pv = idx[0]
    for v in idx[1:]:
        if v != pv + 1:
            out.append((s0, pv)); s0 = v
        pv = v
    out.append((s0, pv))
    return out


def binarise(gray: np.ndarray) -> np.ndarray:
    """the page's ink, as the finder read it: Otsu's threshold on the page's own grey raster (True = ink)"""
    import cv2
    _t, bw = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    return bw < 128


# ─────────────────────────────────────────────────────────────────────────────
# the staff at the head's own x; the head's own edges; what one row holds beside the head
# ─────────────────────────────────────────────────────────────────────────────

def local_staff(B, lines, x, sp0, avoid, lt=None):
    """the five staff lines measured at this x (the filed lines slid less than a space to meet their ink beside the head, then each
    line's own ink run, no thicker than two lines, in the columns 1-4 spaces either side of the head)"""
    ys, th = [], []
    Hh, Ww = B.shape
    lt = lt or 0.25 * sp0
    cols = list(range(max(0, int(x - 4 * sp0)), max(0, int(avoid[0] - 0.5 * sp0)))) + \
        list(range(min(Ww, int(avoid[1] + 0.5 * sp0)), min(Ww, int(x + 4 * sp0))))
    cols = np.array(cols)
    if len(cols) == 0:
        return [float(v) for v in lines], [None] * 5
    sub = B[:, cols].mean(axis=1)

    def at(y):
        y = int(round(y)); h = max(1, int(lt / 2))
        return float(sub[max(0, y - h):y + h + 1].max()) if 0 <= y < Hh else 0.0
    best = None
    for s in range(-int(SLIDE * sp0), int(SLIDE * sp0) + 1):
        on = min(at(y + s) for y in lines)
        off = max(at(lines[0] + s - sp0), at(lines[-1] + s + sp0))
        sc = on - off
        if best is None or sc > best[0] + 1e-9 or (abs(sc - best[0]) <= 1e-9 and abs(s) < abs(best[1])):
            best = (sc, s)
    shift = best[1] if best and best[0] > 0.2 else 0
    for y0f in lines:
        y = y0f + shift
        y0, y1 = int(y - 0.4 * sp0), int(y + 0.4 * sp0) + 1
        mids, ths = [], []
        for c in cols:
            col = B[y0:y1, c]
            idx = np.where(col)[0]
            if not len(idx):
                continue
            runs = _runs_of(idx)
            runs = [r for r in runs if r[0] > 0 and r[1] < len(col) - 1 and (r[1] - r[0] + 1) <= 2 * lt + 1]
            if not runs:
                continue
            r = min(runs, key=lambda r: abs(y0 + (r[0] + r[1]) / 2.0 - y))
            mids.append(y0 + (r[0] + r[1]) / 2.0); ths.append(r[1] - r[0] + 1)
        if len(mids) < 5:
            ys.append(float(y)); th.append(None)
            continue
        ys.append(float(np.median(mids))); th.append(float(np.median(ths)))
    return ys, th


def head_edges(B, box, W, H, sp):
    """the head's own left / right edge from its ink in the box's middle rows, the stem (a narrow stroke whose ink runs on past the
    head by more than a space) set aside. Returns (hl, hr, stem_cols, why)"""
    x0, y0, x1, y1 = box
    h = y1 - y0
    ra, rb = int(y0 + 0.15 * h), int(y1 - 0.15 * h)
    ca, cb = int(x0 - 0.5 * W), int(x1 + 0.5 * W) + 1
    ca = max(ca, 0); cb = min(cb, B.shape[1])
    runlen = np.zeros(cb - ca)
    for i, c in enumerate(range(ca, cb)):
        col = B[:, c]
        best = 0
        for yy in range(ra, rb + 1, max(1, (rb - ra) // 6)):
            if not col[yy]:
                continue
            a = b = yy
            while a - 1 >= 0 and col[a - 1] and yy - a < 8 * sp:
                a -= 1
            while b + 1 < len(col) and col[b + 1] and b - yy < 8 * sp:
                b += 1
            best = max(best, b - a + 1)
        runlen[i] = best
    stem = set()
    longc = runlen >= H + 0.75 * sp
    i = 0
    while i < len(longc):
        if longc[i]:
            j = i
            while j + 1 < len(longc) and longc[j + 1]:
                j += 1
            grp = list(range(i, j + 1))
            if (j - i + 1) <= 0.35 * W:
                stem.update(ca + g for g in grp)
            else:
                med = float(np.median(runlen[i:j + 1]))
                stem.update(ca + g for g in grp if runlen[g] >= med + sp)
            i = j + 1
        else:
            i += 1
    lefts, rights = [], []
    bx0, bx1 = x0 + 0.3 * (x1 - x0), x1 - 0.3 * (x1 - x0)
    for y in range(ra, rb + 1):
        row = B[y, ca:cb].copy()
        for s in stem:
            row[s - ca] = False
        idx = np.where(row)[0]
        if not len(idx):
            continue
        runs = _runs_of(idx)
        core = [r for r in runs if ca + r[1] >= bx0 and ca + r[0] <= bx1]
        if not core:
            continue
        a, b = min(r[0] for r in core), max(r[1] for r in core)
        for r in runs:
            if r[1] < a and a - r[1] <= 0.5 * W and ca + r[0] >= x0 - 0.15 * W:
                a = r[0]
            if r[0] > b and r[0] - b <= 0.5 * W and ca + r[1] <= x1 + 0.15 * W:
                b = r[1]
        lefts.append(ca + a); rights.append(ca + b)
    if len(lefts) < 3:
        return None, None, stem, "no_head_ink_in_the_box"
    hl, hr = float(np.median(lefts)), float(np.median(rights))
    if not (0.6 * W <= hr - hl + 1 <= 1.6 * W):
        return hl, hr, stem, "head_width_not_a_head"
    return hl, hr, stem, None


def side_at(B, y, edge, step, lt, W, stem):
    """what row y holds on one side of the head, walking out from the head's own edge column: 'stub' (a thin stroke runs past the
    edge by a stub's length), 'free' (paper first), 'covered' (other, thick ink there)"""
    Wd = B.shape[1]; tmax = 2 * lt + 1; smin = STUB_MIN * W
    x = int(edge) - step
    o = -1
    seen_thin = False
    while True:
        x += step; o += 1
        if not (0 <= x < Wd):
            return "covered", o
        if x in stem:
            o = -1
            continue
        if not B[y, x]:
            if o < smin:
                return "free", o
            return "stub", o
        L = _vrun(B, y, x)[0]
        if L > tmax:
            if o < 0 or (not seen_thin and o < smin):
                continue
            k = 0
            while 0 <= x + step * k < Wd and B[y, x + step * k] and _vrun(B, y, x + step * k)[0] > tmax and k <= 2 * lt + 1:
                k += 1
            if seen_thin and k <= 2 * lt + 1 and 0 <= x + step * k < Wd and B[y, x + step * k]:
                x += step * (k - 1); o += k - 1
                continue
            if o < smin:
                return "covered", o
            return "stub", o
        seen_thin = True
        if o >= smin:
            xe, ys, ths, why = _follow(B, y, x, step, lt, maxlen=int(3 * W), cross=int(2 * lt + 1))
            return "stub", o + abs(xe - x)


# ─────────────────────────────────────────────────────────────────────────────
# step A: the heads' solid cores along the stem; how many heads; black or hollow from enclosed paper
# ─────────────────────────────────────────────────────────────────────────────

def measure_cores(B, box, lines, side, kind, sz) -> Dict[str, Any]:
    """the heads' CORES (the ink in the head's own columns, a hollow ring's hole filled, every stroke thinner than two line
    thicknesses worn away) and which of them form one stack at our head"""
    import cv2
    x0, y0, x1, y1 = box
    sp0 = (lines[-1] - lines[0]) / 4.0
    lt = sz["lt"]
    Hk = sz["Hh"] if kind == "hollow" else sz["Hb"]
    Wk = sz["Wh"] if kind == "hollow" else sz["Wb"]
    cx = (x0 + x1) / 2.0; cy = (y0 + y1) / 2.0
    ys, _ = local_staff(B, lines, cx, sp0, (x0, x1), lt)
    sp = (ys[-1] - ys[0]) / 4.0
    H = Hk * sp; W = Wk * sp
    hl, hr, stem, why = head_edges(B, box, W, H, sp)
    out: Dict[str, Any] = dict(sp=sp, H=H, W=W, lt=lt, ys=ys)
    if why:
        out["why"] = why
        return out
    D = int(2 * lt + 1)
    win = WIN
    if D % 2 == 0:
        D += 1
    ya = int(min(y0, ys[0]) - 4 * sp); yb = int(max(y1, ys[-1]) + 4 * sp)
    ya = max(0, ya); yb = min(B.shape[0], yb)
    if kind != "hollow":
        win = 0.0
    xa = max(0, int(np.floor(hl - win * W)) - 1); xb = min(B.shape[1], int(np.ceil(hr + win * W)) + 2)
    sub = B[ya:yb, xa:xb].astype(np.uint8)
    wht = (1 - sub).astype(np.uint8)
    n, lab, stt, _ = cv2.connectedComponentsWithStats(wht, connectivity=4)
    fill = sub.copy()
    for i in range(1, n):
        x, y, w, h, a = stt[i]
        if x == 0 or y == 0 or x + w >= wht.shape[1] or y + h >= wht.shape[0]:
            continue
        if kind == "hollow" and a <= 0.8 * W * H:
            fill[lab == i] = 1
    for yy in (range(fill.shape[0]) if kind == "hollow" else []):
        idx = np.where(fill[yy])[0]
        if len(idx) >= 2:
            fill[yy, idx[0]:idx[-1] + 1] = 1
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (D, D))
    core = cv2.erode(fill, k, borderType=cv2.BORDER_CONSTANT, borderValue=0)
    nc, lc, sc, cc = cv2.connectedComponentsWithStats(core, connectivity=8)
    cores = []
    for i in range(1, nc):
        x, y, w, h, a = sc[i]
        gx0, gx1 = x + xa, x + w - 1 + xa
        ov = min(gx1, hr) - max(gx0, hl) + 1
        if ov < 0.3 * min(w, hr - hl + 1):
            continue
        if h < (H - D + 1) - CMIN * sp:
            continue
        cores.append(dict(y0=int(y + ya), y1=int(y + h - 1 + ya), x0=int(gx0), x1=int(gx1), a=int(a)))
    out.update(hl=hl, hr=hr, D=D, ncores=len(cores))
    if not cores:
        out["why"] = "no_head_core"
        return out
    cores.sort(key=lambda c: c["y0"])

    def dist(c):
        return 0 if c["y0"] <= cy <= c["y1"] else min(abs(cy - c["y0"]), abs(cy - c["y1"]))
    i0 = min(range(len(cores)), key=lambda i: dist(cores[i]))
    if dist(cores[i0]) > 0.5 * H:
        out["why"] = "no_head_core_at_the_box"
        return out
    near = set()
    for s_ in stem:
        near.update(range(s_ - 2, s_ + 3))
    hcols = np.array([x for x in range(int(np.floor(hl)), int(np.ceil(hr)) + 1) if x not in near and 0 <= x < B.shape[1]])

    def touch_rows(ya_, yb_):
        rr = range(ya_ + 1, yb_)
        p1 = sum(1 for y in rr if not B[y, hcols].any())
        allc = np.arange(int(np.floor(hl)) - 3, int(np.ceil(hr)) + 4)
        allc = allc[(allc >= 0) & (allc < B.shape[1])]
        p2 = sum(1 for y in rr if not B[y, allc].any())
        return [p1, p2]
    gap = GAP * sp
    a_ = b_ = i0
    while a_ - 1 >= 0 and cores[a_]["y0"] - cores[a_ - 1]["y1"] - 1 < gap:
        a_ -= 1
    while b_ + 1 < len(cores) and cores[b_ + 1]["y0"] - cores[b_]["y1"] - 1 < gap:
        b_ += 1
    s0, s1 = cores[a_]["y0"], cores[b_]["y1"]
    h1 = H - D + 1
    out.update(ya=int(s0 - (D // 2)), yb=int(s1 + (D // 2)), h1=h1,
               cores=[[c["y0"], c["y1"], c["x0"], c["x1"]] for c in cores], i0=i0,
               touch=[touch_rows(cores[j]["y1"], cores[j + 1]["y0"]) for j in range(len(cores) - 1)])
    return out


def _line_filled_gaps(B, m) -> Dict[str, Any]:
    """two heads touch where their OWN ink meets; a gap filled only by a line running out past the head's side (one side is enough,
    Sean 2026-10-01/05) is not the heads touching -- such a pair is not chained"""
    if not m or "touch" not in m:
        return m
    m = dict(m); m["touch"] = [list(t) for t in m["touch"]]
    hl_, hr_ = int(np.floor(m["hl"])), int(np.ceil(m["hr"])); lt_ = m["lt"]

    def out_ink(y, x0, d):
        for k in range(2, int(2 * lt_) + 3):
            x = x0 + d * k
            if not (0 <= x < B.shape[1]) or not B[y, x]:
                continue
            if _vrun(B, y, x)[0] <= 2 * lt_ + 1:
                return True
        return False
    C_ = m["cores"]
    for j in range(len(C_) - 1):
        if m["touch"][j][0] != 0:
            continue
        for y in range(C_[j][1] + 1, C_[j + 1][0]):
            if out_ink(y, hl_, -1) or out_ink(y, hr_, 1):
                m["touch"][j][0] = -1
                break
    return m


def heads_of(m) -> Tuple[Optional[int], str, List[Tuple[int, int, int]]]:
    """how many heads stand in the stack at this stem: the ovals whose ink meets ours with no row of paper between them in the head's
    own columns (Sean 2026-12-23: heads touching straight above one another are a third apart); a lump by how many heads fit"""
    if "cores" not in m:
        return None, "cannot:" + (m.get("why") or "?"), []
    sp = m["sp"]; h1 = m["h1"]; C = m["cores"]; i0 = m["i0"]
    a = b = i0
    T_ = m["touch"]
    while a - 1 >= 0 and T_[a - 1][0] == 0:
        a -= 1
    while b + 1 < len(C) and T_[b][0] == 0:
        b += 1
    tot = 0; st = []
    for c in C[a:b + 1]:
        h = (c[1] - c[0] + 1 - h1) / sp
        fr = h - (h // 1)
        if LO < fr < HI:
            return None, "cannot:a_lump_between_whole_heads", []
        k = max(1, 1 + int(round(h)))
        tot += k; st.append((c[0], c[1], k))
    return tot, "count", st


def enclosed_paper(B, m) -> Optional[float]:
    """paper enclosed inside our head's core, in line-thickness squares (a hollow head has some, a black head none)"""
    if not m or "cores" not in m:
        return None
    c = m["cores"][m["i0"]]; D = m["D"]; lt = m["lt"]
    y0, y1, x0, x1 = max(0, c[0] - D), c[1] + D, max(0, c[2] - D), c[3] + D
    sub = B[y0:y1 + 1, x0:x1 + 1]
    Lh = np.maximum.accumulate(sub, axis=1); Rh = np.maximum.accumulate(sub[:, ::-1], axis=1)[:, ::-1]
    Uv = np.maximum.accumulate(sub, axis=0); Dv = np.maximum.accumulate(sub[::-1, :], axis=0)[::-1, :]
    enc = (~sub) & Lh & Rh & Uv & Dv
    return float(enc[c[0] - y0:c[1] - y0 + 1, c[2] - x0:c[3] - x0 + 1].sum()) / float(lt * lt)


def kind_from_paper(e: Optional[float]) -> Optional[str]:
    if e is None:
        return None
    if e < BLACK_BELOW:
        return "black"
    if e >= HOLLOW_FROM:
        return "hollow"
    return "cannot"


# ─────────────────────────────────────────────────────────────────────────────
# the reading
# ─────────────────────────────────────────────────────────────────────────────

def _half_seen(a, b, kl, kr, inband, rows, B, cols_, tmax_):
    run = 0
    for k in range(a, b + 1):
        if inband[k]:
            run = 0
            continue
        y = int(rows[k])
        thin = sum(1 for x in cols_ if B[y, x] and _vrun(B, y, x)[0] <= tmax_)
        cand = kl[k] == "stub" or kr[k] == "stub" or thin >= HALF * len(cols_)
        run = run + 1 if cand else 0
        if run >= 2:
            return True
    return False


def _hidden(a, b, kl, kr, inband, lt):
    best = run = 0
    for k in range(a, b + 1):
        if not inband[k] and kl[k] != "free" and kr[k] != "free":
            run += 1
        else:
            run = 0
        best = max(best, run)
    return best >= max(2, int(lt))


def _hole_read(B, rows, ka, kb, raw, hl, hr, W, H, lt):
    """the holes of a hollow head: white closed by ink on every side in the head's columns; two halves that meet across nothing but
    one line's ink are ONE hole the line cuts"""
    import cv2
    lo0, hi0 = sorted((int(rows[ka]), int(rows[kb])))
    lo = max(0, int(lo0 - 0.5 * H)); hi = min(B.shape[0] - 1, int(hi0 + 0.5 * H))
    sgn = 1 if rows[-1] > rows[0] else -1
    xa = int(hl - 0.1 * W); xb = int(hr + 0.1 * W) + 1
    sub = B[lo:hi + 1, xa:xb]
    wht = (~sub).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(wht, connectivity=4)
    keep = []
    for i in range(1, n):
        x, y, w, h, a = st[i]
        if x == 0 or y == 0 or x + w >= wht.shape[1] or y + h >= wht.shape[0]:
            continue
        if a < HOLE_MIN * W * H:
            continue
        if y + lo > hi0 or y + h - 1 + lo < lo0:
            continue
        keep.append(i)
    par = {i: i for i in keep}

    def fnd(i):
        while par[i] != i:
            i = par[i]
        return i
    cutby = {i: set() for i in keep}
    for bi, rb in enumerate(raw):
        ya, yb = sorted((int(rows[rb[0]]), int(rows[rb[1]])))
        ya -= 1; yb += 1
        if yb < lo or ya > hi:
            continue
        ym = (ya + yb) // 2 - lo
        if not (0 <= ym < wht.shape[0]):
            continue
        above, below = [], []
        for x in range(wht.shape[1]):
            if wht[ym, x]:
                continue
            uu = ym
            while uu >= 0 and not wht[uu, x] and ym - uu <= lt + 1:
                uu -= 1
            vv = ym
            while vv < wht.shape[0] and not wht[vv, x] and vv - ym <= lt + 1:
                vv += 1
            if 0 <= uu and wht[uu, x] and lab[uu, x] in par:
                above.append((x, lab[uu, x]))
            if vv < wht.shape[0] and wht[vv, x] and lab[vv, x] in par:
                below.append((x, lab[vv, x]))
        for xa_, la in above:
            for xb_, lb in below:
                if la != lb and abs(xa_ - xb_) <= lt:
                    ra, rb2 = fnd(la), fnd(lb)
                    if ra != rb2:
                        par[rb2] = ra
                    cutby[la].add(bi); cutby[lb].add(bi)
    groups: Dict[int, List[int]] = {}
    for i in keep:
        groups.setdefault(fnd(i), []).append(i)
    res = []
    for g, mem in groups.items():
        y0 = min(st[i][1] for i in mem) + lo; y1 = max(st[i][1] + st[i][3] - 1 for i in mem) + lo
        cut = sorted(set().union(*[cutby[i] for i in mem])) if len(mem) > 1 else []
        k0 = int(round(sgn * (y0 - rows[0]))); k1 = int(round(sgn * (y1 - rows[0])))
        k0, k1 = sorted((k0, k1))
        res.append(dict(k0=k0, k1=k1, cut=cut))
    return sorted(res, key=lambda h: h["k0"])


def find(B, box, lines, side, sz, given, depth=0) -> Dict[str, Any]:
    """the finder's place for one head (`q`: 0 the staff's outer line, 1 the first space beyond it, 2 the first ledger line, ...),
    counted from the lines its ink touches or that run through it, the heads' rows `given` from step A. `ok` False with `why` where the
    ink cannot say."""
    out: Dict[str, Any] = dict(ok=False)
    x0, y0, x1, y1 = box
    cx = (x0 + x1) / 2.0; cy = (y0 + y1) / 2.0
    sp0 = (lines[-1] - lines[0]) / 4.0
    hollow = sz["kind"] == "hollow"
    Hk = sz["Hh"] if hollow else sz["Hb"]
    Wk = sz["Wh"] if hollow else sz["Wb"]
    lt = sz["lt"]
    ys, th = local_staff(B, lines, cx, sp0, (x0, x1), lt)
    sp = (ys[-1] - ys[0]) / 4.0
    sign = -1 if side == "above" else 1
    edge = ys[0] if sign < 0 else ys[-1]
    H = Hk * sp; W = Wk * sp
    hl, hr, stem, why = head_edges(B, box, W, H, sp)
    out.update(sp=round(sp, 2), edge=round(edge, 1))
    if why:
        out["why"] = why
        return out
    far = max(abs(y0 - edge), abs(y1 - edge)) + FAR * sp
    inner = ys[1] if sign < 0 else ys[3]
    r0 = int(round(inner - sign * 2 * lt))
    rows = np.arange(r0, int(round(edge + sign * far)), sign)
    rows = rows[(rows >= 0) & (rows < B.shape[0])]
    if not len(rows):
        out["why"] = "off_page"
        return out
    L = [side_at(B, int(y), int(round(hl)), -1, lt, W, stem) for y in rows]
    R = [side_at(B, int(y), int(round(hr)), 1, lt, W, stem) for y in rows]
    kl = [a[0] for a in L]; kr = [a[0] for a in R]
    tmax_ = 2 * lt + 1
    cols_ = [x for x in range(int(np.floor(hl)), int(np.ceil(hr)) + 1) if x not in stem and 0 <= x < B.shape[1]]

    def across(y):
        n_in = 0; n_thick = 0; run_t = 0; best_t = 0
        for x in cols_:
            if not B[y, x]:
                run_t = 0
                continue
            if _vrun(B, y, x)[0] > tmax_:
                n_thick += 1; run_t += 1; best_t = max(best_t, run_t)
                continue
            run_t = 0; n_in += 1
        if best_t > tmax_ or n_thick > best_t:
            return False
        return n_in >= ACROSS * (len(cols_) - n_thick)
    acr = [across(int(y)) for y in rows]
    both = [(kl[i] == "stub" and kr[i] == "stub") or (acr[i] and (kl[i] == "stub" or kr[i] == "stub")) for i in range(len(rows))]
    one = [(kl[i] == "stub" and kr[i] == "covered") or (kl[i] == "covered" and kr[i] == "stub") for i in range(len(rows))]
    hc0 = [x for x in range(int(np.floor(hl)), int(np.ceil(hr)) + 1) if x not in stem]

    def head_row(y):
        seg = B[int(y), hc0]; rr = _runs_of(np.where(seg)[0])
        return sum(r[1] - r[0] + 1 for r in rr) >= 0.5 * len(hc0) and any(_vrun(B, int(y), hc0[(r[0] + r[1]) // 2])[0] > tmax_ for r in rr)
    # a line through a hollow head whose ledger stops at the stem shows its stub only on the side away from the stem (Sean 2026-10-01/05:
    # "the line must touch the head's ink -- on either side is enough"); never where the other edge has no stem
    st_r6l = bool(stem) and any(abs(s_ - hl) <= 3 for s_ in stem); st_r6r = bool(stem) and any(abs(s_ - hr) <= 3 for s_ in stem)
    one6 = [hollow and ((kl[i] == "stub" and kr[i] == "free" and st_r6r and not st_r6l) or
                        (kr[i] == "stub" and kl[i] == "free" and st_r6l and not st_r6r)) for i in range(len(rows))]
    is_line = [both[i] or (one[i] and head_row(rows[i])) for i in range(len(rows))]
    bands = []; i = 0
    while i < len(rows):
        if is_line[i]:
            j = i
            while j + 1 < len(rows) and is_line[j + 1]:
                j += 1
            bands.append([i, j]); i = j + 1
        else:
            i += 1
    bands = [b for b in bands if (b[1] - b[0] + 1) <= 2 * lt + 1]
    if any(one6):
        near = np.zeros(len(rows), bool)
        for b in bands:
            near[max(0, b[0] - int(np.ceil(lt))):b[1] + int(np.ceil(lt)) + 1] = True
        c6 = [i for i in range(len(rows)) if one6[i] and not near[i] and not is_line[i] and head_row(rows[i])]
        for a_, b_ in (_runs_of(np.array(c6)) if c6 else []):
            if (b_ - a_ + 1) <= 2 * lt + 1:
                bands.append([a_, b_])
        bands.sort()
    # two printed lines never stand closer than half this staff's space: of two strokes that close, keep the one seen with both ends
    kept = []
    for b in bands:
        if kept and abs((b[0] + b[1]) / 2.0 - (kept[-1][0] + kept[-1][1]) / 2.0) < 0.5 * sp:
            bb_ = any(both[k] for k in range(b[0], b[1] + 1)); kb_ = any(both[k] for k in range(kept[-1][0], kept[-1][1] + 1))
            if bb_ and not kb_:
                kept[-1] = b
            continue
        kept.append(b)
    bands = kept
    if len(bands) >= 2:
        # lines are counted from the staff's own outer line read at the head, never from whatever stroke the scan meets first
        k_edge = sign * (edge - rows[0])
        i_out = min(range(len(bands)), key=lambda i: abs((bands[i][0] + bands[i][1]) / 2.0 - k_edge))
        if i_out >= 2:
            bands = bands[i_out - 1:]
    bwhy = ["both" if any(both[k] for k in range(b[0], b[1] + 1)) else "one_side" for b in bands]
    hc = [x for x in range(int(np.floor(hl)), int(np.ceil(hr)) + 1) if x not in stem]
    ex = int(np.ceil(lt / 2.0))
    raw = [list(b) for b in bands]

    def widen(b):
        a, c = b
        for _ in range(int(np.ceil(lt))):
            if a - 1 >= 0 and (kl[a - 1] == "stub" or kr[a - 1] == "stub" or acr[a - 1]):
                a -= 1
            else:
                break
        for _ in range(int(np.ceil(lt))):
            if c + 1 < len(rows) and (kl[c + 1] == "stub" or kr[c + 1] == "stub" or acr[c + 1]):
                c += 1
            else:
                break
        return [max(0, a - ex), min(len(rows) - 1, c + ex)]
    bands = [widen(b) for b in bands]
    inband = np.zeros(len(rows), bool)
    for b in bands:
        inband[b[0]:b[1] + 1] = True

    def head_ink(y):
        seg = B[int(y), hc]
        rr = _runs_of(np.where(seg)[0])
        if not rr:
            return False
        nar = 2 * lt + 1; e = 2 * lt + 1; n_ = len(hc)
        at_l = [r for r in rr if r[1] - r[0] + 1 <= nar and r[0] <= e]
        at_r = [r for r in rr if r[1] - r[0] + 1 <= nar and r[1] >= n_ - 1 - e]
        if len(rr) == 1 and (at_l or at_r) and not (at_l and at_r):
            return False
        return True
    hink = np.array([head_ink(y) for y in rows])
    k_mid = int(round(sign * (cy - rows[0])))
    if not (0 <= k_mid < len(rows)) or not (hink[k_mid] or inband[k_mid]):
        out["why"] = "box_middle_on_paper"
        return out
    if len(bands) < 2 or bands[0][0] > int(3 * lt) + 2:
        out["why"] = "staff_lines_not_read_at_the_head"
        return out
    out["lines"] = [float(rows[(b[0] + b[1]) // 2]) for b in bands]

    # ---- the heads' rows, from step A's cores ------------------------------------------------------------------------------
    def kk(y):
        return int(round(sign * (y - rows[0])))
    hs = sorted([sorted((kk(y0_), kk(y1_))) for y0_, y1_ in given])
    hs = [h_ for h_ in hs if 0 <= (h_[0] + h_[1]) / 2.0 < len(rows)]
    if not hs:
        out["why"] = "count:stack_inside_the_staff"
        return out
    hs = [[max(0, h_[0]), min(len(rows) - 1, h_[1])] for h_ in hs]
    hs0 = [list(h_) for h_ in hs]
    n = len(hs)
    holes = _hole_read(B, rows, hs[0][0], hs[-1][1], raw, hl, hr, W, H, lt) if hollow else None
    ka, kb = hs[0][0], hs[-1][1]
    clamped = False
    if bands and ka <= bands[0][1] and k_mid > bands[0][1]:
        ka = bands[0][1] + 1; clamped = True; hs[0][0] = ka
    out["head_rows"] = [float(rows[ka]), float(rows[kb])]
    out["n_heads"] = n
    meet = set(); segs = []
    prev = ka
    for i_ in range(n - 1):
        cut = (hs[i_][1] + hs[i_ + 1][0]) / 2.0
        bb = [bi for bi, bd in enumerate(bands) if bd[0] - ex - 1 <= cut <= bd[1] + ex + 1]
        if bb:
            bd = bands[bb[0]]; meet.add(bb[0]); segs.append([prev, bd[0] - 1]); prev = bd[1] + 1
        else:
            c_ = int(round(cut)); segs.append([prev, c_]); prev = c_
    segs.append([prev, kb])

    # ---- through the head or only touching it: where the line's stubs stand against the head's own rows (top / middle / bottom) --
    stubs_seen: List[Tuple[str, Optional[float], float]] = []

    def stub_call(bi, hi):
        wb = bands[bi]
        s2 = [k for k in range(wb[0], wb[1] + 1) if kl[k] == "stub" and kr[k] == "stub"]
        if not s2:
            s2 = [k for k in range(wb[0], wb[1] + 1) if one6[k]]
        if not s2:
            return "hidden", None
        y = float(np.mean(s2)); T, Bt = hs0[hi]; h = max(1, Bt - T)
        p = (y - T) / h
        margin = min(abs(p - 0.25), abs(p - 0.75)) * h
        if margin < lt / 2.0:
            stubs_seen.append(("unsure", round(p, 2), round(margin / lt, 2)))
            return "unsure", round(p, 2)
        call = "top" if p < 0.25 else ("through" if p < 0.75 else "bottom")
        stubs_seen.append((call, round(p, 2), round(margin / lt, 2)))
        return call, round(p, 2)
    r5why: List[str] = []
    wit: List[Tuple[str, int, int, str]] = []
    for bi in range(len(bands)):
        rb = raw[bi]
        if bi in meet:
            i_ = [s for s in range(n - 1) if segs[s][1] < rb[0] and segs[s + 1][0] > rb[1]]
            if i_:
                wit.append(("space", i_[0], 2 * (bi - 1) - 1, "meet"))
            continue
        for si, (a, b) in enumerate(segs):
            if rb[0] > a and rb[1] < b:
                up = sum(1 for k in range(a, rb[0]) if hink[k]); dn = sum(1 for k in range(rb[1] + 1, b + 1) if hink[k])
                if holes is not None:
                    hh = [h for h in holes if h["k0"] <= rb[1] + 1 and h["k1"] >= rb[0] - 1 and a <= (h["k0"] + h["k1"]) / 2 <= b]
                    thr = bool(hh)
                    hs_ = [h for h in holes if a - 1 <= (h["k0"] + h["k1"]) / 2 <= b + 1]
                    inner_short = bool(hs_) and all(h["k0"] > rb[1] for h in hs_)
                    outer_short = bool(hs_) and all(h["k1"] < rb[0] for h in hs_)
                    if not thr and not (inner_short or outer_short):
                        continue
                else:
                    if not up or not dn:
                        continue
                    ratio = min(up, dn) / float(max(up, dn))
                    thr = ratio >= RT
                    inner_short = up < dn; outer_short = dn < up
                c5, p5 = stub_call(bi, si)
                if c5 in ("hidden", "unsure"):
                    r5why.append("line_" + c5 + "_at_the_head")
                    continue
                if holes is not None and thr != (c5 == "through"):
                    r5why.append("hollow:_hole_and_stubs_disagree")
                    continue
                thr = c5 == "through"; inner_short = c5 == "top"; outer_short = c5 == "bottom"
                if thr:
                    wit.append(("on", si, 2 * (bi - 1), "through" + ("" if bwhy[bi] == "both" else "_one_side")))
                elif inner_short:
                    wit.append(("space", si, 2 * (bi - 1) + 1, "edge_inner" if si == 0 else "edge_meet"))
                else:
                    wit.append(("space", si, 2 * (bi - 1) - 1, "edge_outer" if si == n - 1 else "edge_meet"))
    hc_ns = [x for x in hc if not any(abs(x - s_) <= 2 for s_ in stem)]

    def inky(k):
        return bool(B[int(rows[k]), hc_ns].any())

    def touching(k_end, d):
        """the nearest line at this end, touched when no paper row stands between its ink and the head's"""
        if d < 0:
            cand = [bi for bi, bd in enumerate(bands) if bd[0] < k_end]
            if not cand:
                return None
            bi = max(cand, key=lambda i: bands[i][1]); bd = bands[bi]
            return bi if bd[1] >= k_end - 1 or all(inky(k) for k in range(bd[1] + 1, k_end)) else None
        cand = [bi for bi, bd in enumerate(bands) if bd[1] > k_end]
        if not cand:
            return None
        bi = min(cand, key=lambda i: bands[i][0]); bd = bands[bi]
        return bi if bd[0] <= k_end + 1 or all(inky(k) for k in range(k_end + 1, bd[0])) else None
    stemset = set(stem)

    def end_is_line(k_end, d):
        """in the head's last rows at this end, does ink run past the head's own left AND right edge (a stem side counts covered)?"""
        xl = int(np.floor(hl)) - 1; xr = int(np.ceil(hr)) + 1
        st_l = any(abs(s_ - hl) <= 2 for s_ in stemset); st_r = any(abs(s_ - hr) <= 2 for s_ in stemset)
        while xl in stemset:
            xl -= 1
        while xr in stemset:
            xr += 1
        for j in range(int(np.ceil(lt)) + 1):
            k = k_end + d * j
            if not (0 <= k < len(rows)):
                break
            y = int(rows[k])
            if not (0 <= xl and xr < B.shape[1]):
                break
            if (B[y, xl] or st_l) and (B[y, xr] or st_r) and (B[y, xl] or B[y, xr]):
                return True
        return False
    carried: List[Tuple[int, int, int]] = []

    def carry(a_, b_):
        """the count carried up the stem: the head between the staff and ours is placed first by its own ink; where it is read and its
        lines agree with its place, ours is counted on past it. NEVER past a head two heads tall, nor nearer than a fourth."""
        if depth >= MAX_DEPTH:
            return False
        y_a, y_b = sorted((float(rows[a_]), float(rows[b_])))
        if (y_b - y_a + 1) > 1.5 * H:
            out["carry_why"] = "two_heads_between"
            return False
        try:
            f_in = find(B, (x0, y_a, x1, y_b), lines, side, sz, [(y_a, y_b)], depth + 1)
        except Exception as e_:   # pragma: no cover - the finder's own guard
            f_in = dict(ok=False, why="inner_error:" + repr(e_)[:60])
        if not f_in.get("ok"):
            out["carry_why"] = f_in.get("why")
            return False
        lo_, hi_ = sorted((a_, b_)); h_ = hi_ - lo_
        mid = [bi for bi, bd in enumerate(bands) if bi >= 1 and lo_ + 0.25 * h_ <= (bd[0] + bd[1]) / 2.0 <= hi_ - 0.25 * h_]
        if len(mid) != (1 if f_in["q"] % 2 == 0 else 0):
            out["carry_why"] = "lines_counted_past_it_disagree_with_its_place"
            return False
        carried.append((a_, b_, f_in["q"]))
        return True

    def another_between():
        """head ink between the staff and our stack; a head against the staff's outer line and clear of the next line out hides no
        ledger line, any other is placed first (`carry`) or the place cannot be told"""
        ks = [k for k in range(bands[1][1] + 1, ka) if hink[k] and not inband[k]]
        if not ks:
            return False
        runs = _runs_of(np.array(ks))
        if len(runs) > 1:
            mr = [list(runs[0])]
            for a_, b_ in runs[1:]:
                if all(inband[k] for k in range(mr[-1][1] + 1, a_)):
                    mr[-1][1] = b_
                else:
                    mr.append([a_, b_])
            runs = [tuple(x) for x in mr]
        nxt = [bd for bd in bands[2:] if bd[0] > bands[1][1]]
        lim = nxt[0][0] if nxt else ka
        if not nxt or (nxt[0][0] + nxt[0][1]) / 2.0 - (bands[1][0] + bands[1][1]) / 2.0 > 1.25 * sp:
            return not all(carry(a_, b_) for a_, b_ in runs)
        for a_, b_ in runs:
            if not (a_ <= bands[1][1] + ex + 1 and b_ < lim):
                if not carry(a_, b_):
                    return True
        return False
    ti = touching(ka, -1)
    to = touching(kb, +1)
    for tb, hi, want in ((ti, 0, "top"), (to, n - 1, "bottom")):
        if tb is None or tb < 1:
            continue
        c5, p5 = stub_call(tb, hi)
        if c5 == "through":
            r5why.append("a_touching_line_stands_at_the_heads_middle")
    clear = [bi for bi, bd in enumerate(bands) if bd[1] < ka]
    if not clamped:
        if another_between():
            out["why"] = "another_head_between_the_staff_and_ours"
            return out
        if ti is not None:
            wit.append(("space", 0, 2 * (ti - 1) + 1, "touch_inner"))
        elif any(w[3] == "edge_inner" for w in wit):
            pass
        else:
            if not clear:
                out["why"] = "no_line_before_the_mass"
                return out
            K = clear[-1]
            inb2 = inband.copy()
            for a_, b_, _q in carried:
                inb2[a_:b_ + 1] = True
            if _half_seen(bands[K][1] + 1, ka - 1, kl, kr, inb2, rows, B, cols_, tmax_):
                out["why"] = "a_stroke_between_staff_and_head_not_read_as_a_line"
                return out
            if _hidden(bands[K][1] + 1, ka - 1, kl, kr, inb2, lt):
                out["why"] = "a_line_could_hide_between_staff_and_head"
                return out
            if another_between():
                out["why"] = "another_head_between_the_staff_and_ours"
                return out
            # a stroke at the head's staff-side end is a LINE only where it shows a stub level with the head's top edge (then the head
            # touches it and hangs in the space beyond); no such stub: it is the head's own tip, and the head sits on the next line out
            T0, B0 = hs0[0]; h0 = max(1, B0 - T0)
            zone = [k for k in range(max(0, int(T0 - lt - 1)), int(T0 + 0.25 * h0) + 1) if k < len(rows) and not inband[k]]
            cand = [k for k in zone if (kl[k] == "stub" or kr[k] == "stub")]
            runs5 = _runs_of(np.array(sorted(cand))) if cand else []
            runs5 = [ru for ru in runs5 if ru[1] - ru[0] + 1 <= 2 * lt + 1]
            st2: List[int] = []
            if len(runs5) == 1:
                yc = (runs5[0][0] + runs5[0][1]) / 2.0; p_ = (yc - T0) / h0
                if p_ < 0.25 and (0.25 - p_) * h0 >= lt / 2.0:
                    st2 = list(range(runs5[0][0], runs5[0][1] + 1))
                else:
                    out["why"] = "a_stroke_at_the_heads_end_neither_at_its_edge_nor_clear"
                    return out
            elif len(runs5) > 1:
                out["why"] = "two_strokes_at_the_heads_end"
                return out
            # the second witness (a measurement between ledger lines; it CONFIRMS only)
            dist = abs(float(rows[T0]) - float(rows[(bands[K][0] + bands[K][1]) // 2])) / sp
            dw = "touch" if dist >= 0.70 else ("through" if dist <= 0.55 else "unsure")
            end_fired = end_is_line(ka, +1)
            mine = "touch" if st2 else "through"
            out["end"] = dict(stubs=len(st2), fired=bool(end_fired), dist=round(dist, 2), dw=dw, mine=mine)
            if not end_fired and mine == "through":
                pass
            elif dw != mine:
                out["why"] = "end_line_witnesses_disagree_" + mine + "_vs_" + dw
                return out
            if mine == "touch":
                wit.append(("space", 0, 2 * K + 1, "line_at_end_touch"))
            else:
                wit.append(("on", 0, 2 * K, "clear_inner"))
    if to is not None:
        wit.append(("space", n - 1, 2 * (to - 1) - 1, "touch_outer"))
    # a line whose stubs stand at a head's middle places that head ON it; a line the same head merely touches is then set aside
    thr_h = set(w[1] for w in wit if w[3].startswith("through"))
    aside = ("touch_inner", "touch_outer", "line_at_end_touch")
    drop = [w for w in wit if w[1] in thr_h and w[3] in aside]
    if drop:
        wit = [w for w in wit if w not in drop]
    # a line through the outermost head on its stem is that head's own -- never where head ink stands further out (Brahms Horn 78)
    thr6 = set(w[1] for w in wit if w[3].startswith("through"))
    hits = [w for w in wit if w[1] in thr6 and w[3] in ("edge_inner", "touch_inner")]
    if hits and n == 1:
        beyond = [k for k in range(kb + 1, len(rows)) if hink[k] and not inband[k]]
        runs_b = _runs_of(np.array(beyond)) if beyond else []
        if not any(b_ - a_ + 1 >= 0.3 * H for a_, b_ in runs_b):
            wit = [w for w in wit if w not in hits]
    out["wit"] = [list(w) for w in wit]
    out["stubs"] = stubs_seen
    if r5why:
        out["why"] = r5why[0]
        return out
    if not [w for w in wit if w[3] != "clear_inner"]:
        out["why"] = "head_meets_no_line"
        return out
    i_t = None                                                     # which head of the stack is the asked one
    for si, (a, b) in enumerate(segs):
        if a <= k_mid <= b:
            i_t = si
    if i_t is None:
        i_t = min(range(n), key=lambda s: min(abs(k_mid - segs[s][0]), abs(k_mid - segs[s][1])))
    par = set(w[0] for w in wit)
    if len(par) > 1 and line_through_the_head_enabled():           # ROADMAP 2.727
        seen = line_through_our_head(wit, i_t)
        if seen is not None:
            out["set_aside"] = sorted(set(w[3] for w in wit if w not in seen))
            wit = seen
            par = {"on"}
    if len(par) > 1:
        out["why"] = "witnesses_disagree:" + "+".join(sorted(set(w[3] for w in wit)))
        return out
    par_ = par.pop()
    anc = min(wit, key=lambda w: (w[1], {"touch_inner": 0, "clear_inner": 0, "line_at_end_touch": 0, "edge_inner": 0, "edge_meet": 2,
                                          "edge_outer": 3, "through": 1, "through_one_side": 1, "meet": 2, "touch_outer": 3}[w[3]]))
    q0 = anc[2] - 2 * anc[1]
    qs = [q0 + 2 * i for i in range(n)]
    for w in wit:
        qw = w[2] - 2 * w[1]
        if qw != q0:
            if par_ == "on" and qw < q0 and w[3].startswith("through") and (q0 - qw) // 2 <= w[1]:
                continue
            out["why"] = "witnesses_disagree_in_count"
            return out
    q = qs[i_t]
    if q < 0:
        out["why"] = "our_head_is_inside_the_staff"
        return out
    if carried:
        q_in = max(c[2] for c in carried)
        if qs[0] - q_in < 3:
            out["why"] = "carried_head_nearer_than_a_fourth"
            return out
    out.update(ok=True, q=q, how="%s_%d_of_%d_anchor_%s" % (par_, i_t, n, anc[3]) + ("_touch_set_aside" if out.get("set_aside") else ""),
               anchor=anc[3])
    return out


def read_first_ledger(B: np.ndarray, box: Sequence[float], lines: Sequence[float], side: str, kind: str,
                      sizes: Dict[str, float]) -> Dict[str, Any]:
    """THE READING for one head at the staff's edge: `answer` is `LEDGER_1` (a short line runs through the head and shows past it),
    `FIRST_SPACE` (the head touches the staff's outer line and no ledger line is there) or None (SILENT: the ink cannot say; `why`).

    `B` the page's ink (True = ink, `binarise`), `box` the head's box (page px; only says where to look), `lines` its staff's five
    lines (page px), `side` "above" / "below", `kind` "black" / "hollow" (the detector's class: a half or whole note's box is hollow),
    `sizes` the page's own: Hb / Wb (black head height / width in spaces), Hh / Wh (half-note head), lt (staff-line thickness, px).

    Returns dict(answer, q, why, how, n_heads, ink_kind, stepA_n, stubs) -- `q` the finder's place (1 first space, 2 first ledger),
    `stubs` each line-against-head call it made with its place in the head (0 top .. 1 bottom) and how far it stood from the nearest
    top / middle / bottom boundary, in line thicknesses (how close it came)."""
    box = tuple(float(v) for v in box)
    lines = [float(v) for v in lines]
    res: Dict[str, Any] = dict(answer=None, q=None, why=None, how=None, n_heads=None, ink_kind=None, stepA_n=None, stubs=None)
    m = measure_cores(B, box, lines, side, kind, sizes)
    m = _line_filled_gaps(B, m) if "touch" in m else m
    n, why, stack = heads_of(m)
    ik = kind_from_paper(enclosed_paper(B, m))
    res["ink_kind"] = ik
    if n is not None and ik is not None and ik != kind:
        res["why"] = "kind:ink_" + ik + "_box_" + kind
        return res
    if n is None:
        res["why"] = "count_" + why
        return res
    D = m["D"]; given = []
    for (y0, y1, k) in stack:
        ya_, yb_ = y0 - D // 2, y1 + D // 2
        step = (yb_ - ya_ + 1) / float(k)
        for j in range(k):
            given.append((ya_ + j * step, ya_ + (j + 1) * step - 1))
    f = find(B, box, lines, side, dict(sizes, kind=kind), given)
    res.update(stepA_n=n, n_heads=f.get("n_heads"), how=f.get("how"), stubs=f.get("stubs"))
    if not f.get("ok"):
        res["why"] = f.get("why")
        return res
    res["q"] = int(f["q"])
    if f["q"] == 2:
        res["answer"] = LEDGER_1
    elif f["q"] == 1:
        res["answer"] = FIRST_SPACE
    else:
        res["why"] = "the_ink_names_another_place"
    return res
