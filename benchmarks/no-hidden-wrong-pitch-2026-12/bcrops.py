import json,random,collections,sys,pathlib
import fitz
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0,'/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a06c27483d230f212')
from tools.omr.staged import lane_report as LR
K='/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/lane-report-slices-20261213-night/brahms-keyed/'
P=json.load(open('brS/pairs.json')); P1=json.load(open('br01/pairs.json'))
random.seed(2486)
p19=[o for o in P if o['g'].split('/')[1]=='19']; sel=random.sample(p19,20)
sel+= [o for o in P1 if o['g'].split('/')[1] in('0','1')]
need=set()
for o in sel:
    for g in [o['g']]+[w[1] for w in o['w']]:
        need.add(g); need.add('staff/'+'/'.join(g.split('/')[1:4]))
by=collections.defaultdict(list)
for sl in ('b28c9e88c183','9b7f9b7e5316'):
    for line in open(K+sl+'/observations.jsonl'):
        if '"glyph_box"' in line or '"staff_lines"' in line or '"staff_extent"' in line:
            r=json.loads(line)
            if r['subject'] in need and not any(x['quantity']==r['quantity'] for x in by[r['subject']]): by[r['subject']].append(r)
pdf=fitz.open(str(LR.LIB / LR.PLATES['brahms']['pdf'])); imgs={}
f=ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 22)
def q(s,k): return [x for x in by[s] if x['quantity']==k][0]
def strip(g,label):
    pg,s,st=[int(x) for x in g.split('/')[1:4]]
    if pg not in imgs:
        pix=pdf[pg].get_pixmap(dpi=600,colorspace=fitz.csGRAY); imgs[pg]=Image.frombytes("L",(pix.width,pix.height),pix.samples)
    img=imgs[pg]; sk='staff/%d/%d/%d'%(pg,s,st)
    ln=q(sk,'staff_lines')['value']; x0s=q(sk,'staff_extent')['value'][0]; sp=(ln[-1]-ln[0])/4
    y0,y1=int(ln[0]-4*sp),int(ln[-1]+4*sp)
    b=q(g,'glyph_box')['detail']['bbox_page_px']
    head=img.crop((int(x0s-sp),y0,int(x0s+9*sp),y1)).convert('RGB')
    bx0=int(b[0]-14*sp); bar=img.crop((bx0,y0,int(b[2]+10*sp),y1)).convert('RGB')
    ImageDraw.Draw(bar).rectangle((b[0]-bx0-2,b[1]-y0-2,b[2]-bx0+2,b[3]-y0+2),outline=(230,0,0),width=2)
    t=Image.new('RGB',(head.width+10+bar.width,bar.height+30),'white'); t.paste(head,(0,30)); t.paste(bar,(head.width+10,30))
    ImageDraw.Draw(t).text((4,2),label,fill=(0,0,0),font=f); return t
tiles=[]; key=[]
for i,o in enumerate(sel):
    w=o['w'][0]
    a=strip(o['g'],'#%d BLUE %s written %s (bar %s)'%(i+1,o['part'],o['written'],o['bar']))
    b=strip(w[1],'#%d witness %s written %s %s'%(i+1,w[0],w[2],'' if o['narrow'] else '(witness unsigned)'))
    t=Image.new('RGB',(max(a.width,b.width),a.height+b.height+20),'white'); t.paste(a,(0,0)); t.paste(b,(0,a.height+4))
    tiles.append(t); key.append(dict(n=i+1,**o))
out=pathlib.Path(sys.argv[1]); out.mkdir(parents=True,exist_ok=True)
json.dump(key,open(out/'key.json','w'),indent=0)
for s in range(0,len(tiles),6):
    ch=tiles[s:s+6]; W=max(t.width for t in ch); H=sum(t.height+10 for t in ch)
    sh=Image.new('RGB',(W,H),'white'); y=0
    for t in ch: sh.paste(t,(0,y)); y+=t.height+10
    sh.save(out/('sheet%02d.png'%(s//6+1)))
print(len(tiles))
