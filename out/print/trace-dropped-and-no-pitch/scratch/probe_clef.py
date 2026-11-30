# scratch: per no-pitch tile, which clef rule withholds the pitch (today's main, one page)
import sys, json, pathlib
T = "/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-aa328b15766d07b08"
sys.path.insert(0, T)
S = pathlib.Path("/private/tmp/claude-501/-Users-seanjohnson-Desktop-ReEngrave--claude-worktrees-reengrave-manager-20261124-12f953/35f75218-68a4-4d67-aae9-7c7cdda49059/scratchpad/trace")
page = int(sys.argv[1])
from tools.omr.staged import lane_report as LR
from tools.omr.staged import export as E
from tools.omr.staged import consequences as C
from tools.omr.staged import clef_pagewide as CP
from tools.omr.staged.record import Q, Subject
from tools.omr.staged.review import rerun as RR
rec = LR.load_slices(S / "slice1" / ("brahms_%d" % page) / "brahms")
rec["verdicts"] = []
log, _ = RR.rebuild_gather(rec)
RR.run_stages(log)
R = E.Record({"record": log.to_json(), "summary": log.summary()})
tiles = [t for t in json.load(open(S / "tiles.json")) if t["plate"] == "brahms" and t["page"] == page and t["group"] == "no_pitch"]
print("carry_enabled", CP.carry_enabled())
out = []
for t in tiles:
    g = t["glyph"]; gs = Subject.from_key(g)
    st = Subject.from_key("staff/%s/%s/%s" % tuple(g.split("/")[1:4]))
    clef = log.verdict(Q.CLEF, st)
    header = str(clef.value) if clef and clef.value is not None else None
    changes = C._clef_changes(log, st); cands = C._clef_candidates(log, st)
    inf = C._clef_change_at(log, gs, changes, cands, header)
    bx = (t["box"][0] + t["box"][2]) / 2
    rowinfo = None
    if inf is not None:
        kind, crow = inf
        rowinfo = {"kind": kind, "row_detail": str(getattr(crow, "detail", None))[:400], "row_value": str(getattr(crow, "value", None))[:80]}
    d = {"tile": t["tile"], "glyph": g, "x_page": round(bx), "header": header, "n_changes": len(changes), "n_cands": len(cands),
         "in_force": rowinfo, "answer": t["answer"], "far": t["facts"].get("position_verdict") is not None}
    out.append(d); print(json.dumps(d)[:700])
json.dump(out, open(S / ("clef_probe_%d.json" % page), "w"))
