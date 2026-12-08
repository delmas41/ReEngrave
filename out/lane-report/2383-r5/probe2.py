import json
G = "glyph/4/1/1/8/1"
W = "out/lane-report/2383-r5/A/work/"
d = json.load(open(W + "litolff.on.mini-record.json"))
obs = {o["id"]: o for o in d["observations"]}
for i in ("obs:019139", "obs:019144", "obs:036579", "obs:019136", "obs:019142", "obs:019146"):
    print(i, json.dumps(obs.get(i))[:1500]); print()
cell = "glyph/4/1/1/8"
print("--- all obs on cell/descendants (not page_ink):")
for o in d["observations"]:
    s = o["subject"]
    if (s == cell or s.startswith(cell + "/")) and o["quantity"] not in ("glyph_box",):
        print(o["id"], s, o["quantity"], json.dumps(o["value"])[:150], json.dumps(o.get("detail"))[:400])
print("--- boxes in cell:")
for o in d["observations"]:
    if o["subject"].startswith(cell + "/") and o["quantity"] == "glyph_box":
        print(o["id"], o["subject"], o["value"][0], o["detail"].get("bbox_page_px"))
