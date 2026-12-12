"""Stream a night record; keep key-related rows. usage: extract.py RECORD OUT.json"""
import sys, json
sys.path.insert(0, "/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-af4680eed49ced522")
from tools.omr.staged.judged import iter_array
rp, out = sys.argv[1:3]
QV = {"key_signature", "clef", "part_key", "system_key", "slot_index", "instrument"}
QO = {"keysig_marker", "keysig_clef_fit", "keysig_template_fit", "keysig_run_position", "margin_label", "cell_staff_space"}
res = {"verdicts": [], "abstentions": [], "observations": []}
for kind in ("verdicts", "abstentions", "observations"):
    for it in iter_array(rp, kind):
        q = it.get("quantity")
        if kind == "observations":
            if q in QO or (q == "claimed_area" and it.get("reader") == "cv_key_object"):
                if q == "cell_staff_space" and not str(it.get("subject","")).endswith("/0"):
                    continue
                res[kind].append(it)
        elif q in QV:
            res[kind].append(it)
    print(kind, len(res[kind]), flush=True)
json.dump(res, open(out, "w"))
