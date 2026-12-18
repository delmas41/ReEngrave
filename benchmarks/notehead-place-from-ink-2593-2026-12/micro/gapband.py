"""Round 3: both sides of the between-heads cut (GAP_BAND_MAX), black columns. For judged columns of two or more heads: the band share under the
reading Sean's answers give (should be low) and under every OTHER reading that otherwise fits (should be high). Run from the repo root."""
import numpy as np
from table import *   # noqa
from tools.omr.staged import head_place_ink as H2
H2.GAP_BAND_MAX = 9.0
import re
true_, false_ = [], []
seen = set()
orig = H2.head_place
for b in test.heads:
    t = test.truth.get((b['plate'], b['subj']))
    if not t: continue
    I = ink(b['plate'], b['page']); sp = b['u']; pool = ALL[(b['plate'], b['page'], staff_of(b))]; col = column_of(b, pool)
    if len(col) < 2 or any(test.grp(c['cls']) == 'hollow' for c in col): continue
    key = tuple(sorted(c['subj'] for c in col))
    if key in seen: continue
    seen.add(key)
    tr = [test.truth.get((c['plate'], c['subj']), (None,))[0] for c in col]
    if None in tr: continue
    xa = min(c['box'][0] for c in col); xb = max(c['box'][2] for c in col); L = local_lines(I, nominal_lines(b), sp, (xa + xb) / 2)
    r = H2.head_place(I, xa, xb, [(c['box'][1], c['box'][3]) for c in col], L, sp, others=others_of(b, pool, col), hollow=False)
    fitting = {tuple(P) for P, v, w in r['hyp'] if v != 'no' or all(x.startswith('between') for x in w)}
    for (P, p, q), sh in r['gap_bands'].items():
        if list(P) == tr: true_.append((sh, test.truth[(b['plate'], b['subj'])][2]))
        elif P in fitting: false_.append((sh, test.truth[(b['plate'], b['subj'])][2]))
print('true readings   n=%d' % len(true_), sorted(true_)[-5:])
print('other readings  n=%d' % len(false_), sorted(false_)[:5])
