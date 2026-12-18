import sys, json, collections
import numpy as np
from scipy import ndimage as nd
sys.path.insert(0,".")
from tools.omr.staged.record_io import load_record
S="/private/tmp/claude-501/s/939606582134/scratchpad/"
rows=json.load(open(S+"r14/count1.json"))
boxes={}
for plate in ("litolff","brahms"):
    r=load_record(S+"r13read/out/work/%s.on.gathered.record.json"%plate); r=r.get("record",r)
    for o in r["observations"]:
        if o["quantity"]=="glyph_box" and str(o["value"][0]).startswith("notehead"):
            boxes[(plate,o["subject"])]=((o.get("detail") or {}).get("bbox_page_px"),o["value"][0])
R={}
def has_hole(I,b):
    x0,y0,x1,y1=[int(round(v)) for v in b]
    w=I[y0-2:y1+3,x0-2:x1+3]
    lab,n=nd.label(~w)
    border=set(np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]])))
    holes=[i for i in range(1,n+1) if i not in border and (lab==i).sum()>=6]
    return bool(holes)
out=collections.Counter(); ex=[]
for x in rows:
    b,cls=boxes[(x["plate"],x["s"])]
    if cls.startswith(("noteheadHalf","noteheadWhole")): continue
    p=int(x["s"].split("/")[1]); k=(x["plate"],p)
    if k not in R: R[k]=np.load(S+"rasters/%s_%d_pipe.npy"%k)
    h=has_hole(R[k],b)
    out[(x["plate"],"hole" if h else "solid",x["ink"],x["box"])]+=1
    if h and x["ink"]!=x["box"]: ex.append((x["s"],x["ink"],x["box"],x["ink_step"],x["box_step"]))
for plate in ("litolff","brahms"):
    for kind in ("hole","solid"):
        c={k[2:]:v for k,v in out.items() if k[0]==plate and k[1]==kind}
        print(plate,kind,"n",sum(c.values()),"ink R/W",sum(v for k,v in c.items() if k[0]=="right"),sum(v for k,v in c.items() if k[0]=="wrong"),
              "box R/W",sum(v for k,v in c.items() if k[1]=="right"),sum(v for k,v in c.items() if k[1]=="wrong"),
              "inkW&boxR",c.get(("wrong","right"),0),"inkR&boxW",c.get(("right","wrong"),0))
for e in ex: print(e)
