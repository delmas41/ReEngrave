"""our own look (never a committed sheet): grey crops of chosen cases, k-rows of the dump marked at the right edge.
usage: look.py PL RUN 'python filter' out.png"""
import json, sys, numpy as np, cv2
L="/private/tmp/claude-501/s/939606582134/scratchpad/l2631"
PL,RUN,FIL,OUT=sys.argv[1:5]
sys.argv=[sys.argv[0],PL]; sys.path.insert(0,L+"/r5"); import sc5
PF={"fs":{1:"f013",3:"f013",2:"f0259",5:"f0259",9:"f0259",7:"f078",8:"f078"},"bra":{1:"br014",4:"br014"},"nov":{4:"nov",5:"nov"}}[PL]
pf={k:json.load(open(f"{L}/pf.{k}.json")) for k in set(PF.values())}
rows=[r for r in json.load(open(RUN)) if eval(FIL,{},dict(r=r,f=r["f"],sc5=sc5))][:12]
tiles=[]
for r in rows:
    g=np.load(f"{L}/r3/ras/{PL}.p{r['page']}.npz")["gray"]
    st=pf[PF[r['page']]]["pages"][str(r['page'])]["staves"][f"staff/{r['page']}/{r['sys']}/{r['staff']}"]["staff_lines"]
    x0,y0,x1,y1=[int(t) for t in r["box"]]; sp=(st[-1]-st[0])/4
    ya=int(max(0,min(st[0],y0)-1.2*sp)); yb=int(max(st[-1],y1)+1.2*sp); xa=max(0,int(x0-2.5*sp)); xb=int(x1+2.5*sp)
    c=cv2.cvtColor(g[ya:yb,xa:xb],cv2.COLOR_GRAY2BGR)
    d=r["f"].get("_d")
    if d and d.get("hs"):
        for h in d["hs"]:
            for k,col in ((h[0],(0,160,0)),(h[1],(0,160,0))):
                y=d["rows0"]+d["sign"]*k-ya; cv2.line(c,(c.shape[1]-6,y),(c.shape[1]-1,y),col,1)
        for b in d["bands"]:
            for k in b:
                y=d["rows0"]+d["sign"]*k-ya; cv2.line(c,(0,y),(5,y),(200,0,0),1)
    cv2.rectangle(c,(x0-xa,y0-ya),(x1-xa,y1-ya),(0,0,255),1)
    s=320.0/c.shape[0]; c=cv2.resize(c,(int(c.shape[1]*s),320))
    lab=np.full((30,max(c.shape[1],260),3),255,np.uint8)
    f=r["f"]; cv2.putText(lab,"p%d %s %s qh%s f:%s"%(r['page'],r['where'][:16],r['his'],sc5.qh(r),f.get('q') if f.get('ok') else (f.get('why') or '')[:14]),(2,18),cv2.FONT_HERSHEY_SIMPLEX,0.38,(0,0,0),1)
    t=np.full((350,lab.shape[1],3),255,np.uint8); t[:320,:c.shape[1]]=c; t[320:]=lab; tiles.append(t)
rowsimg=[]
for k in range(0,len(tiles),4):
    rr=tiles[k:k+4]; W=sum(t.shape[1]+6 for t in rr); im=np.full((350,W,3),255,np.uint8); x=0
    for t in rr: im[:,x:x+t.shape[1]]=t; x+=t.shape[1]+6
    rowsimg.append(im)
W=max(i.shape[1] for i in rowsimg); sh=np.full((350*len(rowsimg),W,3),255,np.uint8)
for i,im in enumerate(rowsimg): sh[i*350:(i+1)*350,:im.shape[1]]=im
cv2.imwrite(OUT,sh); print(len(tiles))
