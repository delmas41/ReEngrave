"""Written heads inside the staff the measure leaves unread: what ruled out the reading nearest where the box pointed (the box only
picks WHICH reading to ask about). Run from the repo root; -v lists them."""
import collections, re, sys
from table import *   # noqa
C=collections.Counter(); ex=collections.defaultdict(list)
for b in test.B:
    if b['fate']!='written' or not test.grp(b['cls']) or b.get('pos') is None or not (-1.5<b['pos']<9.5): continue
    I=ink(b['plate'],b['page']); sp=b['u']; pool=ALL[(b['plate'],b['page'],staff_of(b))]; col=column_of(b,pool)
    xa=min(c['box'][0] for c in col); xb=max(c['box'][2] for c in col); L=local_lines(I,nominal_lines(b),sp,(xa+xb)/2)
    r=head_place(I,xa,xb,[(c['box'][1],c['box'][3]) for c in col],L,sp,others=others_of(b,pool,col),hollow=any(test.grp(c['cls'])=='hollow' for c in col))
    p=r['place'][0] if r['place'] else (r.get('agree') or [None])[0]
    if p is not None or len((r.get('candidates') or [[]])[0])>=2: continue
    near=[h for h in r['hyp'] if h[0][0]==round(b['pos'])]
    w=' / '.join(re.sub(r'[-0-9.]+','#',x) for x in (near[0][2] if near else ['the step today is not a candidate']))
    C[(b['plate'],test.grp(b['cls']),w)]+=1; ex[(b['plate'],test.grp(b['cls']),w)].append(f"{b['subj']} today {b['pos']:.2f} {test.truth.get((b['plate'],b['subj']),('-','','not judged'))[2]}")
for k,n in C.most_common(): print(n,k, ex[k][:3] if '-v' in sys.argv else '')
