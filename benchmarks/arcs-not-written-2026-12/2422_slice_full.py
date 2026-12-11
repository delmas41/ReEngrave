"""2.422 scratch: cut a night record to the loaded pages, every verdict kept (read-only)."""
import json, sys, time
sys.path.insert(0, "/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a86748cbeba37aab0")
from tools.omr.staged.judged import iter_array
from tools.omr.staged.lane_report import page_of
rp, out, pages = sys.argv[1], sys.argv[2], {int(x) for x in sys.argv[3].split(",")}
res = {}
t0 = time.time()
for kind in ("observations", "abstentions", "verdicts"):
    res[kind] = [it for it in iter_array(rp, kind) if page_of(it.get("subject")) is None or page_of(it.get("subject")) in pages]
    print(kind, len(res[kind]), round(time.time() - t0), flush=True)
json.dump({"record": res, "summary": {}}, open(out, "w"), default=str)
