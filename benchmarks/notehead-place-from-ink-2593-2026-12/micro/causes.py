# Round 2 item 1: the 76 heads round 1 could not tell, grouped by what the ink showed (round-1 measure = the committed module)
import os, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core import *
import test
import run1
from place_as_measured import head_place   # the round-1 measure, as committed
def col1(b,pool):   # round-1 column: no far-head or box-shape rule, 1.4 sp
    x0,y0,x1,y1=b['box']; sp=b['u']; col=[b]
    for o in pool:
        if o is b: continue
        ov=min(o['box'][2],x1)-max(o['box'][0],x0); w=min(o['box'][2]-o['box'][0],x1-x0)
        if ov<0.5*w or abs((o['box'][1]+o['box'][3])/2-(y0+y1)/2)>1.4*sp: continue
        if any(run1.iou(o['box'],c['box'])>0.4 for c in col): continue
        col.append(o)
    return col
C=collections.Counter(); ex=collections.defaultdict(list)
for b in test.heads:
    t=test.truth.get((b['plate'],b['subj']))
    if not t or not (-1<=round(b['pos'])<=9): continue
    I=ink(b['plate'],b['page']); sp=b['u']; pool=run1.ALL[(b['plate'],b['page'],staff_of(b))]; col=col1(b,pool)
    xa=min(c['box'][0] for c in col); xb=max(c['box'][2] for c in col); L=local_lines(I,nominal_lines(b),sp,(xa+xb)/2)
    others=[o['box'] for o in pool if o not in col and not any(run1.iou(o['box'],c['box'])>0.4 for c in col)]
    r=head_place(I,xa,xb,[(c['box'][1],c['box'][3]) for c in col],L,sp,others=others,hollow=any(test.grp(c['cls'])=='hollow' for c in col))
    p=r['place'][0] if r['place'] else (r.get('agree') or [None])[0]
    if p is not None: continue
    th=[h for h in r['hyp'] if h[0][0]==t[0]]
    why=' '.join(th[0][2]) if th else ''
    tall=any((c['box'][3]-c['box'][1])>2.5*sp for c in col); far=any(not(-1.5<((c['box'][1]+c['box'][3])/2-nominal_lines(c)[0])/((nominal_lines(c)[4]-nominal_lines(c)[0])/8)<9.5) for c in col)
    if r['why'].startswith('2 readings'): k='two readings fit (chord or neighbour step)'
    elif tall: k='column took a detector box over two heads as a head'
    elif far: k='column took a far head (a ledger-line mark) as a head'
    elif not th: k='true step not a candidate (seed >1.5 off / other column)'
    elif 'no hole' in why: k='hollow on a line: hole hidden by the stem column'
    elif 'beyond' in why: k='ink beyond the outer line (beam, stem, slur, neighbour)'
    elif 'empty against' in why: k='space read empty (second seed pulled the reading)'
    elif th[0][1]=='unsure': k='thin side on a line (unsure)'
    else: k='other: '+why
    C[k]+=1; ex[k].append(f"{b['plate']} {t[2]}")
for k,n in C.most_common(): print(f'{n:3d}  {k}   e.g. {ex[k][:3]}')
print('total',sum(C.values()))
