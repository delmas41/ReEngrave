"""Re-run ADJUDICATE..EVALUATE on a kept gathered record (no new gather) and write it beside: readj.py IN OUT (flags from the env).
The same stages `pipeline.decide` runs; used when a change is in ADJUDICATE or later (2.593 r5 arc kind at a guessed end)."""
import sys, json
from tools.omr.staged.record_io import load_record
from tools.omr.staged.review import rerun as RR
res = load_record(sys.argv[1])
rec = res["record"] if "record" in res else res
prov = res.get("provenance")
rec = dict(rec); rec["verdicts"] = []
log, _ = RR.rebuild_gather(rec)
RR.run_stages(log)
out = {"record": log.to_json(), "summary": log.summary(), "provenance": dict(prov or {}, readjudicated=True)}
json.dump(out, open(sys.argv[2], "w"), default=str)
print("ok", len(out["record"]["verdicts"]))
