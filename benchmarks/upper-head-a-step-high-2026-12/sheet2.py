import sys,pickle,json,numpy as np
sys.path.insert(0,'.')
import finder as F
from PIL import Image, ImageDraw
T=pickle.load(open('table.pkl','rb'))
S=json.load(open('off.symbols.json'))
PART={'Flutes':'P1','Oboes':'P2','Clarinets':'P3','Bassoons':'P4','Horns':'P5','Viola':'P10'}
want=sys.argv[2].split(',')
tiles=[]
for o in T:
    r=o['r']; key='%s/%s/%s'%(r['page'],r['instrument'][:2],r['bar'])
    if key not in want: continue
    page=int(r['page']); ink=F.ink_page('lit',page)
    hs=[h for h in S['hosts'] if h['kind']=='note' and h['part']==PART[r['instrument']] and h['measure']==r['bar'] and h['page']==page and h['type'] in ('half','whole')]
    if not hs: continue
    cx=np.mean([h['cx'] for h in hs]); cy=np.mean([h['cy'] for h in hs])
    R=45; Z=5; x0,y0=int(cx-R),int(cy-R)
    c=ink[y0:y0+2*R,x0:x0+2*R]
    im=Image.fromarray(np.where(c,0,255).astype('uint8')).convert('RGB').resize((2*R*Z,2*R*Z),Image.NEAREST)
    d=ImageDraw.Draw(im); d.text((5,5),key+' '+r['printed']+' ('+r['interval']+')',fill='magenta')
    tiles.append(im)
W=4; n=len(tiles)
sheet=Image.new('RGB',(W*tiles[0].width,((n+W-1)//W)*tiles[0].height),'white')
for i,t in enumerate(tiles): sheet.paste(t,((i%W)*t.width,(i//W)*t.height))
sheet.save(sys.argv[1]); print(n)
