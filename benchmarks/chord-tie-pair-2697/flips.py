"""lane 2.697: per page (runs_final), unset -> ARM: reads, right changed, invents, uncovered; and every mark whose colour changed, by kind."""
import sys, json, collections, pathlib
D = pathlib.Path("/private/tmp/claude-501/s/939606582134/scratchpad/lane-2697") / (sys.argv[1])
arm = sys.argv[2]
T = collections.Counter()
for tag in sys.argv[3:]:
    try: U = json.load(open(D / (tag + ".unset.json"))); B = json.load(open(D / ("%s.%s.json" % (tag, arm))))
    except FileNotFoundError: print(tag, arm, "not run yet"); continue
    key = lambda i: (i["page"], i["system"], i["staff"], i["cell"], i["kind"], i["sub"])
    ui = collections.defaultdict(list)
    for i in U["items"]: ui[key(i)].append(i)
    c = collections.Counter(); lines = []
    for i in B["items"]:
        L = ui.get(key(i))
        if not L: c["new item"] += 1; continue
        u = L.pop(0)
        if u["verdict"] != i["verdict"]:
            k = ("READ" if i["verdict"] == "right" else "RIGHT CHANGED" if u["verdict"] == "right" else
                 "UNCOVERED older miss" if u["verdict"] == "unread" and str(i.get("got") or "").startswith("not ") else
                 "INVENT" if i["verdict"] == "wrong" else "other")
            c[k] += 1; lines.append("   %-20s %s %s %s: %s %r -> %s %r" % (k, i["where"], i["kind"], i["sub"], u["verdict"], u.get("got"), i["verdict"], i.get("got")))
        elif u.get("flag") != i.get("flag"):
            c["colour only: %s %s %s -> %s" % (i["kind"], i["verdict"], u.get("flag"), i.get("flag"))] += 1
    gone = sum(len(v) for v in ui.values())
    print("== %s %s: reads %d | right changed %d | invents %d | uncovered %d | items %d -> %d (gone %d, new %d)" % (tag, arm, c["READ"], c["RIGHT CHANGED"], c["INVENT"], c["UNCOVERED older miss"], len(U["items"]), len(B["items"]), gone, c["new item"]))
    for l in lines: print(l)
    print("   colour only:", {k[13:]: v for k, v in c.items() if k.startswith("colour only")})
    for k in ("READ", "RIGHT CHANGED", "INVENT", "UNCOVERED older miss"): T[k] += c[k]
    for k, v in c.items():
        if k.startswith("colour only: tie right plain"): T["a right plain tie turned blue"] += v
print("TOTAL", arm, dict(T))
