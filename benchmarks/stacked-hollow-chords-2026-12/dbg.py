import sys, numpy as np
from PIL import Image, ImageDraw
import finder as F
from scipy import ndimage as ndi
def dbg(who,p,box,S=8,out='dbg.png'):
    ink=F.ink_page(who,p); x0,y0,x1,y1=box
    sub=ink[y0:y1,x0:x1]
    white=~ink; lab,n=ndi.label(white)
    im=np.where(sub,0,255).astype(np.uint8); im=np.stack([im]*3,-1)
    ids=np.unique(lab[y0:y1,x0:x1]); 
    sizes=ndi.sum(white,lab,ids[ids>0]) if (ids>0).any() else []
    for i,sz in zip(ids[ids>0],sizes):
        if sz<400:
            m=(lab[y0:y1,x0:x1]==i); im[m]=(255,150,150)
    T=Image.fromarray(im).resize(((x1-x0)*S,(y1-y0)*S),Image.NEAREST)
    T.save(out)
if __name__=='__main__':
    who,p=sys.argv[1],int(sys.argv[2]); b=[int(v) for v in sys.argv[3:7]]; dbg(who,p,b,out=sys.argv[7] if len(sys.argv)>7 else 'dbg.png')
