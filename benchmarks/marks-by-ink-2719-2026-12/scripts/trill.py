"""trills: the page's own printed "tr" as the pattern. Breitkopf's is cut from an UNJUDGED page (p12); Litolff's two are used to find each other."""
from marks import *; from see import crop,sheet
from multiprocessing import Pool
import sys
P11=(1307,5387,1368,5445)
R=pickle.load(open('trscan.pkl','rb')); K=12.0
def cut(pl,p,x0,y0,x1,y1):
    d=prep(pl,p); f=K/d['sp']; m=d['nl'][y0:y1,x0:x1]; ys,xs=np.nonzero(m); m=m[ys.min():ys.max()+1,xs.min():xs.max()+1]; return cv2.resize(cv2.copyMakeBorder(m,4,4,4,4,cv2.BORDER_CONSTANT).astype(np.float32),None,fx=f,fy=f,interpolation=cv2.INTER_AREA)
def one(a):
    pl,p,seeds=a; d=prep(pl,p); sp=d['sp']; f=K/sp; out=[]; hb=np.array([[(b[0]+b[2])/2,(b[1]+b[3])/2] for b,s in allheads(pl,p)] or [[-999,-999]])
    for img in('nl','bw'):
        I=cv2.resize(d[img].astype(np.float32),None,fx=f,fy=f,interpolation=cv2.INTER_AREA)
        for n,T in seeds:
            for sc in(.94,1.0,1.06):
                t=cv2.resize(T,None,fx=sc,fy=sc,interpolation=cv2.INTER_AREA); r=cv2.matchTemplate(I,t,cv2.TM_CCOEFF_NORMED); dl=cv2.dilate(r,np.ones((7,7))); ys,xs=np.nonzero((r==dl)&(r>.45)); out+=[(float(r[y,x]),n,img,int((x+t.shape[1]/2)/f),int((y+t.shape[0]/2)/f)) for y,x in zip(ys,xs)]
    out=[o for o in out if not ((np.abs(hb[:,0]-o[3])<.95*sp)&(np.abs(hb[:,1]-o[4])<.75*sp)).any()]      # a notehead read there owns that ink
    k={}
    for n,_ in seeds:
        kk=[]
        for o in sorted([o for o in out if o[1]==n],reverse=True):
            if not any(abs(o[3]-z[3])<sp and abs(o[4]-z[4])<sp for z in kk): kk.append(o)
        k[n]=kk[:12]
    return pl,p,k
if __name__=='__main__':
    b=[r for r in R if r[:2]==('bra',12)][0][4]; sb=cut('bra',12,b[0],b[1]-4,b[2]-2,b[3]+4)
    J=truth('bra',1)[1]; H={}
    for pl,p in TRUTH:
        ev={(e['k'],e['t']):e for e in written(pl,p)}
        for k,r in truth(pl,p)[0].get('trill',{}).items(): H.setdefault((pl,p),[]).append((k,r,ev.get(k)))
    q=[h for h in H[('lit',8)]]; print([ (J[h[0][0]]['bar'],h[2]['bs']) for h in q])
    SL=[]
    for h in q:
        bar=J[h[0][0]]['bar']; bb=h[2]['bs'][0]; sp=prep('lit',8)['sp']; x=int((bb[0]+bb[2])/2); y=int(bb[1]); SL.append((bar,cut('lit',8,int(x-(1.05 if bar=='249' else 1.05)*sp),int(y-3.75*sp),int(x+(1.05 if bar=='249' else .85)*sp),int(y-1.95*sp))))
    sheet([cv2.cvtColor((255-255*np.clip(t,0,1)).astype(np.uint8),cv2.COLOR_GRAY2BGR).repeat(6,0).repeat(6,1)[:200,:260] for _,t in [('b',sb)]+SL],3,'trseed.png') if 0 else [cv2.imwrite('trseed%d.png'%i,(255-255*np.clip(t,0,1)).astype(np.uint8).repeat(6,0).repeat(6,1)) for i,(_,t) in enumerate([('b',sb)]+SL)]
    SL.append(('p11',cut('lit',11,*P11)))
    PB=[('bra',p,[('b',sb)]) for p in(1,2,4,5,6,7,8,10,12,14,15,16,17,18,19,20,21,22,24,25)]; PL=[('lit',p,SL) for p in range(16)]
    with Pool(4) as po: Z=po.map(one,PB+PL,chunksize=1)
    pickle.dump((Z,[('b',sb)]+SL),open('trill.pkl','wb')); 
    for pu,ns in(('bra',['b']),('lit',[n for n,_ in SL])):
        for n in ns:
            A=sorted([o+(pl,p) for pl,p,k in Z if pl==pu for o in k[n]],reverse=True)[:22]; print(pu,n,[('%s%d'%(o[5][0],o[6]),round(o[0],2)) for o in A]); sheet([crop(o[5],o[6],o[3],o[4],200,220,1.1,[],'%s%d %.2f %s'%(o[5][0],o[6],o[0],o[1])) for o in A],11,'tr_%s_%s.png'%(pu,n))
