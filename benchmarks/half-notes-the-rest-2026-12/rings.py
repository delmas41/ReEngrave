"""Scratch: independent CV census of hollow heads with a stem (not product code). ink=0 in page binary."""
import sys, pickle, json, numpy as np
from scipy import ndimage as ndi
S='/private/tmp/claude-501/s/885800263654/scratchpad/2444/'
def runs(mask, axis):
    # run length of True runs along axis, per pixel
    m = mask if axis==1 else mask.T
    out = np.zeros(m.shape, np.int32)
    for i in range(m.shape[0]):
        r = m[i]; 
        if not r.any(): continue
        d = np.diff(np.concatenate(([0], r.astype(np.int8), [0])))
        st = np.where(d==1)[0]; en = np.where(d==-1)[0]
        for a,b in zip(st,en): out[i,a:b] = b-a
    return out if axis==1 else out.T
def census(p):
    b=np.load(S+'p%d.npy'%p); st=pickle.load(open(S+'p%d.cells.pkl'%p,'rb'))
    sp=float(np.median([s['sp'] for s in st]))
    ink = b==0
    H=runs(ink,1); V=runs(ink,0)
    line = ink & (H>=2.0*sp) & (V<=max(4,round(0.38*sp)))
    ink2 = ink & ~line
    lab,n = ndi.label(~ink2)
    objs = ndi.find_objects(lab)
    # staff vertical bands
    bands=[(s['lines'][0], s['lines'][-1], s['bbox'][0], s['bbox'][2], s['sp']) for s in st]
    out=[]
    for i,sl in enumerate(objs,1):
        if sl is None: continue
        y0,y1=sl[0].start,sl[0].stop; x0,x1=sl[1].start,sl[1].stop
        h=y1-y0; w=x1-x0
        if not (0.25*sp<=w<=1.1*sp and 0.15*sp<=h<=0.8*sp): continue
        area=(lab[sl]==i).sum()
        if area < 0.06*sp*sp: continue
        cy=(y0+y1)/2; cx=(x0+x1)/2
        band=[bd for bd in bands if bd[2]-2<=cx<=bd[3]+2 and bd[0]-6*bd[4]<=cy<=bd[1]+6*bd[4]]
        if not band: continue
        # ring outer: ink extents around hole along its centre row/col
        r=int(round(cy)); c=int(round(cx))
        def ext(arr, start, step, lim):
            k=start; 
            while 0<=k<len(arr) and not arr[k] and abs(k-start)<lim: k+=step
            j=k
            while 0<=j<len(arr) and arr[j] and abs(j-start)<lim: j+=step
            return j
        row=ink2[r]; col=ink2[:,c]
        L=ext(row,c,-1,int(1.5*sp)); R=ext(row,c,1,int(1.5*sp))
        T=ext(col,r,-1,int(1.2*sp)); B=ext(col,r,1,int(1.2*sp))
        ow=R-L; oh=B-T
        # stem: a vertical run >= 2 sp in x in [L-2, R+2] whose span reaches within 0.7 sp of cy
        stem=None
        xs=range(max(0,L-3), min(ink.shape[1],R+4))
        best=0
        for x in xs:
            colx=ink[:,x]
            # find run through rows near cy
            for yy in (int(cy-0.5*sp), int(cy), int(cy+0.5*sp), int(T), int(B)):
                if 0<=yy<ink.shape[0] and colx[yy] and V[yy,x]>best:
                    best=V[yy,x]; stem=x
        out.append(dict(page=p, hole=[x0,y0,x1,y1], cx=cx, cy=cy, ring=[int(L),int(T),int(R),int(B)], ow=ow/sp, oh=oh/sp,
                        stem_len=best/sp, stem_x=stem, sp=sp))
    return out
if __name__=='__main__':
    allc=[]
    for p in [int(a) for a in sys.argv[1:]]:
        c=census(p); allc+=c; print(p, len(c), sum(1 for x in c if x['stem_len']>=2.2), flush=True)
    json.dump(allc, open(S+'rings_%s.json'%'_'.join(sys.argv[1:]),'w'))
