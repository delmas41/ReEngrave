"""2.477: adjudicate_movement_start alone over a record's frozen GATHER rows, OFF vs ON."""
import sys, os, json
sys.path.insert(0, ".")
from tools.omr.staged.record_io import load_record
from tools.omr.staged.review import rerun as RR
from tools.omr.staged import adjudicate as A
from tools.omr.staged.record import Q
for path in sys.argv[1:]:
    rec = load_record(path)["record"]; rec["verdicts"] = []
    A._ensure_decisions()
    spec = A.REGISTRY[Q.MOVEMENT_SPANS]
    res = {}
    for arm in ("0", "1"):
        log, _ = RR.rebuild_gather(rec); log.freeze()
        os.environ["OMR_MOVEMENT_NEEDS_NAMES"] = arm
        out = [A.adjudicate_one(log, spec, s) for s in A.subjects_for(log, spec)]
        v = out[0]
        cues = (v.detail or {}).get("cues_by_system") or {}
        res[arm] = (str(v.outcome), v.reason, json.dumps(v.value, default=str)[:300], {k: [c for c, on in d.items() if on] for k, d in cues.items() if any(d.values())},
                    (v.detail or {}).get("boundaries"))
    print(os.path.basename(path))
    for arm in ("0", "1"):
        print("  ", "OFF" if arm == "0" else "ON ", res[arm][0], res[arm][1], res[arm][2][:200]); print("      cues fired:", res[arm][3])
    print("   SAME VERDICT:", res["0"][:3] == res["1"][:3])
