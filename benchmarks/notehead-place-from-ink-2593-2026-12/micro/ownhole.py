"""ROADMAP 2.593 r8: the head's OWN hole (`head_place_ink.own_holes`) on every judged head, hollow and black, both plates, against the
printed step (bar truth + Sean's settled answers). Per head: how many own holes, whether one crosses a line, its offset from truth.
Run from the repo root: python3 benchmarks/notehead-place-from-ink-2593-2026-12/micro/ownhole.py [-v]"""
from core import *
import test, collections, sys
from run1 import ALL, column_of
import os; sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")))
from tools.omr.staged import head_place_ink as H2
N = collections.Counter(); OFF = collections.defaultdict(list); BAD = []
for b in test.heads:
    t = test.truth.get((b['plate'], b['subj']))
    if not t or not (-1 <= round(b['pos']) <= 9): continue
    tp, was, where = t
    g = test.grp(b['cls'])
    I = ink(b['plate'], b['page']); sp = b['u']; pool = ALL[(b['plate'], b['page'], staff_of(b))]; col = column_of(b, pool)
    xa = min(c['box'][0] for c in col); xb = max(c['box'][2] for c in col); L = local_lines(I, nominal_lines(b), sp, (xa + xb) / 2)
    gap = (L[-1] - L[0]) / 4.0
    def pos_of(y, L=L, gap=gap):
        if y <= L[0]: return (y - L[0]) / (gap / 2)
        if y >= L[-1]: return 8 + (y - L[-1]) / (gap / 2)
        i = min(3, int(np.searchsorted(L, y)) - 1); return 2 * i + 2 * (y - L[i]) / (L[i + 1] - L[i])
    oh = H2.own_holes(I, xa, xb, b['box'][1], b['box'][3], L, sp, pos_of)
    kind = 'line' if tp % 2 == 0 else 'space'
    N[(b['plate'], g, kind, str(len(oh)))] += 1
    if len(oh) == 1 and oh[0]['half']:
        N[(b['plate'], g, kind, 'one half only')] += 1
    elif len(oh) == 1:
        h = oh[0]; off = h['pos'] - tp
        OFF[(b['plate'], g, kind, 'across' if h['across_line'] else ('touches a line' if h['touches_line'] else 'whole'))].append(off)
        if abs(off) >= 0.5: BAD.append((where, b['subj'], g, 'truth', tp, 'own hole', round(h['pos'], 2), h['across_line']))
    elif len(oh) > 1 and '-v' in sys.argv:
        BAD.append((where, b['subj'], g, 'truth', tp, 'holes', [(round(h['pos'], 2), h['across_line']) for h in oh]))
print('number of own holes per judged head (plate, kind, truth on line/space, n holes): count')
for k in sorted(N): print('  ', k, N[k])
print('offset of the one own hole from the printed step (steps):')
for k in sorted(OFF):
    v = np.array(OFF[k]); print('  ', k, len(v), 'median %.2f  min %.2f  max %.2f  |>=0.5| %d' % (np.median(v), v.min(), v.max(), int((np.abs(v) >= 0.5).sum())))
print('one hole off by half a step or more, or several holes (-v):')
for r in BAD: print('  ', r)
