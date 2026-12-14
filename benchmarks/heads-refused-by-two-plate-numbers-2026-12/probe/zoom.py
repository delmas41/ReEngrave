import json,sys,cv2,numpy as np
sys.path.insert(0,"/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a05c8a2010ea94a19")
from tools.omr.preprocessing import render_page
rows={r["subject"]:r for r in json.load(open(sys.argv[1]))}; pdf=sys.argv[2]; out=sys.argv[3]; subs=sys.argv[4].split(","); extra=sys.argv[5].split(",") if len(sys.argv)>5 and sys.argv[5] else []
pages={};tiles=[]
for i,s in enumerate(subs):
    r=rows[s]; pg=int(s.split("/")[1])
    if pg not in pages: pages[pg]=render_page(pdf,pg,dpi=600).rgb
    img=pages[pg]; sp=r["staff_spacing"]; x0,y0,x1,y1=r["bbox_page"]; cx,cy=(x0+x1)/2,(y0+y1)/2
    X0=int(cx-3.5*sp);X1=int(cx+3.5*sp);Y0=int(cy-3.5*sp);Y1=int(cy+3.5*sp)
    t=img[Y0:Y1,X0:X1].copy()
    for o in rows.values():
        if o["subject"].split("/")[1]!=str(pg) or o["subject"]==s: continue
        a0,b0,a1,b1=o["bbox_page"]
        if a1>X0 and a0<X1 and b1>Y0 and b0<Y1: cv2.rectangle(t,(int(a0-X0),int(b0-Y0)),(int(a1-X0),int(b1-Y0)),(0,160,0) if o["status"] in("kept","narrowed") else (0,0,230),1)
    cv2.rectangle(t,(int(x0-X0),int(y0-Y0)),(int(x1-X0),int(y1-Y0)),(220,0,0),2)
    t=cv2.resize(t,(360,360)); t=cv2.copyMakeBorder(t,24,4,4,4,cv2.BORDER_CONSTANT,value=(255,255,255))
    cv2.putText(t,subs[i].split("glyph/")[1] if not extra else extra[i],(6,18),cv2.FONT_HERSHEY_SIMPLEX,0.55,(0,0,0),1); tiles.append(t)
while len(tiles)%4: tiles.append(np.full_like(tiles[0],255))
g=np.vstack([np.hstack(tiles[i:i+4]) for i in range(0,len(tiles),4)])
cv2.imwrite(out,cv2.cvtColor(g,cv2.COLOR_RGB2BGR))
