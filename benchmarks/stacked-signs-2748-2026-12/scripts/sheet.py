import PIL.Image,PIL.ImageDraw
from pop import *
def crop(n,w=(4.2,2.2),h=(3.0,3.0),scale=None,dots=True,W=300):
    ink,_=img(n['pub'],n['page']); sp=n['sp']
    ys=[m['y'] for m in n['mates']]; x0=int(n['lx']-w[0]*sp); x1=int(n['lx']+w[1]*sp); y0=int(min(ys)-h[0]*sp); y1=int(max(ys)+h[1]*sp)
    a=ink[max(0,y0):y1,max(0,x0):x1]
    im=PIL.Image.fromarray((~a*255).astype('uint8')).convert('RGB'); f=W/im.width; im=im.resize((W,int(im.height*f)),PIL.Image.LANCZOS)
    d=PIL.ImageDraw.Draw(im)
    for m in n['mates']:
        y=(m['y']-y0)*f; d.line([0,y,10,y],fill=(220,0,0) if m is n else (0,0,255),width=3); d.line([W-10,y,W,y],fill=(220,0,0) if m is n else (0,0,255),width=3)
        d.text((12,y-6),{'flat':'b','natural':'n','sharp':'#',None:'-'}.get(m['printed'],'?'),fill=(200,0,0))
    return im
def sheet(L,fn,lab,cols=6,W=300,H=420,**k):
    H0=H; s=PIL.Image.new('RGB',(cols*W,((len(L)+cols-1)//cols)*H),'white')
    for i,n in enumerate(L):
        im=crop(n,W=W-6,**k)
        if im.height>H-24: im=im.resize((int(im.width*(H-24)/im.height),H-24))
        x,y=(i%cols)*W,(i//cols)*H; s.paste(im,(x,y+20)); PIL.ImageDraw.Draw(s).text((x+4,y+4),lab(i,n),fill=(0,90,0))
    s.save(fn); print(fn,s.size)
