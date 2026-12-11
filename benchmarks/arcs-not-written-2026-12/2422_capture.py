"""2.422 scratch: re-adjudicate ONE page of a slice (flag ON so the header marks are filed) and keep the binder's EXACT inputs for the runs whose left
end is at the given (x, y) +-3 px: the real rows a control replays. usage: capture.py SLICE PAGE OUT.json X,Y [X,Y ...]"""
import json, os, sys, time
os.environ["OMR_ARC_PIECE_AT_SYSTEM_EDGE"] = "1"
sys.path.insert(0, "/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a86748cbeba37aab0")
from tools.omr.staged import page_arc_bind as PB
from tools.omr.staged.review import rerun as RR
from tools.omr.staged.lane_report import page_of
src, page, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
targets = [tuple(float(v) for v in t.split(",")) for t in sys.argv[4:]]
res = json.load(open(src))
rec = {k: [x for x in res["record"][k] if page_of(x.get("subject")) in (None, page)] for k in ("observations", "abstentions", "verdicts")}
rec["verdicts"] = []
CAP = []
orig = PB.closest_binder
def cb(others, cells=None, ink_ends=True):
    inner = orig(others, cells, ink_ends)
    def binder(heads, sp, usable, end_pitch, alt, d, unread=None):
        b = inner(heads, sp, usable, end_pitch, alt, d, unread)
        os.environ["OMR_ARC_PIECE_AT_SYSTEM_EDGE"] = "0"
        b_off = inner(heads, sp, usable, end_pitch, alt, d, unread)
        os.environ["OMR_ARC_PIECE_AT_SYSTEM_EDGE"] = "1"
        R_ = PB.PIECE_EDGE_REFUSALS
        if not targets and any((b_off[s] or {}).get("unbound") in R_ for s in ("left", "right")):
            CAP.append(dict(target=None, others=others, ink_ends=ink_ends, heads=heads, sp=sp, usable={h["key"]: (usable is None or bool(usable(h["key"]))) for h in heads},
                            end_pitch=end_pitch, alt=alt, d=d, unread=list(unread or ()), on=b, off=b_off))
        for tx, ty in targets:
            if abs(float(d["x_left_page"]) - tx) <= 3 and abs(float(d["y_left_page"]) - ty) <= 3:
                CAP.append(dict(target=[tx, ty], others=others, ink_ends=ink_ends, heads=heads, sp=sp, usable={h["key"]: (usable is None or bool(usable(h["key"]))) for h in heads},
                                end_pitch=end_pitch, alt=alt, d=d, unread=list(unread or ()), on=b))
        return b
    return binder
PB.closest_binder = cb
log, _ = RR.rebuild_gather(rec)
RR.run_stages(log)
json.dump(CAP, open(out, "w"), default=str)
print(len(CAP), "captured")
