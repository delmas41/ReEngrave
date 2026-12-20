"""2.477: re-adjudicate a record's frozen GATHER rows through Q.METER (ORDER up to and including meter), print system meters
and the movement verdict. usage: readj_meter.py REC OUT.json  (flags from the environment)"""
import sys, json
sys.path.insert(0, ".")
from tools.omr.staged.record_io import load_record
from tools.omr.staged.review import rerun as RR
from tools.omr.staged import adjudicate as A
from tools.omr.staged.record import Q
rec = load_record(sys.argv[1])["record"]; rec["verdicts"] = []
log, _ = RR.rebuild_gather(rec)
order = list(A.ORDER); order = order[:order.index(Q.METER) + 1]
vs = A.run(log, order=order)
out = []
for v in vs:
    if v.quantity in (Q.METER, Q.MOVEMENT_SPANS):
        out.append({"subject": v.subject.to_key(), "quantity": v.quantity, "outcome": str(v.outcome), "reason": v.reason,
                    "value": v.value, "detail": {k: v.detail.get(k) for k in ("carried_from", "instead_of", "share", "n_staves_spoke", "coverage") if v.detail and k in v.detail}})
json.dump(out, open(sys.argv[2], "w"), default=str, indent=0)
for o in out:
    val = o["value"]
    if isinstance(val, dict): val = (val.get("raw"), [(s.get("from_cell"), s.get("raw")) for s in val.get("segments") or []])
    print(o["subject"], o["quantity"], o["outcome"], o["reason"], str(val)[:120], o["detail"])
