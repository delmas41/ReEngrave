"""2.595 r1 probe (no repo change): re-adjudicate a saved gathered record on this tree (main's defaults) with the page-arc binder
instrumented -- 2.594 r3's probe.py, plus every stem box the binder's caller put in page pixels (`arc_claim.stem_tips` input), so an arc end
can be measured against EVERY stem's ink, stems with no head included.

    python3 probe.py ROOT GATHERED OUT.json [ENV=1 ...]

OUT.json: calls (one per binder call: ends, trace near each end, heads + stem tips near the ends, the binding), stems (per stem_tips call:
the staff's heads' keys, every stem box, the tips it made), runs (the standing PAGE_ARC_BINDING verdicts' runs), rows (page_arc obs ordinal)."""
import json, os, sys, pathlib
ROOT = pathlib.Path(sys.argv[1]); GATH = sys.argv[2]; OUT = sys.argv[3]
for a in sys.argv[4:]:
    k, v = a.split("="); os.environ[k] = v
os.environ["OMR_SURYA_KEEP_ALIVE"] = "0"
sys.path.insert(0, str(ROOT)); os.chdir(ROOT)
from tools.omr.staged import page_arc_bind as PB
from tools.omr.staged import arc_claim as AC
from tools.omr.staged.record_io import load_record
from tools.omr.staged.review import rerun as RR
CALLS, STEMS = [], []
_cd = PB.curve_detail
def cd(dt, sp):
    d = _cd(dt, sp)
    if d is not None:
        d["_ord"] = dt.get("ordinal"); d["_xr"] = dt.get("x_range")
    return d
PB.curve_detail = cd
_st = AC.stem_tips
def st(heads, stems, sp=0.0):
    out = _st(heads, stems, sp)
    STEMS.append(dict(keys=sorted({h["key"] for h in heads if not h.get("tip")})[:400], heads=[dict(key=h["key"], cx=h["cx"], cy=h["cy"], w=h["w"], h=h["h"]) for h in heads if not h.get("tip")],
                      stems=[list(map(float, s)) for s in stems], tips=[dict(key=t["key"], cx=t["cx"], cy=t["cy"], far=t.get("far")) for t in out], sp=sp))
    return out
AC.stem_tips = st
_cb = PB.closest_binder
def cb(others, cells=None, ink_ends=True):
    inner = _cb(others, cells, ink_ends)
    def binder(heads, sp, usable, end_pitch, alt, d, unread=None):
        b = inner(heads, sp, usable, end_pitch, alt, d, unread)
        ends = {s: (float(d["x_%s_page" % s]), float(d["y_%s_page" % s])) for s in ("left", "right")}
        near = [dict(key=h["key"], cx=h["cx"], cy=h["cy"], w=h["w"], h=h["h"], tip=bool(h.get("tip")), ink=([h["ink_cx"], h["ink_cy"]] if h.get("ink_cx") is not None else None),
                     head_id=h.get("head_id"), usable=bool(usable(h["key"])) if usable and not h.get("tip") else None)
                for h in heads if min(abs(h["cx"] - e[0]) for e in ends.values()) < 8 * sp]
        tr = sorted((float(t[0]), (float(t[1]) + float(t[2])) / 2.0) for t in (d.get("trace") or ()))
        CALLS.append(dict(ord=d.get("_ord"), xr=d.get("_xr"), sp=sp, ink_ends=ink_ends, ends=ends, side=AC.curve_side(d.get("trace"), sp),
                          trace_l=tr[:12], trace_r=tr[-12:], trace_n=len(tr), heads=near, b=json.loads(json.dumps(b, default=str)),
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
J = log.to_json()
standing = {}
for v in J["verdicts"]:
    if v["quantity"] == Q.PAGE_ARC_BINDING:
        standing[v["subject"]] = v          # the last filed per page stands (supersedes chain)
runs = []
for subj, v in standing.items():
    for r in (v.get("detail") or {}).get("runs") or ():
        runs.append(dict(page=subj, **r))
rows = {}
for o in J["observations"]:
    if o["quantity"] == "page_arc":
        dt = o.get("detail") or {}
        rows[o["id"]] = dict(subject=o["subject"], ordinal=dt.get("ordinal"), points=dt.get("points"), ends=dt.get("ends"), witnesses=dt.get("witnesses"),
                             staff=dt.get("staff"), sp=dt.get("space_page_px"), width=dt.get("width_spaces"))
arcbox = [dict(key=o["subject"], cls=o["value"][0], page_bbox=(o.get("detail") or {}).get("bbox_page_px")) for o in J["observations"]
          if o["quantity"] == "glyph_box" and str(o["value"][0]).lower().startswith(("slur", "tie"))]
kinds = {v["subject"]: [v["outcome"], v.get("value"), v.get("reason")] for v in J["verdicts"] if v["quantity"] == Q.ARC_KIND}
json.dump(dict(calls=CALLS, stems=STEMS, runs=runs, rows=rows, arcbox=arcbox, arc_kind=kinds), open(OUT, "w"), default=str)
print("calls", len(CALLS), "stem calls", len(STEMS), "runs", len(runs), "rows", len(rows), "arc boxes", len(arcbox))
