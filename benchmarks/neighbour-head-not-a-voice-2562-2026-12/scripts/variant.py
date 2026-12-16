import sys, os, json, pathlib, time, resource
ROOT, plate, name, flag = sys.argv[1], sys.argv[2], sys.argv[3], (sys.argv[4] if len(sys.argv) > 4 else "")
sys.path.insert(0, ROOT); os.chdir(ROOT)
if flag: os.environ[flag] = "1"
os.environ["OMR_SURYA_KEEP_ALIVE"] = "0"
S = pathlib.Path("/private/tmp/claude-501/s/939606582134/scratchpad/2562/var")
from tools.omr.staged import lane_report as L, export as E
from tools.omr.staged.review import rerun as RR
from tools.omr.staged.record_io import load_record
t = time.time()
d = load_record("/private/tmp/claude-501/s/939606582134/scratchpad/read3/on/%s.on.gathered.record.json" % plate)
rec = d.get("record", d); rec["verdicts"] = []
log, _ = RR.rebuild_gather(rec); RR.run_stages(log)
result = {"record": log.to_json(), "summary": log.summary()}
# the voices verdicts, one line per bar
from tools.omr.staged.record import Q
vs = {}
for v in result["record"]["verdicts"]:
    if v["quantity"] == "voices":
        vs[v["subject"]] = [v["outcome"], v["reason"], (v["value"] or {}).get("voices") if isinstance(v.get("value"), dict) else None, (v.get("detail") or {}).get("neighbour_heads_left_out")]
json.dump(vs, open(S / ("%s.%s.voices.json" % (plate, name)), "w"))
with L.traced_export():
    xml, report = E.to_musicxml(result)
(S / ("%s.%s.musicxml" % (plate, name))).write_text(xml)
print("done", plate, name, flag, round(time.time() - t), "s rss_gb", resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e9)
