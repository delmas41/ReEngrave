import sys, json, time, collections
sys.path.insert(0, sys.argv[1])
rec_path, out = sys.argv[2], sys.argv[3]
from tools.omr.staged import counted_marks as CM
from tools.omr.staged.record_io import load_record
t = time.time()
result = load_record(rec_path)
if "record" not in result:
    result = {"record": result, "summary": {}}
print("loaded", time.time() - t, flush=True)
orig = CM.note_census
cap = {}


def wrapped(heads, wk, rk=(), **k):
    k["keep_lists"] = True
    o = orig(heads, wk, rk, **k)
    cap["heads"] = heads
    return o


CM.note_census = wrapped
xml, report, census = CM.tapped_export(result)
print(json.dumps(census["notes"]), flush=True)
heads = cap["heads"]
rec = result["record"]
lost = census["lost_lists"]
keys = set(k for c in lost.values() for m in c for k in m)
rows = collections.defaultdict(list)
for sect in ("observations", "abstentions", "verdicts"):
    for r in rec.get(sect, []):
        s = r.get("subject")
        if s in keys:
            rows[s].append((sect, {kk: vv for kk, vv in r.items() if kk not in ("basis", "considered", "correlated")}))
res = {"census": census["notes"],
       "lost": {c: [[dict(key=k, **heads[k]) for k in m] for m in cl] for c, cl in lost.items()},
       "rows": dict(rows)}
json.dump(res, open(out, "w"), default=str)
print("wrote", out, len(keys), flush=True)
