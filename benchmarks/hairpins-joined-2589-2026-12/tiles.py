import json, numpy as np
from PIL import Image, ImageDraw, ImageFont
S='/private/tmp/claude-501/s/939606582134/scratchpad/'
OUT='/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a59c7d1f19ab8a823/out/print/2589-hairpins/'
st=json.load(open('staves.json')); rows=st['rows']; loc={tuple(v):int(k) for k,v in st['local'].items()}
row={r['index']:r for r in rows}
truth=json.load(open('/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a59c7d1f19ab8a823/data/hand-truth/bars/imslp317803/1.json'))
cellx={(b['place']['system'],b['place']['staff'],b['place']['cell']):b['place']['cell_box_page_px'][::2] for b in truth['bars']}
rgb=np.load(S+'rgb_brahms_1.npy')
def tile(sys_,staff,cell,label):
    r=row[loc[(sys_,staff)]]; sp=r['spacing']; y0=int(r['top']-2.5*sp); y1=int(r['bottom']+6*sp)
    x0,x1=cellx[(sys_,staff,cell)]; x0=int(x0-3*sp); x1=int(x1+5*sp)
    # left margin of this staff: clef and key
    xs=min(v[0] for k,v in cellx.items() if k[0]==sys_)
    left=Image.fromarray(rgb[y0:y1,int(xs-60):int(xs+330)]); bar=Image.fromarray(rgb[y0:y1,x0:x1])
    im=Image.new('RGB',(left.width+12+bar.width,bar.height+40),'white'); im.paste(left,(0,40)); im.paste(bar,(left.width+12,40))
    ImageDraw.Draw(im).line([(left.width+5,40),(left.width+5,im.height)],fill=(160,160,160),width=2)
    ImageDraw.Draw(im).text((8,8),label,fill=(0,0,0),font=ImageFont.load_default())
    return im
def sheet(name,items):
    ims=[tile(*it) for it in items]; W=max(i.width for i in ims)
    sh=Image.new('RGB',(W,sum(i.height+20 for i in ims)),'white'); y=0
    for i in ims: sh.paste(i,(0,y)); y+=i.height+20
    sh.save(OUT+name+'.png')
G={'1-joined-to-another-mark':[(0,0,0,'1  Brahms p1 Flute bar 8'),(0,10,0,'2  Violin II bar 8'),(0,11,0,'3  Viola bar 8'),(0,9,4,'4  Violin I bar 12'),(0,11,3,'5  Viola bar 11'),(1,0,3,'6  Flute bar 18'),(1,8,1,'7  Violin I bar 16'),(1,8,3,'8  Violin I bar 18'),(1,10,0,'9  Viola bar 15')],
   '2-note-at-the-tip-not-written':[(0,0,4,'1  Brahms p1 Flute bar 12'),(0,3,3,'2  Bassoon bar 11'),(0,3,4,'3  Bassoon bar 12'),(0,10,4,'4  Violin II bar 12'),(0,12,0,'5  Cello bar 8'),(1,3,2,'6  Bassoon bar 17')],
   '3-under-a-word-box':[(1,8,0,'1  Brahms p1 Violin I bar 15'),(1,9,1,'2  Violin II bar 16')],
   '4-one-hairpin-two-bars':[(1,0,3,'1  Brahms p1 Flute bars 18-19'),(1,3,3,'2  Bassoon bars 17-18')]}
for n,it in G.items(): sheet(n,it); print(n,len(it))
