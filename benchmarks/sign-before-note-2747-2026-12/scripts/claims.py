import json,sys,pickle,pathlib,collections,numpy as np
from tools.omr.staged import claim_readout as CR
rec=sys.argv[1]; pages=[int(a) for a in sys.argv[2].split(',')]; cases=json.load(open('windows.json'))
rep=CR.run_ink(rec,pages,keep_canvas=True,log=lambda *a:None, cm_root=pathlib.Path('../probeEF/cellmaps') if sys.argv[3].startswith('lit') else None)
out=[]
for c in cases:
    if c['page'] not in pages or c['rec']!=sys.argv[3]: continue
    cv=rep['canvases'][c['page']]
    x0,y0,x1,y1=[int(v) for v in c['win']]
    ink=cv.ink[y0:y1,x0:x1]&~cv.staff[y0:y1,x0:x1]
    m=(cv.fam|cv.pfam|cv.afam)[y0:y1,x0:x1][ink]
    n=int(ink.sum()); d=collections.Counter()
    for k,b in CR.FINE_BIT.items():
        s=int((m&b).astype(bool).sum())
        if s: d[k]=round(s/max(n,1),2)
    d['none']=round(float((m==0).sum())/max(n,1),2)
    out.append(dict(id=c['id'],n=n,kinds=dict(d)))
    print(c['id'],c['where'],n,dict(d))
