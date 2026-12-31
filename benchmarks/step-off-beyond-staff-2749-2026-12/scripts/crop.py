import json,sys,os,cv2,numpy as np,glob
from tools.omr import preprocessing as PP
S='/private/tmp/claude-501/s/856574397030/scratchpad/'
L='/Users/seanjohnson/Desktop/ReEngrave/library/editions/'
P=S+'probeDY/pages/'; Q=S+'probeEI/pages/'; os.makedirs(Q,exist_ok=True)
def page(pub,pg):
    f=P+'%s_%d.png'%(pub,pg)
    if not os.path.exists(f):
        f=Q+'%s_%d.png'%(pub,pg)
        if not os.path.exists(f):
            pdf=glob.glob(L+('**/*imslp575951.pdf' if pub=='Litolff' else '**/*imslp317803.pdf'),recursive=True)[0]
            im=PP.render_page(pdf,pg,dpi=600); cv2.imwrite(f,cv2.cvtColor(im.rgb,cv2.COLOR_RGB2GRAY))
    return cv2.imread(f,0)
MINI={('Litolff',1):'probeEF/arm/litolff-fullsize.lit03',('Litolff',2):'probeEF/arm/litolff-fullsize.lit03',('Litolff',3):'probeEF/arm/litolff-fullsize.lit03',('Litolff',5):'probeEF/arm/litolff-fullsize.lit45',
 ('Litolff',7):'probeEI/arm/litolff-fullsize.lit69',('Litolff',8):'probeEI/arm/litolff-fullsize.lit69',('Litolff',9):'probeEI/arm/litolff-fullsize.lit69',('Brahms',1):'l2743/arm/brahms.bra01',('Brahms',4):'probeEF/arm/brahms.bra35',('Brahms',5):'probeEF/arm/brahms.bra35',('Brahms',14):'probeEI/arm/brahms.bra1314',('Brahms',19):'probeEI/arm/brahms.bra1819'}
def crop(pub,pg,box,w=9,h=8,z=2,text=None):
    g=page(pub,pg); s=27 if pub=='Brahms' else 33
    cx=(box[0]+box[2])/2; cy=(box[1]+box[3])/2
    x0,x1=int(max(0,cx-w*s)),int(cx+w*s); y0,y1=int(max(0,cy-h*s)),int(cy+h*s)
    c=cv2.cvtColor(g[y0:y1,x0:x1],cv2.COLOR_GRAY2BGR); c=cv2.resize(c,None,fx=z,fy=z,interpolation=cv2.INTER_CUBIC)
    cv2.rectangle(c,(int((box[0]-x0)*z),int((box[1]-y0)*z)),(int((box[2]-x0)*z),int((box[3]-y0)*z)),(0,0,255),1)
    if text: cv2.putText(c,text,(6,24),0,.7,(0,0,200),2)
    return c
