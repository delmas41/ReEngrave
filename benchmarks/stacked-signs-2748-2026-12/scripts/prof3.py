"""profile with the staff lines in; the bridged reach is taken with bare line ink set aside; the head's height from its own ink where it stands off the staff"""
from prof2 import *
def ink_y(n):
    ink,_=img(n['pub'],n['page']); b=n['box']; sp=n['sp']; cx=(b[0]+b[2])/2; cy=(b[1]+b[3])/2; L=[]
    for x in range(int(cx-.25*sp),int(cx+.25*sp)+1,2):
        yy=int(cy); col=ink[:,x]
        if not col[yy]: 
            # hollow: take the outer rim within a space
            r=np.nonzero(col[int(cy-.75*sp):int(cy+.75*sp)])[0]
            if len(r)>3: L.append((int(cy-.75*sp)+(r[0]+r[-1])/2,(r[-1]-r[0])/sp))
            continue
        a=yy
        while col[a-1] and yy-a<2*sp: a-=1
        e=yy
        while col[e+1] and e-yy<2*sp: e+=1
        L.append(((a+e)/2,(e-a)/sp))
    L=[v for v,h in L if .6<=h<=1.25]
    return float(np.median(L)) if len(L)>=3 else None
def notes_only(pub,pg):
    d=P[(pub,pg)]
    if '_h2' not in d:
        hb=collections.defaultdict(list)
        for s,b in d['boxes'].items():
            if str(b[0]).startswith('notehead') and s in d['written']: hb[tuple(map(int,s.split('/')[1:4]))].append(b[1])
        d['_h2']=hb
    return d['_h2']
def prev_limit2(n):
    sp=n['sp']; ys=[m['y'] for m in n['mates']]; lim=-9
    for b in notes_only(n['pub'],n['page'])[(n['page'],n['sys'],n['staff'])]:
        w=b[2]-b[0]; cy=(b[1]+b[3])/2; cx=(b[0]+b[2])/2
        if w<.7*sp or w>2.2*sp: continue
        if cx<n['lx']-.45*sp and min(ys)-4*sp<cy<max(ys)+4*sp: lim=max(lim,(b[2]-n['lx'])/sp)
    return lim
def prof3(n,y=None):
    ink,staff=img(n['pub'],n['page']); sp=n['sp']; 
    if y is None:
        y=n['y']
        if n['place']<-1 or n['place']>9:
            v=ink_y(n)
            if v is not None and abs(v-y)<1.2*sp: y=v
    m=dict(n); m['y']=y; p=profile(m); a=p['a']; h=p['h']; c=max(1,int(round(0.06*sp)))
    yy=int(round(y)); x0=int(n['lx']-3.2*sp); x1=int(n['lx']+0.05*sp)
    st=np.zeros_like(a); t=staff[max(0,yy-h):yy+h+1,x0:x1]; st[max(0,h-yy):max(0,h-yy)+t.shape[0]]=t
    w=np.zeros_like(a)
    for d in range(-c,c+1): w|=np.roll(a&~st,d,1)
    p['Ub'],p['Db']=bridged(w,h,sp); p['lim']=prev_limit2(n); p['yy']=y; p['a']=np.packbits(a);p['st']=np.packbits(st); p['sh']=a.shape
    return p
if __name__=='__main__':
    C=pickle.load(open(S+'cases%s.pkl'%HELD,'rb')); out={}
    for i in sorted(range(len(C)),key=lambda i:(C[i]['pub'],C[i]['page'])): out[i]=prof3(C[i])
    pickle.dump(out,open(S+'prof3%s.pkl'%HELD,'wb'))
    print('moved',sum(abs(out[i]['yy']-C[i]['y'])>.25*C[i]['sp'] for i in out))
