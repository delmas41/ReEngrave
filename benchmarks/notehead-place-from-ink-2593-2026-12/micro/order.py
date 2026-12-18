"""Round 5, item 1: which ink witness orders a GUESSED head's candidates? On every judged head inside the staff (pipeline raster), per plate,
hollow and black apart:
  (a) the reading margin (`head_place`'s own order today);
  (b) THE OUTLINE: per row, the head's outer extent (leftmost to rightmost ink of the window, the hole filled), the stem's columns and any
      column inked over more than 2 staff spaces taken out, the staff-line rows bridged from the rows above and below; the head's place is
      the CENTRE of that width profile (width-weighted mean row over the contiguous rows at least half the widest), never one widest row;
  (c) the ink's centroid (same columns, line rows bridged the same way);
  (d) a hollow head's hole centre (`head_place`'s own holes), where one is seen.
All four read the head's own pixels in the look-window (the box only says where to look: its columns +-0.2 sp, its rows +-0.5 sp).
For the guessed heads (no plain reading): right-first / right-among by each witness's nearest candidate. For the judged-right plain heads
(the control): how often the witness's nearest step DISAGREES with the plain reading. Also the outline's distance from the nearest
line/space boundary on each side (to see whether it could DECIDE). Run from the repo root."""
import collections, sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from table import *    # noqa
from tools.omr.staged import head_place_ink as H2


def witnesses(I, xa, xb, y0, y1, L, sp, holes):
    gap = (L[4] - L[0]) / 8.0
    X0 = max(0, int(xa - 0.2 * sp)); X1 = int(xb + 0.2 * sp); Y0 = max(0, int(y0 - 0.5 * sp)); Y1 = int(y1 + 0.5 * sp)
    w = I[Y0:Y1, X0:X1].copy()
    if w.size == 0: return {}
    # columns inked over more than 2 sp in a row (a stem, a barline) are not the head's outline
    tall = I[max(0, Y0 - int(2 * sp)):Y1 + int(2 * sp), X0:X1]
    for j in range(w.shape[1]):
        c = tall[:, j]; best = run = 0
        for v in c:
            run = run + 1 if v else 0; best = max(best, run)
        if best > 2 * sp: w[:, j] = False
    ys = np.arange(Y0, Y1)
    isline = np.zeros(len(ys), bool)
    for l in L:
        isline |= np.abs(ys - l) <= 0.18 * sp
    width = np.zeros(len(ys)); mass = w.sum(axis=1).astype(float)
    for k in range(len(ys)):
        idx = np.flatnonzero(w[k]); width[k] = (idx[-1] - idx[0] + 1) if len(idx) else 0
    for arr in (width, mass):
        for k in np.flatnonzero(isline):
            a = k - 1
            while a >= 0 and isline[a]: a -= 1
            b = k + 1
            while b < len(ys) and isline[b]: b += 1
            va = arr[a] if a >= 0 else 0; vb = arr[b] if b < len(ys) else 0
            arr[k] = (va + vb) / 2.0
    out = {}
    if width.max() > 0.3 * sp:
        k0 = int(np.argmax(width)); half = 0.5 * width.max(); a = b = k0
        while a - 1 >= 0 and width[a - 1] >= half: a -= 1
        while b + 1 < len(ys) and width[b + 1] >= half: b += 1
        yy = ys[a:b + 1]; ww = width[a:b + 1]
        yc = float((yy * ww).sum() / ww.sum())
        out['outline'] = (yc - L[0]) / gap
        out['outline_rows'] = (b - a + 1) / sp
    if mass.sum() > 0:
        out['centroid'] = (float((ys * mass).sum() / mass.sum()) - L[0]) / gap
    if holes:
        out['hole'] = float(np.mean(holes))
    return out


def nearest(cands, v):
    return sorted(cands, key=lambda c: (abs(c - v), c))


C = collections.Counter(); D = collections.defaultdict(list); rows = []
for b in test.heads:
    t = test.truth.get((b['plate'], b['subj']))
    if not t or not (-1 <= round(b['pos']) <= 9): continue
    I = ink(b['plate'], b['page']); sp = b['u']; pool = ALL[(b['plate'], b['page'], staff_of(b))]; col = column_of(b, pool)
    xa = min(c['box'][0] for c in col); xb = max(c['box'][2] for c in col); L = local_lines(I, nominal_lines(b), sp, (xa + xb) / 2)
    hol = any(test.grp(c['cls']) == 'hollow' for c in col)
    r = H2.head_place(I, xa, xb, [(c['box'][1], c['box'][3]) for c in col], L, sp, others=others_of(b, pool, col), hollow=hol)
    i = [c['subj'] for c in col].index(b['subj'])
    kind = (b['plate'], 'hollow' if test.grp(b['cls']) == 'hollow' else 'black')
    wit = witnesses(I, b['box'][0], b['box'][2], b['box'][1], b['box'][3], L, sp, [h for h in (r.get('holes') or []) if abs(h - (r['place'][i] if r.get('place') else t[0])) < 1.5])
    tp = t[0]
    if r.get('place') is not None:
        if r['place'][i] != tp: continue          # only judged-right plain heads are the control
        for k in ('outline', 'centroid', 'hole'):
            if k in wit:
                C[(kind, 'control', k, 'agrees' if int(round(wit[k])) == tp else 'DISAGREES')] += 1
                D[(kind, k, 'line' if tp % 2 == 0 else 'space')].append(wit[k] - tp)
        continue
    cands = (r.get('candidates') or [[]])[i]
    if not cands: C[(kind, 'guessed', 'no candidates', '')] += 1; continue
    C[(kind, 'guessed', 'a margin', 'first' if cands[0] == tp else 'among' if tp in cands else 'NOT')] += 1
    for k in ('outline', 'centroid', 'hole'):
        if k in wit:
            o = nearest(cands, wit[k])
            C[(kind, 'guessed', k, 'first' if o[0] == tp else 'among' if tp in o else 'NOT')] += 1
            D[(kind, k, 'GUESSED ' + ('line' if tp % 2 == 0 else 'space'))].append(wit[k] - tp)
        else:
            C[(kind, 'guessed', k, 'n/a')] += 1
    rows.append((t[2], b['subj'], tp, cands, {k: round(v, 2) for k, v in wit.items()}))
for k in sorted(C): print(k, C[k])
print()
for k in sorted(D):
    v = np.array(D[k]); print(k, len(v), 'offset from truth (steps): median %.2f  p5 %.2f  p95 %.2f  max|.| %.2f' % (np.median(v), np.percentile(v, 5), np.percentile(v, 95), np.abs(v).max()))
print()
for x in rows: print(x)
