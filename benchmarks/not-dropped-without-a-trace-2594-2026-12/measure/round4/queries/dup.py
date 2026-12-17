import json, sys, math, collections
S="/private/tmp/claude-501/s/939606582134/scratchpad/l2594"
for pl, pages in (("litolff",("page/2","page/3")),("brahms",("page/1",))):
    R=json.load(open(S+"/r3/stem/%s.stem.readj.record.json"%pl)); R=R.get("record",R)
    rows={o["id"]:o for o in R["observations"] if o["quantity"]=="page_arc"}
    last={}
    for v in R["verdicts"]:
        if v["quantity"]=="page_arc_binding" and v["subject"] in pages:
            for r in v["detail"]["runs"]: last[(v["subject"],r.get("row"))]=r
    runs=list(last.values())
    pts={}
    for r in runs:
        o=rows.get(r.get("row"))
        if o: pts[r["row"]]=(o["subject"], [tuple(p) for p in (o.get("detail") or {}).get("points") or ()], (o.get("detail") or {}).get("space_page_px") or 20)
    def share(a,b):
        pa,pb=pts[a][1],pts[b][1]; sp=pts[a][2]
        if not pa or not pb: return 0
        n=sum(1 for p in pa if min(math.hypot(p[0]-q[0],p[1]-q[1]) for q in pb)<=0.35*sp)
        return n/len(pa)
    W=[r for r in runs if r.get("status")=="written" and r["row"] in pts]
    A=[r for r in runs if r.get("status")!="written" and r["row"] in pts]
    c=collections.Counter(); ex=[]
    # written twice: two written runs naming the same two notes
    by=collections.defaultdict(list)
    for r in W: by[frozenset((r.get("start"),r.get("stop")))].append(r)
    for k,v in by.items():
        if len(v)>1:
            ov=share(v[0]["row"],v[1]["row"])
            c["written twice, same two notes, ink overlap %s"%("yes" if ov>0.5 else "no")]+=1; ex.append(("same-notes", [x["row"] for x in v], round(ov,2), v[0].get("kind"), v[1].get("kind")))
    for a in A:
        best=max(((share(a["row"],w["row"]),w) for w in W if pts[w["row"]][0]==pts[a["row"]][0]), key=lambda t:t[0], default=(0,None))
        if best[0]>0.5:
            c["abstained run on a written run's ink (%s)"%a.get("why")]+=1; ex.append(("beside",a["row"],best[1]["row"],round(best[0],2),a.get("why")))
    print(pl, dict(c))
    for e in ex[:12]: print("   ",e)
