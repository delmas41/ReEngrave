"""2.493: replay the arc gather (`page_arcs.read_runs`) on ONE page rebuilt from the PDF and the saved slice rows, and log every track's verdict.

usage: replay_2493.py plate page tag_dir_or_slice outjson
Same recipe as benchmarks/omr-arc-binding-2026-10/page-ink-2026-11/step1/measure.py (canvas via prepare_pages + assemble + carve_columns; rows from the saved
slice). Adds a log: every judged track (bbox in page px, verdict from `_judge`, the claim reason when `hugs_a_claimed_mark` refuses it) and the final runs.
Nothing is decided here; the log is the 'why is this ink not a run' for any window the caller asks about.
"""
import json, os, sys, time, pathlib
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from tools.omr.staged import lane_report as L
from tools.omr.staged import pipeline as P
from tools.omr.staged import page_strokes as PS
from tools.omr.staged import barline_columns as BC
from tools.omr.staged import page_arcs as PA

plate, page, sdir, outjson = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4]
CACHE = os.environ.get("CANVAS_CACHE", "/private/tmp/claude-501/s/939606582134/scratchpad/c2493")
os.makedirs(CACHE, exist_ok=True)
cf = pathlib.Path(CACHE) / ("%s-p%d.canvas.npz" % (plate, page))
pdf = str(L.LIB / L.PLATES[plate]["pdf"])
t0 = time.time()
if cf.exists():
    z = np.load(cf, allow_pickle=True)
    canvas, raw, sp, staves = z["canvas"], z["raw"], float(z["sp"]), json.loads(str(z["staves"]))
else:
    (pws, cells), = P.prepare_pages(pdf, [page])
    asm = PS.assemble(pws, cells)
    sp = PS.page_spacing(pws)
    PS.carve_columns(asm.canvas, BC.fit_columns(pws), sp)
    canvas, raw = asm.canvas, pws.page.binary
    staves = [dict(lines=[float(y) for y in st.line_ys]) for st in pws.staves]
    np.savez_compressed(cf, canvas=canvas, raw=raw, sp=sp, staves=json.dumps(staves))
    del pws, cells, asm
rows = []
with open(sdir + "/observations.jsonl") as fh:
    for line in fh:
        if '"glyph_box"' not in line and '"claimed_area"' not in line:
            continue
        o = json.loads(line)
        s = (o.get("subject") or "").split("/")
        if len(s) < 2 or s[1] != str(page):
            continue
        rows.append((o["quantity"], o["subject"], o["value"], o.get("detail")))
boxes, areas, arc_boxes = PA.inputs_from_rows(rows)
line_ys = [y for s in staves for y in s["lines"]]
LOG = []
_j, _h = PA._judge, PA.hugs_a_claimed_mark
def judge(t, sp_, lines, **kw):
    v, info = _j(t, sp_, lines, **kw)
    p = np.array(t["pts"], float)
    LOG.append(dict(ev="judge", scale_sp=float(sp_), x0=float(p[0, 0]), x1=float(p[-1, 0]), y0=float(p[:, 1].min()), y1=float(p[:, 1].max()), n=len(p), v=v,
                    thick=float(np.median(p[:, 2])), pts=[[float(a), float(b)] for a, b, _c in p[::4]]))
    return v, info
def hug(pts, *a, **kw):
    r = _h(pts, *a, **kw)
    LOG.append(dict(ev="hug", x0=float(pts[0][0]), x1=float(pts[-1][0]), y0=float(pts[:, 1].min()), y1=float(pts[:, 1].max()), r=(r if isinstance(r, (str, bool, type(None))) else str(r))))
    return r
PA._judge, PA.hugs_a_claimed_mark = judge, hug
t1 = time.time()
res = PA.read_runs(canvas, sp, line_ys, boxes, areas, keep_rejected=True, raw=raw, arc_boxes=arc_boxes)
runs = res["runs"]
scale = res["scale"]
# judge logs are in the reduced scale; bring to page px
for e in LOG:
    if e["ev"] == "judge":
        for k in ("x0", "x1", "y0", "y1"):
            e[k] = e[k] / scale
        e["pts"] = [[a / scale, b / scale] for a, b in e["pts"]]
# arc-shaped components wholly inside a header claim (clef / key / meter / leading column / bracket): what `blank_mask` takes as the header's own
import cv2
ink = canvas == 0
n_, lab_, st_, _c = cv2.connectedComponentsWithStats(ink.astype(np.uint8), connectivity=8)
hdr_arcs = []
for own, (x0, y0, x1, y1) in areas:
    if own not in ("clef", "key_signature", "meter", "leading_column", "bracket"):
        continue
    ins = np.flatnonzero((st_[:, 0] >= x0 - 1) & (st_[:, 1] >= y0 - 1) & (st_[:, 0] + st_[:, 2] <= x1 + 1) & (st_[:, 1] + st_[:, 3] <= y1 + 1))
    for i in ins:
        if i == 0:
            continue
        bx_, by_, bw_, bh_ = [int(v) for v in st_[i, :4]]
        if bw_ < 0.8 * sp or bh_ > 3.5 * sp:
            continue
        if PA._is_arc_component(lab_, int(i), bx_, by_, bw_, bh_, sp):
            hdr_arcs.append(dict(owner=own, box=[bx_, by_, bx_ + bw_, by_ + bh_], w_sp=round(bw_ / sp, 2), h_sp=round(bh_ / sp, 2), px=int(st_[i, 4]), area=[x0, y0, x1, y1]))
del lab_, ink
bm = res.get("blank_mask")
if bm is not None:
    np.savez_compressed(pathlib.Path(CACHE) / ("%s-p%d.blank.npz" % (plate, page)), blank=np.packbits(bm, axis=1), shape=np.array(bm.shape))
json.dump(dict(plate=plate, page=page, sp=sp, scale=scale, staves=staves, why=res["why"], log=LOG,
               areas=[[o, [float(v) for v in a]] for o, a in areas if o in ("clef", "key_signature", "meter", "leading_column", "bracket", "word")], hdr_arcs=hdr_arcs,
               runs=[dict(id=r["id"], box=[float(v) for v in r["box"]], width_sp=r["width_sp"], core=r.get("core_ends"), pts=r["pts"][::3]) for r in runs]), open(outjson, "w"))
print(plate, page, "runs", len(runs), "log", len(LOG), "why", res["why"], "s", round(time.time() - t0, 1), "(canvas %.1f)" % (t1 - t0))
