import sys,json
from cell import *
def crop(st,ce,out,extra=0,S=2,only=None):
    g=cellglyphs(st,ce); si=staffinfo(st)
    L=si['staff_lines']; sp=si['staff_spacing']
    ys=L if isinstance(L,list) else None
    boxes={}
    for k,rs in g.items():
        for r in rs:
            if r['quantity']=='glyph_box': boxes[int(k.split('/')[-1])]=(r['detail']['bbox_page_px'],r['value'][0],r['detail'].get('category'))
    nb=[b for n,(b,c,cat) in boxes.items() if cat in('notehead','rest')]
    x0=int(min(b[0] for b in nb)-40);x1=int(max(b[2] for b in nb)+40)
    if isinstance(L[0],(list,tuple)): ylist=[l[0] if isinstance(l,(list,tuple)) else l for l in L]
    else: ylist=L
    spv=sp if not isinstance(sp,(list,dict)) else (sp[0] if isinstance(sp,list) else list(sp.values())[0])
    y0=int(min(ylist)-5*spv);y1=int(max(ylist)+5*spv)
    t=rgb.crop((x0,y0,x1,y1)).convert('RGB'); t=t.resize((t.width*S,t.height*S),Image.LANCZOS); d=ImageDraw.Draw(t)
    F=ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc",14)
    col={'notehead':(230,0,0),'rest':(0,150,0),'flag':(150,0,150)}
    for n,(b,c,cat) in boxes.items():
        if cat not in col: continue
        if only and n not in only: continue
        if b[2]<x0 or b[0]>x1: continue
        d.rectangle(((b[0]-x0)*S,(b[1]-y0)*S,(b[2]-x0)*S,(b[3]-y0)*S),outline=col[cat],width=1)
        d.text(((b[0]-x0)*S,(b[3]-y0)*S+1),str(n),fill=col[cat],font=F)
    t.save(out); print(out,t.size,ylist,spv)
if __name__=='__main__':
    crop(int(sys.argv[1]),int(sys.argv[2]),sys.argv[3])
