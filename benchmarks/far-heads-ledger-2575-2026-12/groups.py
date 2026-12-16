"""ROADMAP 2.575: the groups (step 2), from OUT/far_table.json -> groups.txt"""
from common import *
T = json.load(open(OUT / "far_table.json"))
rules = json.load(open(OUT / "rules.json"))
out = []
def P(*a):
    s = " ".join(str(x) for x in a); out.append(s); print(s)
for plate in PLATES:
    R = [r for r in T if r["plate"] == plate]
    P("==", plate, "far notes by his truth:", len(R))
    W = [r for r in R if r["written"]]
    P("WRITTEN heads found at his row:", len(W))
    c = collections.Counter()
    for r in W:
        b = r["bt"]; rd = (r.get("rec") or {}).get("reader")
        bp = "boxed==printed" if r["boxed"] == r["printed"] else ("boxed<printed" if r["boxed"] < r["printed"] else "boxed>printed")
        c[(b["verdict"], rd, bp)] += 1
    for k, v in sorted(c.items(), key=lambda kv: -kv[1]): P("  ", v, k)
    P(" written, reader abstained (far_head_ledger_unread):", [(r["staff_name"], r["bar"], r["pitch"], r["written"]["pitch_n"], r["bt"]["verdict"], "printed", r["printed"], "boxed", r["boxed"], (r["rec"] or {}).get("reader_why", "")[:40]) for r in W if (r.get("rec") or {}).get("reader") != "read"])
    P(" written, reader read, WRONG:", sum(1 for r in W if r["bt"]["verdict"] == "wrong" and (r.get("rec") or {}).get("reader") == "read"))
    N = [r for r in R if not r["written"]]
    P("NOT WRITTEN at his row:", len(N))
    cc = collections.Counter()
    for r in N:
        bn = r.get("boxes_near") or []
        if r.get("where") != "estimated":
            cc["no column to look at (head not located: chord mate unwritten too)"] += 1
        elif not bn:
            cc["no detector head box at the place"] += 1
        else:
            kept = [x for x in bn if x["cls"].startswith("notehead") and not x["notnote"] or (x["notnote"] == "notehead")]
            rs = sorted(set(str(x["notnote"]) for x in bn if x["cls"].startswith("notehead")))
            cc["box there: " + ",".join(rs) if rs else "rest box there"] += 1
    for k, v in sorted(cc.items(), key=lambda kv: -kv[1]): P("  ", v, k)
open(pathlib.Path(__file__).parent / "groups.txt", "w").write("\n".join(out) + "\n")
