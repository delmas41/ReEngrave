"""ROADMAP 2.554: OFF vs ON of the injected, re-adjudicated records: clef verdicts that changed (by decider), pitch / key verdicts changed. TEST TOOLING.
   python3 compare.py OFF.record.json ON.record.json"""
import sys, json, collections
sys.path.insert(0, ".")
from tools.omr.staged.record_io import load_record
def verd(p):
    r = load_record(p); r = r.get("record", r)
    out = {}
    for v in r["verdicts"]:
        out[(v["subject"], v["quantity"])] = (v["outcome"], str(v.get("value")), v.get("decider"), v.get("reason"))
    return out
a, b = verd(sys.argv[1]), verd(sys.argv[2])
ch = collections.Counter(); clef = []
for k in set(a) | set(b):
    if a.get(k) != b.get(k):
        q = k[1]; ch[q] += 1
        if q == "clef": clef.append((k[0], a.get(k), b.get(k)))
print("verdicts changed by quantity:", dict(ch))
for c in sorted(clef): print(c[0], "OFF", c[1][:3] if c[1] else None, "-> ON", c[2][:3] if c[2] else None)
