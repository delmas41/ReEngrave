"""2.528: re-decide a record OFF and ON; print how many verdicts differ (subject, quantity, outcome, reason, value) and write both MusicXML files.
usage: verdicts_equal.py REC OUT_PREFIX"""
import sys, os, json
sys.path.insert(0, ".")
from tools.omr.staged.record_io import load_record
from tools.omr.staged.review import rerun as RR
from tools.omr.staged import export as E
from tools.omr.staged import lane_report as LR
doc = load_record(sys.argv[1]); rec = doc["record"]
out = {}
for arm, val in (("off", "0"), ("on", "1")):
    os.environ["OMR_METER_CUT_SIGN"] = val
    rec["verdicts"] = []
    log, _ = RR.rebuild_gather(rec); RR.run_stages(log)
    res = RR._to_result(log, doc, None)
    with LR.traced_export():
        xml, _ = E.to_musicxml(res)
    open(f"{sys.argv[2]}.{arm}.musicxml", "w").write(xml)
    out[arm] = {(v["subject"], v["quantity"]): (v["outcome"], v["reason"], json.dumps(v["value"], sort_keys=True, default=str)) for v in res["record"]["verdicts"]}
diff = [k for k in set(out["off"]) | set(out["on"]) if out["off"].get(k) != out["on"].get(k)]
print("verdicts", len(out["off"]), "differing", len(diff), sorted(diff)[:10])

import collections
for arm in ("off", "on"):
    c = collections.Counter((o, r, json.loads(v).get("raw") if v not in ("null",) else None) for (sub, q), (o, r, v) in out[arm].items() if q == "meter")
    print(arm, "meter verdicts by (outcome, reason, raw):", dict(c))
    x = open(f"{sys.argv[2]}.{arm}.musicxml").read()
    print(arm, "meter? words:", x.count("meter?"), "<time>:", x.count("<time"), "cut:", x.count('symbol="cut"'), "red-colour words:", x.count('color="#D00000"'), "blue:", x.count("#1F6FEB"))
