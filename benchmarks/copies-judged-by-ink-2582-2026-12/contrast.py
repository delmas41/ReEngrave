"""2.582 -- the head counter on his judged marks written RIGHT: stacked pairs on one stem (a third to a fifth, same onset, both right)
must count 2; lone heads written right must count 1.  python3 contrast.py MODULE"""
import json, sys, collections, importlib, random
C = importlib.import_module(sys.argv[1])
SC = "/private/tmp/claude-501/s/939606582134/scratchpad/"
R = json.load(open(SC + "l2578/trace.json")); B = {b["subj"]: b for b in R["boxes"]}
T = collections.defaultdict(list)
for n in R["truth"]: T[(n["plate"], n["page"], tuple(n["key"]), n["t"])].append(n)
pairs, singles = [], []
for k, ns in T.items():
    for a in ns:
        for b in ns:
            if a is b or a["pos"] >= b["pos"]: continue
            if a["verdict"] != "right" or b["verdict"] != "right": continue
            if 2 <= b["pos"] - a["pos"] <= 4 and abs(a["x"] - b["x"]) < 0.6 * a["u"]:
                ba = [B[s] for s in a["boxes"] if s in B and B[s]["fate"] == "written"]; bb = [B[s] for s in b["boxes"] if s in B and B[s]["fate"] == "written"]
                if len(ba) == 1 and len(bb) == 1 and ba[0]["subj"] != bb[0]["subj"]: pairs.append((a, b, ba[0], bb[0]))
    for a in ns:
        if a["verdict"] != "right": continue
        if any(o is not a and abs(o["pos"] - a["pos"]) <= 5 for o in ns): continue
        ba = [B[s] for s in a["boxes"] if s in B and B[s]["fate"] == "written"]
        if len(ba) == 1: singles.append((a, ba[0]))
random.seed(2582); singles = random.sample(singles, min(120, len(singles)))
cp = collections.Counter(); bad = []
for a, b, xa, xb in pairs:
    r = C.count(a["plate"], a["page"], a["key"], [xa["box"], xb["box"]], a["u"])
    cp[r.get("k")] += 1
    if r.get("k") != 2: bad.append(("pair", a["where"], a["pitch"], b["pitch"], r.get("k")))
cs = collections.Counter()
for a, xa in singles:
    r = C.count(a["plate"], a["page"], a["key"], [xa["box"]], a["u"])
    cs[r.get("k")] += 1
    if r.get("k") != 1: bad.append(("single", a["where"], a["pitch"], r.get("k")))
print("stacked pairs written right (must be 2):", len(pairs), dict(cp))
print("lone heads written right (must be 1):", len(singles), dict(cs))
for x in bad[:40]: print("  ", x)
