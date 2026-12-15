"""2.528: re-decide a record's frozen GATHER rows through ADJUDICATE..EXPORT and print the meter story. Flags come from the environment.
usage: replay.py REC OUT_PREFIX     writes OUT_PREFIX.musicxml and OUT_PREFIX.meter.json"""
import sys, json, collections, re
sys.path.insert(0, ".")
from tools.omr.staged.record_io import load_record
from tools.omr.staged.review import rerun as RR
from tools.omr.staged import export as E
rec_path, out = sys.argv[1], sys.argv[2]
doc = load_record(rec_path)
rec = doc["record"] if "record" in doc else doc
rec["verdicts"] = []
log, _ = RR.rebuild_gather(rec)
RR.run_stages(log)
arm = RR._to_result(log, doc, None)
xml, report = E.to_musicxml(arm)
open(out + ".musicxml", "w").write(xml)
rows = []
for v in arm["record"]["verdicts"]:
    if v["quantity"] == "meter":
        val = v["value"] or {}
        rows.append({"subject": v["subject"], "outcome": v["outcome"], "reason": v["reason"], "raw": val.get("raw") if isinstance(val, dict) else None,
                     "detail": {k: (v.get("detail") or {}).get(k) for k in ("read_by", "n_staves_cut", "n_cleared_the_floor", "carried_from", "instead_of", "bar_margin")}})
json.dump(rows, open(out + ".meter.json", "w"), default=str, indent=0)
c = collections.Counter((r["outcome"], r["reason"], r["raw"]) for r in rows)
print("systems with a meter verdict:", len(rows))
for k, n in sorted(c.items(), key=lambda kv: -kv[1]): print("  ", n, k)
red = report.get("bars_written_red")
if isinstance(red, dict):
    red = red.get("count", red.get("n", len(red.get("bars") or []) if not isinstance(red.get("bars"), int) else red.get("bars")))
print("red bars:", red)
print("'meter?' words in the file:", xml.count("meter?"), "| <time> elements:", xml.count("<time"), "| cut symbol:", xml.count('symbol="cut"'),
      "| blue notes:", len(re.findall(r'color="#1F6FEB"', xml)))
