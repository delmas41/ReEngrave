import json, collections, os
from tools.omr.staged.record import Q
PAGES = [int(x) for x in os.environ["PAGES"].split(",")]
c = collections.Counter(); ex = {}
rows = []
for v in rec.verdicts_of(Q.PAGE_ARC_BINDING):
    if rec.verdict(Q.PAGE_ARC_BINDING, v["subject"]) is not v: continue
    pg = int(v["subject"].split("/")[1])
    if pg not in PAGES: continue
    for r in (v.get("detail") or {}).get("runs") or ():
        if r.get("status") != "abstained": continue
        ends = []
        for s in ("left", "right"):
            e = r.get(s) or {}
            ends.append("head" if e.get("head") else "edge" if e.get("edge") else str(e.get("unbound")))
        key = (pg, str(r.get("why")), "witnessed" if r.get("witnesses") else "unwitnessed", "kind_unread" if r.get("kind_unread") else "-", tuple(sorted(ends)))
        c[key] += 1
        rows.append(dict(page=pg, why=r.get("why"), wit=r.get("witnesses"), ends=ends, row=r.get("row"), home=r.get("home"), left=r.get("left"), right=r.get("right"), edge=r.get("edge"), edge_head=r.get("edge_head"), kind_unread=r.get("kind_unread")))
for k, n in sorted(c.items()): print(n, k)
json.dump(rows, open(os.environ["OUTJ"], "w"), default=str)
