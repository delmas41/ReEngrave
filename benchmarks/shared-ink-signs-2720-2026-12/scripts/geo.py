"""2.720 probe: which sign boxes and notehead boxes touch by INK, staff and ledger lines out."""
import sys,os,json,gzip,numpy as np,cv2,pickle
from concurrent.futures import ProcessPoolExecutor
S='/private/tmp/claude-501/s/939606582134/scratchpad/'; L=S+'l2720/'
X=['lit.p%d'%n for n in(1,2,3,5,7,8,9)]+['bra.p%d'%n for n in(1,4,5,14,19,25)]
def thin(ink,mx):
    H,W=ink.shape; up=np.zeros((H,W),np.int16); r=np.zeros(W,np.int16)
    for y in range(H): r=np.where(ink[y],r+1,0); up[y]=r
    dn=np.zeros((H,W),np.int16); r=np.zeros(W,np.int16)
    for y in range(H-1,-1,-1): r=np.where(ink[y],r+1,0); dn[y]=r
    run=np.where(ink,up+dn-1,0); return run
def load(x):
    pg=x.split('.p')[1]; f=L+f'page/{x}.pkl'
    if os.path.exists(f): return pickle.load(open(f,'rb'))
    d=json.load(gzip.open(S+f'proof-run-1227/slices/{x}.slice.json.gz')); keep={}
    want={'glyph_box','staff_lines','claimed_area','sign_before_note_ink','sign_own_ink','accidental_staff_position','page_stroke','cell_box','glyph_strokes','head_oval','head_ink','staff_extent','staff_skew','page_mark_owner','mark_group'}
    for k in('observations','abstentions'):
        for o in d[k]:
            if o['quantity'] in want and str(o['subject']).split('/')[1:2]==[pg]: keep.setdefault(o['quantity'],[]).append({a:o.get(a) for a in('subject','value','detail','score','reader','reason')})
    os.makedirs(L+'page',exist_ok=True); pickle.dump(keep,open(f,'wb')); return keep
def masks(x):
    f=L+f'page/{x}.npz'
    if os.path.exists(f): z=np.load(f); return z['ink'],z['noline'],float(z['sp']),int(z['th'])
    g=np.load(S+f'l2719/pg/pg.{x}.npy')
    from tools.omr.preprocessing import binarize
    if g.ndim==2: g3=np.repeat(g[:,:,None],3,2)
    else: g3=g
    ink=binarize(g3)==0
    K=load(x); st=[o['value'] for o in K['staff_lines']]; ext={o['subject']:o['value'] for o in K.get('staff_extent',[])}
    sp=float(np.median([np.median(np.diff(v)) for v in st])); H,W=ink.shape
    run=thin(ink,0)
    v=[]
    for s in st:
        for y in s: r=run[int(y),::7]; v+=list(r[(r>0)&(r<sp*0.45)])
    th=int(np.median(v)); mx=int(round(th*1.7))
    lines=np.zeros((H,W),bool); win=int(sp*2)
    for s in st:
        s=[float(a) for a in s]; loc=(s[-1]-s[0])/4; prev=0.0
        # follow the five lines together, column window by window
        offs=[]
        for x0 in range(0,W,win):
            best=None
            for dy in range(-int(sp*.6),int(sp*.6)+1):
                q=sum(int((run[int(y+dy),x0:x0+win]>0).sum()) for y in s if 0<=int(y+dy)<H)-0.02*abs(dy)
                if best is None or q>best[0]: best=(q,dy)
            offs.append(best[1] if best[0]>win*2.5 else None)
        last=0; 
        for i,o in enumerate(offs):
            if o is None: offs[i]=next((q for q in offs[i:] if q is not None),last)
            else: last=o
        for i,x0 in enumerate(range(0,W,win)):
            for k in range(-7,12):
                yc=s[0]+k*loc+offs[i]; tol=(0.2 if 0<=k<=4 else 0.26)*sp
                a,b=int(max(0,yc-tol)),int(min(H,yc+tol+1))
                if b<=a: continue
                r=run[a:b,x0:x0+win]; lines[a:b,x0:x0+win]|=(r>0)&(r<=mx)
    no=ink&~lines
    np.savez_compressed(f,ink=ink,noline=no,sp=sp,th=th); return ink,no,sp,th
def fold(B,sp):
    out=[]
    for b in sorted(B,key=lambda b:-(b['conf'] or 0)):
        for o in out:
            if abs((o['box'][0]+o['box'][2])-(b['box'][0]+b['box'][2]))<.5*sp and abs((o['box'][1]+o['box'][3])-(b['box'][1]+b['box'][3]))<.5*sp: o['twins'].append((b['sub'],b['cls'],b['conf'])); break
        else: b['twins']=[]; out.append(b)
    return out
def one(x):
    K=load(x); ink,no,sp,th=masks(x)
    H=[];A=[]
    for o in K['glyph_box']:
        b=(o['detail'] or {}).get('bbox_page_px')
        if not b: continue
        c=str(o['value'][0]); r=dict(sub=o['subject'],cls=c,box=b,conf=o['score'])
        if c.lower().startswith('notehead'): H.append(r)
        elif c.lower().startswith('accidental'): A.append(r)
    H=fold(H,sp);A=fold(A,sp); P=[]
    for a in A:
        for h in H:
            ab,hb=a['box'],h['box']
            if ab[0]-hb[2]>.5*sp or hb[0]-ab[2]>.5*sp or ab[1]-hb[3]>.5*sp or hb[1]-ab[3]>.5*sp: continue
            pad=max(1,int(.24*sp)); X0=int(min(ab[0],hb[0]))-pad-2;Y0=int(min(ab[1],hb[1]))-pad-2;X1=int(max(ab[2],hb[2]))+pad+2;Y1=int(max(ab[3],hb[3]))+pad+2
            X0=max(0,X0);Y0=max(0,Y0)
            m=no[Y0:Y1,X0:X1]; z=np.zeros(m.shape,bool); za=z.copy(); zh=z.copy()
            za[int(ab[1])-pad-Y0:int(ab[3])+pad-Y0,int(ab[0])-pad-X0:int(ab[2])+pad-X0]=1
            zh[int(hb[1])-pad-Y0:int(hb[3])+pad-Y0,int(hb[0])-pad-X0:int(hb[2])+pad-X0]=1
            ea=z.copy(); eh=z.copy()
            ea[int(ab[1])-1-Y0:int(ab[3])+1-Y0,int(ab[0])-1-X0:int(ab[2])+1-X0]=1; eh[int(hb[1])-1-Y0:int(hb[3])+1-Y0,int(hb[0])-1-X0:int(hb[2])+1-X0]=1
            n,lab=cv2.connectedComponents((m&(za|zh)).astype(np.uint8),connectivity=8)
            hcx,hcy=(hb[0]+hb[2])/2,(hb[1]+hb[3])/2
            inside=ab[0]<=hcx<=ab[2] and ab[1]<=hcy<=ab[3]
            t=False;w=0
            for i in range(1,n):
                q=lab==i; na=int((q&ea&~eh).sum()); nh=int((q&eh&~ea).sum())
                if na>.03*sp*sp and nh>.12*sp*sp: t=True; w=max(w,min(na,nh))
            if t or inside: P.append(dict(a=a,h=h,touch=t,inside=inside,rel='sign_left' if (ab[0]+ab[2])/2<hcx else 'sign_right',dx=round(((ab[0]+ab[2])/2-hcx)/sp,2),dy=round(((ab[1]+ab[3])/2-hcy)/sp,2)))
    return x,sp,th,A,H,P
if __name__=='__main__':
    sys.path.insert(0,os.getcwd())
    with ProcessPoolExecutor(3) as ex: R=list(ex.map(one,sys.argv[1:] or X))
    pickle.dump(R,open(L+'geo.pkl','wb'))
    for x,sp,th,A,H,P in R: print(x,'sp',sp,'th',th,'signs',len(A),'heads',len(H),'touch',sum(p['touch'] and not p['inside'] for p in P),'inside',sum(p['inside'] for p in P))
