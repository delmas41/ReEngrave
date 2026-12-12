import sys, os, numpy as np, pickle
sys.path.insert(0,'/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-ad41372bd48a5af4f')
from tools.omr.preprocessing import render_page
LIB='/Users/seanjohnson/Desktop/ReEngrave/library/'
PDF={'litolff':LIB+'editions/beethoven/symphony-5-op67/beethoven--symphony-5-op67--henry-litolff-s-verlag-1870--imslp984073.pdf',
     'brahms':LIB+'editions/brahms/symphony-1-op68/brahms--symphony-1-op68--breitkopf-hartel-brahms--imslp317803.pdf'}
OUT='/private/tmp/claude-501/s/885800263654/scratchpad/pages/'
os.makedirs(OUT,exist_ok=True)
plate=sys.argv[1]
for p in [int(x) for x in sys.argv[2:]]:
    f=OUT+'%s_p%02d.npz'%(plate,p)
    if os.path.exists(f): continue
    img=render_page(PDF[plate],p,dpi=600)
    np.savez_compressed(f,binary=img.binary,gray=getattr(img,'gray',None) if getattr(img,'gray',None) is not None else img.binary)
    print(plate,p,img.binary.shape,img.binary.dtype,img.binary.max(), [a for a in vars(img)])
