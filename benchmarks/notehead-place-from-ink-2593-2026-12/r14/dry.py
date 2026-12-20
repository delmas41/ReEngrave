import sys, json, collections
import numpy as np
sys.path.insert(0,".")
from tools.omr.staged.record_io import load_record
from tools.omr.staged import head_place_ink as H
exec(open("/private/tmp/claude-501/s/939606582134/scratchpad/r14/hole.py").read().split("out=collections.Counter()")[0])
mains={}; staffsp={}
for plate in ("litolff","brahms"):
    r=load_record(S+"r13read/out/work/%s.on.gathered.record.json"%plate); r=r.get("record",r)
    for o in r["observations"]:
        if o["quantity"]=="notehead_staff_position": mains[(plate,o["subject"])]=float(o["value"])
        if o["quantity"]=="staff_lines": staffsp[(plate,o["subject"])]=(o["value"][4]-o["value"][0])/4.0
res=collections.Counter(); ch=[]
for x in rows:
    b,cls=boxes[(x["plate"],x["s"])]
    if cls.startswith(("noteheadHalf","noteheadWhole")): continue
    p=int(x["s"].split("/")[1]); k=(x["plate"],p)
    if k not in R: R[k]=np.load(S+"rasters/%s_%d_pipe.npy"%k)
    I=R[k]
    if not has_hole(I,b): continue
    st="staff/"+"/".join(x["s"].split("/")[1:4]); sp=staffsp[(x["plate"],st)]
    cy=(b[1]+b[3])/2; top=cy-mains[(x["plate"],x["s"])]*sp/2
    L0=[top+i*sp for i in range(5)]
    L=H.local_lines(I,L0,sp,(b[0]+b[2])/2)
    out={}
    for hol in (False,True):
        try: rr=H.head_place(I,b[0],b[2],[(b[1],b[3])],L,sp,hollow=hol)
        except Exception as e: rr={"place":None,"why":str(e)}
        out[hol]=(rr.get("place") or [None])[0], rr.get("candidates"), rr.get("why")
    rep=out[False][0]==x["ink_step"]
    new=out[True][0]
    res[("reproduces" if rep else "not reproduced")]+=1
    if rep:
        if new==x["ink_step"]: res["hollow: same step"]+=1
        elif new is None: res["hollow: no single step (%s)"%out[True][2]]+=1; ch.append((x["s"],x["ink"],x["box"],x["ink_step"],x["box_step"],"->",None,out[True][1]))
        else:
            res["hollow: moves"]+=1; ch.append((x["s"],x["ink"],x["box"],x["ink_step"],x["box_step"],"->",new))
print(dict(res))
for c in ch: print(c)
