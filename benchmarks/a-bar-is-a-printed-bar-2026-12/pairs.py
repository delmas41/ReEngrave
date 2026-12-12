import json,gzip,sys,numpy as np,dataclasses,collections
sys.path.insert(0,'/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-ad41372bd48a5af4f')
from tools.omr import measure_extractor as M
from tools.omr.types import Staff
names={f.name for f in dataclasses.fields(Staff) if f.init}
R='/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/cell-maps/'
plates={'litolff':'55d95838e0709b92-dpi600','brahms':'be40c09fbd9f55f0-dpi600'}
d=json.load(open('strokes.json'))
for plate,rows in d.items():
    cache={}
    res=collections.Counter(); ex=[]
    for r in rows:
        pg,si,x,sp=r['page'],r['system'],r['x'],r['sp']
        if pg not in cache:
            p=json.load(gzip.open(R+plates[plate]+'/pages/p%03d.json.gz'%pg))
            cache={pg:(np.load('pages/%s_p%02d.npz'%(plate,pg))['binary'],[Staff(**{k:v for k,v in s.items() if k in names}) for s in p['staves']])}
        b,staves=cache[pg]; sts=[s for s in staves if s.system_index==si]
        # candidate second-stroke centres within 1.0 sp right of x (or left), voted by staves
        cand=collections.Counter()
        for s in r['per']:
            for a,c in s['strokes']:
                m=(a+c)/2
                if 0.25*sp < abs(m-x) < 1.0*sp: cand[int(round(m/4))*4]+=1
        for m,n in cand.items():
            if n<2: continue
            xa,xb=sorted((float(x),float(m)))
            one=M.strokes_are_one_sign(b,sts,xa,xb)
            res[one]+=1; ex.append((pg,si,x,m,n,round(abs(m-x)/sp,2),one))
    print(plate,dict(res))
    for e in ex: print('  ',e)
