"""Crop sheets for the census: one tile per case, the mark's own staff, two thin boxes -- BLUE = the first mark (the claim
or the rest/dynamic box), RED = the notehead box. Usage: sheet.py ROWS.json PLATE PAGE OUT.png [census-prefix ...] [--n 10]"""
import json,sys,os,random,pickle,ast
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from tools.omr.staged import lane_report as LR
from tools.omr.preprocessing import render_page
from load import load
SC='/private/tmp/claude-501/s/939606582134/scratchpad/'
def page_img(plate,pg):
    f=SC+'rgb_%s_%d.npy'%(plate,pg)
    if not os.path.exists(f): np.save(f,render_page(str(LR.LIB/LR.PLATES[plate]['pdf']),pg,dpi=600).rgb)
    return Image.fromarray(np.load(f)).convert('RGB')
def tiles(cases,plate,pg,slice_rel,out,title=''):
    by=load(slice_rel,[pg]); im=page_img(plate,pg); u=LR.PLATES[plate]['unit']
    strokes={}
    for r in by.get('page/%d'%pg,[]):
        if r['quantity']=='page_stroke':
            d=r['detail']; d=ast.literal_eval(d) if isinstance(d,str) else d; strokes[d['ordinal']]=d
    F=ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc",18)
    T=[]
    for i,c in enumerate(cases,1):
        blue=[b for b in c.get('blue',[])]; red=[b for b in c.get('red',[])]
        for s in c.get('blue_strokes',[]):
            if s in strokes: blue.append(strokes[s]['bbox_page_px'])
        allb=blue+red
        cx=(min(b[0] for b in allb)+max(b[2] for b in allb))/2; cy=(min(b[1] for b in allb)+max(b[3] for b in allb))/2
        x0,y0=int(cx-7*u),int(cy-6*u); crop=im.crop((x0,y0,int(cx+7*u),int(cy+6*u))).copy(); d=ImageDraw.Draw(crop)
        for b,col in [(b,(30,90,255)) for b in blue]+[(b,(230,0,0)) for b in red]:
            d.rectangle([b[0]-x0-2,b[1]-y0-2,b[2]-x0+2,b[3]-y0+2],outline=col,width=2)
        crop=crop.resize((420,int(420*crop.height/crop.width)))
        d=ImageDraw.Draw(crop); d.text((4,2),'%d %s'%(i,c.get('label','')),fill=(0,140,0),font=F)
        T.append(crop)
    if not T: return
    cols=5; rows=(len(T)+cols-1)//cols; h=max(t.height for t in T)
    S=Image.new('RGB',(cols*424,rows*(h+4)+30),'white'); ImageDraw.Draw(S).text((4,4),title+'   BLUE = first mark (claim / rest / dynamic box), RED = notehead box',fill=(0,0,0),font=F)
    for i,t in enumerate(T): S.paste(t,((i%cols)*424,30+(i//cols)*(h+4)))
    S.save(out); print(out,len(T))
