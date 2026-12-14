import sys, json, pathlib
from tools.omr.staged import lane_report as LR
off, on, plate = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]), sys.argv[3]
oh = json.load(open(off / ("%s.off.symbols.json" % plate)))["hosts"]; nh = json.load(open(on / ("%s.on.symbols.json" % plate)))["hosts"]
jm = LR.judged_moves(off / ("%s.off.mini-record.json" % plate), on / ("%s.on.mini-record.json" % plate), plate, oh, nh)
for k in ("worse", "lost", "unwritten_wrong", "unwritten_right", "better"):
    v = jm.get(k) or []
    print(k, len(v))
    if k in ("worse", "lost", "unwritten_wrong"):
        for r in v: print("   ", json.dumps(r)[:300])
print("matched", jm.get("matched"))
print({k: (len(v) if isinstance(v, list) else v) for k, v in jm.items() if k not in ("matched",)})
