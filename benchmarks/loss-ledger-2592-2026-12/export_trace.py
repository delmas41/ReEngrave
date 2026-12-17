"""2.592: re-adjudicate + export a saved GATHERED record once more with the exporter's own per-subject refusal log
(`review.rerun.export_with_subjects`, as 2.563 r2) and keep, for every glyph, its refusal buckets and whether it reached a
bar's events. The written file must be byte-identical to arm.sh's (checked and printed). usage: export_trace.py NAME RECORD BASE"""
import json, os, sys
sys.path.insert(0, os.getcwd())
os.environ["OMR_SURYA_KEEP_ALIVE"] = "0"
from tools.omr.staged.record_io import load_record
from tools.omr.staged.review.rerun import export_with_subjects
from tools.omr.staged import lane_report as L
name, src, base = sys.argv[1:4]
result = load_record(src)
if "record" not in result:
    result = {"record": result, "summary": {}}
with L.traced_export():
    xml, report, refusals, placed = export_with_subjects(result)
same = xml == open(os.path.join(base, name + ".musicxml")).read()
res = {"same_file_as_arm": same, "refused": {}, "placed": {}}
for s, r in refusals:
    if s:
        res["refused"].setdefault(s, []).append(r)
for s, c in placed:
    if s:
        res["placed"].setdefault(s, []).append(c)
json.dump(res, open(os.path.join(base, name + ".export_trace.json"), "w"))
print(name, "same file:", same, "refused", len(res["refused"]), "placed", len(res["placed"]))
