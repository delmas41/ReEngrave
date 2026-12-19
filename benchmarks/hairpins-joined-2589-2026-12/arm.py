"""2.589 driver: re-adjudicate a saved gathered record on this tree (rerun.rebuild_gather + run_stages), export, save small outputs.
    python3 arm.py ROOT GATHERED PLATE ARM WORK [ENV=VAL ...]"""
import json, os, pathlib, sys, time
ROOT = pathlib.Path(sys.argv[1]); GATH = pathlib.Path(sys.argv[2]); PLATE = sys.argv[3]; ARM = sys.argv[4]; WORK = pathlib.Path(sys.argv[5]).resolve()
for kv in sys.argv[6:]:
    k, v = kv.split("="); os.environ[k] = v
os.environ["OMR_SURYA_KEEP_ALIVE"] = "0"
sys.path.insert(0, str(ROOT)); os.chdir(ROOT)
from tools.omr.staged import export as E
from tools.omr.staged import lane_report as L
from tools.omr.staged.record_io import load_record
from tools.omr.staged.review import rerun as RR
WORK.mkdir(parents=True, exist_ok=True)
stem = "%s.%s" % (PLATE, ARM); t0 = time.time()
res = load_record(str(GATH)); rec = res["record"] if "record" in res else res
rec["verdicts"] = []
log, _ = RR.rebuild_gather(rec); del rec, res
RR.run_stages(log)
result = {"record": log.to_json(), "summary": {}}; del log
r = result["record"]
keep = dict(
    obs=[o for o in r["observations"] if any(s in str(o.get("quantity")) for s in ("wedge", "hairpin"))],
    ab=[a for a in r.get("abstentions", []) if "wedge" in str(a.get("quantity")) or "wedge" in json.dumps(a.get("detail", ""))[:300] or "hairpin" in json.dumps(a)[:400]],
    vs=[v for v in r["verdicts"] if "wedge" in str(v.get("quantity"))])
(WORK / (stem + ".wedges.json")).write_text(json.dumps(keep, default=str))
WANT = set(os.environ.get("DUMP_SUBJECTS", "").split(",")) - {""}
if WANT:
    (WORK / (stem + ".subjects.json")).write_text(json.dumps(dict(
        vs=[v for v in r["verdicts"] if v["subject"] in WANT], ab=[a for a in r.get("abstentions", []) if a["subject"] in WANT]), default=str))
with L.traced_export():
    xml, report = E.to_musicxml(result)
(WORK / (stem + ".musicxml")).write_text(xml)
rep = {k: v for k, v in report.items() if "wedge" in k or "hairpin" in k or k in ("bars_written_red", "notes_not_written_total")}
(WORK / (stem + ".report.json")).write_text(json.dumps(rep, default=str))
if os.environ.get("KEEP_RECORD"):
    (WORK / (stem + ".readj.record.json")).write_text(json.dumps(result, default=str))
print("done %s %s %.0fs blue=%d" % (PLATE, ARM, time.time() - t0, xml.count('color="%s"' % E.GUESS_COLOR)))
