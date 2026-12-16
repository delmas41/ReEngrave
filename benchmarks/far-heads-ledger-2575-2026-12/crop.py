import sys; sys.path.insert(0,'.')
from common import *
from render import page_gray
import cv2, numpy as np
def crop(plate,page,cx,cy,sp,out,half_w=4.5,up=7,down=7,marks=()):
    g=page_gray(plate,page)
    x0=int(cx-half_w*sp); x1=int(cx+half_w*sp); y0=int(cy-up*sp); y1=int(cy+down*sp)
    c=g[max(0,y0):y1,max(0,x0):x1]
    c=cv2.cvtColor(c,cv2.COLOR_GRAY2BGR)
    c=cv2.resize(c,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC)
    for (kind,(a,b,c2,d)) in marks:
        pass
    cv2.imwrite(str(out),c)
