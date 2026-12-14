import pickle,sys,numpy as np
from PIL import Image,ImageDraw
sys.argv=['x']
exec(open('table.py').read().split("for k in sorted(tab")[0])
OUT='/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a680dbac47e69d171/out/print/2505-trace/'
RGB={2:np.load(W+'bin/lit2.npz')['rgb'] if False else None}
W='/private/tmp/claude-501/s/939606582134/scratchpad/w/'
RGB={p:np.load(W+'bin/lit%d.npz'%p)['rgb'] for p in (2,3)}
groups={'W->R':[],'R->W':[],'W->W':[],'NONE':[]}
for r in res['litolff']:
    if '_m' not in r or 'hollow' not in r['_k']: continue
    v=r['_m']['hole_cut']; ok0=r['_d']==0
    if v is None:
        if not ok0: groups['NONE'].append((r,None))
        continue
    okn=int(round(v))==r['_true']
    if ok0 and okn: continue
    groups[{(True,False):'R->W',(False,True):'W->R',(False,False):'W->W'}[(ok0,okn)]].append((r,v))
S=6
for g,lst in groups.items():
    tiles=[]
    for r,v in lst:
        h=r['host']; b=h['box']; sp=r['sp']; p=h['page']; rgb=RGB[p]
        LL=r['LL']; top=LL[0]; hs=(LL[4]-LL[0])/8
        x0,x1=int(b[0]-2.5*sp),int(b[2]+2.5*sp); y0,y1=int(min(b[1],top)-2*sp),int(max(b[3],LL[4])+2*sp)
        im=Image.fromarray(rgb[y0:y1,x0:x1].astype(np.uint8)).convert('RGB').resize(((x1-x0)*S,(y1-y0)*S),Image.NEAREST)
        d=ImageDraw.Draw(im)
        d.rectangle([(b[0]-x0)*S,(b[1]-y0)*S,(b[2]-x0)*S,(b[3]-y0)*S],outline=(255,0,0),width=2)
        def tick(pos,col,side):
            y=(top+pos*hs-y0)*S; xa=0 if side=='L' else im.size[0]-14*S//3
            d.line([xa,y,xa+14*S//3,y],fill=col,width=4)
        tick(r['_true'],(0,170,0),'L')
        if v is not None: tick(v,(0,90,255),'R')
        lab='%s p%d %s %s written %s' % (g,p,r['item']['where'],r['item']['sub'],r['item']['got'])
        d.rectangle([0,0,im.size[0],22],fill=(255,255,255)); d.text((3,4),lab,fill=(0,0,0))
        tiles.append(im)
    if not tiles: continue
    wmax=max(t.size[0] for t in tiles); H=sum(t.size[1]+6 for t in tiles)
    sheet=Image.new('RGB',(wmax,H),(200,200,200)); y=0
    for t in tiles: sheet.paste(t,(0,y)); y+=t.size[1]+6
    fn=OUT+'hollow_%s.png'%g.replace('->','_to_'); sheet.save(fn); print(fn,len(tiles))
