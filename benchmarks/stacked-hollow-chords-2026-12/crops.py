"""40 seeded crops, 10 per boxing class, as sheets under out/print/2497/ (thin box = the stack's ink; green = detector boxes of the arm in the table are NOT drawn: nothing of the program's is shown except the stack's own box)"""
import pickle, random, os, collections, finder as F, union as U, classify as C
from PIL import Image, ImageDraw
W='/private/tmp/claude-501/s/939606582134/scratchpad/w/'
OUT='/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a14e3dc20ec4e8b19/out/print/2497'; os.makedirs(OUT,exist_ok=True)
rows=pickle.load(open(W+'rows_lit.pkl','rb')); random.seed(497)
S=3
def tile(s,label):
    rgb=F.rgb_page('lit',s['page']); sp=s['sp']; staves,_=F.cmap('lit',s['page'])
    st=min((q for q in staves if q['system_index']==s['system'] and abs(q['line_ys'][0]-s['lines'][0])<3*sp),key=lambda q:abs(q['line_ys'][0]-s['lines'][0]))
    top=int(st['line_ys'][0]-4*sp); bot=int(st['line_ys'][4]+4*sp)
    cl=rgb[top:bot,int(st['x_start']):int(st['x_start']+7*sp)]
    cx=int(s['cx']); x0=max(0,cx-int(5*sp)); x1=cx+int(5*sp)
    body=rgb[top:bot,x0:x1]
    a=Image.fromarray(cl).convert('RGB'); b=Image.fromarray(body).convert('RGB')
    t=Image.new('RGB',(a.width+b.width+6,max(a.height,b.height)),'white'); t.paste(a,(0,0)); t.paste(b,(a.width+6,0))
    t=t.resize((t.width*S,t.height*S),Image.LANCZOS); d=ImageDraw.Draw(t)
    ox=(a.width+6); d.rectangle(((ox+s['x0']-x0-3)*S,(s['y0']-top-3)*S,(ox+s['x1']-x0+3)*S,(s['y1']-top+3)*S),outline=(0,150,0),width=1)
    d.rectangle((0,0,230,16),fill='white'); d.text((3,2),label,fill=(200,0,0)); return t
by=collections.defaultdict(list)
for r in rows: by[r['boxing']].append(r)
manifest=[]
for cls in ('one_per_head','across_both','no_box','twin_refused'):
    pool=by[cls]; pick=random.sample(pool,min(10,len(pool)))
    tiles=[]
    for i,r in enumerate(pick):
        s=[q for q in U.v1_sites('lit',r['page']) if round(float(q['cx']))==r['x'] and round(float(q['y0']))==r['y0']][0]
        lab='%s %d  p%d sys%d %s x%d  [%s]'%(cls[:4],i,r['page'],r['system'],r['family'],r['x'],r['interval'])
        tiles.append(tile(s,lab)); manifest.append((cls,i,r['page'],r['system'],r['family'],r['x'],r['written'],r['truth_check']))
    for k in range(0,len(tiles),5):
        grp=tiles[k:k+5]; Wd=max(t.width for t in grp); Ht=sum(t.height+6 for t in grp)
        sh=Image.new('RGB',(Wd,Ht),'white'); y=0
        for t in grp: sh.paste(t,(0,y)); y+=t.height+6
        sh.save('%s/%s_%d.png'%(OUT,cls,k//5))
open(OUT+'/manifest.tsv','w').write('\n'.join('\t'.join(map(str,m)) for m in manifest))
print(len(manifest),os.listdir(OUT))
