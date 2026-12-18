import json, sys, collections
a = json.load(open(sys.argv[1])); b = json.load(open(sys.argv[2])); W = "arc: tie or slur unread"
bars = collections.defaultdict(lambda: {"new": False, "lost_arc": [], "where": None})
def k(i): return (i["page"], i["system"], i["staff"], i["cell"])
offm = {k(i): (W in (i.get("bar_marks") or [])) for i in a["items"]}
for i in b["items"]:
    bb = bars[k(i)]; bb["where"] = i["where"]
    if W in (i.get("bar_marks") or []) and not offm.get(k(i)): bb["new"] = True
    if i["kind"] in ("slur", "tie") and i["verdict"] != "right": bb["lost_arc"].append((i["kind"], i["verdict"], i["sub"]))
for kk, bb in sorted(bars.items()):
    if bb["new"]: print(kk, bb["where"], "LOST ARCS:" if bb["lost_arc"] else "no lost arc in bar", bb["lost_arc"][:3])
