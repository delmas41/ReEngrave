"""2.593 r4: crops of the judged heads refused for ink past their outer edge (what mark is that ink?)."""
import numpy as np, sys
from PIL import Image, ImageDraw
from table import *
want={'glyph/2/1/1/14/2','glyph/2/1/9/6/4','glyph/2/1/2/12/3','glyph/2/1/3/14/6','glyph/3/0/3/4/6','glyph/3/1/2/10/1'}
tiles=[]
for b in test.heads:
    if b['subj'] not in want: continue
    I=ink(b['plate'],b['page']); sp=b['u']; x0,y0,x1,y1=[int(v) for v in b['box']]
    m=int(3*sp); ya,yb,xa,xb=max(0,y0-m),y1+m,max(0,x0-m),x1+m
    im=Image.fromarray(np.where(I[ya:yb,xa:xb],0,255).astype(np.uint8)).convert('RGB')
    d=ImageDraw.Draw(im); d.rectangle([x0-xa,y0-ya,x1-xa,y1-ya],outline=(255,0,0))
    tiles.append(im.resize((im.width*2//3,im.height*2//3)))
W=sum(t.width for t in tiles)+10*len(tiles); H=max(t.height for t in tiles)
out=Image.new('RGB',(W,H),'white'); x=0
for t in tiles: out.paste(t,(x,0)); x+=t.width+10
out.save(sys.argv[1])
