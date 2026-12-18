"""Round 7 item 3: the five hollow heads written blue with the right step SECOND, and the one p3 head written blue and wrong: each head's own
rows -- what `head_place` read (candidates in order, holes, why), and the four witnesses of round 5 against the local lines (micro/order.py)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from table import *    # noqa
from order import witnesses
from tools.omr.staged import head_place_ink as H2
WANT = {'glyph/2/1/7/2/0', 'glyph/2/1/9/2/3', 'glyph/2/1/2/12/3', 'glyph/2/1/3/14/6', 'glyph/3/0/4/5/11', 'glyph/3/1/2/2/9'}
for b in test.heads:
    if b['subj'] not in WANT: continue
    t = test.truth.get((b['plate'], b['subj']))
    I = ink(b['plate'], b['page']); sp = b['u']; pool = ALL[(b['plate'], b['page'], staff_of(b))]; col = column_of(b, pool)
    xa = min(c['box'][0] for c in col); xb = max(c['box'][2] for c in col); L = local_lines(I, nominal_lines(b), sp, (xa + xb) / 2)
    hol = any(test.grp(c['cls']) == 'hollow' for c in col)
    r = H2.head_place(I, xa, xb, [(c['box'][1], c['box'][3]) for c in col], L, sp, others=others_of(b, pool, col), hollow=hol)
    i = [c['subj'] for c in col].index(b['subj'])
    wit = witnesses(I, b['box'][0], b['box'][2], b['box'][1], b['box'][3], L, sp, r.get('holes') or [])
    print(b['subj'], (t[2] if t else None), 'truth', (t[0] if t else None), 'cls', b['cls'], 'column', len(col), 'box step', round(b['pos'], 2))
    print('   head_place: why', r.get('why'), 'place', r.get('place'), 'candidates', (r.get('candidates') or [[]])[i] if r.get('candidates') else None,
          'bound', r.get('bound'), 'holes', [round(h, 2) for h in (r.get('holes') or [])], 'margin', r.get('margin'))
    print('   witnesses (steps from the top line, local lines):', {k: round(v, 2) for k, v in wit.items()},
          'sp %.1f' % sp, 'box h/sp %.2f w/sp %.2f' % ((b['box'][3] - b['box'][1]) / sp, (b['box'][2] - b['box'][0]) / sp))
