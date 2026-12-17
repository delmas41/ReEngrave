"""2.592 r2: export a record ALREADY re-adjudicated by the lanes' driver (scratchpad/regress/arm.py readj: verdicts cleared,
rebuild_gather + run_stages) with the same flags, and keep what ledger.py reads: musicxml, full.json, report.json, export_trace.json.
usage: export_readj.py NAME READJ_RECORD OUTDIR"""
import json, os, sys
sys.path.insert(0, os.getcwd())
for k, v in (("OMR_SECOND_TOUCHING_ONE_STEM_ONE_BEAT", "1"), ("OMR_WIND_PLAYERS_KEEP_THEIR_LINES", "1"), ("OMR_WIND_BARS_KEEP_TWO_LINES", "1"),
             ("OMR_CANNOT_TELL_NEVER_OVERTURNS", "1"), ("OMR_SURYA_KEEP_ALIVE", "0")):
    os.environ[k] = v
from tools.omr.staged.record_io import load_record
from tools.omr.staged.review.rerun import export_with_subjects
from tools.omr.staged import lane_report as L
name, src, out = sys.argv[1:4]
res = load_record(src)
if "record" not in res:
    res = {"record": res, "summary": {}}
with L.traced_export():
    xml, report, refusals, placed = export_with_subjects(res)
rec = res["record"]
os.makedirs(out, exist_ok=True)
open(os.path.join(out, name + ".musicxml"), "w").write(xml)
json.dump({"observations": rec["observations"], "verdicts": rec["verdicts"], "abstentions": rec.get("abstentions")},
          open(os.path.join(out, name + ".full.json"), "w"), default=str)
json.dump(report, open(os.path.join(out, name + ".report.json"), "w"), default=str)
tr = {"refused": {}, "placed": {}}
for s, r in refusals:
    if s: tr["refused"].setdefault(s, []).append(r)
json.dump(tr, open(os.path.join(out, name + ".export_trace.json"), "w"))
print(name, "done")
