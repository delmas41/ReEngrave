from core import *
import test, collections, sys
import os, sys; sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")))
from tools.omr.staged.head_place_ink import head_place
ALL=collections.defaultdict(list)
for b in test.B:
    if test.grp(b['cls']): ALL[(b['plate'],b['page'],staff_of(b))].append(b)
def iou(a,c):
    ix=max(0,min(a[2],c[2])-max(a[0],c[0])); iy=max(0,min(a[3],c[3])-max(a[1],c[1])); i=ix*iy
    return i/((a[2]-a[0])*(a[3]-a[1])+(c[2]-c[0])*(c[3]-c[1])-i)
def one_head(o, sp, w_ref):
    """a box that can identify ONE head: about a head tall, about a head wide (a box over two heads, or a sliver, identifies none)"""
    h=o['box'][3]-o['box'][1]; w=o['box'][2]-o['box'][0]
    return h<=BOX_HEAD_MAX_H*sp and w>=BOX_HEAD_MIN_W*w_ref
BOX_HEAD_MAX_H=2.5; BOX_HEAD_MIN_W=0.0
def others_of(b, pool, col):
    sp=b['u']; w=b['box'][2]-b['box'][0]
    return [o['box'] for o in pool if o not in col and one_head(o,sp,w) and not any(iou(o['box'],c['box'])>0.4 for c in col)]
def column_of(b, pool):
    """the heads sharing this head's columns (boxes identify heads: one per head, duplicates merged)"""
    x0,y0,x1,y1=b['box']; sp=b['u']; col=[b]
    for o in pool:
        if o is b: continue
        ov=min(o['box'][2],x1)-max(o['box'][0],x0); w=min(o['box'][2]-o['box'][0],x1-x0)
        if ov<0.5*w: continue
        if abs((o['box'][1]+o['box'][3])/2-(y0+y1)/2)>1.7*sp: continue
        if any(iou(o['box'],c['box'])>0.4 for c in col): continue
        if not one_head(o,sp,x1-x0): continue
        L=nominal_lines(o); st=((o['box'][1]+o['box'][3])/2-L[0])/((L[4]-L[0])/8)
        if not (-1.5<st<9.5): continue   # a far head beside the column is placed by its ledger lines, not here: it is another mark
        col.append(o)
    # grow transitively once
    return col
res=collections.Counter(); lines=collections.defaultdict(list)
for b in (test.heads if __name__=='__main__' else []):
    t=test.truth.get((b['plate'],b['subj']))
    if not t: continue
    tp,was,where=t
    if not (-1<=round(b['pos'])<=9): continue
    I=ink(b['plate'],b['page']); sp=b['u']
    pool=ALL[(b['plate'],b['page'],staff_of(b))]
    col=column_of(b,pool)
    xa=min(c['box'][0] for c in col); xb=max(c['box'][2] for c in col)
    L=local_lines(I,nominal_lines(b),sp,(xa+xb)/2)
    others=others_of(b,pool,col)
    r=head_place(I,xa,xb,[(c['box'][1],c['box'][3]) for c in col],L,sp,others=others,hollow=any(test.grp(c['cls'])=='hollow' for c in col))
    g=test.grp(b['cls'])
    if r['place'] is not None: new='right' if r['place'][0]==tp else 'wrong'
    elif r.get('agree') and r['agree'][0] is not None: new='right' if r['agree'][0]==tp else 'wrong'
    else: new='abstain'
    res[(b['plate'],g,was,new)]+=1
    if (was,new) in (('right','wrong'),('wrong','right'),('wrong','wrong')) or (was=='wrong' and new=='abstain') or '-v' in sys.argv:
        lines[(was,new)].append(f"   {b['plate']} p{b['page']} {where:40s} {g:6s} n={len(col)} truth {tp:>3} seed {r['seedpos']} -> {r.get('place') or r.get('agree')} ({r['why']}) {b['subj']}\n        "+' | '.join(f"{h[0]} {h[1]} {h[2]}" for h in r['hyp'] if h[1]!='no' or '-vv' in sys.argv)[:600])
for pl in ('litolff','brahms'):
    for g in ('hollow','black'):
        row={k[2:]:v for k,v in res.items() if k[0]==pl and k[1]==g}
        print(f"{pl:8s}{g:7s} was right: stays right {row.get(('right','right'),0):4d}  GOES WRONG {row.get(('right','wrong'),0):3d}  cannot tell {row.get(('right','abstain'),0):3d} | was a step off: FIXED {row.get(('wrong','right'),0):3d}  still wrong {row.get(('wrong','wrong'),0):3d}  cannot tell {row.get(('wrong','abstain'),0):3d}")
for k in (('right','wrong'),('wrong','right'),('wrong','wrong'),('wrong','abstain')):
    print('\n',k,len(lines[k])); print('\n'.join(lines[k][:int(sys.argv[1]) if len(sys.argv)>1 and sys.argv[1].isdigit() else 40]))
if '-why' in sys.argv:
    print('\n== why the truth reading is refused, for heads written right that now cannot be told')
    C=collections.Counter(); EX=collections.defaultdict(list)
    for b in test.heads:
        t=test.truth.get((b['plate'],b['subj']))
        if not t or t[1]!='right' or not (-1<=round(b['pos'])<=9): continue
        I=ink(b['plate'],b['page']); sp=b['u']; pool=ALL[(b['plate'],b['page'],staff_of(b))]; col=column_of(b,pool)
        xa=min(c['box'][0] for c in col); xb=max(c['box'][2] for c in col); L=local_lines(I,nominal_lines(b),sp,(xa+xb)/2)
        others=others_of(b,pool,col)
        r=head_place(I,xa,xb,[(c['box'][1],c['box'][3]) for c in col],L,sp,others=others,hollow=any(test.grp(c['cls'])=='hollow' for c in col))
        if r['place'] is not None or (r.get('agree') and r['agree'][0] is not None): continue
        th=[h for h in r['hyp'] if h[0][0]==t[0]]
        key=(b['plate'],test.grp(b['cls']),r['why'], (th[0][1]+': '+ (th[0][2][0].split(':')[0].split(' ')[0]+' '+th[0][2][0].split(':')[1][:25] if th[0][2] else '')) if th else 'truth not a candidate')
        import re; key=(key[0],key[1],key[2],re.sub(r'[-\d.]+','#',key[3]))
        C[key]+=1; EX[key].append(f"{t[2]} {b['subj']}")
    for k,v in C.most_common(30): print(v,k,EX[k][:3])
