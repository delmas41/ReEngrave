from prep import *
def line_at(d,q):
    """row of the staff line crossing (or touching) the piece at its own x, else None"""
    x0,y0,x1,y1=q['b']; T=d['T']; best=None
    for (k,i),(xs,ys) in d['R'].items():
        j=int(np.argmin(np.abs(xs-q['cx']))); r=ys[j]
        if abs(xs[j]-q['cx'])>5*d['sp']: continue
        if y0-T/2-3<=r<=y1+T/2+3 and (best is None or abs(r-q['cy'])<abs(best-q['cy'])): best=int(r)
    return best
def feats(q,ctx):
    d=ctx['d']; sp,T,bw,nl,lab,sta=d['sp'],d['T'],d['bw'],d['nl'],ctx['lab'],ctx['sta']; x0,y0,x1,y1=q['b']; H,W=bw.shape; f={}
    r=line_at(d,q); f['line']=r; m=lab[y0:y1,x0:x1]==q['lab']; n=max(2,(y1-y0)//3); cxr=lambda a:np.nonzero(a)[1].mean() if a.any() else (x1-x0)/2; f['slant']=abs(cxr(m[:n])-cxr(m[-n:]))/sp
    # clear paper to its left and right, at its own height (lines lifted)
    R=int(.3*sp); a=max(0,x0-R); m=(lab[y0:y1,a:x1+R]>0)&(lab[y0:y1,a:x1+R]!=q['lab']); f['side']=max(m[:,:x0-a].sum(),m[:,x1-a:].sum())/(y1-y0)/R
    f['sides']=(m[:,:x0-a].sum()/(y1-y0)/R, m[:,x1-a:].sum()/(y1-y0)/R)
    f['exc']=0;f['prot']=9;f['psum']=9;f['ext']=0
    if r is not None:
        w=int(.4*sp); e=[]
        for xs in(range(x0-2-w,x0-2),range(x1+3,x1+3+w)):
            t=[]
            for x in xs:
                if not 0<=x<W: t.append(0);continue
                c=bw[max(0,r-int(.8*sp)):r+int(.8*sp),x]; m0=r-max(0,r-int(.8*sp)); k=[z for z in range(m0-2,m0+3) if 0<=z<len(c) and c[z]]
                if not k: t.append(0);continue
                u=v=k[0]
                while u>0 and c[u-1]: u-=1
                while v<len(c)-1 and c[v+1]: v+=1
                z=(v-u+1-T)/sp; t.append(1 if .06<z<=.6 else 0)
            e.append(float(np.mean(t)))
        f['exc']=max(e); pu,pd=max(0,(r-T/2)-y0)/sp,max(0,y1-(r+T/2))/sp; f['prot']=max(pu,pd); f['psum']=pu+pd
        # other ink close beside it, just off the line: the rest of a slur the line was lifted out of. Heads are not it
        hw=T/2+2; ya,yb=max(0,int(r-.5*sp)),int(r+.5*sp); xa,xb=max(0,x0-int(.32*sp)),x1+int(.32*sp); z=bw[ya:yb,xa:xb].copy(); z[lab[ya:yb,xa:xb]==q['lab']]=0; z[max(0,int(r-hw)-ya):int(r+hw)-ya+1]=0; z[:,x0-xa-1:x1-xa+1]=0
        for e_ in ctx['ev']:
            for b in e_['bs']:
                if b[0]<xb and b[2]>xa and b[1]<yb and b[3]>ya: z[max(0,int(b[1]-.12*sp)-ya):max(0,int(b[3]+.12*sp)-ya),max(0,int(b[0]-.12*sp)-xa):max(0,int(b[2]+.12*sp)-xa)]=0
        n9,l9,s9,_=cv2.connectedComponentsWithStats(z.astype(np.uint8),connectivity=8)
        f['ext']=sum(s9[i_][4] for i_ in range(1,n9) if s9[i_][2]>=s9[i_][3])/sp/sp
    # rays from the mark's middle: an arch over (or under) it
    f['arch']=0
    for s in((-1,) if q['over'] else (-1,1)):      # an arch over the dot; one turned over only under a note
        hit=[];who=[];thk=[]
        for ang in range(12,169,6):
            c,sn=np.cos(np.radians(ang)),np.sin(np.radians(ang)); rr=np.arange(int(.45*sp),int(2.2*sp)); X=(q['cx']+c*rr).astype(int);Y=(q['cy']+s*sn*rr).astype(int); ok=(X>=0)&(X<W)&(Y>=0)&(Y<H); v_=nl[Y[ok],X[ok]]; z=np.nonzero(v_)[0]; hit.append(rr[z[0]]/sp if len(z) else None)
            if len(z): who.append(int(lab[Y[ok][z[0]],X[ok][z[0]]]));
            if len(z): e0=np.nonzero(v_[z[0]:]==0)[0]; thk.append(e0[0]/sp if len(e0) else 9)
        h=[v for v in hit if v and v>=.55]; 
        sm=[abs(p-n) for p,n in zip(hit,hit[1:]) if p and n and p>=.55 and n>=.55]
        if len(h)>=.75*len(hit) and max(h)<=2.2 and .55<=min(h)<=1.15 and np.mean([v<.22 for v in sm])>=.8 and max(h)-min(h)<=1.0 and np.median(thk)<=.5 and sum(sorted(np.unique(who,return_counts=True)[1])[-2:])>=.8*len(who): f['arch']=max(f['arch'],len(h)/len(hit)); f['arch_s']=s; f['arch_r']=(min(h),max(h))
    # a letter or digit just before it with its foot level (full stop)
    f['stop']=0; z=lab[max(0,y0-int(.2*sp)):y1,max(0,x0-int(.8*sp)):x0-1]
    for l in np.unique(z):
        if l and l!=q['lab']:
            X,Y,w,h,a=sta[l]
            if .6<=h/sp<=2.4 and .3<=w/sp<=2.2 and abs(Y+h-y1)<.28*sp and Y<y0-.3*sp: f['stop']=1
    if f['stop']:
        z=lab[max(0,y0-int(1.1*sp)):y1,x1+1:x1+int(.55*sp)]
        for l in np.unique(z):
            if l and .6<=sta[l][3]/sp<=2.4 and .25<=sta[l][2]/sp<=2.2 and abs(sta[l][1]+sta[l][3]-y1)>.28*sp: f['stop']=0
    # the dot (or accent) over a letter: under it stands a line of letters, one on each side of it, or one narrow upright with a letter after it
    f['i']=0; hb=[b for e in ctx['ev'] for b in e['bs'] if abs(b[0]-x0)<3*sp and abs(b[1]-y0)<3*sp]
    def letters(xa,xb,ya,yb):
        o=[]
        for l in np.unique(lab[max(0,ya):yb,max(0,xa):xb]):
            if not l or l==q['lab']: continue
            X,Y,w,h,a=map(int,sta[l])
            if .6<=h/sp<=2.3 and .25<=w/sp<=3.2 and Y>y0-.05*sp and a/(w*h)<.75 and not any(X<b[2] and X+w>b[0] and Y<b[3] and Y+h>b[1] for b in hb): o.append((X,Y,w,h))
        return o
    cx=int(q['cx']); u=letters(cx-int(.3*sp),cx+int(.3*sp)+1,y1+1,y1+int(.55*sp))
    if u or q['w']<.5:
        ya,yb=y1+int(.15*sp),y1+int(1.3*sp); L=letters(cx-int(1.2*sp),cx-int(.3*sp),ya,yb); Rr=letters(cx+int(.3*sp),cx+int(1.2*sp),ya,yb); feet=[l_[1]+l_[3] for l_ in L+Rr+u if l_[3]<1.5*sp]
        near_=[l_ for l_ in L+Rr if l_[1]-y1<.2*sp]
        f['idbg']=[[[round((l_[0]-cx)/sp,2),round((l_[1]-y1)/sp,2),round(l_[2]/sp,2),round(l_[3]/sp,2)] for l_ in Z] for Z in(L,u,Rr)]
        n_=len({l_ for l_ in L+Rr+u})
        txt=text_at(cx,y1+.5*sp,ctx)            # a word already read there says itself whether it has a dotted letter
        if txt is not None and not any(c_ in 'ijäöüùúìíèéàòJ' for c_ in txt): L=Rr=u=[]
        comp=any(c_ is not q and abs(c_['cy']-q['cy'])<.35*sp and .3*sp<abs(c_['cx']-q['cx'])<1.3*sp and c_['h']<.8 and c_['w']<.7 for c_ in ctx['P'])
        if (comp or txt is not None or not(q['zone']=='head' and q['dx']<.2)) and n_>=2 and L and Rr and near_ and feet and max(feet)-min(feet)<.35*sp: f['i']=1
        elif Rr and any(l_[2]<=.62*sp and l_[3]<1.5*sp and l_[1]-y1<.3*sp for l_ in u): f['i']=1
    ct,_=cv2.findContours(cv2.resize((lab[y0:y1,x0:x1]==q['lab']).astype(np.uint8),None,fx=4,fy=4,interpolation=cv2.INTER_NEAREST),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
    f['solid']=1 if q.get('part') else float((lab[y0:y1,x0:x1]==q['lab']).sum()*16/max(1,cv2.contourArea(cv2.convexHull(np.vstack(ct)))))
    # inside the outline of one letter-sized piece: a broken-off bit of it
    f['inside']=0
    for l in np.unique(lab[max(0,y0-int(.4*sp)):y1+int(.4*sp),max(0,x0-int(.4*sp)):x1+int(.4*sp)]):
        if l and l!=q['lab']:
            X,Y,w,h,a=sta[l]
            if .6<=h/sp<=2.4 and .35<=w/sp<=1.6 and a/(w*h)<.62 and x0>=X-.2*sp and x1<=X+w+.2*sp and y0>=Y-.12*sp and y1<=Y+h+.12*sp: f['inside']=1
    # beside a head, to its right and level with it: an augmentation dot's place
    f['aug']=9
    for e in ctx['ev']:
        for b in e['bs']:
            g=(x0-b[2])/sp
            if -.1<=g<=1.3 and b[1]-.55*sp<=q['cy']<=b[3]+.55*sp: f['aug']=min(f['aug'],g)
    f['words']=claimed(q,ctx)
    f['above']=0
    if f['words']:
        w_=text_at(q['cx'],y1+.5*sp,ctx); ls=[sta[l][1] for l in np.unique(lab[y0:y1+int(.6*sp),max(0,x0-int(.1*sp)):x1+int(.1*sp)]) if l and l!=q['lab'] and .6<=sta[l][3]/sp<=2.4 and .25<=sta[l][2]/sp<=3.2]
        f['above']=int(bool(w_) and not any(c_ in 'ijäöüùúìíèéàòJ' for c_ in w_) and bool(ls) and y1<=min(ls))
    # how far to the next ink on each side at its own height
    ym=slice(int(q['cy']-.12*sp),int(q['cy']+.12*sp)+1); L=nl[ym,max(0,x0-int(.8*sp)):x0-1].any(0)[::-1]; Rr=nl[ym,x1+1:x1+int(.8*sp)].any(0); f['near']=min([(np.nonzero(v)[0][0]/sp) if v.any() else 9 for v in(L,Rr)])
    if not f['stop'] and q['zone']=='tip':      # the letter before it is broken or touches something else: read its foot, not its piece
        xa=max(0,x0-int(.75*sp)); z=nl[max(0,y0-int(.9*sp)):y1+int(.6*sp),xa:x0-2]; rr=np.nonzero(z.any(1))[0]
        if len(rr) and abs(rr[-1]+max(0,y0-int(.9*sp))-y1)<.28*sp and rr[0]+max(0,y0-int(.9*sp))<y0-.3*sp and z.any(0).mean()>.4: f['stop']=2
    return f
def text_at(x,y,ctx):
    for o in gather(ctx['pl'],ctx['p']).get('direction_word',[])+gather(ctx['pl'],ctx['p']).get('dynamic_page_read',[]):
        b=(o.get('detail') or {}).get('bbox_page_px')
        if o.get('value') and b and b[0]-3<x<b[2]+3 and b[1]<y<b[3]: return str(o['value'])
    return None
_w={}
def claims(ctx):
    k=(ctx['pl'],ctx['p'])
    if k not in _w:
        g=gather(*k); _w[k]=([(o['detail']['bbox_page_px'],'clef') for o in g['glyph_box'] if o.get('value') and o['value'][0].startswith(('clef','timeSig')) and (o.get('score') or 0)>=.5]+[(o['detail']['bbox_page_px'],'word') for o in g.get('direction_word',[]) if o.get('value') and (o.get('detail') or {}).get('bbox_page_px')]+[(o['detail']['bbox_page_px'],'dyn') for o in g.get('dynamic_page_read',[]) if o.get('value') and (o.get('detail') or {}).get('bbox_page_px')])
    return _w[k]
def claimed(q,ctx):
    sp=ctx['d']['sp']
    for b,n in claims(ctx):
        if b[0]<q['cx']<b[2] and b[1]<q['cy']<b[3]: return n
        if n=='word' and b[2]<=q['cx']<b[2]+.5*sp and b[3]-.6*sp<q['cy']<b[3]+.2*sp and b[2]-b[0]>2*sp: return 'word'
    return None
def refuse(q,ctx):
    f=feats(q,ctx); q.update(f); on=q['online']>.12; wed=q['kind']=='wedge' and q['h']>=.7 and f['slant']<=.06
    if q.get('row'): return None
    if f['words']=='clef': return 'inside a clef or time signature'
    if f['arch']>0: return 'fermata'
    if q.get('part'): return 'full stop' if f['stop']==1 else 'dot of an i' if f['i'] else 'part of a letter' if f['words'] and not f['above'] else None
    if q['ell']>1.3 and f['slant']>.10: return 'slur end'
    if on and not wed:
        if f['slant']>.10 or f['exc']>.5 or f['ext']>.02 or (f['exc']>.3 and f['psum']<.38): return 'slur end'
        if f['psum']<.31: return 'swelling of a line'
    if f['solid']<.77: return 'part of a letter'
    if f['stop']: return 'full stop'
    if f['i']: return 'dot of an i'
    if f['words']=='word' and not f['above']: return 'part of a letter'
    if f['words'] and (f['near']<.45 or on): return 'part of a letter'
    if min(f['sides'])>.07 or f['inside']: return 'part of a letter'
    if max(f['sides'])>.55: return 'one piece with other ink'
    if f['aug']<1.0 and f['aug']<q['gap']+q['dx']+.1 and not(q['zone']=='head' and q['gap']<.95 and q['dx']<.3): return 'beside a head'
    return None
