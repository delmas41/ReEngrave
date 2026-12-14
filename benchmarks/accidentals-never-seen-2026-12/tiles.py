import json,pickle,sys,pathlib
import fitz
from PIL import Image, ImageDraw, ImageFont
from tools.omr.staged import lane_report as LR
by=pickle.load(open('by.pkl','rb'))
items=json.load(open(sys.argv[1])); out=pathlib.Path(sys.argv[2]); out.mkdir(parents=True,exist_ok=True)
per=int(sys.argv[3]) if len(sys.argv)>3 else 9
pdf=fitz.open(str(LR.LIB/LR.PLATES['litolff']['pdf']))
imgs={}; f=ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc",20)
tiles=[]
for i,it in enumerate(items):
    g=it['rg']; pg=int(g.split('/')[1])
    if pg not in imgs:
        pix=pdf[pg].get_pixmap(dpi=600,colorspace=fitz.csGRAY); imgs[pg]=Image.frombytes("L",(pix.width,pix.height),pix.samples)
    img=imgs[pg]
    b=[x for x in by[g] if x['quantity']=='glyph_box'][0]['detail']['bbox_page_px']
    sp=15.75; cy=(b[1]+b[3])/2
    x0=int(b[0]-8*sp); x1=int(b[2]+2*sp); y0=int(cy-5*sp); y1=int(cy+5*sp)
    t=img.crop((x0,y0,x1,y1)).convert('RGB')
    ImageDraw.Draw(t).rectangle((b[0]-x0-1,b[1]-y0-1,b[2]-x0+1,b[3]-y0+1),outline=(230,0,0),width=1)
    t=t.resize((int(t.width*2),int(t.height*2)))
    c=Image.new('RGB',(t.width,t.height+26),'white'); c.paste(t,(0,26))
    ImageDraw.Draw(c).text((3,2),'#%d %s %s %s->%s'%(i+1,it['where'],it['sub'],it['got'],it['truth']),fill=(0,0,0),font=f)
    tiles.append(c)
for s in range(0,len(tiles),per):
    ch=tiles[s:s+per]; cols=2
    W=max(t.width for t in ch); H=max(t.height for t in ch)
    rows=(len(ch)+cols-1)//cols
    sh=Image.new('RGB',(cols*(W+6),rows*(H+6)),'white')
    for k,t in enumerate(ch): sh.paste(t,((k%cols)*(W+6),(k//cols)*(H+6)))
    sh.save(out/('sheet%02d.png'%(s//per+1)))
print(len(tiles))
