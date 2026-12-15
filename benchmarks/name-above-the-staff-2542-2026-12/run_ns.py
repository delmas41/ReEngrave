import sys,os,time,pickle; sys.path.insert(0,'.'); sys.path.insert(0,'/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a2512009ec45bdfa4')
os.environ['OMR_SURYA_KEEP_ALIVE']='0'
import cv2
from nz import *
from tools.omr.staged import name_above as NA
from tools.omr import staff_labels_surya as SU
cb=pickle.load(open('cb.pkl','rb'))
jobs=[]
S=staves(load('tch'))
for k in sorted(S):
    if k[0]>=137: jobs.append(('tch',k))
S=staves(load('lit'))
for k in [(1,0),(2,0),(2,1),(3,0),(3,1),(4,0)]: jobs.append(('lit',k))
S=staves(load('bra'))
for k in [(0,0),(1,0),(1,1),(2,0),(2,1),(3,0)]: jobs.append(('bra',k))
res={}
with SU.worker_session():
    for name,k in jobs:
        sts=staves(load(name))[k]
        gray=cv2.cvtColor(render_page(PDFS[name],k[0],dpi=600).rgb,cv2.COLOR_RGB2GRAY)
        ss=[dict(index=s['i'],top=s['top'],bot=s['bot'],sp=s['sp'],x_start=s['x0'],first_bar_x1=cb.get(s['subject']) if name=='tch' else None) for s in sts]
        r=NA.read_system(gray,ss)
        res[(name,k)]=r; print(name,k,{i:(v['name'],v['instrument'],v['why'],v['dx'],v['dy']) for i,v in r.items()},flush=True)
pickle.dump(res,open('run_ns.pkl','wb'))
