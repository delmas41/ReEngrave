"""hidden -> marked between two bar_truth score JSONs (same pages), by kind; plus red-bar/unread counts."""
import json, sys, collections
a = json.load(open(sys.argv[1])); b = json.load(open(sys.argv[2]))
def key(i): return (i["kind"], i["page"], i["system"], i["staff"], i["cell"], i["sub"])
A = {key(i): i for i in a["items"]}; B = {key(i): i for i in b["items"]}
mv = collections.Counter(); tot = collections.Counter()
for k, i in A.items():
    j = B.get(k)
    if j is None: continue
    s0 = (i["verdict"], i.get("seen")); s1 = (j["verdict"], j.get("seen"))
    if i["verdict"] != "right": tot[("OFF", i["verdict"], i.get("seen"))] += 1
    if j["verdict"] != "right": tot[("ON", j["verdict"], j.get("seen"))] += 1
    if s0 != s1: mv[(i["kind"], "%s/%s -> %s/%s" % (s0 + s1))] += 1
for k, n in sorted(mv.items()): print("  moved", n, k)
for k, n in sorted(tot.items()): print("  ", k, n)
