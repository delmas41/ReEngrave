"""2.582 -- the pair list reused from 2.578 (trace.json + final.json): each refused box with its keeper(s), 2.578's class, box page px."""
import json, collections
SC = "/private/tmp/claude-501/s/939606582134/scratchpad/"
R = json.load(open(SC + "l2578/trace.json")); F = json.load(open(SC + "l2578/trace.json.final.json"))
B = {b["subj"]: b for b in R["boxes"]}
mgm = collections.defaultdict(list)
for b in R["boxes"]:
    if b["mg"]: mgm[b["mg"]].append(b)
out = []
for r in F:
    if r["reason"] == "kept_not_written": continue
    b = B[r["subj"]]
    if r["reason"] == "mark_group_dup":
        ks = [m for m in mgm[b["mg"]] if m["subj"] != b["subj"] and m["fate"] == "written"]
    else:
        ks = [B[b["dup_of"]]] if b.get("dup_of") in B else []
    out.append(dict(plate=r["plate"], page=r["page"], reason=r["reason"], label=r["label"], lost=r["lost"], subj=b["subj"], cls=b["cls"], box=b["box"], u=b["u"], pos=b["pos"],
                    key=b["key"], keepers=[dict(subj=k["subj"], cls=k["cls"], box=k["box"], pos=k["pos"], fate=k["fate"], written_as=k.get("written_as")) for k in ks]))
print(len(out), collections.Counter((o["plate"], o["reason"]) for o in out))
print(collections.Counter(len(o["keepers"]) for o in out))
json.dump(out, open("pairs.json", "w"), indent=0)
