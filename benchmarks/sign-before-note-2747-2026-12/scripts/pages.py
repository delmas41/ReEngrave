import numpy as np,PIL.Image,pathlib
from tools.omr.staged import cell_map as CM, claim_readout as CR
P={'lit':('editions/beethoven/symphony-5-op67/beethoven--symphony-5-op67--henry-litolff-s-verlag-1870--imslp575951.pdf',[7]),
   'bra':('editions/brahms/symphony-1-op68/brahms--symphony-1-op68--breitkopf-hartel-brahms--imslp317803.pdf',[])}
W=pathlib.Path('/private/tmp/claude-501/s/856574397030/scratchpad/probeEF')
for k,(pdf,pgs) in P.items():
    for pg in pgs:
        try:
            (pws,cells),=CM.load_prepared(CR.LIB/pdf,[pg],root=W/'cellmaps' if k=='lit' else CM.ROOT_DEFAULT)
        except Exception as e:
            (pws,cells),=CM.load_prepared(CR.LIB/pdf,[pg])
        img=np.asarray(pws.page.binary).astype(np.uint8)
        if img.max()<=1: img=img*255
        if img.mean()<128: img=255-img
        PIL.Image.fromarray(img).save('%s%d.png'%(k,pg)); print(k,pg,img.shape,flush=True)
