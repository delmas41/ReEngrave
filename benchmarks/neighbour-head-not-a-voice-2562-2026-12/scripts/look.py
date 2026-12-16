import sys,json
from crops import *
from emu import gs,box,own
from PIL import ImageDraw
o=json.load(open('run4.json'))
def one(cell,out):
    page=B[cell]['page']; im=Image.fromarray(render_page(str(pdf),page,dpi=600).rgb).convert('RGB')
    p=cell.split('/'); staff='staff/%s/%s/%s'%tuple(p[1:4]); ln=lines[staff]; sp=spc[staff]
    y0=int(ln[0]-7*sp); y1=int(ln[-1]+7*sp); cb=B[cell]['cell_box']; x0=int(cb[0]-1.5*sp); x1=int(cb[2]+1.5*sp)
    bar=im.crop((x0,y0,x1,y1)); d=ImageDraw.Draw(bar)
    # own staff lines marker on left margin: bracket
    d.rectangle((0,int(ln[0]-y0),6,int(ln[-1]-y0)),fill=(0,0,255))
    for g in o[cell]['drop']:
        b=box[gs(cell,g)]['detail']['bbox_page_px']; cx=(float(b[0])+float(b[2]))/2-x0
        d.rectangle((float(b[0])-x0-4,float(b[1])-y0-4,float(b[2])-x0+4,float(b[3])-y0+4),outline=(220,0,0),width=5)
    s=1000/bar.width; bar=bar.resize((1000,int(bar.height*s))); bar.save(out)
for c in json.load(open(sys.argv[1])): one(c,'L_'+c.replace('cell/','').replace('/','-')+'.png')
