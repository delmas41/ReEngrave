import sys; sys.path.insert(0,'/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a2512009ec45bdfa4'); sys.path.insert(0,'/private/tmp/claude-501/s/939606582134/scratchpad/2542')
import pickle,cv2,numpy as np
from tools.omr.preprocessing import render_page
from geom import staves,key
from zone import *
ED='/Users/seanjohnson/Desktop/ReEngrave/library/editions/'
PDFS={'tch':ED+'tchaikovsky/symphony-4-op36/tchaikovsky--symphony-4-op36--jurgenson--imslp377460.pdf',
'lit':ED+'beethoven/symphony-5-op67/beethoven--symphony-5-op67--henry-litolff-s-verlag-1870--imslp984073.pdf',
'bra':ED+'brahms/symphony-1-op68/brahms--symphony-1-op68--breitkopf-hartel-brahms--imslp317803.pdf'}
def load(name):
    return pickle.load(open({'tch':'rows.pkl','lit':'lit_rows.pkl','bra':'bra_rows.pkl'}[name],'rb'))
def cands(name,systems):
    S=staves(load(name)); out=[]; pgimg={}
    for (pg,sy) in systems:
        if pg not in pgimg: pgimg={pg:cv2.cvtColor(render_page(PDFS[name],pg,dpi=600).rgb,cv2.COLOR_RGB2GRAY)}
        gray=pgimg[pg]; sts=S[(pg,sy)]; xr=xref_of(sts); prev=None
        for st in sts:
            sp=st['sp']; bx,zone=words_in_zone(gray,st,prev,sp,xr)
            for w in group(bx,sp):
                h=(w[3]-w[1])/sp; ww=(w[2]-w[0])/sp
                if not(0.7<=h<=2.4 and ww>=0.8): continue
                x0,y0,x1,y1=w; p=int(0.4*sp)
                c=gray[max(0,y0-p):y1+p,max(0,x0-p):x1+p]
                out.append(dict(name=name,sys=(pg,sy),staff=st['i'],xref=xr,top=st['top'],sp=sp,box=w,prev_bot=prev,
                   dx=round((x0-xr)/sp,1),dx1=round((x1-xr)/sp,1),dy=round((st['top']-y1)/sp,1),dyp=None if prev is None else round((y0-prev)/sp,1),h=round(h,1),crop=c))
            prev=st['bot']
    return out
if __name__=='__main__':
    allc=[]
    S=staves(load('tch')); tsys=sorted(k for k in S if k[0]>=137)
    allc+=cands('tch',tsys)
    S=staves(load('lit')); 
    lsys=[(1,0),(2,0),(2,1),(3,0),(3,1),(4,0)]
    allc+=cands('lit',[k for k in lsys if k in S])
    S=staves(load('bra'))
    bsys=[(0,0),(1,0),(1,1),(2,0),(2,1),(3,0)]
    allc+=cands('bra',[k for k in bsys if k in S])
    pickle.dump(allc,open('cands.pkl','wb'))
    import collections
    print(len(allc),collections.Counter(c['name'] for c in allc))
