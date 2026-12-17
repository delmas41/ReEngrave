# Run from the repo root: python3 benchmarks/.../micro/mkcase.py name=glyph/... ; writes real-pixel crops for tools/omr/tests/data/head_place_2593 (same format as round 1)
import sys, json, numpy as np
from table import *   # noqa -- the raster is INK=sauvola by default (the pipeline's own page binary)
import os; D=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','..','tools','omr','tests','data','head_place_2593'))+'/'
cases=json.load(open(D+'cases.json'))
for name,subj in [a.split('=') for a in sys.argv[1:]]:
    b=[x for x in test.heads if x['subj']==subj][0]
    I=ink(b['plate'],b['page']); sp=b['u']; pool=ALL[(b['plate'],b['page'],staff_of(b))]; col=column_of(b,pool)
    L=nominal_lines(b); xa=min(c['box'][0] for c in col); xb=max(c['box'][2] for c in col)
    x0=int(xa-5*sp); x1=int(xb+5*sp); y0=int(L[0]-6*sp); y1=int(L[4]+6*sp)
    crop=I[y0:y1,x0:x1]
    sh=lambda bx:[bx[0]-x0,bx[1]-y0,bx[2]-x0,bx[3]-y0]
    oth=[sh(o) for o in others_of(b,pool,col) if o[2]>x0 and o[0]<x1 and o[3]>y0 and o[1]<y1]
    np.savez_compressed(D+name+'.npz',ink=np.packbits(crop,axis=1),shape=np.array(crop.shape))
    cases[name]={'source':f"{b['plate']} p{b['page']} {subj} (crop x {x0}..{x1}, y {y0}..{y1} of the page raster)",
      'truth':[test.truth.get((c['plate'],c['subj']),(None,))[0] for c in col],'where':test.truth.get((b['plate'],subj),(None,None,'not judged'))[2],
      'heads':[{'subj':c['subj'],'cls':c['cls'],'box':sh(c['box'])} for c in col],'others':oth,'staff_lines':[float(v-y0) for v in L],'sp':sp}
    print(name, cases[name]['truth'], len(col), crop.shape)
json.dump(cases,open(D+'cases.json','w'),indent=1)
