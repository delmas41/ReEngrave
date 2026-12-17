"""Every notehead box inside the staff on the three pages, EVERY fate (written, refused as a head, duplicate, elsewhere): what the
measure does with each. The gather counts every box; most refused boxes are not heads. Run from the repo root."""
import collections
from table import *   # noqa
import os
if os.environ.get('MOD')=='r1':   # the measure read 1 ran (0a6c21839); its wiring placed on `agree` and refused the rest
    import place_as_measured as _P1; head_place=_P1.head_place
C=collections.Counter()
for b in test.B:
    if not test.grp(b['cls']) or b.get('pos') is None or not (-1.5<b['pos']<9.5): continue
    I=ink(b['plate'],b['page']); sp=b['u']; pool=ALL[(b['plate'],b['page'],staff_of(b))]; col=column_of(b,pool)
    xa=min(c['box'][0] for c in col); xb=max(c['box'][2] for c in col); L=local_lines(I,nominal_lines(b),sp,(xa+xb)/2)
    r=head_place(I,xa,xb,[(c['box'][1],c['box'][3]) for c in col],L,sp,others=others_of(b,pool,col),hollow=any(test.grp(c['cls'])=='hollow' for c in col))
    p=r['place'][0] if r['place'] else (r.get('agree') or [None])[0]
    if os.environ.get('MOD')=='r1': k='placed' if p is not None else 'unread'
    else: k='placed' if p is not None else ('blue' if len((r.get('candidates') or [[]])[0])>=2 else 'unread')
    C[(b['plate'],test.grp(b['cls']),b['fate'],k)]+=1
for pl in ('litolff','brahms'):
    for g in ('hollow','black'):
        for f in ('written','refused','mark_group_dup','kept_not_written','elsewhere'):
            row={k:C[(pl,g,f,k)] for k in ('placed','blue','unread')}
            if sum(row.values()): print(f'{pl:8s}{g:7s}{f:17s}', row)
