import json, sys, collections
sys.path.insert(0, "/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a3459c862559eb4af")
from tools.omr.staged import page_arc_bind as PB
S = "/private/tmp/claude-501/s/939606582134/scratchpad/l2594/r3"
PAGES = {"litolff": (2, 3), "brahms": (1,)}
def q(v):
    v = sorted(v)
    if not v: return "n=0"
    p = lambda f: v[min(len(v) - 1, int(f * len(v)))]
    return "n=%3d p10 %4.2f p50 %4.2f p90 %4.2f max %4.2f  >1.0: %d" % (len(v), p(.1), p(.5), p(.9), v[-1], sum(1 for x in v if x > 1.0))
for pl in ("litolff", "brahms"):
    A = json.load(open("%s/ana_%s.json" % (S, pl)))
    right = {(r["row"], s): e["notes"][0]["key"] for r in A["runs"] if r["status"] == "written" and r["judged"] == "right" for s, e in r["ends"].items() if e["state"] == "bound"}
    P = json.load(open("%s/probe_%s.json" % (S, pl)))
    rowof = {}
    for r in P["runs"]: rowof[(r["page"], r.get("ordinal"))] = r.get("row")
    out = collections.defaultdict(list); seen = set()
    for c in P["calls"]:
        if not c["heads"]: continue
        pg = int(c["heads"][0]["key"].split("/")[1])
        if pg not in PAGES[pl]: continue
        row = rowof.get(("page/%d" % pg, c["ord"]))
        heads = []
        for h in c["heads"]:
            hh = dict(h)
            if h.get("ink"): hh["ink_cx"], hh["ink_cy"] = h["ink"]
            heads.append(hh)
        us = {h["key"]: h["usable"] for h in c["heads"] if not h["tip"]}
        for s in ("left", "right"):
            if (row, s) in seen: continue
            d = {"x_%s_page" % s: c["ends"][s][0], "y_%s_page" % s: c["ends"][s][1]}
            if c["ext"][s][0] is not None: d["x_%s_ext" % s], d["y_%s_ext" % s] = c["ext"][s]
            if (row, s) in right:
                seen.add((row, s))
                r = PB.ink_reach(right[(row, s)], heads, PB._end_points(d, s), c["sp"], lambda k: us.get(k, False))
                out["RIGHT/" + str(r[1])].append(r[0])
                out["RIGHT"].append(r[0])
    for k, v in sorted(out.items()): print(pl, "%-22s" % k, q(v))
