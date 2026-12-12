import json,gzip,glob,sys,numpy as np,collections
sys.path.insert(0,'/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-ad41372bd48a5af4f')
from tools.omr import measure_extractor as M
from tools.omr.types import Staff
R='/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/cell-maps/'
plates={'litolff':'55d95838e0709b92-dpi600','brahms':'be40c09fbd9f55f0-dpi600'}
import dataclasses
names={f.name for f in dataclasses.fields(Staff) if f.init}
for plate,d in plates.items():
    n=0; joined=[]; pairs=0
    for f in sorted(glob.glob(R+d+'/pages/*.json.gz')):
        p=json.load(gzip.open(f)); pg=p['page_index']
        b=np.load('pages/%s_p%02d.npz'%(plate,pg))['binary']
        staves=[Staff(**{k:v for k,v in s.items() if k in names}) for s in p['staves']]
        bls=collections.defaultdict(list)
        for bl in p['barlines']: bls[bl['system_index']].append(bl)
        for si,bb in bls.items():
            sts=[s for s in staves if s.system_index==si]
            ev={x['x']:{'n_votes':x['n_votes']} for x in bb}
            xs=sorted(ev)
            pairs+=len(xs)-1
            out=M._join_one_sign(b,sts,xs,ev,{})
            if len(out)!=len(xs): joined.append((pg,si,sorted(set(xs)-set(out)),sorted(set(out)-set(xs))))
    print(plate,'adjacent pairs',pairs,'joined',joined)
