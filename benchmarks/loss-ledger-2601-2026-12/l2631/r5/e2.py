"""stub row against our head's own rows (top, middle, bottom from its solid core), on his right heads"""
import json, sys, collections, numpy as np
L = "/private/tmp/claude-501/s/939606582134/scratchpad/l2631"
sys.argv=[sys.argv[0],"fs"]; sys.path.insert(0,L+"/r5")
res={}
for PL in ("fs","bra"):
    sys.argv=[sys.argv[0],PL]
    import importlib, hisclef, sc5
    importlib.reload(hisclef); importlib.reload(sc5)
    X=[]
    for r in sc5.load(f"{L}/r5/run.{PL}.D.json"):
        if r["lab"]!="right" or "_d" not in r["f"] or not r["f"]["_d"].get("hs"): continue
        d=r["f"]["_d"]; hs=d["hs"]; km=d["k_mid"]
        it=[i for i,h in enumerate(hs) if h[0]<=km<=h[1]]
        it=it[0] if it else min(range(len(hs)),key=lambda i:min(abs(km-hs[i][0]),abs(km-hs[i][1])))
        T,Bt=hs[it]; lt=d["lt"]; qh=sc5.qh(r)
        for bi,wb in enumerate(d["bands"]):
            if bi<1: continue
            s2=[k for k in range(wb[0],wb[1]+1) if d["kl"][k]=="s" and d["kr"][k]=="s"]
            s1=[k for k in range(wb[0],wb[1]+1) if (d["kl"][k]=="s")!=(d["kr"][k]=="s")]
            mid=(d["raw"][bi][0]+d["raw"][bi][1])/2.0
            ys=float(np.mean(s2)) if s2 else None
            yy=ys if ys is not None else mid
            if not (T-lt-1<=yy<=Bt+lt+1): continue
            ql=2*(bi-1); lab="through" if qh==ql else ("beyond" if qh==ql+1 else ("inside" if qh==ql-1 else "other"))
            X.append(dict(PL=PL,page=r["page"],where=r["where"],his=r["his"],kind=r["kind"],bi=bi,lab=lab,T=T,B=Bt,ys=ys,mid=mid,
                          pos=(yy-T)/max(1,Bt-T),stub2=bool(s2),stub1=bool(s1),lt=lt,h=Bt-T,agree=sc5.v(r["f"],r),
                          finder=r["f"].get("q") if r["f"].get("ok") else r["f"].get("why"),qh=qh,n=len(hs),it=it))
    res[PL]=X
    print("==",PL,len(X))
    for kind in ("black","hollow"):
        for lab in ("through","beyond","inside","other"):
            S=[x for x in X if x["kind"]==kind and x["lab"]==lab]
            if not S: continue
            p2=sorted(x["pos"] for x in S if x["stub2"])
            print("  %-6s %-8s n=%4d both-sides stubs %4d pos min %.2f p2 %.2f p50 %.2f p98 %.2f max %.2f | no both-stub %d"%(kind,lab,len(S),len(p2),*(np.percentile(p2,[0,2,50,98,100]) if p2 else [0]*5),len(S)-len(p2)))
json.dump(res,open(f"{L}/r5/e2.json","w"))
