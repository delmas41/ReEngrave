"""Every written head inside the staff on the three pages (judged or not): how many the ink places, how many carry two candidates (blue),
how many are unread with OMR_HEAD_PLACE_FROM_INK on. Run from the repo root."""
import collections
from table import *   # noqa -- same harness, same module
C=collections.Counter()
for b in test.heads:
    if not (-1<=round(b['pos'])<=9): continue
    I=ink(b['plate'],b['page']); sp=b['u']; pool=ALL[(b['plate'],b['page'],staff_of(b))]; col=column_of(b,pool)
    xa=min(c['box'][0] for c in col); xb=max(c['box'][2] for c in col); L=local_lines(I,nominal_lines(b),sp,(xa+xb)/2)
    r=head_place(I,xa,xb,[(c['box'][1],c['box'][3]) for c in col],L,sp,others=others_of(b,pool,col),hollow=any(test.grp(c['cls'])=='hollow' for c in col))
    p=r['place'][0] if r['place'] else (r.get('agree') or [None])[0]
    k='placed' if p is not None else ('blue (two steps)' if len((r.get('candidates') or [[]])[0])>=2 else 'unread')
    C[(b['plate'],k)]+=1
for pl in ('litolff','brahms'):
    print(pl, {k:C[(pl,k)] for k in ('placed','blue (two steps)','unread')})
