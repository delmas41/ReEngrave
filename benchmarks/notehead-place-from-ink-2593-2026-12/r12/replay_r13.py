"""replay_never.py OUTDIR -- the r12 never replayed on the saved wide-read Litolff ON gather: every ink-place row whose head no reading of its
ink fitted (not `head_place_from_ink`, not a two-reading narrowing) is replaced by a copy of the place every reader reads (same value, same
detail, refusal riding on it) -- exactly what `gather._ink_place_as_today` files -- then re-ADJUDICATE and export (as readj.py)."""
import sys, pathlib, collections
sys.path.insert(0, ".")
from tools.omr.staged import lane_report as LR
from tools.omr.staged import head_place_ink as H
from tools.omr.staged.record_io import load_record
G = "/private/tmp/claude-501/s/939606582134/scratchpad/r11/wide-litolff/work/litolff.on.gathered.record.json"
r = load_record(G); r = r.get("record", r)
QI, QO = "notehead_staff_position_ink", "notehead_staff_position"
off_obs = {o["subject"]: o for o in r["observations"] if o["quantity"] == QO}
off_ab = {a["subject"]: a for a in r["abstentions"] if a["quantity"] == QO}
def kept(d):
    return "head_place_from_ink" in d or (d.get("head_place_candidates") and not d.get("head_place_bound"))
import itertools, re as _re
_nx = itertools.count(1 + max(int(_re.sub(r"\D", "", x["id"]) or 0) for x in r["observations"] + r["abstentions"]))
def _nid(): return "obs:%07d" % next(_nx)
n = collections.Counter(); newobs = []; newab = []; tailobs = []; tailab = []
def copy_for(s, d_ink, why):
    ref = {"head_place_refused": why}
    if d_ink.get("head_place_candidates"): ref["head_place_ink_steps"] = list(d_ink["head_place_candidates"])
    if s in off_obs:
        o = dict(off_obs[s]); o["quantity"] = QI; o["detail"] = dict(o.get("detail") or {}, **ref); o["id"] = _nid(); return o, None
    if s in off_ab:
        a = dict(off_ab[s]); a["quantity"] = QI; a["detail"] = dict(a.get("detail") or {}, **ref); a["id"] = _nid(); return None, a
    return None, None
for o in r["observations"]:
    if o["quantity"] != QI: newobs.append(o); continue
    d = o.get("detail") or {}
    if kept(d):
        if "head_place_from_ink" in d and not d.get("head_place_candidates") and o["subject"] in off_obs and H.INK_BOX_DISAGREE_GUESSED:
            main = int(round(float(off_obs[o["subject"]]["value"]))); st = int(d["head_place_from_ink"])
            if main != st:
                o = dict(o); o["detail"] = dict(d, head_place_candidates=[st, main], head_place_box_disagrees=main); n["r13 disagree->blue"] += 1
        newobs.append(o); n["kept reading/narrowing"] += 1; continue
    c, a = copy_for(o["subject"], d, H.NO_READING_WORDS if d.get("head_place_bound") else "outside the staff: placed as every reader places it")
    n["bound->today" if d.get("head_place_bound") else "other->today"] += 1
    if c: tailobs.append(c)
    if a: tailab.append(a)
for a in r["abstentions"]:
    if a["quantity"] != QI: newab.append(a); continue
    c, b = copy_for(a["subject"], a.get("detail") or {}, H.NO_READING_WORDS)
    n["refused->today"] += 1
    if c: tailobs.append(c)
    if b: tailab.append(b)
r["observations"], r["abstentions"] = newobs + tailobs, newab + tailab
print(dict(n))
LR.load_slices = lambda _d: r
LR.sample_slice_dir = lambda *a, **k: None
LR.run_arm("litolff", "on", [], "adjudicate", "x", pathlib.Path(sys.argv[1]), [2, 4, 6, 8, 9, 10])
print("done", sys.argv[1])
