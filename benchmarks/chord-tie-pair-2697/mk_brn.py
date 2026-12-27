"""lane 2.697: the GATHER rows of Brahms pages 0, 1, 4 of the fresh whole-movement night record (cut once by claim_readout.cut_record), written as a
saved gather the case-book routine re-decides (the same shape as fresh-1225/br014.gathered.json)."""
import sys, json, os
ROOT = "/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-ae2cfa10eb66d0e71"
sys.path.insert(0, ROOT)
from tools.omr.staged import claim_readout as CR
src = CR.resolve_source(sys.argv[1])
rows = CR.read_rows(src, [0, 1, 4])
rec = {"format": 2, "observations": rows["observations"], "abstentions": rows["abstentions"], "verdicts": []}
json.dump({"record": rec}, open(sys.argv[2], "w"), default=str)
print("brn", src, "observations", len(rec["observations"]), "abstentions", len(rec["abstentions"]), os.path.getsize(sys.argv[2]) >> 20, "MB", flush=True)
