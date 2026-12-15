"""Cut the REAL header verdict rows of chosen Tchaikovsky systems into the 2.551 test fixture."""
import json, os, sys
sys.path.insert(0, os.getcwd())
from tools.omr.staged.record_io import load_record

rec_path, out = sys.argv[1], sys.argv[2]
SYSTEMS = ["136/0", "138/0", "140/2", "141/0", "143/0"]
QS = {"measure_partition", "slot_index", "part_name", "instrument", "clef", "key_signature", "staff_ordinal", "staff_group",
      "system_staff_count", "meter", "part_partition"}
r = load_record(rec_path)
rows = []
for v in r["record"]["verdicts"]:
    if v["quantity"] not in QS:
        continue
    s = v["subject"]
    parts = s.split("/")
    if s == "document" or s.startswith("document"):
        if v["quantity"] == "part_partition":
            rows.append(v)
        continue
    if parts[0] in ("staff", "system") and len(parts) >= 3 and "%s/%s" % (parts[1], parts[2]) in SYSTEMS:
        if parts[0] == "staff" and len(parts) != 4:
            continue
        rows.append(v)
json.dump({"source": os.path.basename(rec_path), "systems": SYSTEMS, "verdicts": rows}, open(out, "w"), indent=0, default=str)
import collections
print(len(rows), collections.Counter(v["quantity"] for v in rows))
