import json, sys, collections
sys.path.insert(0, "."); import count3 as C
SC = "/private/tmp/claude-501/s/939606582134/scratchpad/"
P = json.load(open("pairs.json")); R = json.load(open(SC + "l2578/trace.json"))
T = collections.defaultdict(list)
for n in R["truth"]: T[(n["plate"], n["page"], tuple(n["key"][:2]))].append(n)
rows = []
for i, p in enumerate(P):
    k = p["keepers"][0]; u = p["u"]
    res = C.count(p["plate"], p["page"], p["key"], [p["box"], k["box"]], u)
    # his truth: notes of this staff in the window
    x0 = min(p["box"][0], k["box"][0]); x1 = max(p["box"][2], k["box"][2])
    tn = [n for n in T[(p["plate"], p["page"], tuple(p["key"][:2]))] if abs(n["cell"] - p["key"][2]) <= 1 and x0 - 0.6 * u <= n["x"] <= x1 + 0.6 * u
          and (min(p["box"][1], k["box"][1]) - 0.3 * u) <= n["y"] <= (max(p["box"][3], k["box"][3]) + 0.3 * u)]
    rows.append(dict(i=i, plate=p["plate"], reason=p["reason"][:8], label=p["label"], lost=p["lost"], k=res.get("k"), heads=res.get("heads"),
                     truth=sorted({(n["pos"], n["pitch"], n["verdict"]) for n in tn}), occ=res.get("occ")))
for r in rows:
    print(r["i"], r["plate"][:3], r["reason"], r["label"][:14], "INK k=", r["k"], [h["pos"] for h in r["heads"] or []], "| truth", [(t[1], t[2][:3]) for t in r["truth"]], r["lost"] or "")
json.dump(rows, open("micro.json", "w"), indent=0, default=str)
