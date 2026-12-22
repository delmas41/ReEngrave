import json,sys
from collections import Counter
r=json.load(open(sys.argv[1]))["record"]
v=[v for v in r["verdicts"] if v["quantity"]=="page_arc_binding"][0]
c=Counter()
for e in v["detail"]["runs"]:
    t=e.get("open_end_tried")
    if t:
        c[json.dumps(t.get("refused"),sort_keys=True)[:80]]+=1
    if e.get("open_end"):
        sides={s:{k:(e.get(s) or {}).get(k) for k in ("head","open_end","open_end_gap_spaces","open_end_other","open_end_gap_to_next_spaces")} for s in e["open_end"]}
        print(e["ordinal"],e["home"],e["kind"],e["start"],e["stop"],"guess" if e.get("open_end_guessed") else "", json.dumps(sides))
for k,n in c.most_common(): print("  tried",n,k)
