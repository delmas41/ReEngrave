import json
W = "out/lane-report/2383-r5/A/work/"
d = json.load(open(W + "litolff.on.gathered.record.json"))
obs = d["record"]["observations"]
print(len(obs))
cell = "glyph/4/1/1/8"
for o in obs:
    s = o["subject"]
    if s.startswith(cell + "/") or s == cell:
        q = o["quantity"]
        if q == "glyph_box":
            continue
        print(o["id"], s, q, o.get("reader"), json.dumps(o["value"])[:300], json.dumps(o.get("detail"))[:1200])
