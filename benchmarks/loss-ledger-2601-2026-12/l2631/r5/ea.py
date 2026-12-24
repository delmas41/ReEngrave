import json, sys, collections, numpy as np
for PL in ("fs","bra"):
    X=[x for x in json.load(open(f"edge.{PL}.D.json")) if x["end"]=="in" and x["lab"] in ("through","beyond","inside")]
    print("==",PL,len(X))
    for kind in ("black","hollow"):
        for lab in ("through","beyond","inside"):
            S=[x for x in X if x["kind"]==kind and x["lab"]==lab]
            if not S: continue
            # A ratio
            ra=[min(x["u"],x["dd"])/max(1,max(x["u"],x["dd"])) for x in S]
            # B stubs: where between top and bottom (0 top, 1 bottom) and where kw
            nos=sum(1 for x in S if x["ys"] is None)
            pos=[(x["ys"]-x["top"])/max(1,(x["bot"]-x["top"])) for x in S if x["ys"] is not None]
            # C: stub nearer widest row than nearer edge
            C=collections.Counter()
            for x in S:
                if x["ys"] is None or x["kw"] is None: C["nostub/nokw"]+=1; continue
                dw=abs(x["ys"]-x["kw"]); de=min(abs(x["ys"]-x["top"]),abs(x["ys"]-x["bot"]))
                C["mid" if dw<de else ("edge" if de<dw else "tie")]+=1
            # D adjacency widths: both sides' adjacent row at least as wide as that side's max (minus lt)
            D=collections.Counter()
            for x in S:
                a=(x["wua"]>=x["wum"]-x["lt"]) and x["u"]>0; b=(x["wda"]>=x["wdm"]-x["lt"]) and x["dd"]>0
                D[("U" if a else "u")+("D" if b else "d")]+=1
            print(" %-6s %-8s n=%4d ratio p5/50/95 %s nostub %d pos p5/50/95 %s C %s D %s"%(kind,lab,len(S),np.round(np.percentile(ra,[5,50,95]),2),nos,np.round(np.percentile(pos,[5,50,95]),2) if pos else None,dict(C),dict(D)))
