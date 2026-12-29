import sys,cv2,numpy as np
from tools.omr.preprocessing import render_page
L='/Users/seanjohnson/Desktop/ReEngrave/library/editions/'
PDF={'lit':L+'beethoven/symphony-5-op67/beethoven--symphony-5-op67--henry-litolff-s-verlag-1870--imslp575951.pdf','bra':L+'brahms/symphony-1-op68/brahms--symphony-1-op68--breitkopf-hartel-brahms--imslp317803.pdf'}
P='/private/tmp/claude-501/s/939606582134/scratchpad/l2719/pg/'
for a in sys.argv[1:]:
    pl,p=a.split(':'); r=render_page(PDF[pl],int(p),dpi=600)
    g=cv2.cvtColor(r.rgb,cv2.COLOR_BGR2GRAY) if r.rgb.ndim==3 else r.rgb
    np.save(P+'pg.%s.p%s.npy'%(pl,p),g); print(a,g.shape,r.binary.shape,r.binary.dtype,np.unique(r.binary)[:4])
