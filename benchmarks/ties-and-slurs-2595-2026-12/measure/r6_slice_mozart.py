# 2.595 r6: cut the Mozart whole record to pages 0-1 with lane_report's own slicer logic (judged.iter_array + lane_report.page_of), streamed, into scratch
import json, sys, os, pathlib
sys.path.insert(0, "/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a1525fb55ea258946")
from tools.omr.staged.judged import iter_array
from tools.omr.staged.lane_report import page_of
rp = pathlib.Path("/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/mozart40-barenreiter-mvt1-whole-20261214-third.record.json")
keep = {0, 1}
out = {"observations": [], "abstentions": [], "verdicts": []}
for kind in ("observations", "abstentions"):
    for it in iter_array(rp, kind):
        pg = page_of(it.get("subject"))
        if pg is None or pg in keep:
            out[kind].append(it)
    print(kind, len(out[kind]), flush=True)
json.dump({"record": out, "summary": {}}, open("/private/tmp/claude-501/s/939606582134/scratchpad/r6/moz/mozart.on.gathered.record.json", "w"), default=str)
print("SLICED")
