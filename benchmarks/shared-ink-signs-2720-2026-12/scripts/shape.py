import sys,os,pickle,time
sys.path.insert(0,'/private/tmp/claude-501/s/939606582134/scratchpad/l2720'); sys.path.insert(0,os.getcwd())
import geo,numpy as np
from tools.omr.staged import ink_shape_layer as I
def run(x):
    t=time.time(); K=geo.load(x); ink,no,sp,th=geo.masks(x)
    bx=[(o['subject'],o['value'][0],[float(v) for v in o['detail']['bbox_page_px']]) for o in K['glyph_box'] if (o['detail'] or {}).get('bbox_page_px')]
    bx.sort(); pg=I.PageInk(ink,ink&~no,sp); tc=I.build_type_case(pg,bx); r=I.read_page(pg,bx,tc)
    out={}
    for i,m in enumerate(r.marks):
        k=I.kind_of(m.cls)
        if k.family=='head' or 'ccidental' in m.cls or m.cls.startswith('key'):
            out[m.subject]=dict(cls=m.cls,box=bx[i][2],verdict=m.verdict,centre=m.centre,reason=getattr(m,'reason',None),kind=m.kind,m={f:getattr(m,f) for f in m.__dataclass_fields__ if f not in('ink','mask','fit') and not hasattr(getattr(m,f),'shape')})
    pickle.dump(dict(sp=sp,tc={k:[p.n for p in v] for k,v in tc.items()},marks=out),open(geo.L+f'shape.{x}.pkl','wb')); print(x,round(time.time()-t),len(out),{k:v for k,v in {k:[p.n for p in q] for k,q in tc.items()}.items() if k in('flat','sharp','natural') or 'head' in k},flush=True)
if __name__=='__main__':
    from multiprocessing import Pool
    with Pool(3) as p: p.map(run,sys.argv[1:],chunksize=1)
