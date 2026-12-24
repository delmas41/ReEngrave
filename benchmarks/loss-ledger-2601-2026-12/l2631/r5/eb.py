import json, sys, collections, numpy as np
for PL in ("fs","bra"):
    X=[x for x in json.load(open(f"edge.{PL}.D.json")) if x["end"]=="in"]
    for x in X:
        ra=min(x["u"],x["dd"])/max(1,max(x["u"],x["dd"]))
        if x["ys"] is None or x["kw"] is None: c="nostub"
        else:
            dw=abs(x["ys"]-x["kw"]); de=min(abs(x["ys"]-x["top"]),abs(x["ys"]-x["bot"])); c="mid" if dw<de else ("edge" if de<dw else "tie")
        bad=(c=="mid" and x["lab"]!="through") or (c!="mid" and x["lab"]=="through")
        if 0.05<ra<0.6 or bad:
            print("%-4s p%d %-20s %-6s %-3s %-7s ratio %.2f C=%-6s top %d ys %s kw %s bot %d u%d d%d  finder %s %s"%(PL,x["page"],x["where"],x["kind"],x["his"],x["lab"],ra,c,x["top"],x["ys"],x["kw"],x["bot"],x["u"],x["dd"],x["finder"],x["agree"]))
