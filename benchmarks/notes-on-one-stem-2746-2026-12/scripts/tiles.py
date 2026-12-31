import json,pathlib,re,collections
import numpy as np, PIL.Image, PIL.ImageDraw
from tools.omr.staged import cell_map as CM, claim_readout as CR
W=pathlib.Path('/private/tmp/claude-501/s/856574397030/scratchpad/probeEF'); A='/private/tmp/claude-501/s/856574397030/scratchpad/l2743/arm'
OUT=pathlib.Path('out/print/one-stem-1230'); OUT.mkdir(parents=True,exist_ok=True)
exec(open(W/'common.py').read())
cases=json.load(open(W/'cases.json'))
tr={}
for f in W.glob('trace_*.json'): tr.update(json.load(open(f)))
def boxof(i):
    if str(i) in tr:
        v=tr[str(i)]; return v['exy'],v['sp']
    x=cases[i]['row']; 
    return None
L='editions/beethoven/symphony-5-op67/beethoven--symphony-5-op67--henry-litolff-s-verlag-1870--imslp575951.pdf'
B='editions/brahms/symphony-1-op68/brahms--symphony-1-op68--breitkopf-hartel-brahms--imslp317803.pdf'
m=json.load(open(A+'/litolff.lit139.mini-record.json'))
g={o['subject']:o['detail']['bbox_page_px'] for o in m['observations'] if o['quantity']=='glyph_box'}
bb=g['glyph/9/1/3/10/10']
jobs=[('1_flutes_bar55_litolff_p2',L,2,boxof(6)),('2_bassoons_bar78_litolff_p2',L,2,boxof(8)),('3_oboe_bar102_litolff_p3',L,3,boxof(11)),
('4_viola_bar169_litolff_p5',L,5,boxof(25)),('5_bassoon_bar298_litolff_p9',L,9,(((bb[0]+bb[2])/2,(bb[1]+bb[3])/2),30.8)),('6_bassoon_bar263_brahms_p14',B,14,boxof(53))]
for name,p,pg,(xy,sp) in jobs:
    pdf=CR.LIB/p
    (pws,cells),=CM.load_prepared(pdf,[pg],root=W/'cellmaps' if 'beethoven' in p else CM.ROOT_DEFAULT)
    img=np.asarray(pws.page.binary).astype(np.uint8)
    if img.max()<=1: img=img*255
    if img.mean()<128: img=255-img
    ex,ey=xy
    st=sorted([s.line_ys for s in pws.staves], key=lambda l:l[0])
    j=min(range(len(st)),key=lambda j:abs((st[j][0]+st[j][-1])/2-ey))
    top=st[max(0,j-1)][0]-2*sp; bot=st[min(len(st)-1,j+1)][-1]+2*sp
    x0,x1=max(0,int(ex-13*sp)),int(ex+13*sp); y0,y1=max(0,int(min(top,ey-6*sp))),int(max(bot,ey+6*sp))
    c=PIL.Image.fromarray(img[y0:y1,x0:x1]).convert('RGB'); d=PIL.ImageDraw.Draw(c)
    h2=(1.3 if name.startswith('6') else .6)
    d.rectangle([ex-.8*sp-x0,ey-.6*sp-y0,ex+.8*sp-x0,ey+h2*sp-y0],outline=(220,30,30),width=3)
    c.save(OUT/(name+'.png'))
    print(OUT/(name+'.png'))
