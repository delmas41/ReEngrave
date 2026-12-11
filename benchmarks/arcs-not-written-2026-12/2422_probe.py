"""2.422 scratch: re-adjudicate ONE page of a slice and log, for every page-arc run, what the binder saw at each end (heads/tips ahead of the end)."""
import json, sys, time
sys.path.insert(0, "/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a86748cbeba37aab0")
from tools.omr.staged import page_arc_bind as PB
from tools.omr.staged.review import rerun as RR
from tools.omr.staged.lane_report import page_of
src, page, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
res = json.load(open(src))
rec = {k: [x for x in res["record"][k] if page_of(x.get("subject")) in (None, page)] for k in ("observations", "abstentions", "verdicts")}
rec["verdicts"] = []
LOG = []
orig = PB.closest_binder
def cb(others, cells=None, ink_ends=True):
    inner = orig(others, cells, ink_ends)
    def binder(heads, sp, usable, end_pitch, alt, d, unread=None):
        b = inner(heads, sp, usable, end_pitch, alt, d, unread)
        ahead = {}
        for s_, sgn, xk in (("left", -1, "x_left_page"), ("right", 1, "x_right_page")):
            ex = float(d[xk])
            ahead[s_] = [dict(key=h["key"], tip=bool(h.get("tip")), cx=round(h["cx"], 1), usable=(usable is None or usable(h["key"]))) for h in heads
                         if (h["cx"] - ex) * sgn > -PB.HEAD_BEHIND_END_SPACES * sp][:0] or \
                        [dict(key=h["key"], tip=bool(h.get("tip")), cx=round(h["cx"], 1)) for h in heads
                         if (h["cx"] - ex) * sgn > -PB.HEAD_BEHIND_END_SPACES * sp and (usable is None or usable(h["key"]))]
            ahead[s_ + "_unread"] = [dict(cx=round(u["cx"], 1), cy=round(u["cy"], 1), w=round(u["w"]), h=round(u["h"]), staff=u.get("staff"), other=u.get("other_staff"), id=u.get("id") or u.get("key")) for u in (unread or ()) if (u["cx"] - ex) * sgn > -PB.HEAD_BEHIND_END_SPACES * sp and not u.get("other_staff")]
        LOG.append(dict(xl=d["x_left_page"], xr=d["x_right_page"], yl=d["y_left_page"], yr=d["y_right_page"], sp=sp, side=b.get("side"),
                        left=b.get("left"), right=b.get("right"), n_ahead_left=len(ahead["left"]), ahead_left=ahead["left"][:6], ahead_right=ahead["right"][-6:],
                        unread_left=ahead["left_unread"][:4], unread_right=ahead["right_unread"][-4:]))
        return b
    return binder
PB.closest_binder = cb
t0 = time.time()
log, _ = RR.rebuild_gather(rec)
RR.run_stages(log)
print("stages", round(time.time() - t0))
json.dump(LOG, open(out, "w"), default=str)
print(len(LOG))
