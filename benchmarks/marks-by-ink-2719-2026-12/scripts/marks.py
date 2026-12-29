"""2.719 dry reader. Stage A: small marks of their own, page-wide, from ink. Stage B: whose note. Stage C: refusals."""
from prep import *
import collections
from fractions import Fraction
# ---------- A. the marks
def small(d):
    """separate small pieces of ink, staff lines lifted; sizes in staff spaces"""
    nl,bw,sp,M=d['nl'],d['bw'],d['sp'],d['M']; n,lab,sta,cen=cv2.connectedComponentsWithStats(nl,connectivity=8); P=[]
    for i in range(1,n):
        x,y,w,h,a=map(int,sta[i])
        if w<.18*sp or h<.18*sp or w>.95*sp or h>1.25*sp or a<.03*sp*sp: continue
        m=lab[y:y+h,x:x+w]==i; P.append(feat(m,x,y,d,i))
    return P,lab,sta
def feat(m,x,y,d,i):
    sp=d['sp']; h,w=m.shape; a=int(m.sum()); yy,xx=np.nonzero(m); n3=max(2,h//3)
    wt=m[:n3].sum(1).mean(); wb=m[-n3:].sum(1).mean()
    dt=cv2.distanceTransform(np.pad(m.astype(np.uint8),2),cv2.DIST_L2,5); r=float(dt.max())
    (ex,ey),(ea,eb),_=cv2.fitEllipse(np.stack([xx,yy],1).astype(np.float32)) if a>=6 and h>2 and w>2 else ((0,0),(w,h),0)
    # raw piece: does it stand clear of everything, staff lines too?
    Y0,Y1,X0,X1=max(0,y-2),y+h+2,max(0,x-2),x+w+2; rim=d['bw'][Y0:Y1,X0:X1].copy(); k=np.zeros_like(rim); k[y-Y0:y-Y0+h,x-X0:x-X0+w]=m; k=cv2.dilate(k,np.ones((3,3),np.uint8)); rim[k>0]=0
    ring=cv2.dilate(k,np.ones((3,3),np.uint8))>0; ring&=k==0; touch=float(d['bw'][Y0:Y1,X0:X1][ring].mean()) if ring.any() else 0
    online=float(d['M'][y:y+h,x:x+w][m].mean())
    return dict(b=(x,y,x+w,y+h),w=w/sp,h=h/sp,fill=a/(w*h),area=a/sp/sp,cx=float(xx.mean()+x),cy=float(yy.mean()+y),r=r/sp,round=a/(np.pi*max(w,h)**2/4),ell=eb/max(ea,.1),wt=wt/sp,wb=wb/sp,touch=touch,online=online,lab=i)
def dotsize(P):
    """the page's own dot: its clean, round, separate pieces"""
    q=[p for p in P if .28<=p['h']<=.6 and .8<=p['w']/p['h']<=1.25 and p['fill']>=.7 and p['touch']==0]
    return float(np.median([(p['w']+p['h'])/2 for p in q])) if len(q)>=5 else .42
def kind(q,D):
    """round dot, wedge (one end a point), or neither"""
    rw,rh=q['w']/D,q['h']/D; tp=q['wt']/max(q['wb'],.04); q['point']=None
    tp=max(tp,1/tp) if tp else 9; side='dn' if q['wt']>q['wb'] else 'up'; on=q['online']>.12
    if .30<=q['w']<=.75 and .45<=q['h']<=1.15 and q['fill']>=.5 and q['h']>=1.0*q['w'] and tp>=(1.3 if q['h']>=.72 else (1.3 if q['h']>=1.2*q['w'] else 1.65) if not on else 1.36 if q['h']>=.58 else 9):
        q['point']=side; return 'wedge'
    if .2<=q['w']<.3 and .5<=q['h']<=1.0 and q['fill']>=.6 and tp>=1.65 and not on: q['point']=side; return 'wedge'
    if .24<=q['w'] and .24<=q['h'] and rw<=1.5 and rh<=1.5 and .62<=q['w']/q['h']<=1.6 and q['fill']>=.55: return 'dot'
    if .24<=q['w'] and rw<=1.5 and .62<=rh<=2.1 and q['fill']>=.55 and q['online']>.12: return 'dot'
    return None
def rows_of(Q,sp):
    """three or more marks of one size in an even row at one height: the strokes of one repeated note"""
    for q in Q: q['row']=None
    for q in sorted(Q,key=lambda q:q['cx']):
        if q['row']: continue
        r=[q]
        while 1:
            n=[z for z in Q if z['row'] is None and .55*sp<z['cx']-r[-1]['cx']<2.2*sp and min(abs(z["b"][1]-r[-1]['b'][1]),abs(z['b'][3]-r[-1]['b'][3]))<.15*sp and abs(z['cy']-r[-1]['cy'])<.3*sp and abs(z['h']-q['h'])<.35 and abs(z['w']-q['w'])<.25]
            if len(r)>1: s0=min(b_['cx']-a_['cx'] for a_,b_ in zip(r,r[1:])); n=[z for z in n if min(abs((z['cx']-r[-1]['cx'])-s0),abs((z['cx']-r[-1]['cx'])-2*s0),abs((z['cx']-r[-1]['cx'])-3*s0))<.25*sp]
            if not n: break
            r.append(min(n,key=lambda z:z['cx']))
        if len(r)>=4:
            for z in r: z['row']=(r[0]['cx'],r[-1]['cx'],len(r))
# ---------- B. the notes
def allheads(pl,p):
    """every notehead box of the gather with its ink box: (box, subject)"""
    g=gather(pl,p); hi={o['subject']:o['detail'].get('page_box') for o in g['head_ink'] if o.get('detail')}; out=[]
    for o in g['glyph_box']:
        if o.get('value') and o['value'][0].startswith('notehead') and (o.get('score') or 0)>.4: out.append((tuple(hi.get(o['subject']) or o['detail']['bbox_page_px']),o['subject']))
    return out
_H=None
def SPC(pl,p): return prep(pl,p)['sp']
def written(pl,p):
    """written notes standing in one column at one onset = one event"""
    global _H
    if _H is None: _H=pickle.load(open(S+'l2719/base.pkl','rb'))
    g=gather(pl,p); hi={o['subject']:o['detail'].get('page_box') for o in g['head_ink'] if o.get('detail')}; ev=[]; wr=set()
    for k,hs in _H[1].items():
        if k[:2]!=(pl,p): continue
        dd=collections.defaultdict(list)
        for h in hs:
            if h.get('rg'): wr.add(h['rg'])
            if h['kind']=='note' and h.get('box') and h['onset'] is not None: dd[round(float(Fraction(h['onset'])),3)].append(tuple(hi.get(h['rg']) or h['box']))
        for t,bs in dd.items(): ev.append(dict(k=k,t=t,bs=bs,written=True))
    # a head we saw and did not write owns its dots too
    have=[b for e in ev for b in e['bs']]
    for b,s in allheads(pl,p):
        ar=lambda c:max(1,(c[2]-c[0])*(c[3]-c[1])); io=lambda c:max(0,min(b[2],c[2])-max(b[0],c[0]))*max(0,min(b[3],c[3])-max(b[1],c[1]))
        if b[2]-b[0]<.95*SPC(pl,p) or s in wr or any(io(c)>.35*min(ar(b),ar(c)) for c in have): continue
        ev.append(dict(k=None,t=None,bs=[b],written=False)); have.append(b)
    return ev
def stem(nl,e,sp,up):
    """the stem that leaves this event on this side, walked in ink: (length past the head, x, y of its far end)"""
    H_,W=nl.shape; best=None
    x0,x1,T,B=e['x0'],e['x1'],e['T'],e['B']
    for x in list(range(int(x0)-3,int(x0)+7))+list(range(int(x1)-7,int(x1)+4))+(list(range(int(e['X'])-4,int(e['X'])+5)) if x1-x0>1.9*sp else []):
        if not 0<=x<W: continue
        y=int(T if up else B); y+=int(.35*sp) if up else -int(.35*sp); gap=0; s=-1 if up else 1; last=y
        while 0<y<H_-1 and gap<=int(.3*sp):
            if nl[y,x]: last=y;gap=0
            else: gap+=1
            y+=s
        L=((T-last) if up else (last-B))/sp
        if L>1.0 and (best is None or L>best[0]): best=(L,x,last)
    return best
def ready(ev,nl,sp,again=False):
    for e in ev:
        bs=e['bs']; e['x0']=min(b[0] for b in bs);e['x1']=max(b[2] for b in bs);e['T']=min(b[1] for b in bs);e['B']=max(b[3] for b in bs)
        e['X']=float(np.median([(b[0]+b[2])/2 for b in bs])); e['Xs']=[(b[0]+b[2])/2 for b in bs]
        e['Xt']=(lambda b:(b[0]+b[2])/2)(min(bs,key=lambda b:b[1])); e['Xb']=(lambda b:(b[0]+b[2])/2)(max(bs,key=lambda b:b[3]))
        e['up']=stem(nl,e,sp,True);e['dn']=stem(nl,e,sp,False)
    if again: return ev
    # a head we did not write that hangs on a written note's stem is that note's head
    drop=[]
    for u in ev:
        if u['written']: continue
        for e in ev:
            if not e['written']: continue
            for st,lo,hi in((e['up'],e['up'] and e['up'][2],e['T']),(e['dn'],e['B'],e['dn'] and e['dn'][2])):
                if st and (abs(st[1]-u['x0'])<.3*sp or abs(st[1]-u['x1'])<.3*sp) and lo-.35*sp<=(u['T']+u['B'])/2<=hi+.35*sp and abs(u['X']-e['X'])<.5*sp: e['bs']=e['bs']+u['bs']; drop.append(id(u)); break
            else: continue
            break
    return ready([e for e in ev if id(e) not in drop],nl,sp,True) if drop else ev
def places(q,e,sp,dxm=.45):
    """is q over or under this note? (how, gap to the note's end in spaces, up, dx)"""
    out=[]
    for up in(True,False):
        edge=e['T'] if up else e['B']; st=e['up'] if up else e['dn']; hx=e['Xt'] if up else e['Xb']
        lo=hi=hx
        if len(e['bs'])>1 and max(e['Xs'])-min(e['Xs'])>.6*sp: lo,hi=min(e['Xs']),max(e['Xs'])
        g=((edge-q['b'][3]) if up else (q['b'][1]-edge))/sp
        if (q['cy']>edge if up else q['cy']<edge): continue
        if st:
            lo2,hi2=min(lo,st[1]),max(hi,st[1]); tg=((st[2]-q['b'][3]) if up else (q['b'][1]-st[2]))/sp
        else: lo2,hi2,tg=lo,hi,None
        dx=max(lo2-q['cx'],q['cx']-hi2,0)/sp; dxh=max(lo-q['cx'],q['cx']-hi,0)/sp
        if tg is None:
            if dxh<=dxm: out.append(('head',max(g,0),up,dxh))
        elif tg>=-.6:
            if dx<=dxm: out.append(('tip',max(tg,0),up,dx))
        elif dxh<=.3: out.append(('stem',max(min(g,-tg),0),up,dxh))
    return min(out,key=lambda t:t[1]) if out else None
REACH=dict(head=1.6,tip=.95,stem=1.6)
PEN=dict(head=0,tip=.5,stem=.3)
def owner(q,ev,sp,reach=2.2):
    c=[]
    for e in ev:
        if e['x1']<q['cx']-1.6*sp or e['x0']>q['cx']+1.6*sp: continue
        z=places(q,e,sp)
        if not z or z[1]>REACH[z[0]]: continue
        away=q.get('kind')=='wedge' and q['point'] and q['point']!=('dn' if z[2] else 'up')
        c.append((z[1]+PEN[z[0]]+(1.0 if away else 0),z,e))
    c.sort(key=lambda t:t[0]); return c
# ---------- truth
_T=None
def truth(pl,p):
    global _T
    if _T is None:
        allit,_=pickle.load(open(S+'l2719/items.pkl','rb')); rows=pickle.load(open(S+'l2719/base.pkl','rb'))[0]; _T={}
        for r in rows:
            if r['verdict']!='wrong' and r['t'] is not None: _T.setdefault((r['pl'],r['p']),{}).setdefault('st',{})[((r['pl'],r['p'])+tuple(r['key'][-3:]),round(float(r['t']),3))]=r
        for i in allit:
            for kd in('accent','trill','fermata'):
                if i['kind']=='mark:'+kd and i['verdict']!='wrong' and i.get('t') is not None: _T.setdefault((i['pl'],i['p']),{}).setdefault(kd,{})[((i['pl'],i['p'],i['system'],i['staff'],i['cell']),round(float(i['t']),3))]=i
        _T['J']=pickle.load(open(S+'l2719/judged.pkl','rb'))
    return _T.get((pl,p),{}),_T['J']
