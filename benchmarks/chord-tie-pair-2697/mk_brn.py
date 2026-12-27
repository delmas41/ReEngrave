"""lane 2.697: the GATHER rows of Brahms pages 0, 1, 4 of the fresh whole-movement night record, STREAMED straight out of the record (no
whole-movement slice is written: the disk is at 98%), written as a saved gather the case-book routine re-decides and `claim_readout` cuts small
(the same shape as fresh-1225/br014.gathered.json). Document-level rows are kept, as `claim_readout.read_rows` keeps them."""
import sys, json, os, time, resource
ROOT = "/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-ae2cfa10eb66d0e71"
sys.path.insert(0, ROOT)
from tools.omr.staged.judged import iter_array
from tools.omr.staged.claim_readout import page_of_subject
src, out = sys.argv[1], sys.argv[2]
keep = {0, 1, 4}; t = time.time()
rec = {"format": 2, "observations": [], "abstentions": [], "verdicts": []}
for kind in ("observations", "abstentions"):
    for it in iter_array(src, kind):
        pg = page_of_subject(str(it.get("subject") or ""))
        if pg is None or pg in keep:
            rec[kind].append(it)
tmp = out + ".tmp"
json.dump({"record": rec}, open(tmp, "w"), default=str); os.replace(tmp, out)
print("brn", os.path.basename(src), "observations", len(rec["observations"]), "abstentions", len(rec["abstentions"]), os.path.getsize(out) >> 20, "MB",
      "seconds", round(time.time() - t), "peak MB", resource.getrusage(resource.RUSAGE_SELF).ru_maxrss >> 20, flush=True)
