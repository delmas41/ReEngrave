import os, json, pathlib, sys
os.environ["OMR_SURYA_KEEP_ALIVE"]="0"
import numpy as np
from PIL import Image, ImageDraw
from tools.omr.staged import cell_map as CM
S='/private/tmp/claude-501/s/939606582134/scratchpad/t/'
PDF=pathlib.Path("library/editions/beethoven/symphony-5-op67/beethoven--symphony-5-op67--henry-litolff-s-verlag-1870--imslp984073.pdf")
# case: (label, page, head box, stem box)
rp=json.load(open(S+'replay.json'))
obs=json.load(open(S+'obs_p23.json'))
gb={o['subject']:o['detail']['bbox_page_px'] for o in obs if o['quantity']=='glyph_box'}
cases=[('L1_V47_C3','glyph/2/1/9/13/2'),('L2_T52','glyph/3/0/6/3/9'),('L3_V54','glyph/3/0/9/5/1'),('L4_V55','glyph/3/0/9/6/5'),('L5_C52','glyph/3/0/10/3/6'),('L6_C54','glyph/3/0/10/5/1'),
 ('X1_V45_wrongpitch','glyph/2/1/9/11/3'),('X2_V46_chordmember','glyph/2/1/9/12/0'),('X3_V48_wrongpitch','glyph/2/1/9/14/8'),('X4_V49_chordmember','glyph/3/0/9/0/8'),
 ('R1_VnII45','glyph/2/1/8/11/0'),('R2_V53','glyph/3/0/9/4/0')]
cache={}
out=[]
for name,k in cases:
    page=int(k.split('/')[1])
    if page not in cache:
        (pws,cells),=CM.load_prepared(PDF,[page],root=CM.ROOT_DEFAULT); cache[page]=pws
    pws=cache[page]
    b=gb[k]; cy=(b[1]+b[3])/2; cx=(b[0]+b[2])/2
    # staff
    best=min(pws.staves,key=lambda s:abs(np.mean(s.line_ys)-cy))
    ly=best.line_ys; top,bot=min(ly),max(ly)
    sx0=int(getattr(best,'x_start',getattr(best,'x0',0)) or 0)
    img=(pws.page.binary==0)
    H,W=img.shape
    y0=int(max(0,min(top,b[1])-140)); y1=int(min(H,max(bot,b[3])+90))
    x0=int(max(0,cx-170)); x1=int(min(W,cx+170))
    bar=Image.fromarray(np.where(img[y0:y1,x0:x1],0,255).astype('uint8')).convert('RGB')
    # clef strip
    cs0=sx0; cs1=sx0+200
    clef=Image.fromarray(np.where(img[y0:y1,cs0:cs1],0,255).astype('uint8')).convert('RGB')
    d=ImageDraw.Draw(bar)
    # thin red box on the stem region claimed by replay (the stem box) 
    for box,res in rp[str(page)]['calls']:
        sx,sy,sw,sh=box
        if abs((sx+sw/2)-cx)<40 and sy-10<=cy<=sy+sh+60 and sh>60:
            d.rectangle([sx-x0-14,sy-y0,sx+sw-x0+14,sy+sh-y0],outline=(220,0,0),width=1)
    w=clef.width+10+bar.width
    canvas=Image.new('RGB',(w,bar.height),(255,255,255)); canvas.paste(clef,(0,0)); canvas.paste(bar,(clef.width+10,0))
    p='out/print/2501/%s.png'%name; canvas.save(p); out.append(p)
    print(name,k,'staff',best.__dict__.get('staff_index','?'),'crop',x0,y0,x1,y1,flush=True)
