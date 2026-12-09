"""ROADMAP 2.405 -- every observation and live verdict for the given record subjects (from the replayed record).
usage: rows.py REC.record.json SUBJECT [SUBJECT...]"""
import json
import sys

d = json.load(open(sys.argv[1]))
r = d["record"]
want = set(sys.argv[2:])
for o in r["observations"]:
    if o.get("subject") in want:
        print("OBS", o.get("quantity"), json.dumps(o.get("value"), default=str)[:200], json.dumps(o.get("detail"), default=str)[:900])
for v in r["verdicts"]:
    if v.get("subject") in want:
        print("VERDICT", v.get("quantity"), v.get("outcome"), v.get("reason"), json.dumps(v.get("value"), default=str)[:200],
              json.dumps({k: v[k] for k in v if k in ("margin", "margins", "detail", "candidates", "decider")}, default=str)[:900])
