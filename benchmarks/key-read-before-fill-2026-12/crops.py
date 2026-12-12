import json,collections,sys,os
sys.path.insert(0,"/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-af4680eed49ced522")
import cv2, numpy as np
from tools.omr.preprocessing import render_page
LIB = "/Users/seanjohnson/Desktop/ReEngrave/library/"
PDF = {"litolff": LIB + "editions/beethoven/symphony-5-op67/beethoven--symphony-5-op67--henry-litolff-s-verlag-1870--imslp984073.pdf",
       "brahms": LIB + "editions/brahms/symphony-1-op68/brahms--symphony-1-op68--breitkopf-hartel-brahms--imslp317803.pdf"}
plate=sys.argv[1]; staves=sys.argv[2].split(','); out=sys.argv[3]
d=json.load(open('%s_key.json'%plate))
rect={}
for o in d['observations']:
    if o['quantity']=='claimed_area' and o['frame']=='cell:0' and (o.get('detail') or {}).get('key_object'): rect[o['subject']]=o['value']
pages={}
tiles=[]
for s in staves:
    pg=int(s.split('/')[1])
    if pg not in pages: pages[pg]=render_page(PDF[plate],pg).rgb
    im=pages[pg]; r=rect.get(s)
    if r is None: print('no rect',s); continue
    x0,y0,x1,y1=[int(v) for v in r]
    X0=max(0,x0-170); Y0=max(0,y0-25); c=im[Y0:y1+25, X0:X0+520].copy()
    c=cv2.resize(c,None,fx=1.5,fy=1.5)
    cv2.putText(c,s,(3,14),cv2.FONT_HERSHEY_SIMPLEX,0.45,(200,0,0),1)
    tiles.append(c)
H=max(t.shape[0] for t in tiles); W=max(t.shape[1] for t in tiles)
tiles=[cv2.copyMakeBorder(t,0,H-t.shape[0]+6,0,W-t.shape[1]+6,cv2.BORDER_CONSTANT,value=(255,255,255)) for t in tiles]
while len(tiles)%3: tiles.append(np.full_like(tiles[0],255))
rows=[np.concatenate(tiles[i:i+3],axis=1) for i in range(0,len(tiles),3)]
cv2.imwrite(out,cv2.cvtColor(np.concatenate(rows,axis=0),cv2.COLOR_RGB2BGR)); print('ok',out)
