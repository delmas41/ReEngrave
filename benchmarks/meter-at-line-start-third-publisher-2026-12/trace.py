import sys, json, collections
sys.path.insert(0,".")
from tools.omr.staged.record_io import load_record
D = load_record(sys.argv[1]); R=D["record"]
sysfilter = sys.argv[2] if len(sys.argv)>2 else None
Q=("meter_template","meter_ocr","meter_glyph","meter_template_at_bar","claimed_area")
rows=collections.defaultdict(list)
for kind,lst in (("obs",R["observations"]),("abs",R["abstentions"])):
    for o in lst:
        q=o["quantity"]
        if q not in Q: continue
        if q=="claimed_area" and (o.get("detail") or {}).get("owner")!="meter": continue
        p=o["subject"].split("/")
        if p[0]!="staff": continue
        k=(int(p[1]),int(p[2]))
        if sysfilter and f"{k[0]}/{k[1]}"!=sysfilter: continue
        rows[k].append((int(p[3]),kind,o))
for k in sorted(rows):
    print("=== system",k)
    for st,kind,o in sorted(rows[k],key=lambda t:(t[0],t[2]["quantity"])):
        d=dict(o.get("detail") or {})
        for x in ("boxes_inside","witnesses","pieces","trace"): d.pop(x,None)
        s=json.dumps(d)[:300]
        print(st,kind,o["quantity"],o.get("value") if kind=="obs" else o.get("reason"),o.get("frame"),round(o.get("score") or 0,3),s)
