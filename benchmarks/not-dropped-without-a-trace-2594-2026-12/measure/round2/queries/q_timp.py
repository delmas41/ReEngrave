import json
from tools.omr.staged.record import Q
from tools.omr.staged import not_dropped as N
for v in rec.verdicts_of(Q.PAGE_ARC_BINDING):
    if rec.verdict(Q.PAGE_ARC_BINDING, v["subject"]) is not v: continue
    for r in (v.get("detail") or {}).get("runs") or ():
        s = json.dumps(r, default=str)
        if "glyph/1/0/8/" in s:
            print(json.dumps({k: r.get(k) for k in ("status","why","witnesses","left","right","edge","edge_head","kind_unread","start","stop","row","unbound")}, default=str)[:1500]); print()
for sub in ("glyph/1/0/8/1/1","glyph/1/0/8/1/0","glyph/1/0/8/4/1"):
    print(sub, [(o["quantity"], o.get("value")) for o in rec.observations if o["subject"]==sub][:10])
    print("  verd", [(x["quantity"], x["outcome"], str(x.get("value"))[:40], x.get("reason")) for x in rec.verdicts if x["subject"]==sub])
