"""print-only tiles: one staff, its clef and key at the left, then the two bars the arc joins. Nothing of ours drawn."""
exec(open('/private/tmp/claude-501/s/939606582134/scratchpad/l2591/load.py').read())
import numpy as np
from PIL import Image, ImageDraw, ImageFont
spec=json.load(open(sys.argv[1])); outp=sys.argv[2]; title=sys.argv[3]
recs={}; tiles=[]
for n,(plate,row) in enumerate(spec,1):
    if plate not in recs:
        r=load(plate); o=r['observations']
        recs[plate]=dict(pa={x['id']:x for x in o if x['quantity']=='page_arc'},sl={x['subject']:x['value'] for x in o if x['quantity']=='staff_lines'},
                         se={x['subject']:x['value'] for x in o if x['quantity']=='staff_extent'})
        del r
    R=recs[plate]; d=R['pa'][row]['detail']; sp=d['space_page_px']; p=int(R['pa'][row]['subject'].split('/')[1])
    st='staff/%d/%d/%d'%(p,d['staff'][0],d['staff'][1]); L=R['sl'][st]; E=R['se'][st]
    a=np.load('%s/../rgb_%s_%d.npy'%(S,plate,p),mmap_mode='r')
    b=d['bbox_page_px']
    y0=int(min(L[0],b[1])-3.5*sp); y1=int(max(L[-1],b[3])+3.5*sp)
    D=np.stack([(np.asarray(a[int(l)-1:int(l)+2,:]).mean(axis=2).min(axis=0)<110) for l in L]).mean(axis=0)
    x=0
    while x<len(D)-30 and D[x:x+30].mean()<0.6: x+=1
    left=np.asarray(a[y0:y1,max(0,int(x-sp)):int(x+9*sp)])
    mid=np.asarray(a[y0:y1,int(b[0]-5*sp):int(b[2]+5*sp)])
    gap=np.full((y1-y0,int(sp*1.5),3),255,np.uint8)
    t=np.concatenate([left,gap,mid],axis=1)
    im=Image.fromarray(t); s=1.6; im=im.resize((int(im.width*s),int(im.height*s)))
    tiles.append((n,im))
W=max(im.width for _,im in tiles)+20; H=sum(im.height+40 for _,im in tiles)+60
sheet=Image.new('RGB',(W,H),'white'); dr=ImageDraw.Draw(sheet)
try: f=ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc',26)
except Exception: f=None
dr.text((10,10),title,fill='black',font=f); y=60
for n,im in tiles:
    dr.text((10,y),'Tile %d'%n,fill='black',font=f); y+=32; sheet.paste(im,(10,y)); y+=im.height+8
sheet.save(outp); print(outp, sheet.size)
