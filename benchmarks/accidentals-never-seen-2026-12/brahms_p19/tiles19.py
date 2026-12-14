import json,pickle,pathlib,sys
import fitz
from PIL import Image,ImageDraw,ImageFont
from tools.omr.staged import lane_report as LR
by=pickle.load(open('by19.pkl','rb')); sel=json.load(open('sel.json'))
out=pathlib.Path(sys.argv[1]); out.mkdir(parents=True,exist_ok=True)
pdf=fitz.open(str(LR.LIB/LR.PLATES['brahms']['pdf']))
pix=pdf[19].get_pixmap(dpi=600,colorspace=fitz.csGRAY); img=Image.frombytes("L",(pix.width,pix.height),pix.samples)
f=ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc",22); tiles=[]
for k in sel:
    g=k['g']; p=g.split('/'); sk='staff/%s/%s/%s'%tuple(p[1:4]); ck='cell/%s/%s/%s/%s'%tuple(p[1:5])
    ln=[r for r in by[sk] if r['quantity']=='staff_lines'][0]['value']; ex=[r for r in by[sk] if r['quantity']=='staff_extent'][0]['value']
    sp=(ln[-1]-ln[0])/4; y0=int(ln[0]-4*sp); y1=int(ln[-1]+4*sp)
    cb=[r for r in by.get(ck,[]) if r['quantity']=='cell_box']
    hb=[r for r in by[g] if r['quantity']=='glyph_box'][0]['detail']['bbox_page_px']
    if cb: bx0,bx1=int(cb[0]['value'][0]-sp),int(cb[0]['value'][2]+sp)
    else: bx0,bx1=int(hb[0]-14*sp),int(hb[2]+6*sp)
    head=img.crop((int(ex[0]-sp),y0,int(ex[0]+10*sp),y1)).convert('RGB')
    bar=img.crop((bx0,y0,bx1,y1)).convert('RGB')
    ImageDraw.Draw(bar).rectangle((hb[0]-bx0-2,hb[1]-y0-2,hb[2]-bx0+2,hb[3]-y0+2),outline=(230,0,0),width=2)
    t=Image.new('RGB',(head.width+8+bar.width,bar.height+30),'white'); t.paste(head,(0,30)); t.paste(bar,(head.width+8,30))
    ImageDraw.Draw(t).text((4,3),'#%d %s bar %s writes (see table)'%(k['n'],k['part'],k['bar']),fill=(0,0,0),font=f)
    tiles.append(t)
for s in range(0,len(tiles),5):
    ch=tiles[s:s+5]; W=max(t.width for t in ch); H=sum(t.height+6 for t in ch)
    sh=Image.new('RGB',(W,H),'white'); y=0
    for t in ch: sh.paste(t,(0,y)); y+=t.height+6
    sh=sh.resize((int(sh.width*0.7),int(sh.height*0.7))); sh.save(out/('sheet%02d.png'%(s//5+1)))
print(len(tiles))
