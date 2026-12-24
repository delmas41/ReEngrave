import json, collections
res=json.load(open("e2.json"))
for PL,X in res.items():
    c=collections.Counter(); bad=[]
    for x in X:
        if not x["stub2"]: c[(x["lab"],"hidden")]+=1; continue
        p=x["pos"]; h=x["h"]; lt=x["lt"]
        call="through" if 0.25<p<0.75 else ("top" if p<=0.25 else "bottom")
        # distance from the nearest boundary, in rows, against a line's thickness
        db=min(abs(p-0.25),abs(p-0.75))*h
        unsure = db < lt/2.0
        exp={"through":"through","beyond":"top","inside":"bottom"}.get(x["lab"])
        ok = exp==call
        c[(x["lab"],call,"unsure" if unsure else "")]+=1
        if (not ok and x["lab"]!="other") or unsure: bad.append((x,call,round(db/lt,2)))
    print("==",PL); [print("  ",k,v) for k,v in sorted(c.items())]
    for x,call,db in bad: print("   %s p%d %-20s %-6s his %-4s n%d it%d band%d lab %-7s pos %.2f -> %-7s (%.2f lt from the quarter)  finder %s %s"%("UNSURE" if db<0.5 else "WRONG ",x["page"],x["where"],x["kind"],x["his"],x["n"],x["it"],x["bi"],x["lab"],x["pos"],call,db,x["finder"],x["agree"]))
