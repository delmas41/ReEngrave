"""Re-adjudicate the night slice of Litolff p2+p3 (the lane_report adjudicate mode), export traced; save verdicts + xml."""
import json, sys, pathlib, time
from tools.omr.staged import lane_report as LR
from tools.omr.staged import export as E
from tools.omr.staged.review import rerun as RR
D = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2]); OUT.mkdir(parents=True, exist_ok=True)
t0 = time.time()
rec = LR.load_slices(D)
rec["verdicts"] = []
log, _ = RR.rebuild_gather(rec)
RR.run_stages(log)
result = {"record": log.to_json(), "summary": log.summary()}
del log
with LR.traced_export():
    xml, report = E.to_musicxml(result)
(OUT / "x.musicxml").write_text(xml)
with open(OUT / "verdicts.jsonl", "w") as fh:
    for v in result["record"]["verdicts"]:
        fh.write(json.dumps(v, default=str) + "\n")
with open(OUT / "obs.jsonl", "w") as fh:
    for v in result["record"]["observations"]:
        fh.write(json.dumps(v, default=str) + "\n")
json.dump({k: report.get(k) for k in ("notes_not_written_total", "bars_written_red")}, open(OUT / "report.json", "w"), default=str)
print("done %.0fs blue %d" % (time.time() - t0, xml.count('color="%s"' % E.GUESS_COLOR)))
