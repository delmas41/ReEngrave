import json, glob, collections
S = "/private/tmp/claude-501/-Users-seanjohnson-Desktop-ReEngrave--claude-worktrees-reengrave-manager-20261124-12f953/35f75218-68a4-4d67-aae9-7c7cdda49059/scratchpad/trace/"
tot = collections.defaultdict(lambda: collections.Counter())
lostdetail = []
for f in sorted(glob.glob(S + "probes/*_*.json")):
    if ".np." in f:
        continue
    d = json.load(open(f))
    for n, p in d["probes"].items():
        t = tot[n]
        t["pages"] += 1; t["gained"] += p["gained"]; t["lost"] += p["lost"]; t["changed"] += p["changed_value_or_pitch"]
        j = p.get("judged") or {}
        t["judged_worse"] += j.get("worse", 0) if isinstance(j.get("worse"), int) else 0
        t["judged_err"] += 1 if "error" in j else 0
        tl = [x for x in p["tiles"] if x["sheet"].startswith("dropped") and x["written"] and not x["was_written"]]
        t["tiles_fixed"] += len(tl); t["tiles_value_ok"] += sum(1 for x in tl if x["matches_sean"])
        t["tiles_value_bad"] += sum(1 for x in tl if x["matches_sean"] is False)
        if p["lost"]:
            lostdetail.append((d["plate"], d["page"], n, p["lost"]))
for n, t in tot.items():
    print(n, dict(t))
print("lost cases", lostdetail)
