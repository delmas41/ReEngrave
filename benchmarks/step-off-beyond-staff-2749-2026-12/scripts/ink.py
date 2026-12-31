import sys; sys.path.insert(0,'/private/tmp/claude-501/s/856574397030/scratchpad/probeEI')
from r5 import *
import json,pathlib
from tools.omr.staged import claim_readout as CR, cell_map as CM
tag,plate,pages=sys.argv[1],sys.argv[2],[int(x) for x in sys.argv[3].split(',')]
L,HD=pickle.load(open(S+'probeEI/r4.keep.pkl','rb')); W=pathlib.Path(S+'probeEF')
src=CR.resolve_source(S+'l2726/reads/saved/%s.rec.json'%tag); rows=CR.read_rows(src,pages); ed=CR.edition_info(rows); pdf=CR.LIB/ed['edition_path']
out=[]
for pg in pages:
    canvas,ver,pws,cells=CR.build_page(rows,pdf,pg,(W/'cellmaps' if plate!='brahms' else CM.ROOT_DEFAULT),None,ledger=True); canvas.finish()
    for a,H in HD.items():
        c=C[a]
        if c['pl']!=plate or c['p'][0]!=pg: continue
        for i,m in enumerate(H):
            s=c['side']; sp=c['sp']; q=m['pos']; d=(-q if s<0 else q-8)/2
            y=c['ey']+s*d*sp; r=[int(c['cx']-.95*sp),int(min(y,c['ey']+s*.2*sp)-.5*sp if s<0 else c['ey']+.2*sp),int(c['cx']+.95*sp),int(c['ey']-.2*sp if s<0 else y+.5*sp)]
            ink=canvas.ink[r[1]:r[3],r[0]:r[2]]; fam=canvas.fam_eff[r[1]:r[3],r[0]:r[2]]; n=int(ink.sum()); res={k:int((ink&((fam&b)!=0)).sum()) for k,b in CR.FINE_BIT.items()}
            out.append(dict(a=a,i=i,ink=n,none=int((ink&(fam==0)).sum()),**{'k_'+k:v for k,v in res.items() if v}))
    print(tag,pg,len(out),flush=True)
json.dump(out,open(S+'probeEI/ink.%s.json'%tag,'w'))
