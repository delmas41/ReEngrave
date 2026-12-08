import json
G = "glyph/4/1/1/8/1"
W = "out/lane-report/2383-r5/A/work/"
d = json.load(open(W + "litolff.on.mini-record.json"))
v = [r for r in d["verdicts"] if r["id"] == "vrd:072586"][0]
c = v.pop("considered")
print(json.dumps(v, indent=1)[:3000])
obs = {o["id"]: o for o in d["observations"]}
print("obs on glyph:", [(o["id"], o["quantity"]) for o in d["observations"] if o["subject"] == G])
for i in c:
    o = obs.get(i)
    if o and o["quantity"] != "page_ink" and ("rest" in json.dumps(o).lower() or o["quantity"] in ("glyph_strokes", "claimed_area")):
        print(json.dumps(o)[:900])
vv = {r["id"]: r for r in d["verdicts"]}
for i in c:
    if i in vv:
        r = dict(vv[i]); r.pop("considered", None); print("VRD", json.dumps(r)[:600])
off = json.load(open(W + "litolff.off.mini-record.json"))
for r in off["verdicts"]:
    if r["subject"] == G and r["quantity"] == "notehead_is_not_a_notehead":
        r.pop("considered"); print("OFF", r)
