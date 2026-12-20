"""The measure, one pure function: where a column of heads' ink sits against its own staff's lines.
Input: ink (bool page raster), column (xa, xb), seeds (per head: (y0, y1), where to look), lines (the five staff lines AT this x), sp.
Output: per head a place (integer staff step, 0 = top line, down positive) or None with why and how close."""
import itertools, numpy as np
SHOW_BLACK,CLEAR_BLACK=0.30,0.22    # black: on a line >=0.30 sp each side; in a space <=0.22 sp past a line (judged: line q05 0.25/0.38, space q95 0.20/0.07)
SHOW_HOLLOW,CLEAR_HOLLOW=0.40,0.32  # hollow (taller on Litolff): line q05 0.44, space q95 0.31
VIRTUAL_SLACK=0.15                  # past a ledger step with no line there, a head may run on a little
def _rows(ink, xa, xb, ya, yb, sp, lines):
    H,W=ink.shape
    win=ink[ya:yb, xa:xb]
    # stem columns: ink right down a stretch of rows above or below (a stem is no part of the head)
    def stem(a0,a1):
        a0=max(0,int(a0)); a1=min(H,int(a1))
        return ink[a0:a1,xa:xb].mean(axis=0)>=0.6 if a1-a0>=6 else np.zeros(xb-xa,bool)
    return win
def column_profile(ink, xa, xb, ytop, ybot, sp):
    """the column's own columns, stems taken out: a stem is a NARROW group of columns (at most 0.3 sp wide) whose ink runs on unbroken
    at least 0.7 sp beyond the head (above its top or below its bottom). A beam or an arc crossing is wide, and stays."""
    H,W=ink.shape; n=xb-xa
    def runs(y_start, step):
        out=np.zeros(n)
        for j in range(n):
            y=int(round(y_start)); c=0
            while 0<=y<H and ink[y,xa+j] and c<2*sp: c+=1; y+=step
            out[j]=c
        return out
    # start a little inside the head's seed edge so a stem joined to the head is followed out of it
    up=runs(ytop+0.15*sp,-1); dn=runs(ybot-0.15*sp,1)
    long_=(np.maximum(up,dn)>=0.7*sp+0.15*sp)
    keep=np.ones(n,bool); j=0
    while j<n:
        if long_[j]:
            k=j
            while k<n and long_[k]: k+=1
            if k-j<=max(2,0.3*sp): keep[max(0,j-1):min(n,k+1)]=False
            j=k
        else: j+=1
    if keep.sum()<0.5*n: keep[:]=True
    return keep
def head_place(ink, xa, xb, seeds, lines, sp, occ_thr=0.25, show=None, clear=None, others=(), hollow=False):
    if show is None: show=SHOW_HOLLOW if hollow else SHOW_BLACK
    if clear is None: clear=CLEAR_HOLLOW if hollow else CLEAR_BLACK
    H,W=ink.shape; hs=sp/2.0
    xa=max(0,int(round(xa))); xb=min(W,int(round(xb)))
    L=[float(v) for v in lines]; L0=L[0]; L4=L[-1]
    ytop=min(s[0] for s in seeds); ybot=max(s[1] for s in seeds)
    ya=max(0,int(ytop-2.5*sp)); yb=min(H,int(ybot+2.5*sp))
    keep=column_profile(ink,xa,xb,ytop,ybot,sp)
    win=ink[ya:yb,xa:xb][:,keep]
    valid=np.ones_like(win,bool)
    cols=np.arange(xa,xb)[keep]
    for (ox0,oy0,ox1,oy1) in others:   # another boxed mark's area: not this column's ink, and not its absence either
        r0=max(ya,int(oy0)); r1=min(yb,int(np.ceil(oy1))); cm=(cols>=ox0)&(cols<ox1)
        if r1>r0 and cm.any(): valid[r0-ya:r1-ya][:,cm]=False
    nv=valid.sum(axis=1)
    frac=np.where(nv>=max(2,0.4*len(cols)),(win&valid).sum(axis=1)/np.maximum(nv,1),0.0); occ=frac>=occ_thr
    if hollow:
        # a hollow head's row through its hole is two walls: inked at both sides of the column counts as the head's row
        for k in range(len(occ)):
            if not occ[k]:
                idx=np.flatnonzero(win[k]&valid[k])
                if len(idx)>=2 and (idx[-1]-idx[0]+1)>=0.6*len(cols) and frac[k]>=0.12: occ[k]=True
    ys=np.arange(ya,yb)
    # line rows: near a staff line AND the line runs on across a wide stretch either side of the column (its own thickness, measured here)
    wa=max(0,int(xa-3*sp)); wb=min(W,int(xb+3*sp)); g=int(0.3*sp)
    fcols=np.array([x for x in range(wa,wb) if not (xa-g<=x<xb+g)])
    fl=ink[ya:yb][:,fcols] if len(fcols) else np.zeros((len(ys),0),bool)
    fv=np.ones_like(fl,bool)
    for (ox0,oy0,ox1,oy1) in others:   # another head beside the column is not the line
        r0=max(ya,int(oy0)); r1=min(yb,int(np.ceil(oy1))); cm=(fcols>=ox0)&(fcols<ox1) if len(fcols) else np.zeros(0,bool)
        if r1>r0 and cm.any(): fv[r0-ya:r1-ya][:,cm]=False
    fn=fv.sum(axis=1)
    lf=np.where(fn>=3,(fl&fv).sum(axis=1)/np.maximum(fn,1),0.0)
    isline=np.zeros(len(ys),bool)
    for l in L: isline|=(np.abs(ys-l)<=0.3*sp)&(lf>=0.7)
    # a hollow head's hole: a row of the column with ink, then white, then ink (the white is enclosed)
    def holerow(k):
        r=win[k]&valid[k]
        idx=np.flatnonzero(r)
        if len(idx)<2: return False
        inner=~r[idx[0]:idx[-1]+1]
        return inner.sum()>=max(2,0.15*len(cols)) and not isline[k]
    # staff step of a row against the lines AT this x (piecewise between the five lines, the mean gap beyond them)
    gap=(L4-L0)/4.0
    def pos_of(y):
        if y<=L0: return (y-L0)/(gap/2)
        if y>=L4: return 8+(y-L4)/(gap/2)
        i=min(3,int(np.searchsorted(L,y))-1); return 2*i+2*(y-L[i])/(L[i+1]-L[i])
    def y_of(p):
        if p<=0: return L0+p*gap/2
        if p>=8: return L4+(p-8)*gap/2
        i=min(3,int(p//2)); return L[i]+(p-2*i)/2*(L[i+1]-L[i])
    def edge(l_pos, side):
        """first row index beyond the line at step l_pos on side -1 (above) / +1 (below); a ledger step (no staff line) -> the row at it"""
        yl=y_of(l_pos); i=int(round(yl))-ya
        if 0<=l_pos<=8:
            j=i
            # walk through this line's own rows
            k=i
            while 0<=k<len(ys) and (isline[k] or abs(ys[k]-yl)<1.0): k+=side
            return k+side   # one row more: the line's own soft edge is not the head's ink
        return i
    fullwin=ink[ya:yb,xa:xb]
    def extent(k):
        # how wide the row's ink reaches across the column, stems included (a stem on a head's side is the edge of its width),
        # given ink of its own beside any stem
        if frac[k]<0.2: return 0.0
        idx=np.flatnonzero(fullwin[k]); return (idx[-1]-idx[0]+1)/fullwin.shape[1] if len(idx) else 0.0
    def depth(l_pos, side):
        """head ink attached to the line on that side: contiguous inked rows from the line's edge, in sp; and whether it reached the next line.
        ATTACHED means head-wide where it meets the line (a head is wide at a line it sits on or against; a stroke or an arc's end crossing is not)"""
        k=edge(l_pos,side); n=0; nxt=y_of(l_pos+2*side)
        near=[kk for kk in range(k,k+side*max(2,int(round(0.15*sp))),side) if 0<=kk<len(ys)]
        if not near or max(extent(kk) for kk in near)<0.6: return 0.0, False
        solid=(lambda kk: occ[kk]) if hollow else (lambda kk: frac[kk]>=0.5)   # a black head is solid ink; a beam or slur crossing it is not
        while 0<=k<len(ys) and solid(k) and not isline[k] and (ys[k]-nxt)*side<0: n+=1; k+=side
        reached= (0<=k<len(ys) and isline[k])
        return n/sp, reached
    seedpos=[pos_of((s[0]+s[1])/2) for s in seeds]
    cands=[[p for p in range(int(np.floor(sp_-1.5)),int(np.ceil(sp_+1.5))+1) if abs(p-sp_)<=1.5] for sp_ in seedpos]
    D={}
    def dep(l,side):
        if (l,side) not in D: D[(l,side)]=depth(l,side)
        return D[(l,side)]
    out_depth={}
    for l in range(-2,11,2):
        for side in (-1,1): out_depth[(l,side)]=dep(l,side)[0]
    results=[]
    for P in itertools.product(*cands):
        order=np.argsort(seedpos); Ps=[P[i] for i in order]
        if any(Ps[i+1]-Ps[i]<2 for i in range(len(Ps)-1)): continue
        if min(Ps)<-1 or max(Ps)>9: continue
        verdict='fits'; why=[]; close=[]
        for p in Ps:
            if p%2==0:
                for side in (-1,1):
                    d,_=dep(p,side)
                    if d<clear: verdict='no'; why.append(f'line {p}: nothing on side {side:+d}')
                    elif d<show and verdict=='fits': verdict='unsure'; why.append(f'line {p}: {d:.2f}sp on side {side:+d}')
                    close.append(d-show)
                da,db=dep(p,-1)[0],dep(p,1)[0]
                if min(da,db)>=clear and min(da,db)<0.5*max(da,db): verdict='no'; why.append(f'line {p}: not the same on both sides ({da:.2f}/{db:.2f}sp)')
                if hollow:
                    yl=y_of(p)
                    for side in (-1,1):
                        k=edge(p,side); ok=False
                        for kk in range(k, k+side*int(0.35*sp), side):
                            if 0<=kk<len(ys) and holerow(kk): ok=True; break
                        if not ok: verdict='no'; why.append(f'line {p}: hollow head shows no hole on side {side:+d}')
        # the stack's outer edges: no head ink beyond the bounding line
        top,bot=Ps[0],Ps[-1]
        for p,side in ((top,-1),(bot,1)):
            bl=p+side if p%2 else p+2*side   # the line bounding the head's ink on that side
            if bl<-2 or bl>10: continue
            d,_=dep(bl,side)
            sl=0.0 if 0<=bl<=8 else VIRTUAL_SLACK
            d=d-sl
            if d>=show: verdict='no'; why.append(f'edge line {bl}: {d:.2f}sp beyond on side {side:+d}')
            elif d>clear and verdict=='fits': verdict='unsure'; why.append(f'edge line {bl}: {d:.2f}sp beyond')
            close.append(clear-d)
        # a head in a space fills its space (touches both lines) unless another head of the column is beside it
        for p in Ps:
            if p%2:
                for side in (-1,1):
                    l=p+side
                    if not (0<=l<=8): continue   # the open side of a space outside the staff: no line to fill to
                    d,reached=dep(l,-side)
                    if d<show and not reached: verdict='no'; why.append(f'space {p}: empty against line {l}')
                if hollow:
                    ym=y_of(p); km=int(round(ym))-ya
                    if not any(0<=kk<len(ys) and holerow(kk) for kk in range(km-int(0.2*sp),km+int(0.2*sp)+1)):
                        verdict='no'; why.append(f'space {p}: hollow head shows no hole in its space')
        results.append((tuple(P),verdict,why,min(close) if close else 0.0))
    fits=[r for r in results if r[1]=='fits']; unsure=[r for r in results if r[1]=='unsure']
    out={'depth':out_depth,'seedpos':[round(v,2) for v in seedpos],'hyp':[(r[0],r[1],r[2][:2]) for r in results]}
    if len(fits)==1 and not unsure:
        out['place']=list(fits[0][0]); out['why']='one reading fits'
    elif len(fits)==1:
        out['place']=None; out['why']='one fits, another is unsure'; out['near']=[u[0] for u in unsure]
    elif len(fits)>1:
        # heads every fitting reading agrees on
        agree=[fits[0][0][i] if all(f[0][i]==fits[0][0][i] for f in fits) else None for i in range(len(seeds))]
        out['place']=None; out['agree']=agree; out['why']=f'{len(fits)} readings fit'
    else:
        out['place']=None; out['why']='no reading fits'
    return out
