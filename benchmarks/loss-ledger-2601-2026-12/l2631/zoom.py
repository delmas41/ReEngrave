"""zoom: a tall crop with the whole staff for chosen rows; nothing drawn but a thin box. usage: zoom.py fs TAG OUT SELECTOR"""
import json,sys,cv2,numpy as np,gc
sys.path.insert(0,"/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-ab0b7a26d805d342b")
from tools.omr import preprocessing as PP
L="/private/tmp/claude-501/s/939606582134/scratchpad/l2631"
PL,TAG,OUT,SEL=sys.argv[1:5]
PF={"fs":{1:"f013",3:"f013",2:"f0259",5:"f0259",9:"f0259",7:"f078",8:"f078"},"bra":{1:"br014",4:"br014"},"nov":{4:"nov",5:"nov"}}[PL]
pf={k:json.load(open(f"{L}/pf.{k}.json")) for k in set(PF.values())}
rows=[r for r in json.load(open(f"{L}/run.{PL}.{TAG}.json")) if eval(SEL,{},dict(r=r,f=r["f"]))][:int(sys.argv[5]) if len(sys.argv)>5 else 8]
tiles=[]
for p in sorted(set(r["page"] for r in rows)):
    d=pf[PF[p]]; pi=PP.render_page(d["pdf"],p,600); g=cv2.cvtColor(pi.rgb,cv2.COLOR_RGB2GRAY); del pi
    for r in rows:
        if r["page"]!=p: continue
        st=d["pages"][str(p)]["staves"][f"staff/{p}/{r['sys']}/{r['staff']}"]["staff_lines"]; sp=(st[-1]-st[0])/4
        x0,y0,x1,y1=r["box"]; cx=int((x0+x1)/2)
        ya=int(min(st[0],y0)-1.5*sp); yb=int(max(st[-1],y1)+1.5*sp)
        c=cv2.cvtColor(g[ya:yb,cx-int(3*sp):cx+int(3*sp)],cv2.COLOR_GRAY2BGR)
        cv2.rectangle(c,(int(x0-cx+3*sp),int(y0-ya)),(int(x1-cx+3*sp),int(y1-ya)),(0,0,255),1)
        s=420/c.shape[0]; c=cv2.resize(c,None,fx=s,fy=s,interpolation=cv2.INTER_AREA)
        c=np.vstack([c,np.full((30,c.shape[1],3),255,np.uint8)])
        cv2.putText(c,f"{len(tiles)+1} p{p} {r['where']}"[:30],(2,c.shape[0]-17),cv2.FONT_HERSHEY_SIMPLEX,0.38,(0,0,0),1)
        cv2.putText(c,f"his {r.get('his')}",(2,c.shape[0]-4),cv2.FONT_HERSHEY_SIMPLEX,0.38,(0,0,0),1)
        tiles.append(c)
    del g; gc.collect()
h=max(t.shape[0] for t in tiles); tiles=[np.pad(t,((0,h-t.shape[0]),(0,6),(0,0)),constant_values=255) for t in tiles]
cv2.imwrite(OUT,np.hstack(tiles))
