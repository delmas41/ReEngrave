"""arm.py + a log of every join across a break (export._across_system_spans / _join_one_pair / pair_by_height)."""
import sys, pathlib, json, collections
sys.path.insert(0, "/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a62217677c793c0e5")
from tools.omr.staged import lane_report as L
from tools.omr.staged import export as E
from tools.omr.staged import page_arc_bind as PB
plate, arm, work = sys.argv[1], sys.argv[2], pathlib.Path(sys.argv[3])
pages = [int(x) for x in sys.argv[4].split(",")]
LOG = []
o_span, o_join, o_pair = E._across_system_spans, E._join_one_pair, PB.pair_by_height
def span(rec, part, measures, breaks, voice_of, edges, positions, taken, counters):
    before = dict(counters)
    idx = set()
    for m in measures:
        for d in m["detections"] or ():
            if d.get("glyph") and d.get("category") == "notehead": idx.add(str(d["glyph"]))
    mine = [dict((k, v) for k, v in c.items() if k in ("curve", "side", "head", "x_end", "shape", "y_end_spaces")) for c in edges if c["head"] in idx]
    out = o_span(rec, part, measures, breaks, voice_of, edges, positions, taken, counters)
    delta = {k: counters[k] - before.get(k, 0) for k in counters if counters[k] != before.get(k, 0)}
    if mine:
        LOG.append(dict(ev="part", edges=mine, delta=delta, slurs=[(str(s[2].get("glyph")), str(s[3].get("glyph"))) for s in out[0]],
                        ties=[(str(s[2].get("glyph")), str(s[3].get("glyph"))) for s in out[1]]))
    return out
def join(a, ma, b, mb, r, index, voice_of, taken, positions, measures, first_m, last_m, counters):
    before = dict(counters)
    res = o_join(a, ma, b, mb, r, index, voice_of, taken, positions, measures, first_m, last_m, counters)
    delta = {k: counters[k] - before.get(k, 0) for k in counters if counters[k] != before.get(k, 0)}
    LOG.append(dict(ev="join", a=a["head"], b=b["head"], ac=a["curve"], bc=b["curve"], res=[x is not None for x in res], delta=delta,
                    pa=positions.get(a["head"]), pb=positions.get(b["head"])))
    return res
def pair(r, l):
    out = o_pair(r, l)
    LOG.append(dict(ev="pair", rights=[(c["head"], c.get("shape"), c.get("y_end_spaces")) for c in r], lefts=[(c["head"], c.get("shape"), c.get("y_end_spaces")) for c in l], out=out))
    return out
E._across_system_spans, E._join_one_pair, PB.pair_by_height = span, join, pair
tag = "/private/tmp/claude-501/s/939606582134/scratchpad/slices"
out = L.run_arm(plate, arm, [], "adjudicate", tag, work, pages)
json.dump(LOG, open(work / ("%s.%s.joinlog.json" % (plate, arm)), "w"), default=str, indent=0)
print(plate, arm, "red", out["red_bars"], "nnw", out["notes_not_written"], "blue", out["blue_marks"], "s", out["seconds"])
