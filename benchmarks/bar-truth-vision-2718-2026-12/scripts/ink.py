"""page ink with staff lines lifted; small pieces (dots) per page. INK only."""
import numpy as np,pickle,cv2,os
S='/private/tmp/claude-501/s/939606582134/scratchpad/'
PG=[('bra',p) for p in(1,4,5,14,19,25)]+[('lit',p) for p in(1,2,3,5,7,8,9)]
def page(pl,p): return np.array(np.load(S+'l2718/pg/pg.%s.p%d.npy'%(pl,p)))
def staves(pl,p):
    g=pickle.load(open(S+'p2713/g.%s.p%d.pkl'%(pl,p),'rb'))
    ext={o['subject']:o['value'] for o in g['staff_extent'] if 'value' in o}
    out={}
    for o in g['staff_lines']:
        a=o['subject'].split('/'); out[(int(a[2]),int(a[3]))]=(o['value'],ext.get(o['subject']))
    cells={tuple(map(int,o['subject'].split('/')[2:])):o['value'] for o in g['cell_box'] if 'value' in o}
    return out,cells,g
def lift(bw,sts,sp,T=None):
    if T is None: T=lift(bw,sts,sp,1e-6)[1]
    """remove staff-line ink: a vertical run no taller than 1.6 line thickness that crosses the line's own local row. returns ink without lines, thickness"""
    H,W=bw.shape; out=bw.copy(); th=[]
    for (ln,_x) in sts.values():
        for L in ln:
            y0=int(L-0.45*sp);y1=int(L+0.45*sp); 
            if y0<0 or y1>=H: continue
            # local row tracked in windows of 4 sp, by darkest row profile
            w=int(4*sp); prev=None
            for x in range(0,W,w):
                b=bw[y0:y1,x:x+w]; pr=b.mean(1)
                if pr.max()<0.35: continue
                r=int(np.argmax(np.convolve(pr,np.ones(3)/3,'same')))
                # thickness: median run through r
                col=b[r]>0
                if col.sum()<5: continue
                xs=np.nonzero(col)[0]
                up=np.zeros(len(xs),int);dn=np.zeros(len(xs),int);alive=np.ones(len(xs),bool)
                k=1
                while alive.any() and k<sp*0.6 and r-k>=0-y0:
                    alive&=bw[y0+r-k,x+xs]>0; up+=alive;k+=1
                alive=np.ones(len(xs),bool);k=1
                while alive.any() and k<sp*0.6:
                    alive&=bw[y0+r+k,x+xs]>0; dn+=alive;k+=1
                t=up+dn+1; med=np.median(t); th.append(med)
                thin=t<=max(T*1.5,T+2)
                for X,u,d in zip(xs[thin],up[thin],dn[thin]): out[y0+r-u:y0+r+d+1,x+X]=0
    return out,float(np.median(th)) if th else 0
def pieces(pl,p,force=False):
    f=S+'l2718/pc.%s.p%d.pkl'%(pl,p)
    if os.path.exists(f) and not force: return pickle.load(open(f,'rb'))
    im=page(pl,p); bw=(im<150).astype(np.uint8)
    st,cells,g=staves(pl,p); sp=float(np.median([(v[0][-1]-v[0][0])/4 for v in st.values()]))
    nl,th=lift(bw,st,sp)
    n,lab,sta,cen=cv2.connectedComponentsWithStats(nl,connectivity=8)
    n2,lab2,sta2,_=cv2.connectedComponentsWithStats(bw,connectivity=8)
    P=[]
    for i in range(1,n):
        x,y,w,h,a=sta[i]
        if w<0.15*sp or h<0.15*sp or w>0.85*sp or h>1.15*sp: continue
        cx,cy=cen[i]; l2=lab2[int(round(cy)),int(round(cx))] if bw[int(round(cy)),int(round(cx))] else 0
        P.append(dict(b=(int(x),int(y),int(x+w),int(y+h)),w=w/sp,h=h/sp,fill=a/(w*h),area=a/sp/sp,alone=bool(l2 and sta2[l2][4]<=a*1.25),cx=float(cx),cy=float(cy)))
    r=dict(sp=sp,th=th/sp,P=P); pickle.dump(r,open(f,'wb')); return r
if __name__=='__main__':
    import time
    for pl,p in PG:
        t=time.time(); r=pieces(pl,p,True); print(pl,p,'sp %.1f th %.2f n %d round %d  %.0fs'%(r['sp'],r['th'],len(r['P']),sum(0.24<=q['w']<=.6 and .24<=q['h']<=.6 and q['fill']>.62 for q in r['P']),time.time()-t),flush=True)
