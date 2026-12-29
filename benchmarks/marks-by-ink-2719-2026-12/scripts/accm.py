from accent import *
def measure(d,c,again=0):
    """the two strokes read from the ink column by column: slope of each, how straight, how thick, how far apart, where they begin and meet.
    Where a staff line runs through a stroke, the stroke is what stands out of the line; where nothing stands out it is hidden, not absent."""
    nl,bw,M,sp,T=d['nl'],d['bw'],d['M'],d['sp'],d['T']; x0,y0,x1,y1=c['b']; H,W=nl.shape; w=x1-x0; h=y1-y0; my=(y0+y1)/2; up=[];dn=[]; hid=[0,0]; pad=int(.22*sp); th=.2*sp
    x0e=int(x0-.35*sp)
    if x0e<0 or y0-pad-2<0 or x1+sp>=W or y1+pad+2>=H: return None
    for x in range(x0e,x1+int(.1*sp)):
        f=(x-x0)/w; hu=h/2*(1-f); ya,yb=y0-pad,y1+pad; a=bw[ya:yb,x]; ml=M[ya:yb,x]
        q=np.flatnonzero(np.diff(np.concatenate([[0],a,[0]]))); r=[]; hd=[]
        for s,e in zip(q[::2],q[1::2]):
            L=np.nonzero(ml[s:e])[0]
            if not len(L): r.append((s+ya,e+ya)); continue
            l0,l1=s+L[0],s+L[-1]+1; u,v=l0-s,e-l1
            if max(u,v)<=max(2,.08*sp): hd.append((s+ya,e+ya)); continue
            if u>=v: r.append((s+ya,int(min(e,s+max(th,u)))+ya))
            if v>=u or v>.12*sp: r.append((int(max(s,e-max(th,v)))+ya,e+ya))
        for n_,(ex,lst) in enumerate(((my-hu,up),(my+hu,dn))):
            z=[(abs((s+e)/2-ex),s,e) for s,e in r if e-s<=.42*sp]; m=min(z) if z else None
            if m and m[0]<=.2*sp: lst.append((x,(m[1]+m[2])/2,m[2]-m[1]))
            elif x>=x0 and any(s-.1*sp<=ex<=e+.1*sp for s,e in hd): hid[n_]+=1
    o={}
    for n,l,hh in(('u',up,hid[0]),('d',dn,hid[1])):
        l=np.array(l)
        if len(l)<(.15 if hh>.2*w else .3)*w: return None
        k=(l[:,0]>=x0-.1*sp)&(l[:,0]<=x0+(.95 if hh>.2*w else .8)*w); z=l[k]
        if len(z)<(.15 if hh>.2*w else .25)*w: return None
        P=np.polyfit(z[:,0],z[:,1],1); res=np.abs(z[:,1]-np.polyval(P,z[:,0])); g=res<=max(.06*sp,np.percentile(res,80)); P=np.polyfit(z[g,0],z[g,1],1); res=np.abs(z[:,1]-np.polyval(P,z[:,0])); o[n]=dict(sl=float(P[0]),res=float(np.percentile(res,85)/sp),th=float(np.median(z[:,2])/sp),n=float(len(z)/(.9*w)),hid=float(hh/(.9*w)),P=P,x=float(z[:,0].min()))
    a,b=o['u']['P'],o['d']['P']
    if abs(a[0]-b[0])<.02: return None
    meet=(b[1]-a[1])/(a[0]-b[0]); ends=[]; go=[]
    for n in 'ud':                                      # does each stroke go on past the open end, and how far?
        P=o[n]['P']; k=0; x=int(x0)-1
        while x>x0-.9*sp and bw[max(0,int(np.polyval(P,x)-2)):int(np.polyval(P,x)+3),x].any() and not M[max(0,int(np.polyval(P,x)-2)):int(np.polyval(P,x)+3),x].any(): x-=1
        go.append(x0-1-x); xx=np.arange(int(o[n]['x']-.35*sp),int(o[n]['x']-.08*sp)); v=[bw[max(0,int(np.polyval(P,x)-2)):int(np.polyval(P,x)+3),x].any() and not M[max(0,int(np.polyval(P,x)-2)):int(np.polyval(P,x)+3),x].any() for x in xx]; ends.append(float(np.mean(v)))
    g=min(go)
    if again<2 and g>.12*sp:                           # the drawn shape fitted too short: begin where the strokes begin
        xn=int(x0-g); c2=dict(b=(xn,int(np.polyval(a,xn)),x1,int(np.polyval(b,xn))))
        if c2['b'][3]-c2['b'][1]>.4*sp: r=measure(d,c2,again+1); return r
    g=(np.polyval(b,x0)-np.polyval(a,x0))/sp
    return dict(su=o['u']['sl'],sd=o['d']['sl'],ru=o['u']['res'],rd=o['d']['res'],tu=o['u']['th'],td=o['d']['th'],nu=o['u']['n']+o['u']['hid'],nd=o['d']['n']+o['d']['hid'],open=float(g),len=float((meet-x0)/sp),ends=ends,hid=max(o['u']['hid'],o['d']['hid']),few=min(o['u']['n'],o['d']['n']),stag=float(abs(o['u']['x']-o['d']['x'])/sp),b=(int(x0),int(np.polyval(a,x0)),int(meet),int(np.polyval(b,x0))))
def meas(a):
    pl,p,Q,at=a; d=prep(pl,p)
    for q in Q: q['m']=measure(d,q) if q['s']>=.62 and q['lift']>=.3 and q['inn']<=.15 else None
    return a
if __name__=='__main__':
    R=pickle.load(open('accent.pkl','rb'))
    with Pool(4) as po: R=po.map(meas,R,chunksize=1)
    pickle.dump(R,open('accm.pkl','wb'))
    if len(sys.argv)>1: sys.exit()
    n=('su','sd','ru','rd','tu','td','nu','nd','open','len','stag'); G=[q for r in R for q in r[2] if q['m'] and q['v'] in('right','unread')]
    print(len(G))
    for k in n: v=np.array([q['m'][k] for q in G]); print(k,np.round(np.percentile(v,[0,5,10,50,90,95,100]),2))
    print('ends',np.round(np.percentile([max(q['m']['ends']) for q in G],[0,5,50,90,95,100]),2), 'min',np.round(np.percentile([min(q['m']['ends']) for q in G],[0,5,50,90,95,100]),2))
