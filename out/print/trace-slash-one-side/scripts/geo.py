import json,pickle,numpy as np,csv
OUT="/private/tmp/claude-501/trace-slash/"
M=json.load(open("/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-ae5687ab12642caed/out/print/small-marks-claim/tremolo_or_note_12.manifest.json"))
strokes,claims=pickle.load(open(OUT+"sc.pkl","rb"))
def ov(a,b):
    ix=min(a[2],b[2])-max(a[0],b[0]);iy=min(a[3],b[3])-max(a[1],b[1]);return max(0,ix)*max(0,iy)
rows=[]
for t in M['tiles']:
    pl,pg,hb=t['plate'],t['page'],t['page_box']
    z=np.load(OUT+f"crop_{t['tile']}.npz");ox,oy=[int(v) for v in z['origin']];ink=(z['binary']==0);sp=float(z['sp'])
    pad=[hb[0]-3,hb[1]-3,hb[2]+3,hb[3]+3]
    cl=[o for o in claims[(pl,pg)] if ov(o['detail']['area'],pad)>0]
    # the claim that overlaps the box most
    cl.sort(key=lambda o:-ov(o['detail']['area'],hb))
    for ci,o in enumerate(cl[:1]):
        d=o['detail'];a=d['area'];sb=d['stem_box'];sx0,sx1=sb[0],sb[0]+sb[2]
        # slash ink = ink inside claim area outside stem columns, restricted to the band around the centreline
        (cx0,cy0,cx1,cy1)=d['centreline'];th=d['thickness_px']
        X=np.arange(ink.shape[1])+ox;Y=np.arange(ink.shape[0])+oy
        XX,YY=np.meshgrid(X,Y)
        # distance to centreline (vertical offset at that x)
        slope=(cy1-cy0)/(cx1-cx0) if cx1!=cx0 else 0
        yl=cy0+slope*(XX-cx0)
        band=(np.abs(YY-yl)<=th*0.6)&(XX>=a[0])&(XX<=a[2])
        sl=ink&band
        L=sl&(XX<sx0);Rr=sl&(XX>sx1)
        def ext(m):
            if not m.any(): return 0,0
            xs=XX[m];return int(xs.min()),int(xs.max())
        lx=ext(L);rx=ext(Rr)
        # box coverage
        inbox=(XX>=hb[0])&(XX<=hb[2])&(YY>=hb[1])&(YY<=hb[3])
        # claim stroke boxes union
        held=np.zeros_like(ink)
        for i in d['page_strokes']:
            b=strokes[(pl,pg,i)][1]
            held|=(XX>=b[0])&(XX<=b[2])&(YY>=b[1])&(YY<=b[3])
        n=sl.sum()
        r=dict(tile=t['tile'],plate=pl,page=pg,sp=round(sp,1),stem=f"{sx0:.0f}-{sx1:.0f}",
          slash_ink=int(n),left_ink=int(L.sum()),right_ink=int(Rr.sum()),
          left_reach_px=int(sx0-lx[0]) if lx[1] else 0,right_reach_px=int(rx[1]-sx1) if rx[1] else 0,
          box=f"{hb[0]:.0f}-{hb[2]:.0f}x{hb[1]:.0f}-{hb[3]:.0f}",
          box_left_of_stem=round(max(0,sx0-hb[0]),0),box_right_of_stem=round(max(0,hb[2]-sx1),0),
          ink_in_box=round(float((sl&inbox).sum()/max(1,n)),2),
          ink_in_box_L=round(float((L&inbox).sum()/max(1,L.sum())),2),ink_in_box_R=round(float((Rr&inbox).sum()/max(1,Rr.sum())),2),
          ink_in_claim_strokes=round(float((sl&held).sum()/max(1,n)),2),
          claim_strokes=len(d['page_strokes']))
        rows.append(r);print(r)
w=csv.DictWriter(open(OUT+"slash_geometry.csv","w"),fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
