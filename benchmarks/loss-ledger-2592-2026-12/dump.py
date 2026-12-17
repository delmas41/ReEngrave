"""2.592: load a saved GATHERED record, run ADJUDICATE..EXPORT on the current tree (no gather), write the
musicxml, the record's observations/verdicts/abstentions and the export report. Usage: dump.py NAME RECORD OUTDIR"""
import sys, os, json, resource
sys.path.insert(0, os.getcwd())
os.environ["OMR_SURYA_KEEP_ALIVE"] = "0"
from tools.omr.staged.record_io import load_record
from tools.omr.staged import export as E
from tools.omr.staged.lane_report import traced_export
name, path, outdir = sys.argv[1:4]
res = load_record(path)
if "record" not in res: res = {"record": res, "summary": {}}
with traced_export():
    xml, report = E.to_musicxml(res)
rec = res["record"]
os.makedirs(outdir, exist_ok=True)
open(os.path.join(outdir, name + ".musicxml"), "w").write(xml)
json.dump({"observations": rec["observations"], "verdicts": rec["verdicts"], "abstentions": rec.get("abstentions"),
           "counts": rec.get("counts")}, open(os.path.join(outdir, name + ".full.json"), "w"), default=str)
json.dump(report, open(os.path.join(outdir, name + ".report.json"), "w"), default=str)
print(name, len(rec["observations"]), len(rec["verdicts"]), "maxrss_GB",
      resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e9)
