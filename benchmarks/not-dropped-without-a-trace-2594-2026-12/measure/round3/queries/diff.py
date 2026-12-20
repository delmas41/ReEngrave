"""diff.py A_TEMPLATE B_TEMPLATE : templates with {pl} {pg}; prints every item whose (verdict, seen, got) moved, and newly marked bars"""
import json, sys
for pl, pg in (("litolff", 2), ("litolff", 3), ("brahms", 1)):
    a = json.load(open(sys.argv[1].format(pl=pl, pg=pg)))["items"]; b = json.load(open(sys.argv[2].format(pl=pl, pg=pg)))["items"]
    k = lambda i: (i["kind"], i["system"], i["staff"], i["cell"], i["sub"])
    A = {k(i): i for i in a}; B = {k(i): i for i in b}
    n = 0
    for x in sorted(set(A) | set(B), key=str):
        p, q = A.get(x), B.get(x)
        sa = (p["verdict"], p.get("seen"), p.get("got")) if p else None; sb = (q["verdict"], q.get("seen"), q.get("got")) if q else None
        if sa != sb:
            n += 1; print(" ", pl, pg, (p or q)["where"], x[0], x[4], sa, "->", sb)
    ma = {(i["system"], i["staff"], i["cell"]) for i in a if i.get("bar_marked")}; mb = {(i["system"], i["staff"], i["cell"]) for i in b if i.get("bar_marked")}
    print(pl, pg, "moved", n, "bars newly marked", len(mb - ma), "unmarked", len(ma - mb))
