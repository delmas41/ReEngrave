import json, sys
d = "/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/lane-2.378-slices-20261203/%s/p%s/" % (sys.argv[1], sys.argv[2])
rows = {}
for k in ("observations", "abstentions"):
    for l in open(d + k + ".jsonl"):
        r = json.loads(l)
        rows[r["id"]] = r
for i in sys.argv[3:]:
    r = rows.get(i)
    if r:
        print(i, {k: str(r.get(k))[:300] for k in ("subject", "quantity", "reader", "value", "detail", "basis")})
    else:
        print(i, "MISSING")
