import json, sys, collections
sys.path.insert(0, "/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a3459c862559eb4af")
from tools.omr.staged import page_arc_bind as PB
S = "/private/tmp/claude-501/s/939606582134/scratchpad/l2594/r3"
PAGES = {"litolff": (2, 3), "brahms": (1,)}
def q(v):
    v = sorted(x for x in v if x != float("inf"))
    if not v: return "n=0"
    p = lambda f: v[min(len(v) - 1, int(f * len(v)))]
    return "n=%2d p50 %4.2f p90 %4.2f max %4.2f" % (len(v), p(.5), p(.9), v[-1])
for pl in ("litolff", "brahms"):
    A = json.load(open("%s/ana_%s.json" % (S, pl)))
    right = {(r["row"], s): e["notes"][0]["key"] for r in A["runs"] if r["status"] == "written" and r["judged"] == "right" for s, e in r["ends"].items() if e["state"] == "bound"}
    P = json.load(open("%s/probe_%s.json" % (S, pl)))
    rowof = {(int(r["page"].split("/")[1]), r.get("ordinal")): r.get("row") for r in P["runs"]}
    out = collections.defaultdict(list); seen = set()
    for c in P["calls"]:
        if not c["heads"]: continue
        pg = int(c["heads"][0]["key"].split("/")[1])
        if pg not in PAGES[pl]: continue
        row = rowof.get((pg, c["ord"]))
        heads = [dict(h, **({"ink_cx": h["ink"][0], "ink_cy": h["ink"][1]} if h.get("ink") else {})) for h in c["heads"]]
        us = {h["key"]: h["usable"] for h in c["heads"] if not h["tip"]}
        for s in ("left", "right"):
            if (row, s) in seen: continue
            d = {"x_%s_page" % s: c["ends"][s][0], "y_%s_page" % s: c["ends"][s][1]}
            if c["ext"][s][0] is not None: d["x_%s_ext" % s], d["y_%s_ext" % s] = c["ext"][s]
            pts = PB._end_points(d, s)
            e = c["b"].get(s) or {}
            if (row, s) in right:
                seen.add((row, s)); r = PB.ink_reach(right[(row, s)], heads, pts, c["sp"], lambda k: us.get(k, False))
                out["judged right: " + ("stem" if r[1] == "stem" else "head/member")].append(r[0])
            elif e.get("unbound") in ("end_far_beyond_head", "two_columns_at_end", "continues_in_another_curve", "one_head_both_ends"):
                seen.add((row, s))
                cands = []; st = list(e.get("candidates") or [])
                while st:
                    x = st.pop(0)
                    if isinstance(x, list): st[0:0] = x
                    else: cands.append(x)
                rs = [PB.ink_reach(k, heads, pts, c["sp"], lambda k: us.get(k, False)) for k in cands]
                r = min(rs, key=lambda t: t[0]) if rs else (float("inf"), None, None)
                out["%s: %s" % (e["unbound"], "stem" if r[1] == "stem" else "head/member")].append(r[0])
    for k, v in sorted(out.items()): print("%-7s %-42s %s  (<=1.0: %d)" % (pl, k, q(v), sum(1 for x in v if x <= 1.0)))
