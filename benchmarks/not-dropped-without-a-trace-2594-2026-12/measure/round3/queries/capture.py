"""capture full binder inputs for named (page, ordinal) runs. capture.py ROOT GATHERED OUT.json PAGE:ORD[,PAGE:ORD...]"""
import json, os, sys, pathlib
ROOT = pathlib.Path(sys.argv[1]); GATH = sys.argv[2]; OUT = sys.argv[3]
WANT = {tuple(int(x) for x in a.split(":")) for a in sys.argv[4].split(",")}
os.environ["OMR_SURYA_KEEP_ALIVE"] = "0"
sys.path.insert(0, str(ROOT)); os.chdir(ROOT)
from tools.omr.staged import page_arc_bind as PB
from tools.omr.staged.record_io import load_record
from tools.omr.staged.review import rerun as RR
CAP = []
_cd = PB.curve_detail
def cd(dt, sp):
    d = _cd(dt, sp)
    if d is not None: d["_ord"] = dt.get("ordinal")
    return d
PB.curve_detail = cd
_cb = PB.closest_binder
def cb(others, cells=None, ink_ends=True):
    inner = _cb(others, cells, ink_ends)
    def binder(heads, sp, usable, end_pitch, alt, d, unread=None):
        pg = int(heads[0]["key"].split("/")[1]) if heads else None
        if (pg, d.get("_ord")) in WANT:
            dd = {k: v for k, v in d.items() if k != "_ord"}
            CAP.append(dict(page=pg, ordinal=d.get("_ord"), ink_ends=ink_ends, others={k: [list(p) for p in v] for k, v in others.items()},
                            heads=[dict(h) for h in heads], sp=sp, usable={h["key"]: bool(usable(h["key"])) for h in heads if not h.get("tip")} if usable else None,
                            end_pitch=end_pitch, d=json.loads(json.dumps(dd, default=str)), unread=[dict(u) for u in (unread or ())]))
        return inner(heads, sp, usable, end_pitch, alt, d, unread)
    return binder
PB.closest_binder = cb
res = load_record(GATH)
rec = res["record"] if "record" in res else res
rec["verdicts"] = []
log, _ = RR.rebuild_gather(rec)
del rec, res
RR.run_stages(log)
json.dump(CAP, open(OUT, "w"), default=str)
print("captured", len(CAP), sorted({(c["page"], c["ordinal"]) for c in CAP}))
