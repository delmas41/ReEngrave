"""2.538 step 0: every movement-start cue's raw value at every system of a record (STAGED ADJUDICATE movement.py, GATHER rows only).
usage: trace.py REC OUT.json   (env flags honoured)"""
import sys, os, json, statistics
sys.path.insert(0, ".")
from tools.omr.staged.record_io import load_record
from tools.omr.staged.review import rerun as RR
from tools.omr.staged import adjudicate as A
from tools.omr.staged.adjudicators import movement as M
from tools.omr.staged.record import Q, Kind, Scope
rec = load_record(sys.argv[1])["record"]
saved = [v for v in rec.get("verdicts", []) if (v.get("quantity") if isinstance(v, dict) else None) == Q.MOVEMENT_SPANS]
rec["verdicts"] = []
log, _ = RR.rebuild_gather(rec); log.freeze()
A._ensure_decisions()
spec = A.REGISTRY[Q.MOVEMENT_SPANS]
subj = A.subjects_for(log, spec)[0]
v = A.adjudicate_one(log, spec, subj)
# raw values per system
ev = A.Evidence(log, spec, subj) if hasattr(A, "Evidence") else None
ALL = log.all_rows()
def grp(q):
    out = {}
    for r in ALL:
        if r.quantity != q or not hasattr(r, "value"): continue
        s = r.subject.at(Kind.SYSTEM)
        if s is not None: out.setdefault(s.to_key(), []).append(r)
    return out
dw, mg, ml, sl, se = grp(Q.DIRECTION_WORD), grp(Q.METER_GLYPH), grp(Q.MARGIN_LABEL), grp(Q.STAFF_LINES), grp(Q.STAFF_EXTENT)
systems = sorted(set(list(se) + list(sl)))
res = []
for k in systems:
    labs = [str(r.value or "").strip() for r in ml.get(k, []) if str(r.value or "").strip()]
    named = [str((r.detail or {}).get("reader_alias") or "") for r in ml.get(k, [])]
    ext = [r for r in se.get(k, []) if r.subject.staff == 0]
    res.append({"system": k, "n_staves": len({r.subject.to_key() for r in sl.get(k, [])}),
        "direction_words_cell0": [(str(r.value), (r.detail or {}).get("category")) for r in dw.get(k, []) if r.subject.cell == 0],
        "direction_words_all": [(str(r.value), (r.detail or {}).get("category"), r.subject.cell) for r in dw.get(k, [])][:8],
        "meter_glyph_cell0_staves": len({r.subject.to_key() for r in mg.get(k, []) if r.frame == "cell:0"}),
        "n_labels": len(labs), "label_avg_len": round(sum(map(len, labs)) / len(labs), 1) if labs else 0,
        "labels_sample": labs[:4], "n_labels_named": sum(1 for a in named if a.strip()),
        "indent_x": (float(ext[0].value[0]) if ext else None)})
cues = (v.detail or {}).get("cues_by_system") or {}
for r in res: r["cues"] = [c for c, on in (cues.get(r["system"]) or {}).items() if on]
# ON arm: OMR_MOVEMENT_NEEDS_NAMES=1 (2.477's flag, already on main, default OFF), same frozen log, the decision function called directly (records nothing)
os.environ["OMR_MOVEMENT_NEEDS_NAMES"] = "1"
ron = spec.fn(A.Evidence(log, subj, spec))
os.environ.pop("OMR_MOVEMENT_NEEDS_NAMES", None)
on = {"reason": ron.reason, "value": ron.value, "boundaries": (ron.detail or {}).get("boundaries"), "cues_by_system": {k: [c for c, f in d.items() if f] for k, d in ((ron.detail or {}).get("cues_by_system") or {}).items() if any(d.values())}}
json.dump({"on": on, "outcome": str(v.outcome), "reason": v.reason, "value": v.value, "boundaries": (v.detail or {}).get("boundaries"),
           "saved": str(saved)[:500], "systems": res}, open(sys.argv[2], "w"), default=str, indent=1)
print(os.path.basename(sys.argv[1]), v.outcome, v.reason, json.dumps(v.value, default=str)[:400])
print("boundaries:", (v.detail or {}).get("boundaries"))
print("ON:", on["reason"], json.dumps(on["value"], default=str)[:300], on["boundaries"])
