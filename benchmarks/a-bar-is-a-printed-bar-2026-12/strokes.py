import json,gzip,glob,sys,numpy as np, collections
sys.path.insert(0,'/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-ad41372bd48a5af4f')
from tools.omr import repeat_dots as RD
R='/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/cell-maps/'
plates={'litolff':'55d95838e0709b92-dpi600','brahms':'be40c09fbd9f55f0-dpi600'}
def runs(mask):
    out=[];st=None
    for i,f in enumerate(list(mask)+[False]):
        if f and st is None: st=i
        elif not f and st is not None: out.append((st,i-1)); st=None
    return out
res={}
for plate,d in plates.items():
    rows=[]
    for f in sorted(glob.glob(R+d+'/pages/*.json.gz')):
        p=json.load(gzip.open(f)); pg=p['page_index']
        b=np.load('pages/%s_p%02d.npz'%(plate,pg))['binary']
        ink01=(b<128).astype(np.uint8)
        stv=[s for s in p['staves'] if len(s['line_ys'])>=5]
        bls=collections.defaultdict(list)
        for bl in p['barlines']: bls[bl['system_index']].append(bl['x'])
        for si,xs in bls.items():
            sts=[s for s in stv if s['system_index']==si]
            sp=float(np.median([(s['line_ys'][-1]-s['line_ys'][0])/4 for s in sts]))
            xs=sorted(xs)
            for x in xs:
                per=[]
                for s in sts:
                    y0,y1=s['line_ys'][0],s['line_ys'][-1]+1
                    xa=int(x-2.5*sp); xz=int(x+2.5*sp)
                    band=ink01[y0:y1,xa:xz]
                    share=band.mean(axis=0)
                    rr=[(xa+a,xa+c) for a,c in runs(share>=0.9)]
                    # keep strokes not wider than 0.8 sp
                    rr=[r for r in rr if r[1]-r[0]+1<=0.8*sp]
                    # chain strokes nearest x
                    dl=RD.find_pair(ink01,s['line_ys'],float(min([r[0] for r in rr],default=x)),'left') is not None
                    dr=RD.find_pair(ink01,s['line_ys'],float(max([r[1] for r in rr],default=x)),'right') is not None
                    per.append(dict(strokes=rr,dl=dl,dr=dr))
                rows.append(dict(page=pg,system=si,x=x,sp=sp,xs=xs,per=per))
        print(plate,pg,flush=True)
    res[plate]=rows
json.dump(res,open('strokes.json','w'))
