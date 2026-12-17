import json, sys
sys.path.insert(0, "/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a3459c862559eb4af")
from tools.omr.staged import page_arc_bind as PB
S = "/private/tmp/claude-501/s/939606582134/scratchpad/l2594/r3"
for pl in ("litolff", "brahms"):
    P = json.load(open("%s/probe_%s.json" % (S, pl)))
    runs = {}
    for r in P["runs"]: runs[(r["page"], r.get("ordinal"))] = r
    seen = set()
    for c in P["calls"]:
        heads = []
        for h in c["heads"]:
            hh = dict(h)
            if h.get("ink"): hh["ink_cx"], hh["ink_cy"] = h["ink"]
            heads.append(hh)
        usable = {h["key"]: h["usable"] for h in c["heads"] if not h["tip"]}
        for s in ("left", "right"):
            e = c["b"].get(s) or {}
            if e.get("unbound") != "end_far_beyond_head": continue
            k = (c["ord"], s, e["candidates"][0])
            if k in seen: continue
            seen.add(k)
            d = {"x_%s_page" % s: c["ends"][s][0], "y_%s_page" % s: c["ends"][s][1]}
            if c["ext"][s][0] is not None:
                d["x_%s_ext" % s], d["y_%s_ext" % s] = c["ext"][s]
            r = PB.ink_reach(e["candidates"][0], heads, PB._end_points(d, s), c["sp"], lambda kk: usable.get(kk, False))
            ntip = sum(1 for h in heads if h["tip"])
            print("%-7s ord=%-4s %-5s %-20s reach=%5.2f how=%-13s member=%s ink_ends=%s tips=%d" % (pl, c["ord"], s, e["candidates"][0], r[0], r[1], r[2], c["ink_ends"], ntip))
