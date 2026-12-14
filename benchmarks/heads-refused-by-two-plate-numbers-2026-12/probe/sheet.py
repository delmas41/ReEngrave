import json,sys,random,cv2,numpy as np
sys.path.insert(0,"/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a05c8a2010ea94a19")
from tools.omr.preprocessing import render_page
rows=json.load(open(sys.argv[1])); pdf=sys.argv[2]; outdir=sys.argv[3]; statuses=sys.argv[4].split(","); n=int(sys.argv[5]); seed=int(sys.argv[6]); tag=sys.argv[7]
pop=sorted([r for r in rows if r["status"] in statuses],key=lambda r:r["subject"])
random.seed(seed); samp=random.sample(pop,min(n,len(pop))) if n>0 else pop
pages={}
tiles=[];key=[]
for i,r in enumerate(samp):
    pg=int(r["subject"].split("/")[1])
    if pg not in pages: pages[pg]=render_page(pdf,pg,dpi=600).rgb
    img=pages[pg]; sp=r["staff_spacing"]; x0,y0,x1,y1=r["bbox_page"]
    cx,cy=(x0+x1)/2,(y0+y1)/2
    X0=int(max(0,cx-6*sp));X1=int(min(img.shape[1],cx+6*sp));Y0=int(max(0,cy-5*sp));Y1=int(min(img.shape[0],cy+5*sp))
    t=img[Y0:Y1,X0:X1].copy()
    cv2.rectangle(t,(int(x0-X0),int(y0-Y0)),(int(round(x1-X0)),int(round(y1-Y0))),(220,0,0),2)
    s=360/t.shape[1]; t=cv2.resize(t,(360,int(t.shape[0]*s)))
    t=cv2.copyMakeBorder(t,24,4,4,4,cv2.BORDER_CONSTANT,value=(255,255,255))
    cv2.putText(t,str(i+1),(6,18),cv2.FONT_HERSHEY_SIMPLEX,0.6,(0,0,0),2)
    tiles.append(t); key.append(dict(n=i+1,**{k:r[k] for k in("subject","cls","status","w_page_sp","h_page_sp","conf","bbox_page")}))
H=max(t.shape[0] for t in tiles)
tiles=[cv2.copyMakeBorder(t,0,H-t.shape[0],0,0,cv2.BORDER_CONSTANT,value=(255,255,255)) for t in tiles]
cols=5
while len(tiles)%cols: tiles.append(np.full_like(tiles[0],255))
grid=np.vstack([np.hstack(tiles[i:i+cols]) for i in range(0,len(tiles),cols)])
cv2.imwrite(f"{outdir}/{tag}.png",cv2.cvtColor(grid,cv2.COLOR_RGB2BGR))
json.dump(key,open(f"{outdir}/{tag}.key.json","w"),indent=1)
print(len(pop),len(samp))
