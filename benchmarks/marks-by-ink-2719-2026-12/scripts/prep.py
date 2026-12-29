"""page ink prep, cached: raw ink, ink with staff lines lifted, a mask of the staff-line rows, spacing, line thickness"""
import numpy as np,cv2,os,pickle,gzip,json,sys
S='/private/tmp/claude-501/s/939606582134/scratchpad/'
def page(pl,p): return np.array(np.load(S+'l2719/pg/pg.%s.p%d.npy'%(pl,p),mmap_mode='r'))
_g={}
def gather(pl,p):
    """the page's saved observations: quantity -> list"""
    if (pl,p) in _g: return _g[(pl,p)]
    f=S+'p2713/g.%s.p%d.pkl'%(pl,p); f2=S+'l2719/g/g.%s.p%d.pkl'%(pl,p)
    if os.path.exists(f): g=pickle.load(open(f,'rb'))
    elif os.path.exists(f2): g=pickle.load(open(f2,'rb'))
    else:
        r=json.loads(gzip.open(S+'proof-run-1227/slices/%s.p%d.slice.json.gz'%(pl,p)).read()); g={}
        want={'staff_lines','staff_extent','cell_box','glyph_box','head_ink','page_arc','direction_word','dynamic_page_read','page_mark','notehead_class','rest','repeat_dots','stem','notehead_staff_position_ink','dynamic_letters_ink','articulation_mark'}
        for o in r['observations']:
            if o['quantity'] in want and (o['subject'].split('/')+['x'])[1]==str(p): g.setdefault(o['quantity'],[]).append(o)
        os.makedirs(S+'l2719/g',exist_ok=True); pickle.dump(g,open(f2,'wb'))
    _g[(pl,p)]=g; return g
def staves(pl,p):
    g=gather(pl,p); ext={o['subject']:o['value'] for o in g['staff_extent'] if 'value' in o}; out={}
    for o in g['staff_lines']:
        if not o.get('value'): continue
        a=o['subject'].split('/'); out[(int(a[2]),int(a[3]))]=(o['value'],ext.get(o['subject']))
    return out
def rows(bw,sts,sp):
    """each staff line's own row, followed along the page in windows"""
    H,W=bw.shape; R={}
    for k,(ln,x) in sts.items():
        for i,L in enumerate(ln):
            y0=int(L-.45*sp);y1=int(L+.45*sp)
            if y0<0 or y1>=H: continue
            w=int(4*sp); xs=[];ys=[]
            for x in range(0,W,w):
                pr=bw[y0:y1,x:x+w].mean(1)
                if pr.max()<.35: continue
                xs.append(x+w/2); ys.append(y0+int(np.argmax(np.convolve(pr,np.ones(3)/3,'same'))))
            if xs: R[(k,i)]=(np.array(xs),np.array(ys))
    return R
def lift(bw,R,sp,T=None):
    H,W=bw.shape; out=bw.copy(); th=[]; M=np.zeros_like(bw)
    for (xs_,ys_) in R.values():
        for xc,r in zip(xs_,ys_):
            w=int(4*sp); x=int(xc-w/2); xx=np.arange(x,min(W,x+w)); xx=xx[bw[r,xx]>0]
            if len(xx)<5: continue
            up=np.zeros(len(xx),int);dn=np.zeros(len(xx),int);alive=np.ones(len(xx),bool)
            for k in range(1,int(sp*.6)):
                if r-k<0: break
                alive&=bw[r-k,xx]>0; up+=alive
            alive=np.ones(len(xx),bool)
            for k in range(1,int(sp*.6)):
                if r+k>=H: break
                alive&=bw[r+k,xx]>0; dn+=alive
            t=up+dn+1; m=np.median(t); th.append(m)
            if T is None: continue
            thin=t<=max(T*1.5,T+2)
            for X,u,d in zip(xx[thin],up[thin],dn[thin]): out[r-u:r+d+1,X]=0
            hw=int(round(T/2))+1; M[max(0,r-hw):r+hw+1,x:x+w]=1
    return out,M,float(np.median(th)) if th else 0
_c={}
def prep(pl,p):
    if (pl,p) in _c: return _c[(pl,p)]
    f=S+'l2719/prep/%s.%d.pkl'%(pl,p)
    if os.path.exists(f):
        d=pickle.load(open(f,'rb')); sh=d['shape']
        for k in('bw','nl','M'): d[k]=np.unpackbits(d[k],axis=1)[:,:sh[1]]
    else:
        bw=(page(pl,p)<150).astype(np.uint8); st=staves(pl,p); sp=float(np.median([(v[0][-1]-v[0][0])/4 for v in st.values()]))
        R=rows(bw,st,sp); T=lift(bw,R,sp)[2]; nl,M,_=lift(bw,R,sp,T)
        d=dict(bw=np.packbits(bw,axis=1),nl=np.packbits(nl,axis=1),M=np.packbits(M,axis=1),sp=sp,T=T,shape=bw.shape,R=R,st=st)
        os.makedirs(S+'l2719/prep',exist_ok=True); pickle.dump(d,open(f,'wb')); d=dict(d,bw=bw,nl=nl,M=M)
    _c.clear(); _c[(pl,p)]=d; return d
TRUTH=[('bra',p) for p in(1,4,5,14,19,25)]+[('lit',p) for p in(1,2,3,5,7,8,9)]
if __name__=='__main__':
    for a in sys.argv[1:]:
        pl,p=a.split(':'); d=prep(pl,int(p)); print(a,d['shape'],'sp %.1f T %.1f'%(d['sp'],d['T']),flush=True)
