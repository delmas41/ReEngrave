"""HELD OUT: the frozen round-3 rule (0.93; two prints against a counted head, one against a refused one) on pages it was not made on.
Heads, boxes, places and staff lines straight from a record.  python3 r6.py NAME RECORD PUB pages|all skip,pages"""
import sys,gzip,json; sys.path.insert(0,'/private/tmp/claude-501/s/856574397030/scratchpad/probeEI')
import r3,r4,r5
from r3 import *
from tools.omr.staged import judged as J
import pathlib
name,rec,pub,pages,skip=sys.argv[1:6]; pl='brahms' if pub=='Brahms' else 'litolff-fullsize'
want=None if pages=='all' else set(map(int,pages.split(','))); no=set(map(int,skip.split(','))) if skip!='-' else set()
if rec.endswith('.gz'): d=json.load(gzip.open(rec)); it=lambda s:d[s]
else: it=lambda s:J.iter_array(pathlib.Path(rec),s)
H=collections.defaultdict(dict); lines={}
for sec in('observations','verdicts'):
    for o in it(sec):
        q=o['quantity']; p=o['subject'].split('/')
        if q not in('glyph_box','staff_lines','notehead_staff_position','notehead_position','notehead_is_not_a_notehead') : continue
        pg=int(p[1]); 
        if (want and pg not in want) or pg in no: continue
        if q=='staff_lines': lines[tuple(map(int,p[1:4]))]=o['value']
        elif p[0]!='glyph': continue
        elif q=='glyph_box':
            if (o.get('detail') or {}).get('category')=='notehead' and o['detail'].get('bbox_page_px'): H[o['subject']]['box']=o['detail']['bbox_page_px']; H[o['subject']]['cls']=o['value'][0]
        else: H[o['subject']][q]=(o.get('value'),o.get('reason'))
if rec.endswith('.gz'): del d
st=collections.defaultdict(list)
for g,h in H.items():
    if 'box' not in h or 'notehead_staff_position' not in h: continue
    if h.get('notehead_is_not_a_notehead',(None,))[0] is True or 'Small' in h['cls']: continue
    v=h.get('notehead_position',(None,None)); bp=h['notehead_staff_position'][0]
    if bp is None: continue
    pos=v[0] if v[0] is not None else round(bp)
    if not isinstance(pos,(int,float)): continue
    p=tuple(map(int,g.split('/')[1:5])); st[p[:3]].append(dict(pos=int(pos),box=bp,refused=v[1]=='ledger_not_read',blue=False,his=None,ref='',id=g,bx=h['box'],cell=p[3]))
C=[];HD={}
for k in st:
    if k not in lines: continue
    L=lines[k]; sp=(L[-1]-L[0])/4
    for side in(-1,1):
        v=sorted([h for h in st[k] if (h['pos']<=-1 if side<0 else h['pos']>=9)],key=lambda h:h['bx'][0]+h['bx'][2]); cs=[]
        for h in v:
            x=(h['bx'][0]+h['bx'][2])/2
            if cs and abs(x-cs[-1][0])<.6*sp: cs[-1][1].append(h)
            else: cs.append((x,[h]))
        for x,hs in cs:
            if not any(h['pos']<=-2 or h['pos']>=10 for h in hs): continue
            i=len(C); C.append(dict(pl=pl,p=k+(hs[0]['cell'],),t=round(x),side=side,cx=float(np.median([(h['bx'][0]+h['bx'][2])/2 for h in hs])),where='p%d s%d st%d cell%d'%(k+(hs[0]['cell'],)),sp=sp,his=[],our=[]))
            HD[i]=sorted(hs,key=lambda h:h['pos'])
print(len(C),'columns',sum(map(len,HD.values())),'heads')
r4.heads=lambda c:HD[[j for j,z in enumerate(C) if z is c][0]]
at=None
for c in sorted(C,key=lambda c:c['p']):
    if at!=c['p'][0]: at=c['p'][0]; B=page(pub,at)<128
    c['ey']=edge(B,lines[c['p'][:3]],c['cx'],c['side'],c['sp'])
r4.C=C; idx={id(c):i for i,c in enumerate(C)}; r4.heads=lambda c:HD[idx[id(c)]]
_dump=pickle.dump; pickle.dump=lambda o,f:None
r4.S='/private/tmp/claude-501/s/856574397030/scratchpad/probeEI/junk_'; import os; os.makedirs(r4.S+'probeEI',exist_ok=True); L,_=r4.alllinks(); pickle.dump=_dump
W=r5.whole(L,HD); pickle.dump((C,HD,W),open(S+'probeEI/r6.%s.pkl'%name,'wb'))
nb=collections.defaultdict(list)
for a,b,i,n in W:
    if n>=.93: nb[(a,i)].append((b,n)); nb[(b,i)].append((a,n))
c=collections.Counter()
for a,hs in HD.items():
    for i,m in enumerate(hs):
        v=collections.Counter(HD[b][i]['pos'] for b,n in nb.get((a,i),[]) if not HD[b][i]['refused'])
        if not v: c['no twin']+=1; continue
        p,n=v.most_common(1)[0]
        if len(v)>1: c['split']+=1; continue
        if p==m['pos']: c['same']+=1; continue
        if n>=(1 if m['refused'] else 2): c['FIRES']+=1; print('FIRE',a,i,C[a]['where'],m['id'],'ours',m['pos'],'box',round(m['box'],2),'refused' if m['refused'] else 'counted','->',p,'by',n,[(b,s) for b,s in nb[(a,i)]][:4])
        else: c['one against one']+=1
print(dict(c))
