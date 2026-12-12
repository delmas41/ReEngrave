import sys,inspect
sys.path.insert(0,'/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-ad41372bd48a5af4f')
import tools.omr.measure_extractor as M
src=inspect.getsource(M.strokes_are_one_sign)
src=src.replace("        if free.size == 0 or float(free.mean(axis=0).min()) <= ONE_SIGN_BLANK_INK_SHARE:","        VALS.append(float(free.mean(axis=0).min()) if free.size else 0.0)\n        if free.size == 0 or float(free.mean(axis=0).min()) <= ONE_SIGN_BLANK_INK_SHARE:")
ns={}; exec(src, M.__dict__, ns)
import json,gzip,numpy as np,dataclasses
from tools.omr.types import Staff
names={f.name for f in dataclasses.fields(Staff) if f.init}
R='/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/cell-maps/'
plates={'litolff':'55d95838e0709b92-dpi600','brahms':'be40c09fbd9f55f0-dpi600'}
signs=[('brahms',0,0,5388,5400),('brahms',1,0,1830,1840),('brahms',2,1,5484,5496),('brahms',3,0,1671,1688),('brahms',10,1,2584,2600),('brahms',11,1,5240,5252),('brahms',26,0,2429,2448),('brahms',26,1,5488,5508),('litolff',16,1,2623,2632),('litolff',5,0,1922,1932)]
allv=[]
for plate,pg,si,xa,xb in signs:
    p=json.load(gzip.open(R+plates[plate]+'/pages/p%03d.json.gz'%pg))
    b=np.load('pages/%s_p%02d.npz'%(plate,pg))['binary']
    sts=[Staff(**{k:v for k,v in s.items() if k in names}) for s in p['staves'] if s['system_index']==si]
    M.__dict__['VALS']=[]
    r=ns['strokes_are_one_sign'](b,sts,float(xa),float(xb))
    v=M.__dict__['VALS']; allv+=v
    print(plate,pg,si,xa,xb,r,len(v),'clearest-col ink: max %.2f median %.2f'%(max(v) if v else -1, np.median(v) if v else -1))
print('all signs: n',len(allv),'max',max(allv),'p90',np.percentile(allv,90))
