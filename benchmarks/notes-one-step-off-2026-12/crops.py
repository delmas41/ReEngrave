import json, sys, numpy as np, os
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0,'/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-ac83f2a161378cecd')
from tools.omr import preprocessing as PP
PDF='/Users/seanjohnson/Desktop/ReEngrave/library/editions/beethoven/symphony-5-op67/beethoven--symphony-5-op67--henry-litolff-s-verlag-1870--imslp984073.pdf'
cases=json.load(open(sys.argv[1])); outdir=sys.argv[2]; os.makedirs(outdir,exist_ok=True)
imgs={}
def rgb(p):
    if p not in imgs:
        f='rgb%d.npy'%p
        if not os.path.exists(f): np.save(f,PP.render_page(PDF,p,dpi=600).rgb)
        imgs[p]=Image.fromarray(np.load(f))
    return imgs[p]
F=ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 20)
tiles=[]
for i,o in enumerate(cases):
    p=int(o['g'].split('/')[1]); im=rgb(p); sp=o['sp']; L=o['staff_lines']; b=o['box']
    y0,y1=int(L[0]-6*sp),int(L[-1]+6*sp); x0=int(b[0]-6*sp); x1=int(b[2]+6*sp)
    t=im.crop((x0,y0,x1,y1)).convert('RGB'); S=3
    t=t.resize((t.width*S,t.height*S),Image.LANCZOS); d=ImageDraw.Draw(t)
    d.rectangle(((b[0]-x0)*S,(b[1]-y0)*S,(b[2]-x0)*S,(b[3]-y0)*S),outline=(230,0,0),width=1)
    for y in o['comb']: d.line((0,(y-y0)*S,12,(y-y0)*S),fill=(0,0,255),width=2)
    T=Image.new('RGB',(t.width,t.height+26),'white'); T.paste(t,(0,26))
    ImageDraw.Draw(T).text((3,3),'#%d %s %s %s->%s %s'%(i,o['where'],o['sub'].replace('beat ','b'),o['truth'],o['got'],o.get('seen','')),fill=(0,0,0),font=F)
    tiles.append(T)
for s in range(0,len(tiles),8):
    ts=tiles[s:s+8]; W=sum(t.width+6 for t in ts[:4]); 
    rows=[ts[:4],ts[4:]]; H=sum(max([t.height for t in r] or [0])+6 for r in rows)
    sh=Image.new('RGB',(max(sum(t.width+6 for t in r) for r in rows if r),H),'white'); y=0
    for r in rows:
        x=0
        for t in r: sh.paste(t,(x,y)); x+=t.width+6
        y+=max([t.height for t in r] or [0])+6
    sh.save('%s/sheet%02d.png'%(outdir,s//8))
print(len(tiles))
