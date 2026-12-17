"""2.594 r3: re-adjudicate a saved gathered record with the page arc binder instrumented; dump every binder call's ink geometry + the verdict runs.
   python3 probe.py ROOT GATHERED OUT.json [ENV=1 ...]"""
import json, os, sys, pathlib
ROOT = pathlib.Path(sys.argv[1]); GATH = sys.argv[2]; OUT = sys.argv[3]
for a in sys.argv[4:]:
    k, v = a.split("="); os.environ[k] = v
os.environ["OMR_SURYA_KEEP_ALIVE"] = "0"
sys.path.insert(0, str(ROOT)); os.chdir(ROOT)
from tools.omr.staged import page_arc_bind as PB
from tools.omr.staged.record_io import load_record
from tools.omr.staged.review import rerun as RR
CALLS = []
_cd = PB.curve_detail
def cd(dt, sp):
    d = _cd(dt, sp)
    if d is not None:
        d["_ord"] = dt.get("ordinal"); d["_xr"] = dt.get("x_range")
    return d
PB.curve_detail = cd
_cb = PB.closest_binder
def cb(others, cells=None, ink_ends=True):
    inner = _cb(others, cells, ink_ends)
    def binder(heads, sp, usable, end_pitch, alt, d, unread=None):
        b = inner(heads, sp, usable, end_pitch, alt, d, unread)
        ends = {s: (float(d["x_%s_page" % s]), float(d["y_%s_page" % s])) for s in ("left", "right")}
        near = [dict(key=h["key"], cx=h["cx"], cy=h["cy"], w=h["w"], h=h["h"], tip=bool(h.get("tip")), ink=([h["ink_cx"], h["ink_cy"]] if h.get("ink_cx") is not None else None), head_id=h.get("head_id"),
                     usable=bool(usable(h["key"])) if usable and not h.get("tip") else None)
                for h in heads if min(abs(h["cx"] - e[0]) for e in ends.values()) < 8 * sp]
        tr = sorted((float(t[0]), (float(t[1]) + float(t[2])) / 2.0) for t in (d.get("trace") or ()))
        CALLS.append(dict(ord=d.get("_ord"), xr=d.get("_xr"), sp=sp, ink_ends=ink_ends, ends=ends,
                          ext={s: (d.get("x_%s_ext" % s), d.get("y_%s_ext" % s)) for s in ("left", "right")},
                          trace_l=tr[:12], trace_r=tr[-12:], heads=near, b=json.loads(json.dumps(b, default=str)),
                          unread=[dict(cx=u["cx"], cy=u["cy"]) for u in (unread or ())][:20]))
        return b
    return binder
PB.closest_binder = cb
res = load_record(GATH)
rec = res["record"] if "record" in res else res
rec["verdicts"] = []
log, _ = RR.rebuild_gather(rec)
del rec, res
RR.run_stages(log)
from tools.omr.staged.record import Q
runs = []
for v in log.to_json()["verdicts"]:
    if v["quantity"] == Q.PAGE_ARC_BINDING:
        for r in (v.get("detail") or {}).get("runs") or ():
            runs.append(dict(page=v["subject"], **r))
rows = {}
for o in log.to_json()["observations"]:
    if o["quantity"] == "page_arc":
        rows[o["id"]] = (o["subject"], (o.get("detail") or {}).get("ordinal"))
json.dump(dict(calls=CALLS, runs=runs, rows=rows), open(OUT, "w"), default=str)
print("calls", len(CALLS), "runs", len(runs))
