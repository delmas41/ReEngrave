import json, sys
P = {int(x) for x in sys.argv[1].split(",")}
R = json.load(open("/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/mozart40-barenreiter-mvt1-whole-20261214-third.record.json"))
rec = R["record"]
def keep(s):
    p = s.split("/")
    if p[0] == "document" or len(p) < 2: return True
    try: return int(p[1]) in P
    except ValueError: return True
rec["observations"] = [o for o in rec["observations"] if keep(o["subject"])]
rec["abstentions"] = [a for a in (rec.get("abstentions") or []) if keep(a.get("subject", "document"))]
rec["verdicts"] = []
json.dump({"record": rec, "summary": {}}, open(sys.argv[2], "w"), default=str)
print(len(rec["observations"]))
