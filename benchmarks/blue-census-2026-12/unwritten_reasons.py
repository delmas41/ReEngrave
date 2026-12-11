"""ROADMAP 2.426 (read-only): for every candidate-lost note of the lost_notes_rank extract, the verdict ON THE RECORD that made it unwritten:
duration (outcome, reason, candidate values) and notehead_is_not_a_notehead (outcome, reason). Counts by (cause, fate, deciding verdict).
python3 unwritten_reasons.py PLATE EXTRACT.json OUT.json"""
import json, sys, collections
sys.path.insert(0, ".")
from tools.omr.staged.record_io import load_record
plate, ext, out = sys.argv[1:4]
REC = {"litolff": "beethoven5-litolff-mvt1-whole-20261210-night.record.json", "brahms": "brahms1-breitkopf-mvt1-whole-20261210-night.record.json"}[plate]
e = json.load(open(ext))
want = {}
for cause, cl in e["lost"].items():
    for members in cl:
        for m in members: want[m] = cause
r = load_record("/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/" + REC)
rec = r.get("record", r)
by = collections.defaultdict(dict)
for v in rec["verdicts"]:
    s = v.get("subject")
    if s in want and v["quantity"] in ("duration", "notehead_is_not_a_notehead", "head_stem", "stem_value"):
        by[s][v["quantity"]] = v
def desc(v):
    if v is None: return "none"
    cands = v.get("candidates") or []
    cv = sorted({str(c.get("value")) for c in cands if isinstance(c, dict)})
    return "%s:%s%s" % (v["outcome"], v.get("reason"), (" " + "/".join(cv)) if cv else "")
import random; random.seed(2426)
tab = collections.Counter(); mem = collections.defaultdict(list)
for s, cause in want.items():
    h = e["heads"][s]; d = by.get(s, {})
    key = (cause, h["fate"], "dur=" + desc(d.get("duration")), "nn=" + desc(d.get("notehead_is_not_a_notehead")))
    tab[key] += 1
    mem[key].append((s, h["page"], [round(x) for x in h["box"]]))
res = [dict(cause=k[0], fate=k[1], duration=k[2], not_a_notehead=k[3], n=n, examples=random.sample(mem[k], min(8, len(mem[k])))) for k, n in tab.most_common()]
json.dump(res, open(out, "w"), indent=1)
for x in res[:40]: print(x["n"], x["cause"], x["fate"], x["duration"], x["not_a_notehead"])
