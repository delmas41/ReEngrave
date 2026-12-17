import json, sys, statistics as st, collections
S = "/private/tmp/claude-501/s/939606582134/scratchpad/l2594/r3"
def q(v):
    v = sorted(x for x in v if x is not None)
    if not v: return "n=0"
    p = lambda f: v[min(len(v) - 1, int(f * len(v)))]
    return "n=%3d p10 %5.2f p50 %5.2f p90 %5.2f max %5.2f" % (len(v), p(.1), p(.5), p(.9), v[-1])
for pl in ("litolff", "brahms"):
    A = json.load(open("%s/ana_%s.json" % (S, pl)))
    print("=====", pl, A["unit"])
    groups = collections.defaultdict(list)
    for r in A["runs"]:
        for side, e in r["ends"].items():
            if e["state"] == "bound" and r["status"] == "written" and r["judged"] == "right":
                groups["RIGHT"].append(e["notes"][0])
            elif e["state"] in ("end_far_beyond_head", "two_columns_at_end", "continues_in_another_curve", "one_head_both_ends"):
                groups[e["state"]].extend([dict(n, _first=(i == 0)) for i, n in enumerate(e["notes"])])
    for g, ns in groups.items():
        ns = [n for n in ns if n]
        print("--", g, "notes", len(ns), "stem side", sum(1 for n in ns if n["stem_side"]), "has stem", sum(1 for n in ns if n["has_stem"]), "head ink", sum(1 for n in ns if n["head_src"] == "ink"))
        for side in (True, False):
            sub = [n for n in ns if n["stem_side"] == side]
            if not sub: continue
            print("   %s gap(note ink) %s" % ("stem-side" if side else "head-side", q([n["gap_sp"] for n in sub])))
            print("   %s gap(head)     %s" % ("stem-side" if side else "head-side", q([n["gap_head_sp"] for n in sub])))
            print("   %s gap(stem)     %s" % ("stem-side" if side else "head-side", q([n["gap_stem_sp"] for n in sub])))
            print("   %s |across| hw   %s" % ("stem-side" if side else "head-side", q([abs(n["across_hw"]) for n in sub])))
            print("   %s |along| sp    %s" % ("stem-side" if side else "head-side", q([abs(n["along_sp"]) for n in sub])))
            print("   %s aim sp        %s" % ("stem-side" if side else "head-side", q([n["aim_sp"] for n in sub])))
