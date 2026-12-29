"""the page's own accent: the clean separate ones on the Breitkopf pages make one picture of the mark; that picture is looked for in the ink (staff lines lifted OR not) near every written note"""
from acc import *
from accv import tile
from sheet1 import sheet
def inword(q,W,sp): return any(b[0]-.2*sp<q['cx']<b[2]+.2*sp and b[1]-.2*sp<q['cy']<b[3]+.2*sp for b in W)
def build():
    T=[]
    for pl,p in PG:
        if pl!='bra': continue
        u,bw,nl,sp=find(pl,p); W,_=claims(pl,p)
        for q in u:
            if q['tag']!='cut' or inword(q,W,sp) or not(1.55<=q['w']<=2.3 and .7<=q['h']<=1.2) or q['fill']>.42: continue
            x0,y0,x1,y1=q['b']; m=nl[y0:y1,x0:x1].astype(np.float32); T.append(cv2.resize(m,(50,26)))
    A=np.mean(T,0); print('accents making the picture',len(T)); return A
def peaks(img,T,sp,w=1.86,h=.93,thr=.5):
    t=cv2.resize(T,(int(w*sp),int(h*sp))); t=cv2.copyMakeBorder(t,int(.12*sp),int(.12*sp),int(.1*sp),int(.02*sp),cv2.BORDER_CONSTANT,value=0)
    R=cv2.matchTemplate(img.astype(np.float32),t,cv2.TM_CCOEFF_NORMED); d=cv2.dilate(R,np.ones((int(.8*sp),int(.8*sp)))); ys,xs=np.nonzero((R==d)&(R>thr))
    return [(float(R[y,x]),x+t.shape[1]/2,y+t.shape[0]/2,(x,y,x+t.shape[1],y+t.shape[0])) for y,x in zip(ys,xs)]
if __name__=='__main__':
    T=build(); cv2.imwrite('acT.png',255-(cv2.resize(T,None,fx=6,fy=6)*255).astype(np.uint8)); keep=[]
    for pl,p in PG:
        bw,nl,sp=lifted(pl,p); ev,_=events(pl,p); W,A=claims(pl,p)
        for e in ev: e['U']=stem_tip(nl,e,sp,True);e['D']=stem_tip(nl,e,sp,False)
        P={}
        for img in(nl,bw):
            for w,h in((1.86,.93),(1.7,.85)):
                for s,x,y,b in peaks(img,T,sp,w,h):
                    k=next((k for k in P if abs(k[0]-x)<.5*sp and abs(k[1]-y)<.5*sp),None)
                    if k is None: P[(x,y)]=(s,b)
                    elif s>P[k][0]: P[k]=(s,b)
        for (x,y),(s,b) in P.items():
            q=dict(cx=x,cy=y,b=b); o=owner(q,ev,sp)
            iw=inword(q,W,sp); k=t=None;v='nonote'
            if o:
                k,t=o[1]['k'],o[1]['t'];v=AT.get(k,{}).get(t)
                if v is None: v='extra' if JD.get(k,{}).get('marks') else 'nj'
            keep.append(dict(pl=pl,p=p,s=s,q=q,k=k,t=t,v=v,word=iw,gap=o[0] if o else None))
    pickle.dump(keep,open('acc2.pkl','wb'))
    al=collections.Counter((k[0],v) for k,d in AT.items() for v in d.values()); print('his',al)
    for thr in(.5,.55,.6,.65,.7,.75):
        c=collections.Counter(); S=set()
        for r in sorted(keep,key=lambda r:-r['s']):
            if r['s']<thr or r['word']: continue
            if r['k'] and (r['k'],r['t']) in S: c[(r['pl'],'second at a note')]+=1; continue
            if r['k']: S.add((r['k'],r['t']))
            c[(r['pl'],r['v'])]+=1
        print(thr,dict(c))
