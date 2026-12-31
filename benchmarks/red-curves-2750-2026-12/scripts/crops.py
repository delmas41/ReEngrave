import sys,pickle
W='/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-ac99cefd5b497d722'
sys.path.insert(0,W)
import cv2,numpy as np
from tools.omr.preprocessing import render_page
from cz import *
L='/Users/seanjohnson/Desktop/ReEngrave/library/editions/'
PDF=dict(brahms=L+'brahms/symphony-1-op68/brahms--symphony-1-op68--breitkopf-hartel-brahms--imslp317803.pdf',litolff=L+'beethoven/symphony-5-op67/beethoven--symphony-5-op67--henry-litolff-s-verlag-1870--imslp575951.pdf')
want=[('system_end_half','brahms','obs:102366'),('held_staff','brahms','obs:157022'),('binder_end_not_named','litolff','obs:198678'),('two_voices','brahms','obs:157039'),('second_curve_same_notes','brahms','obs:102211'),('hairpin_piece','brahms','obs:102225')]
import os; os.makedirs(W+'/out/print/red-curves-1230',exist_ok=True)
cache={}
for name,pub,row in want:
    r=[r for r in nw if r['pub']==pub and r['arc']['row']==row][0]
    pg=r['page']
    if (pub,pg) not in cache:
        im=render_page(PDF[pub],pg,dpi=600).rgb
        im=cv2.cvtColor(np.array(im),cv2.COLOR_RGB2BGR); cache[(pub,pg)]=im
    im=cache[(pub,pg)]
    if im.ndim==2: im=cv2.cvtColor(im,cv2.COLOR_GRAY2BGR)
    else: im=im.copy()
    p=r['li']['pts']; sp=r['li']['sp']
    x0,y0,x1,y1=p[:,0].min(),p[:,1].min(),p[:,0].max(),p[:,1].max()
    pad=0.35*sp
    cv2.rectangle(im,(int(x0-pad),int(y0-pad)),(int(x1+pad),int(y1+pad)),(0,0,255),2)
    cx=(x0+x1)/2; cy=(y0+y1)/2; hw=max((x1-x0)/2+8*sp,14*sp); hh=14*sp
    c=im[max(0,int(cy-hh)):int(cy+hh),max(0,int(cx-hw)):int(cx+hw)]
    f=W+'/out/print/red-curves-1230/%s_%s_p%d.png'%(name,pub,pg)
    cv2.imwrite(f,c); print(f,c.shape,sp,pg)
