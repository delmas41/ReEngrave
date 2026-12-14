import sys,pickle,numpy as np
sys.path.insert(0,'.')
import finder as F
from PIL import Image, ImageDraw, ImageFont
T=pickle.load(open('table.pkl','rb'))
want=sys.argv[2].split(',')
def staff_of(page,sys_i,cy):
    st,_=F.cmap('lit',page)
    c=[s for s in st if s['system_index']==sys_i]
    return min(c,key=lambda s:abs((s['line_ys'][0]+s['line_ys'][4])/2-cy))
tiles=[]
for o in T:
    r=o['r']; key='%s/%s/%s'%(r['page'],r['instrument'][:2],r['bar'])
    if key not in want or len(o['heads'])<2: continue
    page=int(r['page']); ink=F.ink_page('lit',page)
    hs=o['heads']; cx=np.mean([(h['box'][0]+h['box'][2])/2 for h in hs]); cy=np.mean([h['cy'] for h in hs])
    s=staff_of(page,int(r['system']),cy); ys=s['line_ys']; sp=(ys[4]-ys[0])/4
    L=F.local_lines(ink,cx,ys,sp)
    R=40; Z=6; x0,y0=int(cx-R),int(cy-R)
    c=ink[y0:y0+2*R,x0:x0+2*R]
    im=Image.fromarray(np.where(c,0,255).astype('uint8')).convert('RGB').resize((2*R*Z,2*R*Z),Image.NEAREST)
    d=ImageDraw.Draw(im)
    for h,col in zip(hs,['red','blue','purple']):
        b=h['box']; d.rectangle([(b[0]-x0)*Z,(b[1]-y0)*Z,(b[2]-x0)*Z,(b[3]-y0)*Z],outline=col,width=2)
    g=(L[4]-L[0])/8
    for tp in o['truepos']:
        y=L[0]+tp*g; d.line([(0,(y-y0)*Z),(40,(y-y0)*Z)],fill='lime',width=3); d.line([(2*R*Z-40,(y-y0)*Z),(2*R*Z,(y-y0)*Z)],fill='lime',width=3)
    d.text((5,5),key+' '+r['printed']+' -> '+(o['night'] or ''),fill='magenta')
    tiles.append(im)
n=len(tiles); W=4
sheet=Image.new('RGB',(W*tiles[0].width,((n+W-1)//W)*tiles[0].height),'white')
for i,t in enumerate(tiles): sheet.paste(t,((i%W)*t.width,(i//W)*t.height))
sheet.save(sys.argv[1]); print(n)
