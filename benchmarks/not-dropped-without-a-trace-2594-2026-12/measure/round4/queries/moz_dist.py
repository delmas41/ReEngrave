"""2.594 r4 item 2: Mozart (Baerenreiter) p1, p11 with OMR_ARC_END_AT_ITS_STEM ON: reach of bound ends to their note's ink (stem only), and of far-beyond ends,
in the page's own staff spaces, head widths and stem lengths."""
import json, sys, statistics, collections
sys.path.insert(0, "/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a3459c862559eb4af")
from tools.omr.staged import page_arc_bind as PB
S = "/private/tmp/claude-501/s/939606582134/scratchpad/l2594/r4/moz"
P = json.load(open(S + "/probe_moz_stem.json"))
def q(v):
    v = sorted(v)
    if not v: return "n=0"
    p = lambda f: v[min(len(v) - 1, int(f * len(v)))]
    return "n=%3d p50 %4.2f p90 %4.2f max %4.2f  <=1.0: %d" % (len(v), p(.5), p(.9), v[-1], sum(1 for x in v if x <= 1.0))
# page units
unit = {}
for pg in (1, 11):
    cs = [c for c in P["calls"] if c["heads"] and int(c["heads"][0]["key"].split("/")[1]) == pg]
    ws = [h["w"] for c in cs for h in c["heads"] if not h["tip"] and h["usable"]]
    sp = statistics.median(c["sp"] for c in cs)
    stems = []
    for c in cs:
        hs = {h["key"]: h for h in c["heads"] if not h["tip"]}
        for t in c["heads"]:
            if t["tip"] and t["key"] in hs and not t.get("far"):
                stems.append(abs(t["cy"] - hs[t["key"]]["cy"]))
    unit[pg] = dict(sp=sp, hw=statistics.median(ws), stem=statistics.median(stems) if stems else None)
print("units", {k: {a: round(b, 1) for a, b in v.items()} for k, v in unit.items()}, {k: round(v["hw"] / v["sp"], 2) for k, v in unit.items()})
last = {}
for c in P["calls"]:
    if c["heads"]: last[(int(c["heads"][0]["key"].split("/")[1]), c["ord"], str(c.get("xr")))] = c
out = collections.defaultdict(list); far = []
for (pg, o, xr), c in sorted(last.items(), key=lambda x: (x[0][0], x[0][1] or 0)):
    heads = []
    for h in c["heads"]:
        hh = dict(h)
        if h.get("ink"): hh["ink_cx"], hh["ink_cy"] = h["ink"]
        heads.append(hh)
    us = {h["key"]: h["usable"] for h in c["heads"] if not h["tip"]}
    U = unit[pg]
    for s in ("left", "right"):
        e = c["b"].get(s) or {}
        d = {"x_%s_page" % s: c["ends"][s][0], "y_%s_page" % s: c["ends"][s][1]}
        if c["ext"][s][0] is not None: d["x_%s_ext" % s], d["y_%s_ext" % s] = c["ext"][s]
        if e.get("head") and not e.get("at_its_stem"):
            r = PB.ink_reach(e["head"], heads, PB._end_points(d, s), c["sp"], lambda k: us.get(k, False))
            if r[1] == "stem":
                out["bound, reaching its stem"].append(r[0])
        elif e.get("at_its_stem") or e.get("unbound") == "end_far_beyond_head":
            key = e.get("head") or (e.get("candidates") or [None])[0]
            while isinstance(key, list): key = key[0] if key else None
            if not key: continue
            r = PB.ink_reach(key, heads, PB._end_points(d, s), c["sp"], lambda k: us.get(k, False))
            out["far beyond, reaching its stem" if r[1] == "stem" else "far beyond, other (%s)" % r[1]].append(r[0])
            far.append(dict(page=pg, ord=o, side=s, key=key, bound=bool(e.get("at_its_stem")), reach=r[0], how=r[1], end=c["ends"][s], sp=c["sp"]))
for k, v in sorted(out.items()):
    for pg in (1, 11):
        pass
    print("%-34s spaces %s" % (k, q(v)))
    U = unit[11]
    print("%-34s head widths (x sp/hw) %s" % ("", q([x * U["sp"] / U["hw"] for x in v])))
json.dump(dict(unit=unit, far=far), open(S + "/far.json", "w"))
for f in far: print(f)
