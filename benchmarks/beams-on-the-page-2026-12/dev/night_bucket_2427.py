import json, sys, collections, pickle
sys.path.insert(0, ".")
from tools.omr.staged.record_io import load_record
plate = sys.argv[1]
REC = {"litolff": "beethoven5-litolff-mvt1-whole-20261210-night.record.json", "brahms": "brahms1-breitkopf-mvt1-whole-20261210-night.record.json"}
r = load_record("/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/" + REC[plate])
rec = r.get("record", r)
out = []
for v in rec["verdicts"]:
    if v["quantity"] == "duration" and v.get("reason") == "beams_ambiguous" and v.get("outcome") == "narrowed":
        out.append({k: (v[k] if k not in ("basis",) else str(v[k])) for k in v})
json.dump(out, open(sys.argv[2], "w"), default=str)
print(len(out)); print(sorted(out[0].keys())); print(json.dumps(out[0], default=str)[:4000])
