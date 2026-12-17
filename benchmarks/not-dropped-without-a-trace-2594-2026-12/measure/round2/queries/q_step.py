import json, os
from tools.omr.staged.record import Q
PAGES = [int(x) for x in os.environ["PAGES"].split(",")]
for v in rec.verdicts_of(Q.PAGE_ARC_BINDING):
    if rec.verdict(Q.PAGE_ARC_BINDING, v["subject"]) is not v: continue
    if int(v["subject"].split("/")[1]) not in PAGES: continue
    for r in (v.get("detail") or {}).get("runs") or ():
        if r.get("status") == "abstained" and str(r.get("why")).startswith("step_conflict"):
            hs = [(r.get(s) or {}).get("head") for s in ("left", "right")]
            info = []
            for h in hs:
                pv = rec.verdict("pitch", h); pos = [o.get("value") for o in rec.observations if o["subject"] == h and o["quantity"] == "notehead_staff_position"]
                info.append((h, pv and pv["value"], pv and pv["reason"], [round(float(x), 2) for x in pos if x is not None]))
            print(r.get("row"), r.get("why"), "wit", r.get("witnesses"), info, {k: r.get(k) for k in ("relation", "contested_end", "local_positions")})
