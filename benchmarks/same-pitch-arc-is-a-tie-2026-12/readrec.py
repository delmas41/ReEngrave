import sys, json, pathlib, os
from tools.omr.staged import lane_report as LR
from tools.omr.staged import export as E
from tools.omr.staged.review import rerun as RR
plate, page, ctx, out = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4]
pages = sorted({page} | {int(x) for x in ctx.split(",") if x})
sd = LR.ensure_slices(plate, pages, "20261210-night")
rec = LR.load_slices(sd)
rec["verdicts"] = []
log, _ = RR.rebuild_gather(rec)
RR.run_stages(log)
result = {"record": log.to_json(), "summary": log.summary()}
pathlib.Path(out).write_text(json.dumps(result["record"], default=str))
print("ok", list(result["record"].keys()) if isinstance(result["record"], dict) else type(result["record"]))
